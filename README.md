# Where were all those Wazuh alerts coming from?

[Mihael Baazov](https://github.com/Agent1b) · [Research portfolio](https://agent1b.github.io/#projects) · August 2026

I had about 640 alerts in two minutes while my lab was sitting idle. Before I could use those logs to test anything, I needed to find out what was so busy.

## The monitoring server was watching itself

I looked at a 155-second sample. Of the 1,126 alerts, **1,026** came from the same pair of file integrity rules on the monitoring server. Wazuh kept seeing temporary files appear and disappear as containers ran their health checks.

I narrowed the file monitoring exception to the temporary filename pattern I’d traced to the runtime. I kept the rest of the directory under observation.

| Idle window | Alerts in two minutes |
| --- | ---: |
| Before tuning | About 640 |
| After tuning | 21 |

That’s roughly **97% fewer alerts at idle** in this lab. The 155-second sample helped me find the cause. The two-minute counts are a separate comparison.

There’s a trade-off. A file matching the exception could go unnoticed by that check. If I rebuilt the lab, I’d give the services a separate place for their temporary files. I’d also repeat the measurement over longer windows and check that unrelated file changes still trigger alerts. These counts alone can’t tell me how many real events I’d catch or miss.

## A separate check on SSH alerts

Earlier in the same build, I made five unsuccessful SSH sign-in attempts on a Linux test VM. Within about 45 seconds, I could find the alerts in the Wazuh index by searching for that machine’s agent name. That confirmed the path from the VM to the index on that run. I’d repeat this check after any change to log collection.

## Lab setup

I kept the test machines on an isolated virtual network behind OPNsense. Wazuh collected endpoint events, Suricata monitored network traffic and OpenCanary ran on its own VM. My [home server](https://github.com/Agent1b/Home-Security-Lab) is a separate setup.

## Check the numbers

[measurements.csv](measurements.csv) contains the aggregate counts from my lab notes. Run `python3 summarize.py` from this directory with Python 3.9 or newer. It uses the standard library and reads only that file.

The script checks that the idle windows are comparable and calculates both percentages. It can’t replay the original events. I’ve kept the raw logs and machine identifiers private.

For a detection you can run against synthetic events, see my [Windows Sigma tests](https://github.com/Agent1b/extrasploit-c2-detection-research).
