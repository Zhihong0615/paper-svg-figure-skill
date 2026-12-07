# Paper Context — Figure 2
- **Paper**: Multi-Dimensional Vector ISA Extension for Mobile In-Cache Computing
- **Venue**: hpca 2025
- **PDF**: `pdf/hpca/hpca25_mve.pdf`

## Caption
> Fig. 2. (a) MVE operates on N long-vector in-cache registers. (b) In-cache data elements and SIMD lanes use the vertical data layout of bit-lines. (c) An in-cache physical register spans all compute-capable SRAM arrays.

## Citing Paragraphs in Paper
- **[p.3]** Figure 2 shows the data layout of vector registers in the cache: (a) MVE supports N Physical Registers (PR0 to PRN−1). (b) Internally, data elements of a physical register are transposed and placed vertically in a bitline to support bit- serial In-SRAM operations. Thus, an SRAM array with 256
- **[p.6]** Register Count. While conventional architectures define a constant number of PRs, MVE PRs are limited by the number of word-lines (256) and the width of live PRs (Figure 2(b)). To simplify register allocation, we employ a single data width for a kernel. Using Liveness Analysis [32], compiler detects the widest PR width of a kernel and injects a config instruction (Table II) to set the PR width as a control register. MVE controller maps the PRs to the word-lines using this CR.
