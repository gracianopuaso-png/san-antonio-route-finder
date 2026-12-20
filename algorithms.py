"""Breadth-first search and depth-first search, written from scratch.

Both functions return a SearchResult:
    path     - list of locations from start to goal, or None if no route exists
    explored - the locations visited by the search, in the order they were visited
"""

from collections import deque, namedtuple

SearchResult = namedtuple("SearchResult", ["path", "explored"])


def _build_path(parent, start, goal):
    """Walk the parent links back from the goal to the start."""
    path = [goal]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    return path


def bfs(graph, start, goal):
    """Breadth-first search.

    Explores the map in rings: first every location one road away from the
    start, then every location two roads away, and so on. Because of that, the
    first time the goal is reached is by a route with the fewest roads.
    """
    parent = {start: None}          # also serves as the "seen" set
    queue = deque([start])
    explored = []

    while queue:
        current = queue.popleft()
        explored.append(current)
        if current == goal:
            return SearchResult(_build_path(parent, start, goal), explored)
        for neighbor in graph.neighbors(current):
            if neighbor not in parent:
                parent[neighbor] = current
                queue.append(neighbor)

    return SearchResult(None, explored)


def dfs(graph, start, goal):
    """Depth-first search (iterative, using an explicit stack).

    Follows one road as far as it goes before backing up and trying another.
    It finds a valid route if one exists, but the route is not guaranteed to
    be the shortest one.
    """
    parent = {}
    visited = set()
    stack = [(start, None)]
    explored = []

    while stack:
        current, came_from = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        parent[current] = came_from
        explored.append(current)
        if current == goal:
            return SearchResult(_build_path(parent, start, goal), explored)
        # Push in reverse so the first neighbour in the data file is tried first.
        for neighbor in reversed(graph.neighbors(current)):
            if neighbor not in visited:
                stack.append((neighbor, current))

    return SearchResult(None, explored)
