taf-diamond 2.2.1-r1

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
  taf-diamond diamond cluster -d proteins.faa -o clusters.tsv --threads 8

Common commands:
  makedb, blastp, blastx, view, merge-daa, getseq, dbinfo, cluster, linclust,
  realign, makeidx, help, version, deepclust.

Notes:
  Use taf-diamond diamond <command> for DIAMOND commands such as blastp,
  blastx, makedb, view, or linclust. Do not use taf-diamond blastp ... as the
  normal form; command mode would treat blastp as an executable.
  The -- separator is mainly for option-leading top-level DIAMOND arguments.
  This image uses the official upstream DIAMOND v2.2.1 linux64 CPU binary.
  It does not require GPU runtime options.
  The package is native linux/amd64 only. On arm64 Docker or Podman hosts,
  the wrapper requests --platform linux/amd64 so it can run through amd64
  emulation. This is not native arm64 support.
  Direct --outfmt 6 tabular output is the recommended portable default. The
  upstream view command is included, but local Docker validation found
  DIAMOND 2.2.1 can crash when converting tiny synthetic DAA files on arm64
  and amd64 emulation, so validate DAA conversion on your target runtime if
  your workflow depends on .daa archives.
  The official diamond-linux64 binary is used as released by upstream. Local
  validation found --compress zstd reports that this executable was not built
  with ZStd support, so do not depend on ZStd-compressed output here unless you
  validate that path on your target runtime.
  Development-only upstream EXTRA commands such as blastn, random-seqs, and
  smith-waterman are not enabled in this package.
  In upstream DIAMOND 2.2.1, some clustering maintenance commands are listed
  but report that they were temporarily removed; this package preserves that
  upstream behavior.

Container:
  image: ghcr.io/taffish/diamond:2.2.1-r1
  platforms: linux/amd64
  upstream release: v2.2.1

Upstream:
  source:  https://github.com/bbuchfink/diamond
  release: v2.2.1
  license: GPL-3.0-or-later
  citation: Buchfink et al. 2021; Buchfink et al. 2026
