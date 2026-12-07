# Paper Context — Figure 1
- **Paper**: Configurable DSP-Based CAM Architecture for Data-Intensive Applications on FPGAs
- **Venue**: dac 2025
- **PDF**: `pdf/dac/dac25_cam.pdf`

## Caption
> Fig. 1: The Characteristics of current FPGA-based CAM designs. Scalability denotes the achieved CAM size. Performance represents the normalized search and update latency. Frequency is the maximum achievable clock frequency. Integration demonstrates the level of easy integration to an application. Multiple queries stand for the concurrent support to multiple input queries.

## Citing Paragraphs in Paper
- **[p.1]** Current CAM implementations on FPGAs are typically based on Lookup Tables (LUTs), Block RAMs (BRAMs), or hybrid designs combining both, but all face signiﬁcant challenges, especially in scalability and performance, as shown in Figure 1. The main chal- lenge of LUT-based CAMs is on how to achieve very good search performance while efﬁciently utilizing the LUT resources [7], [18]. While LUTRAM-based designs optimize LUT usage, they impose additional preprocessing overhead for input data, complicating up- dates and limiting their suitability for dynamic applications [10], [16], [20]. BRAM-based CAMs, on the other hand, leverage the large storage capacity of Block RAMs (BRAM) [3], [10], but BRAM
