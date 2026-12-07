# Paper Context — Figure 1
- **Paper**: Neo: Real-Time On-Device 3D Gaussian Splatting with Reuse-and-Update Sorting Acceleration
- **Venue**: asplos 2026
- **PDF**: `pdf/asplos/asplos26_neo.pdf`

## Caption
> Figure 1. Reuse opportunities in the sorting stage of 3D Gaussian Splatting (3DGS) inference. The figure illustrates how the Gaussian order across three consecutive frames (F1, F2, and F3) exhibits significant temporal similarities. This redundancy enables Neo’s reuse-and-update sorting mechanism to minimize redundant sorting computations, improving efficiency in real-time rendering.

## Citing Paragraphs in Paper
- **[p.2]** Inspired by this insight, this paper proposes Neo by jointly designing ①reuse-and-update sorting mechanism that ex- ploits temporal redundancy in Gaussian ordering, and ②a hardware-accelerated sorting pipeline for on-device 3DGS rendering. Figure 1 depicts the reuse opportunities that form the basis of the proposed reuse-and-update sorting mecha- nism. In designing Neo, we identify the following challenges:
