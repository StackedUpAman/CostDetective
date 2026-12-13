import json
from kubernetes import client

node = client.V1Node(
    metadata=client.V1ObjectMeta(name="node-1"),
    status=client.V1NodeStatus(
        capacity={"cpu": "4", "memory": "16Gi"},
        conditions=[client.V1NodeCondition(type="Ready", status="True")],
    ),
)

deploy = client.V1Deployment(
    metadata=client.V1ObjectMeta(name="web"),
    spec=client.V1DeploymentSpec(
        replicas=3,
        selector=client.V1LabelSelector(),
        template=client.V1PodTemplateSpec(),
    ),
    status=client.V1DeploymentStatus(replicas=3, ready_replicas=2),
)

api = client.ApiClient()
out = {
    "node": api.sanitize_for_serialization(node),
    "deployment": api.sanitize_for_serialization(deploy),
}

with open("experiments/raw_k8s_response.json", "w") as f:
    json.dump(out, f, indent=2)