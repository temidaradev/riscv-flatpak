# RISC-V Flatpak

An independent Flatpak remote for Linux on riscv64. Packages are cross-compiled in Docker, tested with QEMU and signed locally for distribution through GitHub.

The public key in [signing-key.asc](signing-key.asc) has fingerprint `DFF5 4ABE 7757 630D D185 B4FA 53A2 F0E2 2F9C E5D8`.

## Install on riscv64

Run `flatpak --default-arch` to check for `riscv64`. The [catalog](https://temidaradev.github.io/riscv-flatpak/) lists each command and version.

```sh
flatpak remote-add --user --if-not-exists riscv https://temidaradev.github.io/riscv-flatpak/riscv.flatpakrepo
flatpak remote-ls --user --app riscv
flatpak install --user riscv io.github.temidaradev.Lua io.github.temidaradev.SQLite
flatpak run io.github.temidaradev.Lua -e 'print(6*7)'
flatpak run io.github.temidaradev.SQLite :memory: 'select 6*7;'
```

Each example prints `42`. Flatpak installs the shared `io.github.temidaradev.Musl/riscv64/1` runtime automatically. Use `flatpak update --user` to get releases.

These are community builds of [Lua](https://www.lua.org/) and [SQLite](https://www.sqlite.org/). Both are terminal programs. They request no network or host filesystem access. To read a local script, pipe it into Lua with `flatpak run io.github.temidaradev.Lua - < script.lua`. SQLite's `:memory:` database disappears on exit.

## Build and contribute

Run `make test` from a checkout with Docker and Make. This builds in a Debian container, verifies upstream tarball hashes, cross-compiles for RV64GC with the LP64D ABI and runs each recipe's test under QEMU. It then exports a disposable signed repository and verifies a fresh OSTree pull. GitHub Actions runs the same command. No production signing material is needed.

To add a command-line app, copy a recipe from [apps](apps/) and open a pull request.

1. Pin the source URL and SHA-256 with `fetch`. Review upstream redistribution terms and install required notices under `$dest/share/licenses`.
2. Compile with `"$CC"` and install executable RISC-V ELF files under `$dest/bin`. This runtime contains musl only. Programs needing more libraries must package them, or use a new runtime. Flathub apps and binaries made for other architectures require separate porting work.
3. Test the executable with `run` and register it with `app ID COMMAND VERSION SUMMARY LICENSE HOMEPAGE RELEASE_DATE`. Use an ISO date and a unique reverse-DNS ID.
4. Run `make test` and report any real-hardware results in the pull request.

## Release from the signing machine

The `main` branch contains the build scripts. GitHub Pages serves the root of `gh-pages`. Attach that branch once with `git worktree add .site gh-pages`. Keep the existing repository to preserve update history.

```sh
git -C .site pull --ff-only
make test && make sign
git -C .site add --all
git -C .site diff --cached --stat
git -C .site commit -m "Publish updated riscv64 packages"
git -C .site push origin gh-pages
```

Only sign a reviewed build. The offline signing container reads the dedicated key from `~/.local/share/riscv-flatpak/gnupg`. Back this directory up securely. The key has no passphrase, so access to it grants release authority. Keep it outside Git and CI. The one-time `scripts/init-key` script is for a new identity only. Changing the key requires migrating existing clients.

After Pages deploys, repeat the installation examples on a riscv64 host. Check site size before adding large runtimes. [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) apply.
