# Suricata lab 01 | A marker and an equal-length control

28 December 2026 · Based on e4c231d · [Product comparison](../../docs/reviews/suricata/comparison.md)

**Brief.** Can the [teaching rule](../../docs/reviews/suricata/marker.rules) distinguish two harmless requests with the same length? Reuse the Zeek loopback generator and run the actual Suricata engine offline. Neither input represents a threat.

Continue to [Lab 02, reconstructing the marker exchange frame by frame](trace/README.md).

[Compose](compose.yaml) · [Generator](fixtures.py) · [Worker](worker.py) · [Dashboard](web/index.html) · [Editable architecture](topology.svg) · [Image](topology.png)

![Isolated capture generation, replay and loopback dashboard](topology.png)

## 1. Start on Docker Desktop

Use Linux containers with Compose and PowerShell from the repository root. Allow Docker access to this project directory. First setup downloads digest-pinned images. No local Python installation is required.

```powershell
docker compose -f labs/suricata/compose.yaml config --quiet
docker compose -f labs/suricata/compose.yaml up -d
docker compose -f labs/suricata/compose.yaml ps -a
docker compose -f labs/suricata/compose.yaml logs --tail 30
```

Expand **capstone-suricata** in Docker Desktop.

| Service | Expected state | Responsibility |
| --- | --- | --- |
| fixtures | Exited (0) | Successful setup. Uses the [shared exchange](../zeek/exchange.py) inside a network-disabled container. Only this setup service gets raw socket capability in this project. |
| suricata | Running | An unprivileged worker without a network or added capabilities. It launches Suricata 8.0.2 for validation and each replay, then waits. |
| dashboard | Running | The [shared local server](../zeek/web/server.py) reads verified records and can queue a fixed request. Its port setting defaults to 18082 for Zeek and is overridden here. |

The two persistent services use `unless-stopped`. Docker must be running. Windows login settings are unchanged. The worker does not listen to live network interfaces. The web service has a Compose network with a port published only on the host loopback address. It has no login. Keep it local and do not forward this port.

## 2. Run the comparison

Open [the Suricata dashboard](http://127.0.0.1:18083/) using the numeric address. On first setup a comparison starts automatically. Wait for idle, click **Run comparison** and select an earlier run to compare results.

![Verified marker and control cards after a repeated run](dashboard.png)

Each packet capture (PCAP) holds one Transmission Control Protocol (TCP) exchange from 127.0.0.2 port 41000 to 127.0.0.1 port 18080. The client sends an eight-byte word sixteen times. The control argument changes only the chosen word in the generator. Each exchange has independent timestamps and transport state. Both applications check the request and reply. Replays reuse the saved files.

| Observed input | Request | Reply | Packets | Flows | Alerts |
| --- | ---: | ---: | ---: | ---: | ---: |
| marker, capstone | 128 bytes | 1,024 bytes | 10 | 1 | 1 |
| control, notebook | 128 bytes | 1,024 bytes | 10 | 1 | 0 |

## 3. Inspect the evidence

Open **Inspect event records**. The browser shows selected flow and alert records in JavaScript Object Notation (JSON). Flow identifiers are strings in the displayed copy to preserve integer precision. The original files remain unchanged.

![Event records from the marker replay](records.png)

- The worker uses the pinned image's configuration, validates with `-T`, selects just the marker file with `-S`, then processes each file with `-r` in single-thread mode. Checksum verification is disabled with `-k none` for local loopback captures. This is a lab setting.
- Validation requires a single bidirectional flow with the expected endpoints per file, at least one marker alert and no control alert. Each alert must match its flow and signature 1000001 revision 1. The observed one alert does not imply one alert per word.
- The initial marker alert was associated with packet 8, direction `to_server` and action `allowed`. No blocking was requested. The application protocol field reported `failed` because no application protocol was identified. The plain byte test still succeeded.
- Both flows reported 532 bytes toward the server and 1,296 toward the client. The packet capture contained 1,828 frame bytes per case. Do not equate that figure with the 1,152 application bytes. This pair checks one rule and cannot estimate real detection accuracy.

## 4. Check Zeek independently

The original Zeek containers were absent. Restoring the [Zeek project](../zeek/console.md) recovered five previous results. A browser run created a sixth verified record.

![Restored Zeek dashboard with history](zeek.png)

```powershell
docker compose -f labs/zeek/compose.yaml up -d
docker compose -f labs/zeek/compose.yaml ps
```

[Open Zeek](http://127.0.0.1:18082/). Its button creates a fresh exchange. To read the exact two saved Suricata inputs with Zeek 9.0.2, use the temporary reader below. It writes only to temporary memory.

```powershell
$dir = (Resolve-Path labs/suricata/runs/fixtures).Path
$image = 'zeek/zeek@sha256:3e411089767bdcb3c5e6c07c1326d8bbad95a7a5515c7fc345ca48373ca66366'
foreach ($case in 'marker','control') {
    docker run --rm --network none --read-only --cap-drop ALL --tmpfs /tmp -w /tmp --mount "type=bind,source=$dir,target=/fixtures,readonly" --entrypoint sh $image -c "zeek -C -r /fixtures/$case.pcap LogAscii::use_json=T && cat conn.log"
}
```

Both records reported 128 originator and 1,024 responder payload bytes, zero reported missed bytes and state `SF` (normal establishment and termination). The Internet Protocol counters were 448 and 1,240 bytes. The two payload totals alone cannot distinguish the words.

## 5. Storage and recovery

- Private files live under `labs/suricata/runs/`. Captures are in `fixtures/`. Find full logs in `console/<run>/marker/eve.json` and `console/<run>/control/eve.json`. The dashboard reads `console/public/` and displays the newest 30 verified runs. Files accumulate without automatic deletion.
- A failed replay retains logs and does not publish a passing result. Check worker logs before retrying. An exited setup container with a nonzero code requires checking fixture logs. If a port is occupied, identify the owner before changing anything.
- Stop with `docker compose -f labs/suricata/compose.yaml stop`. Restore with the original up command. Never place unrelated captures in these directories.
- Tested the browser button, history selector, record expansion and rejection of an unrelated origin (403 Forbidden). Restarting both projects' workers and dashboards retained two Suricata results and six Zeek results. No Windows reboot, external capture, throughput test or general detector evaluation was performed.
