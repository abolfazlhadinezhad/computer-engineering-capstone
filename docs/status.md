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

[Lab 07](../labs/zabbix/outage/README.md) measured one controlled agent interruption. Proposed Lab 08: trace event 9 from problem to recovery in the action history and check whether any notification was attempted, without sending messages.

## Verification

The agent recovered and the archived evidence passed python labs/zabbix/outage/verify.py. Detection took 200.51 s and recovery detection took 57.23 s in this run. [Lab 06](../labs/zabbix/triggers/README.md) explains the rule. Notification delivery remains untested.
