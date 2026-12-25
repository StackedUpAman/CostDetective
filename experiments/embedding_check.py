from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

pairs = [
    ("EC2 cost jumped after raising max_nodes", "Autoscaling cap raised from 5 to 8 nodes and never reverted", "related"),
    ("pods stuck in ImagePullBackOff and NAT bill is high", "Bad image tag caused repeated pulls over the public NAT Gateway", "related"),
    ("S3 cost growing linearly every day", "Lifecycle rule removed so debug logs are never deleted", "related"),
    ("idle GPU node with no pods", "Forgotten g5.2xlarge node group from an ML benchmark", "related"),
    ("EC2 cost jumped after raising max_nodes", "Lifecycle rule removed so debug logs are never deleted", "unrelated"),
]

for query, snippet, label in pairs:
    q, s = model.encode([query, snippet])
    score = util.cos_sim(q, s).item()
    print(f"{label:9} {score:.3f}  {query[:40]} <-> {snippet[:40]}")