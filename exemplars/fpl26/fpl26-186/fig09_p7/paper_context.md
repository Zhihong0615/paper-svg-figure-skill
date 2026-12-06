# Paper Context — Figure 9
- **Paper**: NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-186.pdf`

## Caption
> Fig. 9: Block-level energy and area comparison.

## Citing Paragraphs in Paper
- **[p.7]** Table III summarizes the three IMC block configurations. Both proposed configs use R=1024 with a 40-bit data inter- face and 4 ReRAM cells per weight, enabling signed ACAM operations. Azure-Lily uses R=512 with a 16-bit data interface and 1 cell per weight. Fig. 9 compares the energy per VMM operation and the area breakdown of each IMC block. Notably, ADC energy dominates in Azure-Lily, making Proposed-1 and Proposed-2 significantly more energy efficient while providing higher throughput due to their larger crossbar. In contrast, in the proposed designs, ACAM occupies an area comparable to the crossbar, whereas the ADC accounts for about 60% of the block area in Azure-Lily. This result indicates that ACAM provides both better area and energy efficiency than ADCs.
- **[p.7]** additional area and energy savings that may exceed the block- level energy differences shown in Fig. 9. Overall, the proposed configurations deliver a 1.4–1.7× end-to-end speedup across ResNet-9 and VGG-11. Concretely, the CNN energy advan- tage stems from two block-level effects: replacing the ADC with the ACAM cuts the conversion energy by ∼27× (Fig. 9), and folding the activation into the ACAM removes the separate CLB activation pass that Azure-Lily runs after every IMC pass. Together these account for the >30× end-to-end CNN energy efficiency over Azure-Lily.
