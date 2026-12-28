# Suricata | From a traffic question to one rule

28 December 2026 · Review 03, step 3 · Based on bf25af4

[Previous alert](alert.md) · [Rule source](marker.rules) · [Python model](marker.py) · [Editable diagram](marker.svg) · [Rendered image](marker.png)

**Brief.** Can we recognize the [step 1 marker](README.md) only on the client request of the [isolated exchange](../../../labs/zeek/exchange.py)? This original teaching rule targets the two loopback endpoints in that fixture. It has no deployment role. A match is deliberately benign.

![Three necessary conditions and the nine states used to find capstone](marker.png)

## 1. Read the rule

Suricata uses the terms rule and signature for a detection instruction. The action says what to do on a match. The header selects candidate traffic. Parentheses hold options separated by semicolons. Some options constrain the match and others describe it. See [Rules format, Suricata 8.0.2](https://docs.suricata.io/en/suricata-8.0.2/rules/intro.html).

```text
alert tcp 127.0.0.2 41000 -> 127.0.0.1 18080 (msg:"Marker found"; flow:established,to_server; content:"capstone"; sid:1000001; rev:1;)
```

| Fragment | Meaning here | Consequence |
| --- | --- | --- |
| `alert` | Request an alert | No blocking action requested by this rule. |
| `tcp` | Transmission Control Protocol (TCP) | Select the transport without assuming an application protocol from a port. |
| `127.0.0.2 41000` | Source address and port | The generator binds a fixed port. Ordinary clients may choose another. |
| `->` | Evaluate from the left endpoint toward the right | A reply travels in the opposite direction. |
| `127.0.0.1 18080` | Destination address and port | These addresses belong to the isolated container's own loopback interface. |
| `msg` | Message to display | Changing the label does not change the bytes searched. |
| `flow:established,to_server` | Require an established connection and traffic toward the server | Both tests must hold. |
| `content:"capstone"` | Find eight consecutive lowercase bytes in the inspected data | A longer string can contain the marker. |
| `sid:1000001` | Signature identifier chosen for this single-rule example | Check uniqueness before combining rule sets. Maps to `alert.signature_id`. |
| `rev:1` | Revision of this rule | Track changes separately from the identifier. Maps to `alert.rev`. |

The [metadata options](https://docs.suricata.io/en/suricata-8.0.2/rules/meta.html) describe the match. The [flow options](https://docs.suricata.io/en/suricata-8.0.2/rules/flow-keywords.html) depend on connection tracking. The [payload options](https://docs.suricata.io/en/suricata-8.0.2/rules/payload-keywords.html) define the byte comparison, which is case-sensitive by default.

## 2. Separate addresses from roles

The arrow checks the order of the address and port pairs. The server role comes from the flow. In the ordinary TCP opening, the client requests a connection, the server acknowledges and responds, then the client acknowledges. For this example assume the sensor observed that full exchange. The offline model receives the role and established state as inputs.

Changing the arrow to `<>` would admit both endpoint orders at the header. Keeping `to_server` would still exclude the response. Conversely, removing `to_server` would leave the original one-way header in force. This distinction explains why the [response-side alert in step 2](alert.md) had different event and flow sources.

For this fixed rule, the logical condition is **header matches AND established AND toward server AND marker present**. The diagram orders these questions for teaching. It makes no claim about the engine's internal evaluation order, optimizations or alert count.

## 3. Connect the content test to automata theory

Consider a finite sequence of visible bytes. With Σ denoting the byte alphabet, the language **Σ* capstone Σ*** allows any prefix and suffix, including empty ones. A deterministic finite automaton (DFA) can recognize it using states 0 through 8. Before acceptance, the state counts how many initial bytes of the marker match the end of the data read so far.

- Start at 0. Reading `cap` reaches state 3, where the expected next byte is `s`.
- In `capcapstone`, the next byte is another `c`. Keep it as the beginning of a new match and move to state 1. Resetting to zero and discarding it would miss the word.
- Because `c` appears only at the beginning of this particular marker, any other mismatch returns to 0. A pattern with repeated starting bytes may need more fallback transitions.
- State 8 accepts any remaining suffix. The Python function returns immediately there. The scan takes at most one step per input byte and constant extra space for this fixed word.

This automaton models only literal presence in a supplied byte string. It cannot infer connection state, reconstruct missing data or inspect encrypted plaintext.

## 4. Reproduce the checks

From the repository root, use Python 3.8 or newer with its standard library. The script reads the neighboring rule file, checks it against the reviewed text, then evaluates ten synthetic observations in memory. It opens no connection. Keep both files together.

```powershell
python -B docs/reviews/suricata/marker.py
```

| Observation | Expected output | Explanation |
| --- | --- | --- |
| Original 128-byte request | match | Sixteen repetitions satisfy a presence check. |
| Same length, repeated `notebook` | content | Equal volume cannot establish content. |
| Repeated `Capstone` | content | Uppercase first letter differs. |
| `xcapstoney` | match | No word boundary required. |
| `capcapstone` | match | The second start survives the mismatch. |
| `capston` | content | The last byte is missing. |
| Destination port 18081 | header | Port differs. |
| Reversed endpoints with marker | header | Both direction checks would fail. The model reports the first. |
| Same endpoints, role flag reversed | flow | Artificial input isolates the role check. |
| Established flag false | flow | Artificial input isolates connection state. |

Expected last line: `10 cases passed`. Each case checks the reported outcome and compares the automaton with Python byte containment. A changed rule requires manual model review. A failed case reports the case name. Passing validates these examples only. No Suricata syntax check, packet replay, accuracy measurement or benchmark has taken place.

**Next question.** If one segment ends in `cap` and the next begins with `stone`, neither isolated segment contains the word. What data reaches the detector after stream reassembly?
