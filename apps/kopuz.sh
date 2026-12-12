#!/bin/bash
set -eu
fetch https://github.com/temidaradev/riscv-flatpak/releases/download/kopuz-893a214/kopuz-893a214-riscv64.tar.gz c3f4f20d62e52a9ea5e955fe04d585c69bc087d3b41b6934866715723bb753cd
tar xf "$archive"
id=io.github.temidaradev.Kopuz
runtime=io.github.temidaradev.Desktop
interpreter=/lib/ld-linux-riscv64-lp64d.so.1
platform=/desktop/platform/usr
for binary in kopuz kopuzd kopuzctl; do
    install -m755 "$binary" "$dest/bin/"
    qemu-riscv64 "$platform$interpreter" --library-path "$platform/lib/riscv64-linux-gnu" \
        --list "$dest/bin/$binary"
done
qemu-riscv64 -L "$platform" "$dest/bin/kopuzctl" --version | grep -F '1.2.0'
install -Dm644 -t "$dest/share/licenses/kopuz/" LICENSE LICENSE-APACHE THIRD_PARTY.txt.gz SOURCE
install -Dm644 logo-128.png "$dest/share/icons/hicolor/128x128/apps/$id.png"
mkdir -p "$dest/share/applications"
sed "s/^Icon=.*/Icon=$id/" moe.kopuz.kopuz.desktop > "$dest/share/applications/$id.desktop"
finish_args=(--share=network --share=ipc --socket=wayland --socket=fallback-x11
             --socket=pulseaudio --filesystem=xdg-music:ro --own-name=org.mpris.MediaPlayer2.kopuz
             --env=KOPUZ_RUNTIME_DIR=app/$id --env=LIBGL_ALWAYS_SOFTWARE=1
             --env=SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt)
app "$id" kopuz 1.2.0 "Browse your music library and play local or streamed tracks" EUPL-1.2 \
    https://github.com/temidaradev/kopuz-riscv64 2026-12-10
