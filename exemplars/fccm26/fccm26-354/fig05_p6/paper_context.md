# Paper Context — Figure 5
- **Paper**: The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-354.pdf`

## Caption
> Fig. 5. Example of the LSMO algorithm. Logical cores L1, L2, and L3 are initially placed at physical cores B4, E2, and G4, respectively. The dashed bounding box around each logical core denotes its neighborhood region which constrains the MILP oracle solution space. Dashed arrows indicate the next placement returned by the oracle. Nets are omitted for simplicity.

## Citing Paragraphs in Paper
- **[p.6]** We therefore propose LSMO, a hybrid algorithm combining MILP’s solution quality with local search’s scalability, inspired by [38]. Fig. 5 illustrates the key idea: in each iteration, LSMO “asks the oracle” for the jointly optimal repositioning of all logical cores within local neighborhoods. Specifically: 1 LSMO computes a neighborhood R(l, π) around the current location of each logical core. 2 The joint PnR MILP from Sec. IV is invoked as an oracle, optimizing placement and routing over the restricted search space formed by the union of these neighborhoods. The oracle returns both the optimal (restricted) placement and its associated routing cost. 3 LSMO updates the current placement and records the solution if it improves upon the best found so far.
