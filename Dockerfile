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
COPY scripts/platform.py /tmp/platform.py
RUN python3 /tmp/platform.py

COPY scripts/terminal-runtime /tmp/terminal-runtime
RUN /tmp/terminal-runtime && rm -rf /terminal/debs /terminal/root /var/lib/apt/lists/*
