# Paper Context — Figure 5
- **Paper**: Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-197.pdf`

## Caption
> Fig. 5: Set-associative memory structure in Data Manager tracks lost packets across all paths. By restricting its state updates to the eStripe vector and emitting loss and completion requests asynchronously, the Preprocessor enables concurrent packet processing and completion handling, avoiding pipeline hazards and sustaining high throughput.

## Citing Paragraphs in Paper
- **[p.6]** Set-Associative Memory and Data Layout. Figure 5 shows the Data Manager’s memory organization for tracking lost packets across all paths. To efficiently store per-path drop counts indexed by stripe, the Data Manager employs a set-associative on-chip memory. Each entry is keyed by a stripe number and stores the drop counts for all paths associated with that stripe. The memory is organized into M sets with N ways per set. The stripe number is split into a set index and a tag: lower bits select the set, while upper bits are matched against tags to identify the appropriate way. A valid bit is used to know if the entry is active or not. Upon receiving an update request from the Preprocessor, the Data Manager computes the target set and way using the stripe number and updates the corresponding per-path drop count. During completion processing, the same mapping is used to retrieve the drop counts for the completed stripe, after which the entry is cleared for reuse. Set associativity is essential at high jitters, where a large number of in-flight stripes may map to the same set. Multiple ways per set allow the Data Manager to tolerate collisions without stalling updates or evicting active state.
