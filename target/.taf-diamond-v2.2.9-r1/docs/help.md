diamond 2.2.9-r1

Purpose:
  Search proteins or translated reads, create and inspect databases, and cluster proteins.

Usage:
  taf-diamond diamond makedb --in proteins.faa -d reference --threads 4
  taf-diamond diamond blastp -d reference -q query.faa -o hits.tsv --threads 4
  taf-diamond diamond blastx -d reference -q reads.fq.gz -o hits.tsv --threads 4
  taf-diamond diamond dbinfo -d reference.dmnd
  taf-diamond diamond getseq -d reference.dmnd -o extracted.faa

Common tasks:
  taf-diamond diamond linclust -d proteins.faa -o clusters.tsv --reps representatives.faa
  taf-diamond diamond blastp -d reference -q query.faa -a matches
  taf-diamond diamond view -a matches.daa -o viewed.tsv
  To append, first copy your writable project database; never append to a prepared member:
    cp reference.dmnd next.dmnd
    taf-diamond diamond makedb --append --in more.faa -d next.dmnd --threads 4

Inputs and outputs:
  Supply protein FASTA, or nucleotide FASTA/FASTQ for blastx. Reads can be gzipped.
  Search writes tabular hits or a DAA archive; clustering writes memberships and optional FASTA.
  Use fresh output paths. Preserve quotes for paths with spaces: -q "'query 1.faa'" -o "'hits 1.tsv'".
  Remove --new-ext and --anchored-swipe from old commands. Use --compress 1 for gzip;
  for zstd, compress the finished file: taf-diamond zstd hits.tsv -o hits.tsv.zst

Choose a backend:
  Docker:    TAFFISH_CONTAINER_BACKEND=docker taf-diamond diamond version
  Podman:    TAFFISH_CONTAINER_BACKEND=podman taf-diamond diamond version
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer taf-diamond diamond version

Prepare one shared database:
  A fixed recipe.json names the files, sizes, SHA256, source and rights; see README for the schema.
  DBROOT="$HOME/.local/share/taffish/databases/diamond"
  mkdir -p "$DBROOT"
  Site alternative: the administrator prepares /usr/local/share/taffish/databases/diamond
  or /opt/taffish/databases/diamond. The installer must own the root, with no group/world write.
  Review acquisition and sharing rights before --rights-reviewed. Choose one backend:
    TAFFISH_DIAMOND_DB_AUTO_MOUNT=0 TAFFISH_CONTAINER_BACKEND=docker \
    TAFFISH_DOCKER_RUN_ARGS="--user $(id -u):$(id -g) -v '$DBROOT:/db-install'" \
    taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed --dry-run
    TAFFISH_DIAMOND_DB_AUTO_MOUNT=0 TAFFISH_CONTAINER_BACKEND=podman \
    TAFFISH_PODMAN_RUN_ARGS="--userns keep-id -v '$DBROOT:/db-install'" \
    taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed --dry-run
    TAFFISH_DIAMOND_DB_AUTO_MOUNT=0 TAFFISH_CONTAINER_BACKEND=apptainer \
    TAFFISH_APPTAINER_RUN_ARGS="--bind '$DBROOT:/db-install'" \
    taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed --dry-run
  Remove --dry-run to install. Add --source-dir sources for offline input. Retry the same
  recipe after interruption; a damaged member or an active lock must not be overwritten.
  --reserve-gb defaults to 10 additional GiB; budget separately for very large builds.

Read-only reuse:
  Prepared roots are checked and mounted at /resources/diamond. Select a member yourself:
    taf-diamond diamond-db list --db-root /resources/diamond
    UNIT=your-recipe-id--your-version
    taf-diamond diamond-db verify --db-root /resources/diamond --id "$UNIT"
    taf-diamond diamond blastp -d "/resources/diamond/$UNIT/reference.dmnd" -q query.faa -o hits.tsv
  Use the supplied filename for a prebuilt database; add --taxdump for separate taxonomy files.
  Discovery: TAFFISH_DIAMOND_DB_PATH (absolute), then personal, /usr/local/share, /opt.
  Invalid selected roots fail; analysis never downloads. Host Python 3 is needed for discovery.
  Disable discovery with TAFFISH_DIAMOND_DB_AUTO_MOUNT=0 for ordinary local files or manual binds.
  For a manual read-only bind, use the install example for your backend with '$DBROOT:/db:ro'
  instead of '$DBROOT:/db-install', and pass -d "/db/$UNIT/reference.dmnd".

More help:
  taf-diamond --help                    Wrapper usage
  taf-diamond --version                 Wrapper version
  taf-diamond diamond help              Upstream command list
  taf-diamond diamond blastp            Search options (missing input exits nonzero)
  taf-diamond diamond-db install --help Database helper options
