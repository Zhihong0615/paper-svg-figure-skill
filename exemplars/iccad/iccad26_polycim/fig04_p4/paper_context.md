# Paper Context — Figure 4
- **Paper**: PolyCIM: Improving Data Reuse in Digital CIM Accelerators with Polyhedral-Based Compilation
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_polycim.pdf`

## Caption
> Figure 4: Example of the iteration space of a 1D convolution scheduled without pre-tiling.

## Citing Paragraphs in Paper
- **[p.4]** 3.3.1 Pre-Tiling Schedule. While affine transformations effectively expose data reuse, they may also significantly expand the iteration space bounding box, introducing invalid iteration points that re- sult in wasted CIM computation cycles. Pre-tiling addresses this by strategically decomposing iteration dimensions before transfor- mation, containing the expansion within manageable bounds. As shown in Fig. 4, directly applying affine scheduling to the Conv1D example without pre-tiling expands the iteration space from its original 2 × 8 × 3 to 2 × 8 × 10, resulting in numerous underutilized or invalid CIM operations after computation mapping. We now formalize the pre-tiling schedule and describe the heuristics that prune its candidate space.
