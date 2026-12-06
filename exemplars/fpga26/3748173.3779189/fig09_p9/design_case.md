# Design Case — 3748173.3779189 / fig09_p9.png

- **Paper**: 3748173.3779189 (`fpga26`)
- **Replica Source**: `draw.py` → `replica.svg`
- **Verification Metrics**: `ink_iou = 0.9133`, `MAE = 8.86`, `Match(≤30) = 90.49%`

## Source Context & Caption

# Paper Context — Figure 9
- **Paper**: 3748173.3779189
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/3748173.3779189.pdf`

## Caption
> Figure 9: Resource consumption and layout on XCZU2CG/EG.

## Citing Paragraphs in Paper
- **[p.7]** AXPY Result Offloading: Unlike DOT mode, where partial sums are accumulated along the P cascade path and flow out through the top DSP element of the chain, AXPY mode produces two inde- pendent results per DSP that cannot be merged across the chain. A straightforward solution is to directly fetch outputs from every DSP’s P port, but this would create prohibitively high fanout. More- over, the parallel outputs of the AXPY results must be serialized before being sent to the scalar engine. To avoid excessive LUT-based multiplexing for serialization, we adopt a three-level serialization as shown in Fig.5F. We first reuse the P cascade path for data of- floading 8 . By disabling the post-adder (setting the W, X, and Y multiplexers to zero) and enabling the Z multiplexer to select only the cascaded P input, we form a clean offloading path that shifts the AXPY results upward through the chain, one element at a time, to the top DSP. This produces a burst of 16 elements per chain (with 16 chains in total) once AXPY accumulation completes. However, caching such a wide-bus, shallow-burst output is still inefficient. To further serialize, we repurpose the first-level reduction DSPs to convert the 16 sets of length=16 bursts into 8 sets of length=32 bursts. We then employ the SRLC32E shift-register primitive, which first stores the offloaded AXPY results from the reduction DSP, and then uses the CLB F7/F8/F9 multiplexers to perform serialization to finally produce a fully serialized stream of 256 AXPY outputs for subsequent computation. These components are entirely within a single CLB with minimum net or logic delay, making it fully capable of operating at doubled clock rate. Such approach requires only 32 CLBs in total, and the entire offloading process takes just 16 slow-clock cycles, negligible to overall runtime. Table.3 compares existing GEMV engine designs. We achieve the highest MAC den- sity, 2× at KV8 precision and 4× at W4 precision, while using the fewest DSPs. The additional LUT and FF usage in the bracket (wkv process module listed in Fig.9) comes from precision switching and systolic flip-flops, which is shared across multiple GEMV engines.
- **[p.9]** We deploy Hummingbird+ on both XCZU2CG/3EG with different to- ken parallelism according to the on-chip resources. The XCZU2CG (47K LUT, 240 DSP) can host 2 token processors, while the XCZU3EG (70K LUT, 360 DSP) can host 4. Each processor requires one scalar engine (7 DSP) and access to a GEMV engine. A single GEMV engine consumes 140 DSP and operates at double data rate (parallelism M=2), so it time-multiplexes to provide 2 virtual single-token GEMV instances. Hence we instantiate: (1) XCZU2CG: 2 token processors ⇒2 scalar engines and 1 GEMV engine. (2) XCZU3EG: 4 token processors ⇒4 scalar engines and 2 GEMV engines. The re- source consumption breakdown of both designs are shown in Fig. 9. Hummingbird+ targets the lowest-end product tier among ex- isting LLM accelerators, and our design pushes the resource utilization of these two chips to their limits. In Fig.9, the yellow region highlights the logic resources for MIG.

## Adaptation Guide
Inspect top-level `PALETTE`, `FONTS`, and `LAYOUT` constants in `draw.py` to adapt this vector layout to your own paper.
