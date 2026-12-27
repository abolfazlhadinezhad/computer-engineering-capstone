# Zeek practical lab 01 | Can we trust direction and payload counts?

[Persistent Docker Compose dashboard and visual guide](console.md) · [Open local lab](http://127.0.0.1:18082/)

27 December 2026 · Starting revision 7887c92 · Windows, Docker Desktop engine 29.8.1, Linux containers, Python 3.13.18 and Zeek 9.0.2

**Result.** In two isolated runs, one Transmission Control Protocol (TCP) connection carried a 128-byte request and a 1,024-byte reply. The receiver on each side verified the exact content. Zeek reported both payload counts correctly. This checks the [proposed source](../../docs/reviews/zeek/summary.md) for a single controlled case.

[Runner](run.ps1) · [Local exchange](exchange.py) · [Verifier](verify.py) · [First record without its unique identifier](observed.json) · [Setup source](topology.svg) · [Setup image](topology.png) · [Results source](result.svg) · [Results image](result.png)

![Two sequential disposable containers sharing a private run directory](topology.png)

## 1. Prepare the environment

Use PowerShell at the repository root with Docker Desktop running Linux containers and Python 3 on the host. The first download needs registry access. The runner pins both images by digest. No extra Python packages are needed for the test.

```powershell
docker version
python --version
docker pull zeek/zeek:9.0.2
docker run --rm --network none --cap-drop ALL --entrypoint zeek zeek/zeek:9.0.2 --version
```

The version check printed `zeek version 9.0.2`. The tag is convenient for inspection. The immutable references in run.ps1 determine the actual experiment. The earlier Zabbix services are unnecessary.

## 2. Run one fresh exchange

```powershell
./labs/zeek/run.ps1
```

The script prints the private output directory. Every invocation creates a separate directory under labs/zeek/runs. The following is the observed console excerpt.

```text
Application verified 128 request bytes and 1024 response bytes
Frames written 10
PASS: one connection, correct endpoints, direction, payload and state
```

The first container runs with networking disabled except for its own loopback interface. The script refuses any other interface layout. Docker drops all capabilities and grants only NET_RAW, the Linux raw socket capability, to this container. There is no host networking, port publication or privileged mode. Only the exchange script (read-only) and the dedicated output directory are mounted.

The client binds 127.0.0.2 port 41000 and connects to 127.0.0.1 port 18080. Both sockets run in one Python process. The client sends 16 repetitions of the eight bytes in capstone. The server replies with 128 repetitions of response. Each receiver checks content before the connection closes. Only the loopback exchange on the specified TCP ports is retained. The capture writes a packet capture file (local.pcap) using Linux kernel receive timestamps. The ten frames are an observation, not a required packet count.

## 3. Inspect the offline analysis

After the first container exits, the second container reads the capture without network access or added capabilities. The [Zeek quick start](https://docs.zeek.org/en/current/quickstart.html) describes offline log generation. The runner invokes this command inside the mounted work directory.

```sh
zeek -C -r local.pcap LogAscii::use_json=T
```

The -r option reads a file. The -C option skips checksum validation for this local capture. Checksum integrity is therefore untested. The final setting requests JavaScript Object Notation (JSON) records. Read the resulting connection log with PowerShell.

```powershell
$run = Get-ChildItem labs/zeek/runs -Directory | Sort-Object CreationTime -Descending | Select-Object -First 1
Get-Content (Join-Path $run.FullName 'conn.log') | ConvertFrom-Json | Format-List
python labs/zeek/verify.py (Join-Path $run.FullName 'conn.log')
```

## 4. Compare the first record with application evidence

![Application and Zeek measurements for both directions](result.png)

| Check | Observation | Interpretation |
| --- | --- | --- |
| Originator and responder | 127.0.0.2 port 41000 to 127.0.0.1 port 18080 | Matches the socket roles |
| orig_bytes and resp_bytes | 128 and 1,024 | Zero absolute difference in both directions |
| Internet Protocol (IP) bytes | 448 and 1,240 | 1,688 total IP bytes include more than payload |
| orig_pkts and resp_pkts | 6 and 4 | Ten packets in this run |
| conn_state | SF | Normal TCP establishment and termination |
| missed_bytes | 0 | No reported content gap |
| local_orig and local_resp | Both true | Both endpoints were classified as local |
| service | Absent | Leave the application protocol unknown |
| duration | About 49 microseconds | Loopback observation only. The repeat was about 46 microseconds. |

The archive retains the first generated record except uid, the unique connection identifier. Its history field is the raw [Zeek packet history](https://docs.zeek.org/en/stable/scripts/base/protocols/conn/main.zeek.html). In this example ShADadFf describes opening, acknowledgments, data and closing from both sides. Uppercase denotes the originator and lowercase the responder. The archive is formatted for readability.

## 5. Verify without Docker

```powershell
python labs/zeek/verify.py labs/zeek/observed.json
```

The checker requires one record and checks endpoints, protocol, payload, state and missed bytes. Only the bundled archive is exempt from the identifier check. Packet counts, timing, locality and service are displayed for inspection. The [step 2 functions](../../docs/reviews/zeek/verify_fields.py) independently calculate total payload 1,152, client inbound 1,024 and server inbound 128. Removing either payload field or the state from a test copy caused rejection.

## 6. Failure cases and handoff

- If the exchange fails, check Docker Linux mode, file sharing and permission to use a raw socket in this isolated container. Keep the network restriction in place.
- If conn.log is absent, inspect the Zeek exit status and the matching run directory. Reusing an old file can hide a failure.
- If a check fails, compare the two directional counts before accepting totals. A matching sum cannot detect reversed roles.
- Both containers are automatically removed on exit. The images remain available locally. Raw captures and generated logs remain in the ignored runs directory. No personal traffic, third-party dataset, model, data split or random seed was used.

**Decision supported.** The record supports directional byte extraction for this fixture. The [step 3 inventory](../../docs/reviews/zeek/directions.md) uses a different address range. Applying it unchanged would discard these endpoints. No persistent device attribution, capture completeness, throughput or intrusion detection accuracy has been established. A future adapter should accept a separate inventory and preserve absent service values.
