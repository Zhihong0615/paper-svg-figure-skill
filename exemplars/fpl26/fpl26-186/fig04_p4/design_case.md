# Design Case — fpl26-186 / fig04_p4.png

- **Paper**: NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference (`fpl26`)
- **Replica Source**: `draw.py` → `replica.svg`
- **Verification Metrics**: `ink_iou = 0.9941`, `MAE = 4.63`, `Match(≤30) = 96.58%`

## Source Context & Caption

# Paper Context — Figure 4
- **Paper**: NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-186.pdf`

## Caption
> Fig. 4: Overview of the two-round FPGA-aware DSE. Round 1 selects the best crossbar sizes based on EDAP. Round 2 sweeps IMC area budget on a fixed FPGA grid, balancing the DL throughput and flexibility. the configuration chain. This localized configuration logic uses the standard bitstream to program the ReRAM cells, ensuring that the weights and ACAM thresholds are loaded seamlessly as part of the overall chip configuration process. Consequently, this approach requires no invasive changes to the global FPGA configuration circuit or the conventional bitstream generation toolchain. Programming ReRAM cells also requires voltages and precise compliance currents that exceed the nominal FPGA core logic voltage. Consequently, integrating these macros requires dedicated internal power rails to support the programming phase. A detailed physical design and evaluation of this power delivery network, however, remain beyond the scope of this paper.

## Citing Paragraphs in Paper
- **[p.4]** We perform an FPGA-aware DSE to find the IMC configu- ration that best balances DL performance and FPGA flexibility. The DSE varies two inputs, the IMC crossbar size (R×C) and the fraction of FPGA area allocated to IMC blocks, and evaluates efficiency, throughput, and architectural flexibility. We organize the DSE into two sequential rounds as shown in Fig. 4, where Round 1 selects the crossbar size and Round 2 sweeps the area budget.

## Adaptation Guide
Inspect top-level `PALETTE`, `FONTS`, and `LAYOUT` constants in `draw.py` to adapt this vector layout to your own paper.
