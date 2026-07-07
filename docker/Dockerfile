ARG DIAMOND_VERSION=2.2.3
ARG DIAMOND_BINARY_SHA256=bd75ff7c089debc1c2a7ed1bce4f7bc43e8f7a52d02cdc5aa7be2df70ae03d14
ARG DIAMOND_SOURCE_SHA256=6199f96b294adcc2f4fde72deaa5757cb5b4ab4657c0d84c866047a70031742e
ARG DIAMOND_IMAGE_PLATFORM=linux/amd64

FROM --platform=${DIAMOND_IMAGE_PLATFORM} debian:12-slim AS builder

ARG DIAMOND_VERSION
ARG DIAMOND_BINARY_SHA256
ARG DIAMOND_SOURCE_SHA256

ENV DEBIAN_FRONTEND=noninteractive

RUN set -eux; \
    for attempt in 1 2 3 4 5; do \
      if apt-get -o Acquire::Retries=5 update && \
        apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
          ca-certificates \
          curl \
          tar; then \
        break; \
      fi; \
      if [ "$attempt" = 5 ]; then exit 1; fi; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

WORKDIR /tmp/build

RUN set -eux; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      "https://github.com/bbuchfink/diamond/releases/download/v${DIAMOND_VERSION}/diamond-linux64.tar.gz" \
      -o diamond-linux64.tar.gz; \
    echo "${DIAMOND_BINARY_SHA256}  diamond-linux64.tar.gz" | sha256sum -c -; \
    mkdir binary; \
    tar -xzf diamond-linux64.tar.gz -C binary; \
    install -D -m 0755 binary/diamond /opt/diamond/bin/diamond; \
    /opt/diamond/bin/diamond version | grep -Fx "diamond version ${DIAMOND_VERSION}" >/dev/null; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      "https://github.com/bbuchfink/diamond/archive/refs/tags/v${DIAMOND_VERSION}.tar.gz" \
      -o diamond-source.tar.gz; \
    echo "${DIAMOND_SOURCE_SHA256}  diamond-source.tar.gz" | sha256sum -c -; \
    mkdir source; \
    tar -xzf diamond-source.tar.gz -C source --strip-components=1; \
    mkdir -p \
      /opt/diamond/share/doc/diamond \
      /opt/diamond/share/licenses/diamond; \
    cp source/README.md source/CITATION.cff source/TRADEMARKS source/src/ChangeLog /opt/diamond/share/doc/diamond/; \
    cp source/LICENSE /opt/diamond/share/licenses/diamond/LICENSE

FROM --platform=${DIAMOND_IMAGE_PLATFORM} debian:12-slim

LABEL maintainer="taffish@163.com"

ARG DIAMOND_VERSION

ENV DEBIAN_FRONTEND=noninteractive

RUN set -eux; \
    for attempt in 1 2 3 4 5; do \
      if apt-get -o Acquire::Retries=5 update && \
        apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
          ca-certificates; then \
        break; \
      fi; \
      if [ "$attempt" = 5 ]; then exit 1; fi; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/diamond/bin/diamond /usr/local/bin/diamond
COPY --from=builder /opt/diamond/share/doc/diamond/ /usr/local/share/doc/diamond/
COPY --from=builder /opt/diamond/share/licenses/diamond/ /usr/local/share/licenses/diamond/

RUN set -eux; \
    command -v diamond; \
    diamond version | grep -Fx "diamond version ${DIAMOND_VERSION}" >/dev/null; \
    diamond help | grep -F "Syntax: diamond COMMAND [OPTIONS]" >/dev/null; \
    diamond help | grep -F "blastp" >/dev/null; \
    diamond help | grep -F "linclust" >/dev/null; \
    { diamond blastp 2>&1 || true; } | grep -F "Missing parameter: database file" >/dev/null; \
    { diamond linclust 2>&1 || true; } | grep -F -- "--cluster-steps" >/dev/null; \
    { diamond linclust 2>&1 || true; } | grep -F -- "--reps" >/dev/null; \
    { diamond view 2>&1 || true; } | grep -F "requires a DAA" >/dev/null; \
    ldd /usr/local/bin/diamond; \
    ! ldd /usr/local/bin/diamond | grep -F "not found"

RUN set -eux; \
    mkdir -p /tmp/diamond-check; \
    cd /tmp/diamond-check; \
    printf '>ref1\nMKTAYIAKQRQISFVKSHFSRQDILDLWIYHTQGYFPDWQNYTPGPGIRYPL\n>ref2\nGILGYTEHQVVSSDFNSDTHSLSNISVQGDLNFVVDKDLRDTFQKLTNAK\n' > ref.faa; \
    printf '>q1\nMKTAYIAKQRQISFVKSHFSRQDILDLWIYHTQGYFPDWQNYTPGPGIRYPL\n' > query.faa; \
    diamond makedb --in ref.faa -d ref --threads 1 >/tmp/diamond-makedb.log 2>&1; \
    test -s ref.dmnd; \
    diamond dbinfo -d ref.dmnd > dbinfo.txt; \
    grep -F "Database" dbinfo.txt >/dev/null; \
    diamond blastp -d ref -q query.faa -o hits.tsv --threads 1 --max-target-seqs 1 --evalue 100 --outfmt 6 qseqid sseqid pident length evalue bitscore >/tmp/diamond-blastp.log 2>&1; \
    test -s hits.tsv; \
    grep -F "q1" hits.tsv >/dev/null; \
    grep -F "ref1" hits.tsv >/dev/null; \
    diamond blastp -d ref -q query.faa -o hits-zstd.tsv.zst --compress zstd --threads 1 --max-target-seqs 1 --evalue 100 --outfmt 6 qseqid sseqid >/tmp/diamond-zstd.log 2>&1; \
    test -s hits-zstd.tsv.zst; \
    diamond blastp -d ref -q query.faa -a matches --threads 1 --max-target-seqs 1 --evalue 100 >/tmp/diamond-daa.log 2>&1; \
    test -s matches.daa; \
    diamond view -a matches.daa -o view.tsv >/tmp/diamond-view.log 2>&1; \
    test -s view.tsv; \
    grep -F "q1" view.tsv >/dev/null; \
    grep -F "ref1" view.tsv >/dev/null; \
    printf '>dna1\nATGAAAACCGCTTACATTGCTAAACAAAGACAAATTTCCTTCGTGAAATCCCATTTC\n' > dna.fa; \
    diamond blastx -d ref -q dna.fa -o blastx.tsv --threads 1 --min-orf 1 --max-target-seqs 1 --evalue 100 --outfmt 6 qseqid sseqid >/tmp/diamond-blastx.log 2>&1; \
    grep -F "dna1" blastx.tsv >/dev/null; \
    diamond linclust -d ref.faa -o clusters.tsv --reps reps.faa --threads 1 --approx-id 90 -M 128M >/tmp/diamond-linclust.log 2>&1; \
    test -s clusters.tsv; \
    test -s reps.faa; \
    grep -F "ref1" clusters.tsv >/dev/null; \
    grep -F ">ref1" reps.faa >/dev/null; \
    cd /; \
    rm -rf /tmp/diamond-check

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=diamond
