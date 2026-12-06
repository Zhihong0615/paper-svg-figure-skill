# Paper Context — Figure 5
- **Paper**: ImageHD: Energy-Efficient On-Device Continual Learning of Visual Representations via Hyperdimensional Computing
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-257.pdf`

## Caption
> Fig. 5. Compute Flow of our On-Device Continual Learning Accelerator

## Citing Paragraphs in Paper
- **[p.6]** Figure 5 illustrates the end-to-end execution flow of Im- ageHD, integrating the specialized compute engines. The process begins with an input image of size H × W, which is partitioned into spatial tiles of size TH ×TW and processed once by a dedicated 3 × 3 convolution engine. The resulting feature maps are then tiled and streamed through a residual block consisting of the PCU and DCU, and this process is repeated for L inverted residual layers. At layer l and tile (tx, ty), feature extraction is performed by an inverted residual block composed of expansion PCU, DCU, and projection PCU stages. If stride = 1, the projection PCU output is combined with a buffered input activation stream to form a residual connection. All stages within the block operate in a streaming dataflow architecture and are connected via FIFOs, enabling pipelined execution. After all tiles of layer l have been processed, the resulting feature map is stored on-chip and used as input to layer l + 1, and the procedure repeats for L layers. After this, a final 1 × 1 convolution is implemented using the PCU, and the output is streamed into the HEU to encode each feature vector x into a hypervector using level- position binding and majority bundling. Encoded hypervector chunks are streamed to the HLU, which computes Hamming distances against stored cluster prototypes and updates them. To bound memory growth, the CMU periodically consolidates prototypes using a hardware-efficient kMeans++.
