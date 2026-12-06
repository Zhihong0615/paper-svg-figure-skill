# Paper Context — Figure 1
- **Paper**: The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-354.pdf`

## Caption
> Fig. 1. AIE array architecture in the XDNA2 NPU devices.

## Citing Paragraphs in Paper
- **[p.2]** The AMD AIE array is a two-dimensional grid of different types of tiles with a flexible interconnect fabric between them. Each compute tile consists of a very-long instruction word (VLIW) vector processor core, local memory, and an interconnect management unit. The VLIW core can execute 7 concurrent operations: two vector loads, one vector store, one operation on a vector processing unit that supports single-instruction multiple-data (SIMD) execution, and two operations on a scalar processing unit [6]. In the Versal adaptive SoCs, the AIE array is tightly integrated with an FPGA fabric, general-purpose Arm Contex cores, and a hardened system-level NoC that connects all SoC components and provide high-bandwidth access to external interfaces [7]. This device combines two forms of spatial computing fabric: the AIE array for high-performance arithmetic-dense workload components and the FPGA fabric for control logic, pre/post-processing, and custom compute units. The AMD XDNA NPU architecture adopts a scaled-down version of the AIE array for its consumer class CPU products [1]. In particular, the second-generation XDNA2 NPU used in this work comprises a 6 × 8 array. Fig. 1 illustrates the NPU AIE array, including a row of memory tiles that provide 512 KB of scratchpad storage (8× larger than the local memories in compute tiles) without any compute, and a row of shim tiles that interface with external memory.
