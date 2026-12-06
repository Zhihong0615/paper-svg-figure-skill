# Design Case — fpga26-09 / fig06_p11.png

- **Paper**: EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS (`fpga26`)
- **Replica Source**: `draw.py` → `replica.svg`
- **Verification Metrics**: `ink_iou = 0.8748`, `MAE = 2.87`, `Match(≤30) = 97.15%`

## Source Context & Caption

# Paper Context — Figure 6
- **Paper**: EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-09.pdf`

## Caption
> Figure 6: Normalized resources vs. eager loop re-entry count (n), without buffering, and then with high-performance buffering. Our rewrites add only minor area overheads, and the majority of the cost comes from the buffering process.

## Citing Paragraphs in Paper
- **[p.10]** Auxiliary Experiment 1: Isolating Resource Cost: Fig. 6 shows resource cost for different possible applications: applying EagerlyElastic without buffering for different values of 𝑛, vs. the performance-maximizing value of 𝑛with performance-maximizing buffering. As stated in Section 5, the resource cost of the rewrites themselves is relatively low, and the majority of the resource cost of eager execution is buffering-based. There are two reasons for this: 1) The resource cost of commit-based control flow increases with the number of in-flight eager executions, as larger buffers are required to store the unresolved values. 2) Eager execution in- creases throughput, and elastic circuits require additional buffers to avoid throttling throughput increases [15]. Some of this increase in resource usage is therefore not eager-execution related, but applies to any performance optimization on elastic circuits.

## Adaptation Guide
Inspect top-level `PALETTE`, `FONTS`, and `LAYOUT` constants in `draw.py` to adapt this vector layout to your own paper.
