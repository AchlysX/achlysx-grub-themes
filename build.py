"""Build the AchlysX GRUB theme (two variants) from the two framed backgrounds.
   python3 build.py src/kitty.jpeg src/adventure.jpeg achlysx [WIDTHxHEIGHT]
The resolution (default 2560x1600) should be your screen's native one, so the
art is shown at full detail; install.sh sets GRUB_GFXMODE to it. Fonts and spacing
scale with the screen height. Art that doesn't match the screen's shape gets
black bars (invisible on these black images) instead of being stretched."""
import sys, os, subprocess
from PIL import Image

pink_src, green_src, OUT = sys.argv[1:4]
SW, SH = map(int, (sys.argv[4] if len(sys.argv) > 4 else "2560x1600").lower().split("x"))
K = SH / 800                                        # sizes below were designed at 800 px tall
px = lambda n: max(1, round(n * K))
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):                           # drop old fonts/images from other resolutions
    os.remove(os.path.join(OUT, f))

def letterbox(src, dst):
    """Fit the art into the screen's shape with black bars; return the layout in art pixels."""
    im = Image.open(src).convert("RGB")
    W, H = im.size
    if W / H > SW / SH:                             # art wider than screen: bars top/bottom
        cw, ch = W, round(W * SH / SW)
    else:                                           # art taller: bars left/right
        cw, ch = round(H * SW / SH), H
    canvas = Image.new("RGB", (cw, ch), (0, 0, 0))
    ox, oy = (cw - W) // 2, (ch - H) // 2
    canvas.paste(im, (ox, oy))
    canvas.resize((SW, SH), Image.LANCZOS).save(os.path.join(OUT, dst), optimize=True)
    return cw, ch, ox, oy

def solid(name, rgb, size=(8, 8)):
    Image.new("RGB", size, rgb).save(os.path.join(OUT, name))

hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

# Fonts (DejaVu Sans Mono, the same face the backgrounds use)
BIG, SMALL = px(20), px(14)
D = "/usr/share/fonts/truetype/dejavu/"
for f, size, name in [("DejaVuSansMono.ttf", BIG, f"mono-{BIG}.pf2"),
                      ("DejaVuSansMono-Bold.ttf", BIG, f"mono-bold-{BIG}.pf2"),
                      ("DejaVuSansMono.ttf", SMALL, f"mono-{SMALL}.pf2")]:
    subprocess.run(["grub-mkfont", "-s", str(size), "-o", os.path.join(OUT, name), D + f], check=True)

# Menu box inside each picture's frame, in art pixels (x0, y0, x1, y1), measured from the frame lines
VARIANTS = {
    "kitty":     dict(src=pink_src,  bg="kitty.png",     box=(178, 335, 1265, 1190), timeout_y=1222,
                      item="#e85aa0", sel_bg="#df1686", sel_fg="#000000", accent="#df1686"),
    "adventure": dict(src=green_src, bg="adventure.png", box=(182, 385, 1050, 1175), timeout_y=1204,
                      item="#64ed2d", sel_bg="#64ed2d", sel_fg="#000000", accent="#18dce8"),
}
solid("terminal_box_c.png", (0, 0, 0))
open(os.path.join(OUT, "resolution.txt"), "w").write(f"{SW}x{SH}\n")

for name, v in VARIANTS.items():
    CW, CH, ox, oy = letterbox(v["src"], v["bg"])
    x0, y0, x1, y1 = v["box"]
    # GRUB only takes whole percentages, optionally plus pixels: "6%+10"
    def pos(n, total, screen):
        exact = n / total
        whole = int(exact * 100)
        extra = round((exact - whole / 100) * screen)
        return f"{whole}%+{extra}" if extra else f"{whole}%"
    X = lambda n: pos(n, CW, SW)
    Y = lambda n: pos(n, CH, SH)
    solid(f"select-{name}_c.png", hexrgb(v["sel_bg"]))
    theme = f'''# AchlysX GRUB theme — "{name}" variant, built for {SW}x{SH} by build.py
desktop-image: "{v['bg']}"
desktop-color: "#000000"
title-text: ""
message-font: "DejaVu Sans Mono Regular {SMALL}"
message-color: "{v['item']}"
message-bg-color: "#000000"
terminal-font: "DejaVu Sans Mono Regular {SMALL}"
terminal-box: "terminal_box_*.png"

+ boot_menu {{
    left = {X(x0 + ox)}
    top = {Y(y0 + oy)}
    width = {X(x1 - x0)}
    height = {Y(y1 - y0)}
    item_font = "DejaVu Sans Mono Regular {BIG}"
    selected_item_font = "DejaVu Sans Mono Bold {BIG}"
    item_color = "{v['item']}"
    selected_item_color = "{v['sel_fg']}"
    selected_item_pixmap_style = "select-{name}_*.png"
    item_height = {px(36)}
    item_padding = {px(14)}
    item_spacing = {px(8)}
    icon_width = 0
    icon_height = 0
    scrollbar = false
}}

+ label {{
    id = "__timeout__"
    text = "> AUTO-BOOT IN %d s"
    font = "DejaVu Sans Mono Regular {SMALL}"
    color = "{v['accent']}"
    align = "center"
    left = {X(x0 + ox)}
    top = {Y(v['timeout_y'] - 14 + oy)}
    width = {X(x1 - x0)}
    height = {px(20)}
}}
'''
    open(os.path.join(OUT, f"theme-{name}.txt"), "w").write(theme)
print(f"built for {SW}x{SH}:", sorted(os.listdir(OUT)))
