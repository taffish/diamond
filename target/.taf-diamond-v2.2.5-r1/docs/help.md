taf-diamond 2.2.5-r1

TAFFISH wrapper for DIAMOND, a fast BLAST-like protein aligner for protein
search, translated DNA-to-protein search, DIAMOND databases, DAA archive
handling, and protein clustering.

Usage:
  taf-diamond [TAF-APP-OPTION]
  taf-diamond -- [DIAMOND-OPTION...]
  taf-diamond diamond [DIAMOND-COMMAND] [DIAMOND-ARGS...]
  taf-diamond [IN-CONTAINER-COMMAND] [ARGS...]

TAF app options:
  -h, --help       Show this help text
  -v, --version    Show package and command version
  --compile        Print generated shell code instead of running it
  --               Stop parsing TAFFISH wrapper options

Help and version:
  taf-diamond -- --help
  taf-diamond -- --version
  taf-diamond diamond version
  taf-diamond diamond help
  taf-diamond diamond blastp
  taf-diamond diamond makedb

Examples:
  taf-diamond diamond makedb --in proteins.faa -d proteins --threads 8
  taf-diamond diamond blastp -d proteins -q query.faa -o blastp.tsv --threads 8 --outfmt 6 qseqid sseqid pident length evalue bitscore
  taf-diamond diamond blastx -d proteins -q transcripts.fa -o blastx.tsv --threads 8 --outfmt 6 qseqid sseqid pident length evalue bitscore
  taf-diamond diamond blastp -d proteins -q query.faa -a matches --threads 8
  taf-diamond diamond view -a matches.daa -o matches.tsv
  taf-diamond diamond dbinfo -d proteins.dmnd
  taf-diamond diamond getseq -d proteins.dmnd -o proteins.from-db.faa
  taf-diamond diamond linclust -d proteins.faa -o clusters.tsv --threads 8 --approx-id 90
  taf-diamond diamond linclust -d proteins.faa -o clusters.tsv --reps reps.faa --threads 8 --approx-id 90
  taf-diamond diamond cluster -d proteins.faa -o clusters.tsv --threads 8
  taf-diamond diamond blastp -d proteins --self -o self.tsv --threads 8 --outfmt 6 qseqid sseqid

Common commands:
  makedb, blastp, blastx, view, merge-daa, getseq, dbinfo, cluster, linclust,
  realign, makeidx, help, version, deepclust.

Notes:
  Use taf-diamond diamond <command> for DIAMOND commands such as blastp,
  blastx, makedb, view, or linclust. Do not use taf-diamond blastp ... as the
  normal form; command mode would treat blastp as an executable.
  The -- separator is mainly for option-leading top-level DIAMOND arguments.
  This image uses the official upstream DIAMOND v2.2.5 linux64 CPU binary.
  It does not require GPU runtime options.
  The package is native linux/amd64 only. On arm64 Docker or Podman hosts,
  the wrapper requests --platform linux/amd64 so it can run through amd64
  emulation. This is not native arm64 support.
  Upstream source supports ARM64, but v2.2.5 has no ARM64 Linux release binary.
  Direct --outfmt 6 tabular output is the recommended portable default.
  This package smoke-tests tiny DAA writing plus diamond view conversion.
  The official diamond-linux64 binary is used as released by upstream. Local
  Docker validation and smoke also check a minimal --compress zstd search path.
  DIAMOND 2.2.5 changes linear clustering stages to banded extension by
  default; use --ext full when the previous full-matrix behavior is required.
  It adds --reseek-diags, --reseek-xdrop, --word-threshold and
  --double-hit-window, and removes --linclust-banded-ext and --lin-combo.
  Smoke exercises the reseek controls and the FASTQ qtitle line-break fix.
  The earlier --self and --single-step capabilities remain available.
  Development-only upstream EXTRA commands such as blastn, random-seqs, and
  smith-waterman are not enabled in this package.
  If an upstream maintenance command is listed but unavailable in the official
  binary, this package preserves that upstream behavior.

Container:
  image: ghcr.io/taffish/diamond:2.2.5-r1
  platforms: linux/amd64
  upstream release: v2.2.5
  runtime version: diamond version 2.2.5
  help build banner: diamond v2.2.5.185

Upstream:
  source:  https://github.com/bbuchfink/diamond
  release: v2.2.5
  license: GPL-3.0-or-later
  citation: Buchfink et al. 2021; Buchfink et al. 2026
