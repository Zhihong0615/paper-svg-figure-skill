# Paper Context — Figure 5
- **Paper**: RQP: Resource-Oriented Quantiser Pruning for Neural Networks on FPGAs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-203.pdf`

## Caption
> Fig. 5. Near-target exploration under different EBOP budgets on the CERNBox and OpenML datasets. Each point denotes a validation record collected during training, where the horizontal axis is the EBOPs offset from the target budget and the vertical axis is the validation accuracy. Blue, green, and red points correspond to HGQ with 200k epochs, HGQ with 6k epochs, and the proposed method, respectively.

## Citing Paragraphs in Paper
- **[p.5]** We analyse the design frontiers of the JSC classification task on two datasets to evaluate the performance of the model obtained by our method at different target resources. The training-time, validation accuracy and the corresponding EBOPs are shown in Fig. 5. Under bidirectional β scheduling, RQP enables denser exploration around the target resource region and, simultaneously by releasing the β lock, discovers better frontier points within a limited training budget.
