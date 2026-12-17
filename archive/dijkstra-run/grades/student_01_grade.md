# Grade: student_01

## Scores
- Edge Weight Constraints: 4/4 - States that Dijkstra requires non-negative weights and explains why ("A negative edge could later produce a shorter path to an already finalized vertex, so the invariant breaks"), and that Bellman-Ford handles negative weights and detects negative-weight cycles ("A further pass over the edges detects negative-weight cycles reachable from the source").
- Time Complexity (min-heap): 3/4 - Dijkstra with a binary min-heap is stated as O((V + E) log V) with a per-operation reason ("each vertex is extracted once and each edge may cause a decrease-key or insertion costing O(log V)"), and Bellman-Ford as O(V * E) from "V-1 passes over all E edges"; both are correct, but the difference between the two is not explicitly contrasted beyond the summary table, so it falls short of the full 4-point explanation.
- Clarity & Structure: 2/2 - Clearly sectioned by criterion (edge weights, time complexity, summary), uses precise terminology (greedy finalization, decrease-key, negative-weight cycles), and closes with a side-by-side comparison table.

## Feedback
Your explanation of why Dijkstra fails with negative edges is precise and your complexity bounds are correct for both algorithms. To reach full marks on complexity, state explicitly why Dijkstra's per-edge work (log V heap operations, each vertex finalized once) is cheaper overall than Bellman-Ford's repeated full passes over all edges. The comparison table and section layout make the answer easy to follow.

## Flags
none

TOTAL: 9/10
