import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

SERVICE_BASELINES = {
    "EC2": {
        "usage_type": "BoxUsage:m6i.large",
        "weekday_mean": 120.00,
        "weekend_mult": 0.85,
        "noise": 0.08,
    },
    "RDS": {
        "usage_type": "InstanceUsage:db.r6g.large",
        "weekday_mean": 75.00,
        "weekend_mult": 0.95,
        "noise": 0.05,
    },
    "S3": {
        "usage_type": "TimedStorage-ByteHrs",
        "weekday_mean": 40.00,
        "weekend_mult": 1.00,
        "noise": 0.03,
    },
    "NAT Gateway": {
        "usage_type": "NatGateway-Bytes",
        "weekday_mean": 25.00,
        "weekend_mult": 0.80,
        "noise": 0.10,
    },
    "Lambda": {
        "usage_type": "AWS-Lambda-GB-Second",
        "weekday_mean": 15.00,
        "weekend_mult": 0.75,
        "noise": 0.12,
    },
}

SCENARIOS = {
    "SCN-01": {
        "trigger_date": "2026-02-18",
        "duration_days": 5,
        "mode": "multiplier",
        "effects": {"EC2": 310.0 / 120.0},  # $120 -> ~$310/day (+158%)
    },
    "SCN-02": {
        "trigger_date": "2026-02-25",
        "duration_days": 6,
        "mode": "multiplier",
        "effects": {"EC2": 460.0 / 120.0},  # $120 -> ~$460/day (+283%)
    },
    "SCN-03": {
        "trigger_date": "2026-03-03",
        "duration_days": 3,
        "mode": "multiplier",
        "effects": {"NAT Gateway": 190.0 / 25.0},  # $25 -> ~$190/day (+660%)
    },
    "SCN-04": {
        "trigger_date": "2026-03-07",
        "duration_days": 8,
        "mode": "linear_ramp",
        "effects": {"S3": 12.0},  # +$12/day linear growth ($40 -> ~$135/day)
    },
    "SCN-05": {
        "trigger_date": "2026-03-11",
        "duration_days": 3,
        "mode": "multiplier",
        "effects": {"EC2": 1.85, "RDS": 1.85},  # +85% across both (false alarm)
    },
    "SCN-06": {
        "trigger_date": "2026-03-15",
        "duration_days": 4,
        "mode": "multiplier",
        "effects": {"RDS": 210.0 / 75.0},  # $75 -> ~$210/day (+180%)
    },
}


def generate_billing_data(
    scenario_id: str = "SCN-01",
    start_date: str = "2026-02-01",
    num_days: int = 60,
    seed: int = 42,
    output_path: str = "data/billing.csv",
) -> list[dict]:
    random.seed(seed)
    start_dt = datetime.strptime(start_date, "%Y-%m-%d").date()
    scenario = SCENARIOS.get(scenario_id)

    trigger_dt = None
    end_dt = None
    if scenario:
        trigger_dt = datetime.strptime(scenario["trigger_date"], "%Y-%m-%d").date()
        end_dt = trigger_dt + timedelta(days=scenario["duration_days"] - 1)

    rows: list[dict] = []

    for day_offset in range(num_days):
        current_date = start_dt + timedelta(days=day_offset)
        date_str = current_date.isoformat()
        is_weekend = current_date.weekday() >= 5  # 5 = Saturday, 6 = Sunday

        # Sorted alphabetically: EC2, Lambda, NAT Gateway, RDS, S3
        for service in sorted(SERVICE_BASELINES.keys()):
            cfg = SERVICE_BASELINES[service]
            base_cost = cfg["weekday_mean"]
            if is_weekend:
                base_cost *= cfg["weekend_mult"]

            # Apply scenario anomaly if active on current_date for this service
            if (
                scenario
                and trigger_dt <= current_date <= end_dt
                and service in scenario["effects"]
            ):
                effect_val = scenario["effects"][service]
                if scenario["mode"] == "multiplier":
                    base_cost *= effect_val
                elif scenario["mode"] == "linear_ramp":
                    days_into_ramp = (current_date - trigger_dt).days + 1
                    base_cost += effect_val * days_into_ramp

            # Apply deterministic daily noise
            noise_factor = 1.0 + random.uniform(-cfg["noise"], cfg["noise"])
            daily_cost = round(base_cost * noise_factor, 2)

            rows.append(
                {
                    "date": date_str,
                    "service": service,
                    "usage_type": cfg["usage_type"],
                    "daily_cost_usd": daily_cost,
                    "currency": "USD",
                    "env_tag": "prod-us-east-1",
                }
            )

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["date", "service", "usage_type", "daily_cost_usd", "currency", "env_tag"]

    with out_file.open(mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            csv_row = {**row, "daily_cost_usd": f"{row['daily_cost_usd']:.2f}"}
            writer.writerow(csv_row)

    return rows


if __name__ == "__main__":
    generated = generate_billing_data(scenario_id="SCN-01", seed=42)
    print(f"Generated {len(generated)} rows in data/billing.csv")