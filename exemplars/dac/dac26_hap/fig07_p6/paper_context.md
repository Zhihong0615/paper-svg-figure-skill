# Paper Context — Figure 7
- **Paper**: HAP: Efficient Quantization Harnessing Adaptive Precision for DNN Hardware Acceleration
- **Venue**: dac 2026
- **PDF**: `pdf/dac/dac26_hap.pdf`

## Caption
> Figure 7: Match rate and PE utilization based on ViT-B.

## Citing Paragraphs in Paper
- **[p.6]** We take ViT-B as an example to study workload balance. Fig. 7 reports the match rate and PE utilization under varied 𝑤𝑠𝑚𝑎𝑥and 𝑅. Without reordering, the naive utilization is only about 66.8%, leading to 49.7% more processing cycles. Exact RE indeed improves PE utilization, but the match rate grows moderately as 𝑅increases. With relaxation, PB drastically boosts the match rate. Although it degrades the utilization for the matched cases, the overall utilization is enhanced under the same 𝑅. We finally select 𝑤𝑠𝑚𝑎𝑥= 3 and 𝑅= 8, as utilization almost saturates at 91.0%.
