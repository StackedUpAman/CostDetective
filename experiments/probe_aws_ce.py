import json
from pathlib import Path

import boto3
from moto import mock_aws


@mock_aws
def probe_cost_explorer():
    ce = boto3.client("ce", region_name="us-east-1")
    response = ce.get_cost_and_usage(
        TimePeriod={"Start": "2026-02-01", "End": "2026-02-05"},
        Granularity="DAILY",
        Metrics=["UnblendedCost"],
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
    )

    out_path = Path(__file__).parent / "raw_ce_response.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(response, f, indent=2, default=str)

    print(f"Saved AWS Cost Explorer response to {out_path}")


if __name__ == "__main__":
    probe_cost_explorer()
