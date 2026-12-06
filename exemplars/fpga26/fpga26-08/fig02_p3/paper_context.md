# Paper Context — Figure 2
- **Paper**: Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-08.pdf`

## Caption
> Figure 2: Respecting Memory Dependencies. (a) Naive, incorrect approach: connecting dependent memory operators directly to the memory controller may execute accesses in an incorrect order. (b) Classic LSQ-based approach: routing memory accesses through an LSQ ensures correct ordering and is the traditional solution we aim to improve upon. (c) Sequentialization via completion signals: an approach is to enforce ordering by gating the successor’s address with the predecessor’s completion signal; however, since the number of executions of predecessors and successors may not always match, fast token delivery (FTD) is required to prevent deadlocks. (d) Our proposed method: Similar to (c), but selectively skips waiting when possible; to determine whether the wait can be omitted, we dynamically compare the addresses of the two memory accesses.

## Citing Paragraphs in Paper
- (No additional citing paragraphs found outside caption.)
