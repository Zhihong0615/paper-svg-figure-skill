# Paper Context — Figure 3
- **Paper**: HGQ-LUT: Fast LUT-Aware Training and Efficient Architectures for DNN Inference
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-286.pdf`

## Caption
> Figure 3. The hybrid architecture used for TGC Muon Tracking task with matmul-based dense layers (Plain HGQ) and LUT-Dense layers (HGQ-LUT).

## Citing Paragraphs in Paper
- **[p.7]** We found that using only LUT-Dense layers for this task would lead to significant accuracy degradation, potentially due to the high input dimension with low information content per feature: since each input is binary and we require L-LUTs to have only one input, the use of LUT-Dense-like layers may be inefficient for layers where low information content per feature is present. By using a hybrid architecture, we are able to achieve good accuracy while still benefiting from the low- latency inference of the LUT-Dense layers. Hence, for this task, we use a hybrid architecture with both LUT-Dense and matmul-based dense layers, where the feature-extraction part is realized with conventional dense layers, and the final dense output head is realized with LUT-Dense layers to achieve the best latency and resource efficiency, as shown in Fig. 3.
