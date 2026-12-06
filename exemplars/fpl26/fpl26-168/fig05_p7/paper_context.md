# Paper Context — Figure 5
- **Paper**: Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-168.pdf`

## Caption
> Fig. 5. medians; the ≈18× gap holds on all four. (b) pooled CDFs over 6,000 swaps; medians 5.70 ms (process) and 0.31 ms (library).

## Citing Paragraphs in Paper
- **[p.7]** Swap mechanism cost: The default process path repeats four OS-level phases at every swap: the old RM exits, fork+execve launches the new one, the Verilator runtime initializes, and the new process re-maps the shared-memory channel and DPI bindings. The library path keeps the per- sistent RM host process—and with it the shared-memory channel, the DPI bridge, and the barrier participants—in place; only the RM symbols are unbound and re-bound via dlclose+dlopen. Over 6,000 simulated swaps across four designs (Fig. 5), all measured with the tightened 100 µs poll, the gap is consistent per-example—process swaps cluster near 5.7 ms, library swaps near 0.3 ms—and the pooled distribu- tions are fully separated, with median wall-clock falling from 5.70 ms to 0.31 ms, an 18× reduction. The structured tracer of Section IV-G revealed that the original 10 ms control-mailbox poll dominated the pre-tightening median (≈90%) on both paths; tightening it to 100 µs exposed the true mechanism cost, leaving the process path at its irreducible fork/execve floor and the library path within the simulated-cycle floor of the protocol.
- **[p.7]** Fig. 5. Per-swap latency: process (•) vs. library (■) swap. (a) per-design medians; the ≈18× gap holds on all four. (b) pooled CDFs over 6,000 swaps; medians 5.70 ms (process) and 0.31 ms (library).
