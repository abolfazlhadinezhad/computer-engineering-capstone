# Project status

## Product comparison

The student selected **Intelligent Network Behavior Monitoring & Anomaly Detection**. The research question, data and technology stack remain open.

## Agreed constraints

- Allow 3 to 5 months for the entire capstone, including study, implementation, testing, deployment, evaluation, documentation and a complete paper manuscript. Further expansion is optional.
- Choose methods the student can implement and explain using undergraduate coursework plus limited independent study, without specialist supervision.
- Document the evaluation and its limitations in the paper. Publication depends on the evidence and originality of the findings.
- Use the local IRANSansX family for Persian output. A fresh clone will need the font files supplied separately before Persian rendering can be verified.

## Product direction

- Build and deploy a software product focused on networks and defensive security. Web and mobile delivery are options. The client mix is open.
- Integrate programming, software design, databases and testing with networking, operating systems and secure computing.
- Learn typical behavior for each device over time alongside network management and monitoring. Consider automata only where useful. Hardware is optional.

## Evaluation constraints

Plan for one computer. Access to an organization or a multi-device lab is optional. Preserve rigorous testing and reproducible evaluation while avoiding unnecessary complexity.

For local functional tests, replay synthetic connection summaries from several simulated devices. For the proposed peer comparison, check independent datasets for stable device identifiers, roles, overlapping activity and reliable labels. If those are missing, revisit the research question. Report simulation results separately and limit claims to the environments tested.

## Next step

[Suricata lab 02](../labs/suricata/trace/README.md) reconciled one marker exchange. Proposed next step is a controlled comparison of one contiguous request with the same bytes split across segments, verifying the actual boundaries before comparing alerts.

## Verification

Zeek 9.0.2 and Suricata 8.0.2 agreed with independent packet counts. The marker was in frame 4 and the alert referenced frame 8. The 25 microsecond capture interval cannot establish processing latency.

Explain abbreviations on first use and give the documented meaning of status codes.
