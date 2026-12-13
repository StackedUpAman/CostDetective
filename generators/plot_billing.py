import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/billing.csv", parse_dates=["date"])
pivot = df.pivot(index="date", columns="service", values="daily_cost_usd")

ax = pivot.plot(figsize=(12, 6))
ax.set_title("Daily AWS cost by service (SCN-01)")
ax.set_ylabel("USD/day")
plt.savefig("docs/spike_chart.png", dpi=200, bbox_inches="tight")