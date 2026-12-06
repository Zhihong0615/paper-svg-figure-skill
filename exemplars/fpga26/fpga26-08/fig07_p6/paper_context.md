# Paper Context — Figure 7
- **Paper**: Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-08.pdf`

## Caption
> Figure 7: Skip. This circuit anticipates incoming control to- kens (without payload) by emitting fresh tokens when the condition is true; in such cases, the corresponding tokens arriving from the top are later discarded.

## Citing Paragraphs in Paper
- **[p.5]** Figure 5: Circuit to Enforce a Potential Dependency. Example shown for two memory operations in the same basic block with 𝑁= 3. For each edge of the memory dependency graph, this circuit is inserted between the predecessor memory op- eration Pred Mem and the successor Succ Mem. The three subcomponents inside the Skip block are shown in Fig. 7.
- **[p.5]** the bottom, correctness would be guaranteed: the 𝑁joined comple- tion signals would indicate that the last 𝑁instances of the predeces- sor have completed; since the Join at the top ensures that no more than 𝑁predecessor instances can still be in flight, all predecessors would be complete and it would be safe to execute the successor. However, we do not want to wait unless it is strictly necessary. This optimization is implemented by the circuit in Figure 7, where the tokens from the Address Comparators, when true and thus indicating lack of dependence, cause fresh tokens to be sent imme- diately to the Join, bypassing the completion of the corresponding noncolliding predecessor access. The eventual completion token still arrives and must be disposed of properly in a Sink through the Branch. Conversely, if token from the comparisons is false, no fresh token can be inserted; in this case, the actual Done token must be propagated to the Join and waited for, thereby truly sequentializing the accesses.
