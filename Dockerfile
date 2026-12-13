FROM debian:trixie
RUN dpkg --add-architecture riscv64 && apt-get update && \
    apt-get install -y --no-install-recommends \
      ca-certificates curl flatpak gnupg ostree gcc-riscv64-linux-gnu \
      make unzip qemu-user python3 && \
    mkdir /musl && cd /musl && \
    apt-get download musl:riscv64 musl-dev:riscv64 && \
    for deb in *.deb; do dpkg-deb -x "$deb" .; done && \
    rm -rf /var/lib/apt/lists/* ./*.deb
WORKDIR /work

COPY scripts/desktop-runtime /tmp/desktop-runtime
RUN /tmp/desktop-runtime && rm -rf /desktop/debs /var/lib/apt/lists/*

COPY scripts/terminal-runtime /tmp/terminal-runtime
RUN /tmp/terminal-runtime && rm -rf /terminal/debs /terminal/root /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends python3-pil libglib2.0-bin && rm -rf /var/lib/apt/lists/*
COPY scripts/platform.py /tmp/platform.py
RUN python3 /tmp/platform.py

# RITMO bundles Qt but loads the GLVND OpenGL dispatch library at runtime.
RUN apt-get update && cd /tmp && apt-get download libopengl0:riscv64 && \
    dpkg-deb -x libopengl0*.deb /desktop/platform && \
    dpkg-deb --show libopengl0*.deb >> /desktop/platform/usr/share/doc/debian-packages && \
    rm -rf /var/lib/apt/lists/* libopengl0*.deb

# Build Electron's Flatpak integration against riscv64 headers, without running
# target maintainer scripts in the cross build.
RUN apt-get update && apt-get install -y --no-install-recommends g++-riscv64-linux-gnu pkg-config && \
    mkdir /zypak-sysroot && cd /zypak-sysroot && \
    apt-get download libdbus-1-dev:riscv64 libsystemd-dev:riscv64 && \
    for deb in *.deb; do dpkg-deb -x "$deb" .; done && \
    rm -rf /var/lib/apt/lists/* ./*.deb
