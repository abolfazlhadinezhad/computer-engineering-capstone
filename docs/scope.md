# Product brief and scope

**Proposal for the entire 3–5 month capstone.** The target is a small or medium business with one administrator responsible for a single network. The administrator needs to identify what changed, judge whether it deserves attention and preserve the decision for later review. An unusual observation alone cannot establish that an intrusion occurred.

![From device activity to a review decision](visuals/scope.png)

[Editable SVG](visuals/scope.svg) · [Research question and evaluation](problem.md)

## Proposed deliverables and acceptance checks

| Capability | Observable completion condition |
| --- | --- |
| Authorized input | Accept one documented flow-summary format via file replay and a local live source. Show source, time range and rejected records. Mark interrupted feeds as stale. |
| Inventory | Find a device by stable identifier, edit its label and role, and view first and last observation times. Distinguish silence from confirmed disconnection. |
| Network overview | Filter traffic volume, active device counts and top destinations by time. Open a device history from the overview. Totals match a known replay. |
| Behavior | Learn per-device ranges from past activity. Show an observed value, expected range and time window for deviations. Report insufficient history for new devices. |
| Alert review | Filter by device and status. Move an alert from open to reviewing to closed with a note and outcome (expected, concerning or unresolved). Preserve the history and export filtered results as CSV. |
| Deployment | Deploy a responsive web interface with authenticated administrator access. Verify that signed-out visitors cannot read records. Provide setup instructions and a reproducible single-computer demo. |
| Research | Compare against a simple baseline, report false alerts and missed incidents, and deliver experiment instructions, project report and paper manuscript. Peer comparison depends on suitable data. |

## Boundaries

Monitor only what the authorized input can observe. Coverage of an entire organization cannot be inferred from one workstation. Exclude payload collection, active network scanning, automatic blocking, router or firewall changes, remote device control, native mobile apps and multi-tenant operations.

## Walkthrough to verify the scope

Replay a scheduled group update and a separate unusual transfer by one workstation. Open the workstation from the overview, inspect the change, document the review and verify the exported record. Repeat with missing history and an interrupted feed. Neither case should appear as confirmed normal activity. This checks workflow behavior. Detection quality requires separate held-out data.
