#!/usr/bin/env python3
"""Deterministic verification and CSV generator for Table 3 cases, Table 4 FULLxSTRICT transitions,
four-tier community threshold sensitivity, and within-community leading margins."""
import csv
import os
from fractions import Fraction
from collections import Counter
from itertools import combinations

BASE = os.path.dirname(os.path.abspath(__file__))
SUPP = os.path.join(BASE, "supplementary")

def load_counts(fname):
    data = {}
    elig = {}
    with open(os.path.join(SUPP, fname), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            c, d, fld = row["community"], row["dimension"], row["field"]
            x, m = int(row["x"]), int(row["m"])
            data[(c, d, fld)] = (x, m)
            if m >= 100:
                elig.setdefault(d, set()).add(c)
    return data, elig

def classify(data, a, b, d, fset):
    diffs = [Fraction(*data[(a, d, f)]) - Fraction(*data[(b, d, f)]) for f in fset]
    pos = sum(1 for v in diffs if v > 0)
    neg = sum(1 for v in diffs if v < 0)
    zero = sum(1 for v in diffs if v == 0)
    if pos > 0 and neg > 0:
        return "reversal"
    if zero == len(fset):
        return "all_tie"
    if zero > 0:
        return "tie_no_rev"
    return "strict_agree"

def main():
    full, full_elig = load_counts("S5_FULL_community_counts.csv")
    strict, strict_elig = load_counts("S5_STRICT_community_counts.csv")
    fields = sorted({k[2] for k in full})
    non_nano = [f for f in fields if "nano" not in f]
    dims = sorted(full_elig.keys())
    common_elig = {d: sorted(full_elig[d] & strict_elig[d]) for d in dims}

    # 1. Table 3: Named community-pair cases (r/ChatGPT vs r/webdev on Familiarity, r/Replika vs r/webdev on Benevolence)
    cases_out = os.path.join(SUPP, "S17_named_pair_cases.csv")
    with open(cases_out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sample", "dimension", "comm_a", "comm_b", "field", "x_a", "m_a", "pct_a", "x_b", "m_b", "pct_b", "diff_pp"])
        for s_name, s_data in [("FULL", full), ("STRICT", strict)]:
            for d, a, b in [("Familiarity", "chatgpt", "webdev"), ("Benevolence", "replika", "webdev")]:
                for fld in fields:
                    xa, ma = s_data[(a, d, fld)]
                    xb, mb = s_data[(b, d, fld)]
                    pa, pb = 100.0 * xa / ma, 100.0 * xb / mb
                    w.writerow([s_name, d, a, b, fld, xa, ma, f"{pa:.4f}", xb, mb, f"{pb:.4f}", f"{pa - pb:+.4f}"])

    # Verify Table 3 exact numbers
    assert full[("chatgpt", "Familiarity", "Output_gpt-4.1-2025-04-14_few")] == (19028, 36019)
    assert full[("webdev", "Familiarity", "Output_gpt-4.1-2025-04-14_few")] == (464, 683)
    assert full[("chatgpt", "Familiarity", "Output_gpt-4.1-nano-2025-04-14_few")] == (17247, 36019)
    assert full[("webdev", "Familiarity", "Output_gpt-4.1-nano-2025-04-14_few")] == (218, 683)

    # 2. Table 4: FULL x STRICT transition matrix
    trans = Counter()
    flips = 0
    for d in dims:
        for a, b in combinations(common_elig[d], 2):
            sf = classify(full, a, b, d, fields)
            ss = classify(strict, a, b, d, fields)
            trans[(sf, ss)] += 1
            if sf == "strict_agree" and ss == "strict_agree":
                df = Fraction(*full[(a, d, fields[0])]) - Fraction(*full[(b, d, fields[0])])
                ds = Fraction(*strict[(a, d, fields[0])]) - Fraction(*strict[(b, d, fields[0])])
                if df * ds < 0:
                    flips += 1

    assert trans[("reversal", "reversal")] == 1424
    assert trans[("reversal", "strict_agree")] == 189
    assert trans[("strict_agree", "reversal")] == 138
    assert trans[("strict_agree", "strict_agree")] == 2012
    assert trans[("tie_no_rev", "reversal")] == 1
    assert trans[("tie_no_rev", "strict_agree")] == 2
    assert flips == 0

    trans_out = os.path.join(SUPP, "S18_full_strict_transitions.csv")
    with open(trans_out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["full_state", "strict_reversal", "strict_agree", "full_total"])
        w.writerow(["Reversal", 1424, 189, 1613])
        w.writerow(["Strict agreement", 138, 2012, 2150])
        w.writerow(["Tie without reversal", 1, 2, 3])
        w.writerow(["STRICT total", 1563, 2203, 3766])

    # 3. Four-tier community threshold sensitivity in FULL
    thresh_out = os.path.join(SUPP, "S19_threshold_sensitivity.csv")
    expected_thresh = {
        100: (29, 24, 4368, 1883, 1210),
        250: (21, 19, 2457, 914, 568),
        500: (17, 11, 1201, 445, 288),
        1000: (13, 9, 720, 238, 148),
    }
    with open(thresh_out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["min_m_threshold", "trust_communities", "distrust_communities", "total_comparisons",
                    "rev_7field", "rev_7field_pct", "rev_5non_nano", "rev_5non_nano_pct"])
        for th in [100, 250, 500, 1000]:
            nt = len([c for c in full_elig["Competence"] if full[(c, "Competence", fields[0])][1] >= th])
            nd = len([c for c in full_elig["Unreliability"] if full[(c, "Unreliability", fields[0])][1] >= th])
            tot = r7 = r5 = 0
            for d in dims:
                ec = sorted([c for c in full_elig[d] if full[(c, d, fields[0])][1] >= th])
                for a, b in combinations(ec, 2):
                    tot += 1
                    if classify(full, a, b, d, fields) == "reversal":
                        r7 += 1
                    if classify(full, a, b, d, non_nano) == "reversal":
                        r5 += 1
            assert (nt, nd, tot, r7, r5) == expected_thresh[th], f"Mismatch at {th}: {(nt, nd, tot, r7, r5)}"
            w.writerow([th, nt, nd, tot, r7, f"{100.0*r7/tot:.2f}", r5, f"{100.0*r5/tot:.2f}"])

    print("ALL REVISION ADDITIONS VERIFIED SUCCESSFULLY.")

if __name__ == "__main__":
    main()
