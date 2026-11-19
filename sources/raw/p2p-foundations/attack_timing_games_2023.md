
# Time is Money: Strategic Timing Games in Proof-of-Stake Protocols, Schwarz-Schilling, Saleh, Thiery, Pan, Shah, Monnot, arXiv 2305.09032 (2023-05-15)

Source: https://arxiv.org/abs/2305.09032
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(1, 30), (296, 335), (390, 440)].

```text
arXiv:2305.09032v1 [cs.GT] 15 May 2023                       Time is Money: Strategic Timing Games
                                                                       in Proof-of-Stake Protocols

                                                                          Caspar Schwarz-Schilling1, Fahad Saleh2, Thomas Thiery1,
                                                                               Jennifer Pan3, Nihar Shah3, and Barnab� Monnot1

                                                                                                         1 Ethereum Foundation
                                                                   {caspar.schwarz-schilling,thomas.thiery,barnabe.monnot}@ethereum.org

                                                                                                        2 Wake Forest University
                                                                                                               saleh@wfu.edu
                                                                                                              3 Jump Crypto

                                                                                                   {jpan,nshah}@jumptrading.com

                                                 Abstract. We propose a model suggesting that honest-but-rational consensus participants may play tim-
                                                 ing games, and strategically delay their block proposal to optimize MEV capture, while still ensuring
                                                 the proposal's timely inclusion in the canonical chain. In this context, ensuring economic fairness among
                                                 consensus participants is critical to preserving decentralization. We contend that a model grounded in
                                                 honest-but-rational consensus participation provides a more accurate portrayal of behavior in economi-
                                                 cally incentivized systems such as blockchain protocols. We empirically investigate timing games on the
                                                 Ethereum network and demonstrate that while timing games are worth playing, they are not currently
                                                 being exploited by consensus participants. By quantifying the marginal value of time, we uncover strong
                                                 evidence pointing towards their future potential, despite the limited exploitation of MEV capture observed
                                                 at present.

                                        1 Introduction

                                        Consensus protocols are typically evaluated based on their ability to maintain liveness and safety [11], referring to
                                        the regular addition of new transactions to the output ledger in a timely manner, and to the security of confirmed
[...]
appropriately. While a sufficiently decentralized committee of validators is an existing feature of these protocols,
our model further highlights its role in enforcing timeliness at equilibrium, as described in Section 3.1.

4 An empirical case study: Ethereum

Following a formal analysis of the coordination game between proposers and attesters, we now investigate the
occurrence of such strategic timing games in real-world systems. To this end, we examine Ethereum, an ideal
candidate for the empirical analysis of potential timing games, owing to its mature MEV market structure and
the availability of accessible, informative data points.

    We show that timing games are indeed worth playing. However, we find that proposers do not delay their
block release with the intention to capture more MEV. Instead, we find that delays are mostly due to latency
in their signing processes. Thus, we can conclude that timing games are rational to engage in, but do not yet
occur to their full possible extent.

6  Caspar Schwarz-Schilling, Fahad Saleh, Thomas Thiery, Jennifer Pan, Nihar Shah, and Barnab� Monnot

4.1 Consensus mechanism

The Ethereum consensus mechanism is a composite of two protocols: variants of LMD GHOST [29] and Casper
FFG [9], often referred to together as Gasper [10]. In this paper, we focus exclusively on Ethereum's available
chain that is built roughly following LMD GHOST. This is because timing games only occur on the available
chain. Within this protocol, time progresses in 12-second slots [3]. For each slot, one consensus participant,
referred to as a validator, is selected as the block proposer. According to the honest validator specifications [4],
which define the rules for honest protocol participation, a block should be released at the beginning of the slot
(0 seconds into the slot). Furthermore, the protocol selects a committee of attesters from the validator set who
vote on what they consider to be the latest canonical block as soon as they hear a valid block for their assigned
slot, or 4 seconds into the slot, whichever comes first [4]. We refer to this 4-second mark as the attestation
deadline. This dynamic, in which block proposers must release their block early enough for attesters to receive
it via the peer-to-peer network before the attestation deadline, results from the attestation deadline serving as
a coordination Schelling point [27]. It is worth noting that the honest validator specification prescribes block
proposers to release their block at the beginning of the slot, while attesters only attest 4 seconds into the slot
(unless a valid block is heard prior to the attestation deadline). This opens up room for block proposers to
release their block strategically--i.e., as late as possible while ensuring they accumulate a sufficient share of
attestations.

4.2 Block production process

To assess the potential benefits of timing games for block proposers, it is important to comprehend the value of
time and the process by which MEV opportunities are captured in the block proposing process. In Ethereum,
[...]
block originated from the ultra sound relay for nearly 85,000 of these slots, and so we measure timestamps
and other properties for those slots when investigating winning bids specifically. Finally, we augmented the
winning slots with various on-chain measures from the execution layer (EL) and consensus layer (CL), such as
attestations and aggregations, using a combination of analytical tools like Dune and direct observation of the
peer-to-peer network.

4.4 Are timing games worth playing?

Marginal value of time Timing games offer potential for substantial profit due to the increased MEV
opportunities they provide. First, we assess whether timing games are worth playing for proposers, by estimating
the incremental MEV gained per second. We utilize all bids submitted by builders from the ultra sound relay
to examine the relationship between the timestamp at which the relay received a bid submitted by a builder
(receivedAt timestamp relative to the slot boundary) and the bid value, residualized against slot fixed effects
to account for differences between low- and high-MEV regimes and other unobservable forms of heterogeneity.
5 An honest participant will request the block header shortly before slot n such that the block can be released on time,

   at the beginning of slot n (t = 0ms).

8  Caspar Schwarz-Schilling, Fahad Saleh, Thomas Thiery, Jennifer Pan, Nihar Shah, and Barnab� Monnot

We then fit a regression line to this relationship, obtaining a slope with a coefficient of 0.0065 ETH per second,
which represents our estimate for the marginal value of time. Figure 2 depicts the linear increase in median bid
values over the slot duration on a point-by-point basis, and the distribution of bid receival times, indicating
that most bids are submitted between four seconds before the slot boundary to one second after. This analysis
shows there exists a positive marginal value of time, indicating that a rational block proposer would participate
in timing games.

Fig. 2: Analysis of bid values and their distribution over slot duration. The histogram (in blue) shows the
distribution of bid counts across time in seconds. The dark green line represents the median bid value in Ether
(ETH) for each time bin (with its associated IQR in green), residualized against the slot fixed effects that are
estimated in a linear regression of bid on timestamp (dashed red line). The x-axis shows time in milliseconds
relative to the slot boundary, the left y-axis displays the residualized bid value in ETH, and the right y-axis
displays the count of bids.

4.5 Are block proposers playing timing games?

Having shown that timing games are worth playing, we turn our attention to whether proposers are currently
taking advantage of the opportunity to accumulate more MEV by committing to a bid later than foreseen by
the honest validator specifications.

Characterizing late block signing behavior First, we investigate whether block headers and associated
bids are signed by proposers later than the slot boundary (t = 0), the time stipulated by the honest protocol
specifications to broadcast their block to the network. We observe that winning bids are signed by proposers
approximately 774 ms after the slot boundary (t(111573) = 575.5, p < 1�10-20, using a two-tailed paired Student
t test) and about 513 ms after the relay made the bid eligible (t(111573) = 472.6, p < 1 � 10-20, using a two-tailed
paired Student t-test). Figure 3a displays the distribution of timings for winning bids, based on ultra sound relay
timestamps for bid reception from the builder (receivedAt, median = 157ms), eligibility for proposer signing
(eligibleAt, median = 260ms), and the actual signing by proposers (signedAt, median = 774ms). To better
understand the reasons behind late-signing behavior by proposers, we map validator public keys to their staking
entities and CL clients, see Figure 3b and 3c respectively). Validator to staking entity mappings were obtained
via a combination of open source data sets 6, and validator to client mappings were obtained using blockprint
[...]
```
