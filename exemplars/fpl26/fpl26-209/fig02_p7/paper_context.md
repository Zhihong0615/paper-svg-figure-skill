# Paper Context — Figure 2
- **Paper**: ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-209.pdf`

## Caption
> Fig. 2. Overview of hardware-guided structured pruning.

## Citing Paragraphs in Paper
- **[p.8]** Figure 2 illustrates the pruning workflow, which begins with the initial robust model (Step 1). In each iteration, we (i) compute a channel-wise saliency on the adversarially trained model, and (ii) estimate the hardware cost reduction (referred to as hardware gain) using the analytical performance model (Step 2). These analyses determine the next channel to prune (Steps 3–4). After each step of pruning, we re-evaluate the model’s robustness and hardware cost (Steps 4–5). If the robustness remains within the tolerance and sufficient progress is made towards the hardware objective, we record the current model as a candidate checkpoint (Step 6). The loop continues until the robustness degradation exceeds the tolerance, yielding a set of candidate models that expose the robustness-efficiency trade-off for deployment.
