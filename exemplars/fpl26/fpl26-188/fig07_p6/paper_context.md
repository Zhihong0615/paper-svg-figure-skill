# Paper Context — Figure 7
- **Paper**: ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-188.pdf`

## Caption
> Fig. 7: Performance analysis under different APEC group sizes. (a)–(d) show the block-wise throughput speedup over the baseline without APEC for VGG11, ResNet18, SpikingFormer-4-256, and SpikingFormer-2-512, respectively. VGG11 is divided into five convolutional blocks (Conv𝑥), ResNet18 is divided by residual blocks (Res𝑥), SpikingFormer-4-256 is divided into the spiking patch splitting (SPS) stage and encoder blocks (Enc𝑥), and SpikingFormer-2-512 is partitioned more finely into SPS, spike-driven self-attention (SSA), and feedforward network (FFN) components. (e)–(h) show the corresponding total event reduction compared with the baseline without APEC.

## Citing Paragraphs in Paper
- **[p.5]** Fig. 7 evaluates the efficiency of APEC under different group sizes in the VGG11, ResNet18, and SpikingFormer models. In general, APEC consistently improves throughput on all benchmarks, while GROUP=2 (G2) achieves the best result in every case. Compared to baseline, G2 improves average throughput by 10.9%, 13.8%, 14.5%, and 11.2% on VGG11 (CIFAR-10), ResNet18 (CIFAR-10), SpikingFormer- 4-256 (CIFAR-10), and SpikingFormer-2-512 (CIFAR-100), respectively. Meanwhile, the corresponding event reduction ratios are 1.62×, 1.35×, 1.36×, and 1.38×, confirming that APEC effectively reduces the number of valid events to be executed and translates this reduction into throughput gains.
