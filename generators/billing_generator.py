import csv
import random
from datetime import date, timedelta

SERVICES = {
    "EC2": {"usage_type": "BoxUsage:m6i.large", "mean": 120.00, "weekend": 0.85, "noise": 0.08},
    "RDS": {"usage_type": "InstanceUsage:db.r6g.large", "mean": 75.00, "weekend": 0.95, "noise": 0.05},
    "S3": {"usage_type": "TimedStorage-ByteHrs", "mean": 40.00, "weekend": 1.00, "noise": 0.03},
    "NAT Gateway": {"usage_type": "NatGateway-Bytes", "mean": 25.00, "weekend": 0.80, "noise": 0.10},
    "Lambda": {"usage_type": "AWS-Lambda-GB-Second", "mean": 15.00, "weekend": 0.75, "noise": 0.12},
}

def generate_billing_data(
    scenario_id: str = "SCN-01",
    start_date: str = "2026-02-01",
    num_days: int = 60,
    seed: int = 42,
    output_path: str = "data/billing.csv",
) -> list[dict]:
    random.seed(seed)
    start = date.fromisoformat(start_date)
    rows = []

    for i in range(num_days):
        day = start + timedelta(days=i)
        is_weekend = day.weekday() >= 5

        for name, cfg in SERVICES.items():
            mean = cfg["mean"]
            if scenario_id == "SCN-01" and name == "EC2" and date(2026, 2, 18) <= day <= date(2026, 2, 22):
                mean = 310.00
            cost = mean
            if is_weekend:
                cost *= cfg["weekend"]
            cost *= 1 + random.uniform(-cfg["noise"], cfg["noise"])

            rows.append({
                "date": day.isoformat(),
                "service": name,
                "usage_type": cfg["usage_type"],
                "daily_cost_usd": f"{cost:.2f}",
                "currency": "USD",
                "env_tag": "prod-us-east-1",
            })
    rows.sort(key=lambda r: (r["date"], r["service"]))
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return rows

if __name__ == "__main__":
    data = generate_billing_data()
    print(len(data))
    print([r["daily_cost_usd"] for r in data if r["service"] == "EC2"][15:25])