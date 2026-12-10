"""Build the AchlysX GRUB theme (two variants) from the two framed backgrounds.
   python3 build.py src/kitty.jpeg src/adventure.jpeg achlysx
The backgrounds are 16:9; the screen (GRUB_GFXMODE 1280x800) is 16:10, so they are
letterboxed with black (invisible on these black images) instead of stretched."""
import sys, os, subprocess
from PIL import Image

pink_src, green_src, OUT = sys.argv[1:4]
SW, SH = 1280, 800
os.makedirs(OUT, exist_ok=True)

def letterbox(src, dst):
    im = Image.open(src).convert("RGB")
    W, H = im.size                                  # 2688x1512
    canvas = Image.new("RGB", (W, W * 10 // 16), (0, 0, 0))
    canvas.paste(im, (0, (canvas.height - H) // 2))
    canvas.resize((SW, SH), Image.LANCZOS).save(os.path.join(OUT, dst), optimize=True)
    return W, H, (canvas.height - H) // 2, canvas.height

def solid(name, rgb, size=(8, 8)):
    Image.new("RGB", size, rgb).save(os.path.join(OUT, name))

hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

# Fonts (DejaVu Sans Mono, the same face the backgrounds use)
D = "/usr/share/fonts/truetype/dejavu/"
for f, size, name in [("DejaVuSansMono.ttf", 20, "mono-20.pf2"),
                      ("DejaVuSansMono-Bold.ttf", 20, "mono-bold-20.pf2"),
                      ("DejaVuSansMono.ttf", 14, "mono-14.pf2")]:
    subprocess.run(["grub-mkfont", "-s", str(size), "-o", os.path.join(OUT, name), D + f], check=True)

# Menu box inside each picture's frame, in source pixels (x0, y0, x1, y1), measured from the frame lines
VARIANTS = {
    "kitty":     dict(src=pink_src,  bg="kitty.png",     box=(178, 335, 1265, 1190), timeout_y=1222,
                      item="#e85aa0", sel_bg="#df1686", sel_fg="#000000", accent="#df1686"),
    "adventure": dict(src=green_src, bg="adventure.png", box=(182, 385, 1050, 1175), timeout_y=1204,
                      item="#64ed2d", sel_bg="#64ed2d", sel_fg="#000000", accent="#18dce8"),
}
solid("terminal_box_c.png", (0, 0, 0))

for name, v in VARIANTS.items():
    W, H, pad, CH = letterbox(v["src"], v["bg"])
    x0, y0, x1, y1 = v["box"]
    # GRUB only takes whole percentages, optionally plus pixels: "6%+10" (pixels for the 1280x800 mode)
    def pct(n, d):
        exact = n / d
        whole = int(exact * 100)
        px = round((exact - whole / 100) * (SW if d == W else SH))
        return f"{whole}%+{px}" if px else f"{whole}%"
    solid(f"select-{name}_c.png", hexrgb(v["sel_bg"]))
    theme = f'''# AchlysX GRUB theme — "{name}" variant (built by build.py)
desktop-image: "{v['bg']}"
desktop-color: "#000000"
title-text: ""
message-font: "DejaVu Sans Mono Regular 14"
message-color: "{v['item']}"
message-bg-color: "#000000"
terminal-font: "DejaVu Sans Mono Regular 14"
terminal-box: "terminal_box_*.png"

+ boot_menu {{
    left = {pct(x0, W)}
    top = {pct(y0 + pad, CH)}
    width = {pct(x1 - x0, W)}
    height = {pct(y1 - y0, CH)}
    item_font = "DejaVu Sans Mono Regular 20"
    selected_item_font = "DejaVu Sans Mono Bold 20"
    item_color = "{v['item']}"
    selected_item_color = "{v['sel_fg']}"
    selected_item_pixmap_style = "select-{name}_*.png"
    item_height = 36
    item_padding = 14
    item_spacing = 8
    icon_width = 0
    icon_height = 0
    scrollbar = false
}}

+ label {{
    id = "__timeout__"
    text = "> AUTO-BOOT IN %d s"
    font = "DejaVu Sans Mono Regular 14"
    color = "{v['accent']}"
    align = "center"
    left = {pct(x0, W)}
    top = {pct(v['timeout_y'] - 14 + pad, CH)}
    width = {pct(x1 - x0, W)}
    height = 20
}}
'''
    open(os.path.join(OUT, f"theme-{name}.txt"), "w").write(theme)
print("built", sorted(os.listdir(OUT)))
