"""Graph data structure for the municipality model."""

import json


class Graph:
    """A directed graph stored as an adjacency list.

    A two-way road is stored as two directed edges (A -> B and B -> A).
    A one-way road is stored as a single directed edge (A -> B).
    Neighbours are kept in the order the roads appear in the data file,
    so both algorithms behave the same way every time they are run.
    """

    def __init__(self):
        self._locations = []   # location names, in menu order
        self._adjacency = {}   # location name -> list of reachable neighbours

    # ------------------------------------------------------------------
    # Building the graph
    # ------------------------------------------------------------------
    def add_location(self, name):
        if name in self._adjacency:
            raise ValueError("Duplicate location: %s" % name)
        self._locations.append(name)
        self._adjacency[name] = []

    def add_road(self, start, end, two_way=True):
        for name in (start, end):
            if name not in self._adjacency:
                raise ValueError("Road refers to an unknown location: %s" % name)
        if start == end:
            raise ValueError("A road cannot connect a location to itself: %s" % start)
        self._add_edge(start, end)
        if two_way:
            self._add_edge(end, start)

    def _add_edge(self, source, target):
        if target not in self._adjacency[source]:
            self._adjacency[source].append(target)

    @classmethod
    def load(cls, path):
        """Build a Graph from the JSON data file."""
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        graph = cls()
        try:
            for name in data["locations"]:
                graph.add_location(name)
            for road in data["roads"]:
                graph.add_road(road["from"], road["to"], road.get("two_way", True))
        except (KeyError, TypeError) as error:
            raise ValueError("Map data file is not in the expected format: %r" % (error,))
        return graph

    # ------------------------------------------------------------------
    # Querying the graph
    # ------------------------------------------------------------------
    def locations(self):
        return list(self._locations)

    def neighbors(self, name):
        return list(self._adjacency[name])

    def has_edge(self, source, target):
        return target in self._adjacency.get(source, [])

    def edge_count(self):
        """Number of directed edges (a two-way road counts as 2)."""
        return sum(len(targets) for targets in self._adjacency.values())

    def find_location(self, text):
        """Return the location named or numbered by `text`, or None.

        Accepts the exact name (any capitalisation) or the 1-based menu number.
        """
        text = " ".join(text.split())
        if not text:
            return None
        if text.isdecimal():
            index = int(text)
            if 1 <= index <= len(self._locations):
                return self._locations[index - 1]
            return None
        lowered = text.lower()
        for name in self._locations:
            if name.lower() == lowered:
                return name
        return None
