"""Build signed Flatpak metadata for pinned upstream RISC-V releases."""
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image

CACHE = Path(".cache").resolve()
BUILD = Path(".build").resolve()
ARCH = "riscv64"
LOADER = "/lib/ld-linux-riscv64-lp64d.so.1"
MULTI = "lib/riscv64-linux-gnu"
SHELL = "#!/usr/bin/bash\nset -eu\n"


def download(url, digest):
    path = CACHE / url.split("/")[-1]
    if not path.exists():
        tmp = path.with_suffix(path.suffix + ".part")
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", tmp, url], check=True)
        tmp.replace(path)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Bad SHA-256 for {path}")
    return path


def write_script(path, body):
    path.write_text(SHELL + body + "\n")
    path.chmod(0o755)


def unpack_commands(item):
    # Run the very same unpack commands during validation and apply_extra.
    if item["url"].endswith(".tar.gz"):
        strip = item.get("strip", 0)
        return f"tar -xzf payload --no-same-owner --strip-components={strip}\nrm payload"
    if item["url"].endswith(".deb"):
        return "dpkg-deb -x payload .\nrm payload"
    return f'mv payload {item["binary"]}\nchmod 755 {item["binary"]}'


def desktop_files(item, app_id, files, stage):
    cmd = item["command"]
    if cmd == "ritmo":
        deb = download("https://github.com/gianlucarenzi/RITMO-Music-Tracker/releases/download/v2.8/ritmo_2.8_riscv64.deb",
                       "ecd07d431bad49ed150fb1e737e77cd14a6803c2708d4e2c119e9ad9fbe38f13")
        subprocess.run(["dpkg-deb", "-x", deb, stage.parent / "icon"], check=True)
        icon = stage.parent / "icon/usr/share/icons/hicolor/256x256/apps/ritmo.png"
    elif cmd == "codium":
        icon = stage / "resources/app/resources/linux/code.png"
    elif cmd == "rustdesk":
        icon = stage / "usr/share/icons/hicolor/256x256/apps/rustdesk.png"
    else:
        icon, = stage.glob("share/icons/hicolor/128x128/apps/*.png")
    target = files / "share/icons/hicolor/128x128/apps"
    target.mkdir(parents=True)
    with Image.open(icon) as img:
        img.convert("RGBA").resize((128, 128), Image.Resampling.LANCZOS).save(target / f"{app_id}.png")
    directory = files / "share/applications"
    directory.mkdir(parents=True)
    (directory / f"{app_id}.desktop").write_text(
        f'[Desktop Entry]\nType=Application\nName={item["name"]}\nComment={item["summary"]}\n'
        f'Exec={cmd}\nIcon={app_id}\nTerminal=false\nCategories={item["category"]};\n'
    )


def electron_launcher(files, stage):
    source = download("https://codeload.github.com/refi64/zypak/tar.gz/refs/tags/v2025.09",
                      "24b5b0d68401067d710b1da78a590e79debe9b4c422c8875667bc7a5e2531dce")
    nickle = download("https://codeload.github.com/refi64/nickle/tar.gz/0ac7f5dbf659caa8d1d45cb57e942f2bc565da1e",
                      "edd5a4e49e3b703c99732cd1c821c0cf4de79391db6eac59c24103e3bb2627cf")
    root = stage.parent / "zypak"
    for archive, directory in [(source, root), (nickle, root / "nickle")]:
        directory.mkdir(exist_ok=True)
        subprocess.run(["tar", "-xzf", archive, "--strip-components=1", "-C", directory], check=True)
    subprocess.run(["/work/scripts/build-zypak", files], cwd=root, check=True)


def check_elf(item, stage, runtime, files):
    cmd = item["command"]
    binary = stage / item["binary"]
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise ValueError(f"Executable missing at {binary}")
    with binary.open("rb") as f:
        header = f.read(64)
    if (header[:6] != b"\x7fELF\x02\x01" or header[18:20] != b"\xf3\0"
            or header[48] & 6 != 4):
        raise ValueError(f"Expected a RISC-V LP64D executable: {binary}")
    libs = [binary.parent, binary.parent / "lib", runtime / MULTI]
    paths = ":".join(map(str, libs))
    launch = f'/app/extra/{item["binary"]}'
    qemu = ["qemu-riscv64", "-L", runtime, binary]
    if cmd == "zoxide":
        # The upstream musl build dynamically links the musl build of libgcc.
        lib = files / "lib"
        lib.mkdir()
        shutil.copy2(BUILD / "runtime/usr/lib/libc.so", lib / "musl")
        shutil.copytree(BUILD / "runtime/usr/share/licenses/musl", files / "share/licenses/musl")
        apk = download("https://dl-cdn.alpinelinux.org/alpine/v3.22/main/riscv64/libgcc-14.2.0-r6.apk",
                       "3962255abb95c10d1400883daf823cab3d04779ea8886a8e44d61c98caa8ee55")
        subprocess.run(["tar", "-ixzf", apk, "--strip-components=2", "-C", lib, "usr/lib/libgcc_s.so.1"], check=True)
        qemu = ["qemu-riscv64", lib / "musl", "--library-path", lib, binary]
        launch = "/app/lib/musl --library-path /app/lib " + launch
    elif b"INTERP" in subprocess.check_output(["riscv64-linux-gnu-readelf", "-l", binary]):
        subprocess.run(["qemu-riscv64", str(runtime) + LOADER, "--library-path", paths,
                        "--list", binary], check=True, stdout=subprocess.DEVNULL)
    if cmd == "rustdesk":
        subprocess.run(["qemu-riscv64", str(runtime) + LOADER, "--library-path", paths,
                        "--list", binary.parent / "lib/librustdesk.so"], check=True,
                       stdout=subprocess.DEVNULL)
    if cmd not in {"ritmo", "codium", "rustdesk", "artcraft"}:
        version = subprocess.check_output(qemu + ["--version"], text=True, stderr=subprocess.STDOUT,
                                          timeout=45, env={**os.environ, "HOME": str(stage.parent)})
        if item["version"] not in version:
            raise ValueError(version[:250])
    if cmd == "ritmo":
        launch = "/app/extra/ritmo"

    return launch


def build(item, stage):
    name, cmd = item["name"], item["command"]
    print("Checking", name, item["version"], flush=True)
    app_id = "io.github.temidaradev." + name
    app = BUILD / "apps" / name.lower()
    files = app / "files"
    (files / "bin").mkdir(parents=True)
    desktop = bool(item.get("category"))
    runtime = "Desktop" if desktop else "Terminal"
    branch = "2" if desktop else "1"
    archive = download(item["url"], item["sha256"])
    stage.mkdir()
    commands = unpack_commands(item)
    shutil.copyfile(archive, stage / "payload")
    subprocess.run(["bash", "-ec", commands], cwd=stage, check=True)
    launch = check_elf(item, stage, Path(f"/{runtime.lower()}/platform/usr"), files)
    installed = int(subprocess.check_output(["du", "-sb", stage]).split()[0])
    write_script(files / "bin/apply_extra", commands + f'\ntest -x {item["binary"]}')
    setup = ""
    if cmd == "syncthing":
        setup = 'if (( $# == 0 )); then set -- serve --no-browser; fi\n'
    if cmd == "codium":
        electron_launcher(files, stage)
        setup = "export ZYPAK_BIN=/app/bin ZYPAK_LIB=/app/lib\n"
        launch = "/app/bin/zypak-helper host - " + launch
    write_script(files / "bin" / cmd, setup + f'exec {launch} "$@"')
    flags = ["--metadata=Extra Data=NoRuntime=false",
             f'--extra-data=payload:{item["sha256"]}:{archive.stat().st_size}:{installed}:{item["url"]}']
    if desktop:
        if cmd == "artcraft":
            flags += ["--persist=Artcraft"]
        desktop_files(item, app_id, files, stage)
        flags += ["--socket=wayland", "--socket=fallback-x11", "--share=ipc",
                  "--device=dri", "--env=LP_NUM_THREADS=1", "--env=XDG_DATA_DIRS=/app/extra/share:/app/share:/usr/share"]
    for permission in item.get("permissions", []):
        flags.append({"network": "--share=network", "audio": "--socket=pulseaudio"}[permission])
    (app / "metadata").write_text(
        f"[Application]\nname={app_id}\nruntime=io.github.temidaradev.{runtime}/{ARCH}/{branch}\ncommand={cmd}\n")
    project = item["url"].split("/releases/download/")[0]
    row = [app_id, cmd, item["version"], item["summary"], item["license"], project]
    subprocess.run(["python3", "scripts/appstream.py", files, *row, item["date"]], check=True)
    subprocess.run(["flatpak", "build-finish", *flags, app], check=True)
    with (BUILD / "catalog.tsv").open("a") as f:
        csv.writer(f, delimiter="\t", lineterminator="\n").writerow(row)


if __name__ == "__main__":
    for release in json.loads(Path("apps/releases.json").read_text()):
        with tempfile.TemporaryDirectory() as directory:
            build(release, Path(directory) / "extra")
