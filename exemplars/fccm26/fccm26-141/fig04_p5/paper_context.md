# Paper Context — Figure 4
- **Paper**: Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-141.pdf`

## Caption
> Fig. 4. Pyramidal 3D image registration application. A software module takes the input 3D images and user parameters, selects an informative sub-volume, and generates the floating/reference pairs for each pyramid level. In parallel, the accelerator is initialized and exposed through a C++ handler for runtime reconfiguration. Registration then proceeds from coarse to fine across the pyramid levels to estimate the final transform, which is finally applied to correct the full floating 3D image.

## Citing Paragraphs in Paper
- **[p.5]** PeterPan accelerates transformation and MI computation while supporting runtime-adaptable workloads, making it well suited for pyramidal registration. Image registration typically iterates three steps until convergence: an optimizer proposes new parameters, the floating image is transformed accordingly, and MI evaluates the alignment quality. In single-resolution registration, this loop runs on fixed-resolution inputs. In pyra- midal registration, the same loop is executed across multiple pyramidal levels, from coarse to fine: each one performs a single-resolution registration, initialized with the parameters estimated at the previous (coarser) level. Figure 4 shows the application, which takes different hyperparameters as input and pairs PeterPan with a software module that prepares the input images for each level.
- **[p.5]** A mandatory input is PeterPan’s bitstream. Figure 4 shows our FPGA Board Handler, an abstraction that automatically
