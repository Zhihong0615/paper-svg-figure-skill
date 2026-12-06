# Paper Context — Figure 3
- **Paper**: Jack of All Scales: A Versatile FPGA Tensor Block for MXFP Precisions
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-185.pdf`

## Caption
> Fig. 3: Performance results for different MXFP formats and imple- mentation styles when filling the Agilex-5 device with dot product units, assuming no frequency degradation as the device is filled up.

## Citing Paragraphs in Paper
- **[p.4]** Table I summarizes the resource utilization, operating fre- quency, and number of dot products per unit (D) for all MXFP formats across the four implementation approaches we dis- cussed in this section. Fig. 3 presents the performance results in TFLOPS, computed by filling the entire Agilex-5 device with dot product units until the first resource type (ALMs or DSPs) is exhausted, and optimistically assuming that operating frequency does not degrade as utilization increases. These performance results serve as an upper bound for achievable performance (i.e., peak performance) that is more optimistic for implementations that use more soft logic resources (e.g., baseline and packed multipliers), which would typically suffer from a steeper fre- quency degradation as the device is filled up.
