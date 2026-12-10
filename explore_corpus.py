import json

with open("data/turnkey/corpus_project_a_trinity.json", "r") as f:
    corpus = json.load(f)

print("Total documents:", len(corpus))

print(corpus[0])

for doc in corpus:
    print(doc["doc_id"], "-", doc["title"])