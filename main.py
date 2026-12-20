"""Entry point: run with `python main.py`.

Optional:  python main.py --map PATH   to load a different map file
(used to demonstrate the "no route exists" case, see README).
"""

import argparse
import sys

from route_finder.cli import DATA_FILE, main


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="San Antonio, Northern Samar route finder")
    parser.add_argument("--map", default=str(DATA_FILE), metavar="PATH",
                        help="map data file to load (default: data/san_antonio_graph.json)")
    return parser.parse_args(argv)


if __name__ == "__main__":
    arguments = parse_args()
    sys.exit(main(graph_path=arguments.map))
