# Third-Party Notices

`MudiRepeat` (`0.1.0rc1`) is licensed under the **Open Software License v. 2.1 (`OSL-2.1`)**, preserving the upstream license terms in [LICENSE](LICENSE) verbatim.

## Upstream Software

- **Dfam-consortium/RepeatModeler**
  - Upstream tag: `2.0.9`
  - Pinned commit: `14798c73c2c32da17576deac4689a6e586932eb6`
  - Upstream repository: `https://github.com/Dfam-consortium/RepeatModeler`
  - Copyright: Copyright (C) Institute for Systems Biology 2004-2025 (Arian Smit, Robert Hubley); LTR Pipeline Extensions (Jullien Michelle Flynn)
  - License: Open Software License v. 2.1 (`OSL-2.1`)
  - Citation: Flynn, J.M., Hubley, R., Goubert, C., Rosen, J., Clark, A.G., Feschotte, C. & Smit, A.F. (2020) RepeatModeler2 for automated genomic discovery of transposable element families. *PNAS* 117(17):9451-9457.

## External Runtime Tools (Not Vendored)

- **Dfam-consortium/RMBlast** (`3.1.0`, `CC0-1.0` Rust port, or NCBI `rmblastn 2.x`, U.S. Government Public Domain): invoked as an external nucleotide search engine.
- **PumiMask / RepeatMasker** (`OSL-2.1`): supplies shared Perl search-engine modules (`NCBIBlastSearchEngine.pm`, `RMBlastSearchEngine.pm`, `FastaDB.pm`) and repeat masking.
- **Optional external de-novo discovery tools**: `RECON`, `RepeatScout`, `TRF` / `TollerTR`, `RepeatAfterMe` (`RAMExtend`), `CD-HIT`, UCSC twoBit tools, `LTR_retriever`/`GenomeTools`/`MAFFT`/`Ninja`, and a translated protein search engine (`blastx` / `DIAMOND` / `MMseqs2`) for `RepeatClassifier` are external dependencies not bundled inside this repository.
