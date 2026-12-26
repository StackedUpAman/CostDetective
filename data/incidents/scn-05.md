# SCN-05: Scheduled Product Launch Surge (False Alarm)

## Incident ID / Title
SCN-05 - EC2 and RDS cost rise from legitimate product launch traffic

## Affected Services
EC2 (BoxUsage:m6i.large), RDS (InstanceUsage:db.r6g.large)

## Symptoms
- EC2 rises from about $120 to about $222 per day and RDS from about $75 to about $139 per day (+85% each) from 2026-03-11 to 2026-03-13
- Costs return to normal on 2026-03-14
- Pods scale 6 -> 11 in step with requests per second (420 -> 910 req/s)
- 0 error or pending pods
- No Terraform changes; only the release tag v2.0.0-launch on 2026-03-11T06:00:00Z

## Root Cause
A legitimate 2.1x user traffic surge during the v2.0 launch. Autoscaling expanded and contracted cleanly. This is a false alarm: the cost increase is expected business activity, not a misconfiguration.

## Metrics to Check
- Requests per second against pod count (they should scale together)
- Error pods and pending pods (expect 0)
- EC2 and RDS costs rising together and returning to baseline after the event
- Terraform changes (expect none) and the release tag or launch calendar
- Whether the date matches a planned launch or marketing event

## Remediation Steps
1. Confirm the cost rise lines up with a planned launch and traffic growth.
2. Verify autoscaling scaled back down after the surge.
3. Take no corrective action if costs return to baseline.
4. Note the event so future detections on the same dates are marked as expected.