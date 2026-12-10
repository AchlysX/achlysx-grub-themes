#!/bin/bash
# Install the AchlysX GRUB theme and pick a variant.
#   sudo ./install.sh adventure   # green Adventure Time / AchlysX
#   sudo ./install.sh kitty       # pink Hello Kitty / MIMEOW
# Run it again with the other name to switch.
set -e
[ "$(id -u)" -eq 0 ] || { echo "Run with sudo"; exit 1; }
V="${1:-}"; case "$V" in adventure|kitty) ;; *) echo "Usage: sudo $0 adventure|kitty"; exit 1;; esac
SRC="$(cd "$(dirname "$0")" && pwd)/achlysx"
if [ -d /boot/grub2 ] && [ ! -d /boot/grub ]; then G=/boot/grub2; else G=/boot/grub; fi
DEST="$G/themes/achlysx"
rm -rf "$DEST"; mkdir -p "$DEST"; cp "$SRC"/* "$DEST"/
cp -a /etc/default/grub /etc/default/grub.bak-achlysx
if grep -q '^GRUB_THEME=' /etc/default/grub; then
    sed -i "s|^GRUB_THEME=.*|GRUB_THEME=\"$DEST/theme-$V.txt\"|" /etc/default/grub
else
    echo "GRUB_THEME=\"$DEST/theme-$V.txt\"" >> /etc/default/grub
fi
# The theme is laid out for 1280x800 (16:10); other sizes still work, text just looks smaller or larger
# Run GRUB at the resolution the theme was built for (see resolution.txt), so the art is sharp
RES="$(cat "$SRC/resolution.txt" 2>/dev/null || echo 2560x1600)"
sed -i '/^GRUB_GFXMODE=/d' /etc/default/grub
echo "GRUB_GFXMODE=\"$RES,auto\"" >> /etc/default/grub
sed -i 's/^GRUB_TERMINAL_OUTPUT=.*console.*/#&/' /etc/default/grub   # a console-only setting hides themes
if command -v update-grub >/dev/null; then update-grub
elif command -v grub2-mkconfig >/dev/null; then grub2-mkconfig -o "$G/grub.cfg"
else grub-mkconfig -o "$G/grub.cfg"; fi
echo; grep '^GRUB_THEME=' /etc/default/grub; echo "Done. Reboot to see it. Backup: /etc/default/grub.bak-achlysx"
