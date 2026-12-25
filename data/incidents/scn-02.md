# SCN-02: Forgotten GPU Instance

## Incident ID / Title
SCN-02 - EC2 cost spike from a forgotten g5.2xlarge GPU node group

## Affected Services
EC2 (BoxUsage:m6i.large baseline, GPU node group on g5.2xlarge)

## Symptoms
- EC2 daily cost jumps from about $120 to about $460 (+283%) for 6 days starting 2026-02-25
- Other services stay at normal levels
- A Kubernetes node labeled accelerator=nvidia-a10g (g5.2xlarge) is active but has 0 scheduled pods after 2026-02-25T19:00:00Z

## Root Cause
A g5.2xlarge node group was provisioned for an ML embedding benchmark and never torn down. Terraform in infra/ml_nodes.tf added aws_eks_node_group.gpu_benchmark (desired_size = 1, instance_types = ["g5.2xlarge"]). The related commit is "feat(ml): spin up g5.2xlarge node for embedding benchmark".

## Metrics to Check
- EC2 daily cost per service (billing data)
- Node list with labels and instance types (look for accelerator=nvidia-a10g)
- Pods scheduled on the GPU node (expect 0)
- Terraform plan for infra/ml_nodes.tf and the gpu_benchmark node group
- Recent commits that add ML or GPU infrastructure

## Remediation Steps
1. Confirm the GPU node has no running workloads and the benchmark is finished.
2. Ask the owner of the benchmark whether the node is still needed.
3. Remove aws_eks_node_group.gpu_benchmark from infra/ml_nodes.tf, or set desired_size to 0.
4. Run terraform plan and apply, then verify the g5.2xlarge node is gone.
5. Check that EC2 daily cost returns to the baseline of about $120.
6. Tag experimental infrastructure with an owner and a teardown date.