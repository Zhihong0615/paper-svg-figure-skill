# Paper Context — Figure 9
- **Paper**: Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-197.pdf`

## Caption
> Fig. 9: COMET connection capacity relative to path jitter. Npaths is 8. Nways is 2. Link bandwidth is 400 Gbps. Maximum RTT is 25 ms. Drop rate is 10−3.

## Citing Paragraphs in Paper
- **[p.8]** As shown in Figure 9, lower jitter facilitates smaller cache geometries (fewer sets/ways), maximizing connection density. For instance, at 0.5 ms jitter, a 2-way, 32-set cache suffices, enabling 6× more concurrent connections than SDR-RDMA (128 MiB message) and 57× more than conventional bitmap designs in Figure 8. COMET Cache also allows more connec- tions than COMET bitmap, showing that packet loss tracking is more efficient than existing arrival tracking. These results highlight COMET Cache’s superior space efficiency through multi-path EC-aware hardware tracking.
