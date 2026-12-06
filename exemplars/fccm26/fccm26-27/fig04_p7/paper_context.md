# Paper Context — Figure 4
- **Paper**: AIE4ML: An End-to-End Framework for Compiling Neural Networks for the Next Generation of AMD AI Engines
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-27.pdf`

## Caption
> Fig. 4. Scaling of a single linear layer (including bias and ReLU) across increasing AIE tiles. Red dashed lines mark maximum utilization at 296 of 304 tiles (97.4% utilization).

## Citing Paragraphs in Paper
- **[p.7]** We further evaluate the scalability of AIE4ML across the full AIE-ML array. We take a single linear layer (including bias and ReLU) and scale it from a single AIE tile to the full array for each input datatype configuration in Table II: i8×i8, i16×i8, and i16×i16, distributed across varying cascade lengths and counts. The input size is increased proportionally with the number of AIE tiles. All data movement, including memory tile communication and data reordering, is handled entirely on-chip without PL involvement. Figure 4 reports absolute throughput as the number of AIE tiles increases. To evaluate scaling efficiency, we compare these values to the single-tile kernel from Table II. Given sufficient input size, AIE4ML achieves near-ideal scaling across all three precisions, 97.3%, 98.6%, and 97.1% for i8×i8, i16×i8, and i16×i16, respectively. We highlight that AIE4ML can utilize up to 296 of 304 AIE tiles on the device (97.4% spatial utilization), indicated by the red dashed lines in the figure. To contextualize these scaling results relative to the hardware peak, we additionally evaluate AIE4ML under a GEMM- only workload at full array utilization. In this configuration, AIE4ML sustains 160 TOPS, corresponding to 82.2% of the theoretical INT8 peak of the AIE-ML device. Taken together, these results show that compute-bound configurations remain
