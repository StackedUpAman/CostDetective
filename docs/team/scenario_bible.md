# CostDetective: Scenario Bible

Single source of truth for all synthetic cloud cost incidents in **CostDetective**. All generators (`billing`, `k8s`, `terraform`, `git_log`) must read dates, service names, cost magnitudes, and root-cause artifacts from these specifications.

---

## 1. Simulation Defaults & Service Baselines

* **Window:** `2026-02-01` to `2026-04-01` (**60 days**)
* **Environment Tag:** `prod-us-east-1`
* **Currency:** `USD`
* **Default Seed:** `42`

| Service | `usage_type` | Weekday Mean (USD/day) | Weekend Multiplier | Daily Noise |
| :--- | :--- | :---: | :---: | :---: |
| `EC2` | `BoxUsage:m6i.large` | `$120.00` | `0.85x` | `±8%` |
| `RDS` | `InstanceUsage:db.r6g.large` | `$75.00` | `0.95x` | `±5%` |
| `S3` | `TimedStorage-ByteHrs` | `$40.00` | `1.00x` | `±3%` |
| `NAT Gateway` | `NatGateway-Bytes` | `$25.00` | `0.80x` | `±10%` |
| `Lambda` | `AWS-Lambda-GB-Second` | `$15.00` | `0.75x` | `±12%` |

---

## 2. Scenario Index

| ID | Scenario | Type | Trigger Date | Duration | Service(s) | Cost Impact |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **SCN-01** | EC2 Autoscaling Cap Raised *(Week 1)* | True Anomaly | `2026-02-18` | 5 days | `EC2` | `$120 → $310/day` (`+158%`) |
| **SCN-02** | Forgotten GPU Instance | True Anomaly | `2026-02-25` | 6 days | `EC2` | `$120 → $460/day` (`+283%`) |
| **SCN-03** | NAT Gateway Transfer Surge | True Anomaly | `2026-03-03` | 3 days | `NAT Gateway` | `$25 → $190/day` (`+660%`) |
| **SCN-04** | S3 Lifecycle Policy Removed | True Anomaly (Ramp) | `2026-03-07` | 8 days | `S3` | `$40 → $135/day` (`+$12/day` linear) |
| **SCN-05** | Product Launch Traffic Surge | False Alarm | `2026-03-11` | 3 days | `EC2`, `RDS` | `+85%` across both |
| **SCN-06** | Overlapping Replica & CronJob | Ambiguous | `2026-03-15` | 4 days | `RDS` | `$75 → $210/day` (`+180%`) |

---

## 3. Incident Specifications & Cross-Source Evidence

### SCN-01: EC2 Autoscaling Cap Raised *(Primary Week 1 Target)*
* **Root Cause:** `max_nodes` raised from `5` to `8` for a load test and never reverted, leaving 3 idle `m6i.large` nodes running.
* **Billing (`2026-02-18` to `2026-02-22`):** `EC2` jumps from `~$120.00/day` to `~$310.00/day`; other services stay normal.
* **Kubernetes:** Ready nodes jump `5 → 8` on `2026-02-18`; `api-gateway` replicas scale `6 → 12` then drop back to `6`, while node count stays at `8`.
* **Terraform:** `infra/variables.tf` sets `variable "max_nodes" { default = 8 }` (was `5`).
* **Git:** Commit `a1b2c3d` (`2026-02-18T14:22:00Z`, `r.sharma`): `"temp: bump max_nodes from 5 to 8 for afternoon load test"`.

### SCN-02: Forgotten GPU Instance
* **Root Cause:** A `g5.2xlarge` node group provisioned for an ML embedding benchmark was never torn down.
* **Billing (`2026-02-25` to `2026-03-02`):** `EC2` jumps from `~$120.00/day` to `~$460.00/day`.
* **Kubernetes:** Node labeled `accelerator=nvidia-a10g` (`g5.2xlarge`) active with `0` scheduled pods after `2026-02-25T19:00:00Z`.
* **Terraform:** `infra/ml_nodes.tf` adds `aws_eks_node_group.gpu_benchmark` (`desired_size = 1`, `instance_types = ["g5.2xlarge"]`).
* **Git:** Commit `d4e5f6a` (`2026-02-25T11:05:00Z`, `k.patel`): `"feat(ml): spin up g5.2xlarge node for embedding benchmark"`.

### SCN-03: NAT Gateway Data Transfer Surge
* **Root Cause:** Bad image tag on `worker-processor` caused continuous `ImagePullBackOff` retries pulling a `1.8 GB` image over public NAT due to a missing ECR/S3 VPC endpoint.
* **Billing (`2026-03-03` to `2026-03-05`):** `NAT Gateway` jumps from `~$25.00/day` to `~$190.00/day`.
* **Kubernetes:** `worker-processor` has `10` pods in `ImagePullBackOff` (`restartCount > 450`) starting `2026-03-03T08:15:00Z`.
* **Terraform:** `infra/vpc.tf` lacks `aws_vpc_endpoint` for `ecr.dkr` and `s3`.
* **Git:** Commit `7c8d9e0` (`2026-03-03T08:10:00Z`, `m.verma`): `"deploy: bump worker-processor image to v2.4.1-hotfix"`.

### SCN-04: S3 Lifecycle Policy Removed
* **Root Cause:** 3-day expiration `lifecycle_rule` deleted from `costdetective-prod-debug-logs` while `LOG_LEVEL="DEBUG"` generated `~400 GB/day`.
* **Billing (`2026-03-07` to `2026-03-14`):** `S3` climbs linearly by `~$12.00/day` from `~$40.00/day` to `~$135.00/day`.
* **Kubernetes:** ConfigMap `app-logging-config` has `LOG_LEVEL: "DEBUG"`.
* **Terraform:** `infra/storage.tf` removes `lifecycle_rule { id = "expire-debug-logs" expiration { days = 3 } }`.
* **Git:** Commit `9f0a1b2` (`2026-03-07T16:40:00Z`, `r.sharma`): `"refactor(storage): clean up legacy bucket rules"`.

### SCN-05: Scheduled Product Launch Surge *(False Alarm)*
* **Root Cause:** Legitimate 2.1x user traffic surge during v2.0 launch; autoscaling expanded and contracted cleanly.
* **Billing (`2026-03-11` to `2026-03-13`):** `EC2` (`~$120 → ~$222/day`) and `RDS` (`~$75 → ~$139/day`) rise `+85%` together, then normalize on `2026-03-14`.
* **Kubernetes:** Pods scale `6 → 11` matching RPS (`420 → 910 req/s`) with `0` error/pending pods.
* **Terraform / Git:** Zero `.tf` changes; only release tag `v2.0.0-launch` on `2026-03-11T06:00:00Z`.

### SCN-06: Overlapping DB Replica & Analytics CronJob *(Ambiguous)*
* **Root Cause:** Two independent same-day changes: a second `db.r6g.large` read replica (`+$75/day`) and an unindexed hourly analytics `CronJob` (`+$60/day` IOPS).
* **Billing (`2026-03-15` to `2026-03-18`):** `RDS` jumps from `~$75.00/day` to `~$210.00/day` (`+180%`).
* **Kubernetes:** `CronJob/cohort-analytics-rollup` starts hourly runs on `2026-03-15T09:30:00Z`.
* **Terraform:** `infra/database.tf` changes `read_replica_count` from `1` to `2`.
* **Git:** Two commits on `2026-03-15`: `3e4f5a6` (`"infra(rds): add analytics read replica"`) and `8b9c0d1` (`"feat(jobs): enable hourly cohort rollup cronjob"`).