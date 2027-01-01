from pathlib import Path
from PIL import Image, ImageDraw

files = sorted(Path("tmp/report_render").glob("page-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
for start in range(0, len(files), 9):
    sheet = Image.new("RGB", (825, 1080), "#d9ddd9")
    for pos, path in enumerate(files[start:start + 9]):
        page_no = start + pos + 1
        page = Image.open(path).convert("RGB")
        page.thumbnail((255, 330))
        tile = Image.new("RGB", (275, 360), "white")
        tile.paste(page, ((275 - page.width) // 2, 22))
        ImageDraw.Draw(tile).text((9, 5), f"Page {page_no}", fill="#111111")
        sheet.paste(tile, ((pos % 3) * 275, (pos // 3) * 360))
    sheet.save(Path("tmp/report_render") / f"contact-{start // 9 + 1}.png")
