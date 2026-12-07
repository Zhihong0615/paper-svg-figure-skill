# Paper Context — Figure 7
- **Paper**: Neo: Real-Time On-Device 3D Gaussian Splatting with Reuse-and-Update Sorting Acceleration
- **Venue**: asplos 2026
- **PDF**: `pdf/asplos/asplos26_neo.pdf`

## Caption
> Figure 7. Temporal similarity of sort order per tile.

## Citing Paragraphs in Paper
- **[p.5]** In a second experiment, we measure how the ordering of Gaussians within each tile changes between consecutive frames. Figure 7 illustrates the sorting order differences at the 90th, 95th, and 99th percentiles. Results show that 99% of the sorting order remains largely consistent across consecutive frames. Notably, at the 99th percentile, the Gaussian with the greatest shift moves only 31 positions from its original location, a negligible deviation given that each tile contains thousands of Gaussians. Extending from the Gaussian reten- tion observed in Figure 6, this result further substantiates the opportunity to leverage temporal similarity between frames to mitigate redundant updates in the Gaussian table.
