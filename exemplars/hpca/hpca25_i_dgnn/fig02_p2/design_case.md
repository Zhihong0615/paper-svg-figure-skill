# Design Case — hpca25_i_dgnn / fig02_p2.png

- **Paper**: I-DGNN: A Graph Dissimilarity-based Framework for Designing Scalable and Efficient DGNN Accelerators (`hpca 2025`)
- **Replica Source**: `draw.py` → `replica.svg`
- **Verification Metrics**: `ink_iou = 0.9952`, `MAE = 3.86`, `Match(≤30) = 95.81%`

## Source Context & Caption

# Paper Context — Figure 2
- **Paper**: I-DGNN: A Graph Dissimilarity-based Framework for Designing Scalable and Efficient DGNN Accelerators
- **Venue**: hpca 2025
- **PDF**: `pdf/hpca/hpca25_i_dgnn.pdf`

## Caption
> Fig. 2. (a)An example of a classic DGNN model, (b) a GCN computation kernel, and (c) an RNN computation kernel.

## Citing Paragraphs in Paper
- **[p.2]** 1) Typical DGNN Models: Typical DGNN models [11] integrate both conventional GNN and RNN kernels, as com- monly observed in the DGNN algorithmic community [19]. For discrete-time dynamic graphs, the DGNN model se- quentially processes each snapshot to identify the changes occurring in the graphs, as shown in Figure 2 (a). The GNN kernel takes a snapshot Gt as the input, and it functions as a typical GNN model to learn the latent representation of graphs. The output feature vector Zt is then fed into the RNN kernel to generate a hidden state vector Ht, which contains both graph structure and temporal information. Consequently, the computations of DGNN can be formulated as equation 2.
- **[p.2]** The GNN kernel: Figure 2 (b) shows a Graph Convolu- tional Network (GCN) layer. The GCN layer contains two computation phases, aggregation and combination. For the aggregation phase, each vertex v collects the feature vectors from its connected vertices. During the combination phase,
- **[p.3]** v) to generate the hidden state whenever the snapshot arrives. This computation involves matrix multiplication, element-wise multiplication (◦), addition, and activation functions (e.g., sigmoid, tanh). For example, Figure 2 (c) illustrates an example of RNN computations, where the most popular long short-term memory (LSTM) [22] is used. This work can also be efficiently applied to other RNN variants, such as gated recurrent units (GRUs). LSTM involves four input matrix multiplications by multiply- ing the input vector zt

## Adaptation Guide
Inspect top-level `PALETTE`, `FONTS`, and `LAYOUT` constants in `draw.py` to adapt this vector layout to your own paper.
