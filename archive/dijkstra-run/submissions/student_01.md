# Dijkstra vs. Bellman-Ford

Both algorithms solve the single-source shortest path problem on weighted graphs, but they make different assumptions and trade-offs.

## Edge weight constraints
Dijkstra's algorithm requires all edge weights to be non-negative. It is greedy: once a vertex is extracted with the smallest tentative distance, that distance is final. A negative edge could later produce a shorter path to an already finalized vertex, so the invariant breaks and the result can be wrong.

Bellman-Ford makes no such assumption. It relaxes every edge V-1 times, so it handles negative edge weights correctly. A further pass over the edges detects negative-weight cycles reachable from the source, in which case shortest paths are undefined.

## Time complexity
With a binary min-heap (priority queue), Dijkstra runs in O((V + E) log V), since each vertex is extracted once and each edge may cause a decrease-key or insertion costing O(log V).

Bellman-Ford runs in O(V * E) because it performs V-1 passes over all E edges.

## Summary
| | Dijkstra | Bellman-Ford |
|---|---|---|
| Negative weights | No | Yes |
| Negative cycle detection | No | Yes |
| Time (min-heap) | O((V+E) log V) | O(V*E) |

Use Dijkstra when weights are non-negative for speed; use Bellman-Ford when negative weights may exist.
