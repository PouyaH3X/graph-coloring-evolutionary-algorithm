# After the fixes (compare with baseline.md)

Same `scaling` and `spill` suites, 5 seeds. Other checks ran at the same time, so s/run is inflated and must not be
compared with the baseline.

## scaling: m = minimum + 3

| graph | n | variant | valid | conflicts | extra registers | generations | s/run |
|---|---|---|---|---|---|---|---|
| sparse | 30 | default | 5/5 | 0.0 | +0.0 | 116 | 1.9 |
| sparse | 30 | gpx | 5/5 | 0.0 | +0.0 | 95 | 4.9 |
| sparse | 60 | default | 5/5 | 0.0 | +0.0 | 124 | 2.9 |
| sparse | 60 | gpx | 5/5 | 0.0 | +0.0 | 105 | 8.8 |
| sparse | 100 | default | 5/5 | 0.0 | +0.4 | 152 | 3.4 |
| sparse | 100 | gpx | 5/5 | 0.0 | +0.2 | 125 | 13.1 |
| sparse | 150 | default | 5/5 | 0.0 | +0.4 | 160 | 5.0 |
| sparse | 150 | gpx | 5/5 | 0.0 | +0.0 | 114 | 19.2 |
| sparse | 200 | default | 5/5 | 0.0 | +0.6 | 173 | 7.9 |
| sparse | 200 | gpx | 5/5 | 0.0 | +0.2 | 125 | 28.8 |
| sparse | 300 | default | 5/5 | 0.0 | +0.4 | 181 | 11.7 |
| sparse | 300 | gpx | 5/5 | 0.0 | +0.0 | 129 | 53.9 |
| dense | 30 | default | 5/5 | 0.0 | +0.0 | 122 | 3.6 |
| dense | 30 | gpx | 5/5 | 0.0 | +0.0 | 99 | 6.6 |
| dense | 60 | default | 5/5 | 0.0 | +0.6 | 124 | 4.4 |
| dense | 60 | gpx | 5/5 | 0.0 | +0.0 | 134 | 15.9 |
| dense | 100 | default | 5/5 | 0.0 | +0.4 | 169 | 7.3 |
| dense | 100 | gpx | 5/5 | 0.0 | +0.0 | 144 | 31.7 |
| dense | 150 | default | 5/5 | 0.0 | +0.6 | 170 | 13.8 |
| dense | 150 | gpx | 5/5 | 0.0 | +0.4 | 194 | 128.1 |
| dense | 200 | default | 5/5 | 0.0 | +1.8 | 194 | 24.8 |
| dense | 200 | gpx | 5/5 | 0.0 | +0.6 | 262 | 225.2 |
| dense | 300 | default | 4/5 | 0.2 | +2.5 | 283 | 69.6 |
| dense | 300 | gpx | 1/5 | 5.2 | +2.0 | 300 | 298.4 |

## spill (R0): m = minimum - 3

| graph | n | variant | valid | conflicts | extra spills | generations | s/run |
|---|---|---|---|---|---|---|---|
| sparse | 60 | default | 5/5 | 0.0 | +0.6 | 207 | 10.8 |
| sparse | 60 | mutation 1/n | 5/5 | 0.0 | +0.6 | 207 | 9.8 |
| sparse | 60 | mutation 1/n + per-vertex merge | 5/5 | 0.0 | +0.6 | 207 | 10.6 |
| sparse | 100 | default | 5/5 | 0.0 | +1.4 | 261 | 17.2 |
| sparse | 100 | mutation 1/n | 5/5 | 0.0 | +1.4 | 261 | 11.8 |
| sparse | 100 | mutation 1/n + per-vertex merge | 5/5 | 0.0 | +1.4 | 261 | 16.9 |
| sparse | 200 | default | 5/5 | 0.0 | +4.4 | 283 | 21.9 |
| sparse | 200 | mutation 1/n | 5/5 | 0.0 | +4.4 | 283 | 25.1 |
| sparse | 200 | mutation 1/n + per-vertex merge | 5/5 | 0.0 | +4.4 | 283 | 23.9 |
