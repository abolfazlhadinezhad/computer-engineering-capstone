# Lab 02 | One connection, three views

Continue to [Lab 03, one marker across two segments](../segments/README.md).

28 December 2026 · Based on [Lab 01](../README.md) at cc16588 · [Executable checks](check.py)

**Brief.** Where are the marker bytes, which packet does the sensor associate with its alert, and how much traffic had passed by then? Read the same saved input independently with Python, Zeek 9.0.2 and Suricata 8.0.2.

| View | Editable source | Image |
| --- | --- | --- |
| Handshake, data and close | [Sequence](sequence.svg) | [Preview](sequence.png) |
| Layer totals and alert snapshot | [Byte accounting](bytes.svg) | [Preview](bytes.png) |

## 1. Reproduce the replay

Use Docker Desktop with Linux containers and Python 3.11 or newer. From the repository root, start the [original lab](../compose.yaml) if its local fixtures are absent. Wait for the fixtures service to exit successfully. With the saved input already present, only the last command is needed.

```powershell
docker compose -f labs/suricata/compose.yaml up -d
docker compose -f labs/suricata/compose.yaml ps -a
python -B labs/suricata/trace/check.py
```

The checker reads `labs/suricata/runs/fixtures/marker.pcap`, a private packet capture (PCAP) from the project's own [loopback generator](../../zeek/exchange.py). No outside dataset, live capture, random seed or training split is involved. Keep the original file for exact replay. Regeneration changes timestamps and can change packet layout. The [marker rule](../../../docs/reviews/suricata/marker.rules) is the only rule loaded.

The script uses two temporary containers with digest-pinned images, no network, no added capabilities, read-only inputs and temporary logs. The engine may need to download the images before startup. Zeek uses `-C` and Suricata uses `-k none` for the local loopback checksum convention. The latter runs in single mode. Neither dashboard starts a new job during this check.

The recorded input's Secure Hash Algorithm 256-bit (SHA-256) digest was `e25e9a210a0432f99efcb86693065d23c82d1c5d02a66b0236c09ae41132e327`. Two replays of this file produced the same table. A different digest means the following numbers must be rechecked.

## 2. Read the ten frames

![Handshake, marker in frame four, reply in six, alert associated with eight and a final acknowledgement](sequence.png)

Client C is 127.0.0.2 port 41000. Server S is 127.0.0.1 port 18080. Times are microseconds (µs) since the first frame. Each direction has its own relative sequence origin. The acknowledgement names the next byte position expected from the peer. Internet Protocol (IP) lengths exclude the 14-byte Ethernet header in this capture.

Transmission Control Protocol (TCP) flags used here: SYN synchronizes sequence numbers, ACK indicates a valid acknowledgement, PSH requests the push function, and FIN indicates no more data from the sender. A dash means no valid acknowledgement. See the [TCP specification](https://www.rfc-editor.org/rfc/rfc9293.html#section-3.4).

| Frame | µs | Sender | Flags | Sequence | ACK | Payload | IP | Frame bytes |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | C | SYN | 0 | — | 0 | 60 | 74 |
| 2 | 2598 | S | SYN ACK | 0 | 1 | 0 | 60 | 74 |
| 3 | 2610 | C | ACK | 1 | 1 | 0 | 52 | 66 |
| 4 | 2618 | C | PSH ACK | 1 | 1 | 128 | 180 | 194 |
| 5 | 2625 | S | ACK | 1 | 129 | 0 | 52 | 66 |
| 6 | 2631 | S | PSH ACK | 1 | 129 | 1024 | 1076 | 1090 |
| 7 | 2637 | C | ACK | 129 | 1025 | 0 | 52 | 66 |
| 8 | 2643 | C | FIN ACK | 129 | 1025 | 0 | 52 | 66 |
| 9 | 2650 | S | FIN ACK | 1025 | 130 | 0 | 52 | 66 |
| 10 | 2655 | C | ACK | 130 | 1026 | 0 | 52 | 66 |

- **Opening, 1–3.** Each SYN consumes one sequence position. The first client data therefore starts at 1.
- **Exchange, 4–7.** The server acknowledges 1 + 128 = 129. The client acknowledges 1 + 1,024 = 1,025. A pure acknowledgement carries zero payload and consumes no sequence position.
- **Closing, 8–10.** Each FIN advances its sender by one. The server combines acknowledgement and closure in frame 9. The final client acknowledgement expects 1,026.

## 3. Locate the alert

The entire request, sixteen copies of `capstone`, occurs in frame 4. Suricata emitted one alert for signature 1000001 revision 1. Its `pcap_cnt` (capture packet number) is 8. The event timestamp was 08:43:56.218808 on 28 December 2026 in Coordinated Universal Time (UTC). It agrees with the frame 8 timestamp. Frame 8 has zero application bytes.

The [event format](https://docs.suricata.io/en/suricata-8.0.2/output/eve/eve-json-format.html) associates the alert with a triggering packet. The [stream engine](https://docs.suricata.io/en/suricata-8.0.2/devguide/internals/engines/stream/inspection_raw_data.html) can present previously accumulated bytes for inspection. This explains how the packet reference can differ from the content location. These logs do not establish which internal scheduling decision caused this particular match. The 25 µs difference is capture time. Measuring processing latency requires independent instrumentation.

Zeek recorded `SF` (normal establishment and termination) and zero reported missed bytes. Its duration rounds to 2,650 µs, ending at frame 9. The first-to-last capture span is 2,655 µs. The [Zeek connection reference](https://docs.zeek.org/en/current/scripts/base/protocols/conn/main.zeek.html) explains why the final acknowledgement can be excluded from duration. Both engines still counted all ten frames.

## 4. Reconcile the counters

![Layer totals and the difference between the alert snapshot and completed flow](bytes.png)

| Scope in bytes | Client to server | Server to client | Sum |
| --- | ---: | ---: | ---: |
| Application payload, Zeek | 128 | 1,024 | 1,152 |
| IP counters, Zeek | 448 | 1,240 | 1,688 |
| Frames 1–8, Suricata alert | 466 | 1,230 | 1,696 |
| Frames 1–10, Suricata flow | 532 | 1,296 | 1,828 |

The ten IP headers contribute 200 bytes. Two TCP headers of 40 bytes and eight of 32 bytes contribute 336. Adding ten Ethernet headers contributes another 140. This accounts for all 1,828 captured frame bytes. The local file occupies 2,012 bytes because the capture also stores a 24-byte global header and ten 16-byte record headers. This loopback result cannot establish physical link usage.

The alert has five client frames and three server frames. Two final 66-byte frames bring the counts to six and four. Use 1,828 once for this flow. Adding its 1,696-byte snapshot would produce a fictitious 3,524 bytes. Keep the snapshot for event context and store its scope explicitly.

## 5. Checks and limits

Expect `Both directions and both snapshots verified`. The checker reads the saved frame headers directly, validates relative numbering and the marker and reply bytes, compares per-direction counters, and matches alert and flow timestamps. It checks the source file remained unchanged. Assertions must stay enabled.

This reader deliberately assumes the generated little-endian microsecond capture format, Ethernet, Internet Protocol version 4, ordered delivery, one complete request and reply, and no retransmissions. A different packet layout or multiple alerts can fail the test. Preserve the file and inspect the first disagreement before interpreting it as an engine defect. This single benign exchange cannot establish accuracy, throughput or a universal alert frame.
