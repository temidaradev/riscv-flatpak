"""Build a shared RISC-V desktop runtime from the Debian packages in /desktop."""
import shutil
import subprocess
from pathlib import Path

src = Path("/desktop/root/usr")
platform = Path("/desktop/platform")
usr = platform / "usr"
for directory in ["files", "export", "usr/bin", "usr/etc/ssl/certs", "usr/share/doc"]:
    (platform / directory).mkdir(parents=True, exist_ok=True)
(platform / "metadata").write_text("[Runtime]\nname=io.github.temidaradev.Desktop\n")

# Preserve plugin directories, helper processes and symlinks for dlopen users.
multi = "lib/riscv64-linux-gnu"
for sub in [multi, "lib/locale", "share/alsa", "share/fonts", "share/X11/xkb",
            "share/X11/locale", "share/glvnd", "share/glib-2.0", "share/gtk-3.0",
            "share/mime", "share/icons", "share/gstreamer-1.0"]:
    shutil.copytree(src / sub, usr / sub, symlinks=True)
(usr / "lib/ld-linux-riscv64-lp64d.so.1").symlink_to("riscv64-linux-gnu/ld-linux-riscv64-lp64d.so.1")
for binary in "bash dash tar gzip dpkg-deb rm ln mkdir chmod mv dirname readlink env cat cp ls uname".split():
    shutil.copy2(src / "bin" / binary, usr / "bin" / binary)
(usr / "bin/sh").symlink_to("dash")
# ALSA and libpulse expect the private library's SONAME on the loader path.
for so in (usr / multi / "pulseaudio").glob("libpulsecommon*.so"):
    (usr / multi / so.name).symlink_to("pulseaudio/" + so.name)
subprocess.run(["glib-compile-schemas", str(usr / "share/glib-2.0/schemas")], check=True)
(usr / "etc/fonts").mkdir()
(usr / "etc/fonts/fonts.conf").write_text("""<fontconfig>
 <dir>/usr/share/fonts</dir><dir>/run/host/fonts</dir><dir>/run/host/user-fonts</dir>
 <cachedir prefix="xdg">fontconfig</cachedir>
</fontconfig>
""")
(usr / "etc/asound.conf").write_text("pcm.!default { type pulse }\nctl.!default { type pulse }\n")
shutil.copy2("/etc/ssl/certs/ca-certificates.crt", usr / "etc/ssl/certs")
for notice in (src / "share/doc").glob("*/copyright"):
    (usr / "share/doc" / notice.parent.name).mkdir(exist_ok=True)
    shutil.copy2(notice, usr / "share/doc" / notice.parent.name)
shutil.copy2("/desktop/packages", usr / "share/doc/debian-packages")
