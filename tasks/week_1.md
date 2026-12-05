# Week 1 Tasks: Cloud API Discovery & Synthetic Billing Data ("Make the Crime Scene")

**Goal:** Probe real AWS Cost Explorer, Kubernetes, and Terraform APIs locally (zero cloud spend), verify the exact field schemas needed for CostDetective, and build a scenario-driven, deterministic Python generator (`generators/billing_generator.py`) that creates 60 days of billing data for a chosen scenario.

---

## AWS Services Reference (What We Are Modeling)

* **EC2 (Elastic Compute Cloud):** Virtual servers running application workloads; billed per hour/second by instance size (CPU, RAM, GPU) and active instance count.
* **RDS (Relational Database Service):** Managed SQL databases; billed by database instance size, storage volume, read replicas, and disk I/O operations (IOPS).
* **S3 (Simple Storage Service):** Object storage for files, backups, and logs; billed per GB stored per month plus API request and retrieval volume.
* **NAT Gateway:** Managed network gateway letting private-subnet workloads (like Kubernetes pods) reach the external internet; billed per hour plus per GB of outbound data transferred.
* **Lambda:** Serverless compute running event-driven code without managing servers; billed strictly by request count and execution duration (`GB-seconds`).

---

## Task 1.1: Environment & Git Setup

1. Ensure **Python 3.11+**, **Git**, **VS Code**, and **Terraform CLI** are installed on your machine.
2. Clone the repository and create your local virtual environment:
   ```bash
   git clone <YOUR_GITHUB_REPO_URL>
   cd costdetective
   python -m venv .venv
   ```
3. Activate `.venv` and install all dependencies:
   ```bash
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS / Linux:      source .venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. Verify your setup works by confirming `boto3`, `moto`, `kubernetes`, `pandas`, and `matplotlib` import without errors.

---

## Task 1.2: Probe Cloud & Infrastructure APIs (`experiments/`)

Before writing any synthetic data generator, inspect the real JSON structures returned by each platform. Write these three probe scripts from scratch inside `experiments/` (on a feature branch like `feat/api-probes-<your-name>`).

### A. AWS Cost Explorer Probe (`experiments/probe_aws_ce.py`)
* **Packages:** `boto3`, `moto`
* **No-Cloud Trick:** Decorate your function with `@mock_aws` from `moto` so `boto3` executes locally without AWS credentials or billing.
* **What to Call:** Initialize `boto3.client("ce", region_name="us-east-1")` and call `get_cost_and_usage(...)` with:
  * `TimePeriod={"Start": "2026-02-01", "End": "2026-02-05"}`
  * `Granularity="DAILY"`
  * `Metrics=["UnblendedCost"]`
  * `GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}]`
* **Output:** Save the response dictionary to `experiments/raw_ce_response.json` (gitignored) and inspect where the date, service name, dollar amount, and currency unit live.

### B. Kubernetes API Probe (`experiments/probe_k8s.py`)
* **Package:** `kubernetes`
* **No-Cloud Trick:** Either run against a local `kind`/`minikube` cluster using `config.load_kube_config()`, **or** instantiate `client.V1Node` and `client.V1Deployment` objects offline and serialize them via `client.ApiClient().sanitize_for_serialization(...)`.
* **What to Inspect:** Explore `CoreV1Api().list_node()` and `AppsV1Api().list_namespaced_deployment(...)` to find node capacity, readiness conditions, desired replicas, and ready replicas.
* **Output:** Save the serialized JSON payload to `experiments/raw_k8s_response.json` (gitignored).

### C. Terraform Plan & Schema Probe (`experiments/tf_probe/main.tf`)
* **CLI / Provider:** Terraform CLI with `hashicorp/null` or `hashicorp/local` (runs 100% locally).
* **What to Run:** Define a `variable "max_nodes" { default = 5 }` and a `null_resource` triggered by `var.max_nodes`. Run:
  ```bash
  cd experiments/tf_probe
  terraform init
  terraform providers schema -json > ../raw_tf_schema.json
  terraform plan -var="max_nodes=8" -out=tfplan
  terraform show -json tfplan > ../raw_tf_plan.json
  ```
* **Output:** Inspect `resource_changes` in `raw_tf_plan.json` to see how Terraform represents `before` and `after` configuration diffs.

---

## Task 1.3: Verify Parameter Contract (`docs/data_contract.md`)

1. Compare your three `raw_*.json` dumps against Section 1 and Section 2 of `docs/data_contract.md`.
2. Notice critical data quirks (for example, AWS Cost Explorer returns `UnblendedCost.Amount` as a **string**, which must be cast to a `float` in our CSV).
3. Check off the items in **Section 5 (Mentee API Probe Sign-Off Checklist)** of `docs/data_contract.md` and commit your updated checklist via PR.

---

## Task 1.4: Build the Scenario-Driven Billing Generator (`generators/billing_generator.py`)

Build `generators/billing_generator.py` so it reads scenario definitions from `docs/scenario_bible.md` (or a structured scenario config dictionary) and generates the matching dataset for any selected `scenario_id`:

* **Function Signature:**
  ```python
  def generate_billing_data(
      scenario_id: str = "SCN-01",
      start_date: str = "2026-02-01",
      num_days: int = 60,
      seed: int = 42,
      output_path: str = "data/billing.csv",
  ) -> list[dict]:
      ...
  ```
* **Simulation Window:** **60 consecutive days** from `2026-02-01` to `2026-04-01`.
* **Services & Baselines (from `docs/scenario_bible.md`):**
  * `EC2` (`BoxUsage:m6i.large`): `$120.00/day` weekday mean, `0.85x` weekend multiplier, `±8%` daily noise
  * `RDS` (`InstanceUsage:db.r6g.large`): `$75.00/day` weekday mean, `0.95x` weekend multiplier, `±5%` daily noise
  * `S3` (`TimedStorage-ByteHrs`): `$40.00/day` weekday mean, `1.00x` weekend multiplier, `±3%` daily noise
  * `NAT Gateway` (`NatGateway-Bytes`): `$25.00/day` weekday mean, `0.80x` weekend multiplier, `±10%` daily noise
  * `Lambda` (`AWS-Lambda-GB-Second`): `$15.00/day` weekday mean, `0.75x` weekend multiplier, `±12%` daily noise
* **Week 1 Target (`scenario_id="SCN-01"`):** Applies `SCN-01`'s rule automatically so `EC2` jumps from `~$120/day` to `~$310/day` (`+158%`) starting `2026-02-18` for 5 days (`2026-02-18` to `2026-02-22`), while later weeks can pass `SCN-02` through `SCN-06` into the exact same function.
* **Determinism:** Use `random.seed(seed)` (default `42`) so running the script twice produces byte-for-byte identical output.
* **CSV Output (`data/billing.csv`):**
  * Columns: `date,service,usage_type,daily_cost_usd,currency,env_tag`
  * Total rows: `300` data rows + `1` header row (`301` lines), sorted ascending by `date`, then `service`.

---

## Task 1.5: Visualize & Verify (`docs/spike_chart.png`)

1. **Generate Dataset:** Run `generators/billing_generator.py` with `scenario_id="SCN-01"` and `seed=42` to produce `data/billing.csv`.
2. **Plot the Data:** Write a plotting function (or helper script `generators/plot_billing.py`) using `matplotlib` that reads `data/billing.csv` and plots daily cost over the 60-day window for all 5 services.
3. **Visual Verification:** Save the high-resolution chart to `docs/spike_chart.png` and verify by eye that:
   * Weekly weekend dips are visible on normal days.
   * The `2026-02-18` `EC2` spike stands out unmistakably while the other 4 services remain flat.

---

## Definition of Done (Week 1 PR Checklist)

Before Sunday's demo, confirm all of the following are merged into `main`:

* [ ] Clean probe scripts in `experiments/` (`raw_*.json` files remain gitignored).
* [ ] Signed-off checklist in `docs/data_contract.md`.
* [ ] Scenario-driven `generators/billing_generator.py` and `data/billing.csv` (`301` lines, reproducible with `seed=42`).
* [ ] `docs/spike_chart.png` clearly displaying the `SCN-01` `EC2` spike.
* [ ] Ready to walk a mentor line-by-line through every function you wrote.