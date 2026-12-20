# San Antonio, Northern Samar – Route Finder

A console application that models part of the municipality of **San Antonio, Northern Samar, Philippines** as a graph. The user picks a starting point, a destination and one of two search algorithms (**BFS** or **DFS**), and the program prints a valid route between the two locations – or a clear message if no route exists.

Both algorithms are written from scratch in this repository. No pathfinding library is used, and the program uses only the Python standard library.

---

## 1. Municipality and area modelled

| | |
|---|---|
| **Municipality** | San Antonio, Northern Samar, Philippines |
| **Area modelled** | The 15 places named on the hand-drawn sketch: public buildings and landmarks (Municipal Hall, Police Station, Fire Station, San Antonio District Hospital, Health Office, Church, Public Market, Rock Formation) and the places Vinisitahan, Dalupirit, San Nicolas, Rizal, Manraya, Pilar and Burabod, joined by the roads drawn between them. |
| **Source of the map** | The hand-drawn sketch kept in [`docs/san_antonio_graph_sketch.jpg`](docs/san_antonio_graph_sketch.jpg). |

**What the model represents.** Each node is a place a person might travel to (a public building, a landmark or a named place on the map). Each edge is a road connection that lets a person go directly from one place to the next.

**Assumptions**

- The map is a simplified, schematic sketch, **not to scale**. Only the locations and roads shown in the sketch are modelled.
- The sketch has no distances, so the graph is **unweighted**: every road counts as one step. This is why BFS and DFS are the appropriate algorithms.
- Every road in the sketch is drawn with an arrowhead at both ends, so every road is modelled as **two-way**. (The program also supports one-way roads – set `"two_way": false` for a road in the data file – but the final map does not use any.)
- Because every road is two-way and the map is one connected network, a route exists between **every** pair of locations on the final map. The "no route exists" case is therefore demonstrated and tested with a separate test map – see sections 5 and 6.

---

## 2. How to run

Requirements: Python 3 (developed and tested with Python 3.12). Nothing needs to be installed.

```bash
git clone <your-repository-url>
cd san-antonio-route-finder
python main.py
```

On some systems the command is `python3 main.py`.

At each prompt you can type a location's **name** (any capitalisation) or its **number** from the list. Type `q` at any prompt to quit.

To see the **"no route exists"** message, load the test map, which is the real map plus one extra location (`Unconnected Test Location`) that has no roads:

```bash
python main.py --map tests/fixtures/san_antonio_with_isolated_location.json
```

To run the automated tests:

```bash
python -m unittest discover -v
```

---

## 3. The graph

**15 locations** and **18 roads**, all two-way (36 directed edges in total).

Locations: Burabod, Church, Dalupirit, Fire Station, Health Office, Manraya, Municipal Hall, Pilar, Police Station, Public Market, Rizal, Rock Formation, San Antonio District Hospital, San Nicolas, Vinisitahan.

```mermaid
flowchart LR
    PUB["Public Market"] <--> POL["Police Station"]
    VIN["Vinisitahan"] <--> POL
    VIN <--> DAL["Dalupirit"]
    POL <--> MUN["Municipal Hall"]
    POL <--> CHU["Church"]
    MUN <--> CHU
    MUN <--> HEA["Health Office"]
    CHU <--> HEA
    CHU <--> DAL
    MUN <--> HOS["San Antonio District Hospital"]
    HOS <--> FIR["Fire Station"]
    FIR <--> BUR["Burabod"]
    BUR <--> PIL["Pilar"]
    PIL <--> MAN["Manraya"]
    MAN <--> RIZ["Rizal"]
    RIZ <--> NIC["San Nicolas"]
    NIC <--> ROC["Rock Formation"]
    ROC <--> DAL
```

The roads around the outside of the sketch form a ring: Dalupirit – Rock Formation – San Nicolas – Rizal – Manraya – Pilar – Burabod – Fire Station – San Antonio District Hospital – Municipal Hall – Police Station – Vinisitahan – back to Dalupirit. Public Market hangs off Police Station, and the roads linking Church, Health Office, Police Station, Municipal Hall and Dalupirit create shortcuts across the ring, so BFS and DFS often return different routes.

### Roads from each location

| # | Location | Roads leading directly from it to |
|---|----------|-----------------------------------|
| 1 | Burabod | Fire Station, Pilar |
| 2 | Church | Police Station, Municipal Hall, Health Office, Dalupirit |
| 3 | Dalupirit | Vinisitahan, Church, Rock Formation |
| 4 | Fire Station | San Antonio District Hospital, Burabod |
| 5 | Health Office | Municipal Hall, Church |
| 6 | Manraya | Pilar, Rizal |
| 7 | Municipal Hall | Police Station, Church, Health Office, San Antonio District Hospital |
| 8 | Pilar | Burabod, Manraya |
| 9 | Police Station | Public Market, Vinisitahan, Municipal Hall, Church |
| 10 | Public Market | Police Station |
| 11 | Rizal | Manraya, San Nicolas |
| 12 | Rock Formation | San Nicolas, Dalupirit |
| 13 | San Antonio District Hospital | Municipal Hall, Fire Station |
| 14 | San Nicolas | Rizal, Rock Formation |
| 15 | Vinisitahan | Police Station, Dalupirit |

### Graph representation

The graph is stored as an **adjacency list**: a Python dictionary that maps each location name to a list of the locations reachable from it by one road (see `route_finder/graph.py`).

- A **two-way road** is stored as two directed edges (A → B and B → A).
- A one-way road, if one were added, would be stored as a single directed edge.
- Neighbours are kept in the order the roads appear in the data file, so both algorithms give the same result every time.

An adjacency list suits this map because it is sparse (no location has more than four roads) and both algorithms only ever need "the neighbours of this location".

The map itself lives in [`data/san_antonio_graph.json`](data/san_antonio_graph.json), separate from the code. It lists the 15 locations (in menu order) and the 18 roads, each with a `"two_way": true/false` flag. To change the map, edit that file – no code changes are needed.

---

## 4. The algorithms

Both are in [`route_finder/algorithms.py`](route_finder/algorithms.py). Each returns the route (or `None`) and the list of locations it explored. With *V* locations and *E* directed edges, both run in O(V + E) time.

### Breadth-first search (BFS) – fewest roads

BFS explores the map in rings: first every location one road from the start, then every location two roads away, and so on.

1. Put the start in a queue and record that it has been seen.
2. Take the location at the front of the queue. If it is the destination, stop.
3. Otherwise add each unseen neighbour to the back of the queue, remembering which location it was reached from (its *parent*).
4. If the queue empties without reaching the destination, there is no route.

Because locations are visited in order of their distance from the start, the first time BFS reaches the destination it has done so using the **fewest possible roads**. The route is rebuilt by following the parent links back from the destination to the start.

### Depth-first search (DFS) – any valid route

DFS follows one road as far as it will go, then backs up and tries the next unexplored road.

1. Put the start on a stack.
2. Take the location from the top of the stack. If it was already visited, skip it. Otherwise mark it visited and record which location it was reached from.
3. If it is the destination, stop. Otherwise push its unvisited neighbours onto the stack (in reverse, so the first-listed neighbour is explored first).
4. If the stack empties without reaching the destination, there is no route.

DFS always finds a valid route when one exists, but it makes **no promise that the route is the shortest**. For example, Burabod and Pilar are directly connected, yet DFS wanders the long way around the ring – see the sample output below.

### Why a route is always valid

Both algorithms only ever move from a location to one of its neighbours in the adjacency list, and the route is rebuilt from those same moves. Every pair of consecutive locations in a printed route is therefore joined by an edge. The test suite checks this for every possible start and destination.

---

## 5. User interaction and error handling

The console app ([`route_finder/cli.py`](route_finder/cli.py)):

1. Displays the numbered list of available locations.
2. Asks for a **starting point** and a **destination** (name or number).
3. Asks the user to choose **1. BFS** or **2. DFS**.
4. Prints the route in order from start to destination, with the number of roads and how many locations the algorithm explored.
5. Offers to search again.

| Situation | What the program does |
|---|---|
| Unknown location name, or a number outside the list | Prints `Unknown location: '…'` and asks again |
| Empty input | Asks again |
| Algorithm choice other than 1 or 2 (`bfs` and `dfs` are also accepted) | Prints `Invalid choice '…'` and asks again |
| No route exists | Prints `No route found from A to B.` (see below) |
| Start and destination are the same | Shows the single-location route and notes they are the same |
| `q`, `quit`, `exit`, or end of input | Exits cleanly |
| Map file missing or malformed | Prints `Could not load the map data: …` and exits |

**The "no route exists" case.** On the final San Antonio map every location can reach every other, so this message cannot be triggered with the real data. The program still handles it, and it is demonstrated and tested using `tests/fixtures/san_antonio_with_isolated_location.json` – the real map plus one location with no roads. Run it with `python main.py --map tests/fixtures/san_antonio_with_isolated_location.json` and search from any location to `Unconnected Test Location`.

---

## 6. Testing

Tests are in [`tests/test_route_finder.py`](tests/test_route_finder.py) and use Python's built-in `unittest`. Run them with `python -m unittest discover -v` – **all 27 tests pass**.

**Graph data**

- The data file contains exactly the 15 locations from the sketch.
- The set of directed edges in the loaded graph is compared with a second, independent transcription of the sketch written inside the test file. They must match exactly (36 directed edges), so no road is missing, extra or pointing the wrong way.
- Every road works in both directions, and no road exists between any pair of locations that the sketch does not connect.

**Algorithm correctness** (checked for *every* ordered pair of locations, 15 × 15 = 225 pairs, with both algorithms)

- Every route returned starts at the start, ends at the destination, never repeats a location, and each consecutive pair is joined by an actual edge.
- **BFS gives the fewest roads:** BFS's route length is compared against shortest distances computed by a separate method (the Floyd–Warshall algorithm), and they must be equal.
- DFS is never shorter than BFS, and for some pairs it is strictly longer (confirming the two algorithms really behave differently).
- Every location can reach every other location.
- Hand-checked examples, e.g. Municipal Hall → Dalupirit must be `Municipal Hall -> Church -> Dalupirit`, and Rizal → Pilar must be `Rizal -> Manraya -> Pilar`.

**No-route case** (using the test map, because the real map is fully connected)

- The test map is the real map plus `Unconnected Test Location`, which has no roads. A test checks that its roads are identical to the real map's, so it cannot drift out of date.
- From every real location to the unconnected location, and from the unconnected location to every real location, both BFS and DFS must report **no route**.
- Before giving up, the search must have explored all 15 reachable locations, which shows it really tried every road.
- Routes between real locations are identical on the test map and the real map.

**Console behaviour** (simulated keyboard input)

- Successful BFS and DFS searches, choosing locations by number, unknown start/destination, invalid algorithm choice, the no-route message with both algorithms (on the test map), the search-again loop, quitting, end of input, and a missing data file.

---

## 7. Sample output

These transcripts were produced by running the program (what the user types appears after each prompt). After the first transcript, the banner and location list are omitted to save space.

**BFS – successful route**

```text
========================================================
 San Antonio, Northern Samar - Route Finder
========================================================

Available locations:
   1. Burabod
   2. Church
   3. Dalupirit
   4. Fire Station
   5. Health Office
   6. Manraya
   7. Municipal Hall
   8. Pilar
   9. Police Station
  10. Public Market
  11. Rizal
  12. Rock Formation
  13. San Antonio District Hospital
  14. San Nicolas
  15. Vinisitahan
(Type a location's name or its number. Type q to quit.)

Starting point: Municipal Hall
Destination: Dalupirit
Choose an algorithm:
1. BFS
2. DFS
> 1

Route found:
Municipal Hall -> Church -> Dalupirit
(2 roads. BFS finds a route with the fewest roads.)
(BFS explored 8 locations.)

Search again? (y/n): n
Goodbye!
```

**DFS – successful route** (same trip as above; DFS takes a longer way round)

```text
Starting point: Municipal Hall
Destination: Dalupirit
Choose an algorithm:
1. BFS
2. DFS
> 2

Route found:
Municipal Hall -> Police Station -> Vinisitahan -> Dalupirit
(3 roads. DFS finds a valid route, but not necessarily the shortest.)
(DFS explored 5 locations.)

Search again? (y/n): n
Goodbye!
```

**BFS vs DFS between neighbouring locations** – Burabod and Pilar are directly connected:

```text
Starting point: Burabod
Destination: Pilar
Choose an algorithm:
1. BFS
2. DFS
> 1

Route found:
Burabod -> Pilar
(1 road. BFS finds a route with the fewest roads.)
(BFS explored 3 locations.)

Search again? (y/n): n
Goodbye!
```

```text
Starting point: Burabod
Destination: Pilar
Choose an algorithm:
1. BFS
2. DFS
> 2

Route found:
Burabod -> Fire Station -> San Antonio District Hospital -> Municipal Hall -> Police Station -> Vinisitahan -> Dalupirit -> Rock Formation -> San Nicolas -> Rizal -> Manraya -> Pilar
(11 roads. DFS finds a valid route, but not necessarily the shortest.)
(DFS explored 15 locations.)

Search again? (y/n): n
Goodbye!
```

**Unknown location**

```text
Starting point: Atlantis
Unknown location: 'Atlantis'. Please type a name or a number from the list above.
Starting point: Municipal Hall
Destination: Dalupirit
Choose an algorithm:
1. BFS
2. DFS
> 1

Route found:
Municipal Hall -> Church -> Dalupirit
(2 roads. BFS finds a route with the fewest roads.)
(BFS explored 8 locations.)

Search again? (y/n): n
Goodbye!
```

**Invalid algorithm choice**

```text
Starting point: Rizal
Destination: Pilar
Choose an algorithm:
1. BFS
2. DFS
> 3
Invalid choice '3'. Please enter 1 for BFS or 2 for DFS.
> 1

Route found:
Rizal -> Manraya -> Pilar
(2 roads. BFS finds a route with the fewest roads.)
(BFS explored 4 locations.)

Search again? (y/n): n
Goodbye!
```

**No route exists** – run with `python main.py --map tests/fixtures/san_antonio_with_isolated_location.json`

```text
Starting point: Municipal Hall
Destination: Unconnected Test Location
Choose an algorithm:
1. BFS
2. DFS
> 1

No route found from Municipal Hall to Unconnected Test Location.
The map has no sequence of roads leading from Municipal Hall to Unconnected Test Location.
(BFS explored 15 locations before stopping.)

Search again? (y/n): n
Goodbye!
```

---

## 8. Project structure

```text
san-antonio-route-finder/
├── main.py                       # entry point: python main.py [--map PATH]
├── route_finder/
│   ├── graph.py                  # Graph class (adjacency list), JSON loading
│   ├── algorithms.py             # BFS and DFS, written from scratch
│   └── cli.py                    # console interface and error handling
├── data/
│   └── san_antonio_graph.json    # the map: 15 locations, 18 two-way roads
├── tests/
│   ├── test_route_finder.py      # 27 automated tests
│   └── fixtures/
│       └── san_antonio_with_isolated_location.json   # test map for the no-route case
├── docs/
│   └── san_antonio_graph_sketch.jpg   # the hand-drawn map the graph is based on
├── CONTRIBUTIONS.md              # record of contributions
└── README.md
```

## 9. Contributions

See [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md).
