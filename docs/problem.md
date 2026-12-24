# Which changes in device behavior deserve review?

**Discussion draft.** The topic is confirmed. The setting and evaluation below are proposals.

## Decision and setting

An administrator of a teaching lab needs to decide which devices to review after a change in network activity. At the start of a class, many workstations may contact a new course service together. Later, one workstation may repeatedly contact an unfamiliar service while its peers remain idle. Both changes are unusual relative to yesterday. The administrator needs evidence to decide which one warrants attention. Neither observation alone proves an intrusion.

## Problem

Given authorized connection summaries over time, identify deviations from a device's usual behavior and explain how they compare with devices performing the same role at the same time. For each flagged device, show the observation period, what changed, the expected range and the peer comparison. If history or peer data is insufficient, make that uncertainty visible.

The proposed scope assumes stable pseudonymous device identifiers and known device roles. It excludes payload inspection, automatic blocking and attribution of malicious intent.

## Testable question

Does adding contemporaneous peer behavior to a device's own history reduce false alerts during routine group activity without missing more labeled incidents?

Compare history alone with history plus peer context on the same held-out time periods. Set thresholds on earlier validation data at a common incident recall target. Report false alerts per 100 monitored device-hours and actual incident recall on the test period, using identical alert grouping. Count false alerts only in verified benign periods and report unreviewed alerts separately.

Include both isolated and group-wide incidents. A shared change could itself deserve review. A reduction in alerts accompanied by lower recall on group-wide incidents would count against the proposal.
