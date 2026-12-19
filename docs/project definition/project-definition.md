# Project definition: register allocation via graph coloring (evolutionary algorithm)

English transcription of the course PDFs in `docs/project definition/`:
`پروژه درسی.pdf` (definition) and `ورودی_های نمونه پروژه درسی.pdf` (sample inputs).
The "Expected results" table and the "Notes for implementation" section are our own additions, not part of the PDFs.

## Problem

A compiler has **m** free general-purpose registers for turning three-address intermediate code into
low-level assembly. The intermediate code uses **n** variables, and each variable has a live range.
Use an **evolutionary algorithm** to assign variables to registers so that:

1. variables that are live at the same point of the program are in **different registers**, and
2. the **fewest registers** possible are used.

**Hint (from the PDF):** each variable is a node; add an edge between two nodes whose live ranges overlap.
Registers are colors. The task becomes graph coloring with a minimum number of colors.

## Inputs

- **L**: number of lines of intermediate code, numbered 1..L.
- **n**: number of variables, named V1, V2, …, Vn.
- **Live range of each variable**: `Vi: Fi..Ei`, with `∀ 1 ≤ i ≤ n: 1 ≤ Fi < Ei ≤ L`.
  - Each variable has exactly **one** contiguous live range (no split ranges).
  - If the end of one range equals the start of another, they **do not overlap**.
    So `Va` and `Vb` overlap iff `Fa < Eb and Fb < Ea`.
- **m**: number of registers, named R1, R2, …, Rm.
- **EA parameters**: whatever your design needs (population size, generations, rates, …).

## Outputs

- **Yes / No**: whether a valid allocation into the m registers was found.
- If Yes: the **register number assigned to each variable**.
- If Yes: the **number of registers used**.

## Extra credit

**+ Extra 1: graphical display**
- Graphical display of the program's inputs and outputs (e.g. the interference graph colored by register, and/or the live ranges).
- **Convergence plot**: mean and best objective/fitness value for each generation.

**+ Extra 2: handle the "No" case**
- Add a register **R0** to the register set. A variable assigned to R0 is left out of the allocation (it is spilled), so that
  the remaining graph can be colored with R1..Rm. The EA is modified accordingly; presumably the number of spilled variables should be kept small (inferred, the PDF does not say this).

## Sample inputs

| Input | L | n | Live ranges | m |
|---|---|---|---|---|
| 1 | 20 | 9 | V1 1..4, V2 3..6, V3 5..8, V4 7..10, V5 9..12, V6 11..14, V7 13..16, V8 15..18, V9 17..20 | 2 |
| 2 | 10 | 5 | V1 1..10, V2 2..9, V3 3..8, V4 4..7, V5 5..6 | 5, 4 |
| 3 | 12 | 7 | V1 1..2, V2 3..4, V3 9..10, V4 11..12, V5 1..6, V6 7..12, V7 5..8 | 2 |
| 4 | 8 | 4 | V1 2..7, V2 1..4, V3 5..8, V4 3..6 | 3, 2 |

"m: 5, m: 4" means the input is run once with each value.

### Expected results (computed by brute force, not stated in the PDF)

| Input | Interference edges | Min registers (χ) | Answer per m | Min spills to R0 (Extra 2) |
|---|---|---|---|---|
| 1 | path V1–V2–…–V9 | 2 | m=2: **Yes** | 0 |
| 2 | complete graph K5 (all nested) | 5 | m=5: **Yes**; m=4: **No** | m=4: 1 |
| 3 | V1–V5, V2–V5, V5–V7, V7–V6, V6–V3, V6–V4 (a tree) | 2 | m=2: **Yes** | 0 |
| 4 | V1–V2, V1–V3, V1–V4, V2–V4, V3–V4 | 3 | m=3: **Yes**; m=2: **No** | m=2: 1 (V1 or V4) |

## Notes for implementation (our reading)

- The program's input is **live ranges**, not an edge list: build the adjacency matrix from interval overlaps.
- Colors are in 1..m (and 0 = R0 for Extra 2). A solution is valid when no edge has both ends the same color.
- "Yes" = the best individual found has zero conflicts. Registers used = number of distinct colors in it.
