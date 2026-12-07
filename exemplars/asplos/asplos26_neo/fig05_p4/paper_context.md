# Paper Context — Figure 5
- **Paper**: Neo: Real-Time On-Device 3D Gaussian Splatting with Reuse-and-Update Sorting Acceleration
- **Venue**: asplos 2026
- **PDF**: `pdf/asplos/asplos26_neo.pdf`

## Caption
> Figure 5. DRAM traffic (GB) required for rendering 60 frames and breakdown of memory bandwidth consumption across 3DGS pipeline stages.

## Citing Paragraphs in Paper
- **[p.5]** Bandwidth breakdown. To further investigate the sources of bandwidth usage, we perform an analysis of bandwidth consumption in high-resolution 3DGS. Figure 5 presents the DRAM traffic (GB) required to render 60 frames and its break- down for the GPU-based 3DGS and GSCore across different resolutions. In both systems, the results show that the sorting stage dominates bandwidth consumption, accounting for up to 90.8% on the GPU and 69.3% on GSCore. GSCore achieves a noticeable reduction in memory requirements for 3DGS rendering. However, it still requires an average bandwidth of 60.7 GB/s and 80.0 GB/s in FHD and QHD resolutions, respec- tively. This high bandwidth demand limits the availability of high-resolution 3DGS rendering in on-device AR/VR sys- tems, whose practical DRAM bandwidths range from 17.8 GB/s to 59.7 GB/s [22, 31, 48, 50, 53–55, 70]. These findings highlight the need to optimize the sorting stage, which is the major bandwidth bottleneck in the 3DGS pipeline, to realize high-resolution and low-latency on-device 3DGS systems.
- **[p.17]** After running scripts, the artifact generates a summary under /mnt/output/summary with the expected results: ◦Figure 5 - figure_5_3dgs.pdf
