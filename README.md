# AchlysX GRUB themes

Two retro ASCII-terminal GRUB themes. The boot menu sits inside the frame drawn in the artwork.

| `adventure` | `kitty` |
|---|---|
| ![adventure](previews/adventure.png) | ![kitty](previews/kitty.png) |
| Green and cyan, Adventure Time tree fort | Neon pink, Hello Kitty hacker |

Pairs well with [achlysx-plymouth-terminal](https://github.com/AchlysX/achlysx-plymouth-terminal), a green terminal boot screen for after GRUB.

## Install

```bash
git clone https://github.com/AchlysX/achlysx-grub-themes.git
cd achlysx-grub-themes
sudo ./install.sh adventure    # or: sudo ./install.sh kitty
```

Reboot. Run the installer again with the other name to switch. It backs up `/etc/default/grub` to `/etc/default/grub.bak-achlysx`.

Works with Debian, Ubuntu, Mint and anything else using `update-grub`, plus Fedora-style `grub2-mkconfig` setups.

## Notes

- Built for **2560x1600** (16:10) so the ASCII art is shown at full detail. The installer sets `GRUB_GFXMODE` to that resolution. If your screen is different, rebuild for it first (see below), e.g. `1920x1080`. Otherwise GRUB falls back to another mode and the menu text will be the wrong size.
- Shows the GRUB countdown inside the frame. If your menu is hidden (`GRUB_TIMEOUT_STYLE=hidden` or `GRUB_TIMEOUT=0`), you won't see the theme at all.
- The preview images are mock-ups rendered with the theme's own layout and fonts, not photos of a real boot.

## Rebuild

`src/` holds the full-size artwork. To change colours, positions or fonts, edit `build.py` and run:

```bash
python3 build.py src/kitty.jpeg src/adventure.jpeg achlysx 1920x1080   # your screen's resolution
```

Needs Python with Pillow, and `grub-mkfont` for the fonts (DejaVu Sans Mono).

## License

The code is MIT licensed (see `LICENSE`). The artwork is fan art: Hello Kitty and Adventure Time characters belong to their respective owners.
