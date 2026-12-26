# SCN-04: S3 Lifecycle Policy Removed

## Incident ID / Title
SCN-04 - S3 storage cost ramp after the debug log expiration rule was removed

## Affected Services
S3 (TimedStorage-ByteHrs)

## Symptoms
- S3 daily cost climbs linearly by about $12 per day, from about $40 to about $135, between 2026-03-07 and 2026-03-14
- Other services stay at normal levels
- ConfigMap app-logging-config has LOG_LEVEL set to "DEBUG"
- The bucket costdetective-prod-debug-logs keeps growing, around 400 GB per day

## Root Cause
The 3-day expiration lifecycle_rule (expire-debug-logs) was deleted from the costdetective-prod-debug-logs bucket in infra/storage.tf while LOG_LEVEL was DEBUG, so debug logs were never deleted. The related commit is "refactor(storage): clean up legacy bucket rules".

## Metrics to Check
- S3 daily cost trend (linear ramp rather than a single step)
- Bucket size and daily growth for costdetective-prod-debug-logs
- Lifecycle rules on the bucket
- LOG_LEVEL value in the app-logging-config ConfigMap
- Terraform diff in infra/storage.tf and recent cleanup commits

## Remediation Steps
1. Set LOG_LEVEL back to INFO in the app-logging-config ConfigMap and restart the affected pods.
2. Restore the lifecycle_rule expire-debug-logs with a 3-day expiration in infra/storage.tf.
3. Run terraform plan and apply, then confirm old objects start expiring.
4. Check that S3 daily cost stops climbing and trends back toward the baseline of about $40.
5. Review cleanup commits that remove storage rules before merging them.