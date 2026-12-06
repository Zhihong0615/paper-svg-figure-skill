# Paper Context — Figure 5
- **Paper**: ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-188.pdf`

## Caption
> Fig. 5: Implementation of adjacent-position event compression.

## Citing Paragraphs in Paper
- **[p.4]** compression (APEC). Input spike sequences are grouped by spatial adjacency. As illustrated in Fig. 5, adjacent spatial posi- tions are partitioned into groups, and each group is compressed by extracting the shared overlap among its spike sequences. For each group, we first apply bit-wise AND logic to identify the overlap sequence, and then derive the corresponding non- overlap sequences that are disjoint from the overlap. During computation, the overlap sequence is processed first and its partial sums are cached, after which the non-overlap sequences are updated using only their unique event contributions. In this way, repeated accumulations caused by overlapped events can be avoided, thereby reducing both memory traffic and computation cost.
- **[p.4]** Fig. 5 provides a concrete example. After compression, the total number of events is reduced from 14 to 8. For a 3 × 3 convolution with 64 output channels, this directly eliminates 6 × 64 × 9 = 3456 accumulation operations. Since APEC only reorganizes the execution order of overlapped and non- overlapped events, it preserves numerical equivalence with the original full-event execution. For theoretical analysis, we consider a single APEC group of size 𝑔. APEC is motivated by the observation that adjacent spatial positions often exhibit correlated spike activities, which leads to a non-negligible overlap among their spike sequences. Let 𝑆𝑖⊆{1, 2, . . . , 𝐶𝑖} denote the active-channel set of the 𝑖-th spike sequence, where 𝐶𝑖is the number of input channels. The common overlap of the group is defined as
