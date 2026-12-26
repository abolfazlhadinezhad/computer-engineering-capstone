# Lab 11 | What changes when the same traffic is averaged for longer?

26 December 2026 · Starting revision a96f21a · Offline replay of [Lab 10](../rate/README.md)

**Result.** With the same total traffic, the largest one-second average was 4.646 Mbps. The largest ten-second average was 0.472 Mbps, 89.83% lower. Short peaks recur roughly every ten seconds in this trace. The counter alone cannot identify their source or establish an anomaly.

![Six aggregation widths on a shared vertical scale](windows.png)

[Source counter](../rate/counter.csv) · [Calculation](analyze.py) · [All 244 bins](bins.csv) · [Plot code](plot.py) · [Editable SVG](windows.svg)

## Hold the observation period fixed

We reused 2,476 local Linux eth0 counter reads from the shared agent and server namespace. No extra traffic, packets, external dataset, random seed or model split was involved. This test varies aggregation width offline. It cannot measure how a live change in polling would affect overhead.

1. Assign each counter read the midpoint between its two timestamps. Reject decreasing counters, missing coverage and gaps over one second.
2. Estimate cumulative bytes at each whole second by linear interpolation between adjacent readings. This assumes a constant rate within that short gap. Packet timing within the gap remains unknown.
3. Use exactly 11:09:00 through 11:12:00 UTC on 26 December 2026. Those edges yield 26,558,877 and 37,138,510 bytes. Lab 10 used read midpoints 180.007539 seconds apart. Here the same byte difference spans exactly 180 seconds, explaining the small change in mean.
4. Subtract the endpoint counts of each non-overlapping window, multiply by eight and divide by its width in seconds. Use one second as the reference. All six partitions account for 10,579,633 bytes.

## Results in decimal kbps

| Width | Bins | Mean | Minimum | Maximum | Population SD |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 s | 180 | 470.206 | 0.000 | 4646.104 | 1341.735 |
| 5 s | 36 | 470.206 | 5.613 | 936.067 | 461.362 |
| 10 s | 18 | 470.206 | 468.510 | 472.422 | 1.090 |
| 30 s | 6 | 470.206 | 469.858 | 470.447 | 0.228 |
| 60 s | 3 | 470.206 | 470.127 | 470.312 | 0.078 |
| 180 s | 1 | 470.206 | 470.206 | 470.206 | 0.000 |

The maximum one-second bin starts at 11:09:45 UTC. As an illustrative threshold chosen after inspection, 21 one-second bins exceed 1 Mbps and carry 98.11% of the estimated bytes. No five-second or longer bin exceeds that threshold. Consecutive high bins may belong to one burst. These are counts of intervals, not separate incidents. A single 180-second bin necessarily has zero population standard deviation and tells us nothing about variation inside it.

The alignment matters. For example, elevated readings at offsets 105 and 106 seconds split activity across adjacent seconds. The one-second maximum is itself an average. A production window choice needs other traces, shifted boundaries and labeled events. A candidate for the capstone is to retain short-window maxima alongside longer averages.

## Replay

From the repository root run the following with Python 3. Only the plot rendering requires PyMuPDF.

```powershell
python labs/zabbix/windows/analyze.py
python -B labs/zabbix/windows/plot.py
```

The analysis prints width, count, mean, minimum, maximum, population standard deviation in bps and peak offset in seconds. It checks full coverage and conservation of traffic volume. The plot reads the regenerated bins.csv. Keep the archived input unchanged.
