import json
import boto3
from moto import mock_aws

@mock_aws
def main():
    ce = boto3.client("ce", region_name="us-east-1")
    resp = ce.get_cost_and_usage(
        TimePeriod={"Start": "2026-02-01", "End": "2026-02-05"},
        Granularity="DAILY",
        Metrics=["UnblendedCost"],
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
    )
    with open("experiments/raw_ce_response.json", "w") as f:
        json.dump(resp, f, indent=2, default=str)

main()