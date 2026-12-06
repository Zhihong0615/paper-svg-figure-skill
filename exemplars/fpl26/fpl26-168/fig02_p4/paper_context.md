# Paper Context — Figure 2
- **Paper**: Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-168.pdf`

## Caption
> Fig. 2. Physical DFX and its simulation mapping, drawn as the same picture. (a) On hardware, the PS runs the Python/PYNQ application while recon- figurable modules eject and insert at fixed partition slots on the decoupled static fabric. (b) In simulation the structure is mirrored: the fabric becomes the single persistent cocotb/static Verilator process (the Python test drives it in-process via VPI), each partition slot becomes a DPI-bridge stub, and each RM becomes an OS process (gaussian3x3.v, sobel_mag.v) that the framework kills and restarts behind the bridge—so an RM swap is a process swap while the static region keeps running (mechanism detailed in Sections IV-D–IV-F).

## Citing Paragraphs in Paper
- **[p.4]** The simulation consists of N+1 cooperating OS processes for a design with N reconfigurable partitions, as illustrated in Fig. 2:
