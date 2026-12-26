"""Render bins.csv as a common-scale SVG, with an optional PNG via PyMuPDF."""
import csv
from analyze import ROOT, WIDTHS

with (ROOT / "bins.csv").open() as stream:
    data = list(csv.DictReader(stream))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="868">',
       '<rect width="1160" height="868" rx="20" fill="#102536"/>',
       '<g font-family="Arial" fill="#f1f7f9">']


def text(x, y, label, size=17, color="#f1f7f9", weight="normal"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{label}</text>')


text(42, 42, "LAB 11    /    ETH0 RECEIVE RATE    /    26 DEC 2026    /    11:09–11:12 UTC", 16, "#98efcf")
text(42, 93, "What disappears in a ten-second average?", 36, weight="bold")
text(42, 134, "All rows use the same scale, 0 to 5 Mbps. The orange line marks the shared mean of 0.470 Mbps.", 19)
text(42, 181, "Window")
text(978, 181, "Peak (Mbps)")
for i in range(7):
    x = 138 + 135*i
    text(x-6, 181, str(i*30) + "s", 15)
    svg.append(f'<path d="M{x} 195v587" stroke="#345266"/>')
for row, width in enumerate(WIDTHS):
    values = [float(r["bps"])/1e6 for r in data if int(r["width_s"]) == width]
    y = 277 + row*101
    text(42, y-28, f"{width} s", 21, weight="bold")
    text(978, y-28, f"{max(values):.4f}", 22, "#98efcf")
    svg.append(f'<path d="M138 {y}h810" stroke="#547080"/>')
    for j, v in enumerate(values):
        h = 16*v
        svg.append(f'<rect x="{138+4.5*j*width}" y="{y-h:.4f}" width="{4.5*width-0.7}" height="{h:.4f}" fill="#98efcf"/>')
    svg.append(f'<path d="M138 {y-16*sum(values)/len(values):.4f}h810" stroke="#ffa670" stroke-width="1.7" stroke-dasharray="6 4"/>')
text(42, 834, "Each bar represents the average rate over one non-overlapping interval. Time starts at 11:09:00 UTC.", 18)
path = ROOT / "windows.svg"
path.write_text("\n".join(svg + ["</g></svg>"]), encoding="utf-8")
import pymupdf
with pymupdf.open(path) as doc:
    doc[0].get_pixmap().save(ROOT / "windows.png")
