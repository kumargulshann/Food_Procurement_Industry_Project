# Problem Hypotheses

## Core Hypothesis
**"Implementing an AI-driven multi-supplier split recommendation engine will reduce total procurement costs by 4-6%, decrease stockout events by 20%, and reduce perishable wastage by 15% compared to the current single-supplier heuristic baseline."**

## Supporting Hypotheses

### Hypothesis 1: Shelf-Life vs. Volume Discount Trade-off (Wastage Reduction)
**Observation:** Procurement teams often chase bulk discounts (e.g., ordering 5 tons of Fresh Spices to save ₹15/kg), which exceeds the 30-60 day shelf life consumption capacity.
**Hypothesis:** If an AI algorithm constrains order quantities dynamically by tying consumption forecasts to shelf-life limits, the financial loss from expired goods will drop, offsetting the missed bulk discounts and leading to a lower Net Landed Cost.

### Hypothesis 2: Supplier Risk Diversification (Stockout Reduction)
**Observation:** Relying on the lowest-bidding supplier for 100% of a critical item (like Sugar or Milk Powder) leads to stockouts when that supplier faces logistics failures.
**Hypothesis:** Splitting orders (e.g., 80% to Primary Supplier, 20% to Secondary Local Supplier) carries a slight premium upfront but mathematically minimizes the Expected Value of stockout losses (line stoppages, emergency air-freight) by at least 25%.

### Hypothesis 3: Market Price Timing (Cost Optimization)
**Observation:** Prices for commodities like Cooking Oils (365 days shelf life) fluctuate significantly on a weekly basis. Buyers currently buy on a rigid monthly schedule.
**Hypothesis:** If the AI Simulator ingests historical price trends and recommends "pulling forward" purchases when prices dip (subject to warehouse capacity constraints), total spend on stable commodities will decrease by 3-5% annually.

### Hypothesis 4: Quality & Yield Correlation
**Observation:** Not all ₹/kg prices are equal. Cheaper wheat might have higher moisture content, leading to lower yield on the production line.
**Hypothesis:** By incorporating historical QC pass rates and production yield data into the supplier risk score, the AI will naturally deprecate artificially cheap suppliers, improving overall manufacturing efficiency.
