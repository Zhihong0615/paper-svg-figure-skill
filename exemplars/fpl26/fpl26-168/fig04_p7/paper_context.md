# Paper Context — Figure 4
- **Paper**: Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-168.pdf`

## Caption
> Fig. 4. Full Vivado DFX build (with phase breakdown) vs. a single-frame Verilator simulation (40 s compile + one 29 s frame at 320×480).

## Citing Paragraphs in Paper
- **[p.7]** Fig. 4 compares the wall-clock time for a single Verilator simulation frame against the full Vivado DFX build for both target boards. The Verilator binary compiles in 40 s (a one- time cost), and each 320×480 frame takes an average of 29 s to simulate through the two-stage filter chain. A first-frame result is therefore available in about 69 s. By contrast, the Vivado build—including synthesis of all module variants, im- plementation of the base design and each child configuration, and bitstream export—takes 19.6 min on the Z1 and 30.9 min on the KV260. Against the time to first result (the one-time 40 s Verilator compile plus one 29 s frame, ≈69 s) this is a 17× speedup on the Z1 and 27× on the KV260; measured against the marginal per-frame cost alone (29 s) the ratio rises to 40.6× and 63.9×.
- **[p.7]** The single-frame number in Fig. 4 is an aggregate of three underlying costs: the one-time Verilator compilation of the static region and RM binaries, the per-cycle DPI boundary traffic during the frame itself, and the cost of each pr_download when the chain changes mid-test. We characterise each below on four bundled example designs (Ta- ble I) that instantiate the connection configurations of Fig. 1: axi_pr and switch_pr are single-partition designs, while dual_dma_pr realises the no-inter-communication config and stream_pr chains two partitions over AXI-Stream. The vision pipeline (Fig. 4) is the same switch configuration at
