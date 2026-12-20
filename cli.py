"""Console user interface for the San Antonio route finder."""

from pathlib import Path

from .algorithms import bfs, dfs
from .graph import Graph

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "san_antonio_graph.json"

# menu key -> (name, function, one-line description)
ALGORITHMS = {
    "1": ("BFS", bfs, "BFS finds a route with the fewest roads."),
    "2": ("DFS", dfs, "DFS finds a valid route, but not necessarily the shortest."),
}
ALGORITHM_WORDS = {"bfs": "1", "dfs": "2"}
QUIT_WORDS = ("q", "quit", "exit")


class QuitRequested(Exception):
    """Raised when the user types q, quit or exit at any prompt."""


def show_locations(graph):
    print("Available locations:")
    for number, name in enumerate(graph.locations(), start=1):
        print("  %2d. %s" % (number, name))
    print("(Type a location's name or its number. Type q to quit.)")


def ask_location(graph, prompt, input_fn):
    """Keep asking until the user names a known location."""
    while True:
        text = input_fn(prompt).strip()
        if text.lower() in QUIT_WORDS:
            raise QuitRequested()
        if not text:
            print("Nothing entered. Please type a location name or number.")
            continue
        name = graph.find_location(text)
        if name is not None:
            return name
        print("Unknown location: '%s'. Please type a name or a number "
              "from the list above." % text)


def ask_algorithm(input_fn):
    """Keep asking until the user picks one of the two algorithms."""
    print("Choose an algorithm:")
    print("1. BFS")
    print("2. DFS")
    while True:
        text = input_fn("> ").strip()
        if text.lower() in QUIT_WORDS:
            raise QuitRequested()
        key = ALGORITHM_WORDS.get(text.lower(), text)
        if key in ALGORITHMS:
            return ALGORITHMS[key]
        print("Invalid choice '%s'. Please enter 1 for BFS or 2 for DFS." % text)


def run_search(graph, input_fn):
    """Ask for start, destination and algorithm, run the search, show the result."""
    show_locations(graph)
    print()
    start = ask_location(graph, "Starting point: ", input_fn)
    destination = ask_location(graph, "Destination: ", input_fn)
    name, search, note = ask_algorithm(input_fn)

    result = search(graph, start, destination)
    print()
    if result.path is None:
        print("No route found from %s to %s." % (start, destination))
        print("The map has no sequence of roads leading from %s to %s." %
              (start, destination))
        print("(%s explored %d location%s before stopping.)" %
              (name, len(result.explored), "" if len(result.explored) == 1 else "s"))
    else:
        roads = len(result.path) - 1
        print("Route found:")
        print(" -> ".join(result.path))
        if roads == 0:
            print("(The starting point and the destination are the same location.)")
        else:
            print("(%d road%s. %s)" % (roads, "" if roads == 1 else "s", note))
        print("(%s explored %d location%s.)" %
              (name, len(result.explored), "" if len(result.explored) == 1 else "s"))


def main(graph_path=DATA_FILE, input_fn=input):
    """Run the application. Returns 0 on success, 1 if the map cannot be loaded."""
    try:
        graph = Graph.load(graph_path)
    except (OSError, ValueError) as error:
        print("Could not load the map data: %s" % error)
        return 1

    print("=" * 56)
    print(" San Antonio, Northern Samar - Route Finder")
    print("=" * 56)
    if Path(graph_path) != DATA_FILE:
        print("(Using map file: %s)" % graph_path)
    try:
        while True:
            print()
            run_search(graph, input_fn)
            print()
            again = input_fn("Search again? (y/n): ").strip().lower()
            if not again.startswith("y"):
                break
    except (QuitRequested, EOFError):
        print()
    print("Goodbye!")
    return 0
