# Paper Context — Figure 4
- **Paper**: I/O Analysis is All You Need: An I/O Analysis for Long-Sequence Attention
- **Venue**: asplos 2026
- **PDF**: `pdf/asplos/asplos26_attenio.pdf`

## Caption
> Figure 4. CDAG of a tall-and-skinny MMM with optimized scheduling to minimize I/O operations. Red pebbles indicate data elements resident in on-chip fast memory. The red frame in matrix 𝐶delineates the current subcomputation 𝑉𝑟.

## Citing Paragraphs in Paper
- **[p.6]** Attainability of the I/O Lower Bound. Figure 4 de- picts a tall-and-skinny MMM scheduling that aligns with the analysis of the I/O lower bound. This scheduling provides a concrete illustration of how immediate and future reuse can be maximized in practice. The tall-and-skinny matrices 𝐴 and 𝐵are tiled into blocks of size a×𝑑and b×𝑑, respectively. Initially, a𝑑elements of matrix 𝐴and b𝑑elements of matrix 𝐵are loaded into the on-chip fast memory with red pebbles. To maximize immediate reuse, the entire tall-and-skinny MMM CDAG is partitioned into 𝑁2𝑑
- **[p.7]** To minimize I/O operations in tall-and-skinny MMM, we need to determine the tiling sizes a and b to maximize 𝜌𝑟 while considering the capacity constraint of the fast memory. As shown in Figure 4, in order to execute 𝑉𝑟, at most a𝑑+ b𝑑+ ab vertices can be placed in red pebbles concurrently. Thus, we have:
