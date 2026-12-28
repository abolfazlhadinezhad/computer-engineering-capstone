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

[Three-tool comparison](reviews/suricata/comparison.md) proposes testing connection records first. Next, validate the benign marker rule on a fixed offline capture and an equal-length control in an isolated Suricata lab.

## Verification

Checked archived Zabbix and Zeek figures and replayed the Suricata exercises. No shared traffic benchmark or Suricata sensor run. The [Zeek dashboard](../labs/zeek/console.md) containers were absent from the active Docker context during review.

Explain abbreviations on first use and give the documented meaning of status codes.
