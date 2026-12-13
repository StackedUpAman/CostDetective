import json
from pathlib import Path
import boto3
from moto import mock_aws


@mock_aws
def probe_cost_explorer() -> None:
    client = boto3.client("ce", region_name="us-east-1")
    response = client.get_cost_and_usage(
        TimePeriod={"Start": "2026-02-01", "End": "2026-02-05"},
        Granularity="DAILY",
        Metrics=["UnblendedCost"],
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
    )

    output_path = Path("experiments/raw_ce_response.json")
    output_path.write_text(json.dumps(response, indent=2, default=str), encoding="utf-8")
    print(f"Saved AWS Cost Explorer schema to {output_path}")


if __name__ == "__main__":
    probe_cost_explorer()