leobago | 2026-01-15 13:55:51 UTC | #1

This study was done by [MigaLabs](https://migalabs.io).

## Executive Summary

This report presents an empirical analysis of Ethereum’s blob throughput and network stability following the Fusaka hard fork and subsequent Blob-Parameter-Only (BPO) updates. The study examines blob distribution patterns, missed-slot correlations, and overall network health over a multi-month observation period.

**Key findings raise significant concerns:**

* **Capacity underutilization**: The network is not reaching the target blob count (14). The median has actually decreased since BPO1, and high blob counts (16+) remain extremely rare.
* **Elevated miss rates at high blob counts**: Miss rates at 16+ blobs range from 0.77% to 1.79%, more than double the baseline rates at 0-14 blobs (\~0.50%).
* **Recommendation**: No further BPO updates should be considered until miss rates at high blob counts normalize and there is demonstrated demand for the current capacity.

### Timeline of Events

| Event | Date | Description |
|----|----|----|
| **Data Collection Start** | October 1, 2025 | Baseline measurement period begins |
| **Fusaka Hard Fork** | December 3, 2025 | Fusaka hard-fork takes place, no blob parameter changes |
| **BPO Update** #1 | December 9, 2025 | Target blobs increased from 6 to 12, and max from 9 to 15 |
| **BPO Update** #2 | January 7, 2026 | Target blobs increased from 12 to 14, and max from 15 to 21 |

## Analysis

### Blob Distribution per Slot

The temporal evolution of blob counts per slot was recorded throughout the observation period, along with the corresponding missed slot data. Figure 1 presents the daily distribution of blobs per slot as a boxplot, with missed slot counts overlaid on the secondary axis (90 days).

![blobs_per_day_boxplot|690x295](upload://l3mMCqz3NeraMDF48zL36XAPauy.png)

*Figure 1: Boxplot showing the daily distribution of blobs per slot (left axis) and the number of missed slots per day (right axis). Vertical dashed lines indicate protocol upgrade events.*

The data reveals several noteworthy observations:

1. **Target capacity not being reached**: Despite the increased blob limits, the network is not approaching the new target capacities. The median blob count has actually decreased since BPO1, from 6 blobs per slot to 4 blobs per slot. High blob counts (16+) are extremely rare, occurring only 165-259 times each, out of over 750,000 total slots observed.

2. **Capacity expansion without demand**: The successive BPO updates have expanded theoretical capacity, but actual utilization has not followed. This raises questions about the necessity of further capacity increases when current limits are far from being reached.

### Missed Slot Correlation Analysis

To investigate potential correlations between blob counts and subsequent missed slots, we analyzed the frequency of missed blocks following slots with varying blob counts since the Fusaka hard-fork (40 days). We leave out the first couple of days after Fusaka, as there was an abnormal number of missed slots those two days.

![blobs_before_missed|690x414](upload://1oN6lZfRzFBDdzm3s3usxK7luDb.png)
*Figure 2: Absolute count of missed blocks categorized by the number of blobs in the preceding slot.*

The raw data in Figure 2 suggests a higher incidence of missed blocks following slots with zero or few blobs. However, this observation requires normalization to account for the non-uniform distribution of blob counts across the network.

![blob_distribution|690x414](upload://l7R5iwTEaE3clduIznt7Qo9BKJQ.png)

*Figure 3: Distribution of blob counts across all observed slots, demonstrating the non-uniform frequency of different blob counts.*

To obtain an accurate assessment of miss probability, we computed the normalized miss rate using the following formula:

```
                    Missed blocks after slots with X blobs
Miss Rate(X) =  ———————————————————————————————————————————  × 100
                       Total slots with X blobs
```

![miss_rate_by_blobs|690x414](upload://mDrnAZcD8FESJntQBi5UEBNXhV2.png)

*Figure 4: Probability of a missed block following a slot with a given number of blobs.*

The normalized analysis reveals alarming patterns:

* **Baseline miss rate (0-15 blobs)**: Ranges from 0.32% to 0.75% across blob counts, with an average around \~0.5%.
* **Significantly elevated miss rates at 16+ blobs**: Miss rates climb sharply, ranging from 0.77% to 1.79%. At 21 blobs, the miss rate reaches 1.79%—more than **three times higher** than the average \~0.5% rate observed at lower blob counts. This represents a concerning degradation in network reliability when processing high blob counts.

### Consecutive Missed Slots by Blob Count (for 10+ blobs)

| Blob Count | Total Slots | Missed Slots | Miss Rate (%) |
|----|----|----|----|
| 10 | 7880 | 46 | 0.58 |
| 11 | 6723 | 47 | 0.70 |
| 12 | 4717 | 22 | 0.47 |
| 13 | 3431 | 16 | 0.47 |
| 14 | 3088 | 10 | 0.32 |
| 15 | 3213 | 24 | 0.75 |
| 16 | 259 | 2 | 0.77 |
| 17 | 201 | 2 | 1.00 |
| 18 | 207 | 2 | 0.97 |
| 19 | 165 | 2 | 1.21 |
| 20 | 191 | 2 | 1.05 |
| 21 | 224 | 4 | 1.79 |

### Statistical Considerations

The dataset for high blob counts (16+) remains limited, with sample sizes ranging from 165 to 259 slots per blob count, compared to tens of thousands for lower counts. However, the consistent pattern of elevated miss rates across all high blob counts (16-21) is concerning. Even with limited samples, the trend is clear: higher blob counts correlate with higher miss rates. If these elevated rates persist or worsen as demand increases, network stability could be seriously compromised.

## Conclusions

1. **Capacity not being utilized**: The network is not reaching the new target capacities. The median blob count has decreased since BPO1, and high blob counts (16+) remain extremely rare. There is no evidence of demand pressure that would justify further capacity increases.

2. **Alarming miss rates at high blob counts**: Slots containing 16+ blobs exhibit miss rates of 0.77-1.79%, representing a significant increase over the 0.5% baseline observed at 0-15 blobs. This pattern indicates that the network infrastructure is struggling to handle high blob counts reliably.

3. **Risk of network instability**: If demand were to increase and high blob counts became more common, the current elevated miss rates could compound and threaten network stability. The data suggests the network is not ready for sustained operation at high blob counts.

4. **No further BPO updates until stabilization**: Further increases to blob capacity should not be considered until:

   * Miss rates at high blob counts (16+) return to baseline levels (\~0.5% or below)
   * There is demonstrated demand that actually utilizes the current capacity

5. **Continued monitoring required**: The network should be observed operating at current limits before any changes are made. Premature capacity increases the risk of breaking the network if L2 protocols begin utilizing the expanded limits while the underlying infrastructure cannot reliably support them.

## Methodology

This study was conducted by MigaLabs using this [code](https://github.com/migalabs/eth-research/blob/358bb39d571512f931914017dec01bb043e89d08/blobs/load_blobs.py).

-------------------------

hyeonleee | 2026-03-21 14:27:40 UTC | #2

Thanks for the easy-to-follow article about the blob situation in Ethereum. As you pointed out, the sample size for 16+ blob blocks is very limited. To justify limiting BPO updates, you'll need not only deeper statistical analysis on correlation but also a logical analysis on causation for missed blocks by high blob counts.

-------------------------

leobago | 2026-04-09 10:25:41 UTC | #3

Hi @hyeonleee,

Thanks for your interest in our study.
We have repeated the evaluation 100 days after the Fuska hard fork to gain a bit more of statistical confidence in our results. Here is what we found:

The observations from 100 days after the Fusaka hard fork provide a materially clearer picture of the network’s behavior under blob-carrying workloads, particularly regarding block production reliability and throughput utilization.
 
![miss_rate_by_blobs|690x414](upload://2cj0f93cWCHmqMhLQQRl2sZXyOv.png)

First, the disappearance of the previously observed correlation between a high blob count and increased probability of missing the subsequent slot is a strong indication that the bottlenecks identified in the pre-Fusaka regime have been effectively mitigated. Apparently, one of the CL clients was experiencing database issues due to high blob counts. Previously, large blob payloads introduced measurable strain on proposer duties—likely due to a combination of data propagation latency, execution/validation overhead, and builder-proposer coordination inefficiencies. The fact that this updated data shows a uniform probability of missing a block regardless of blob count suggests that these constraints have been alleviated. In practical terms, this points to improvements in the client-side handling of blob verification and inclusion. The system now appears to have reached a regime where blob-related load is no longer a first-order factor in proposer performance. 

![blob_distribution|690x414](upload://osz7q9eeMNkdCMztwONNdnfYi9P.png)

However, while reliability under load has improved, the second observation highlights a more structural limitation: the network is still operating far below its intended blob throughput capacity. The persistently low mean number of blobs per slot indicates that demand for blob space—or the effective supply pipeline feeding it—is insufficient to stress the system. This is critical because many of the protocol’s scaling assumptions, particularly those related to data availability sampling and blob fee markets, are predicated on sustained high utilization. In the absence of such conditions, the system is effectively being evaluated in a low-load regime, which is not representative of its target operating envelope. 

![blobs_before_missed|690x414](upload://1bVRBbHyb0tyOkrskpJLBZjAHOx.png)

This mismatch has important implications for performance characterization. Systems that behave robustly under low or moderate load can exhibit qualitatively different dynamics when pushed toward saturation. For example, latency distributions, mempool dynamics, fee market stability, and builder competition can all shift nonlinearly as utilization increases. The absence of missed-slot correlation with blob count under current conditions is reassuring, but it does not guarantee similar behavior when the blob count approaches protocol limits over extended periods. In particular, second-order effects—such as network congestion, cross-client heterogeneity, and builder centralization pressures—may only emerge under sustained high throughput.

![blobs_per_day_boxplot|690x295](upload://zeEZMqSFjb7sDGcsAyhmeoXpzDA.png)

In summary, the post-Fusaka data presents a mixed but informative outcome. On one hand, the removal of blob-induced proposer instability is a significant success, indicating that the protocol and client implementations have matured to handle large data payloads without compromising block production. On the other hand, the continued underutilization of blob capacity means that the network has not yet been tested in the regime it was designed for. As a result, while current observations confirm robustness under present conditions, they leave open critical questions about behavior under sustained high throughput—questions that can only be answered once demand scales to match the protocol’s intended capacity.

-------------------------

