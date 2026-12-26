import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag.search import search_incidents

TESTS = [
    ("EC2 bill up about 150% for five days and node count went from 5 to 8", "SCN-01"),
    ("extra idle nodes still running after a load test", "SCN-01"),
    ("EC2 cost jumped to around $460 a day with an idle GPU node", "SCN-02"),
    ("g5.2xlarge node with zero pods scheduled", "SCN-02"),
    ("NAT Gateway cost surged and pods stuck in ImagePullBackOff", "SCN-03"),
    ("huge data transfer through NAT after deploying a bad image tag", "SCN-03"),
    ("S3 cost increasing steadily every day with debug logs piling up", "SCN-04"),
    ("bucket lifecycle expiration rule removed and LOG_LEVEL is DEBUG", "SCN-04"),
    ("EC2 and RDS costs both rose 85% during a product launch", "SCN-05"),
    ("cost spiked but pods scaled with requests per second and no errors", "SCN-05"),
]


def main() -> None:
    hits = 0
    for query, expected in TESTS:
        results = search_incidents(query, k=3)
        top_ids = [r["doc_id"] for r in results]
        passed = expected in top_ids
        hits += passed
        print(f"\nQuery: {query}")
        print(f"Expected: {expected}  ->  {'PASS' if passed else 'FAIL'}")
        for r in results:
            snippet = r["snippet"][:70].replace("\n", " ")
            print(f"  {r['doc_id']}  {r['score']:.3f}  {snippet}")

    rate = hits / len(TESTS)
    print(f"\nTop-3 hit rate: {hits}/{len(TESTS)} = {rate:.0%}")
    print("PASS (target 70%+)" if rate >= 0.7 else "BELOW TARGET (need 70%+)")


if __name__ == "__main__":
    main()