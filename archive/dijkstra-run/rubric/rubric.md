# Algorithms Rubric: Dijkstra vs. Bellman-Ford (10 points)

**Question:** Compare Dijkstra's algorithm and the Bellman-Ford algorithm for single-source shortest paths.

## 1. Edge Weight Constraints (4 pts)
- 4: States that Dijkstra requires non-negative edge weights and explains why (greedy finalization breaks with negative edges); states Bellman-Ford handles negative weights and detects negative cycles.
- 3: Correct on both algorithms but the explanation of why is thin.
- 2: Correct on only one algorithm, or no reasoning.
- 1: Vague or partly incorrect.
- 0: Incorrect (e.g. claims Dijkstra handles negative weights) or missing.

## 2. Time Complexity with min-heap (4 pts)
- 4: Dijkstra with binary min-heap is O((V + E) log V); Bellman-Ford is O(V * E); explains the difference.
- 3: Both complexities correct, little explanation.
- 2: One complexity correct.
- 1: Mentions complexity but with errors.
- 0: Missing or wrong.

## 3. Clarity & Structure (2 pts)
- 2: Well organized, precise terminology, clear comparison.
- 1: Understandable but disorganized or imprecise.
- 0: Unclear or incoherent.

## Integrity and escalation
- Empty file, suspected plagiarism, or total < 5/10 requires human review.

## Output
Grade file must end with `TOTAL: X/10`.
