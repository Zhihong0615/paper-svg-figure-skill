# Paper Context — Figure 1
- **Paper**: FSGen: Agile Fused and Sparse Accelerator Generator with Accurate Power Model for LLM Applications
- **Venue**: dac 2026
- **PDF**: `pdf/dac/dac26_fsgen.pdf`

## Caption
> Figure 1: Our proposed design space and generator covering (a) fused operations, (b) sparsity, and (c) architecture. • Efficient Exploration of AI Accelerators. FSGen supports fast and accurate early-stage ML-based PPA estimators for power modelling. The model is fast to train, accurate, and generalizes well to full designs. Based on our generator and early-stage models, we enable efficient early-stage design space exploration and rapid implementation and verification of designs, reducing design time and difficulty. In the remaining sections, we introduce the background (Sec. 2), FSGen’s high-level representations (Sec. 3), hardware design space (Sec. 4), hardware generator (Sec. 5), and PPA estimators (Sec. 6).

## Citing Paragraphs in Paper
- **[p.2]** A fused operation dataflow, known as kernel or operation fusion, is a topology on multiple dataflows. Fused operation allows intermedi- ate tensors to be passed directly to the next PE array for processing, thereby reducing costly memory accesses [1, 15]. Fig. 1 (a) shows fused operator dataflows for attention and softmax.
