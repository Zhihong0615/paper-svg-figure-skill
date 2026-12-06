# Paper Context — Figure 8
- **Paper**: Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-197.pdf`

## Caption
> Fig. 8: Connection capacity relative to link bandwidth and RTT with MTU = 4 KiB and Jitter = 4 ms. (a) Maximum RTT = 25 ms. (b) Link Bandwidth = 400 Gbps. Drop rate = 10−3 is set for COMET Cache.

## Citing Paragraphs in Paper
- **[p.8]** As shown in Figure 8, the BDP-bound conventional bitmap design degrades sharply as bandwidth or RTT increases. While SDR-RDMA’s capacity remains static due to message-size dependency, its maximum number of connections drops sig- nificantly when having multiple in-flight messages. In contrast, COMET bitmap scales with the Bandwidth-Jitter Product (BJP), enabling much higher connection density than con- ventional designs. COMET Cache remains the most scalable architecture for high-bandwidth environments, even though its memory usage grows as bandwidth increases to accommodate all losses within the jitter window, given a fixed 10−3 drop rate.
- **[p.8]** As shown in Figure 9, lower jitter facilitates smaller cache geometries (fewer sets/ways), maximizing connection density. For instance, at 0.5 ms jitter, a 2-way, 32-set cache suffices, enabling 6× more concurrent connections than SDR-RDMA (128 MiB message) and 57× more than conventional bitmap designs in Figure 8. COMET Cache also allows more connec- tions than COMET bitmap, showing that packet loss tracking is more efficient than existing arrival tracking. These results highlight COMET Cache’s superior space efficiency through multi-path EC-aware hardware tracking.
