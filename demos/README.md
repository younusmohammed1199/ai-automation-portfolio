# Demos

Two small programs that show the core techniques behind the case studies. They use invented data and only the Python standard library.

These are clean-room illustrations written for this portfolio. The production tools are AutoLISP, PowerShell and Python, run inside AutoCAD, and are not published.

| Demo | Shows | Tests |
|---|---|---|
| [route_numbering](route_numbering/) | Building a route graph from drafted polylines, ignoring drafting breaks, walking and numbering the route, clearance-based callout placement | 9 |
| [network_takeoff](network_takeoff/) | Window filtering, arc-aware length, union-find endpoint clustering, chaining runs between equipment, flagging unlabelled runs, comparison with a manual sheet | 13 |

## Run

Python 3.10 or later.

```
cd route_numbering
python route_numbering.py
python -m unittest

cd ../network_takeoff
python network_takeoff.py
python -m unittest
```

Each program prints its results and rewrites its picture in `../assets/`.

## Expected output

`route_numbering.py`

```
Vertices: 12  nodes: 10  drafting breaks ignored: 2
Edges: 8  jumps: 3
From  To  Length (m)
   1   2         100
   2   3          30
   3   4          48
   4   5          60
   4   6          45
   2   7         110
   7   8          40
   9  10          70
Total             503
```

`network_takeoff.py`

```
Pieces in drawing: 16  inside window: 8  ignored copy: 8
Runs: 7
       TX1 -> PB1       100 mm     120.00 m  (2 piece(s), 6.00 m gap closed)
       PB1 -> junction  100 mm      60.00 m  (1 piece(s), 3.00 m gap closed)
  junction -> PB2       100 mm      60.00 m  (1 piece(s), 3.00 m gap closed)
  junction -> open end  UNTYPED     70.00 m  (1 piece(s), 0.00 m gap closed)
       PB2 -> PB3       64 mm      140.00 m  (1 piece(s), 6.00 m gap closed)
       PB3 -> TX2       64 mm      142.83 m  (1 piece(s), 6.00 m gap closed)
       PB2 -> RISER     64 mm      120.00 m  (1 piece(s), 6.00 m gap closed)
Size      Automated    Manual     Diff
100 mm       240.00    240.50   -0.21%
64 mm        402.83    401.90   +0.23%
Flagged for review (no size label): 70.00 m
Naive sum of every piece in the drawing: 1365.66 m (double counts the copy, misses the gaps)
```

The last line is the point of the demo. Adding up every duct in the drawing gives 1,365.66 m. The real quantity is 712.83 m, of which 70 m needs a person to confirm its size.
