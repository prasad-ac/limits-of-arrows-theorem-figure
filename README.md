# limits-of-arrows-theorem-figure
LessWrong Post: https://www.lesswrong.com/posts/9messqm4jkuaYbB2C/limits-of-arrow-s-theorem-in-multi-agent-systems

Personal Website Mirror: https://prasad.ac/limits-of-arrows-theorem-in-multi-agent-systems

arrows_theorem_profiles.py generates "arrow_profiles.png" which evaluates four ordinal ranking rules against axioms from Arrow's Theorem

## Notes
1. Unanimity = Weak Pareto Unanimity, which is still sufficiently strong enough for a proof of Arrow's Theorem
2. To preserve Unanimity across all preference profiles within Plurality, I broke 1st place ties using Borda scores, then using fixed alphabetical order as a fallback.
3. For profiles that result in a Condorcet cycle, `majority(p)` returns `None`, thus violating transitivity. To ensure that IIA and Unanimity remain well-defined, `verdict()` directly compares $i$ and $j$ to decide majority winner.
