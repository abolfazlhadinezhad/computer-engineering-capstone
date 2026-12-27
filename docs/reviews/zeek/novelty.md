# Zeek | New destination or insufficient history?

27 December 2026 · Step 5 · Starting revision 49e9573

**Question.** Can a destination be called new when the device has no earlier outgoing records? This offline example separates lack of evidence from a change in observed behavior.

![Destination comparison across two windows](novelty.png)

[Prior synthetic records](directions.json) · [Current synthetic records](current.json) · [Address assignments](directions.py) · [Replay and checks](novelty.py) · [Editable chart](novelty.svg) · [Rendered chart](novelty.png)

## From counts to sets

[Step 4](features.md) counted distinct destinations. Device A has two in each window, yet one changed. Retaining the sets exposes that change. Assign the originator to its device at the start timestamp. Only known local originators contribute. A destination is an address, so changes in service or ownership behind that address remain invisible.

Use synthetic seconds 100 inclusive to 140 exclusive as history, then 140 inclusive to 180 exclusive for comparison. These adjacent 40-second windows fit the teaching fixture. The input combines four earlier records with five invented records containing only time and endpoints. No external traffic or trained model is involved.

For each device, collect prior and current destination sets separately. Do not update the prior set during scoring. Evaluate each distinct current destination once, in this order.

| Condition | Result | Interpretation |
| --- | --- | --- |
| Present in prior set | seen | A previous observation remains evidence even during partial coverage |
| Absent and prior coverage incomplete or unknown | coverage_unknown | A collection gap could explain the absence |
| Complete coverage assumed but no prior initiated destinations | insufficient_history | Cold start for this feature, including devices previously seen only as responders |
| Otherwise | new_to_window | Current destination absent from the previous window |

The caller supplies the coverage assumption for the whole prior window. It cannot be inferred from these nine records. One prior destination is the minimum for this exercise. No evidence yet supports that threshold for a deployed system. The replay scores observed pairs only. A silent current device receives no classification.

## Trace the result

- A had contacted 192.0.2.20 and 198.51.100.8. At second 140 it revisits the latter. At seconds 145 and 146 it contacts 203.0.113.7. Two records contribute one distinct new address.
- B appears in the prior data only as a responder. A connection from 198.51.100.8 to B does not establish that B previously initiated contact with that address.
- C takes over 192.0.2.10 at second 150. It contacts 198.51.100.8 at that instant. Its history starts empty despite A's earlier use of the same source address.

Under complete prior coverage there are four device-destination pairs. One is seen, one is new to the window and two have insufficient history. With coverage unknown, the seen pair remains seen and the other three become uncertain. No security verdict follows from novelty alone.

## Reproduce

Run `python -B docs/reviews/zeek/novelty.py` from the repository root with Python 3 and assertions enabled. The standard library and adjacent ownership module suffice. The checks cover input order, repeated destinations, window boundaries, ownership transfer, unknown sources and incomplete coverage. Invalid window order raises ValueError. Inputs must supply a numeric timestamp and valid endpoint addresses. The result cannot establish lifetime novelty or normal behavior from two short windows.
