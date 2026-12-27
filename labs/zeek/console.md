# Persistent Zeek lab | Run and inspect an exchange

27 December 2026 · Starting revision 2e54f4e · Docker Desktop with Linux containers

**Open [the local dashboard](http://127.0.0.1:18082/)** using the numeric address shown. This is a custom teaching interface for the [original experiment](README.md). The worker waits between requests. Each request starts Zeek 9.0.2 on a new private capture. The worker does not monitor the workstation or other applications.

[Compose](compose.yaml) · [Worker](worker.py) · [Dashboard server](web/server.py) · [Interface](web/index.html) · [Editable diagram](console.svg) · [Rendered diagram](console.png) · [Dashboard capture](dashboard.png) · [Expanded record](record.png)

![How the dashboard communicates with the isolated worker](console.png)

## 1. Find the lab in Docker Desktop

Open **Containers** and expand **capstone-zeek**. Both rows should be running. Use the project controls to stop, start or restart both services. Select the zeek row and open **Logs** to see verified counts. The dashboard logs show local browser requests.

| Service | Expected container | Access |
| --- | --- | --- |
| zeek | capstone-zeek-zeek-1 | No published ports. The worker uses loopback only. |
| dashboard | capstone-zeek-dashboard-1 | 127.0.0.1 port 18082 maps to container port 8080. |

Both use the unless-stopped restart policy. Docker Desktop must be running. A deliberate stop stays in effect until you start the service. Enabling Docker Desktop at Windows login is a separate machine preference. It was left unchanged.

From the repository root in PowerShell, the equivalent controls are below. The first command also creates missing containers. Initial image downloads require registry access.

```powershell
docker compose -f labs/zeek/compose.yaml up -d
docker compose -f labs/zeek/compose.yaml ps
docker compose -f labs/zeek/compose.yaml logs --tail 25 zeek
docker compose -f labs/zeek/compose.yaml restart
docker compose -f labs/zeek/compose.yaml stop
docker compose -f labs/zeek/compose.yaml start
```

Choose the command you need. The older run.ps1 remains a separate one-shot demonstration. Its output is outside this dashboard's history.

## 2. Run an experiment

![Local dashboard showing the second verified run](dashboard.png)

1. Wait for **idle**. The first start automatically creates one result if history is empty.
2. Select **Run experiment**. The status changes to queued or running. The worker accepts only a fixed task marker. No command, address or uploaded file is accepted.
3. Watch **Logs** under zeek. Python exchanges 128 request bytes and 1,024 response bytes. Zeek analyzes the local packet capture, then [verify.py](verify.py) checks direction, state and payload. The page polls every two seconds.
4. Check that the run count increases. The arrows show the two directions. Payload totals 1,152 bytes. The second captured run reported 1,688 Internet Protocol bytes and ten packets. Duration in microseconds varies.
5. The connection uses Transmission Control Protocol (TCP). State SF means normal establishment and termination. Missing service information remains unreported. The times displayed are local to the browser.

## 3. Inspect and export

![First run selected with the raw connection expanded](record.png)

Select an earlier entry in **Run history**, then open **Inspect raw Zeek record**. Use **Download record** for the selected JavaScript Object Notation (JSON) document. A newly completed run becomes selected automatically. The selector lists the newest 30 verified records. Files remain on disk until manually removed.

To find the most recent verified capture and verify its original log on the host, use Python 3 and PowerShell from the repository root.

```powershell
$base = 'labs/zeek/runs/console'
$last = Get-ChildItem "$base/public" -File | Where-Object { $_.Name -match '^\d+\.json$' } | Sort-Object Name -Descending | Select-Object -First 1
python labs/zeek/verify.py "$base/$($last.BaseName)/conn.log"
```

Each numbered folder holds local.pcap and generated logs. The public subdirectory contains the worker heartbeat and verified records. The name public means readable by the dashboard container. The entire runs tree remains ignored by Git. There is no automatic file rotation.

## 4. Isolation and failure recovery

The worker has network mode none. It checks for a single loopback interface before capture. The only added Linux capability is NET_RAW for raw sockets. The dashboard uses a separate bridge, has no added capabilities and only publishes a loopback port. It can write a request marker and read exported results. It has no mount for raw captures, host credentials or the Docker socket. Both container root filesystems are read-only.

This local dashboard has no user login. Other users on the same computer may access it. Keep the loopback binding. The worker and dashboard exchange files rather than network requests. Inspect the logs if the page reports failed or offline. A stopped worker can leave history visible. A stale heartbeat disables the run button. Restart the project and retry a failed run. An interrupted run may leave an incomplete local folder without a published record.

If port 18082 is occupied, check which program owns it before starting this project. The dashboard checks the exact browser host and origin. Use the numeric link above. For a changed binding, update the matching HOST constant in web/server.py. If Docker cannot mount the repository, check Desktop file sharing. Do not enable privileged mode.

## 5. Checks performed

The first automated run and a browser-triggered repeat both passed. The browser test selected an older run, expanded the record and triggered a download. After stopping and starting both services the same two records were available. Two further requests passed. A request missing the browser origin and expected header was refused with status 403. The screenshots predate the final two requests. No operating system reboot or live network capture was tested.
