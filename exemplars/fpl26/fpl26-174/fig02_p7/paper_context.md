# Paper Context — Figure 2
- **Paper**: Taming the Exponential: A Fast Softmax Surrogate for Integer-Native Edge Inference
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-174.pdf`

## Caption
> Fig. 2. Attention probability curves for broad and focused heads from BERT-Tiny (top) and selected BERT-Small heads (bottom), comparing float32 softmax and retrained HCCS. Differences in absolute probabilities are expected, especially on focused heads: HCCS is a surrogate rather than an exact softmax replica, and retraining adapts the model to a new but effective attention distribution.

## Citing Paragraphs in Paper
- **[p.7]** A comparison of the attention probability curves in Fig. 2, for a representative broad and a focused head in BERT-Tiny, and two selected heads in BERT-Small, using both the float32 baseline and the HCCS retrained models on the same data. Attention entropy was calculated for all heads over multiple samples. Broad heads have the greatest mean attention entropy, while focused Heads have the least. The attention probability curves are plotted against the Key Index (there are 64 keys in both models in SST-2) such that any differences represent
