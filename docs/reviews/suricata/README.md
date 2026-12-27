# Suricata | What does a rule alert add?

27 December 2026 · Review 03, step 1 · Reference version 8.0.2

**Brief.** Can we tell which of two equally long messages contained a specific word? Compare two fields from a Zeek connection summary with one proposed Suricata alert. This is a reading exercise with a reproducible control. No sensor installation or product choice follows from it.

[Editable diagram](evidence.svg) · [Rendered image](evidence.png) · [Zeek evidence](../../../labs/zeek/README.md) · [Device profile requirements](../zeek/summary.md)

![Two equal-length requests differ in whether they contain the test word](evidence.png)

## Start with the traffic

A packet carries a piece of a conversation. A flow groups related traffic between endpoints. Application payload means the bytes the applications exchange, excluding network headers. One message may span multiple packets. A connection summary can describe the exchange without preserving its words.

Suricata inspects traffic against configured rules. A signature is a rule describing conditions of interest. A rule specifies an action, a header selecting traffic such as protocol and direction, and options such as a content condition and a message. The same flow can produce several alerts or none. Suricata can also log flows. This comparison concerns selected outputs, not the full capabilities of either product.

| Operating mode | Position | What can we conclude? |
| --- | --- | --- |
| Intrusion Detection System (IDS) | Observes a copy of traffic | An alert can call attention to a match. The copy cannot stop delivery. |
| Intrusion Prevention System (IPS) | Inline on the forwarding path | A blocking decision can affect delivery. An alert alone does not establish that it did. |
| Offline analysis | Reads previously captured packets | A repeatable input can test a rule. The original delivery has already happened. |

For this project, offline observation is the proposed starting point. It fits one computer and requires no changes to the student's network.

## Change one variable

Case A uses the [existing generator](../../../labs/zeek/exchange.py) at revision `9d02968`. The client at 127.0.0.2 port 41000 initiates a Transmission Control Protocol (TCP) connection to 127.0.0.1 port 18080 inside an isolated container. Zeek recorded 128 originator payload bytes (`orig_bytes`) and 1,024 responder payload bytes (`resp_bytes`). Case B is an invented control. Replace each eight-byte word with another eight-byte word. Keep the reply and endpoint roles fixed.

**Proposed rule in plain English.** On this established connection, look only toward the server. If the visible request contains the exact lowercase bytes of `capstone`, report “Marker found”. Take no blocking action. Assume complete cleartext input, an enabled rule and alert logging without suppression.

Run this independent check from the repository root in PowerShell with Python 3. It checks lengths and literal membership in memory. It does not construct packets, invoke either engine or predict the number of alerts.

```powershell
@'
reply = b"response" * 128
for word, expected in [(b"capstone", True), (b"notebook", False)]:
    request = word * 16
    result = len(request), len(reply), b"capstone" in request
    assert result == (128, 1024, expected)
    print(word.decode(), *result)
'@ | python -B -
```

Expected output

```text
capstone 128 1024 True
notebook 128 1024 False
```

The two counters cannot distinguish A from B. A content test can, provided the bytes are visible. Both inputs are benign. Calling A an attack would be a classification error even if the marker rule worked perfectly. Repeating the word sixteen times does not establish sixteen independent incidents.

## Read the evidence conservatively

| Question | Evidence to inspect | Remaining uncertainty |
| --- | --- | --- |
| Which rule fired? | Alert message, signature identifier and revision | The message alone cannot establish malicious intent. Retain the rule set version for replay. |
| Was traffic blocked? | Operating mode and packet verdict when recorded | One alert can say `allowed` while a separate rule causes a final `drop` decision. |
| Why is there no alert? | Check capture coverage, visible content, loaded rules and logging | Encrypted content, a missing packet or suppressed output may hide the expected signal. |
| Is this unusual for this device? | Verified device ownership and comparable earlier observations | A rule match supplies no history by itself. |

**Project implication.** Keep rule evidence and behavioral novelty separate during evaluation. A routine backup might match a policy rule every day. A first connection to a new service might match no rule. Using the rule output as the only truth label would measure agreement with that rule and leave actual incident detection untested. No accuracy or performance claim is possible from this pair.

## Primary reading and next check

- [Suricata rules format](https://docs.suricata.io/en/suricata-8.0.2/rules/intro.html) covers actions, direction and disabled alerts.
- [Suricata event format](https://docs.suricata.io/en/suricata-8.0.2/output/eve/eve-json-format.html) documents flow correlation, alert fields and packet verdicts.
- [Zeek connection fields](https://docs.zeek.org/en/stable/scripts/base/protocols/conn/main.zeek.html) defines the byte counters.

Next, annotate one published alert. Identify which fields belong to the flow, which describe the rule and whether a final packet verdict is available.
