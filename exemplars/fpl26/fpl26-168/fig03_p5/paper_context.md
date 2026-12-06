# Paper Context — Figure 3
- **Paper**: Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-168.pdf`

## Caption
> Fig. 3. Reconfiguration timeline. The old reconfigurable module (RM) keeps cycling until it exits at a barrier boundary; the static region spin-waits while no RM is present; the new RM then resets and resumes once ready.

## Citing Paragraphs in Paper
- **[p.5]** Because the cocotb process is embedded inside Verilator and cannot itself manage OS processes, overlay.pr_download() uses a cross-process control plane: the Python coroutine posts a request into a dedicated control mailbox, and a control thread in the parent Python process drives the swap while the coroutine keeps the simulation clock advancing. Fig. 3 shows the resulting timeline in three steps:
