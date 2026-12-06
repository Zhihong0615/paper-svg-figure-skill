# Paper Context — Figure 7
- **Paper**: ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-209.pdf`

## Caption
> Fig. 7. Robustness-latency trade-offs achieved by pruned models with and without guidance from hardware performance modeling. Experiments use MSTAR dataset. (Left: Attn-CNN, Middle: AlexNet, Right: Two- Stream)

## Citing Paragraphs in Paper
- **[p.20]** 6.5 Effectiveness of Hardware-Guided Pruning To demonstrate the contribution of our co-design framework, we compare the result of model pruning under two settings: (1) with model-hardware co-design, where pruning decisions are guided by the performance model derived from the hardware design, and (2) without co-design, where channels are selected to prune based on saliency scores only. Figure 7 shows the robustness-latency trade-offs of pruned models trained on the MSTAR dataset using three model architectures. To ensure fair comparisons, all experiments have no further fine-tuning to avoid potential randomness. For the version using the performance model, we use latency as the optimization objective. The results show that all models pruned with the guidance of the hardware performance model almost consistently achieves better robustness for the same latency. The gap between their robustness is particularly high when the model is pruned more aggressively. These results confirm that the hardware performance model is essential to effectively improve inference efficiency while preserving adversarial robustness, and the results highlight the critical role of model-hardware co-design in our framework.
