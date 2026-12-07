# Paper Context — Figure 3
- **Paper**: Multi-Dimensional Vector ISA Extension for Mobile In-Cache Computing
- **Venue**: hpca 2025
- **PDF**: `pdf/hpca/hpca25_mve.pdf`

## Caption
> Fig. 3. loading from (a) 2D memory layout to (b) 3D logical registers, mapped to (c) the SIMD lanes of flattened-out physical registers by MVE controller.

## Citing Paragraphs in Paper
- **[p.4]** As an example, a typical pattern employed in the Intrapic- ture Prediction kernel of image and video coding [83] is shown in Figure 3. This kernel needs a 3D strided vector load with S0 = 1, S1 = 0, and S2 = 3. The input data is located in a 2D data structure but is loaded into a 3D logical register for the actual computation. The strided vector load instruction encodes data loading from 2D to 3D along with the replication in a single instruction. The stride S1 = 0 facilitates the replication of each element in an input data row to an entire column in the 3D logical register. The figure further shows a flattened-out data mapping from a 3D logical register representation to different SIMD lanes of a physical register.
- **[p.4]** Fig. 3. Strided memory access example of Intrapicture Prediction kernel: loading from (a) 2D memory layout to (b) 3D logical registers, mapped to (c) the SIMD lanes of flattened-out physical registers by MVE controller.
