# Zippto Night Owl: Post-Launch Review & Recommendations

**To:** Chief Financial Officer  
**From:** Analytics Team  
**Date:** December 23, 2026  
**Period Covered:** September 28 – November 22, 2026 (56 nights)

---

## Summary

Since launching Night Owl on September 28, 2026, night orders (00:00–03:59 IST) have grown to **29,343 delivered orders**, or **16.89%** of our 173,726 post-launch orders. The service is reliable, with **80.31%** on-time delivery compared to **66.58%** during the day, and customers come back (**85.72%** repeat rate among night buyers).

Financially, however, Night Owl lost **₹631,513.42** over these 56 nights (**-₹21.52 per order**), compared to **+₹97.17 per order** during the day.

The core finding is simple: **keep Night Owl running, but do not roll out free delivery.** Every night order already clears **+₹48.71** in variable margin before fixed store overhead (`₹2,300` per store-night). The loss is caused by running too many under-utilized stores in Gurugram and Hyderabad.

---

## 1. Day vs. Night Performance (Since Launch)

| Metric | Day (06:00–23:59 IST) | Night (00:00–03:59 IST) | Difference |
| :--- | ---: | ---: | ---: |
| Delivered orders | 144,383 | 29,343 | 16.89% night share |
| Average order value (GMV) | ₹575.30 | ₹475.08 | -₹100.22 |
| Goods margin (22% of GMV minus discount) | ₹123.99 | ₹102.13 | -₹21.86 |
| Average delivery fee | ₹15.00 | ₹11.58 | -₹3.42 |
| Rider cost per order | -₹34.81 | -₹58.00 | +₹23.19 higher at night |
| Packaging cost per order | -₹7.00 | -₹7.00 | — |
| **Variable CM per order** | **+₹97.17** | **+₹48.71** | **-₹48.46** |
| Fixed night store cost per order | ₹0.00 | -₹70.23 | `896 store-nights × ₹2,300` |
| **Total CM per order** | **+₹97.17** | **-₹21.52** | **-₹118.69** |
| On-time delivery % | 66.58% | 80.31% | +13.73 pp |
| Refund rate (% of GMV) | 1.81% | 2.72% | +0.91 pp |

![Net GMV by City Since Launch](figures/chart_q2_net_gmv_by_city.png)
![Order Volume and On-Time % by Hour](figures/chart_q5_hourly_volume_ontime.png)

*Data quality note:* Analysis is based on 316,981 clean delivered orders over 16 weeks (reconciled identically in Python and MySQL 8.0) after removing 3,702 duplicate `(order_id, status)` rows, filtering out test orders, and converting 102,224 `legacy_pos` UTC timestamps to IST. All `-R` refund rows were matched back to their original delivered orders.

---

## 2. City-Level Unit Economics & Break-Even

With ₹48.71 in average variable margin per night order and ₹2,300 in fixed nightly store cost, each night store needs **47.22 orders per night** to break even. Network-wide we average **32.75 orders per store-night**, which hides a sharp split across the four cities:

| City | Night Stores | Night Orders | Actual / Store-Night | Break-Even / Store-Night | Gap | CM / Order | Total Night CM |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bengaluru | 4 | 10,070 | 44.96 | 46.57 | -1.61 | -₹1.77 | -₹17,815.72 |
| Mumbai | 4 | 8,973 | 40.06 | 47.91 | -7.85 | -₹9.41 | -₹84,421.58 |
| Hyderabad | 4 | 5,061 | 22.59 | 46.32 | -23.73 | -₹52.14 | -₹263,896.17 |
| Gurugram | 4 | 5,239 | 23.39 | 48.23 | -24.85 | -₹50.65 | -₹265,379.95 |
| **Total** | **16** | **29,343** | **32.75** | **47.22** | **-14.47** | **-₹21.52** | **-₹631,513.42** |

![Night Contribution Margin per Order by City](figures/chart_q7_night_cm_by_city.png)
![Night Orders per Store-Night: Actual vs Break-Even](figures/chart_night_breakeven_by_city.png)

Gurugram and Hyderabad together generate **83.8%** of total night losses (-₹529,276.12 out of -₹631,513.42) because they sit at less than half of break-even volume. Bengaluru is only 1.6 orders per store-night away from breaking even on its own.

---

## 3. Free-Delivery Experiment Results

We tested removing the delivery fee on night orders across 42,000 assigned users (`control`: 20,902, `free_delivery`: 21,098). The split passed the sample ratio check (χ² = 0.9147, *p* = 0.3389).

| Metric | Control | Free Delivery | Change & Significance |
| :--- | ---: | ---: | :--- |
| Night orders per assigned user | 0.6501 | 0.7467 | +0.0966 (**+14.85%**), 95% CI [0.0670, 0.1262], *p* = 1.66×10⁻¹⁰ |
| Conversion (users with ≥1 night order) | 21.18% | 21.53% | +0.35 pp (*p* = 0.3773, not significant) |
| Night GMV per assigned user | ₹308.51 | ₹355.09 | +₹46.57 |
| Night variable CM per assigned user | ₹40.30 | ₹27.82 | **-₹12.48** (*p* = 5.50×10⁻⁴⁸) |

![Night Orders per Assigned User with 95% CI](figures/chart_q12_experiment_lift.png)

Free delivery clearly increased order volume, but it did so by getting existing night buyers to order more often rather than bringing in new customers. Giving up the delivery fee cost more than the extra margin from those additional orders, leaving the business ₹12.48 worse off per assigned user. We should not roll out blanket free delivery.

---

## 4. Recommendations (Next 60 Days)

1. **Consolidate Gurugram and Hyderabad from 4 night stores to 2 hubs each.**  
   Closing 4 under-utilized night stores saves **₹515,200** per 8-week cycle (`4 × 56 × ₹2,300`). If all current demand shifts to the remaining 2 hubs per city, Gurugram moves to **46.78** orders/store-night and Hyderabad to **45.19**, cutting the network-wide 8-week loss from **-₹631,513** down to roughly **-₹116,313** (an illustrative ceiling before accounting for any longer delivery distances or minor order drop-off). Track delivery time and cancellation rate weekly after the shift.

2. **Keep standard fees in Bengaluru and Mumbai and push basket size.**  
   Bengaluru and Mumbai need only +1.6 and +7.9 orders per store-night to turn profitable. Rather than cutting delivery fees, test small late-night bundles to lift the average night basket (currently ₹475.08 vs. ₹575.30 during the day).

3. **Test a minimum-order threshold instead of blanket free delivery.**  
   If we want to keep using free delivery as a growth lever, restrict it to night orders of ₹599 or higher so the extra goods margin covers the waived fee.

4. **Review night refund causes.**  
   Night refunds run at 2.72% of GMV versus 1.81% during the day. Checking whether the gap comes from late-night stockouts, missing items, or packaging errors is a straightforward way to recover lost margin without touching pricing.