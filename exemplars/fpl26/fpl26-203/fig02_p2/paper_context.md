# Paper Context — Figure 2
- **Paper**: RQP: Resource-Oriented Quantiser Pruning for Neural Networks on FPGAs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-203.pdf`

## Caption
> Fig. 2. RQP overview: The blue and green trajectories illustrate the progressive reduction of weight bit width, activation bit width, and the corresponding EBOPs during HGQ training, together with the associated pruning process. In contrast, the red trajectory denotes RQP, which starts from a high bit-width network, applies one-shot continuous quantiser bit-width pruning to reach the vicinity of the target budget directly, and then performs bidirectional resource adjustment to search for the optimal subnetwork near the target resource budget.

## Citing Paragraphs in Paper
- **[p.2]** RQP adopts the resource proxy and the co-optimisation loss function of HGQ as its foundation, but replaces the progressive training with a one-shot quantiser pruning and bidirectional β scheduler, as illustrated in Fig. 2. One-shot quantiser pruning extracts the subnetwork from a high-budget model. It oper- ates directly on continuous quantiser bit widths instead of conventional discrete weight sparsity masks, thereby enabling finer-grained pruning and explicitly optimising the model’s
