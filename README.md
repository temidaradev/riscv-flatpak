# RISC-V Flatpak

An independent Flatpak remote for Linux on riscv64. Browse the [app marketplace](https://temidaradev.github.io/riscv-flatpak/) to install desktop and terminal applications. Each listing offers a Flatpak reference file and terminal commands.

The public key in [signing-key.asc](signing-key.asc) has fingerprint `DFF5 4ABE 7757 630D D185 B4FA 53A2 F0E2 2F9C E5D8`.

## Install on riscv64

Run `flatpak --default-arch` to check for `riscv64`. Add the remote once and list its apps.

```sh
flatpak remote-add --user --if-not-exists riscv https://temidaradev.github.io/riscv-flatpak/riscv.flatpakrepo
flatpak remote-ls --user --app riscv
```

### KDE Discover

Add the remote from a terminal in the same Plasma session that runs Discover. Run `flatpak update --user --appstream riscv` to refresh the catalog. Reopen Discover and look for **RISC-V Flatpak** in Settings or search for Kopuz.

For a dedicated riscv64 desktop image, you can point Discover's Home page at the [featured app list](https://temidaradev.github.io/riscv-flatpak/featured-riscv64.json). Set the following in `/usr/share/discover/featuredurlrc` in the Plasma root. This changes recommendations for all users of that image. It does not add a software source or install apps.

```ini
[Software]
FeaturedListingURL=https://temidaradev.github.io/riscv-flatpak/featured-riscv64.json
```

The publisher generates the list from the same catalog as the web marketplace. Discover only shows items it can resolve through the configured backends.

### GitHub release packages

The [release catalog](apps/releases.json) lists pinned Linux riscv64 builds. Select **Desktop** or **Terminal** in the marketplace. The terminal apps run in a shell and have no graphical launcher.

| Type | Packages |
| --- | --- |
| Editors and productivity | VSCodium, NoteCraft, Strix, MailCraft |
| Creative tools | ArtCraft, BIMCraft (prerelease), RITMO, SoundCraft |
| Desktop connections | RustDesk (client) |
| Search and storage | ripgrep, fzf, dust, zoxide |
| Data and automation | jq, yq, Task, Nushell, Starship |
| System information | Fastfetch, riscfetch |
| Transfers and sync | croc, Syncthing |

For example, install jq and filter a JSON document.

```sh
flatpak install --user riscv io.github.temidaradev.jq
printf '%s\n' '{"arch":"riscv64"}' | flatpak run --user io.github.temidaradev.jq -r .arch
```

The new packages have no general home directory access. To search a project, open its folder in a terminal and grant read-only access for one run.

```sh
flatpak install --user riscv io.github.temidaradev.ripgrep
flatpak run --user --filesystem="$PWD:ro" --cwd="$PWD" io.github.temidaradev.ripgrep 'TODO' .
```

The tools see the Flatpak environment. Shell integrations do not modify your host shell. Fastfetch and riscfetch may report limited hardware information. Syncthing starts its local web interface at `http://127.0.0.1:8384` by default. RustDesk has no host service or unattended access configured.

Desktop support is experimental. GPU drivers, display servers, sound, file pickers and portals vary across RISC-V systems. VSCodium uses Zypak to start Electron through Flatpak. The main executable and its linked libraries are checked during packaging. That check does not cover full GUI sessions, audio, account sign-in or remote connections.

Flatpak downloads each upstream archive during installation. The signed metadata pins its URL, size and SHA-256. Downloads require access to GitHub Releases. If upstream removes a file or replaces its contents, installation will fail until the recipe is updated. The new desktop packages use branch 2 of the Desktop runtime. Existing Kopuz installs keep branch 1.

### Codex CLI 0.177.3

This is a community package of the [riscv64 port](https://github.com/temidaradev/codex-riscv64/releases/tag/v0.177.3). Run these commands in a terminal.

```sh
flatpak install --user riscv io.github.temidaradev.Codex
flatpak run --user io.github.temidaradev.Codex --version
flatpak run --user io.github.temidaradev.Codex
```

The app requests network access. Its settings and sign-in live in the app's private data directory. It leaves a native `codex` command and its configuration alone.

**Experimental limitation.** On VisionFive 2, Flatpak blocks the nested Bubblewrap sandbox required for Codex shell commands. Use the [native CLI](https://github.com/temidaradev/codex-riscv64/blob/main/RISCV64.md) for project work. The Flatpak keeps the standard Codex sandbox policy. No host filesystem or host command access is requested.

The Debian terminal runtime includes Bash, Git, ripgrep and common command-line tools. Host toolchains and the optional emulated code-mode host are outside this package. Flatpak downloads the release archive from GitHub during installation and verifies it against the SHA-256 in the signed repository.

### Kopuz 1.2.0

```sh
flatpak install --user riscv io.github.temidaradev.Kopuz
flatpak run io.github.temidaradev.Kopuz
```

While the player is open, run `flatpak run --command=kopuzctl io.github.temidaradev.Kopuz status` to check playback. The bundled daemon uses its own socket and Flatpak data directory.

This [community build](https://github.com/temidaradev/kopuz-riscv64/tree/893a21415e3dbd3adf77b5736f1a208ea0dd02e2) requests network access for streaming, read-only Music folder access, Wayland or fallback X11, shared IPC, PulseAudio and the Kopuz media controls bus name. Flatpak installs the Debian-based `io.github.temidaradev.Desktop/riscv64/1` runtime automatically. It uses Mesa software rendering. The first window can take several seconds to appear on a VisionFive 2.

Tested with a local WAV on Wayland. Online services have not been verified. This build does not bundle a JavaScript engine for YouTube playback.

### Lua and SQLite

```sh
flatpak install --user riscv io.github.temidaradev.Lua io.github.temidaradev.SQLite
flatpak run io.github.temidaradev.Lua -e 'print(6*7)'
flatpak run io.github.temidaradev.SQLite :memory: 'select 6*7;'
```

Each example prints `42`. Flatpak installs the shared `io.github.temidaradev.Musl/riscv64/1` runtime automatically. Use `flatpak update --user` to get releases.

These are community builds of [Lua](https://www.lua.org/) and [SQLite](https://www.sqlite.org/). Both are terminal programs. They request no network or host filesystem access. To read a local script, pipe it into Lua with `flatpak run io.github.temidaradev.Lua - < script.lua`. SQLite's `:memory:` database disappears on exit.

## Build and contribute

Run `make test` from a checkout with Docker and Make. This builds in a Debian container, checks download hashes, cross-compiles Lua and SQLite for RV64GC with the LP64D ABI, verifies the Codex and Kopuz dynamic dependencies and runs smoke tests under QEMU. It then exports a disposable signed repository and verifies a fresh OSTree pull. GitHub Actions runs the same command. No production signing material is needed.

The Kopuz recipe downloads a [pinned bundle](https://github.com/temidaradev/riscv-flatpak/releases/tag/kopuz-893a214) containing the player, daemon, control utility and license notices. To rebuild it from source in a fresh checkout, use the [fork’s cross-build prerequisites](https://github.com/temidaradev/kopuz-riscv64/blob/893a21415e3dbd3adf77b5736f1a208ea0dd02e2/riscv64/README.md), Python 3.11+ and `SYSROOT=/absolute/path/to/sysroot scripts/kopuz-bundle`. The script prints the SHA-256 for the resulting archive. When updating Kopuz, publish the new bundle and pin its URL and digest in `apps/kopuz.sh`.

The desktop runtime is assembled from Debian trixie riscv64 packages. Its package version manifest and copyright files are in `/usr/share/doc` inside the sandbox. Refresh Docker's cached packages before a runtime update with `docker build --pull --no-cache -t riscv-flatpak:local .`.

For an upstream Linux release, update `apps/releases.json` and check the release hash, architecture, executable path, permissions and license notices. The build runs the same unpack commands used by Flatpak, checks the RISC-V ABI, and runs version probes where supported. It checks the dynamic loader for applications that require a display even for `--version`. Package-specific behavior is in `scripts/releases.py`. Run `make test` to verify the signed test repository, catalog entries, references and Discover list.

To build a command-line app from source, copy a recipe from [apps](apps/) and open a pull request.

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
