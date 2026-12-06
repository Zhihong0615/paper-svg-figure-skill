# Paper Context — Figure 2
- **Paper**: Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-197.pdf`

## Caption
> Fig. 2: The single-connection bitmap size increases linearly with bandwidth and maximum RTT. [53], but it fundamentally does not scale in WAN environ- ments. To tolerate reordering and packet loss, the bitmap must cover all in-flight packets, causing its size to grow linearly with BDP, and thus with RTT at a fixed bandwidth, as shown in Figure 2.An AMD Alveo U280 has about 9 MiB of BRAM [54], but a portion of that will be used by DMA and CMAC IPs or other modules. At WAN RTTs and Tbps-class rates, bitmaps quickly exceed the on-chip memory capacity of FPGA-based NICs and introduce datapath bottlenecks. With the advent of EC and multipathing, memory-efficient archi- tectures become essential to overcome the BDP-limitations of existing designs. This section introduces the COMET receiver model, which redefines packet tracking in the context of multi-path erasure- coded RDMA. By leveraging the characteristics of multi- pathing and EC, COMET shifts the receiver state requirements away from end-to-end RTT and towards inter-path RTT differ- ences (jitter). We show that this reframing significantly reduces the required tracking state, though it does not fully eliminate scalability challenges. This observation motivates the COMET Cache architecture presented in section IV.

## Citing Paragraphs in Paper
- (No additional citing paragraphs found outside caption.)
