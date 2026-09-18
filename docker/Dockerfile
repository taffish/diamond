ARG DIAMOND_IMAGE_PLATFORM=linux/amd64
FROM --platform=${DIAMOND_IMAGE_PLATFORM} debian:12-slim@sha256:88200866dfff7ea7f5cbcb6ec7c8a701889efe6fe859fe64d6990e4b07ea4171 AS builder
ARG DIAMOND_VERSION=2.2.7
ARG DIAMOND_COMMIT=97f76db2a312154b18bc3c89b08fbc04030c1a29
ARG DIAMOND_BINARY_SHA256=9f48f49033c2568c3e56155419ecf4d168f68496bbd7ad54ade035b736321f8d
ARG DIAMOND_SOURCE_SHA256=e950fde217b4047e6a631e20b9c2bed602ee3dae435714cc00e6771876754422
ENV DEBIAN_FRONTEND=noninteractive

RUN set -eu; \
    for attempt in 1 2 3 4 5; do \
      if apt-get -o Acquire::Retries=5 update && \
         apt-get -o Acquire::Retries=5 install -y --no-install-recommends ca-certificates curl; then break; fi; \
      if [ "$attempt" = 5 ]; then exit 1; fi; \
      rm -rf /var/lib/apt/lists/*; sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

WORKDIR /tmp/build
RUN set -eux; \
    curl -fSL --retry 5 --retry-delay 3 --retry-all-errors \
      "https://github.com/bbuchfink/diamond/releases/download/v${DIAMOND_VERSION}/diamond-linux64.tar.gz" -o binary.tar.gz; \
    echo "${DIAMOND_BINARY_SHA256}  binary.tar.gz" | sha256sum -c -; \
    mkdir binary; tar -xzf binary.tar.gz -C binary; \
    install -Dm0755 binary/diamond /opt/diamond/bin/diamond; \
    curl -fSL --retry 5 --retry-delay 3 --retry-all-errors \
      "https://github.com/bbuchfink/diamond/archive/refs/tags/v${DIAMOND_VERSION}.tar.gz" -o source.tar.gz; \
    echo "${DIAMOND_SOURCE_SHA256}  source.tar.gz" | sha256sum -c -; \
    mkdir source; tar -xzf source.tar.gz -C source --strip-components=1; \
    mkdir -p /opt/diamond/share/doc /opt/diamond/share/licenses; \
    cp source/README.md source/CITATION.cff source/TRADEMARKS source/src/ChangeLog /opt/diamond/share/doc/; \
    cp source/LICENSE /opt/diamond/share/licenses/DIAMOND-LICENSE; \
    cp -R source/src/lib /opt/diamond/share/licenses/vendored-source-notices; \
    { \
      echo "upstream_version=${DIAMOND_VERSION}"; \
      echo "upstream_commit=${DIAMOND_COMMIT}"; \
      echo "binary_sha256=${DIAMOND_BINARY_SHA256}"; \
      echo "source_sha256=${DIAMOND_SOURCE_SHA256}"; \
      echo "binary_url=https://github.com/bbuchfink/diamond/releases/download/v${DIAMOND_VERSION}/diamond-linux64.tar.gz"; \
      echo "source_url=https://github.com/bbuchfink/diamond/archive/refs/tags/v${DIAMOND_VERSION}.tar.gz"; \
      echo 'build=unmodified official Linux amd64 executable; no local algorithm patches'; \
    } > /opt/diamond/share/doc/source.txt

FROM --platform=${DIAMOND_IMAGE_PLATFORM} debian:12-slim@sha256:88200866dfff7ea7f5cbcb6ec7c8a701889efe6fe859fe64d6990e4b07ea4171
LABEL org.opencontainers.image.title="diamond" \
      org.opencontainers.image.source="https://github.com/taffish/diamond" \
      org.opencontainers.image.licenses="GPL-3.0-or-later AND Apache-2.0"
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH=/opt/diamond/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

RUN set -eu; \
    for attempt in 1 2 3 4 5; do \
      if apt-get -o Acquire::Retries=5 update && \
         apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
           ca-certificates curl python3 gzip zstd libstdc++6; then break; fi; \
      if [ "$attempt" = 5 ]; then exit 1; fi; \
      rm -rf /var/lib/apt/lists/*; sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY --from=builder /opt/diamond /opt/diamond
COPY docker/diamond-db.py /opt/diamond/bin/diamond-db
COPY docker/diamond-smoke.py /opt/diamond/share/test/diamond-smoke.py
COPY LICENSE /opt/diamond/share/licenses/TAFFISH-LICENSE

RUN set -eux; \
    chmod 0755 /opt/diamond/bin/diamond-db; \
    diamond version | grep -Fx 'diamond version 2.2.7'; \
    diamond help | grep -F 'diamond v2.2.7.187'; \
    ldd /opt/diamond/bin/diamond > /tmp/diamond-ldd.txt; \
    if grep -F 'not found' /tmp/diamond-ldd.txt; then exit 1; fi; \
    python3 /opt/diamond/share/test/diamond-smoke.py buildtime; \
    rm -f /tmp/diamond-ldd.txt

WORKDIR /work
ENV TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=diamond \
    TAFFISH_VERSION=2.2.7 \
    TAFFISH_RELEASE=1
