# Baseline: main at b0ddd8b, before any fix

Output of `uv run python -m benchmarks.large_graphs --seeds 5` (12 parallel jobs). Test suites ran on the same
machine during part of it, so the s/run column is only a rough guide.

## operators: one child of a valid coloring

| n | mutation_rate | genes reset | conflicts left after 1 repair |
|---|---|---|---|
| 50 | 0.05 | 2.5 | 1.1 |
| 50 | 1/n | 0.9 | 0.3 |
| 100 | 0.05 | 4.9 | 3.3 |
| 100 | 1/n | 1.0 | 0.4 |
| 200 | 0.05 | 9.9 | 6.8 |
| 200 | 1/n | 1.1 | 0.4 |
| 400 | 0.05 | 19.6 | 12.3 |
| 400 | 1/n | 0.9 | 0.2 |
| 800 | 0.05 | 39.7 | 24.6 |
| 800 | 1/n | 1.0 | 0.2 |

## scaling: m = minimum + 3

| graph | n | variant | valid | conflicts | extra registers | generations | s/run |
|---|---|---|---|---|---|---|---|
| sparse | 30 | default | 5/5 | 0.0 | +0.6 | 128 | 1.6 |
| sparse | 30 | gpx | 5/5 | 0.0 | +0.0 | 104 | 4.3 |
| sparse | 60 | default | 5/5 | 0.0 | +2.2 | 141 | 2.2 |
| sparse | 60 | gpx | 5/5 | 0.0 | +0.4 | 179 | 11.9 |
| sparse | 100 | default | 5/5 | 0.0 | +2.8 | 200 | 4.1 |
| sparse | 100 | gpx | 5/5 | 0.0 | +2.6 | 149 | 16.5 |
| sparse | 150 | default | 0/5 | 4.4 | - | 300 | 9.0 |
| sparse | 150 | gpx | 4/5 | 0.4 | +3.0 | 236 | 37.5 |
| sparse | 200 | default | 0/5 | 15.0 | - | 300 | 9.6 |
| sparse | 200 | gpx | 0/5 | 4.8 | - | 300 | 64.1 |
| sparse | 300 | default | 0/5 | 29.2 | - | 300 | 15.2 |
| sparse | 300 | gpx | 0/5 | 12.8 | - | 300 | 107.9 |
| dense | 30 | default | 5/5 | 0.0 | +0.0 | 140 | 2.1 |
| dense | 30 | gpx | 5/5 | 0.0 | +0.0 | 105 | 4.0 |
| dense | 60 | default | 5/5 | 0.0 | +2.8 | 141 | 2.5 |
| dense | 60 | gpx | 5/5 | 0.0 | +1.6 | 151 | 10.2 |
| dense | 100 | default | 2/5 | 1.8 | +3.0 | 300 | 6.5 |
| dense | 100 | gpx | 0/5 | 3.4 | - | 300 | 37.4 |
| dense | 150 | default | 0/5 | 17.8 | - | 300 | 9.8 |
| dense | 150 | gpx | 0/5 | 19.4 | - | 300 | 64.7 |
| dense | 200 | default | 0/5 | 38.6 | - | 300 | 14.1 |
| dense | 200 | gpx | 0/5 | 37.8 | - | 300 | 88.9 |
| dense | 300 | default | 0/5 | 88.2 | - | 300 | 21.4 |
| dense | 300 | gpx | 0/5 | 92.6 | - | 300 | 111.6 |

## ablation: m = minimum + 3

| graph | n | variant | valid | conflicts | extra registers | generations | s/run |
|---|---|---|---|---|---|---|---|
| sparse | 200 | default | 0/5 | 15.0 | - | 300 | 9.7 |
| sparse | 200 | gpx | 0/5 | 4.8 | - | 300 | 104.4 |
| sparse | 200 | generations x5 | 0/5 | 5.6 | - | 1500 | 84.8 |
| sparse | 200 | population x5 | 0/5 | 17.6 | - | 300 | 78.7 |
| sparse | 200 | repair always | 0/5 | 9.8 | - | 300 | 22.6 |
| sparse | 200 | no merge | 0/5 | 12.4 | - | 300 | 9.8 |
| sparse | 200 | per-vertex merge | 0/5 | 10.2 | - | 300 | 12.8 |
| sparse | 200 | mutation 1/n | 5/5 | 0.0 | +2.6 | 136 | 6.4 |
| sparse | 200 | mutation 1/n + per-vertex merge | 5/5 | 0.0 | +0.6 | 173 | 7.4 |
| sparse | 200 | mutation 1/n + gpx | 5/5 | 0.0 | +1.4 | 132 | 16.4 |

## spill (R0): m = minimum - 3

| graph | n | variant | valid | conflicts | extra spills | generations | s/run |
|---|---|---|---|---|---|---|---|
| sparse | 60 | default | 5/5 | 0.0 | +5.0 | 223 | 3.6 |
| sparse | 60 | mutation 1/n | 5/5 | 0.0 | +0.8 | 193 | 3.0 |
| sparse | 60 | mutation 1/n + per-vertex merge | 5/5 | 0.0 | +0.6 | 210 | 3.1 |
| sparse | 100 | default | 4/5 | 0.4 | +18.2 | 290 | 5.8 |
| sparse | 100 | mutation 1/n | 5/5 | 0.0 | +2.2 | 217 | 3.8 |
| sparse | 100 | mutation 1/n + per-vertex merge | 5/5 | 0.0 | +1.4 | 261 | 4.7 |
| sparse | 200 | default | 0/5 | 17.2 | - | 300 | 9.6 |
| sparse | 200 | mutation 1/n | 5/5 | 0.0 | +4.8 | 285 | 8.2 |
| sparse | 200 | mutation 1/n + per-vertex merge | 5/5 | 0.0 | +4.4 | 283 | 6.3 |
