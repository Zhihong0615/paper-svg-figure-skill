# Paper Context — Figure 4
- **Paper**: DGNNFlow: A Streaming Dataflow Architecture for Real-Time Edge-based Dynamic GNN Inference in HL-LHC Trigger Systems
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-198.pdf`

## Caption
> Fig. 4. DGNNFlow Architecture for Real-time Edge-based Dynamic GNN Inference

## Citing Paragraphs in Paper
- **[p.3]** Our proposed architecture is illustrated in Fig. 4. Dataflow for each GNN layer starts from BRAM-based Input Node Embedding (NE) buffer, which is partitioned into Pedge banks and can be read by Pedge Enhanced MP Units in parallel to receive source node embeddings. Node Embedding Broadcast stores copy of node embeddings from Input NE buffer in BRAM-based Intermediate NE buffer and broadcasts target node embeddings via streaming FIFOs to all Enhanced MP Units. Each Enhanced MP Unit selectively captures target node embeddings, computes edge embeddings and sends messages via streaming FIFOs to MP-to-NT adapter, which aggregates
