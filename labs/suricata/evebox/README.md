# Lab 04 | Review a Suricata alert in EveBox

**After [Lab 05](../triage/README.md)** the reviewed occurrence is archived. Use Alerts with the All time range to find it. The Inbox screenshot below records the initial state.

1 January 2027 · Based on 2ebdb66 · [Previous lab](../segments/README.md) · [Source experiment](../README.md)

**Brief.** Can a reviewer open one verified marker alert, find its flow and distinguish it from the equal-length control after a restart? This step uses the original Lab 01 pair. Lab 03 captured a different experiment with two positive cases.

[Compose](../compose.yaml) · [Snapshot selector](prepare.py) · [Editable diagram](path.svg) · [Rendered image](path.png) · [Inbox](inbox.png) · [Detail](detail.png) · [Events](events.png)

![One verified replay feeds an isolated snapshot and persistent EveBox database](path.png)

## 1. Start locally

Use Docker Desktop with Linux containers on a 64-bit x86 host. From the repository root in PowerShell, run the following. Docker may download the pinned images on first use.

```powershell
docker compose -f labs/suricata/compose.yaml config --quiet
docker compose -f labs/suricata/compose.yaml up -d
docker compose -f labs/suricata/compose.yaml ps -a
docker compose -f labs/suricata/compose.yaml logs snapshot
```

The setup services fixtures and snapshot should exit with code 0. The worker, dashboard and EveBox remain running. The [original panel](http://127.0.0.1:18083/) runs experiments. [EveBox](https://127.0.0.1:18084/) reviews evidence. These roles are independent.

EveBox 0.32.0 uses a dedicated Docker bridge and publishes only on host loopback. This bridge can have outbound connectivity. The snapshot helper and Suricata worker have no network. EveBox reads a dedicated input folder and has no access to packet captures or the worker queue. The named volume holds SQLite databases, accounts, import position and certificate files. Automatic retention is disabled for this bounded exercise. Do not delete the volume or expose the port externally.

## 2. Sign in

Use the numeric local address above. Transport Layer Security (TLS) is enabled with a locally generated self-signed certificate. A browser warning is expected. Verify the local address and certificate before proceeding. Keep authentication enabled. On a fresh setup, the generated administrator password appears once in the initial server logs. Treat logs as sensitive. Do not share or commit them.

On the original Windows installation an encrypted copy of the initial password was saved under the ignored runs directory before recreating the container. The same Windows user can display it privately from the project root using PowerShell. This is a local convenience and does not follow a clone or a subsequent password change.

```powershell
$secret = Get-Content labs/suricata/runs/evebox/admin.dpapi | ConvertTo-SecureString
[System.Net.NetworkCredential]::new('', $secret).Password
```

Use account `admin`. If the password is lost, use the interactive reset command locally and sign in with the new value.

```powershell
docker compose -f labs/suricata/compose.yaml exec evebox evebox config users passwd -D /data admin
```

## 3. Find and verify the event

1. In **Inbox**, change **Last 24 Hours** to **All**. The selected trace is from 28 December 2026. On 1 January 2027 the default view returned no rows even though import succeeded.

![Inbox with one marker alert after expanding the time filter](inbox.png)

2. Open **Marker found**. Confirm one occurrence, signature identifier 1000001 revision 1 and the flow link. The source is the local client on port 41000 and the destination is the local server on port 18080. The reported application protocol is unidentified. The reviewed rule tests the literal word in the stream. This is an expected benign match.

![One occurrence and its linked flow in the alert detail](detail.png)

3. Open **Events**. The expected rows are two flow summaries and one alert. Both flows have ten packets and 1,828 captured bytes. Their addresses and ports coincide. Use the flow identifier to associate the alert only with its own summary. The control has no matching alert. Leave the alert unarchived for the next exercise.

![Two distinct flow summaries and one alert](events.png)

## 4. Verify source and persistence

The helper freezes the latest verified Lab 01 pair on first setup. It checks the flow identifiers against the published worker result and requires the expected marker signature and no control alert. Only selected original event lines are serialized into a private file. Extensible Event Format (EVE) records use JavaScript Object Notation (JSON). No timestamps are rewritten. Repeated dashboard runs do not update this snapshot. No training or accuracy estimation is involved.

```powershell
Get-Content labs/suricata/runs/evebox/input/eve.json |
    ForEach-Object { $_ | ConvertFrom-Json | Select-Object event_type, flow_id, timestamp }
docker compose -f labs/suricata/compose.yaml restart evebox
```

The observed marker flow was `1209898741927049` and the control was `1213871041117424`. New local captures may have different identifiers. After restart, the importer resumed at record 3 and the marker still had one occurrence. This checks a restart with the same input and volume. It does not test continuous ingestion or a Windows reboot.

## 5. Failure notes

- The image entrypoint required the executable name before the server subcommand. An initial attempt with only the subcommand exited immediately.
- The internal-only bridge failed to publish the browser port here. A dedicated bridge with a loopback binding worked. The optional geographic database was absent. Local loopback addresses need no geographic enrichment.
- If no verified pair appears within one minute, check the Lab 01 worker before retrying setup. A snapshot from an older run remains fixed by design. Check the time filter before diagnosing an empty inbox.

References: [EveBox Docker images](https://evebox.org/docs/install/docker/) and [server documentation](https://evebox.org/docs/server/).
