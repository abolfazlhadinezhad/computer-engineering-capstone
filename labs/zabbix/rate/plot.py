"""Build the editable plot from archived readings using the standard library."""
from compare import ROOT, SEC, compare, read

rows, rates = read("counter.csv"), read("rates.csv")
left, right, dt, elapsed, estimate, stored, error, low, high = compare(rows, rates)
points = [(a + b, value) for a, value, b in rows]
start = sum(left[0][::2])
end = sum(right[0][::2])
# Use non-overlapping bins to make within-window variation visible.
edges = [min(points, key=lambda p: abs(p[0] - (start + (end - start) * i / 18))) for i in range(19)]
bins = [16 * SEC * (b - a) / (t1 - t0) / 1000 for (t0, a), (t1, b) in zip(edges, edges[1:])]
ceiling = (int(max(bins + [stored/1000]) / 100) + 1) * 100
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="575">',
       '<rect width="1080" height="575" rx="18" fill="#102536"/>',
       '<g font-family="Arial" fill="#f1f7f9">']


def label(x, y, text, size=17, color="#f1f7f9"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{text}</text>')


def height(rate):
    return 256 * rate / ceiling


label(44, 44, "LAB 10    /    ETH0 RECEIVE RATE    /    26 DEC 2026    /    11:09–11:12 UTC", 16, "#98efcf")
label(44, 95, "One interval, two measurements", 35)
label(44, 139, f"Linux    {estimate:,.2f} bps", 22, "#98efcf")
label(390, 139, f"Zabbix    {stored:,} bps", 22, "#ffca9d")
label(760, 139, f"Gap    {error:,.2f} bps", 22)
label(44, 182, "kbps")
for i in range(5):
    y = 459 - 64 * i
    label(44, y + 6, f"{ceiling*i/4:g}", 15)
    svg.append(f'<path d="M92 {y}h936" stroke="#385365"/>')
for i, value in enumerate(bins):
    h = height(value)
    svg.append(f'<rect x="{95+i*52}" y="{459-h:.2f}" width="46" height="{h:.2f}" fill="#98efcf"/>')
for i in range(7):
    label(87 + 156*i, 485, str(i*30))
svg.append(f'<path d="M92 {459-height(stored/1000):.2f}h936" stroke="#ff9b62" stroke-width="4"/>')
label(44, 537, "Bars   /   Linux, ~10 s bins", 18, "#98efcf")
label(370, 537, "Line   /   Zabbix, full interval", 18, "#ffca9d")
label(865, 537, "Elapsed seconds")
(ROOT / "rate.svg").write_text("\n".join(svg + ["</g></svg>"]), encoding="utf-8")
