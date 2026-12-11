#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/tf_probe"

terraform init
terraform providers schema -json > ../raw_tf_schema.json
terraform plan -var="max_nodes=8" -out=tfplan
terraform show -json tfplan > ../raw_tf_plan.json

echo "Saved Terraform schema and plan JSON to experiments/"
