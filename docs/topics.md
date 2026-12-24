# Comparing research topics

Use the same questions for each candidate. Mark unknowns explicitly and identify the cheapest way to resolve them.

| Question | Evidence to collect |
| --- | --- |
| Who has the problem? | One concrete use case and the cost of the current approach |
| How do the courses connect? | A responsibility for each course and the information exchanged between components |
| What can we test? | A question comparing a proposed change with a baseline under stated conditions |
| How will we judge the result? | A primary metric, a trade-off metric and a result that would contradict the hypothesis |
| What is already known? | Closest published work, its limitations and the proposed contribution |
| Can we finish in time? | Data access, permissions, compute, equipment, cost and a smaller fallback |
| What should we try first? | A short pilot with a clear condition for continuing or revising the idea |

## Selection milestone

The student selected the first topic. The session model and evaluation below remain proposals. Verify the closest prior work and the availability of the resources needed for a pilot. Record the chosen question, scope exclusions, evaluation plan and reasons for the choice in a short proposal before planning implementation.

## Initial candidates

These are hypotheses. Prior work, access to data and feasibility remain unverified.

1. **Network session monitoring for lab administrators.** Compare a statistical anomaly detector with and without state transitions from a session model. Measure false alerts per hour at matched recall and processing time per event. Pilot with synthetic lab sequences including benign retries. Check whether ordinary variations overwhelm the alerts.
2. **Access policy review for service owners.** Represent access requests as graph paths and time-dependent rules as automata. Compare learned prioritization of changed permissions with a fixed ordering. Measure recall in the first ten reviews and review time. Pilot on a small fictional service graph with independently labeled changes. Check whether enough realistic labels are available.
3. **Incident grouping for operations teams.** Combine service dependencies and event order to group network and host alerts into incidents. Compare with time-window grouping using pairwise F1 and reporting delay. Pilot by replaying overlapping simulated outages. Check whether concurrent incidents are incorrectly merged.

Keep test scenarios separate from training scenarios. Synthetic pilots establish feasibility only. Revisit the question if a simpler baseline performs equally well.
