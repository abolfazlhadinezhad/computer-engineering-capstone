# Zeek | What do two connections tell us about a device?

27 December 2026 · Step 4 · Starting revision 4cf5251

**Question.** Two devices appear in two records each. What extra information survives when the feature vector preserves direction?

![A initiates twice and B responds twice](features.png)

[Four synthetic records](directions.json) · [Device assignment rules](directions.md) · [Executable example](features.py) · [Chart source](features.svg) · [Rendered chart](features.png)

## Define one observation

One row describes a known device seen in the interval from second 100 inclusive to 140 exclusive. This illustrative window covers all four synthetic records. The start timestamp assigns each record to one window. Each input record is assumed unique. The role fields come from the [previous field review](fields.md). Python is used for this offline example. The production language remains open.

| Feature | Calculation | What it cannot establish |
| --- | --- | --- |
| Initiated | Count records with this device as originator | Whether the attempt succeeded |
| Responder appearances | Count records with this device on the responder side | Whether a reply was observed |
| Distinct destinations | Count distinct responder addresses for records initiated by the device, including internal addresses | Whether these destinations are new or correspond to distinct services |

## Follow the records

At 100, A initiates to B. At 110, A initiates to the external service. At 120, the external service initiates to B. At 130, the local originator has no assigned owner. The last endpoint contributes to a separate quality count. The first record contributes to both devices in different roles.

| Device | Initiated | Responder appearances | Distinct destinations |
| --- | ---: | ---: | ---: |
| A | 2 | 0 | 2 |
| B | 0 | 2 | 0 |

B has zero initiated destinations and two observed peers. A device absent from the trace has no row. The example cannot distinguish silence from interrupted collection. Counts alone provide no security verdict.

For each device, a set stores destination addresses once and counters retain repeated activity. With the fixed inventory, processing takes one pass over records plus sorting observed device names. Memory grows with devices and distinct device-destination pairs. The illustrative ownership lookup scans the assignment list for each local endpoint.

## Feature readiness

| Candidate | Evidence required |
| --- | --- |
| Directional payload and send-to-receive ratio | Byte fields are available in these examples. Define missing counts and a zero denominator before using a ratio. |
| Previously unseen destinations | Earlier observations for the same device, a lookback period and a minimum coverage rule |
| Duration, ports and unsuccessful attempts | Additional fields omitted from these reduced records. State interpretation depends on protocol and visibility. |
| Periodicity and variation | Multiple comparable windows with reliable timestamps and coverage |

## Verify

From the repository root run `python -B docs/reviews/zeek/features.py` with Python 3 and assertions enabled. It imports the earlier directions module and reads the adjacent fixture. Expected vectors are A (2, 0, 2) and B (0, 2, 0), with one unassigned local endpoint. Checks cover reordered records, window boundaries, an empty window, a repeated destination and reassignment to C. Missing required keys or invalid addresses fail the exercise. Production ingestion and duplicate handling remain open.

All records are invented. There is no live capture, model training, train/test split or random seed. The baseline is the two appearances per device. The result illustrates information lost by collapsing direction. It cannot measure detection accuracy.
