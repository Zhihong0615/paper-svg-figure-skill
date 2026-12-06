# Paper Context — Figure 2
- **Paper**: Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-141.pdf`

## Caption
> Fig. 2. Metadata packet for PeterPan. It embodies transformation parameters (𝑇𝑥, 𝑇𝑦, 𝐴𝑛𝑔), the 3D image depth, and other parameters for each AIE core.

## Citing Paragraphs in Paper
- **[p.3]** 1 Each run starts in the PL: a kernel retrieves the configu- ration from the host, assembles a metadata packet, and injects it ahead of the payload stream. The packet carries the runtime workload information for the AIE graph; since different cores may require different information, the metadata embodies all required entries. Figure 2 depicts an example of a metadata packet in an accelerator for image registration, which needs as information: the transformation parameters to be applied, the 3D image resolution (𝐷𝑒𝑝𝑡ℎ, 𝑁𝑟𝑜𝑤, 𝑁𝑐𝑜𝑙), and other application- specific values easily retrieved in PL. Notably, since AIE kernels typically perform vectorized reads/writes (and window-based
- **[p.4]** Figure 3 depicts PeterPan design. Each task (rectangles) is implemented by multiple PL or AIE kernels, with the second mapped onto dedicated cores (circles). The execution starts in the PL (following 1 ): a kernel fetches the runtime configuration from the host and prepares the metadata packet (Figure 2). Then it streams it into the AIE region. We devise the AIEs (yellow in Figure 3) as a directed graph to ensure that metadata can reach each core (according to 2 ). Each core first consumes the metadata from each input stream, stores the required information, forwards the packet to downstream cores, and then processes payload data (as indicated in 3 and 4 ).
