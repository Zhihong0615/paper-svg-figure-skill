# Paper Context — Figure 4
- **Paper**: HACE: HLS-Tool-Agnostic CDFG Extraction from RTL Designs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-10.pdf`

## Caption
> Figure 4: Associating operations with BBs: Example of AG and CFG used as inputs of the algorithm of Step 4 in Section 3.3, and the annotated AG output.

## Citing Paragraphs in Paper
- **[p.6]** We illustrate the procedure in Figure 4. Initially, only the CFG and the BB of the green conditional assignment are known. We start the procedure by labeling the pink unconditional assignment, which has no predecessors, with 𝐵1. The iterative procedure part then visits the orange assignment; as its only predecessor is in 𝐵2, which postdominates itself, we label it with 𝐵2. Finally, the blue assignment has predecessors in 𝐵1 and 𝐵2; their common postdominator is 𝐵3, and we label the assignment as such.
