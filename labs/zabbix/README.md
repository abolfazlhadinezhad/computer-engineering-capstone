# Lab 01 | Start Zabbix and verify the dashboard

24 December 2026 · [Product review](../../docs/reviews/zabbix/README.md) · [Compose](compose.yaml) · [Editable diagram](topology.svg) · [Checks](verify.ps1)

**Question.** Can a single Windows computer run an isolated monitoring server, retain its state and present a working dashboard without enrolling a device?

![Docker networks, ports and service boundaries](topology.png)

## Environment

Docker Desktop in Linux container mode (Engine 29.8.1, Compose 5.5.1). Project name `capstone-zbx`. Only the web container joins the frontend bridge. All three share an internal network. PostgreSQL uses a dedicated volume. No host files, Docker socket or physical network devices are mounted. The web service can make outbound connections via its bridge. This is a local HTTP lab, unsuitable for public exposure.

| Component | Observed version | Docker image digest used in this run |
| --- | --- | --- |
| Server | 8.0.1 | sha256:4994e01107ed42986a709a892a2496dbef097147973580a3427a405d092730f4 |
| Nginx frontend | 8.0.1 | sha256:61391f36deca741369c4e204821821e6617415578072a45dd1774ef117a3b109 |
| PostgreSQL | 17.12 | sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67 |

These are image index digests. A local architecture-specific manifest can have a different digest. The PostgreSQL 17-alpine tag can move between patch versions. See [official container instructions](https://www.zabbix.com/documentation/8.0/en/manual/installation/containers).

## 1. Start a fresh lab

Use PowerShell from the repository root with Docker Desktop running. Make sure port 18081 is free. On an existing installation preserve the original .env and volume together. Skip initialization if the file exists.

```powershell
Set-Location labs/zabbix
./init.ps1
docker compose config --quiet
docker compose up -d
docker compose ps
docker compose logs --tail 12 server
./verify.ps1
```

[Initialization](init.ps1) creates a random database password locally and refuses to overwrite an existing file. Never publish .env or expanded Compose configuration. Allow the server to finish creating tables before running verification. If the schema is missing on first boot, inspect the logs and retry once initialization finishes.

## 2. Verify sign-in

Open [the local frontend](http://127.0.0.1:18081/). For a fresh volume follow the [official first login instructions](https://www.zabbix.com/documentation/8.0/en/manual/installation/guides/basic_config/login) and immediately change the initial password. On the recorded machine the Admin password was already rotated and stored locally under LAB_ADMIN_PASSWORD in the ignored .env file. This is a local record only. Editing that entry does not change a Zabbix password.

![Empty login form captured from the local installation](login.png)

## 3. Read the dashboard

Open Dashboards, then Global view. Locate System information in the middle. Confirm the server is running and both versions agree. Compare this with Host availability on the left.

![Actual dashboard after successful login](dashboard.png)

| Observed | Interpretation |
| --- | --- |
| HTTP 200, login form and API 8.0.1 | The frontend and version endpoint responded. |
| Server running Yes, server and frontend 8.0.1 | The web service could reach the server. |
| One unavailable host, no memory reading | The built-in host expects an agent at the server container's loopback port 10050. No agent runs there. |
| 393 templates, 126 items, 11 unsupported | Snapshot at capture time. These counts can change. |
| Schema 8000000 and increasing history_uint count | The database was initialized and receiving internal samples. This does not demonstrate network traffic collection. |

The initial internal-only network left the web port unpublished on this Docker Desktop installation. Adding a dedicated frontend bridge to web resolved this. Windows reported a listener only on 127.0.0.1:18081. The default agent interface separately reported connection refused. No Windows agent, discovery rule or custom trigger was added.

## 4. Stop and resume without deleting data

Run from this directory. The experiment stopped only this Compose project and started it again. The unsigned history count grew from 18 before the restart to 19 afterward. Verification and authenticated dashboard access succeeded again.

```powershell
docker compose stop
docker compose start
./verify.ps1
docker compose exec -T db psql -U zabbix -Atc "SELECT count(*) FROM history_uint"
```

The check script verifies running services, port bindings, internal network, schema presence, binary version, login page and API version. The authenticated dashboard check is separate. To reproduce the diagram preview with PyMuPDF run `python -c "import pymupdf as p; d=p.open('topology.svg'); d[0].get_pixmap().save('topology.png')"`. Screenshots are from Chrome at 1440 × 950. Figma publication remains pending the connector quota.

**Next experiment.** Introduce one isolated agent and verify one timestamped value in Latest data before defining any alert.
