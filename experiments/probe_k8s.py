import json
from pathlib import Path
from kubernetes import client


def probe_kubernetes_models() -> None:
    api_client = client.ApiClient()

    sample_node = client.V1Node(
        metadata=client.V1ObjectMeta(name="ip-10-0-1-42.ec2.internal"),
        status=client.V1NodeStatus(
            capacity={"cpu": "4", "memory": "16Gi"},
            conditions=[client.V1NodeCondition(type="Ready", status="True")],
        ),
    )

    sample_deployment = client.V1Deployment(
        metadata=client.V1ObjectMeta(name="api-gateway", namespace="prod"),
        spec=client.V1DeploymentSpec(
            replicas=3,
            selector=client.V1LabelSelector(match_labels={"app": "api-gateway"}),
            template=client.V1PodTemplateSpec(
                metadata=client.V1ObjectMeta(labels={"app": "api-gateway"}),
                spec=client.V1PodSpec(
                    containers=[client.V1Container(name="gateway", image="nginx:alpine")]
                ),
            ),
        ),
        status=client.V1DeploymentStatus(replicas=3, ready_replicas=3),
    )

    payload = {
        "node": api_client.sanitize_for_serialization(sample_node),
        "deployment": api_client.sanitize_for_serialization(sample_deployment),
    }

    out_path = Path("experiments/raw_k8s_response.json")
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved Kubernetes API schema to {out_path}")


if __name__ == "__main__":
    probe_kubernetes_models()