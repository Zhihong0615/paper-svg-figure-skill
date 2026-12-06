# Paper Context — Figure 4
- **Paper**: Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-197.pdf`

## Caption
> Fig. 4: COMET Cache receiver architecture with decoupled packet processing and completion processing.

## Citing Paragraphs in Paper
- **[p.5]** Figure 4 illustrates the COMET Cache hardware architec- ture. Motivated by the limitations of bitmap-based arrival tracking identified in Section III-D, COMET Cache replaces
- **[p.6]** As shown in Figure 4, the Data Manager maintains on-chip state that records per-path packet loss information indexed by stripe in BRAMs. Rather than storing full arrival bitmaps, it tracks drop counts for each path starting at a given stripe, sub- stantially reducing memory footprint while enabling efficient loss retrieval during completion generation. Upon receiving an update request from the Preprocessor, the Data Manager updates the drop count associated with the specified path and stripe. During completion processing, the Completion Manager queries the Data Manager to retrieve the drop counts for all paths for the completed stripe, which are used to construct the drop bitmap included in the completion metadata.
- **[p.6]** Dual R/W Ports for Concurrent Request Handling. The Data Manager employs a dual read/write port set-associative memory to support concurrent access from the Preprocessor and the Completion Manager as shown in Figure 4. This allows
