#!/bin/bash
set -eu
fetch https://www.sqlite.org/2026/sqlite-amalgamation-3550000.zip c3408626159420e3096ff78825648787eb92e3e1250ecbae1ea096cfeb1fd782
unzip -q "$archive"
cd sqlite-amalgamation-3550000
"$CC" -Os -DSQLITE_ENABLE_FTS5 -DSQLITE_ENABLE_RTREE -o "$dest/bin/sqlite3" shell.c sqlite3.c -lm
test "$(run "$dest/bin/sqlite3" :memory: 'select 6*7;')" = 42
app io.github.temidaradev.SQLite sqlite3 3.55.0 "Query databases and process SQL from the terminal" LicenseRef-public-domain https://www.sqlite.org/ 2026-12-07
