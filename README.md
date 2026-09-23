# taf-diamond

`taf-diamond` packages [DIAMOND](https://github.com/bbuchfink/diamond) for TAFFISH.

Package identity: tool `diamond`, command `taf-diamond`, version `2.2.8-r1`;
image `ghcr.io/taffish/diamond:2.2.8-r1`; native platform `linux/amd64`.
The wrapper is Apache-2.0; DIAMOND is GPL-3.0-or-later.

## What This App Packages

The unmodified official v2.2.8 Linux64 executable (runtime `diamond version
2.2.8`, help banner `2.2.8.188`). A thin command-mode wrapper passes arguments
to DIAMOND; the separate `diamond-db` helper prepares explicitly selected,
fixed database/taxonomy resources without intercepting searches.

Scope: protein and translated searches, database construction/inspection,
clustering and representative FASTA, self-alignment, compressed inputs/outputs,
DAA writing/viewing, and taxonomy-aware searches with matching resources.
No production databases, trained models, GPU runtime, GUI or web service are
bundled. Distributed clustering remains an upstream advanced interface; this
release does not provide cluster orchestration or claim multi-node validation.

## Changes and Migration from 2.2.7

Upstream 2.2.8 improves clustering performance and reduces its temporary disk
usage. The new `--kmer-prefilter` controls the aggressiveness of the 3-mer
prefilter during linear clustering rounds at approximate identity >=70%.
The default is 1.0; larger values can reject more near-threshold pairs, and a
negative value disables this filter. It also depends on a coverage cutoff and
is not used with `--mutual-cover`. Treat this as a scientific parameter, not
a promise of identical clusters at different values. Production performance
and clustering accuracy have not been benchmarked by this packaging task.

The former `--anchored-swipe` option is **removed upstream**: delete it from old
commands. In 2.2.5/2.2.7 it could silently yield empty default-format output;
2.2.8 instead rejects the removed option. Ordinary search remains the recommended
path. `--new-ext` is an upstream experimental extension pipeline, not a drop-in
alias: it requires `--comp-based-stats 0`, output fields without traceback, and
does not support full-matrix extension. The official 2.2.8 binary returns two
synthetic hits with `--new-ext --max-target-seqs 1`; that cap is not honored in
this path. Its upstream CMake test is commented out. **Avoid `--new-ext` for
production analysis; use ordinary search.** Boundary probes document the
behavior, not a fix or scientific qualification. Do not automatically substitute
it into old commands or assume scientific equivalence.

```sh
taf-diamond diamond blastp -d reference -q query.faa -o hits.tsv
taf-diamond diamond linclust -d proteins.faa -o clusters.tsv --reps reps.faa --approx-id 90 --kmer-prefilter 1.0
```

The 2.2.7 fix for `--reps` and full FASTA headers remains regression-tested,
as do thread consistency on a tiny fixture and the older search interfaces.
Results need not be byte-identical across algorithm releases: record the exact
version and analysis parameters. See the
[fixed upstream changelog](https://github.com/bbuchfink/diamond/blob/745cd3b275da3dfe0e4721b75420122daa7e4d07/src/ChangeLog)
and [option definitions](https://github.com/bbuchfink/diamond/blob/745cd3b275da3dfe0e4721b75420122daa7e4d07/src/basic/config.cpp).

## Installation and Command Mode

After publication:

```sh
taf update
taf install diamond 2.2.8-r1
taf-diamond --help
taf-diamond --version
taf-diamond diamond version
taf-diamond diamond help
```

Before publication, maintainers can use `taf install --from .` in this
checkout. Wrapper `--help`, `--version` and `--compile` describe TAFFISH.
The first non-option argument selects an in-container executable, so use
`taf-diamond diamond blastp ...`, not `taf-diamond blastp ...`.
DIAMOND uses `version` and `help` subcommands; do not rely on `--version`.
`taf-diamond diamond blastp` lists that command's options, then reports missing
required inputs with a nonzero exit.

## Usage, Inputs and Outputs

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
are nucleotide FASTA/FASTQ. Gzip input/output is supported. The official Linux64
binary's direct `--compress zstd` path instead writes plain text with a `.zst`
suffix in the tested official builds; do not use that option or assume the suffix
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

## Container Contents and Provenance

- `diamond`: official CPU executable, with no local algorithm patches.
- `diamond-db`: Python recipe installer/verifier.
- Python 3, curl/CA certificates, gzip, zstd and standard Debian shell tools.
- Upstream README, CITATION, TRADEMARKS, changelog, full GPL license and embedded
  vendored source notices under `/opt/diamond/share/`.
- Distribution dependency copyright notices under `/usr/share/doc/`.

The pinned Debian 12 slim base has a separate download/builder stage. Runtime
has no compiler, build tree or downloaded source archives; apt caches are
removed in the installing layer. Original vendored files are retained as legal
notices because several libraries embed their license in source headers.
The official binary's runtime library closure is checked with `ldd`; upstream
build-time BLAST/zlib/zstd integration is not a requirement for external BLAST
executables during the packaged, tested core operations. This is provenance of
the released binary, not a claim of bit-reproducibly rebuilding upstream's
compiler toolchain.

Fixed identities in `/opt/diamond/share/doc/source.txt`:

- upstream commit: `745cd3b275da3dfe0e4721b75420122daa7e4d07`
- binary SHA256: `33a765d192ae4f5b388f15fe2e7c23d3aaea0f9e3f6872efe8c324aec261fbc7`
- source SHA256: `a9cc37bd955fa7ed25447278a0b4f97e7036a9abd64f60e6565a56c28219c54c`

## Backend Usage and Capability Matrix

| Capability | Docker | Podman | Apptainer |
| --- | --- | --- | --- |
| Native Linux runtime | amd64 | amd64 | x86_64 Linux, read-only SIF |
| arm64 host | Requires configured amd64 emulation | Requires configured amd64 emulation | This amd64 package cannot run natively; use Docker/Podman emulation |
| Select backend | `TAFFISH_CONTAINER_BACKEND=docker` | `TAFFISH_CONTAINER_BACKEND=podman` | `TAFFISH_CONTAINER_BACKEND=apptainer` |
| Explicit writable resource install | `-v ROOT:/db-install`, matching UID/GID | `-v ROOT:/db-install`, keep-id | `--bind ROOT:/db-install`, caller UID |
| Read-only resource reuse | `-v ROOT:/db:ro` | `-v ROOT:/db:ro` | `--bind ROOT:/db:ro` |

The wrapper already requests `--platform linux/amd64` for Docker/Podman.
Upstream source has other architecture paths, but this release deliberately
retains the official Linux64 asset scheme; it does not declare native arm64.
No GUI/GPU/device/port flags are needed. Docker/Podman optional run policy uses
`TAFFISH_DOCKER_RUN_ARGS`/`TAFFISH_PODMAN_RUN_ARGS`; Apptainer uses
`TAFFISH_APPTAINER_RUN_ARGS`. Commands for each backend appear in installed help.

## Reusable Resources: Explicit Recipe + Shared Root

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

TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="--user $(id -u):$(id -g) -v $DBROOT:/db-install" taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed --dry-run
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="--userns keep-id -v $DBROOT:/db-install" taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed --dry-run
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind $DBROOT:/db-install" taf-diamond diamond-db install --recipe recipe.json --db-root /db-install --rights-reviewed --dry-run
```

Review the plan and remove `--dry-run` to explicitly download/build. Add
`--source-dir sources` to import already-acquired files offline, with the same
size/hash checks. `--reserve-gb` defaults to 10 GiB beyond download bytes;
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

```sh
UNIT=selected-proteins--FIXED_RELEASE
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v $DBROOT:/db:ro" taf-diamond diamond blastp -d "/db/$UNIT/reference.dmnd" -q query.faa -o hits.tsv
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v $DBROOT:/db:ro" taf-diamond diamond blastp -d "/db/$UNIT/reference.dmnd" -q query.faa -o hits.tsv
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind $DBROOT:/db:ro" taf-diamond diamond blastp -d "/db/$UNIT/reference.dmnd" -q query.faa -o hits.tsv
```

With the same bind, use `taf-diamond diamond-db verify --db-root /db --id "$UNIT"`.
Add `--taxdump "/db/$UNIT"` for a separate taxonomy lookup when needed.
The selected policy is **explicit path + shared root**, not automatic discovery
or argument injection: there is no hidden home/site search priority. Override by
changing `DBROOT`, its actual bind and `-d`; disable exposure by omitting that
bind. Missing requested members fail, never silently search another root or
download. Resolve host symlinks to a physical directory before binding it.
For spaces in host roots, preserve literal quoting in the backend run-argument
string as well as in wrapper arguments.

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

## GUI and Other Boundaries

Intake includes the release's CMake/entrypoint and recommended installation,
not just executable names. DIAMOND is a C++ CLI, with no GUI extra, plugin
entrypoint or bundled interactive viewer. [MEGAN CE](https://github.com/husonlab/megan-ce)
is a separate Java analysis application with its own database/licensing and
lifecycle, consuming DIAMOND outputs; Galaxy is an external workflow host.
They are not launched by this wrapper, and no MEGAN/Galaxy GUI, service or
port availability is implied. Use their separately installed applications for
downstream interactive analysis. Development-only upstream EXTRA commands are
not supplied by the official release binary.

## Testing

The manifest contains 12 command-existence and 11 independent test commands:
provenance, identity, interfaces, tiny build-time search, protein/gzip/zstd/DAA,
translated FASTA/FASTQ, clustering/full representatives/thread consistency,
self-search, taxonomy, resource integrity, and the removed-option/new-extension
migration boundary. Each test uses a fresh offline container and unique temporary data.

The current 2.2.8-r1 candidate passed 115 exact checks on native x86_64 Linux:
Docker and Podman normal/read-only roots plus an actual read-only Apptainer SIF
from the same OCI. These include explicit upstream limitation receipts, not
claims that experimental `--new-ext` or direct zstd behavior was repaired.
Three generated-wrapper runs passed 105 checks, including literal quoted paths,
ordinary-user outputs, read-only input/database binds and writable installation.

A synthetic root-owned database was installed once and reused by ordinary users
on all three backends, with write denial and a second numeric UID checked.
Those 19 functional/permission and 14 exact cleanup checks passed. Each backend
also passed interrupted HTTPS/Range resumption and visible original-exit-code
failure tests (six supplemental checks). No real system database directory was
changed. These are engineering fixtures, not production database or scientific
accuracy validation. Native arm64 is not declared.

On an ARM64 Mac, Podman passed 37 additional AMD64-emulated wrapper checks on
the same OCI. Docker's emulated run passed its first 12 checks, then the host
Docker Desktop engine became unavailable; that combination is **not separately
validated**, not PASS. Use the tested Podman emulation or native x86_64 Linux.
This host-engine failure does not replace or negate native Linux Docker evidence;
no native arm64 or ARM Apptainer support is claimed.

The final native amd64 image is 157,706,252 bytes (about 150 MiB); DIAMOND,
helpers and retained upstream notices occupy about 30 MiB, Python about 27 MiB.
No compiler, downloaded source archive, apt package cache or runtime Python
bytecode cache is required. Debian legal notices remain in the image.
Build-time checks use stable help/version, library closure and a tiny search,
not pager/terminal rendering or the complete runtime regression suite.
See `release.md` and the Hub maintenance handoff for this candidate's receipts.

## License and Citation

TAFFISH packaging: Apache-2.0. Bundled DIAMOND: GPL-3.0-or-later; retain upstream
and vendored notices when redistributing. Debian dependencies retain their own
licenses. Resource licenses and access rights remain separate.

Cite Buchfink, Reuter and Drost, *Sensitive protein alignments at tree-of-life
scale using DIAMOND*, Nature Methods (2021),
[doi:10.1038/s41592-021-01101-x](https://doi.org/10.1038/s41592-021-01101-x).
For DeepClust, see Buchfink and colleagues, *Clustering the protein universe
of life using DIAMOND DeepClust*, Nature Methods (2026),
[doi:10.1038/s41592-026-03030-z](https://doi.org/10.1038/s41592-026-03030-z).
