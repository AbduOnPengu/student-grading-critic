# Grade: student_02

## Scores
- Edge Weight Constraints: 0/4 - The submission states "Dijkstra's algorithm is the better choice because it handles negative weights just fine, as long as there are no negative cycles," which is the incorrect claim the rubric names for 0 points; it also never says Bellman-Ford detects negative cycles.
- Time Complexity (min-heap): 1/4 - "Bellman-Ford ... is O(V^2) in the worst case" is wrong (correct is O(V * E)), and "Dijkstra with a min-heap is O(V log V)" omits E, so it is not O((V + E) log V); both complexities carry errors and no difference is explained.
- Clarity & Structure: 1/2 - The text is short and split into paragraphs, but it is imprecise, and the conclusion "Dijkstra is just a faster Bellman-Ford that works for everything" is a misleading generalization.

## Feedback
Your answer organizes the comparison into a few paragraphs, which is a reasonable start. The main problem is the central claim that Dijkstra handles negative weights; it does not, because its greedy finalization of vertices fails when a later negative edge could shorten a settled distance. Review the correct Bellman-Ford complexity O(V * E) and the Dijkstra complexity O((V + E) log V) with a binary min-heap, and explain why each algorithm's behavior differs.

## Flags
low score

TOTAL: 2/10
