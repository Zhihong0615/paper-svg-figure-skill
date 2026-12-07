# Paper Context — Figure 1
- **Paper**: DX100: A Programmable Data Access Accelerator for Indirection
- **Venue**: isca 2025
- **PDF**: `pdf/isca/isca25_dx100.pdf`

## Caption
> Figure 1: (a) DDR4 DRAM organization, (b) memory access reordering technique for improving row buffer hit rate.

## Citing Paragraphs in Paper
- **[p.2]** Memory access patterns play a crucial role in bandwidth utilization due to the organization and timing constraints of DRAM. Figure 1 (a) illustrates the DRAM organization of DDR4 technology. Memory addresses are distributed across multiple channels, ranks, four bank groups, and four banks. Each bank consists of 2D DRAM arrays arranged in rows and columns of DRAM cells. This hierarchical organization allows channels, ranks, bank groups, and banks to process different DRAM requests independently. Such parallelism is essential for fully utilizing DRAM bandwidth.
- **[p.2]** To improve the row buffer hit rate, memory controllers often reorder the outstanding memory accesses as shown in Figure 1 (b). Both accesses targeting the blue row are issued first (A[B[1], A[B[4]). Typically, this reordering is constrained to a window of 32 to 128 accesses to balance hardware cost and complexity. This win- dow size is not enough for applications with indirect memory access and higher sparsity, leading to lower bandwidth utilization. DX100 architecture and programming model provide memory-bound ap- plications the opportunity to offload bulk memory accesses to an accelerator, increasing the reordering window to up to 16K accesses.
