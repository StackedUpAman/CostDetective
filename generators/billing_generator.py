import csv
from datetime import date, timedelta
from pathlib import Path
import random

ENV_TAG = "prod-us-east-1"
CURRENCY = "USD"

# Baseline daily costs per service (from docs/team/scenario_bible.md)
SERVICES = {
    "EC2": {
        "usage_type": "BoxUsage:m6i.large",
        "weekday_mean": 120.00,
        "weekend_mult": 0.85,
        "noise": 0.08,
    },
    "Lambda": {
        "usage_type": "AWS-Lambda-GB-Second",
        "weekday_mean": 15.00,
        "weekend_mult": 0.75,
        "noise": 0.12,
    },
    "NAT Gateway": {
        "usage_type": "NatGateway-Bytes",
        "weekday_mean": 25.00,
        "weekend_mult": 0.80,
        "noise": 0.10,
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
}

# Incident specifications (from docs/team/scenario_bible.md)
SCENARIOS = {
    "SCN-01": {
        "trigger_date": "2026-02-18",
        "duration_days": 5,
        "targets": {"EC2": {"type": "flat", "value": 310.00}},
    },
    "SCN-02": {
        "trigger_date": "2026-02-25",
        "duration_days": 6,
        "targets": {"EC2": {"type": "flat", "value": 460.00}},
    },
    "SCN-03": {
        "trigger_date": "2026-03-03",
        "duration_days": 3,
        "targets": {"NAT Gateway": {"type": "flat", "value": 190.00}},
    },
    "SCN-04": {
        "trigger_date": "2026-03-07",
        "duration_days": 8,
        "targets": {"S3": {"type": "ramp", "daily_step": 12.00}},
    },
    "SCN-05": {
        "trigger_date": "2026-03-11",
        "duration_days": 3,
        "targets": {
            "EC2": {"type": "multiplier", "factor": 1.85},
            "RDS": {"type": "multiplier", "factor": 1.85},
        },
    },
    "SCN-06": {
        "trigger_date": "2026-03-15",
        "duration_days": 4,
        "targets": {"RDS": {"type": "flat", "value": 210.00}},
    },
}


def generate_billing_data(
    scenario_id: str = "SCN-01",
    start_date: str = "2026-02-01",
    num_days: int = 60,
    seed: int = 42,
    output_path: str = "data/billing.csv",
) -> list[dict]:
    """Generate deterministic synthetic daily AWS billing data for a scenario."""
    if scenario_id not in SCENARIOS:
        raise ValueError(f"Unknown scenario_id: {scenario_id}")

    random.seed(seed)

    scenario = SCENARIOS[scenario_id]
    trigger_start = date.fromisoformat(scenario["trigger_date"])
    trigger_end = trigger_start + timedelta(days=scenario["duration_days"])
    sim_start = date.fromisoformat(start_date)

    rows = []
    service_names = sorted(SERVICES.keys())

    for day_offset in range(num_days):
        current_date = sim_start + timedelta(days=day_offset)
        is_weekend = current_date.weekday() >= 5
        in_incident = trigger_start <= current_date < trigger_end

        for service in service_names:
            cfg = SERVICES[service]
            base_cost = cfg["weekday_mean"]
            if is_weekend:
                base_cost *= cfg["weekend_mult"]

            if in_incident and service in scenario["targets"]:
                rule = scenario["targets"][service]
                if rule["type"] == "flat":
                    base_cost = rule["value"]
                elif rule["type"] == "multiplier":
                    base_cost = cfg["weekday_mean"] * rule["factor"]
                elif rule["type"] == "ramp":
                    incident_day = (current_date - trigger_start).days + 1
                    base_cost = cfg["weekday_mean"] + (rule["daily_step"] * incident_day)

            noise_factor = random.uniform(1 - cfg["noise"], 1 + cfg["noise"])
            daily_cost = max(0.0, round(base_cost * noise_factor, 2))

            rows.append(
                {
                    "date": current_date.isoformat(),
                    "service": service,
                    "usage_type": cfg["usage_type"],
                    "daily_cost_usd": daily_cost,
                    "currency": CURRENCY,
                    "env_tag": ENV_TAG,
                }
            )

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["date", "service", "usage_type", "daily_cost_usd", "currency", "env_tag"]

    with open(out_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            csv_row = dict(row)
            csv_row["daily_cost_usd"] = f"{row['daily_cost_usd']:.2f}"
            writer.writerow(csv_row)

    return rows


if __name__ == "__main__":
    generated = generate_billing_data()
    print(f"Generated {len(generated)} billing rows in data/billing.csv")
