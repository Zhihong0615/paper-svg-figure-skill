# Paper Context — Figure 1
- **Paper**: RQP: Resource-Oriented Quantiser Pruning for Neural Networks on FPGAs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-203.pdf`

## Caption
> Fig. 1. Accuracy versus LUT consumption for High Level Features (HLF) JSC models on the CERNBox dataset. Square markers correspond to prior implementations. Green and blue circles denote the frontiers identified by HGQ through monotonic resource reduction with 200k and 6k training epochs. Red circles denote the frontiers achieved by RQP with 6k epochs.

## Citing Paragraphs in Paper
- **[p.1]** High-accuracy neural networks often rely on deeper archi- tectures and greater model complexity, whereas tight latency constraints require highly parallel hardware implementations. These competing requirements make it difficult to deliver both strong predictive accuracy and strict real-time behaviour within limited on-chip resources. The trade-off shown in Fig. 1 for an example scenario (using the CERNBox dataset), capturing the Pareto frontiers of accuracy and resource usage achievable using existing techniques and the proposed Resource-Oriented Quantiser Pruning (RQP). Model compression and hardware software co-design have become essential to address it.
- **[p.5]** All dominating points during the training are stored as checkpoints for test accuracy evaluation and accelerator gen- eration to compare with previous approaches. In Fig. 1, we captured the design frontier of test accuracy and implemented LUT usage explored by the three methods on the CERNBox dataset, together with other accelerator design points [5], [8]– [10], [22]–[25]. It can be observed that, compared to HGQ, our method achieves a higher accuracy frontier under the similar resource usage. Table II compares the post-implementation performance and resource usage of the generated accelerators at several representative resource points. Beyond the accuracy
