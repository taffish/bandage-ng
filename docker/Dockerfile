# syntax=docker/dockerfile:1.7

# Fixed base/source digests detect content changes, not permanent availability.
# Debian's live APT repositories below can change dependency versions or retire
# packages. On failure, re-check the official repository and create a successor;
# do not silently replace digests or claim a permanently reproducible snapshot.
# The fixed source and noVNC/websockify archives have the same retention
# boundary. Verify any newly obtained bytes before changing a pinned checksum.

ARG BANDAGENG_IMAGE_PLATFORM=linux/amd64
ARG DEBIAN_IMAGE=debian:13-slim@sha256:abc9cb88a5587630d7f915f47b23b0668fe250fbfc6457aa4d52b534c1bbf73f

FROM --platform=$BANDAGENG_IMAGE_PLATFORM ${DEBIAN_IMAGE} AS novnc

ENV DEBIAN_FRONTEND=noninteractive

ARG NOVNC_VERSION=1.7.0
ARG NOVNC_SOURCE_SHA256=b1003a11b6e6e8d8f7f5e5586daae7f8ca651d8aee0aa155ff9ac841c48f52c6
ARG WEBSOCKIFY_VERSION=0.13.0
ARG WEBSOCKIFY_SOURCE_SHA256=b6413e364efd04f3c92ec8c17747e3c4adc20157c2ef1c5d019a26d944a46df8

RUN --mount=type=cache,target=/var/cache/apt,sharing=locked set -eux; \
    rm -f /etc/apt/apt.conf.d/docker-clean; \
    echo 'Binary::apt::APT::Keep-Downloaded-Packages "true";' > /etc/apt/apt.conf.d/keep-cache; \
    for i in 1 2 3 4 5; do \
      rm -rf /var/lib/apt/lists/*; \
      apt-get -o Acquire::Retries=5 -o Acquire::http::No-Cache=true update \
      && apt-get -o Acquire::Retries=5 -o Acquire::http::No-Cache=true install -y --no-install-recommends \
        ca-certificates \
        curl \
      && break; \
      if [ "$i" = "5" ]; then exit 1; fi; \
      sleep $((i * 5)); \
    done; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl --http1.1 -fL --retry 5 --retry-delay 5 --retry-all-errors -o /tmp/novnc.tar.gz "https://github.com/novnc/noVNC/archive/refs/tags/v${NOVNC_VERSION}.tar.gz"; \
    echo "${NOVNC_SOURCE_SHA256}  /tmp/novnc.tar.gz" | sha256sum -c -; \
    curl --http1.1 -fL --retry 5 --retry-delay 5 --retry-all-errors -o /tmp/websockify.tar.gz "https://github.com/novnc/websockify/archive/refs/tags/v${WEBSOCKIFY_VERSION}.tar.gz"; \
    echo "${WEBSOCKIFY_SOURCE_SHA256}  /tmp/websockify.tar.gz" | sha256sum -c -; \
    mkdir -p /opt; \
    tar -xzf /tmp/novnc.tar.gz -C /opt; \
    mv "/opt/noVNC-${NOVNC_VERSION}" /opt/noVNC; \
    tar -xzf /tmp/websockify.tar.gz -C /opt; \
    mv "/opt/websockify-${WEBSOCKIFY_VERSION}" /opt/websockify; \
    rm -f /tmp/novnc.tar.gz /tmp/websockify.tar.gz

FROM --platform=$BANDAGENG_IMAGE_PLATFORM ${DEBIAN_IMAGE} AS bandage

ENV DEBIAN_FRONTEND=noninteractive

ARG BANDAGENG_VERSION=2026.12.1
ARG BANDAGENG_UPSTREAM_COMMIT=735129c1b62d2e136515c2b480fa071f4727e418
ARG BANDAGENG_SOURCE_SHA256=d5076d3c4f53cddb27ba07e8678bfa11af819b4150e22afab913a37cbcadb620
ARG BANDAGENG_COPYING_SHA256=8ceb4b9ee5adedde47b31e975c1d90c73ad27b6b165a1dcd80c7c545eb65b903
ARG LEXY_SHA256=8e95fa65ffef4c62dc5d6b38454b9cecd62d1242c3a4d645aabadbff5395ec31
ARG CLI11_SHA256=f2d893a65c3b1324c50d4e682c0cdc021dd0477ae2c048544f39eed6654b699a
ARG ZSTD_SHA256=eb33e51f49a15e023950cd7825ca74a4a2b43db8354825ac24fc1b7ee09e6fa3
ARG BUILD_JOBS=4

RUN --mount=type=cache,target=/var/cache/apt,sharing=locked set -eux; \
    rm -f /etc/apt/apt.conf.d/docker-clean; \
    echo 'Binary::apt::APT::Keep-Downloaded-Packages "true";' > /etc/apt/apt.conf.d/keep-cache; \
    for i in 1 2 3 4 5; do \
      rm -rf /var/lib/apt/lists/*; \
      apt-get -o Acquire::Retries=5 -o Acquire::http::No-Cache=true update \
      && apt-get -o Acquire::Retries=5 -o Acquire::http::No-Cache=true install -y --no-install-recommends \
        ca-certificates \
        curl \
        build-essential cmake ninja-build patch unzip \
        qt6-base-dev libqt6svg6-dev \
      && break; \
      if [ "$i" = "5" ]; then exit 1; fi; \
      sleep $((i * 5)); \
    done; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl --http1.1 -fL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /tmp/source.tgz "https://github.com/asl/BandageNG/archive/${BANDAGENG_UPSTREAM_COMMIT}.tar.gz"; \
    echo "${BANDAGENG_SOURCE_SHA256}  /tmp/source.tgz" | sha256sum -c -; \
    mkdir -p /src /deps/lexy /deps/cli11 /deps/zstd; \
    tar -xzf /tmp/source.tgz -C /src --strip-components=1; \
    echo "${BANDAGENG_COPYING_SHA256}  /src/COPYING" | sha256sum -c -; \
    curl --http1.1 -fL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /tmp/lexy.zip https://lexy.foonathan.net/download/lexy-src.zip; \
    echo "${LEXY_SHA256}  /tmp/lexy.zip" | sha256sum -c -; \
    unzip -q /tmp/lexy.zip -d /deps/lexy; \
    curl --http1.1 -fL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /tmp/cli11.tgz https://github.com/CLIUtils/CLI11/archive/refs/tags/v2.4.2.tar.gz; \
    echo "${CLI11_SHA256}  /tmp/cli11.tgz" | sha256sum -c -; \
    tar -xzf /tmp/cli11.tgz -C /deps/cli11 --strip-components=1; \
    curl --http1.1 -fL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /tmp/zstd.tgz https://github.com/facebook/zstd/releases/download/v1.5.7/zstd-1.5.7.tar.gz; \
    echo "${ZSTD_SHA256}  /tmp/zstd.tgz" | sha256sum -c -; \
    tar -xzf /tmp/zstd.tgz -C /deps/zstd --strip-components=1; \
    rm -f /tmp/source.tgz /tmp/lexy.zip /tmp/cli11.tgz /tmp/zstd.tgz

# Override upstream FetchContent with checksum-verified sources. Configure and
# compile offline. Keep upstream CPU defaults (OGDF_ARCH is empty), not -march=native.
# No render, timing, or GUI lifecycle assertions belong in this build stage.
RUN --network=none set -eux; \
    cmake -S /src -B /build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DFETCHCONTENT_SOURCE_DIR_LEXY=/deps/lexy \
      -DFETCHCONTENT_SOURCE_DIR_CLI11=/deps/cli11 \
      -DFETCHCONTENT_SOURCE_DIR_ZSTD=/deps/zstd \
      -DFETCHCONTENT_FULLY_DISCONNECTED=ON; \
    cmake --build /build --target BandageNG --parallel "${BUILD_JOBS}"; \
    install -Dm0755 /build/BandageNG /comparison/BandageNG.unpatched; \
    cp /src/graph/gfawriter.cpp /comparison/gfawriter.cpp.original

COPY docker/gfa-export-length.patch docker/PATCHES.md /patches/
COPY docker/licenses/ /patches/licenses/
RUN --network=none set -eux; \
    cd /src; \
    patch --batch --fuzz=0 -p1 < /patches/gfa-export-length.patch; \
    cmake --build /build --target BandageNG --parallel "${BUILD_JOBS}"; \
    install -Dm0755 /build/BandageNG /opt/bandage-ng/bin/BandageNG; \
    strip --strip-unneeded /opt/bandage-ng/bin/BandageNG; \
    printf '%s\n' '#!/bin/sh' 'exec /opt/bandage-ng/bin/BandageNG "$@"' > /opt/bandage-ng/AppRun; \
    chmod 0755 /opt/bandage-ng/AppRun; \
    install -Dm0644 /src/COPYING /opt/bandage-ng/TAFFISH-UPSTREAM-COPYING; \
    cp /patches/gfa-export-length.patch /patches/PATCHES.md /opt/bandage-ng/; \
    mkdir -p /opt/bandage-ng/licenses; \
    cp /patches/licenses/llvm-LICENSE.txt /opt/bandage-ng/licenses/; \
    cp /src/thirdparty/ogdf/LICENSE*.txt /opt/bandage-ng/licenses/; \
    cp /src/thirdparty/colormap/LICENSE /opt/bandage-ng/licenses/colormap-LICENSE; \
    cp /src/thirdparty/parallel_hashmap/LICENSE /opt/bandage-ng/licenses/parallel-hashmap-LICENSE; \
    cp /src/thirdparty/zlib-ng/LICENSE.md /opt/bandage-ng/licenses/zlib-ng-LICENSE.md; \
    cp /deps/lexy/LICENSE /opt/bandage-ng/licenses/lexy-LICENSE; \
    cp /deps/cli11/LICENSE /opt/bandage-ng/licenses/CLI11-LICENSE; \
    cp /deps/zstd/LICENSE /opt/bandage-ng/licenses/zstd-LICENSE; \
    sed -n '1,27p' /src/thirdparty/csv/csv.hpp > /opt/bandage-ng/licenses/csv-NOTICE; \
    sed -n '1,24p' /src/thirdparty/kseq/kseq.h > /opt/bandage-ng/licenses/kseq-NOTICE; \
    sed -n '1,23p' /src/thirdparty/tsl/htrie_hash.h > /opt/bandage-ng/licenses/tsl-NOTICE; \
    sed -n '1,6p' /src/thirdparty/seq/sequence.hpp > /opt/bandage-ng/licenses/sequence-NOTICE; \
    printf '%s\n' \
      "upstream_tag=v${BANDAGENG_VERSION}" \
      "upstream_commit=${BANDAGENG_UPSTREAM_COMMIT}" \
      'installation=fixed-source-with-export-only-patch' \
      "source_sha256=${BANDAGENG_SOURCE_SHA256}" \
      "lexy_sha256=${LEXY_SHA256}" "cli11_sha256=${CLI11_SHA256}" "zstd_sha256=${ZSTD_SHA256}" \
      'patch_sha256=fe66142bc12815024e528809e76770dd6dd96a0731ed5664d7bb7ced6ea9209e' \
      > /opt/bandage-ng/TAFFISH-SOURCE.txt; \
    echo 'fe66142bc12815024e528809e76770dd6dd96a0731ed5664d7bb7ced6ea9209e  /opt/bandage-ng/gfa-export-length.patch' | sha256sum -c -; \
    cp /src/graph/gfawriter.cpp /comparison/gfawriter.cpp.patched

# Export explicitly for paired regression evidence; never copy to the runtime image.
FROM scratch AS upstream-comparison
COPY --from=bandage /comparison/ /

FROM --platform=$BANDAGENG_IMAGE_PLATFORM ${DEBIAN_IMAGE}

ENV DEBIAN_FRONTEND=noninteractive

COPY --from=bandage /opt/bandage-ng/ /opt/bandage-ng/

RUN --mount=type=cache,target=/var/cache/apt,sharing=locked set -eux; \
    printf '%s\n' '#!/bin/sh' 'exec /opt/bandage-ng/AppRun "$@"' > /usr/local/bin/BandageNG; \
    rm -f /etc/apt/apt.conf.d/docker-clean; \
    echo 'Binary::apt::APT::Keep-Downloaded-Packages "true";' > /etc/apt/apt.conf.d/keep-cache; \
    for i in 1 2 3 4 5; do \
      rm -rf /var/lib/apt/lists/*; \
      apt-get -o Acquire::Retries=5 -o Acquire::http::No-Cache=true update \
      && apt-get -o Acquire::Retries=5 -o Acquire::http::No-Cache=true install -y --no-install-recommends \
        ca-certificates \
        curl \
        dbus-x11 \
        fonts-dejavu-core \
        hmmer \
        libegl1 \
        libgl1 \
        libglib2.0-0 \
        libnss3 \
        libnss-wrapper \
        libopengl0 \
        libx11-6 \
        libxkbcommon-x11-0 \
        libxcb-cursor0 \
        libqt6widgets6 libqt6svg6 libqt6concurrent6 libqt6network6 qt6-qpa-plugins \
        minimap2 \
        ncbi-blast+ \
        procps \
        python3-minimal \
        twm \
        x11vnc \
        x11-utils \
        xauth \
        xdotool \
        xvfb \
      && break; \
      if [ "$i" = "5" ]; then exit 1; fi; \
      sleep $((i * 5)); \
    done; \
    rm -rf /var/lib/apt/lists/*

COPY --from=novnc /opt/noVNC/ /opt/noVNC/
COPY --from=novnc /opt/websockify/ /opt/websockify/
COPY docker/bandage-ng /usr/local/bin/bandage-ng
COPY docker/bandage-ng-gui /usr/local/bin/bandage-ng-gui
COPY docker/bandage-ng-smoke /usr/local/bin/bandage-ng-smoke
COPY docker/rfb-probe.py /usr/local/libexec/bandage-ng/rfb-probe.py
COPY docker/session-contract.py /usr/local/libexec/bandage-ng/session-contract.py
COPY docker/bandage_session.py /usr/local/libexec/bandage-ng/bandage_session.py
COPY docker/search-contract.py /usr/local/libexec/bandage-ng/search-contract.py
COPY docker/layout-contract.py /usr/local/libexec/bandage-ng/layout-contract.py

RUN set -eux; \
    printf '%s\n' '#!/bin/sh' 'exec /opt/websockify/run "$@"' > /usr/local/bin/websockify; \
    chmod 0755 /usr/local/libexec /usr/local/libexec/bandage-ng /opt/bandage-ng/AppRun /opt/websockify/run /usr/local/bin/BandageNG /usr/local/bin/bandage-ng /usr/local/bin/bandage-ng-gui /usr/local/bin/bandage-ng-smoke /usr/local/bin/websockify; \
    chmod 0644 /usr/local/libexec/bandage-ng/*.py; \
    command -v BandageNG; \
    command -v bandage-ng; \
    command -v bandage-ng-gui; \
    command -v bandage-ng-smoke; \
    command -v Xvfb; \
    command -v x11vnc; \
    command -v websockify; \
    command -v twm; \
    command -v xdotool; \
    command -v makeblastdb; \
    command -v blastn; \
    command -v tblastn; \
    command -v minimap2; \
    command -v nhmmer; \
    command -v hmmsearch; \
    bandage-ng-smoke buildtime

WORKDIR /root

ENV BANDAGENG_VERSION=2026.12.1
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8
ENV QT_XKB_CONFIG_ROOT=/usr/share/X11/xkb
ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=bandage-ng
