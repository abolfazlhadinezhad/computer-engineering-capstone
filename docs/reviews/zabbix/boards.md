# Visual record | Zabbix

[Product review](README.md) · [Shared source](boards.js) · [Project records](../../../README.md)

| Board | Editable | Preview |
| --- | --- | --- |
| Collection, processing and storage | [SVG](01-data.svg) | [PNG](01-data.png) |
| Administrator review | [SVG](02-review.svg) | [PNG](02-review.png) |
| Individual and group behavior | [SVG](03-peers.svg) | [PNG](03-peers.png) |
| Experimental controls | [SVG](04-test.svg) | [PNG](04-test.png) |

These are original explanatory diagrams. Values in the peer example are synthetic. They do not measure product performance.

## Rebuild

From this directory, run `node --check boards.js` and `node boards.js` to regenerate the four SVG files. The following Python command uses PyMuPDF to render PNGs at the original 1120 by 700 dimensions.

```sh
python -c "from pathlib import Path; import pymupdf as p; [p.open(str(f))[0].get_pixmap().save(str(f.with_suffix('.png'))) for f in Path('.').glob('0*.svg')]"
```

Check that all labels fit, the two bar charts share a scale and the median differences are 0 and +70 MB. Rendering may vary with fonts.

## Design handoff

The four SVGs are portable. For native editable text, the Figma branch of boards.js uses the same scene data. Use it as the main script of a local development plugin inside the existing capstone Design file. It looks for the competitive analysis page, otherwise tries to create it from the research page and falls back to the research page if page creation throws. It checks for a prior first frame before writing. Verify the four frame IDs, labels and connectors after import. Keep file links private.

**Verification status.** Local render and source checks completed. Figma publication and native layout checks are pending due to the connector quota. No live Zabbix test was performed.
