# Paper Context — Figure 3
- **Paper**: FPGA Acceleration of Fully Homomorphic Encryption with Adaptive Key Switching
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-180.pdf`

## Caption
> Fig. 3. (a) Overall architecture of the accelerator; (b) Architecture of the compute array. Each core supports three-operand instructions (add, multiply, or MAC). Only two inputs are shown for simplicity. The third operand is maintained in an additional 64-bit register.

## Citing Paragraphs in Paper
- **[p.5]** The overall architecture of the proposed accelerator with the HBM subsystem is shown in Fig. 3(a). The accelerator mainly consists of a compute array, a scratchpad, a permute unit, and a datapath scheduler. The architecture supports adaptive parallelism for both KLSS and regular execution by config- uring the compute array and permute unit to operate under two parallelism modes. The datapath scheduler orchestrates computation and permutation tasks and determines how to overlap these tasks under different parallelism configurations. In addition, it performs runtime switching between KLSS and HKS based on Ct metadata. The following subsections de- scribe how adaptive computation, permutation, and scheduling are supported in the proposed architecture.
- **[p.5]** Fig. 3(b) shows the compute array with 256 compute units and a register file storing parameters such as the modulus chain. Each compute unit contains two regular cores and one KLSS core. Each regular core has one 32-bit modular multi- plier and adder, while each KLSS core has one 62-bit modular multiplier and adder. Each core supports configurable opera- tions, including modular multiplication, addition/subtraction, and multiply-add. The multiply-add operation is used in inner- product-based primitives (e.g., BConv and KeyInnerProd) and butterfly operations in (i)NTT.
