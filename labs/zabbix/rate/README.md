# Lab 10 | Does the eth0 receive rate agree with Linux?

26 December 2026 · Starting revision 4cafe89 · Docker Desktop on Windows · Zabbix 8.0.1 · PostgreSQL 17

Compare the receive rate from [Lab 09](../discovery/README.md) with an independent calculation over one scheduled interval. The server and passive agent share a Linux network namespace. The counter covers all traffic received by that namespace on eth0, including lab activity. It cannot describe the entire Windows host.

![Measured receive rate and interval reference](rate.png)

[Editable chart](rate.svg) · [Chart code](plot.py) · [Linux observations](counter.csv) · [Zabbix observations](rates.csv) · [Read-only export](export.sql) · [Calculation](compare.py)

## Method

The two upstream items 71820 and 72258 have history set to zero. No raw samples were available for the archived rates in Lab 09. We left retention unchanged and observed a new interval. The independent reader used Linux sysfs inside the agent. Each row brackets the counter read with two Unix timestamps in nanoseconds. The loop slept 60 ms between reads. Actual intervals include command execution.

We used the first two consecutive new rate records after startup as boundaries. The **second** rate describes the interval ending there. Averaging the two rates would mix two different windows. The reference is the stored unsigned integer in bits per second.

For each endpoint, choose the last read completed before the recorded time. Subtract the cumulative byte counts, multiply by eight and divide by the elapsed seconds between read midpoints. The reported difference is the absolute gap in bps and its percentage of the second Zabbix rate.

For a separate sensitivity check, bracket each scheduled timestamp with adjacent counter reads. Assuming a monotone counter, subtract the later start reading from the earlier end reading for the lower bound. Reverse those choices for the upper bound. Divide both bit deltas by the scheduled elapsed time. These bounds describe the counter at the recorded timestamps. The exact instants when the agent read the kernel are unknown.

## Reproduce

From the repository root, run the archived calculation and optionally regenerate the chart. Python 3 and the standard library suffice for the calculation and SVG. Rendering PNG requires PyMuPDF.

```powershell
python labs/zabbix/rate/compare.py
python -B labs/zabbix/rate/plot.py
python -c "import pymupdf as p; d=p.open('labs/zabbix/rate/rate.svg'); d[0].get_pixmap().save('labs/zabbix/rate/rate.png')"
```

For a new trial, start the [agent overlay](../agent/README.md). Run this equivalent bounded capture in PowerShell. Keep new output separate from the archived run. The nine-minute budget allows for a warm-up poll. Extend the capture if the first two eligible rate records are missing.

```powershell
$stack = @('compose','-f','labs/zabbix/compose.yaml','-f','labs/zabbix/agent.yaml')
docker @stack start
'before_ns,rx_bytes,after_ns' | Set-Content trial.csv -Encoding ascii
docker @stack exec -T agent sh -c 'end=$(($(date +%s)+540)); while [ "$(date +%s)" -lt "$end" ]; do echo "$(date +%s%N),$(cat /sys/class/net/eth0/statistics/rx_bytes),$(date +%s%N)"; sleep 0.06; done' | Add-Content trial.csv -Encoding ascii
Get-Content labs/zabbix/rate/export.sql | docker @stack exec -T db psql -X -q -U zabbix -v ON_ERROR_STOP=1 -v lo=1798283340 -v hi=1798283520
```

The example SQL bounds reproduce the archived pair while retained. For new data, confirm the item ID, substitute the two poll seconds, and save the CSV output as rates.csv beside a copy of compare.py. Rename the corresponding trial.csv to counter.csv there. Stop the lab if it was initially stopped. The calculation rejects missing endpoints, gaps over one second, decreasing counters, clock reversals and unexpected poll spacing. A zero reference leaves relative difference undefined.

## Result and limitations

The archive retains 2,476 counter reads around 11:09–11:12 UTC. The original host loop closed the Docker output pipe at the time limit, producing a broken-pipe error more than ten seconds after the final poll. The archived portion covers both endpoints and passed continuity checks. The reproduction command above terminates inside the container.

| Quantity | Observed |
| --- | ---: |
| Counter at selected start | 26,558,877 bytes |
| Counter at selected end | 37,138,510 bytes |
| Observed elapsed time | 180.007539 s |
| Zabbix timestamp interval | 179.983918 s |
| Independent estimate | 470,186.217 bps |
| Stored rate | 470,240 bps |
| Absolute difference | 53.783 bps |
| Relative difference | 0.01144% |
| Bounds at recorded timestamps | 470,225.257 to 470,270.594 bps |

The stored rate falls inside the bounds. The independent estimate uses slightly earlier endpoints and a longer duration, so it can fall outside those bounds. Timing is a plausible contributor. The test cannot attribute the entire gap to a single cause. The bars summarize approximately ten seconds each. Only the horizontal line represents Zabbix's full-window rate.

This is one local observation without injected traffic or packet contents. Both methods share the Linux counter. Agreement tests the rate calculation, not physical link accuracy or performance under burst traffic. No external dataset, train/test split or random seed was used.
