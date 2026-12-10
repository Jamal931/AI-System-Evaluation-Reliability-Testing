import csv

with open("data/annotator_a.tsv") as f:
    a = list(csv.DictReader(f, delimiter="\t"))

with open("data/annotator_b.tsv") as f:
    b = list(csv.DictReader(f, delimiter="\t"))

with open("data/qrels.tsv") as f:
    qrels = list(csv.DictReader(f, delimiter="\t"))

final_grades = {}

assert len(a) == len(b)

for x, y in zip(a, b):
    for key in ["pair_id", "query_id", "doc_id"]:
        assert x[key] == y[key]

    key = (x["query_id"], x["doc_id"])

    final_grades[key] = min(
        int(x["relevance_grade"]),
        int(y["relevance_grade"])
    )

for row in qrels:
    key = (row["query_id"], row["doc_id"])

    if key in final_grades:
        row["relevance_grade"] = final_grades[key]

with open("data/qrels.tsv", "w") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["query_id", "doc_id", "relevance_grade"],
        delimiter="\t"
    )
    writer.writeheader()
    writer.writerows(qrels)

print("Adjudication completed using min(A, B)")
print("Adjudicated pairs:", len(final_grades))
print("Total judgments:", len(qrels))