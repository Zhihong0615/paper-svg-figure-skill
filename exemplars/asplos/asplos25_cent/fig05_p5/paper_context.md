# Paper Context — Figure 5
- **Paper**: PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference
- **Venue**: asplos 2025
- **PDF**: `pdf/asplos/asplos25_cent.pdf`

## Caption
> Figure 5. CXL Device Architecture.

## Citing Paragraphs in Paper
- **[p.5]** Inter-Device Communication. Figure 5 shows the ar- chitecture of a CXL device. Communication between CXL devices involves the Shared Buffer and is orchestrated by the inter-device communication controller in conjunction with the CXL port. We introduce a broadcast primitive, al- lowing one CXL device to write data to multiple devices through a single request. The standard CXL.mem protocol lacks this support. We implement it by using one of the re- served header codes within the Header slot (H-slot) of the
- **[p.6]** In Figure 5, CENT instructions are transmitted from the host to a 2MB instruction buffer in each device. These in- structions are further distributed to PIM channels and PNM units. Standard read/write transactions are dispatched to PIM controllers similar to non-PIM memory modules. CENT arithmetic instructions are decoded into micro-ops and sub- sequently directed to PIM controllers and PNM units.
- **[p.10]** Figure 12 illustrates the breakdown of CXL controller cost per CENT CXL device (Figure 5). The CXL controller costs are broken down into die, packaging and Non Recurring Engineering (NRE) cost components [49, 71]. Die cost is de- rived from the wafer cost, considering the CXL controller die area (19.0𝑚𝑚2 in 7nm) and yield rate. A 300mm diameter 7nm wafer costs $9,346 with a defect density of 0.0015 per 𝑚𝑚2 [71]. Cost of 2D packaging is assumed to be 29% of chip
