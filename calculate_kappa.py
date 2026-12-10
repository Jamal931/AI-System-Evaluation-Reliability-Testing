import csv
from collections import Counter

with open("data/dual_annotations.tsv") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))

a = [int(r["judge_a"]) for r in rows]
b = [int(r["judge_b"]) for r in rows]

n = len(a)

# Observed agreement
po = sum(x == y for x, y in zip(a, b)) / n

# Expected chance agreement
count_a = Counter(a)
count_b = Counter(b)

pe = sum(
    (count_a[i] / n) * (count_b[i] / n)
    for i in range(4)
)

# Cohen's Kappa
kappa = (po - pe) / (1 - pe)

# Linear-weighted Kappa
observed_disagreement = sum(
    abs(x - y) / 3
    for x, y in zip(a, b)
) / n

expected_disagreement = sum(
    (abs(i - j) / 3)
    * (count_a[i] / n)
    * (count_b[j] / n)
    for i in range(4)
    for j in range(4)
)

weighted_kappa = 1 - (
    observed_disagreement / expected_disagreement
)

print(f"Total pairs: {n}")
print(f"Observed agreement: {po:.4f}")
print(f"Chance agreement: {pe:.4f}")
print(f"Cohen's Kappa: {kappa:.4f}")
print(f"Linear-weighted Kappa: {weighted_kappa:.4f}")
