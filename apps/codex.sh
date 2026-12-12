#!/bin/bash
set -eu
id=io.github.temidaradev.Codex
version=0.177.3
project=https://github.com/temidaradev/codex-riscv64
url="$project/releases/download/v$version/codex-$version-riscv64gc-unknown-linux-gnu.tar.gz"
digest=110f3ff770d55db42422edde714992b4e76be4f7d5617ea15f68e59f4e4eab95
runtime=io.github.temidaradev.Terminal
interpreter=/lib/ld-linux-riscv64-lp64d.so.1
fetch "$url" "$digest"
bytes=$(stat -c %s "$archive")
tar -xzf "$archive" --strip-components=1
installed=$(du -sb . | cut -f1)
elf="$PWD/bin/codex"
for binary in codex codex-exec-server; do
    qemu-riscv64 /terminal/platform/usr"$interpreter" \
        --library-path /terminal/platform/usr/lib/riscv64-linux-gnu --list "bin/$binary"
done
qemu-riscv64 -L /terminal/platform/usr bin/codex --version | grep -Fx "codex-cli $version"
raw="https://raw.githubusercontent.com/temidaradev/codex-riscv64/v$version"
fetch "$raw/LICENSE" d17f227e4df5da1600391338865ce0f3055211760a36688f816941d58232d8dc
install -Dm644 "$archive" "$dest/share/licenses/codex/LICENSE"
fetch "$raw/NOTICE" 9d71575ecfd9a843fc1677b0efb08053c6ba9fd686a0de1a6f5382fd3c220915
install -Dm644 "$archive" "$dest/share/licenses/codex/NOTICE"
# The main ELF alone exceeds Git's file size limit. Flatpak authenticates the
# release archive against the signed digest before invoking this offline step.
cat > "$dest/bin/apply_extra" <<'APPLY'
#!/usr/bin/bash
set -eu
/usr/bin/tar -xzf codex.tar.gz --strip-components=1
/usr/bin/rm codex.tar.gz
/usr/bin/ln -s /usr/bin/rg codex-path/rg
/usr/bin/ln -s /usr/bin/bwrap codex-resources/bwrap
APPLY
cat > "$dest/bin/codex" <<'WRAPPER'
#!/usr/bin/bash
set -eu
export CODEX_HOME="$XDG_DATA_HOME/codex"
/usr/bin/mkdir -p "$CODEX_HOME"
exec /app/extra/bin/codex "$@"
WRAPPER
chmod 755 "$dest/bin/"{codex,apply_extra}
finish_args=(--share=network --env=SHELL=/usr/bin/bash
             --env=SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
             --metadata=Extra\ Data=NoRuntime=false
             "--extra-data=codex.tar.gz:$digest:$bytes:$installed:$url")
app "$id" codex "$version" "OpenAI Codex CLI for terminal chat (nested shell sandbox unavailable)" Apache-2.0 "$project" 2026-12-12
