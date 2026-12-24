# Design records

These editable boards summarize the [scope proposal](../../scope.md) and [research question](../../problem.md). The plan and experiment remain proposals.

| Page | Previews |
| --- | --- |
| 00 Brief and plan | [Brief](brief.png) · [Plan](plan.png) |
| 01 Scope and workflow | [Workflow](workflow.png) · [Acceptance checks](acceptance.png) |
| 02 Research and evaluation | [Evaluation](research.png) |

To recreate the boards in a new blank Figma Design file, load [build.js](build.js) in a Figma plugin context and call `await buildBoards(svg)` with the raw [workflow SVG](../scope.svg) string. The function creates three pages including the starting page. Use the existing editable file for revisions. Check all five frames for overflow and refresh their previews together.
