# Paper Context — Figure 2
- **Paper**: Quality-Preserving Legalization for Analytical Floorplanning
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_floorplan_legalization.pdf`

## Caption
> Figure 2: End-to-end pipeline of our legalization framework, illustrated on bp_fe_top (nangate45). Preprocessing (done once) constructs the mosaic floorplan

## Citing Paragraphs in Paper
- **[p.2]** Given overlapping macro positions from an analytical placer, our framework produces a legal floorplan that preserves both the positions and topology of the original solution (Fig. 2). We require the analytical placer to run on padded macro dimensions that are aware of minimum spacing. We first apply uniform shrinking to the padded dimensions, producing a compact layout suitable for mosaic construction. This layout is partitioned into a mosaic floorplan of macro blocks and filler blocks. The MFTB algorithm then encodes the mosaic floorplan into twin binary trees, fixing the topology. Finally, with the topology fixed, we iteratively optimize macro positions to minimize ℓ2 displacement.
