# Paper Context — Figure 1
- **Paper**: Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-197.pdf`

## Caption
> Fig. 1: Cross-region datacenter communication involves mul- tiple network paths with possible packet loss and link failure.

## Citing Paragraphs in Paper
- **[p.2]** RDMA Load-Balancing. Emerging RDMA transports [18], [19], [20] increasingly adopt multipath transmission with dynamic load balancing, moving beyond static ECMP [21], [22], [23], [24], [25] to improve bandwidth utilization and resilience. However, distributing packets across multiple WAN paths introduces out-of-order delivery at receivers due to path diversity, congestion, and failures as shown in Figure 1. Existing designs typically handle out-of-order delivery using NIC-resident bitmaps [20], [26], [27], [28], [29], [30].
