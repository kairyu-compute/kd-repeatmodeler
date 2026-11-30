#!/usr/bin/env python3
"""Self-contained CI and regression test suite for MudiRepeat 0.1.0rc2."""

from __future__ import annotations

import json
import os
import random
import subprocess
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MUDIREPEAT = REPO_ROOT / "mudirepeat"


def run(cmd: list[str], env: dict[str, str] | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, env=env, text=True, capture_output=True, check=check)


def revcomp(seq: str) -> str:
    return seq.translate(str.maketrans("ACGTacgt", "TGCAtgca"))[::-1]


def mutate(seq: str, rng: random.Random, rate: float = 0.05) -> str:
    bases = "ACGT"
    return "".join(rng.choice([b for b in bases if b != ch]) if rng.random() < rate else ch for ch in seq)


def build_fixture(td: Path) -> tuple[Path, Path, int]:
    """Create a 100 kb N-gapped synthetic genome and 4 repeat consensus queries."""
    rng = random.Random(20261129)
    bases = "ACGT"
    families = [(f"MudiFam{i}", "".join(rng.choice(bases) for _ in range(500))) for i in range(1, 5)]

    queries = td / "queries.fa"
    with queries.open("w", encoding="utf-8") as fh:
        for name, seq in families:
            fh.write(f">{name}\n")
            for p in range(0, len(seq), 80):
                fh.write(seq[p : p + 80] + "\n")

    contig = [rng.choice(bases) for _ in range(100_000)]
    # Plant a 200 bp N scaffold gap and 8 diverged repeat copies (both strands).
    contig[50_000:50_200] = ["N"] * 200
    planted = 0
    for idx in range(8):
        _, cons = families[idx % len(families)]
        pos = 3_000 + idx * 11_000
        if 49_000 <= pos <= 51_000:
            pos += 3_000
        inst = mutate(cons, rng, rate=0.05)
        seq = inst if idx % 2 == 0 else revcomp(inst)
        contig[pos : pos + len(seq)] = list(seq)
        planted += 1

    genome = td / "genome_ngap.fa"
    gstr = "".join(contig)
    with genome.open("w", encoding="utf-8") as fh:
        fh.write(">canis_synth_chr1 synthetic N-gapped contig\n")
        for p in range(0, len(gstr), 80):
            fh.write(gstr[p : p + 80] + "\n")
    return genome, queries, planted


def main() -> int:
    # 1. Perl syntax check on mudirepeat, shims, and core RepeatModeler scripts
    for script in [
        "mudirepeat",
        "rmblast3-shims/makeblastdb",
        "rmblast3-shims/blastdbcmd",
        "RepModelConfig.pm",
        "BuildDatabase",
    ]:
        p = run(["perl", "-I", str(REPO_ROOT), "-c", str(REPO_ROOT / script)])
        assert p.returncode == 0, f"perl -c failed on {script}: {p.stderr}"

    # Check RepeatModeler / RepeatUtil / Refiner / RepeatClassifier if RepeatMasker dir is configured
    doc_raw = run([str(MUDIREPEAT), "--doctor", "--json"])
    doc = json.loads(doc_raw.stdout)
    rm_dir = doc.get("pumimask_repeatmasker_dir", "")
    if rm_dir and Path(rm_dir, "RepeatMasker").is_file():
        for script in ["RepeatUtil.pm", "RepeatModeler", "Refiner", "RepeatClassifier"]:
            p = run(["perl", "-I", str(REPO_ROOT), "-I", rm_dir, "-c", str(REPO_ROOT / script)])
            assert p.returncode == 0, f"perl -c failed on {script}: {p.stderr}"
        print("[PASS] Perl syntax checks (9/9 scripts/modules including RepeatMasker linkage)")
    else:
        print("[PASS] Perl syntax checks (5/5 standalone scripts/modules)")

    # 2. --version and --doctor
    ver = run([str(MUDIREPEAT), "--version"])
    assert "MudiRepeat 0.1.0rc2" in ver.stdout and "RepeatModeler 2.0.9" in ver.stdout, ver.stdout
    assert doc["repmodel_config_ok"] is True, doc
    assert doc["rmblastn_found"] is True, f"rmblastn required for CI test: {doc}"
    assert doc["core_db_and_search_ready"] is True, doc
    doc_txt = run([str(MUDIREPEAT), "--doctor"])
    assert "Core BuildDB + RMBlast : READY" in doc_txt.stdout, doc_txt.stdout
    print(f"[PASS] --version and --doctor READY ({doc['rmblastn_engine_kind']}, {doc['rmblastn_version']})")

    # 3. Advisory --memory-budget plans across 8G / 16G / 32G tiers
    plans = {}
    for budget, expected_tier in [("8G", "8GiB"), ("16G", "16GiB"), ("32G", "32GiB+")]:
        bp = run([str(MUDIREPEAT), "--memory-budget", budget, "--budget-plan", "--json"])
        plan = json.loads(bp.stdout)
        assert plan["mode"] == "Advisory" and plan["tier"] == expected_tier, plan
        assert plan["recommended_threads"] >= 1
        assert plan["recommended_sample_max_bp"] >= 10_000_000
        plans[budget] = plan
    assert plans["8G"]["recommended_sample_max_bp"] <= plans["16G"]["recommended_sample_max_bp"] <= plans["32G"]["recommended_sample_max_bp"]
    print("[PASS] --memory-budget Advisory plans (8G / 16G / 32G)")

    # 3b. Regression: kd-trf & kd-repeatmasker resolution on kd-only PATH and bogus --memory-budget rejection
    with tempfile.TemporaryDirectory(prefix="mudirepeat-kd-") as kd_tmp:
        kd_bin = Path(kd_tmp) / "bin"
        kd_bin.mkdir()
        kd_trf = kd_bin / "kd-trf"
        kd_trf.write_text("#!/bin/sh\necho kd-trf\n", encoding="utf-8")
        kd_trf.chmod(0o755)
        kd_rm_dir = Path(kd_tmp) / "rm_home"
        kd_rm_dir.mkdir()
        (kd_rm_dir / "RepeatMasker").write_text("#!/usr/bin/env perl\n", encoding="utf-8")
        kd_rm_bin = kd_rm_dir / "kd-repeatmasker"
        kd_rm_bin.write_text("#!/bin/sh\necho kd-repeatmasker\n", encoding="utf-8")
        kd_rm_bin.chmod(0o755)
        (kd_bin / "kd-repeatmasker").symlink_to(kd_rm_bin)
        kd_env = dict(os.environ)
        kd_env["PATH"] = f"{kd_bin}:/usr/bin:/bin"
        for k in ("MUDIREPEAT_TRF_DIR", "TRF_DIR", "MUDIREPEAT_REPEATMASKER_DIR", "PUMIMASK_HOME", "REPEATMASKER_DIR"):
            kd_env.pop(k, None)
        doc_kd = json.loads(run([str(MUDIREPEAT), "--doctor", "--json"], env=kd_env, check=False).stdout)
        assert doc_kd["trf_tollertr_dir"] == str(kd_bin.resolve()), doc_kd
        assert doc_kd["pumimask_repeatmasker_dir"] == str(kd_rm_dir.resolve()), doc_kd
        bad_mb = run([str(MUDIREPEAT), "--memory-budget", "bogus_xyz", "--doctor"], check=False)
        assert bad_mb.returncode != 0 and "invalid --memory-budget" in bad_mb.stderr, bad_mb
    print("[PASS] kd-trf/kd-repeatmasker PATH resolution and bogus --memory-budget rejection")

    # 4. Upstream BuildDatabase + RMBlast self-align integration on N-gapped genome
    with tempfile.TemporaryDirectory(prefix="mudirepeat-ci-") as tmp:
        td = Path(tmp)
        genome, queries, planted = build_fixture(td)
        db_prefix = td / "canis_db"

        b_res = run([str(MUDIREPEAT), "build-db", "-name", str(db_prefix), str(genome)])
        assert "1 ( 100000 bp )" in b_res.stdout, f"Unexpected BuildDatabase output:\n{b_res.stdout}\n{b_res.stderr}"
        assert (td / "canis_db").is_file()
        assert (td / "canis_db.translation").is_file()
        assert "canis_synth_chr1\t1" in (td / "canis_db.translation").read_text(encoding="utf-8")

        hits_out = td / "hits.tsv"
        s_res = run(
            [
                str(MUDIREPEAT),
                "self-align",
                "--memory-budget",
                "8G",
                "--db",
                str(db_prefix),
                "--query",
                str(queries),
                "--out",
                str(hits_out),
            ]
        )
        assert "[MudiRepeat] Advisory budget=8G" in s_res.stderr, s_res.stderr
        lines = [ln for ln in hits_out.read_text(encoding="utf-8").splitlines() if ln.strip()]
        assert len(lines) >= planted, f"Expected >= {planted} hits, got {len(lines)}"
        # Confirm BuildDatabase gi|1 subject naming is preserved in RMBlast output.
        assert all("\tgi|1\t" in ln for ln in lines), lines[:3]

        # Verify side-by-side make install
        prefix = td / "install_prefix"
        run(["make", "-C", str(REPO_ROOT), f"PREFIX={prefix}", "install"])
        assert (prefix / "bin" / "mudirepeat").is_file()
        assert not (prefix / "bin" / "RepeatModeler").exists()
        inst_ver = run([str(prefix / "bin" / "mudirepeat"), "--version"])
        assert "MudiRepeat 0.1.0rc2" in inst_ver.stdout

        print(f"[PASS] BuildDatabase + RMBlast search integration ({len(lines)} hits on {planted} planted copies, side-by-side install clean)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
