# Dijkstra vs. Bellman-Ford

Dijkstra and Bellman-Ford both find shortest paths from one source.

Dijkstra's algorithm is the better choice because it handles negative weights just fine, as long as there are no negative cycles. It picks the closest unvisited vertex and updates its neighbors, so negative edges are not a problem.

Bellman-Ford is slower. It loops over all the edges many times. It is O(V^2) in the worst case. Dijkstra with a min-heap is O(V log V) so it is always faster and you should basically always use it.

In conclusion Dijkstra is just a faster Bellman-Ford that works for everything.
