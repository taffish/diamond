ARG DIAMOND_VERSION=2.2.5
ARG DIAMOND_BUILD=185
ARG DIAMOND_BINARY_SHA256=5b0d592ae46bb9935458c2660bfb543fa6227e9788b44c5d9eeb84d3c2c18b10
ARG DIAMOND_SOURCE_SHA256=ca58297af1c60e02a36363f11d161a27f5bd4fed8b172cc56fab65805f37056a
ARG DIAMOND_IMAGE_PLATFORM=linux/amd64

FROM --platform=${DIAMOND_IMAGE_PLATFORM} debian:12-slim AS builder

ARG DIAMOND_VERSION
ARG DIAMOND_BUILD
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
ARG DIAMOND_BUILD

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
    diamond help | grep -F "diamond v${DIAMOND_VERSION}.${DIAMOND_BUILD}" >/dev/null; \
    diamond help | grep -F "Syntax: diamond COMMAND [OPTIONS]" >/dev/null; \
    diamond help | grep -F "blastp" >/dev/null; \
    diamond help | grep -F "linclust" >/dev/null; \
    { diamond blastp 2>&1 || true; } | grep -F "Missing parameter: database file" >/dev/null; \
    { diamond blastp 2>&1 || true; } | grep -F -- "--self" >/dev/null; \
    { diamond blastp 2>&1 || true; } | grep -F -- "--reseek-diags" >/dev/null; \
    { diamond blastp 2>&1 || true; } | grep -F -- "--reseek-xdrop" >/dev/null; \
    { diamond blastp 2>&1 || true; } | grep -F -- "--word-threshold" >/dev/null; \
    { diamond blastp 2>&1 || true; } | grep -F -- "--double-hit-window" >/dev/null; \
    { diamond linclust 2>&1 || true; } | grep -F -- "--cluster-steps" >/dev/null; \
    { diamond linclust 2>&1 || true; } | grep -F -- "--reps" >/dev/null; \
    { diamond linclust 2>&1 || true; } | grep -F -- "--single-step" >/dev/null; \
    { diamond view 2>&1 || true; } | grep -F "requires a DAA" >/dev/null; \
    ldd /usr/local/bin/diamond; \
    ! ldd /usr/local/bin/diamond | grep -F "not found"

RUN set -eux; \
    mkdir -p /tmp/diamond-check; \
    cd /tmp/diamond-check; \
    printf '>ref1\nMKTAYIAKQRQISFVKSHFSRQDILDLWIYHTQGYFPDWQNYTPGPGIRYPL\n>ref2\nGILGYTEHQVVSSDFNSDTHSLSNISVQGDLNFVVDKDLRDTFQKLTNAK\n' > ref.faa; \
    printf '>q1\nMKTAYIAKQRQISFVKSHFSRQDILDLWIYHTQGYFPDWQNYTPGPGIRYPL\n' > query.faa; \
    diamond makedb --in ref.faa -d ref --threads 1 >makedb.log 2>&1; \
    test -s ref.dmnd; \
    diamond dbinfo -d ref.dmnd > dbinfo.txt; \
    grep -F "Database" dbinfo.txt >/dev/null; \
    diamond blastp -d ref -q query.faa -o hits.tsv --threads 1 --max-target-seqs 1 --evalue 100 --outfmt 6 qseqid sseqid pident length evalue bitscore >blastp.log 2>&1; \
    test -s hits.tsv; \
    grep -F "q1" hits.tsv >/dev/null; \
    grep -F "ref1" hits.tsv >/dev/null; \
    cd /; \
    rm -rf /tmp/diamond-check

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=diamond
