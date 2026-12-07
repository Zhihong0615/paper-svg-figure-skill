# Paper Context — Figure 4
- **Paper**: DiTile-DGNN: An Efficient Accelerator for Distributed Dynamic Graph Neural Network Inference
- **Venue**: isca 2025
- **PDF**: `pdf/isca/isca25_ditile_dgnn.pdf`

## Caption
> Figure 4: An example of workload balance optimization. subgraphs can be modeled by the Equation 16. ⌈𝑇 number of groups into which the T snapshots are divided, where each group contains 𝑃𝑠snapshots. 𝑅𝑒𝑐𝑜𝑚𝑚= 𝛼× {⌈𝑇

## Citing Paragraphs in Paper
- **[p.6]** 𝐴), as shown in Figure 4, is determined by its receptive field. Specifically, according to Equation 17, it can be formulated as 2× 𝑁1(𝑣1
- **[p.7]** Once the workloads for all vertices are computed, they are sorted in descending order to prioritize vertices with higher computational demands for allocation. For example, as shown in Figure 4, the workloads for all vertices are sorted in descending order as follows: 𝑣𝑙𝑜𝑎𝑑(𝐶) = 34, 𝑣𝑙𝑜𝑎𝑑(𝐴) = 32, 𝑣𝑙𝑜𝑎𝑑(𝐸) = 24, 𝑣𝑙𝑜𝑎𝑑(𝐹) = 20, 𝑣𝑙𝑜𝑎𝑑(𝐵) = 19, 𝑣𝑙𝑜𝑎𝑑(𝐷) = 16, 𝑣𝑙𝑜𝑎𝑑(𝐺) = 6. The sorting algorithm ensures an even distribution of vertices across tiles. The sorted workloads are then allocated to distributed tiles using a round- robin method (line 10), effectively balancing the workloads across tiles. This process simultaneously divides the vertices into load- balanced groups(𝐵𝐷𝑊), where each group contains 𝑃𝑠snapshots, and each snapshot comprises 𝑃𝑣vertices. For instance, with the parallel strategy where each group consists of two snapshots and each snapshot contains four vertices, the load-balanced groups are divided as follows: 𝐵𝐷𝑊{1,2,3,4}, as shown in Figure 4.
