# MudiRepeat 0.1.0rc1

`MudiRepeat` is the Kairyu Compute `Canidae` de-novo repeat-modeling distribution of `Dfam-consortium/RepeatModeler 2.0.9` (pinned upstream commit `14798c73c2c32da17576deac4689a6e586932eb6`, licensed under the Open Software License v2.1 in [LICENSE](LICENSE)).

## What MudiRepeat adds on top of RepeatModeler 2.0.9

1. **Zero-configure `mudirepeat` CLI front end**: automatically discovers `RMBlast` (`MUDIREPEAT_RMBLASTN`, `MUDIREPEAT_RMBLAST_DIR`, `RMBLAST_DIR`, or `PATH`, supporting classic C++ `rmblastn 2.x`, Dfam Rust `RMBlast 3.1.0`, and Kairyu's sparse `N`-gap patched `rmblastn-patched`), `PumiMask`/`RepeatMasker`, `TollerTR`/`TRF`, `RepeatScout`, and `RECON`.
2. **Built-in RMBlast 3.x FASTA shims (`rmblast3-shims/`)**: lets upstream `BuildDatabase` and `RMBlast` self-alignment run directly against FASTA databases with Rust `RMBlast 3.1.0` without requiring NCBI BLAST+ C++ index builders or UCSC `.2bit` conversion.
3. **Advisory `--memory-budget <SIZE>` planning**: computes safe `-threads`, `-genomeSampleSizeMax`, and patched `RMBlast` `--mt-window-mb` caps for `8 GiB`, `16 GiB`, and `32 GiB` machines, directly accounting for the `8.17 B/bp` (stock `3.1.0`) vs `1.92 B/bp` (Kairyu patched `3.1.0`) `N`-gap `SubjectDb` memory slopes, with automatic scratch temp cleanup.
4. **Honest external dependency diagnostics (`mudirepeat --doctor`)**: distinguishes core `BuildDatabase` + `RMBlast` search readiness from full de-novo pipeline external tools (`RECON`, `RepeatScout`, `TRF`/`TollerTR`, `RepeatAfterMe`, `CD-HIT`, and optional translated `blastx` for `RepeatClassifier`), which are not bundled by default.

## Quick start

```bash
# Inspect detected tools and host memory tier
./mudirepeat --doctor

# Inspect the Advisory resource plan for an 8 GiB or 16 GiB laptop
./mudirepeat --memory-budget 8G --budget-plan
./mudirepeat --memory-budget 16G --budget-plan --json

# Build a RepeatModeler database using upstream BuildDatabase + RMBlast 3.x shims
./mudirepeat build-db -name mydb genome.fa

# Run budgeted RMBlast search against the built database
./mudirepeat self-align --db mydb --query queries.fa --memory-budget 8G --out hits.tsv
```

## Upstream attribution and license

`MudiRepeat` is a derivative work of `RepeatModeler` developed by Arian Smit, Robert Hubley, and Jullien Michelle Flynn (Institute for Systems Biology / Dfam Consortium). All upstream scripts, modules, matrices, and `LICENSE` are preserved verbatim under the Open Software License v2.1 (`OSL-2.1`). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for details.
