"""Tests for the San Antonio route finder.

Run from the project folder with:   python -m unittest discover -v
"""

import contextlib
import io
import itertools
import unittest
from pathlib import Path

from route_finder import cli
from route_finder.algorithms import bfs, dfs
from route_finder.graph import Graph

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "san_antonio_graph.json"
# The real map plus one extra location that has no roads (used for the no-route tests).
ISOLATED_MAP = ROOT / "tests" / "fixtures" / "san_antonio_with_isolated_location.json"
ISOLATED = "Unconnected Test Location"

# ---------------------------------------------------------------------------
# The graph exactly as drawn in docs/san_antonio_graph_sketch.jpg, written out
# independently of the JSON file so the two can be compared.
# Every road in the drawing has an arrowhead at both ends, so all 18 are two-way.
# ---------------------------------------------------------------------------
DRAWN_LOCATIONS = {
    "Vinisitahan", "Police Station", "Public Market", "Municipal Hall",
    "Church", "Health Office", "Dalupirit", "Rock Formation",
    "San Antonio District Hospital", "San Nicolas", "Fire Station", "Rizal",
    "Burabod", "Pilar", "Manraya",
}

DRAWN_ROADS = [
    ("Public Market", "Police Station"),
    ("Vinisitahan", "Police Station"),
    ("Vinisitahan", "Dalupirit"),
    ("Police Station", "Municipal Hall"),
    ("Police Station", "Church"),
    ("Municipal Hall", "Church"),
    ("Municipal Hall", "Health Office"),
    ("Church", "Health Office"),
    ("Church", "Dalupirit"),
    ("Municipal Hall", "San Antonio District Hospital"),
    ("San Antonio District Hospital", "Fire Station"),
    ("Fire Station", "Burabod"),
    ("Burabod", "Pilar"),
    ("Pilar", "Manraya"),
    ("Manraya", "Rizal"),
    ("Rizal", "San Nicolas"),
    ("San Nicolas", "Rock Formation"),
    ("Rock Formation", "Dalupirit"),
]


def expected_edges():
    edges = set()
    for a, b in DRAWN_ROADS:
        edges.add((a, b))
        edges.add((b, a))
    return edges


def all_edges(graph):
    return {(a, b) for a in graph.locations() for b in graph.neighbors(a)}


def shortest_distances(graph):
    """Independent all-pairs shortest distances (Floyd-Warshall), in roads."""
    names = graph.locations()
    inf = float("inf")
    dist = {(a, b): (0 if a == b else inf) for a in names for b in names}
    for a in names:
        for b in graph.neighbors(a):
            dist[(a, b)] = 1
    for k in names:
        for i in names:
            for j in names:
                if dist[(i, k)] + dist[(k, j)] < dist[(i, j)]:
                    dist[(i, j)] = dist[(i, k)] + dist[(k, j)]
    return dist


def scripted_input(answers):
    """Return an input() replacement that feeds `answers`, then hits end-of-input."""
    iterator = iter(answers)

    def fake_input(prompt=""):
        try:
            return next(iterator)
        except StopIteration:
            raise EOFError
    return fake_input


def run_cli(answers, graph_path=DATA_FILE):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = cli.main(graph_path=graph_path, input_fn=scripted_input(answers))
    return code, buffer.getvalue()


class GraphDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph.load(DATA_FILE)

    def test_has_the_fifteen_drawn_locations(self):
        self.assertEqual(set(self.graph.locations()), DRAWN_LOCATIONS)
        self.assertEqual(len(self.graph.locations()), 15)

    def test_edges_match_the_drawing_exactly(self):
        self.assertEqual(all_edges(self.graph), expected_edges())
        self.assertEqual(self.graph.edge_count(), 36)   # 18 two-way roads x 2

    def test_every_road_works_in_both_directions(self):
        for a, b in DRAWN_ROADS:
            self.assertTrue(self.graph.has_edge(a, b))
            self.assertTrue(self.graph.has_edge(b, a))

    def test_no_other_roads_exist(self):
        drawn = {frozenset(pair) for pair in DRAWN_ROADS}
        for a, b in itertools.combinations(self.graph.locations(), 2):
            if frozenset((a, b)) not in drawn:
                self.assertFalse(self.graph.has_edge(a, b), "unexpected road %s - %s" % (a, b))
                self.assertFalse(self.graph.has_edge(b, a), "unexpected road %s - %s" % (b, a))

    def test_find_location_by_name_and_number(self):
        self.assertEqual(self.graph.find_location("  municipal   HALL "), "Municipal Hall")
        self.assertEqual(self.graph.find_location("1"), self.graph.locations()[0])
        self.assertEqual(self.graph.find_location("15"), self.graph.locations()[14])
        self.assertIsNone(self.graph.find_location("0"))
        self.assertIsNone(self.graph.find_location("16"))
        self.assertIsNone(self.graph.find_location("Atlantis"))
        self.assertIsNone(self.graph.find_location(""))


class AlgorithmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph.load(DATA_FILE)
        cls.names = cls.graph.locations()
        cls.dist = shortest_distances(cls.graph)

    def assert_valid_route(self, path, start, goal):
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)
        self.assertEqual(len(path), len(set(path)), "route repeats a location")
        for a, b in zip(path, path[1:]):
            self.assertTrue(self.graph.has_edge(a, b), "no road %s -> %s" % (a, b))

    def test_every_route_from_both_algorithms_is_valid(self):
        for start, goal in itertools.product(self.names, repeat=2):
            for search in (bfs, dfs):
                path = search(self.graph, start, goal).path
                self.assertIsNotNone(path, "%s found no route %s -> %s" % (search.__name__, start, goal))
                self.assert_valid_route(path, start, goal)

    def test_every_location_can_reach_every_other_location(self):
        for start, goal in itertools.product(self.names, repeat=2):
            self.assertNotEqual(self.dist[(start, goal)], float("inf"))

    def test_bfs_always_finds_a_fewest_roads_route(self):
        for start, goal in itertools.product(self.names, repeat=2):
            path = bfs(self.graph, start, goal).path
            self.assertEqual(len(path) - 1, self.dist[(start, goal)], "%s -> %s" % (start, goal))

    def test_dfs_is_never_shorter_than_bfs(self):
        for start, goal in itertools.product(self.names, repeat=2):
            self.assertGreaterEqual(len(dfs(self.graph, start, goal).path),
                                    len(bfs(self.graph, start, goal).path))

    def test_dfs_is_not_always_the_shortest(self):
        longer = [(a, b) for a, b in itertools.product(self.names, repeat=2)
                  if len(dfs(self.graph, a, b).path) > len(bfs(self.graph, a, b).path)]
        self.assertTrue(longer, "expected DFS to be longer than BFS for some pair")

    def test_known_shortest_routes(self):
        cases = [
            ("Municipal Hall", "Dalupirit",
             ["Municipal Hall", "Church", "Dalupirit"]),
            ("Municipal Hall", "Fire Station",
             ["Municipal Hall", "San Antonio District Hospital", "Fire Station"]),
            ("Health Office", "San Antonio District Hospital",
             ["Health Office", "Municipal Hall", "San Antonio District Hospital"]),
            ("Rizal", "Pilar", ["Rizal", "Manraya", "Pilar"]),
            ("Public Market", "Church", ["Public Market", "Police Station", "Church"]),
            ("Vinisitahan", "Municipal Hall", ["Vinisitahan", "Police Station", "Municipal Hall"]),
            ("Police Station", "Public Market", ["Police Station", "Public Market"]),
        ]
        for start, goal, expected in cases:
            self.assertEqual(bfs(self.graph, start, goal).path, expected)

    def test_police_station_to_rizal_takes_five_roads(self):
        path = bfs(self.graph, "Police Station", "Rizal").path
        self.assertEqual(len(path) - 1, 5)

    def test_same_start_and_destination(self):
        for search in (bfs, dfs):
            self.assertEqual(search(self.graph, "Rizal", "Rizal").path, ["Rizal"])


class NoRouteTests(unittest.TestCase):
    """The final map is fully connected, so 'no route' is tested with a fixture:
    the real map plus one location that has no roads."""

    @classmethod
    def setUpClass(cls):
        cls.real = Graph.load(DATA_FILE)
        cls.graph = Graph.load(ISOLATED_MAP)

    def test_fixture_is_the_real_map_plus_one_isolated_location(self):
        self.assertEqual(set(self.graph.locations()), set(self.real.locations()) | {ISOLATED})
        self.assertEqual(all_edges(self.graph), all_edges(self.real))
        self.assertEqual(self.graph.neighbors(ISOLATED), [])

    def test_no_route_to_the_isolated_location(self):
        for start in self.real.locations():
            for search in (bfs, dfs):
                result = search(self.graph, start, ISOLATED)
                self.assertIsNone(result.path)
                # the search gave up only after exploring everything it could reach
                self.assertEqual(set(result.explored), set(self.real.locations()))

    def test_no_route_from_the_isolated_location(self):
        for goal in self.real.locations():
            for search in (bfs, dfs):
                result = search(self.graph, ISOLATED, goal)
                self.assertIsNone(result.path)
                self.assertEqual(result.explored, [ISOLATED])

    def test_routes_between_real_locations_are_unchanged(self):
        for start, goal in itertools.product(self.real.locations(), repeat=2):
            for search in (bfs, dfs):
                self.assertEqual(search(self.graph, start, goal).path,
                                 search(self.real, start, goal).path)


class ConsoleTests(unittest.TestCase):
    def test_successful_bfs_route(self):
        code, out = run_cli(["Municipal Hall", "Dalupirit", "1", "n"])
        self.assertEqual(code, 0)
        self.assertIn("Route found:", out)
        self.assertIn("Municipal Hall -> Church -> Dalupirit", out)

    def test_successful_dfs_route(self):
        code, out = run_cli(["Rizal", "Pilar", "2", "n"])
        self.assertIn("Route found:", out)
        self.assertIn("DFS", out)

    def test_locations_can_be_chosen_by_number(self):
        code, out = run_cli(["7", "3", "1", "n"])    # Municipal Hall -> Dalupirit
        self.assertIn("Municipal Hall -> Church -> Dalupirit", out)

    def test_unknown_location_shows_message_and_asks_again(self):
        code, out = run_cli(["Atlantis", "Municipal Hall", "Dalupirit", "1", "n"])
        self.assertIn("Unknown location: 'Atlantis'", out)
        self.assertIn("Route found:", out)

    def test_unknown_destination_shows_message(self):
        code, out = run_cli(["Rizal", "99", "Pilar", "1", "n"])
        self.assertIn("Unknown location: '99'", out)
        self.assertIn("Rizal -> Manraya -> Pilar", out)

    def test_no_route_message(self):
        for choice in ("1", "2"):
            code, out = run_cli(["Municipal Hall", ISOLATED, choice, "n"], ISOLATED_MAP)
            self.assertIn("No route found from Municipal Hall to %s." % ISOLATED, out)
            self.assertNotIn("Route found:", out)

    def test_invalid_algorithm_choice_asks_again(self):
        code, out = run_cli(["Rizal", "Pilar", "3", "1", "n"])
        self.assertIn("Invalid choice '3'", out)
        self.assertIn("Route found:", out)

    def test_search_again_loop(self):
        code, out = run_cli(["Rizal", "Pilar", "1", "y",
                             "Public Market", "Burabod", "2", "n"])
        self.assertEqual(out.count("Route found:"), 2)

    def test_quit_and_end_of_input_exit_cleanly(self):
        code, out = run_cli(["q"])
        self.assertEqual(code, 0)
        self.assertIn("Goodbye!", out)
        code, out = run_cli([])
        self.assertEqual(code, 0)
        self.assertIn("Goodbye!", out)

    def test_missing_data_file_is_reported(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = cli.main(graph_path="does_not_exist.json", input_fn=scripted_input([]))
        self.assertEqual(code, 1)
        self.assertIn("Could not load the map data", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
