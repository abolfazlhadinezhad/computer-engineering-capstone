# Suricata practical lab 07 · Trace a rule revision

Can we identify which rule produced an alert even when two revisions give the same counts?

[Verifier](verify.py) · [Measured output](observed.json) · [Editable diagram](revisions.svg) · [Rendered image](revisions.png) · Repository only

![Rule validation and replay results](revisions.png)

## 1. Inventory the baseline

On 2027-01-01 at base commit `22663a0`, the Compose worker reported Suricata 8.0.2. Its mounted [rule](../../../docs/reviews/suricata/marker.rules) contained one signature. The [worker](../worker.py) starts a new process for each replay. Its exclusive `-S /lab/marker.rules` selects that file. A mounted file alone cannot tell us what a past process used.

From the repository root in PowerShell, with Docker Desktop running Linux containers and Python 3.11 or later available, prepare the [Lab 01 fixtures](../README.md) if missing. The first setup downloads pinned images.

```powershell
docker compose -f labs/suricata/compose.yaml up -d
docker compose -f labs/suricata/compose.yaml ps -a
docker compose -f labs/suricata/compose.yaml exec -T suricata cat /lab/marker.rules
git log -p -- docs/reviews/suricata/marker.rules
```

Wait for the fixtures service to exit successfully (code 0). The rule inspects established Transmission Control Protocol traffic toward the server from 127.0.0.2 port 41000 to 127.0.0.1 port 18080. It searches for the literal bytes `capstone`.

## 2. Validate before replay

```powershell
python -B labs/suricata/revisions/verify.py
```

The verifier uses the [pinned engine image](../trace/check.py) and its default configuration. Each temporary container has no network, a read-only root and disposable working storage. The script writes temporary rule copies under the ignored runs directory. It normalizes line endings to a single final line feed. The recorded Secure Hash Algorithm 256-bit digest identifies those exact rule bytes.

1. Substitute an unknown keyword in a disposable copy. The configuration test returned 1 and named the keyword. This copy never reached replay. An unrelated Docker error would fail the check.
2. Test each valid revision separately with `-T -v`, exclusive selection and `--init-errors-fatal`. Require successful exit plus one loaded rule and zero failures. Stop if the engine reports anything else.
3. Replay the same two benign local captures once per revision in single-thread mode. As in Lab 01, `-k none` disables checksum verification for these loopback fixtures. Require one flow per replay so an empty log cannot count as a silent control.
4. Inspect each alert. The output arrays contain the signature identifier (`sid` → `signature_id`), revision (`rev`) and message (`msg` → `signature`). An empty array means no alerts.

## 3. Interpret and retain the evidence

| Rule | Marker capture | Control capture | Message observed |
| --- | ---: | ---: | --- |
| 1000001 revision 1 | 1 | 0 | Marker found |
| 1000001 revision 2 | 1 | 0 | Lab marker found |

Two runs agreed. Only the message and revision changed. Looking at the count alone loses the distinction. When investigating a historical alert, retain the event fields, engine image, rule digest and source revision together. A reused revision number could otherwise hide an edit. Revision 2 exists only in this experiment. The persistent worker still uses revision 1 and EveBox retains its earlier snapshot.

These are two project-generated fixtures reused across revisions, with no external dataset, training split or random seed. The test measures marker matching only. It cannot establish threat accuracy or equivalence on other traffic. If the baseline changes, inspect the Git history and review expected values before updating the recorded output. For a failed candidate keep the previous reviewed file in service.

Suricata 8.0.2 references cover [exclusive rule selection and test mode](https://docs.suricata.io/en/suricata-8.0.2/command-line-options.html) and [signature metadata](https://docs.suricata.io/en/suricata-8.0.2/rules/meta.html).
