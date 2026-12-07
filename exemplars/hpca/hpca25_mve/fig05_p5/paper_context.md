# Paper Context — Figure 5
- **Paper**: Multi-Dimensional Vector ISA Extension for Mobile In-Cache Computing
- **Venue**: hpca 2025
- **PDF**: `pdf/hpca/hpca25_mve.pdf`

## Caption
> Fig. 5. Physical SIMD Registers. Efficient dimension-level masked execution masks off leaves under a node in the highest dimension of the tree (iterations of the outer-most loop).

## Citing Paragraphs in Paper
- **[p.5]** MVE supports masked execution using two types of instruc- tions: (a) Conventional Predictated Execution: MVE provides compare operations whose result are stored in the Tag Latch (T) to mask off each SIMD bit-line independently (leaves of dimension tree in Figure 5). (b) Dimension-Level Mask Operations: We observe that most of the data-parallel kernels
- **[p.5]** Fig. 5. MVE Controller maps multi-dimensional logical registers to 1D Physical SIMD Registers. Efficient dimension-level masked execution masks off leaves under a node in the highest dimension of the tree (iterations of the outer-most loop). require coarse-grain masked execution where SIMD lanes corresponding to the outermost loop are masked off (leaves under the orange node [1]). We keep a mask CR that contains one bit for each element of the highest dimension. We set the maximum length of the highest dimension to 256 to limit the mask CR size. Mask values are calculated by the scalar instructions and set in the MVE controller using vector mask instructions, that mask on/off SIMD lanes of a specific ele- ment of the highest dimension. Using conventional predicated execution to implement this semantic requires computing the mask value of each element in the scalar core, storing them to the memory, and loading them to a vector mask register. Dimension-level mask operations are efficient as they do not use In-SRAM physical registers or scalar instructions.
