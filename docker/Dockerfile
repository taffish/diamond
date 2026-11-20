# A digest locks the multi-architecture base, not registry availability. Recheck a missing digest before changing the recipe.
FROM debian:12-slim@sha256:88200866dfff7ea7f5cbcb6ec7c8a701889efe6fe859fe64d6990e4b07ea4171 AS builder
ARG DIAMOND_VERSION=2.2.9
ARG DIAMOND_COMMIT=59dab9c4b2393f7657d0480f36d8f205f5d8cfac
ARG DIAMOND_SOURCE_SHA256=9c7e71a096c2a722b2f5d8c0b17866568b58c672c702492b8e8dfbce57472d66
ARG RECORD_PATCH_SHA256=326fb1b79695f8d7fad4e3b95028a63d11e86fe92c294cdde5c4023f75fb5250
ENV DEBIAN_FRONTEND=noninteractive

# The Bookworm APT indexes roll forward. For a missing dependency, review the repository; do not bypass its signatures.
RUN set -eu; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends ca-certificates curl g++ make cmake patch zlib1g-dev libsqlite3-dev; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY docker/patches/dmnd-getseq-delimiters.patch /tmp/record.patch
WORKDIR /tmp/diamond-build
# Release archives may be withdrawn or regenerated. Match the reviewed checksum; audit any change against the recorded commit.
RUN set -eu; \
    curl -fSL --retry 5 --retry-delay 3 --retry-all-errors "https://github.com/bbuchfink/diamond/archive/refs/tags/v${DIAMOND_VERSION}.tar.gz" -o source.tar.gz; \
    echo "$DIAMOND_SOURCE_SHA256  source.tar.gz" | sha256sum -c -; \
    echo "$RECORD_PATCH_SHA256  /tmp/record.patch" | sha256sum -c -; \
    mkdir source; tar -xzf source.tar.gz -C source --strip-components=1; \
    patch --batch --forward --fuzz=0 -p1 -d source < /tmp/record.patch; \
    cmake -S source -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/opt/diamond; \
    jobs="$(getconf _NPROCESSORS_ONLN)"; if [ "$jobs" -gt 4 ]; then jobs=4; fi; \
    cmake --build build --parallel "$jobs"; cmake --install build --strip; \
    mkdir -p /opt/diamond/share/doc /opt/diamond/share/licenses; \
    cp source/README.md source/CITATION.cff source/TRADEMARKS source/src/ChangeLog /opt/diamond/share/doc/; \
    cp source/LICENSE /opt/diamond/share/licenses/DIAMOND-LICENSE; \
    cp -R source/src/lib /opt/diamond/share/licenses/vendored-source-notices; \
    cp /tmp/record.patch /opt/diamond/share/doc/dmnd-getseq-delimiters.patch; \
    { echo "upstream_version=$DIAMOND_VERSION"; echo "upstream_commit=$DIAMOND_COMMIT"; \
      echo "source_sha256=$DIAMOND_SOURCE_SHA256"; echo "record_patch_sha256=$RECORD_PATCH_SHA256"; \
      echo "source_url=https://github.com/bbuchfink/diamond/archive/refs/tags/v${DIAMOND_VERSION}.tar.gz"; \
      echo 'build=upstream CMake Release; TAFFISH .dmnd record-delimiter I/O fix; no search or clustering algorithm changes'; \
    } > /opt/diamond/share/doc/source.txt

FROM debian:12-slim@sha256:88200866dfff7ea7f5cbcb6ec7c8a701889efe6fe859fe64d6990e4b07ea4171
LABEL org.opencontainers.image.title="diamond" \
      org.opencontainers.image.source="https://github.com/taffish/diamond" \
      org.opencontainers.image.licenses="GPL-3.0-or-later AND Apache-2.0"
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH=/opt/diamond/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

# Runtime packages use the same rolling, signed Bookworm repositories as the builder.
RUN set -eu; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends ca-certificates curl python3 gzip zstd libstdc++6 zlib1g libsqlite3-0; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY --from=builder /opt/diamond /opt/diamond
COPY src/diamond_validation.py docker/diamond_transaction.py /opt/diamond/bin/
COPY docker/diamond-db.py /opt/diamond/bin/diamond-db
COPY docker/diamond-smoke.py /opt/diamond/share/test/diamond-smoke.py
COPY LICENSE /opt/diamond/share/licenses/TAFFISH-LICENSE

# Keep architecture-dependent alignments, CPU messages, formatting and scientific regressions out of image construction.
RUN set -eu; \
    chmod 0755 /opt/diamond/bin/diamond-db; \
    diamond version | grep -Fx 'diamond version 2.2.9'; \
    ldd /opt/diamond/bin/diamond > /tmp/diamond-ldd.txt; \
    if grep -F 'not found' /tmp/diamond-ldd.txt; then exit 1; fi; \
    diamond-db --version | grep -Fx 'diamond-db 2.2.9-r1'; \
    rm -f /tmp/diamond-ldd.txt

WORKDIR /work
ENV TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=diamond \
    TAFFISH_VERSION=2.2.9 \
    TAFFISH_RELEASE=1
