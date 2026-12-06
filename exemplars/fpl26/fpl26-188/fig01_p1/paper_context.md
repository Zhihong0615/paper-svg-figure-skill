# Paper Context — Figure 1
- **Paper**: ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-188.pdf`

## Caption
> Fig. 1: The computation model of different convolutions.

## Citing Paragraphs in Paper
- **[p.1]** improving computational efficiency. However, modern general- purpose processors such as central processing units (CPUs) and graphics processing units (GPUs) are not well suited to the sparse, irregular computation and memory access patterns of SNNs, and thus cannot fully exploit their event-driven nature. This mismatch has motivated extensive research on specialized SNN hardware, including digital, analog, and mixed-signal neuromorphic processors [10]–[12]. As shown in Fig. 1, the dataflow in SCNNs can be divided into two fundamental types that differ in how convolution is triggered and propagated. Fig. 1(a) shows the traditional convolution (TConv) dataflow, in which each output neuron corresponds to a receptive field and requires weighted accumulation over all input channels within that region. In contrast, Fig. 1(b) illustrates the event- driven convolution (EConv) dataflow, where each input spike event has a fixed spatial influence range and simultaneously affects neurons at the same spatial location across all output channels. As a result, every operation directly contributes to valid updates, avoiding the workload imbalance introduced by neuron-level computation.
- **[p.1]** Based on this distinction, Fig. 1(c) compares the compu- tation cost of the two schemes. TConv incurs a fixed cost determined by the spatial dimensions and channel counts, whereas the cost of EConv scales with the number of active events and therefore benefits significantly from input sparsity. Fig. 2 further reports the layer-wise latency of TConv and EConv in VGG11 [13], along with the corresponding input
