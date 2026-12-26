# SCN-03: NAT Gateway Data Transfer Surge

## Incident ID / Title
SCN-03 - NAT Gateway cost surge from ImagePullBackOff retries over public NAT

## Affected Services
NAT Gateway (NatGateway-Bytes)

## Symptoms
- NAT Gateway daily cost jumps from about $25 to about $190 (+660%) for 3 days starting 2026-03-03
- Other services stay at normal levels
- worker-processor has 10 pods in ImagePullBackOff with restartCount above 450, starting 2026-03-03T08:15:00Z

## Root Cause
A bad image tag on worker-processor caused continuous ImagePullBackOff retries. Each retry pulled a 1.8 GB image over the public NAT Gateway because there is no VPC endpoint for ECR or S3. infra/vpc.tf lacks aws_vpc_endpoint resources for ecr.dkr and s3. The triggering commit is "deploy: bump worker-processor image to v2.4.1-hotfix".

## Metrics to Check
- NAT Gateway bytes transferred and daily cost (billing data)
- Pods in ImagePullBackOff or Pending state, and their restart counts
- Image tag and image size of the failing deployment
- Terraform config for VPC endpoints (ecr.dkr, s3) in infra/vpc.tf
- Recent deploy commits that change image tags

## Remediation Steps
1. Roll back worker-processor to the last known good image tag to stop the retries.
2. Verify the pods reach Running and no pods remain in ImagePullBackOff.
3. Add aws_vpc_endpoint resources for ecr.dkr and s3 in infra/vpc.tf so image pulls skip the public NAT.
4. Run terraform plan and apply.
5. Check that NAT Gateway daily cost returns to the baseline of about $25.
6. Add an alert on pods stuck in ImagePullBackOff and a check that image tags exist before deploy.