# Managing a network and recognizing changes in device behavior

## Agreed direction

Build a platform adaptable to different networks. Focus the capstone on small and medium businesses. Administrators need to manage devices, monitor the network as a whole and understand how each device changes its behavior over time.

## Proposed management tasks

An administrator maintains a device inventory, assigns roles, checks availability and traffic trends, and records the outcome of alert reviews. The exact tasks remain open.

For example, many office computers may contact a new service during a scheduled update. Later, one computer repeatedly contacts an unfamiliar service while its peers remain idle. Both patterns differ from yesterday. The administrator needs evidence to decide which change warrants review.

## Proposed research focus

Given authorized connection summaries over time, identify deviations from a device's usual behavior and explain how they compare with devices performing the same role at the same time. For each flagged device, show the observation period, what changed, the expected range and the peer comparison. If history or peer data is insufficient, make that uncertainty visible.

The proposed scope assumes stable pseudonymous device identifiers and known device roles. It excludes payload inspection, automatic blocking and attribution of malicious intent.

## Testable question

Does adding contemporaneous peer behavior to a device's own history reduce false alerts during routine group activity without missing more labeled incidents?

Compare history alone with history plus peer context on the same held-out time periods. Set thresholds on earlier validation data at a common incident recall target. Report false alerts per 100 monitored device-hours and actual incident recall on the test period, using identical alert grouping. Count false alerts only in verified benign periods and report unreviewed alerts separately.

Include both isolated and group-wide incidents. A shared change could itself deserve review. A reduction in alerts accompanied by lower recall on group-wide incidents would count against the proposal.
