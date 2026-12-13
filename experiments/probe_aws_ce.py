
import json
import boto3
from moto import mock_aws


@mock_aws
def probe_cost_explorer():
    client = boto3.client("ce", region_name="us-east-1")
    response = client.get_cost_and_usage(
        TimePeriod={"Start": "2026-02-01", "End": "2026-02-05"},
        Granularity="DAILY",
        Metrics=["UnblendedCost"],
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
    )
    return response


if __name__ == "__main__":
    result = probe_cost_explorer()
    print(json.dumps(result, indent=2, default=str))
    with open("experiments/raw_ce_response.json", "w") as f:
        json.dump(result, f, indent=2, default=str)
    print("\nSaved to experiments/raw_ce_response.json")