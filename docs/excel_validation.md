# Excel Pivot Table Validation

![Excel Pivot Table](excel_screenshot.png)

**Validation Statement & Insights:**
1. Cross-checked SQL aggregate output against an Excel pivot table on the exported `orders_fact` data to confirm the SQL `GROUP BY` logic was correct. 
2. **Order Volume:** SP leads with 40,501 orders, matching SQL outputs perfectly. The Grand Total across all states is 96,478 orders.
3. **Delivery Delay Insights:** The average `delay_days` across all states are negative (Grand Total average: -10.96 days), meaning that customers are actually receiving orders *before* the estimated delivery date on average. This is a very interesting data insight!
