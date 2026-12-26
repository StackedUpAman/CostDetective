import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

PAIRS = [
    (
        "related",
        "EC2 daily spend jumped after load test because autoscaling max_nodes stayed at 8",
        "Root cause: max_nodes raised from 5 to 8 for a load test and never reverted, leaving 3 idle m6i.large nodes.",
    ),
    (
        "related",
        "NAT Gateway data transfer cost surged due to pods stuck in ImagePullBackOff",
        "worker-processor has 10 pods in ImagePullBackOff pulling a 1.8 GB image over public NAT without a VPC endpoint.",
    ),
    (
        "related",
        "S3 storage cost increasing linearly every day after lifecycle rule deletion",
        "3-day expiration lifecycle_rule was removed from the debug logs bucket while DEBUG logging stayed enabled.",
    ),
    (
        "unrelated",
        "EC2 daily spend jumped after load test because autoscaling max_nodes stayed at 8",
        "S3 storage climbed linearly after the 3-day expiration lifecycle rule was deleted from the debug bucket.",
    ),
    (
        "unrelated",
        "NAT Gateway data transfer cost surged due to pods stuck in ImagePullBackOff",
        "Scheduled v2.0 product launch traffic surge caused legitimate autoscaling across EC2 and RDS.",
    ),
]


def main() -> None:
    model = SentenceTransformer(MODEL_NAME)

    queries = [q for _, q, _ in PAIRS]
    snippets = [s for _, _, s in PAIRS]

    # Normalize embeddings so cosine similarity is just the dot product.
    query_vecs = model.encode(queries, normalize_embeddings=True)
    snippet_vecs = model.encode(snippets, normalize_embeddings=True)
    scores = np.sum(query_vecs * snippet_vecs, axis=1)

    results = sorted(
        zip(scores, PAIRS),
        key=lambda item: item[0],
        reverse=True,
    )

    print(f"Model: {MODEL_NAME}\n")
    for score, (label, query, snippet) in results:
        print(f"[{label.upper():9s}] score={score:.4f}")
        print(f"  query:   {query}")
        print(f"  snippet: {snippet}\n")

    related_scores = [s for s, (label, _, _) in results if label == "related"]
    unrelated_scores = [s for s, (label, _, _) in results if label == "unrelated"]
    if min(related_scores) > max(unrelated_scores):
        print("PASS: All related pairs ranked higher than unrelated pairs.")
    else:
        print("WARN: Some unrelated pair scored >= a related pair.")


if __name__ == "__main__":
    main()
