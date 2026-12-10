import json
import csv

with open("data/turnkey/corpus_project_a_trinity.json") as f:
    corpus = {d["doc_id"]: d for d in json.load(f)}

with open("data/queries.tsv") as f:
    queries = {
        q["query_id"]: q["query_text"]
        for q in csv.DictReader(f, delimiter="\t")
    }

with open("data/annotation_worksheet.tsv") as f:
    pairs = list(csv.DictReader(f, delimiter="\t"))

for pair in pairs:
    print("\n" + "=" * 60)
    print("Pair:", pair["pair_id"])
    print("Question:", queries[pair["query_id"]])
    print("\nDocument:", corpus[pair["doc_id"]]["title"])
    print(corpus[pair["doc_id"]]["text"])
    print("\n3 = Definitive")
    print("2 = Substantial")
    print("1 = Marginal")
    print("0 = Irrelevant")

    while True:
        grade = input("Enter relevance grade: ")
        if grade in ["0", "1", "2", "3"]:
            break

    pair["relevance_grade"] = grade

with open("data/annotator_a.tsv", "w") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["pair_id", "query_id", "doc_id",
                    "relevance_grade"],
        delimiter="\t"
    )
    writer.writeheader()
    writer.writerows(pairs)

print("\nAnnotation completed!")