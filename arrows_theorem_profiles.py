import itertools
import sys
from pathlib import Path

import matplotlib
if "--no-show" in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path.cwd()
OUTCOMES = "ABC"
RANKINGS = list(itertools.permutations(OUTCOMES))  # best first
N_VOTERS = 3
PROFILES = list(itertools.product(RANKINGS, repeat=N_VOTERS))


def prefers(rank, i, j):
    return rank.index(i) < rank.index(j)


def borda_scores(p):
    s = dict.fromkeys(OUTCOMES, 0)
    for r in p:
        for pos, c in enumerate(r):
            s[c] += len(OUTCOMES) - 1 - pos
    return s


def dictator(p):
    return p[0]


def borda(p):
    s = borda_scores(p)
    return tuple(sorted(OUTCOMES, key=lambda c: (-s[c], c)))


def plurality(p):
    #breaks first-place ties by Borda score
    firsts, s = [r[0] for r in p], borda_scores(p)
    return tuple(sorted(OUTCOMES, key=lambda c: (-firsts.count(c), -s[c], c)))


def majority(p):
    wins = dict.fromkeys(OUTCOMES, 0)
    for i, j in itertools.combinations(OUTCOMES, 2):
        wins[i if 2 * sum(prefers(r, i, j) for r in p) > len(p) else j] += 1
    if sorted(wins.values()) != [0, 1, 2]:
        return None  # Condorcet cycle
    return tuple(sorted(OUTCOMES, key=lambda c: -wins[c]))


RULES = {
    "Dictator (voter 1)": dictator,
    "Plurality": plurality,
    "Borda": borda,
    "Pairwise majority": majority,
}


def verdict(rule, p, i, j):
    out = rule(p)
    if out is None:  #fall back to pairwise majority verdict
        return 2 * sum(prefers(r, i, j) for r in p) > len(p)
    return prefers(out, i, j)


def unanimity_rate(rule):
    checks = [
        verdict(rule, p, i, j)
        for p in PROFILES
        for i, j in itertools.permutations(OUTCOMES, 2)
        if all(prefers(r, i, j) for r in p)
    ]
    return np.mean(checks)


def ia_violation_rate(rule):
    bad = groups = 0
    for i, j in itertools.combinations(OUTCOMES, 2):
        seen = {}
        for p in PROFILES:
            key = tuple(prefers(r, i, j) for r in p)  # voters' views of i vs j
            seen.setdefault(key, set()).add(verdict(rule, p, i, j))
        groups += len(seen)
        bad += sum(len(v) > 1 for v in seen.values())
    return bad / groups


def has_dictator(rule):
    return any(all(rule(p) == p[v] for p in PROFILES) for v in range(N_VOTERS))


def profile_table():
    return {
        name: [
            unanimity_rate(f),
            1 - ia_violation_rate(f),
            np.mean([f(p) is not None for p in PROFILES]),
            0.0 if has_dictator(f) else 1.0,
        ]
        for name, f in RULES.items()
    }


def plot_profiles(table):
    cols = ["Unanimity\nkept", "Independence\nkept", "Transitivity\nkept", "No\ndictator"]
    data = np.array(list(table.values()))
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.imshow(data, cmap="RdYlGn", vmin=0, vmax=1)
    ax.set_xticks(range(4))
    ax.set_xticklabels(cols)
    ax.set_yticks(range(len(table)))
    ax.set_yticklabels(list(table))
    for (r, c), v in np.ndenumerate(data):
        ax.text(c, r, f"{v:.0%}", ha="center", va="center", fontsize=12)
    ax.set_title("Arrow's conditions")
    fig.tight_layout()
    fig.savefig(OUT / "arrow_profiles.png", dpi=160)


if __name__ == "__main__":
    table = profile_table()
    print(f"{'rule':20s} unan.  indep.  ranking  no dict.")
    for name, row in table.items():
        print(f"{name:20s}" + "".join(f"{v:8.0%}" for v in row))
    plot_profiles(table)
    if "--no-show" not in sys.argv:
        plt.show()