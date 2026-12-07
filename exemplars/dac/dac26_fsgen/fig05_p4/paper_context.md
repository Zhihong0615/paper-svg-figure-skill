# Paper Context — Figure 5
- **Paper**: FSGen: Agile Fused and Sparse Accelerator Generator with Accurate Power Model for LLM Applications
- **Venue**: dac 2026
- **PDF**: `pdf/dac/dac26_fsgen.pdf`

## Caption
> Figure 5: Design space of networks with a 2×2 PE Array. The space is derived from sparse mappings Φ and sparsity tilings.

## Citing Paragraphs in Paper
- **[p.3]** 4.2.1 Compute-Value Sparse Design Space. Compute-value sparse mappings are mapped into sparse networks. Sparse networks, or crossbars, are configured by the parameters copy c, group g, mul- ticast m, input/output ports i and o, and systolic s. As illustrated in the top right of Fig. 5, c is the fan-in of each input port, g the
- **[p.4]** number of crossbars, m the fan-out of each output port, and s the systolic movement as determined by reuse analysis similar to [9]. Fig. 5 tabulates the space of sparse networks with a 2×2 array. There are two cases for each parameter, i.e., 𝑐,𝑔,𝑠,𝑚= 1 or > 1, 𝑖= 𝑜or 𝑖 > 𝑜. Hence, there are 25 = 32 network topologies for each tensor. Removing invalid and inefficient cases (copy and multicast both greater than one), as shown in Fig. 5, there are a total of 14 net- works: rows (1) are unicast, (2) multicast, and (3) systolic networks; columns (a) are non-sparse cases, (b) single networks, (c) grouped networks, (d) multicast networks, and (e) mixed combinations.
- **[p.6]** Figure 10: Comparison of sparse networks for attention. The design space corresponds to the structures in Fig. 5.
