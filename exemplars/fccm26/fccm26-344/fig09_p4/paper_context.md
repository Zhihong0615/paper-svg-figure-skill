# Paper Context — Figure 9
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Figure 9. Both tasks and requests arrive at the remote task server through the inter-FPGA AXI4 Stream connection. The information is forked to a demux and the control finite state machine (FSM). The FSM controls the demux, the request generator, and the local network reader based on the rationale described in the previous paragraph. On receiving a request, it is either served or forwarded to the next FPGA on the network based on the scheduler status. When serving a request, the request is first suppressed, and the local network reader then fetches tasks from the local network and writes them to the requesting FPGA through the inter-FPGA master. To send a request, the request generator creates one targeting the

## Citing Paragraphs in Paper
- **[p.4]** The internal design of the remote task server is shown in Figure 9. Both tasks and requests arrive at the remote task server through the inter-FPGA AXI4 Stream connection. The information is forked to a demux and the control ﬁnite state machine (FSM). The FSM controls the demux, the request generator, and the local network reader based on the rationale described in the previous paragraph. On receiving a request, it is either served or forwarded to the next FPGA on the network based on the scheduler status. When serving a request, the request is ﬁrst suppressed, and the local network reader then fetches tasks from the local network and writes them to the requesting FPGA through the inter-FPGA master. To send a request, the request generator creates one targeting the
- **[p.5]** Fig. 9: Remote task server architecture. The Steal/Serve signal informs the FSM of the local scheduler status. When starving locally, the FSM drives the request generator to send a request to the inter-FPGA network. Demux routes arriving tasks to the local scheduler. When tasks are locally abundant, the control FSM listens for incoming requests. If a request is received, the FSM informs the local network reader to read and send tasks to the requesting FPGA.
