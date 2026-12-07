# Paper Context — Figure 3
- **Paper**: PolyCIM: Improving Data Reuse in Digital CIM Accelerators with Polyhedral-Based Compilation
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_polycim.pdf`

## Caption
> Figure 3: Example of data reuse exposure with a Conv1D operator. Same-colored iteration points access the same input data.

## Citing Paragraphs in Paper
- **[p.4]** PolyCIM employs unified polyhedral abstractions to model both DNN operators and CIM architectures within the same mathemati- cal framework. PolyCIM primarily targets MVM-based operators, such as convolution and fully connected layers, that dominate DNN computation. It represents each operator as a quadruple ⟨D, A𝐼, A𝑊, A𝑂⟩, where D represents the iteration space and A𝐼/𝑊/𝑂 capture memory access relations for inputs, weights, and outputs respectively. This abstraction can represent diverse DNN operators including standard, depthwise (DWConv), grouped (GConv), and dilated (DILConv) convolutions. To illustrate these abstractions, we use the one-dimensional convolution (Conv1D) depicted in Fig. 3 as a running example throughout the methodology: an operator with two output channels, eight output positions per channel, and a kernel of width three. Its iteration space and access relations are given by
- **[p.4]** directions in the iteration space, which are invisible to conventional axis-aligned approaches. PolyCIM exposes these hidden opportu- nities through a two-phase transformation strategy: pre-tiling to control iteration space expansion, followed by affine scheduling to realign reuse patterns with CIM array structure. Fig. 3 demonstrates this process on our Conv1D running example. We formulate the optimization objective for a given operator as maximizing average macro utilization:
