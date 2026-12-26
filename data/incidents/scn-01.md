# SCN-01: EC2 Autoscaling Cap Raised

## Incident ID / Title
SCN-01 - EC2 cost spike after autoscaling max_nodes raised from 5 to 8

## Affected Services
EC2 (BoxUsage:m6i.large)

## Symptoms
- EC2 daily cost jumps from about $120 to about $310 (+158%) for 5 days starting 2026-02-18
- Other services (RDS, S3, NAT Gateway, Lambda) stay at normal levels
- Kubernetes ready nodes go from 5 to 8 and stay at 8
- api-gateway replicas scale 6 -> 12 and drop back to 6, but node count does not shrink

## Root Cause
The autoscaling cap (max_nodes) was raised from 5 to 8 for a temporary load test and never reverted. Three idle m6i.large nodes kept running after the test ended. The change is in infra/variables.tf and a commit titled "temp: bump max_nodes from 5 to 8 for afternoon load test".

## Metrics to Check
- EC2 daily cost per service (billing data)
- Ready node count in the cluster
- Pod count per node and idle node utilization
- Terraform diff on max_nodes in infra/variables.tf
- Recent commits touching autoscaling or node settings

## Remediation Steps
1. Confirm the 3 extra nodes are idle (low CPU, few or no pods).
2. Revert max_nodes from 8 to 5 in infra/variables.tf.
3. Run terraform plan and apply, then verify nodes scale back down to 5.
4. Check that EC2 daily cost returns to the baseline of about $120.
5. Add a review rule so temporary capacity changes need an expiry date.