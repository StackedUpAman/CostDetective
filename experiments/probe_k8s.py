import json
from pathlib import Path

from kubernetes import client


def probe_k8s_offline():
    node = client.V1Node(
        metadata=client.V1ObjectMeta(name="ip-10-0-1-12.ec2.internal"),
        status=client.V1NodeStatus(
            capacity={"cpu": "2", "memory": "8Gi"},
            conditions=[
                client.V1NodeCondition(type="Ready", status="True"),
            ],
        ),
    )

    deployment = client.V1Deployment(
        metadata=client.V1ObjectMeta(name="api-gateway", namespace="default"),
        spec=client.V1DeploymentSpec(
            replicas=6,
            selector=client.V1LabelSelector(match_labels={"app": "api-gateway"}),
            template=client.V1PodTemplateSpec(
                metadata=client.V1ObjectMeta(labels={"app": "api-gateway"}),
                spec=client.V1PodSpec(
                    containers=[client.V1Container(name="api", image="api:1.0")]
                ),
            ),
        ),
        status=client.V1DeploymentStatus(
            replicas=6,
            ready_replicas=6,
        ),
    )

    api_client = client.ApiClient()
    payload = {
        "nodes": api_client.sanitize_for_serialization(
            client.V1NodeList(items=[node])
        ),
        "deployments": api_client.sanitize_for_serialization(
            client.V1DeploymentList(items=[deployment])
        ),
    }

    out_path = Path(__file__).parent / "raw_k8s_response.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Saved Kubernetes API response to {out_path}")


if __name__ == "__main__":
    probe_k8s_offline()
