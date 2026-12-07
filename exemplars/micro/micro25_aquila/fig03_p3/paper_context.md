# Paper Context — Figure 3
- **Paper**: Rethinking Tiling and Dataflow for SpMM Acceleration: A Graph Transformation Framework
- **Venue**: micro 2025
- **PDF**: `pdf/micro/micro25_aquila.pdf`

## Caption
> Figure 3: Graph interpretation of SpMM dataflows. with diverse sparsity and dimensions. We measure how often rows of 𝐵and 𝐶are reused after being fetched on-chip (tile size 64 × 64), spanning five state-of-the-art SpMM accelerators. As shown in Fig- ure 2, the average reuse is 39.9%, with up to ≈92% of potential reuse unexploited in some cases, underscoring the need for new reuse-optimized execution strategies.

## Citing Paragraphs in Paper
- **[p.3]** Traditional matrix representations of SpMM impose a rigid struc- ture on scheduling nonzero elements following row- or column- wise coordinate traversal, where the sparsity patterns are over- looked. Instead, we leverage a graph abstraction that preserves the mathematical semantics of SpMM while exposing sparsity through connectivity. As shown in Figure 3, we reinterpret the SpMM kernel 𝐶= 𝐴× 𝐵as a directed graph 𝐺= (𝑉, 𝐸), where each nonzero
