# Paper Context — Figure 6
- **Paper**: TAPAS: Thermal- and Power-Aware Scheduling for LLM Inference in Cloud Platforms
- **Venue**: asplos 2025
- **PDF**: `pdf/asplos/asplos25_tapas.pdf`

## Caption
> Figure 6. GPU and memory temperature over time alongside inlet temperature.

## Citing Paragraphs in Paper
- **[p.4]** Figure 7. GPU temperature as a function of inlet tempera- ture and GPU power load over 10 minutes using data from Figure 6. The figure includes a regression curve based on inlet temperature and GPU load.
- **[p.4]** GPU temperature. Once the inlet air enters the server, the fans circulate the cold air to cool down the server compo- nents (e.g., GPUs and their memory). Figure 6 shows the GPU and memory temperature, along with the inlet and outlet temperature, and GPU power for an example server running tests for this work over 45 days. For confidentiality, we display results from a test server running non-production workloads. The GPU memory is warmer than the GPU and there is an offset between inlet and outlet. Figure 7 displays a linear regression of the temperature of one GPU compared to the inlet temperature and GPU load. This regression has a mean absolute error of less than 1°C. The GPU temperature is sensitive to both the GPU load and the server inlet tem- perature. This regression also captures the inlet temperature increase caused by power leakage [2].
- **[p.5]** Figure 8. Sorted GPU temperatures for 8 GPUs correspond- ing to the data in Figure 6.
- **[p.6]** workloads (e.g., Figure 6). Server power is strongly correlated with GPU load [48, 65]. Even when idle, servers consume significant power, similar to traditional CPU servers [39]. Besides GPU power, a substantial portion is drawn by fans, storage, memory, CPUs, and other components [48]. For each server 𝑠, we used polynomial regression to generate a function 𝑓𝑝𝑜𝑤𝑒𝑟(LoadGPU 𝑔,𝑠), which accounts for fan power and other components that also depend on load. Power imbalance across rows. Row power utilization is the aggregation and multiplexing of individual server power. Figure 10 shows the power draw of four sample rows in a datacenter over a week. We see that the power draw has significant variation across rows. We quantify this behavior at scale in Figure 10, which shows the CDF of P50 and P99 power draw across 100 rows in a subset of our datacenters. The figure shows a heavy tail pattern: 50%, 75%, and 90% of the rows draw 28%, 18%, and 10% less P99 power than the most power-hungry row, respectively.
