# Project status

## Product comparison

The student selected **Intelligent Network Behavior Monitoring & Anomaly Detection**. The research question, data and technology stack remain open.

## Agreed constraints

- Allow 3 to 5 months for the entire capstone, including study, implementation, testing, deployment, evaluation, documentation and a complete paper manuscript. Further expansion is optional.
- Choose methods the student can implement and explain using undergraduate coursework plus limited independent study, without specialist supervision.
- Document the evaluation and its limitations in the paper. Publication depends on the evidence and originality of the findings.
- Use the local IRANSansX family for Persian output. A fresh clone will need the font files supplied separately before Persian rendering can be verified.

## Product direction

- Priority order confirmed on 29 December 2026: network security first, followed by networking, software engineering and artificial intelligence. Evaluate features by how they help detect, investigate or explain potential threats. Web and mobile delivery remain options.
- Study [Suricata](https://docs.suricata.io/en/suricata-8.0.2/what-is-suricata.html) in depth as a candidate security sensor. The [local lab dashboard](../labs/suricata/README.md) runs fixed experiments. [EveBox](https://evebox.org/) is a separate candidate for reviewing alerts. No production tool has been selected.
- Integrate programming, software design, databases and testing with networking, operating systems and secure computing.
- Learn typical behavior for each device over time alongside network management and monitoring. Consider automata only where useful. Hardware is optional.

## Evaluation constraints

Plan for one computer. Access to an organization or a multi-device lab is optional. Preserve rigorous testing and reproducible evaluation while avoiding unnecessary complexity.

For local functional tests, replay synthetic connection summaries from several simulated devices. For the proposed peer comparison, check independent datasets for stable device identifiers, roles, overlapping activity and reliable labels. If those are missing, revisit the research question. Report simulation results separately and limit claims to the environments tested.

## Next step

[Suricata lab 03](../labs/suricata/segments/README.md) verified a marker across two segments. Proposed next step is an equal-length split control without the marker to check for unexpected alerts under the same layout.

## Verification

Two trials observed 128 versus 3 + 125 request bytes and one alert per case. The split exchange added 132 captured bytes. Lab 02 still passed. No live traffic or performance benchmark was used.

Explain abbreviations on first use and give the documented meaning of status codes.
