
import json
from datetime import datetime, timezone
from kubernetes import client


def build_fake_node():
    return client.V1Node(
        metadata=client.V1ObjectMeta(name="node-1", labels={"role": "worker"}),
        status=client.V1NodeStatus(
            capacity={"cpu": "8", "memory": "32Gi", "pods": "110"},
            allocatable={"cpu": "7800m", "memory": "30Gi", "pods": "110"},
            conditions=[
                client.V1NodeCondition(
                    type="Ready", status="True",
                    last_heartbeat_time=datetime(2026, 2, 18, tzinfo=timezone.utc),
                )
            ],
        ),
    )


def build_fake_deployment():
    return client.V1Deployment(
        metadata=client.V1ObjectMeta(name="billing-api", namespace="default"),
        spec=client.V1DeploymentSpec(
            replicas=5,
            selector=client.V1LabelSelector(match_labels={"app": "billing-api"}),
            template=client.V1PodTemplateSpec(
                metadata=client.V1ObjectMeta(labels={"app": "billing-api"}),
                spec=client.V1PodSpec(containers=[
                    client.V1Container(
                        name="billing-api", image="billing-api:v1.4.0",
                        resources=client.V1ResourceRequirements(
                            requests={"cpu": "250m", "memory": "256Mi"},
                            limits={"cpu": "500m", "memory": "512Mi"},
                        ),
                    )
                ]),
            ),
        ),
        status=client.V1DeploymentStatus(
            replicas=5, ready_replicas=5, available_replicas=5, updated_replicas=5,
        ),
    )


if __name__ == "__main__":
    api_client = client.ApiClient()
    node_json = api_client.sanitize_for_serialization(build_fake_node())
    deployment_json = api_client.sanitize_for_serialization(build_fake_deployment())

    print(json.dumps({"node": node_json, "deployment": deployment_json}, indent=2, default=str))
    with open("experiments/raw_k8s_response.json", "w") as f:
        json.dump({"node": node_json, "deployment": deployment_json}, f, indent=2, default=str)