# Paper Context — Figure 12
- **Paper**: I/O Analysis is All You Need: An I/O Analysis for Long-Sequence Attention
- **Venue**: asplos 2026
- **PDF**: `pdf/asplos/asplos26_attenio.pdf`

## Caption
> Figure 12. Utilization comparisons: (a) PE utilization, and (b) EXP unit utilization.

## Citing Paragraphs in Paper
- **[p.11]** 6.2.2 Hardware Utilization. Figure 12(a) presents the geometric mean PE array utilization across all input sequence
- **[p.11]** lengths for AttenIO and the baselines. PE array utilization is defined as the percentage of time the PE array actively per- forms computations relative to total execution time. AttenIO consistently achieves the highest utilization among all base- lines, reaching 82.1% for a head dimension of 64 and 90.3% for 128. The high PE utilization of AttenIO is attributed to its I/O-optimal dataflow, which minimizes I/O operations, and its fine-grained communication-computation overlapping, which further reduces I/O stalls. Figure 12(b) compares the utilization of the EXP unit between FlashAttention-2 and AttenIO, both employing online softmax. For a head dimen- sion of 64, AttenIO achieves a utilization of 19.9%, which is 3.3× higher than FlashAttention-2. For a head dimension of 128, the EXP unit utilization of AttenIO is 11.2%, which is 2.7× higher than FlashAttention-2. AttenIO integrates soft- max computations within its parallel patterns, fully utilizing data-level parallelism and enabling more efficient parallel processing. This results in pipelining between the PE array and the EXP unit, leading to a combined PE and EXP unit utilization that exceeds 100%.
