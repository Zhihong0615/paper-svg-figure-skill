# Paper Context — Figure 5
- **Paper**: SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-18.pdf`

## Caption
> Figure 5: Traditional vs diagonal partitioning buffer element layout.

## Citing Paragraphs in Paper
- **[p.6]** For simplicity, assume that each buffer has one reader and one writer, and each port can access one element in the buffer in a given cycle. Let us take an array of size 𝑃× 𝐷, where 𝑃is the size of the fully partitioned dimensions, and 𝐷is the size of depth-only dimensions. As shown in Fig. 5, the traditional layout for sequential access would be to have 𝑃buffers, each with 𝐷elements, where each buffer is assigned a static 𝑃dimension index and contains all the 𝐷elements for that index. This is helpful because most of the time the index for a given producer or consumer is static and known at compile-time, allowing an accessor to connect to only one port on each buffer. This makes it resource efficient and easy to place and route. However, if we want to access all elements along the 𝐷 dimension for a given 𝑃index, that would take 𝐷cycles because all those elements are in the same buffer.
- **[p.6]** Instead of storing rows horizontally and columns vertically among the buffers, we store them diagonally (elements in the same color as shown in Fig. 5). This allows any row or column to be accessible in a single cycle. As seen in Fig. 5, in the traditional scheme, it is impossible to access the column of (𝑖, 0) elements in the same cycle because they are all stored in the same buffer. With the diagonal partitioning scheme, not only can all (𝑖, 0) elements
