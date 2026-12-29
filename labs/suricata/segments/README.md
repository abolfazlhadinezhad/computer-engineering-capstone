# Lab 03 | Can a single marker span two segments?

29 December 2026 · Based on [Lab 02](../trace/README.md) at 66f948a · [Runner](compare.py) · [Editable diagram](split.svg) · [Rendered image](split.png)

**Brief.** Compare two deliveries of the same harmless request. Verify the actual Transmission Control Protocol (TCP) segment boundaries before interpreting the sensor output. Both runs reported one matching alert per case.

![Frames 4 and 6 contain separate parts of the marker. The split exchange has two additional frames.](split.png)

## 1. Control the content

The earlier [generator](../../zeek/exchange.py) repeated the word sixteen times. Splitting only its first occurrence would leave fifteen complete matches, so that design could not test this question. Lab 03 sends exactly one lowercase `capstone` followed by 120 periods. The 1,024-byte reply is unchanged. The original dashboard modes retain their earlier requests.

- **A, baseline.** Send the 128 bytes together.
- **B, split.** The server receives the first three bytes before the client sends the remaining 125. The server replies only after checking the whole request.

Both use the same local client and server addresses, ports, generator and [rule 1000001 revision 1](../../../docs/reviews/suricata/marker.rules). Timestamps and initial sequence numbers vary. The two captures are independent. There is no external traffic, training data or random seed.

## 2. Run and inspect

Use Docker Desktop with Linux containers, the repository checkout and Python 3.11 or newer with assertions enabled. From the repository root in PowerShell, run twice for independent captures.

```powershell
python -B labs/suricata/segments/compare.py
python -B labs/suricata/segments/compare.py
```

The runner uses temporary digest-pinned containers with networking disabled. First use may require image downloads. Only the generator receives raw socket capability for loopback. The [Lab 02 reader](../trace/check.py) passes each saved file read-only to Zeek 9.0.2 and Suricata 8.0.2 in separate workers. Both ignore loopback checksums as in Lab 02. Suricata uses one processing thread and the single reviewed rule. Neither dashboard button launches Lab 03.

Each invocation saves a private folder under `labs/suricata/runs/segments/<run>/`. Inspect `summary.json` and the two case folders, `single` and `split`. Each holds `local.pcap` (packet capture) and `records.json` (Zeek record followed by Suricata records in JavaScript Object Notation). Keep these generated files local.

## 3. Verify boundaries before scoring

The script reads payload bytes from the capture, checks the relative sequence and acknowledgement numbers, compares the complete request and reply with the expected bytes and verifies the actual segment lengths. An application write alone is insufficient evidence of segmentation. The [earlier eight-byte model](../../../docs/reviews/suricata/stream.py) independently checks the first eight bytes by relative offset.

| Measured field | Single | Split |
| --- | ---: | ---: |
| Client data frames | 4 | 4 and 6 |
| Request payload lengths | 128 | 3 and 125 |
| Relative sequence numbers at data start | 1 | 1 and 4 |
| Complete marker in any one request segment | Yes | No |
| Reconstructed marker | Yes | Yes |
| Zeek request and reply bytes | 128 and 1,024 | 128 and 1,024 |
| Frames in the exchange | 10 | 12 |
| Internet Protocol (IP) bytes | 1,688 | 1,792 |
| Captured frame bytes | 1,828 | 1,960 |
| Matching alerts | 1 | 1 |
| Frame referenced by alert | 8 | 10 |

Both trials reproduced this table. The `alerts` list in the printed summary contains frame numbers. Its length is the number of alerts. The frame tuples show number, sender (C for client, S for server), payload bytes and frame bytes.

In B, frame 4 carries `cap`. Frame 5 acknowledges it. Frame 6 carries `stone` and the padding. Frame 7 acknowledges the rest. The first server reply with data moves from frame 6 to frame 8. Both alerts refer to the client's closing frame, which contains no payload. Comparing frame numbers cannot establish a latency change.

## 4. Account for the difference

In A the request occupies a 194-byte frame. In B its two frames occupy 69 + 191 = 260 bytes. The extra 66 bytes are headers. The additional acknowledgement accounts for another 66. Across both directions, the extra 132 bytes consist of 104 IP and TCP header bytes plus 28 Ethernet header bytes. Application volume stays at 1,152 bytes. The checker reconciles counts independently for each direction. Zeek reported normal establishment and termination (state `SF`) and zero missed bytes.

A literal search on individual segments misses the split marker. The model and the real stream-aware rule both recognized it. This comparison tests a benign literal under one configuration. It cannot establish general detection accuracy, a universal alert count or the exact internal scheduling decision.

## 5. Failure and interpretation

If the layout differs, keep the capture and inspect it before comparing engines. The reader assumes complete, ordered loopback traffic without retransmissions. A missing alert fails the final check after the summary is written. Earlier failures may leave only partial results. A changed marker, duplicate complete word or incorrect reply invalidates the comparison.

For a device profile, store payload volume separately from packet count and capture size. The observed traffic overhead changed even though the application sent identical bytes. A larger frame count alone cannot identify a harmful transfer.
