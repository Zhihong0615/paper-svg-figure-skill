# Paper Context — Figure 4
- **Paper**: NELSSA: A GPU-PNM Heterogeneous System for Mixed-Length LLM Serving via Length-based Request Placement
- **Venue**: micro 2026
- **PDF**: `pdf/micro/micro26_nelssa.pdf`

## Caption
> Fig. 4. Overall architecture of NELSSA.

## Citing Paragraphs in Paper
- **[p.5]** • GPU–PNM heterogeneous system architecture (Sec- tion V): realizes both mechanisms on real PNM hardware within an end-to-end integrated serving stack. The overall system architecture is illustrated in Figure 4.
- **[p.7]** The length-based routing and background migration mech- anisms in Section IV presuppose tight GPU–PNM interaction, and this section presents the architecture that makes them practically realizable. Building on prefill-decode disaggrega- tion [60], [61]—a direction widely adopted in recent LLM serving systems—NELSSA introduces a disaggregated hybrid architecture that further separates long-context workloads onto a dedicated high-capacity memory tier, addressing the decode attention capacity bottleneck that prefill-decode separation alone cannot resolve (Figure 4(b)).
