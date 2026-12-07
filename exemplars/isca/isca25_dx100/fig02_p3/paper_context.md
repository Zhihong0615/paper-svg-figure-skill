# Paper Context — Figure 2
- **Paper**: DX100: A Programmable Data Access Accelerator for Indirection
- **Venue**: isca 2025
- **PDF**: `pdf/isca/isca25_dx100.pdf`

## Caption
> Figure 2: (a) DX100 is integrated as a shared memory-mapped accelerator to the system. (b) DX100 architecture.

## Citing Paragraphs in Paper
- **[p.3]** This section delves into the details of DX100 microarchitecture. We provide an overview first, before describing individual func- tional units and system interfaces for the accelerator. DX100 exe- cutes hoisted bulk memory accesses at a granularity of tile (e.g., 16K 4B words). The CPU cores perform all remaining computations. Figure 2 (a) illustrates the placement of the DX100 as a shared ac- celerator within the processor. DX100 is integrated as a modular memory-mapped component within the coherent fabric connected via the network-on-chip to system components, requiring minimal
- **[p.3]** Figure 2 (b) provides a high-level overview of the DX100 ar- chitecture. Scratchpad contains multiple tiles that are the source and destination of DX100 instructions, facilitating communication between functional units and between DX100 and cores. All func- tional units within DX100 operate in TILE granularity (e.g., 16K 4B words). Stream Access performs streaming loads and stores (e.g., B[i]) from the LLC to the Scratchpad. Indirect Access reads in- dex values from the Scratchpad and performs indirect load, store, or RMW (e.g., A[B[i]]) from LLC or memory. Range Fuser com- bines multiple small range loops with few iterations into a single larger loop for efficient bulk access with a large tile size. ALU Unit performs condition calculations and index value transformations. Controller manages the dispatch, issue, and retirement of DX100 instructions. Coherency Agent tracks cached scratchpad data to en- sure coherence. Interface manages DX100 accesses to the cache and memory, as well as core accesses to DX100. Finally, Register File holds scalar values required for loops and ALU operations.
