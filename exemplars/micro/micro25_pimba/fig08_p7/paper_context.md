# Paper Context — Figure 8
- **Paper**: Pimba: A Processing-in-Memory Acceleration for Post-Transformer Large Language Model Serving
- **Venue**: micro 2025
- **PDF**: `pdf/micro/micro25_pimba.pdf`

## Caption
> Figure 8: P!"#$ accelerator architecture leveraging access interleaving.

## Citing Paragraphs in Paper
- **[p.7]** We propose the access interleaving technique, which maintains the same throughput as per-bank pipelined designs and reduces area overhead by half. The core idea, as illustrated in Figure 8, is to have two memory banks share a single SPU, which alternates between banks in each iteration, enabling continuous data #ow by solving the structural hazard. At a given iteration, SPU reads a sub-chunk from one bank, referred to as the upper bank, to initiate a new com- putation. Simultaneously, the other bank, referred to as the bottom bank, performs a write operation to store the result of a compu- tation initiated several iterations earlier. This alternating pattern is sustained in the next iteration: the upper bank now completes a prior computation by writing its result, while SPU reads a fresh sub-chunk from the bottom bank to begin another computation. Pipeline. As depicted in Figure 8, P!"#$ employs a four-stage pipeline: (1): Fetch the state from DRAM. (2): Compute state decay and the outer product in parallel. (3): Sum the results from Stage 2 to update the state. (4): Perform a dot product between the updated state and 𝑔𝑁while writing the updated state back to DRAM.
