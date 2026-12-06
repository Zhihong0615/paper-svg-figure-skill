# Paper Context — Figure 3
- **Paper**: RQP: Resource-Oriented Quantiser Pruning for Neural Networks on FPGAs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-203.pdf`

## Caption
> Fig. 3. 2D PCA visualisation of the first-layer forward activation features for models of different sizes. At high resource budgets, the early layers primarily serve as feature extractors, while at low resource budgets, part of the classification function moves to earlier layers.

## Citing Paragraphs in Paper
- **[p.2]** In practice, progressively increasing the β pressure drives the model smaller and thereby the Pareto frontier explored. Intermediate models along the optimisation path consume sub- stantial training resources, and their layer functions and feature representations evolve progressively, as illustrated in Fig. 3. However, these path models, which are hard to bypass, do not directly improve the performance of the final deployed model, and the path dependence of this long monotonic process may cause the optimisation to miss better subnetworks.
