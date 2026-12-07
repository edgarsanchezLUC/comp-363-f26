"""Week 11 SOLUTION: Ford-Fulkerson, maximum flow and minimum cut.

A flow network is a directed acyclic graph stored as an adjacency matrix:
graph[u][v] is the CAPACITY of the edge from u to v, and 0 means there is no
edge. One vertex is the source (no incoming edges) and one is the target (no
outgoing edges). The method, as in class on 11/4 and 11/6:

    1. make a working copy of the matrix, the RESIDUAL graph;
    2. while the residual graph has a path from source to target
       (an AUGMENTING PATH):
           find the weakest edge on the path,
           SATURATE the path: subtract that flow from every forward edge
           and add it to every back edge;
           an edge whose capacity drops to 0 is gone;
    3. the vertices still reachable from the source are the set S, everything
       else is T. The edges of the ORIGINAL graph that go from S to T are the
       minimum cut, and their capacities add up to the maximum flow.

Read everything above the line "YOUR CODE STARTS HERE" before you write
anything. The functions below the line are yours. Every function that
returns a value has exactly one return.
"""

# Vertex names for the class example, so printed answers are readable.
NAMES = ["S", "A", "B", "C", "D", "E", "F", "T"]

# The class-style example: 8 vertices, source S = 0, target T = 7.
# Row u, column v holds the capacity of the edge u -> v (0 = no edge).
CLASS_GRAPH = [
    # S   A   B   C   D   E   F   T
    [0, 40, 0, 0, 40, 0, 0, 0],  # S -> A (40), S -> D (40)
    [0, 0, 5, 0, 0, 5, 0, 0],  # A -> B (5), A -> E (5)
    [0, 0, 0, 5, 0, 0, 0, 0],  # B -> C (5)
    [0, 0, 0, 0, 0, 0, 0, 15],  # C -> T (15)
    [0, 0, 0, 0, 0, 10, 0, 0],  # D -> E (10)
    [0, 0, 0, 10, 0, 0, 5, 0],  # E -> C (10), E -> F (5)
    [0, 0, 0, 0, 0, 0, 0, 15],  # F -> T (15)
    [0, 0, 0, 0, 0, 0, 0, 0],  # T has no outgoing edges
]

# A tiny second example: two disjoint routes from 0 to 3.
DIAMOND = [
    [0, 3, 2, 0],  # 0 -> 1 (3), 0 -> 2 (2)
    [0, 0, 0, 2],  # 1 -> 3 (2)
    [0, 0, 0, 3],  # 2 -> 3 (3)
    [0, 0, 0, 0],
]

# =====================================================================
# YOUR CODE STARTS HERE
# =====================================================================
# =====================================================================
# Part A: the building blocks, then ford_fulkerson itself.
# Part B: is_acyclic and your own tests for it.
# =====================================================================


def deep_copy(matrix: list[list[int]]) -> list[list[int]]:
    """Return a new matrix with the same numbers as matrix, sharing no memory.

    Write it by hand: allocate an n x n matrix of zeros, then copy element by
    element with two nested loops. Do not use the copy module here. (In
    production code you would, and the 11/6 class explains why a plain
    `residual = graph` is not a copy at all.)
    """
    n = len(matrix)  # the matrix is n x n
    copy = []
    for i in range(n):
        copy.append([0] * n)  # a NEW row each time, not n references to one row
    for i in range(n):  # every row ...
        for j in range(n):  # ... and every column
            copy[i][j] = matrix[i][j]  # integers copy by value
    return copy


def search_from(residual, current, target, path_so_far, visited):
    """The recursive search behind find_augmenting_path.

    Same idea as the docstring of find_augmenting_path, with one addition:
    visited is ONE set shared by every call of a single search. A vertex goes
    into it the first time the search reaches it, and stays there. If the
    search reached a vertex once and came back empty-handed, that vertex is a
    dead end for the rest of this search, whatever route leads to it, so we
    never try it again. That is what the slow version forgets (see the
    warning in find_augmenting_path). Each vertex is now expanded at most once
    per search, so one search costs O(V^2) on an adjacency matrix.
    """
    visited.add(current)
    path = path_so_far + [current]  # a new list: path_so_far stays unchanged
    result = None  # pessimistic: assume there is no path from here
    if current == target:  # base case: we have arrived
        result = path
    else:
        for v in range(len(residual)):  # try every neighbor in turn
            usable = residual[current][v] > 0 and v not in visited
            if result is None and usable:  # stop trying once we have a path
                result = search_from(residual, v, target, path, visited)
    return result


def find_augmenting_path(residual, current, target, path_so_far):
    """Return a list of vertices from current to target, or None if no path.

    path_so_far holds the vertices already on the path, not including current.
    Recursion, as on 11/4: if there is a path from current to the target, then
    one of current's neighbors has a path to the target. A neighbor is a vertex
    v with residual[current][v] > 0.

    Never put a vertex on the path twice. Back edges make u -> v and v -> u
    both exist in the residual graph, so without this rule your recursion can
    bounce between two vertices forever.

    Warning: on a graph with over 100 vertices this search can become very
    slow (minutes, not seconds), even though it is correct. The cause: a
    vertex can be reached by many different routes, and if the search only
    remembers the vertices on its CURRENT path, every time it reaches a dead
    end it forgets what it learned and tries the same dead ends again by the
    next route. The number of routes grows exponentially with the size of the
    graph. Small graphs hide the problem; the large test graph does not.

    SOLUTION NOTE: the fix is to remember every vertex this search has ever
    reached, not only the ones on the current path. The signature stays the
    same (the given tests call it), so the work moves to search_from, which
    carries the shared visited set. Vertices already on path_so_far start out
    visited, which also keeps the "never twice on the path" rule.
    """
    visited = set(path_so_far)  # one set for the whole search
    result = search_from(residual, current, target, path_so_far, visited)
    return result


def bottleneck(residual, path):
    """Return the smallest capacity among the edges along path.

    path is a list of vertices, for example [0, 1, 5, 6, 7], so its edges are
    (0,1), (1,5), (5,6), (6,7). Use the 'assume the first is smallest, then
    revise' scan from COMP 170. Do not use min().
    """
    weakest = residual[path[0]][path[1]]  # assume the first edge is weakest
    for i in range(1, len(path) - 1):  # then challenge it with the others
        capacity = residual[path[i]][path[i + 1]]
        if capacity < weakest:
            weakest = capacity
    return weakest


def saturate(residual, path, flow):
    """Send flow along path, changing residual in place.

    For every edge (u, v) on the path: residual[u][v] goes DOWN by flow and the
    back edge residual[v][u] goes UP by flow. An edge whose capacity reaches 0
    is, by convention, no edge, so there is nothing more to do to 'remove' it.
    Returns nothing.
    """
    for i in range(len(path) - 1):  # one pass per edge on the path
        u = path[i]
        v = path[i + 1]
        residual[u][v] -= flow  # less room going forward
        residual[v][u] += flow  # flow we could take back


def reachable(residual, source):
    """Return the set of vertices reachable from source in residual.

    Follow only edges with capacity > 0. Any traversal will do; the 11/4
    class suggests depth-first. A set (not a list) means each vertex counts
    once.
    """
    seen = {source}  # the source reaches itself
    to_visit = [source]  # a stack of vertices whose neighbors we have not tried
    while len(to_visit) > 0:
        u = to_visit.pop()
        for v in range(len(residual)):
            if residual[u][v] > 0 and v not in seen:
                seen.add(v)
                to_visit.append(v)
    return seen


def cut_edges(graph, reachable_set):
    """Return the list of edges (u, v) of the ORIGINAL graph that cross the cut.

    S is reachable_set; T is every other vertex. An edge crosses the cut when
    u is in S, v is not, and graph[u][v] > 0. For every u in S, consider every
    v in T (the 11/6 class). Edges from T back into S are not part of the cut.
    """
    crossing = []  # pessimistic: no edge crosses
    for u in reachable_set:
        for v in range(len(graph)):
            if v not in reachable_set and graph[u][v] > 0:
                crossing.append((u, v))
    return crossing


def ford_fulkerson(graph, source, target):
    """Return (max_flow, cut) for graph.

    max_flow is the sum of the bottlenecks of the augmenting paths you
    saturate. cut is the list of edges (u, v) of the minimum cut, from
    cut_edges. graph itself must come back unchanged: all the work happens on
    a deep copy.

    Raise ValueError if the graph is not acyclic (Part B gives you is_acyclic
    for exactly this).
    """
    if not is_acyclic(graph):
        raise ValueError("the graph has a cycle")
    residual = deep_copy(graph)  # work on a copy; the input is the map
    max_flow = 0  # nothing has been sent yet
    path = find_augmenting_path(residual, source, target, [])
    while path is not None:  # as long as the target can be reached
        flow = bottleneck(residual, path)
        saturate(residual, path, flow)
        max_flow += flow
        path = find_augmenting_path(residual, source, target, [])
    cut = cut_edges(graph, reachable(residual, source))
    return (max_flow, cut)


# --------------------------- Part B ----------------------------------


def is_acyclic(graph):
    """Return True if the directed graph has no cycle, False if it has one.

    A reciprocal pair (u -> v and v -> u) is a cycle, and so is 0 -> 2 -> 4 ->
    1 -> 0. You cannot see long cycles by eye in a graph of 500 vertices.
    One way, from 10/30: Kahn's algorithm. Copy the graph; repeatedly remove a
    vertex whose in-degree is 0 (column sum of the matrix); if you remove every
    vertex, there was no cycle; if you get stuck with vertices left over, each
    with an incoming edge, there is one. Any correct method is welcome.

    SOLUTION NOTE: instead of copying the graph and deleting edges, keep one
    number per vertex, its in-degree, computed once from the column counts.
    "Removing" a vertex u then means: for every edge u -> v, lower v's
    in-degree by one; when it reaches 0, v is ready to be removed too. The
    graph itself is never touched. O(V^2) on an adjacency matrix.
    """
    n = len(graph)
    in_degree = [0] * n
    for u in range(n):  # column counts: how many edges enter each v
        for v in range(n):
            if graph[u][v] > 0:
                in_degree[v] += 1
    ready = []  # vertices with no incoming edge left
    for v in range(n):
        if in_degree[v] == 0:
            ready.append(v)
    removed = 0
    while len(ready) > 0:
        u = ready.pop()
        removed += 1
        for v in range(n):  # u is gone, so are its outgoing edges
            if graph[u][v] > 0:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    ready.append(v)
    # Stuck with vertices left over: every one of them still has an incoming
    # edge from another left-over vertex, and that can only happen on a cycle.
    acyclic = removed == n
    return acyclic


def matrix_from_edges(n, edges):
    """Return an n x n adjacency matrix with capacity 1 on every listed edge.

    A helper for test_is_acyclic, so each test graph reads as a list of edges.
    """
    matrix = []
    for i in range(n):
        matrix.append([0] * n)
    for u, v in edges:
        matrix[u][v] = 1
    return matrix


def test_is_acyclic() -> None:
    """YOUR TESTS for Part B.

    Write asserts that check is_acyclic on graphs you build yourself:
      * at least two acyclic graphs (one with more than one source or sink),
      * a graph whose only cycle is a reciprocal pair,
      * a graph whose cycle is longer than two vertices,
      * a graph with a cycle that does not pass through the source.
    Explain in a comment, for each, what it would catch.
    """
    # Acyclic, one source and one sink. Catches a method that calls any
    # vertex with two incoming edges (C has three) part of a cycle.
    assert is_acyclic(CLASS_GRAPH), "CLASS_GRAPH is acyclic"
    # Acyclic, two sources (0 and 1) and two sinks (3 and 4). Catches a
    # method that starts only from vertex 0, or stops at the first sink, and
    # so never removes vertex 1 or never reaches vertex 4.
    two_and_two = matrix_from_edges(5, [(0, 2), (1, 2), (2, 3), (2, 4)])
    assert is_acyclic(two_and_two), "two sources and two sinks, no cycle"
    # Acyclic, but with two routes from 0 to 3 that meet again (a diamond).
    # Catches a depth-first method that mistakes "seen before" for "on the
    # current path", and reports the second route into 3 as a cycle.
    assert is_acyclic(DIAMOND), "DIAMOND is acyclic"
    # The empty graph, no edges at all. Catches an off-by-one in the count of
    # removed vertices.
    assert is_acyclic(matrix_from_edges(3, [])), "no edges means no cycle"
    # A reciprocal pair 1 <-> 2 hanging off the source. Exactly what saturate
    # creates with back edges; catches a method that only looks for long
    # cycles, or that ignores an edge when its reverse also exists.
    pair = matrix_from_edges(4, [(0, 1), (1, 2), (2, 1), (2, 3)])
    assert not is_acyclic(pair), "1 -> 2 -> 1 is a cycle"
    # A self-loop is the shortest cycle of all. Catches a column count that
    # skips the diagonal.
    assert not is_acyclic(matrix_from_edges(2, [(0, 1), (1, 1)])), "1 -> 1"
    # The longer cycle 0 -> 2 -> 4 -> 1 -> 0, plus a spare vertex 3. Catches a
    # method that only compares graph[u][v] with graph[v][u].
    long_cycle = matrix_from_edges(5, [(0, 2), (2, 4), (4, 1), (1, 0), (1, 3)])
    assert not is_acyclic(long_cycle), "0 -> 2 -> 4 -> 1 -> 0 is a cycle"
    # A cycle 2 -> 3 -> 4 -> 2 that does not touch the source 0, which is a
    # true source (in-degree 0). Catches a method that only follows paths
    # out of vertex 0 and returns True as soon as vertex 0 can be removed.
    away = matrix_from_edges(6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 2), (4, 5)])
    assert not is_acyclic(away), "the cycle 2 -> 3 -> 4 -> 2 avoids the source"
    # A cycle in a part of the graph the source cannot reach at all. Catches
    # the same mistake as above, in its most extreme form.
    unreachable = matrix_from_edges(5, [(0, 1), (2, 3), (3, 4), (4, 2)])
    assert not is_acyclic(unreachable), "2 -> 3 -> 4 -> 2 is a cycle"


# =====================================================================
# GIVEN TESTS FOR PART A -- DO NOT CHANGE ANYTHING BELOW THIS LINE
# =====================================================================
# assert condition, "message" does nothing when the condition is True, and
# stops with an AssertionError (and the message) when it is False.
# The runner catches that error so one failing test does not hide the others.
# =====================================================================


def test_deep_copy_is_independent() -> None:
    """Why: destroying an edge of the copy must not destroy the original."""
    original = [[0, 5], [0, 0]]
    copy = deep_copy(original)
    assert copy == original, "the copy must start with the same numbers"
    copy[0][1] = 0  # 'destroy' an edge of the copy
    assert original[0][1] == 5, "changing the copy changed the original"


def test_path_exists_and_is_valid() -> None:
    """Why: an augmenting path starts at S, ends at T, and uses real edges."""
    path = find_augmenting_path(CLASS_GRAPH, 0, 7, [])
    assert path is not None, "there is a path from S to T"
    assert path[0] == 0 and path[-1] == 7, f"path must run S to T, got {path}"
    for i in range(len(path) - 1):
        assert CLASS_GRAPH[path[i]][path[i + 1]] > 0, f"{path} uses a missing edge"


def test_no_path_returns_none() -> None:
    """Why: the loop in ford_fulkerson stops when the path finder says None."""
    cut_off = [[0, 0, 0], [0, 0, 1], [0, 0, 0]]  # no edge out of vertex 0
    assert find_augmenting_path(cut_off, 0, 2, []) is None, "no path should be None"


def test_path_does_not_loop_on_back_edges() -> None:
    """Why: with u -> v and v -> u both present, a careless search never ends."""
    both_ways = [[0, 4, 0], [4, 0, 4], [0, 0, 0]]  # 0 <-> 1, and 1 -> 2
    path = find_augmenting_path(both_ways, 0, 2, [])
    assert path == [0, 1, 2], f"expected [0, 1, 2], got {path}"


def test_bottleneck() -> None:
    """Why: the flow on a path is the capacity of its weakest edge."""
    path = [0, 1, 5, 6, 7]  # S -> A -> E -> F -> T: 40, 5, 5, 15
    assert bottleneck(CLASS_GRAPH, path) == 5, "the weakest edge on this path is 5"
    assert bottleneck(CLASS_GRAPH, [0, 4]) == 40, "a one-edge path is its own bottleneck"


def test_saturate() -> None:
    """Why: forward edges lose capacity, back edges gain the same amount."""
    residual = deep_copy(CLASS_GRAPH)
    saturate(residual, [0, 1, 2, 3, 7], 5)  # S -> A -> B -> C -> T
    assert residual[0][1] == 35, "S -> A: 40 - 5"
    assert residual[1][0] == 5, "A -> S back edge: 0 + 5"
    assert residual[1][2] == 0, "A -> B was saturated"
    assert residual[3][7] == 10, "C -> T: 15 - 5"
    assert CLASS_GRAPH[0][1] == 40, "saturate must change the residual graph only"


def test_reachable() -> None:
    """Why: the cut is found from the vertices the source can still reach."""
    chain = [[0, 1, 0], [0, 0, 0], [0, 0, 0]]  # 0 -> 1 only
    assert reachable(chain, 0) == {0, 1}, "0 reaches itself and 1, not 2"


def test_class_graph_max_flow_and_cut() -> None:
    """Why: the example from class: maximum flow 20, three cut edges."""
    flow, cut = ford_fulkerson(CLASS_GRAPH, 0, 7)
    assert flow == 20, f"maximum flow is 20, got {flow}"
    assert sorted(cut) == [(1, 2), (1, 5), (4, 5)], f"wrong cut: {sorted(cut)}"
    assert sum(CLASS_GRAPH[u][v] for u, v in cut) == flow, (
        "the cut's capacities must add up to the maximum flow"
    )


def test_diamond() -> None:
    """Why: a second graph, small enough to check by hand: 2 + 2 = 4."""
    flow, cut = ford_fulkerson(DIAMOND, 0, 3)
    assert flow == 4, f"maximum flow is 4, got {flow}"
    assert sum(DIAMOND[u][v] for u, v in cut) == 4, "the cut must carry 4"


def test_input_graph_unchanged() -> None:
    """Why: the input is the map; only the working copy may be destroyed."""
    before = deep_copy(CLASS_GRAPH)
    ford_fulkerson(CLASS_GRAPH, 0, 7)
    assert CLASS_GRAPH == before, "ford_fulkerson changed its input graph"


def test_disconnected_target() -> None:
    """Why: no path at all means no flow and no edges to cut."""
    islands = [[0, 1, 0], [0, 0, 0], [0, 0, 0]]  # nothing reaches vertex 2
    flow, cut = ford_fulkerson(islands, 0, 2)
    assert flow == 0 and cut == [], f"expected (0, []), got ({flow}, {cut})"


def test_rejects_a_cycle() -> None:
    """Why: the algorithm is only promised for acyclic graphs (needs Part B)."""
    looped = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]  # 0 -> 1 -> 2 -> 0
    try:
        ford_fulkerson(looped, 0, 2)
        raised = False
    except ValueError:
        raised = True
    assert raised, "a cyclic graph should raise ValueError"


def run_tests() -> None:
    """Run every given test and report the result."""
    tests = [
        test_deep_copy_is_independent,
        test_path_exists_and_is_valid,
        test_no_path_returns_none,
        test_path_does_not_loop_on_back_edges,
        test_bottleneck,
        test_saturate,
        test_reachable,
        test_class_graph_max_flow_and_cut,
        test_diamond,
        test_input_graph_unchanged,
        test_disconnected_target,
        test_rejects_a_cycle,
        test_is_acyclic,  # yours: it passes trivially until you write asserts
    ]
    passed = 0
    for test in tests:
        try:
            test()
            print(f"  ok    {test.__name__}")
            passed += 1
        except Exception as problem:  # a crash is a failure too
            print(f"  FAIL  {test.__name__}: {problem}")
    print(f"\n{passed} of {len(tests)} tests passed.")


if __name__ == "__main__":
    run_tests()
    maximum, edges = ford_fulkerson(CLASS_GRAPH, 0, 7)
    print(f"Maximum flow: {maximum}")
    print("Minimum cut: " + ", ".join(f"{NAMES[u]}->{NAMES[v]}" for u, v in edges))


# =====================================================================
# SOLUTION ADDITION: the two large graphs from test_graphs.py.
# The given block above stays untouched; this second block runs after it.
# No answers are built in: every check below is one you can make yourself.
# =====================================================================


def check_large_graph(name, graph, source, target):
    """Run ford_fulkerson on a large graph and check the answer for consistency.

    Two checks that need no answer key: the capacities of the cut, read from
    the ORIGINAL matrix, add up to the flow; and removing the cut edges really
    disconnects the target from the source.
    """
    flow, cut = ford_fulkerson(graph, source, target)
    cut_capacity = 0
    without_cut = deep_copy(graph)
    for u, v in cut:
        cut_capacity += graph[u][v]
        without_cut[u][v] = 0
    separated = target not in reachable(without_cut, source)
    print(f"{name}: maximum flow {flow}, {len(cut)} cut edges {sorted(cut)}")
    print(f"  cut capacity equals flow: {cut_capacity == flow};"
          f" cut separates source from target: {separated}")


if __name__ == "__main__":
    from time import perf_counter
    from test_graphs import GRAPH_A, GRAPH_B
    for label, big in (("GRAPH_A", GRAPH_A), ("GRAPH_B", GRAPH_B)):
        start = perf_counter()
        check_large_graph(label, big, 0, len(big) - 1)
        print(f"  {perf_counter() - start:.2f} seconds")


# =====================================================================
# ANSWERS TO THE QUESTIONS
# =====================================================================
#
# 1. Ezra's question.
#    With the search above, which tries neighbors in vertex order, the four
#    augmenting paths on CLASS_GRAPH are
#        S -> A -> B -> C -> T   bottleneck 5
#        S -> A -> E -> C -> T   bottleneck 5
#        S -> D -> E -> C -> T   bottleneck 5
#        S -> D -> E -> F -> T   bottleneck 5
#    for a total of 20. (Another search order finds other paths, but the
#    same total.)
#    Saturated edges at the end (residual capacity 0, seven of them):
#        A->B, A->E, B->C, C->T, D->E, E->C, E->F
#    Cut edges (three of them): A->B, A->E, D->E.
#    The reachable set is S = {S, A, D}: S->A and S->D still have 30 left,
#    and nothing else leaves A or D.
#
#    Why the bottlenecks add up to the maximum flow even though more edges
#    are saturated than are cut: each augmenting path carries its bottleneck
#    from the source to the target, and every unit of it crosses the line
#    between S and T. The bottleneck sum is the flow that actually arrives at
#    T. Saturated edges that lie entirely on the T side (B->C, E->C, E->F,
#    C->T) are full, but they are downstream of the cut: the flow through
#    them already crossed the cut, so counting them would count the same
#    units twice. When the loop stops, every original edge from S to T is
#    full (otherwise its head would be reachable), and every edge from T
#    back to S carries nothing (otherwise its back edge would make its tail
#    reachable). So the flow across the line is exactly the capacity of the
#    edges crossing it:
#        A->B + A->E + D->E = 5 + 5 + 10 = 20 in the ORIGINAL matrix,
#    the same 20 as the bottleneck sum. That equality is the max-flow /
#    min-cut theorem. The cut must be read from the original matrix: in the
#    residual matrix the same three edges all have capacity 0.
#
# 2. Shallow versus deep.
#    With residual = graph inside ford_fulkerson, three given tests fail
#    (four lines say FAIL, counting test_is_acyclic):
#      * test_class_graph_max_flow_and_cut: the flow is still 20, but the
#        cut comes back EMPTY. cut_edges reads "the original graph", which
#        is now the residual graph, where every edge crossing the cut has
#        capacity 0, so nothing crosses.
#      * test_diamond: the same, an empty cut whose capacities sum to 0.
#      * test_input_graph_unchanged: CLASS_GRAPH was destroyed by the
#        earlier test, and it now holds back edges (A->S, E->A, ...). Each
#        back edge makes a two-vertex cycle, so is_acyclic rejects it and
#        ford_fulkerson raises ValueError.
#      * test_is_acyclic fails for the same reason: the shared CLASS_GRAPH
#        is no longer a DAG.
#    The tests that build their own small graph pass, which is why the
#    damage is easy to miss: the bug does not break the call that has it,
#    it breaks every later caller that trusts the input.
#
# 3. Is the cut unique?
#    No. The smallest example is a chain: 0 -> 1 with capacity 1 and
#    1 -> 2 with capacity 1. The maximum flow from 0 to 2 is 1, and
#    {0->1} and {1->2} are both minimum cuts of capacity 1. CLASS_GRAPH has
#    the same property: besides {A->B, A->E, D->E}, the set
#    {B->C, A->E, D->E} also separates S from T, and also carries
#    5 + 5 + 10 = 20. (B->C replaces A->B: the 5 units on that route can be
#    stopped at either edge, since both have capacity 5.)
#    Ford-Fulkerson always reports the minimum cut CLOSEST TO THE SOURCE,
#    because S is everything the source can still reach. That set is the
#    same whichever augmenting paths were chosen, so the reported cut is
#    reproducible even though other minimum cuts exist.
#
# 4. How long?
#    With whole-number capacities, every bottleneck is a positive whole
#    number, so every pass of the while loop raises the flow by at least 1.
#    The flow can never exceed F, so the loop runs at most F times. Each
#    pass costs one search, O(V^2) on an adjacency matrix with the shared
#    visited set (and possibly exponential without it, see the warning in
#    find_augmenting_path), so the total is O(F * V^2).
#    That bound depends on the NUMBERS in the matrix, not on its size. The
#    classic bad case has four vertices: S->A, S->B, A->T, B->T with
#    capacity 1,000,000 each, and a middle edge A->B with capacity 1. A
#    search that keeps picking S->A->B->T, then S->B->A->T (using the back
#    edge B->A), sends 1 unit per pass and needs 2,000,000 passes for a
#    graph a person solves in two. With irrational capacities the method
#    may not even stop. The fix, from Edmonds and Karp (1972), is to always
#    take the SHORTEST augmenting path (breadth-first search); then the
#    number of passes is at most O(V * E), whatever the capacities.
