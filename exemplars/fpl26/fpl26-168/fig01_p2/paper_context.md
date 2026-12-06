# Paper Context — Figure 1
- **Paper**: Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-168.pdf`

## Caption
> Fig. 1. Configuration options: (1) a single reconfigurable partition, (2) independent partitions with no inter-partition communication, (3) partitions chained through an AXI4-Stream switch.

## Citing Paragraphs in Paper
- **[p.3]** From the YAML configuration, Cocotb-PYNQ-PR gener- ates a DFX overlay in which each reconfigurable partition is paired with its own AXI DMA and DFX decoupler. The per-partition DMA provides a dedicated path for moving data between programmable logic and memory, allowing each reconfigurable module to be exercised and controlled indepen- dently at runtime. The decoupler is placed between the static logic and the reconfigurable partition so that signal interfaces can be safely isolated during partial reconfiguration, prevent- ing invalid transactions or transient communication while a new module is being loaded. Fig. 1 illustrates the supported connection configurations: a single reconfigurable partition, multiple partitions with no inter-partition communication, and data exchange between partitions through an AXI4-Stream switch.
- **[p.6]** top: sobel_mag_top The axis_switch flag tells the framework to generate the AXI4-Stream switch (Fig. 1), enabling ol.chain() to route rp0’s output into rp1 at runtime.
- **[p.7]** The single-frame number in Fig. 4 is an aggregate of three underlying costs: the one-time Verilator compilation of the static region and RM binaries, the per-cycle DPI boundary traffic during the frame itself, and the cost of each pr_download when the chain changes mid-test. We characterise each below on four bundled example designs (Ta- ble I) that instantiate the connection configurations of Fig. 1: axi_pr and switch_pr are single-partition designs, while dual_dma_pr realises the no-inter-communication config and stream_pr chains two partitions over AXI-Stream. The vision pipeline (Fig. 4) is the same switch configuration at
- **[p.7]** TABLE I BUNDLED EXAMPLE DESIGNS SPANNING THE FIG. 1 TOPOLOGIES, WITH
