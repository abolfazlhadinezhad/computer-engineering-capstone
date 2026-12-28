# Suricata | From packet capture to a split marker

28 December 2026 · Review 03, step 4 · Suricata 8.0.2 reference · Builds on [step 3](marker.md) at b2645d4

**Brief.** A client sends eight bytes on one established Transmission Control Protocol (TCP) connection. One segment carries `cap`, the next carries `stone`. Searching each packet separately finds neither a complete marker nor evidence that the whole stream lacks it. How can the detector see the word?

| What to inspect | Editable source | Image |
| --- | --- | --- |
| Responsibilities and thread handoff | [Packet path](pipeline.svg) | [Preview](pipeline.png) |
| Byte positions and missing data | [Reassembly](stream.svg) | [Preview](stream.png) |

[Offline exercise](stream.py) · [Literal matcher](marker.py) · [Candidate rule](marker.rules)

## 1. Follow one saved packet

![Saved packets pass through capture, decoding, flow tracking, stream handling, detection and configured output](pipeline.png)

Read the upper row from left to right and the lower row from right to left. These are responsibilities. One worker can perform several of them, and processing can revisit the same state on each packet.

1. **Capture.** A reader takes a timestamped packet from a packet capture (PCAP) file. This exercise assumes the opening handshake and both traffic directions were visible. A saved trace cannot reveal bytes the sensor never captured.
2. **Decode.** Interpret link, Internet Protocol (IP) and TCP headers. Extract addresses, ports, flags and sequence information. Decoding a header does not decrypt the application data. A TCP segment is the transport unit carried inside an IP packet. Rebuilding the TCP byte stream is a different task from reconstructing a fragmented IP packet.
3. **Flow.** Associate both endpoint pairs and the transport protocol with conversation state. The reply reverses the endpoint order while belonging to the same conversation. Preserve client and server roles as in [step 2](alert.md). Interleaving bytes from the two directions would invent content.
4. **Stream and application processing.** Track TCP state and the positions of bytes separately in each direction. As data becomes available, application protocol detection and parsing can supply structured fields, such as a Hypertext Transfer Protocol (HTTP) request method. The marker rule uses ordinary stream content. It does not depend on recognizing HTTP. A familiar port cannot prove the application protocol.
5. **Detection.** A Multi Pattern Matcher (MPM) can narrow the candidate set using selected patterns. Finding a candidate still leaves conditions such as direction and connection state to satisfy. A simple content rule can inspect reassembled data in a stateful flow. Other rules can inspect individual packets or application fields. The [previous automaton](marker.md) illustrates one literal test without claiming to reproduce Suricata's matcher.
6. **Output.** Configured loggers can emit alerts, protocol transactions and flow summaries in JavaScript Object Notation (JSON). One input packet need not produce one log line. A rule hit, a logged alert and a final packet decision are separate observations. Offline processing cannot change past delivery.

Sources for the path: [flow worker responsibilities and implementation](https://github.com/OISF/suricata/blob/suricata-8.0.2/src/flow-worker.c#L21-L29), [detection and output calls](https://github.com/OISF/suricata/blob/suricata-8.0.2/src/flow-worker.c#L610-L625), [rule types](https://docs.suricata.io/en/suricata-8.0.2/rules/rule-types.html), [prefiltering](https://docs.suricata.io/en/suricata-8.0.2/rules/prefilter-keywords.html) and [event output configuration](https://docs.suricata.io/en/suricata-8.0.2/output/eve/eve-json-output.html).

## 2. Where operating systems enter the picture

The [run mode guide](https://docs.suricata.io/en/suricata-8.0.2/performance/runmodes.html) separates the work from its scheduling. A thread is an execution path inside the process. A queue lets one thread hand work to another. The flow worker protects shared flow state while updating it.

| Run mode | Placement of work | Interpretation |
| --- | --- | --- |
| `single` | One packet-processing thread | Useful for understanding the sequence. Other support tasks may still exist. |
| `workers` | Each packet worker has a full processing path | Packet distribution across workers matters. |
| `autofp` | Capture and decode feed flow workers through queues | Reference layout for the saved capture in our diagram. |

These are alternative arrangements. We did not measure throughput or choose a deployment configuration.

## 3. Rebuild the bytes

![The suffix arrives first. In a separate example offset three remains unknown until the missing byte arrives.](stream.png)

Use the first byte of this example as relative position zero. These positions are teaching offsets, not literal wire sequence numbers. Each interval includes its start and excludes its end.

| Input in arrival order | Visible positions | What is known? |
| --- | --- | --- |
| `stone` at 3 | [3, 8) | The suffix alone cannot establish the marker. |
| Then `cap` at 0 | [0, 8) | Reading by position yields `capstone`. Arrival-order concatenation would yield `stonecap`. |
| Separate case with `cap` at 0 and `tone` at 4 | [0, 3) and [4, 8) | Position 3 is unknown. A missing byte must not collapse the gap. |
| Then `s` at 3 | [0, 8) | The previously incomplete range now contains the marker. |

**How Suricata manages memory.** The [stream engine guide](https://docs.suricata.io/en/suricata-8.0.2/devguide/internals/engines/stream/inspection_raw_data.html) describes a continuous buffer for contiguous data, a red-black tree for blocks with small gaps and separate regions for gaps of at least 262,144 bytes. A red-black tree keeps ordered lookup balanced. This is a practical reason to study data structures alongside networking.

**When can detection occur?** The detector requests chunks from the stream engine. A chunk is an inspection unit whose boundaries can differ from packet boundaries. The engine tracks inspection progress so consumed data can leave the window. Stream depth, gaps and end-of-stream handling constrain available bytes. A marker spanning two segments can therefore be detectable, but the diagram cannot predict an alert on the second packet, an exact alert count or detection latency.

## 4. Replay the bounded model

From the repository root, use Python 3.8 or newer. Keep the two Python files together. No external packages, network access, user traffic, credentials or random seed are required.

```powershell
python -B docs/reviews/suricata/stream.py
```

The script uses original synthetic inputs. Its baseline searches each of the two individual segments using the previous matcher. Both fail. The comparison places the supplied bytes into eight slots before calling that same matcher. All pieces must belong to a single direction of one flow. An out-of-range piece raises an error.

| Case | Expected and observed model result |
| --- | --- |
| Ordered halves, late prefix, identical repeat, gap filled later | `match` for each |
| Missing letter s | `incomplete` |
| Complete bytes spelling capStone | `different` |
| Two different values supplied for position 3 | `conflict` |

The model conservatively flags conflicting bytes. It does not emulate a receiver's overlap policy. A repeated identical segment occupies the same positions and adds no new bytes.

There are seven internal boundaries between eight bytes. Each can be cut or left intact, giving 2⁷ = 128 partitions. The script checks each partition in forward and reverse order. These are 256 executions, not all permutations. The final line is `7 cases and 128 partitions in both orders passed`.

This is a deterministic correctness check on one known window. It does not simulate acknowledgements, sequence wraparound, real capture loss, inspection scheduling or Suricata's internal storage. No Suricata binary or capture was used. A future sensor lab must independently validate the rule and compare actual logs.

**Implication for our project.** Keep incomplete observations distinct from complete nonmatches. A missing alert alone cannot establish either outcome. Next, inspect the published records for one flow and identify which application transaction actually belongs with the alert.
