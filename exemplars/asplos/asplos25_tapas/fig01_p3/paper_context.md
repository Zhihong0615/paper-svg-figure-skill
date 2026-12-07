# Paper Context — Figure 1
- **Paper**: TAPAS: Thermal- and Power-Aware Scheduling for LLM Inference in Cloud Platforms
- **Venue**: asplos 2025
- **PDF**: `pdf/asplos/asplos25_tapas.pdf`

## Caption
> Figure 1. Sample datacenter layout illustrating 80 racks organized into 8 rows with 4 cold aisles. The rack color represents the inlet temperatures for the top server.

## Citing Paragraphs in Paper
- **[p.3]** Datacenters are usually arranged in aisles composed of two rows. Figure 1 illustrates an example of airflow within one of the rooms in one of the datacenters. The air handling units (AHUs) in each row blow cold air from the datacenter- level cooling devices (e.g., adiabatic cooling towers in evapo- rative cooling) into the cold aisle. The servers use fans with modulated speeds based on activity to draw cold air from the front, pass it through the server (including the GPUs), and exhaust the heated air into the hot aisle. The cooling devices then take this hot air and cool it down again. To avoid heat recirculation (i.e., hot air returning to the cold aisle), the airflow provided by the AHUs must exceed the airflow consumed by the servers in the cold aisle.
- **[p.4]** hotspots. Figures 2 and 3 show how Server 1 is consistently warmer (∼2°C) than the other two. Figure 1 shows that the median temperature across racks and rows varies: the end of some rows is warmer than others because of airflow and construction differences. These airflow patterns are hard to estimate beforehand and require measuring them empiri- cally or expensive simulations. Figure 4 shows the median temperature over the three months depending on the physi- cal entity. For each physical entity (i.e., index on x-axis), the figure shows the average temperature of that entity across a subset of our datacenters. It represents how temperature varies spatially across physical entities. Some rows have tem- peratures up to 1°C higher than others, with racks within a row showing differences of up to 2°C. The height within the rack has a minor impact.
