# Paper Context — Figure 7
- **Paper**: The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-354.pdf`

## Caption
> Fig. 7. Placement time vs. netlist size (number of logical cores + number of nets) of the benchmarks that complete within a 1 hour timeout.

## Citing Paragraphs in Paper
- **[p.8]** highest success rate among our placers. We study scalability of the algorithms by varying netlist size. Another scalability study would be to vary the AIE array size, but we leave this for future work. As shown in Fig. 7, both the joint placement and routing MILP and SA with a cost function based on MILP routing (SA+MILP) algorithms explode in runtime as the netlist grows. For the joint place and route MILP, this stems from the large number of integer variables and constraints. For SA+MILP, the MILP router is too slow to evaluate the high volume of perturbations SA requires. The LSMO placer tames runtime by giving up global optimality and only focusing on a small region of the solution space; although the MILP router is again used as an inner loop as in SA+MILP, fewer moves are needed due to the superior moves proposed by the MILP oracle. However, LSMO still faces exponential complexity, preventing it from scaling effectively to the largest designs where SA+BB and SA+BBCG remain better options.
