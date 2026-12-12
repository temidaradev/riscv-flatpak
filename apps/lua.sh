#!/bin/bash
set -eu
fetch https://www.lua.org/ftp/lua-5.5.1.tar.gz 1c4b4068d67061f2a2231ad2b5422e77acea1487ea9890f6320af614f4373dce
tar xf "$archive"
cd lua-5.5.1
make -s -C src -j4 linux CC="$CC" AR="riscv64-linux-gnu-ar rc" RANLIB=riscv64-linux-gnu-ranlib
install -m755 src/lua src/luac "$dest/bin/"
install -Dm644 doc/readme.html "$dest/share/licenses/lua/readme.html"
test "$(run "$dest/bin/lua" -e 'print(6*7)')" = 42
app io.github.temidaradev.Lua lua 5.5.1 "Run Lua scripts and compile bytecode" MIT https://www.lua.org/ 2026-07-24
