# DIAMOND

DIAMOND searches protein databases with protein or translated DNA queries and can also cluster protein sequences.

DIAMOND is developed by the [DIAMOND project](https://github.com/bbuchfink/diamond). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `diamond` · `2.2.9-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/diamond/2.2.9-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/diamond) and [GHCR](https://github.com/taffish/diamond/pkgs/container/diamond).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

DIAMOND 2.2.9 provides `diamond` for protein and translated searches, database creation and clustering. Name `diamond-db` after the launcher to manage separate reference data. This helper can download resources or install from local files. Searches use local data.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install diamond 2.2.9-r1
```

## Quick Start

Run from a writable directory with the protein FASTA `proteins.faa` and no existing `reference.dmnd` file.

```sh
taf-diamond-v2.2.9-r1 diamond makedb --in proteins.faa -d reference --threads 8
```

Look for the new DIAMOND database `reference.dmnd`. The command builds the database without searching it.

## Usage

### Changes from 2.2.8-r1

- `makedb --append` adds records to a **writable** database. Keep the original
  FASTA and an independent database backup. For immutable shared references,
  prepare a new version instead. For project files, for example:
  `cp reference.dmnd next.dmnd`, then
  `taf-diamond diamond makedb --append --in more.faa -d next.dmnd`.
- Upstream added recovery for shared-directory linear clustering. To checkpoint
  a local test run, use `linclust --parallel-tmpdir checkpoint --single-step`
  along with your ordinary input, output and clustering options. On interruption,
  stop **all** workers first, leave the directory intact, and run
  `taf-diamond diamond recover --parallel-tmpdir checkpoint` from the original
  working directory. Then restart the original clustering command without
  `--single-step`; `recover` alone does not finish the analysis. Use simple
  filenames without whitespace in recorded arguments for this workflow.
  This is not a cluster scheduler or a multi-node deployment guarantee.
- The experimental `--new-ext` is no longer accepted. Remove it and
  `--anchored-swipe` from old scripts; neither is an alias for ordinary search.
  Other upstream changes are in the [fixed changelog](https://github.com/bbuchfink/diamond/blob/59dab9c4b2393f7657d0480f36d8f205f5d8cfac/src/ChangeLog).
- In the unmodified official 2.2.8 and 2.2.9 binaries, `getseq` can append
  a spurious residue to FASTA records read from a `.dmnd` database. This
  package builds from source with [one I/O patch](docker/patches/dmnd-getseq-delimiters.patch):
  the database field reader consumes, but does not copy, the format's delimiters.
  Nothing trims valid terminal residues. The patch does not modify database
  writing, search, scoring, masking, thresholds, or clustering algorithms.
  Re-export from a trusted database or original FASTA if you need an exact
  sequence from an older export; **do not strip the last letter by hand**.

### Installation and Command Mode

Install this release from TAFFISH Hub:

```sh
taf update
taf install diamond 2.2.9-r1
taf-diamond --help
taf-diamond --version
taf-diamond diamond version
taf-diamond diamond help
```

For local testing, maintainers can use `taf install --from .` in this
checkout. Wrapper `--help`, `--version` and `--compile` describe TAFFISH.
The first non-option argument selects an in-container executable, so use
`taf-diamond diamond blastp ...`, not `taf-diamond blastp ...`.
DIAMOND uses `version` and `help` subcommands; do not rely on `--version`.
`taf-diamond diamond blastp` lists that command's options, then reports missing
required inputs with a nonzero exit.

### Usage, Inputs and Outputs

```sh
taf-diamond diamond makedb --in proteins.faa -d reference --threads 8
taf-diamond diamond blastp -d reference -q query.faa -o hits.tsv --threads 8
taf-diamond diamond blastx -d reference -q reads.fq.gz -o translated.tsv --threads 8
taf-diamond diamond linclust -d proteins.faa -o clusters.tsv --reps reps.faa --threads 8
taf-diamond diamond cluster -d proteins.faa -o clusters.tsv --threads 8
taf-diamond diamond countdistinct --in proteins.faa
taf-diamond diamond blastp -d reference --self -o self.tsv
taf-diamond diamond dbinfo -d reference.dmnd
taf-diamond diamond getseq -d reference.dmnd -o extracted.faa
taf-diamond diamond blastp -d reference -q query.faa -a matches
taf-diamond diamond view -a matches.daa -o viewed.tsv
```

References are protein FASTA; `blastp` queries are proteins, `blastx` queries
are nucleotide FASTA/FASTQ. Gzip input/output is supported. As in the upstream default build,
direct `--compress zstd` is not enabled; a `.zst` filename may contain plain text; do not use that option or assume the suffix
proves compression. Direct zstd input is not promised either. Use the separately
packaged `zstd` executable, whose real compression/magic bytes and round trip are
tested, or use `--compress 1` for upstream gzip output:

```sh
taf-diamond diamond blastp -d reference -q query.faa -o hits.tsv
taf-diamond zstd hits.tsv -o hits.tsv.zst
taf-diamond zstd -d query.faa.zst -o query.faa
```

A `.dmnd` is a reusable sequence database; `.daa` is an alignment
archive for later conversion. Default tabular output has query/subject IDs,
percent identity, alignment length, mismatches, gap openings, query/subject
coordinates, E-value and bit score. Clustering writes membership TSV and,
with `--reps`, representative FASTA. Use new output paths: upstream output
options can overwrite files. Set `--threads` and clustering `-M` to suit
available CPU/RAM; performance on production-scale data is not tested here.

For paths containing spaces, TAFFISH command-mode shell reconstruction requires
literal quotes inside the argument:

```sh
taf-diamond diamond blastp -d reference -q "'reads/query 1.faa'" -o "'results/hits 1.tsv'"
```

Use matching accession-to-taxid mapping and nodes/names when constructing
taxonomy-enabled databases. A different reference release or taxonomy mapping
can change scientific results; resource preparation never chooses them for you.

### TAFFISH help

```sh
taf-diamond-v2.2.9-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/diamond/2.2.9-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

Protein FASTA is the source for a reusable `.dmnd` database. Search results can be tabular hits or a `.daa` alignment archive. Clustering produces a membership table and, optionally, representative sequences in FASTA format.

## Technical Details

Release: [v2.2.9-r1](https://github.com/taffish/diamond/tree/v2.2.9-r1) · [Package manifest](https://github.com/taffish/diamond/blob/1285a6f03f096657fd65479e0263f5ebfa3174b0/taffish.toml) · Image: `ghcr.io/taffish/diamond:2.2.9-r1`

<details>
<summary>Package overview</summary>

[DIAMOND 2.2.9](https://github.com/bbuchfink/diamond/releases/tag/v2.2.9) for TAFFISH.
Tool `diamond`, wrapper `taf-diamond`, package `2.2.9-r1`, image
`ghcr.io/taffish/diamond:2.2.9-r1`. Linux amd64 and arm64 use the same pinned
source and packaging patch. Docker/Podman select their native image. The
shared resource helper is optional; local search does not download anything.

</details>

<details>
<summary>Build, provenance and backends</summary>

Upstream commit: `59dab9c4b2393f7657d0480f36d8f205f5d8cfac`.
Source archive SHA256: `9c7e71a096c2a722b2f5d8c0b17866568b58c672c702492b8e8dfbce57472d66`.
The source, its checksum, the exact [patch](docker/patches/dmnd-getseq-delimiters.patch)
and the [Dockerfile](docker/Dockerfile) identify the build. Use the same default
upstream CMake Release options for both architectures. The runtime has DIAMOND,
Python 3, `diamond-db`, curl with CA certificates, gzip and zstd, without the
compiler or build tree. Patch and build identity are in `/opt/diamond/share/doc/`,
with upstream GPL and vendored notices in `/opt/diamond/share/licenses/`.
The base digest and upstream checksum are fixed; Debian package indexes and
GitHub asset availability may change. Do not bypass checks to rebuild.

| Backend | Native validation target | Writable preparation | Ordinary reuse |
| --- | --- | --- | --- |
| Docker | Linux amd64 / arm64 | Bind the installer-owned root; use matching UID/GID | Discovered root, read-only |
| Podman | Linux amd64 / arm64 | Bind the root with `--userns keep-id` | Discovered root, read-only |
| Apptainer | x86_64 Linux, read-only SIF | Bind the root; runs as caller | Discovered root, read-only |

Select a backend with `TAFFISH_CONTAINER_BACKEND=docker`, `podman`, or
`apptainer`. Their run-argument variables are shown below. No ports, display,
GPU devices, or external services are required.

</details>

<details>
<summary>Reusable Resources: Explicit Recipe + Shared Root</summary>

Resource units are a pinned protein FASTA (optionally with matching taxonomy),
a prebuilt database, or selected taxonomy files—not an entire evolving
NR/UniProt/UniRef family. A recipe fixes one selected unit's ID/version, exact
URLs, byte sizes, SHA256, attribution and license notice. Nothing downloads
implicitly during analysis; no default `all` catalog download is provided.

Choose a release-specific file from the provider's official distribution
([UniProt releases](https://www.uniprot.org/help/regular_downloads),
[NCBI taxonomy](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/)). Obtain its actual
size and SHA256 from trusted provenance or a reviewed local acquisition,
and record the precise resource release/date. A mutable URL is never sufficient:
changed content fails checksum verification. This helper accepts explicit
recipes rather than pretending that one universal catalog describes every
scientific reference selection.

Example schema (replace every placeholder before use; sizes are bytes):

```json
{
  "schema": "taffish.diamond.recipe.v1",
  "id": "selected-proteins",
  "version": "FIXED_RELEASE",
  "source": "Official release URL and required attribution",
  "license": "Full applicable resource permission/attribution notice",
  "files": [
    {
      "name": "proteins.faa.gz",
      "url": "https://PROVIDER/FIXED_RELEASE/proteins.faa.gz",
      "size": 123456,
      "sha256": "REPLACE_WITH_64_LOWERCASE_HEX_DIGITS"
    }
  ],
  "makedb": {"input": "proteins.faa.gz"}
}
```

For taxonomy, add exact mapping and taxonomy files to `files`; a tar archive
can specify `"extract": ["nodes.dmp", "names.dmp"]`. Only these named regular
members are extracted, not arbitrary paths. Add `taxonmap`, `taxonnodes`
and `taxonnames` filenames to `makedb`. Without `makedb`, the helper simply
installs fixed files, including a prebuilt `database.dmnd`; verify its format
separately with `diamond dbinfo`. Generated `reference.dmnd` and governance
filenames are reserved. Names are short ASCII IDs; no path traversal or silent
schema extensions are accepted.

Standard roots:

- Personal: `$HOME/.local/share/taffish/databases/diamond`.
- Site: `/usr/local/share/taffish/databases/diamond` or
  `/opt/taffish/databases/diamond`.
- Members: `ROOT/recipe-id--version/`, each with full inventory, recipe,
  resource notice, `manifest.json` and a verified `READY` digest.

The installer must own the existing physical root, which must not be
group/world-writable. Members use 0755 directories and 0644 files; parents must
be traversable by intended readers. Cache/lock/staging remain private. Do not
use this public-read profile for restricted or sensitive data without a
separately authorized storage/access design.

Create your personal root, or have the administrator create a site root.
Then use exactly one matching backend setup from the following:

```sh
DBROOT="$HOME/.local/share/taffish/databases/diamond"
mkdir -p "$DBROOT"

TAFFISH_DIAMOND_DB_AUTO_MOUNT=0 TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="--user $(id -u):$(id -g) -v '$DBROOT:/db-install'" taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed --dry-run
TAFFISH_DIAMOND_DB_AUTO_MOUNT=0 TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="--userns keep-id -v '$DBROOT:/db-install'" taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed --dry-run
TAFFISH_DIAMOND_DB_AUTO_MOUNT=0 TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind '$DBROOT:/db-install'" taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed --dry-run
```

Review the plan and remove `--dry-run` to explicitly download/build. Add
`--source-dir sources` to import already-acquired files offline, with the same
size/hash checks. `--reserve-gb` defaults to 10 GiB beyond input staging and uncached download bytes;
increase it for expanded taxonomy, database construction and large temporary
files. The helper checks initial space and each taxonomy extraction, but cannot
predict every upstream makedb allocation. Interrupted network transfers retain
private SHA-addressed partials; retry the same recipe to resume. A completed,
identical, fully verified member is reused; a changed recipe needs a new version.

For administrator-once setup, run the same installation under the authorized
administrator account using a site root (Docker user 0:0 only when intentionally
performing that administrative install). Ordinary accounts then use the
read-only commands below, with no sudo or download. The app does not silently
elevate privileges or change system directories.

Site ownership/permission guarantees are qualified on native Linux. Desktop VM
shared filesystems can present modes differently from macOS; audit permissions
inside the selected engine as well as on the host, and retain read-only binds.
For example, a file changed to 0666 on macOS may still appear as 0644 inside
Docker Desktop. Automatic discovery checks the actual host; a manual in-container
verify alone cannot attest to host sharing permissions on Desktop.

Analysis checks the selected physical root and its **entire** visible library
against recipes, inventories and checksums, then exposes it read-only at
`/resources/diamond`. It never injects `-d` or downloads a missing file.
Selection order: explicit absolute `TAFFISH_DIAMOND_DB_PATH`, personal root,
`/usr/local/share/taffish/databases/diamond`, then `/opt/taffish/databases/diamond`.
The first existing but invalid root fails; there is no silent fallback.
A valid root symlink is resolved to its physical directory. Dangling links or
symlink payloads are rejected. This host-side verification needs Python 3 and
reads all selected resources; for workflows not using the library, set
`TAFFISH_DIAMOND_DB_AUTO_MOUNT=0`. Use that same setting during installation
or deliberate manual binds, especially with an empty/incomplete default root.

```sh
UNIT=selected-proteins--FIXED_RELEASE
taf-diamond diamond-db list --db-root /resources/diamond
taf-diamond diamond-db verify --db-root /resources/diamond --id "$UNIT"
taf-diamond diamond blastp -d "/resources/diamond/$UNIT/reference.dmnd" -q query.faa -o hits.tsv
```

A prebuilt member uses its supplied filename, not necessarily `reference.dmnd`.
Use `--taxdump "/resources/diamond/$UNIT"` for matching separate taxonomy files.
For a verified manual read-only bind (for example without host Python), set:

```sh
export TAFFISH_DIAMOND_DB_AUTO_MOUNT=0
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v '$DBROOT:/db:ro'" taf-diamond diamond-db verify --db-root /db --id "$UNIT"
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v '$DBROOT:/db:ro'" taf-diamond diamond-db verify --db-root /db --id "$UNIT"
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind '$DBROOT:/db:ro'" taf-diamond diamond-db verify --db-root /db --id "$UNIT"
unset TAFFISH_DIAMOND_DB_AUTO_MOUNT
```

Use the same bind with `-d "/db/$UNIT/reference.dmnd"` for analysis. Quote both
shell layers for spaces in the host root (the inner single quotes are literal);
choose a path without bind separators, colons or commas, or literal single quotes
when using these copyable examples.

Installation locks prevent concurrent cooperating installers. A complete member
is staged, checked, then atomically promoted without overwriting an existing ID.
The manifest is an integrity record, not a signature against a malicious owner.
After abrupt termination, inspect the exact lock/stage/partial and ensure no
installer is alive before manually quarantining that exact object. There is no
`--force`, automatic deletion of another install, or power-loss durability claim.
A damaged existing member is rejected; preserve it for diagnosis and install a
fresh version/root. Empty private cache directories can remain for later reuse.

Resource rights are separate from software rights. UniProt copyrightable data
uses [CC-BY-4.0](https://www.uniprot.org/help/license); preserve attribution and
review other applicable restrictions. [NCBI policies](https://www.ncbi.nlm.nih.gov/home/about/policies/)
describe public molecular data access but do not waive third-party rights.
`--rights-reviewed` is an explicit user attestation for the selected files and
intended site sharing, not a license grant. Login/individual-license resources
must use an authorized acquisition and are not made publicly shareable by this
helper. No complete NR/UniRef/production taxonomy download is claimed validated.

</details>

<details>
<summary>GUI and Other Boundaries</summary>

Intake includes the release's CMake/entrypoint and recommended installation,
not just executable names. DIAMOND is a C++ CLI, with no GUI extra, plugin
entrypoint or bundled interactive viewer. [MEGAN CE](https://github.com/husonlab/megan-ce)
is a separate Java analysis application with its own database/licensing and
lifecycle, consuming DIAMOND outputs; Galaxy is an external workflow host.
They are not launched by this wrapper, and no MEGAN/Galaxy GUI, service or
port availability is implied. Use their separately installed applications for
downstream interactive analysis. Development-only upstream EXTRA commands are
not supplied by the official release binary.

</details>

<details>
<summary>Verification boundary</summary>

Runtime checks compare complete exported titles and residues, including genuine
terminal Y residues, wrap boundaries, selected records and appended databases.
Separate checks exercise ordinary searches, translated inputs, representative
FASTA, DAA, gzip/zstd boundaries, checkpoint/resume, and optional small
checksummed resource libraries. Large reference downloads, performance,
scientific accuracy and multi-node deployments are outside this acceptance.
The Docker build itself checks stable version and library availability; the
functional checks run against the built images.

The generated wrapper was tested natively on x86_64 Linux with Docker, Podman
and Apptainer, and on ARM64 with Docker and Podman. Docker reports 140.3 MB for
the amd64 image (157.7 MB for 2.2.8-r1) and 161.5 MB for arm64. These are
uncompressed image sizes, not download sizes.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: GPL-3.0-or-later.

TAFFISH packaging: Apache-2.0. Bundled DIAMOND: GPL-3.0-or-later; retain upstream
and vendored notices when redistributing. Debian dependencies retain their own
licenses. Resource licenses and access rights remain separate.

Cite Buchfink, Reuter and Drost, *Sensitive protein alignments at tree-of-life
scale using DIAMOND*, Nature Methods (2021),
[doi:10.1038/s41592-021-01101-x](https://doi.org/10.1038/s41592-021-01101-x).
For DeepClust, see Buchfink and colleagues, *Clustering the protein universe
of life using DIAMOND DeepClust*, Nature Methods (2026),
[doi:10.1038/s41592-026-03030-z](https://doi.org/10.1038/s41592-026-03030-z).

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
