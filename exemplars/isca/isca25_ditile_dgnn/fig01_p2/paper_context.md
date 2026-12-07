# Paper Context — Figure 1
- **Paper**: DiTile-DGNN: An Efficient Accelerator for Distributed Dynamic Graph Neural Network Inference
- **Venue**: isca 2025
- **PDF**: `pdf/isca/isca25_ditile_dgnn.pdf`

## Caption
> Figure 1: (a)An example of a classic DGNN model, (b) a GNN computation kernel, and (c) an RNN computation kernel.

## Citing Paragraphs in Paper
- **[p.2]** (c) Figure 1: (a)An example of a classic DGNN model, (b) a GNN computation kernel, and (c) an RNN computation kernel.
- **[p.2]** Typical DGNN models [7, 22, 25, 29, 55] are composed of both conventional Graph Neural Network (GNN) and Recurrent Neural Network (RNN) kernels. For discrete-time dynamic graphs, the DGNN model sequentially processes each snapshot to identify the changes occurring in the graphs, as shown in Figure 1 (a). The GNN kernel takes a snapshot 𝐺𝑡as the input, and it functions as a typical GNN model to learn the latent representation of graphs. The output feature vector 𝑍𝑡is then fed into the RNN kernel to generate a hidden state vector 𝐻𝑡, which contains both graph structure and temporal information. Consequently, the computations of DGNN can be formulated as equation 2.
- **[p.2]** The GNN kernel: Figure 1 (b) shows a Graph Convolutional Network (GCN) layer. The GCN layer contains two computation phases, aggregation and combination. For the aggregation phase, each vertex 𝑣collects the feature vectors from its connected vertices.
- **[p.3]** The RNN kernel: As mentioned, the RNN kernel takes the out- put of GNN kernels as the input (i.e., 𝑧𝑡𝑣) to generate the hidden state whenever the snapshot arrives. This computation involves matrix multiplication, element-wise multiplication (◦), addition, and activation functions (e.g., sigmoid, tanh). For example, Figure 1 (c) illustrates an example of RNN computations, where the most popular long short-term memory (LSTM) [18] is used. This work can also be efficiently applied to other RNN variants, such as gated recurrent units (GRUs). LSTM involves four input matrix multipli- cations by multiplying the input vector 𝑧𝑡𝑣with four input weight matrices, 𝑊𝑖, 𝑊𝑓, 𝑊𝑜, and 𝑊𝑐, as shown in Equation 4.
