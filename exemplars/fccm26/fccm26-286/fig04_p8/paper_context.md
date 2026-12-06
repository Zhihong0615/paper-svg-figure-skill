# Paper Context — Figure 4
- **Paper**: HGQ-LUT: Fast LUT-Aware Training and Efficient Architectures for DNN Inference
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-286.pdf`

## Caption
> Figure 4. The overall network architecture used for the CEPC gas detector PID task during training (left) and FPGA-based inference (right).

## Citing Paragraphs in Paper
- **[p.8]** Since the data acquisition system is limited to about 256 bits per cycle and each sample uses 12 bits, we assume 20 samples are fetched in parallel per cycle. This gives an initiation interval of 150 clock cycles plus 1 cycle of synchronization overhead per waveform at 75 MHz. The network is trained to regress the number of primary ionization clusters within each 20-sample window from 60 input samples, and the final count is obtained by accumulating the outputs over all windows. Since the inputs have a large bit-width, we find that feeding them into the LUT-layers directly leads to excessive area us- age. Instead, we first use one conventional convolutional layer with matmul-based operations to project each 20-sample patch input into a lower dimension with 8 features, followed by three LUT-Conv layers to obtain a resource-efficient model. At the end of the network, we use an extra time-dependent lookup- table to weight the importance of the outputs at different time steps before the accumulation. The overall architecture for training and FPGA-based inference is shown in Fig. 4.
