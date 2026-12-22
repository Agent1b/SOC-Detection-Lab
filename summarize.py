"""Calculate two different ratios from the published Wazuh lab counts."""

import csv
from pathlib import Path


def summarize(rows):
    samples = {}
    for row in rows:
        name = row["sample"]
        if name in samples:
            raise ValueError(f"Duplicate sample: {name}")
        if int(row["seconds"]) <= 0 or int(row["alerts"]) < 0:
            raise ValueError(f"Invalid duration or count: {name}")
        samples[name] = row

    if set(samples) != {"diagnostic", "idle_before", "idle_after"}:
        raise ValueError("Expected one diagnostic sample and two idle samples")

    diagnostic = samples["diagnostic"]
    total = int(diagnostic["alerts"])
    related = int(diagnostic["health_check_file_alerts"])
    if not 0 <= related <= total or total == 0:
        raise ValueError("Check the diagnostic total and subset")

    before, after = samples["idle_before"], samples["idle_after"]
    if int(before["seconds"]) != int(after["seconds"]):
        raise ValueError("Compare equal idle windows")
    if int(before["alerts"]) == 0:
        raise ValueError("An idle baseline of zero has no percentage change")

    share = related / total
    reduction = 1 - int(after["alerts"]) / int(before["alerts"])
    approximate = any(s["precision"] == "approximate" for s in (before, after))
    return share, reduction, approximate


if __name__ == "__main__":
    with Path(__file__).with_name("measurements.csv").open(
        encoding="utf-8", newline=""
    ) as source:
        share, reduction, approximate = summarize(csv.DictReader(source))
    print(f"Health-check file alerts in the diagnostic sample: {share:.1%}")
    prefix = "about " if approximate else ""
    print(f"Reduction in idle alert volume: {prefix}{reduction:.0%}")
