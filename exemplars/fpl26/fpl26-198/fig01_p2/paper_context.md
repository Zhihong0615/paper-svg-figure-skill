# Paper Context — Figure 1
- **Paper**: DGNNFlow: A Streaming Dataflow Architecture for Real-Time Edge-based Dynamic GNN Inference in HL-LHC Trigger Systems
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-198.pdf`

## Caption
> Fig. 1. MET resolutions with Dynamic GNN vs. traditional PUPPI algorithm (bin center = bin of MET values where corresponding resolution is computed, lower resolution = higher similarity between true and reconstructed values, perp and par = MET vector’s perpendicular and parallel components)

## Citing Paragraphs in Paper
- **[p.2]** We trained a novel EdgeConv-based Dynamic GNN for next-generation L1T system to perform regression of total missing transverse energy (MET) sum (an important quantity that estimates momentum scale and imbalance of particle interactions in collision events but suffers from accumulating effects of detector noise, acceptance gaps, etc). Our new GNN solution, the L1DeepMETv2 model, utilized graph approach (with nodes as particles and edges as their relationships) and exploited interdependencies between particles reconstructed by L1T. As in Fig. 1, our approach allowed MET resolu- tion enhancement in MET vector’s perpendicular component with respect to traditional PUPPI algorithm (which computed fixed, local weights per particle simply based on neighbors, according to [5]). With ultra-low-latency goal of 12.5 µs for deployment by 2030, this demands iterative research to achieve the desired dynamic GNN inference.
