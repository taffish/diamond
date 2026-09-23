diamond 2.2.8-r1

Purpose:
  Search proteins or translated reads, prepare databases, and cluster proteins.

Usage:
  taf-diamond diamond makedb --in proteins.faa -d reference --threads 8
  taf-diamond diamond blastp -d reference -q query.faa -o hits.tsv --threads 8
  taf-diamond diamond blastx -d reference -q reads.fq.gz -o hits.tsv --threads 8
  taf-diamond diamond linclust -d proteins.faa -o clusters.tsv --reps reps.faa
  taf-diamond diamond dbinfo -d reference.dmnd

Common tasks:
  taf-diamond diamond blastp -d reference -q query.faa -a matches
  taf-diamond diamond view -a matches.daa -o hits.tsv

Inputs and key outputs:
  Protein FASTA; blastx also accepts nucleotide FASTA/FASTQ; gzip is supported.
  .dmnd is a reusable database; .daa is an alignment archive for diamond view.
  Default TSV: query/subject IDs, identity, length, coordinates, E-value, score.
  Clustering writes membership TSV; --reps writes FASTA with full input titles.
  Taxonomy fields require matching mapping/nodes/names when preparing the DB.
  Remove old --anchored-swipe arguments: upstream 2.2.8 no longer accepts them.
  Avoid experimental --new-ext: it can ignore --max-target-seqs. Use ordinary search.
  linclust --kmer-prefilter tunes filtering at --approx-id >=70 (default 1.0).
  Do not use --compress zstd: it may write plain text. Use --compress 1 (gzip),
  or compress afterward: taf-diamond zstd hits.tsv -o hits.tsv.zst

Choose a backend:
  Native linux/amd64 only. Docker/Podman request amd64 automatically.
  On arm64 hosts they require configured amd64 emulation; this is not native.
  Docker:    TAFFISH_CONTAINER_BACKEND=docker taf-diamond diamond version
  Podman:    TAFFISH_CONTAINER_BACKEND=podman taf-diamond diamond version
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer taf-diamond diamond version
  Apptainer requires x86_64 Linux here; on ARM/macOS use Docker/Podman emulation.

Prepare one reusable database:
  First prepare recipe.json with fixed files, sizes, SHA256 and resource rights
  as described in README; choose its ID/version, never an unpinned "latest".
  DBROOT="$HOME/.local/share/taffish/databases/diamond"
  mkdir -p "$DBROOT"
  Review acquisition/sharing rights before using --rights-reviewed.
  Add --dry-run to inspect the plan; --source-dir sources imports offline.
  Docker:
    TAFFISH_CONTAINER_BACKEND=docker \
    TAFFISH_DOCKER_RUN_ARGS="--user $(id -u):$(id -g) -v $DBROOT:/db-install" \
    taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed
  Podman:
    TAFFISH_CONTAINER_BACKEND=podman \
    TAFFISH_PODMAN_RUN_ARGS="--userns keep-id -v $DBROOT:/db-install" \
    taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed
  Apptainer:
    TAFFISH_CONTAINER_BACKEND=apptainer \
    TAFFISH_APPTAINER_RUN_ARGS="--bind $DBROOT:/db-install" \
    taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed

Read-only reuse:
  UNIT=your-recipe-id--your-version
  Set DBROOT to your prepared personal/site root; makedb recipes create reference.dmnd.
  Docker:
    TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v $DBROOT:/db:ro" \
    taf-diamond diamond blastp -d "/db/$UNIT/reference.dmnd" -q query.faa -o hits.tsv
  Podman:
    TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v $DBROOT:/db:ro" \
    taf-diamond diamond blastp -d "/db/$UNIT/reference.dmnd" -q query.faa -o hits.tsv
  Apptainer:
    TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind $DBROOT:/db:ro" \
    taf-diamond diamond blastp -d "/db/$UNIT/reference.dmnd" -q query.faa -o hits.tsv
  With the same bind: taf-diamond diamond-db verify --db-root /db --id "$UNIT"
  For separate taxonomy files add --taxdump "/db/$UNIT" when needed.

Immediate notes:
  Admins can prepare /usr/local/share/taffish/databases/diamond once; ordinary
  users reuse it read-only. The installer must own the root; keep parents traversable.
  Explicit bind + -d selects your resource; omit the bind to disable exposure.
  Downloads resume with the same recipe; damaged members fail closed, not overwrite.
  Keep enough space for input, database and scratch. --reserve-gb defaults to 10.
  -o/--reps may overwrite files: use new output paths. --threads controls CPU use.
  For spaces, preserve literal quotes: -q "'reads/query 1.faa'" -o "'hits 1.tsv'".

More help:
  taf-diamond diamond help
  taf-diamond diamond blastp
  taf-diamond diamond-db install --help
  https://github.com/taffish/diamond

Wrapper options:
  taf-diamond --help       Show this usage help.
  taf-diamond --version    Show the wrapper version.
  taf-diamond --compile    Print the generated shell.
