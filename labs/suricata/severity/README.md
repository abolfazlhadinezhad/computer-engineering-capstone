# Suricata practical lab 08 · Classification, priority and severity

Can the same authorized exchange produce a higher-severity alert without becoming more dangerous?

[Measurement script](measure.py) · [Recorded results](observed.json) · [Editable comparison](comparison.svg) · [Rendered comparison](comparison.png) · [EveBox detail](detail.png)

![Three rule settings with a constant detection count](comparison.png)

## 1. Read the rule before judging the event

On 1 January 2027, starting at commit `164d8a6`, we used Suricata 8.0.2 and EveBox 0.32.0. The [original rule](../../../docs/reviews/suricata/marker.rules) matches the literal word `capstone` in an established connection to the local test server. The two [Lab 01 captures](../README.md) are project-generated, authorized loopback exchanges. The equal-length control substitutes `notebook`. No external data, training split or random seed was used.

- **Classification** names a type of activity. The rule uses a short key in `classtype`. The engine looks up its description and default priority in `classification.config`.
- **Priority** assigns urgency to the signature. An explicit `priority` overrides the class default. The highest priority is 1. See the [Suricata 8.0.2 metadata reference](https://docs.suricata.io/en/suricata-8.0.2/rules/meta.html#priority).
- **Severity** is the numeric value we read from `alert.severity` in the output. Here it followed the effective rule priority. An analyst still needs context about the device, authorization and potential impact.

## 2. Reproduce the comparison

Use Python 3.11 or newer, PowerShell and Docker Desktop in Linux container mode. Prepare [Lab 01](../README.md) first and wait for the fixtures service to exit successfully. From the repository root run

```powershell
docker compose -f labs/suricata/compose.yaml exec -T suricata cat /etc/suricata/classification.config | Select-String 'misc-activity'
python -B labs/suricata/severity/measure.py
```

The installed entry was `config classification: misc-activity,Misc activity,3`. The [Lab 07 runner](../revisions/verify.py) uses the pinned engine, no network and read-only input mounts. Each rule passes a configuration test before replay. Each capture runs separately in single-thread mode with checksum verification disabled for the loopback fixtures. Only one rule is selected at a time.

| Revision | Change from preceding row | Observed category | Severity | Marker alerts | Control alerts |
| --- | --- | --- | ---: | ---: | ---: |
| 1 | Original | Empty string | 3 | 1 | 0 |
| 3 | Add `classtype:misc-activity;` | Misc activity | 3 | 1 | 0 |
| 4 | Add `priority:1;` | Misc activity | 1 | 1 | 0 |

Revision 2 belongs to the [message experiment](../revisions/README.md). All three rows here keep signature identifier 1000001 and message **Marker found**. Two runs agreed. Each produced six flow records across six replays. The empty category and the named category both scored 3, so the number alone cannot recover the class.

A failed engine test, unexpected alert field, missing flow or extra alert stops the script. Check the image, class entry and fixture paths before changing expectations. Only use the private preview after a successful run. It is replaced on success and could otherwise be stale.

## 3. Inspect the override in EveBox

The script writes the final marker replay to the ignored file `labs/suricata/runs/severity-preview.json`. With the [Lab 04 viewer](../evebox/README.md) running, reuse its image in a disposable viewer with a separate in-memory database. The following local preview has no login or transport encryption. Use only these synthetic records on a trusted single-user host. Keep the port bound to loopback and stop it promptly.

```powershell
$file = (Resolve-Path labs/suricata/runs/severity-preview.json).Path
$image = docker inspect capstone-suricata-evebox-1 --format '{{.Config.Image}}'
docker run -d --rm --name lab08-preview --read-only --cap-drop ALL --security-opt no-new-privileges --tmpfs /tmp --tmpfs /data -p 127.0.0.1:18085:5636 --mount "type=bind,source=$file,target=/preview.json,readonly" $image evebox server --sqlite --disable-retention --data-directory /data --host 0.0.0.0 --input /preview.json --no-auth --no-tls
```

Open [the temporary viewer](http://127.0.0.1:18085), select **Inbox → All** in the time menu and open **Marker found**. The default 24-hour window excluded the original capture. The screenshot shows one occurrence, **Misc activity**, severity **1**, signature identifier **1000001** and revision **4**. Compare with the [original detail](../evebox/detail.png). We checked the override in the viewer and all three cases in the engine output. Queue sorting was not tested.

![EveBox displaying the priority override on the benign exercise](detail.png)

Close the preview after inspection with `docker stop lab08-preview`. This removes its temporary database. The persistent viewer on port 18084 keeps its earlier snapshot.

## 4. Make a review decision

The marker was expected in an authorized exercise. The priority override alone provides no evidence of compromise. Keep the original severity in the review record and document the disposition separately. For an unknown source, verify ownership and the reason for the exchange before closing it. These repeated fixtures cannot estimate real-world attack rates, detection accuracy or the best operational threshold.
