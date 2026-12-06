# Paper Context — Figure 1
- **Paper**: Taming the Exponential: A Fast Softmax Surrogate for Integer-Native Edge Inference
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-174.pdf`

## Caption
> Fig. 1. sum reduction, and reciprocal-based normalization are all expressed as integer vector operations with no floating-point or LUT-based exponential at any stage.

## Citing Paragraphs in Paper
- **[p.5]** Fig. 1. Illustration of the softmax proxy pipeline on hardware. Five stages; vector max reduction, unsigned distance and clamp, affine score via int8 MAC, sum reduction, and reciprocal-based normalization are all expressed as integer vector operations with no floating-point or LUT-based exponential at any stage.
- **[p.5]** For each row of length n the kernel executes five stages (see Figure 1):
