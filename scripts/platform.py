"""Assemble a small Debian runtime. Copy only the shared objects we actually use."""
import re
import shutil
import subprocess
from pathlib import Path

src = Path("/desktop/root")
platform = Path("/desktop/platform")
usr = platform / "usr"
multi = Path("lib/riscv64-linux-gnu")
libs = src / "usr" / multi
for directory in ["files", "export", "usr/bin", "usr/etc/ssl/certs", "usr/share/doc"]:
    (platform / directory).mkdir(parents=True, exist_ok=True)
(platform / "metadata").write_text("[Runtime]\nname=io.github.temidaradev.Desktop\n")

# Include modules that ALSA, Mesa, the Rust window backend and glibc open at runtime.
needed = set("""
ld-linux-riscv64-lp64d.so.1 libc.so.6 libm.so.6 libpthread.so.0 libdl.so.2 librt.so.1
libresolv.so.2 libgcc_s.so.1 libssl.so.3 libcrypto.so.3 libdbus-1.so.3 libopus.so.0
libasound.so.2 alsa-lib/libasound_module_pcm_pulse.so alsa-lib/libasound_module_ctl_pulse.so
libfontconfig.so.1 libfreetype.so.6 libwayland-client.so.0 libwayland-cursor.so.0
libwayland-egl.so.1 libxkbcommon.so.0 libxkbcommon-x11.so.0 libxcb.so.1
libX11.so.6 libX11-xcb.so.1 libXcursor.so.1 libXrandr.so.2 libxcb-render.so.0
libxcb-xfixes.so.0 libxcb-shape.so.0 libEGL.so.1 libEGL_mesa.so.0 libGLESv2.so.2
dri/swrast_dri.so
""".split())
seen = set()
while needed:
    name = needed.pop()
    if name in seen:
        continue
    seen.add(name)
    source = libs / name
    if not source.is_file():
        source = libs / "pulseaudio" / name
    target = usr / multi / name
    target.parent.mkdir(exist_ok=True, parents=True)
    shutil.copy2(source, target)
    dynamic = subprocess.check_output(["riscv64-linux-gnu-readelf", "-d", target], text=True)
    needed.update(re.findall(r"\(NEEDED\).*?\[(.*?)\]", dynamic))
(usr / "lib/ld-linux-riscv64-lp64d.so.1").symlink_to("riscv64-linux-gnu/ld-linux-riscv64-lp64d.so.1")
for sub in ["share/alsa", "share/fonts", "share/X11/xkb", "share/X11/locale", "share/glvnd"]:
    shutil.copytree(src / "usr" / sub, usr / sub, symlinks=True)
(usr / "etc/fonts").mkdir()
(usr / "etc/fonts/fonts.conf").write_text("""<fontconfig>
 <dir>/usr/share/fonts</dir><dir>/run/host/fonts</dir><dir>/run/host/user-fonts</dir>
 <cachedir prefix="xdg">fontconfig</cachedir>
</fontconfig>
""")
(usr / "etc/asound.conf").write_text("pcm.!default { type pulse }\nctl.!default { type pulse }\n")
shutil.copy2("/etc/ssl/certs/ca-certificates.crt", usr / "etc/ssl/certs")
for notice in (src / "usr/share/doc").glob("*/copyright"):
    (usr / "share/doc" / notice.parent.name).mkdir(exist_ok=True)
    shutil.copy2(notice, usr / "share/doc" / notice.parent.name)
shutil.copy2("/desktop/packages", usr / "share/doc/debian-packages")
