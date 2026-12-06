# Paper Context — Figure 7
- **Paper**: Design Rules for Extreme-Edge Scientific Computing on AI Engines
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-202.pdf`

## Caption
> Fig. 7. Latency overhead of crossing the AIE-PL boundary. Each experiment has the same dense model with 16 equal layers, always 8 layers in AIE and 8 layers in the PL, varying only the number of crossings. The gradient of the line fit to total latency suggests a latency overhead of 3.9% per crossing.

## Citing Paragraphs in Paper
- **[p.8]** The results in Fig. 7 show a strong linear trend with R2=0.98, indicating that our experiment isolates the latency penalty of crossing the boundary. For every workload, each additional crossing contributes a latency overhead of approx- imately 3.9% relative to the baseline case of two crossings (input and output only). This result provides a quantitative penalty term that any designer considering a PL-AIE split should incorporate into the mapping decision.
