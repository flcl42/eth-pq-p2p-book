# WOOF protocol variants: performance and adversarial evaluation

*Version of 3 December 2026. Every figure is round 1 of seed 42, at 928 hosts unless it says 3,713. A second seed (43) is in for most cells of the Rust stack without adversaries (see Caveats), and for three of the withholder and liar cells where SEACAST beat KW4 (table under "Withholders and liars").*

This report sets SEACAST, in the configurations the WOOF problem needs (SW, for SEACAST for WOOF), against Kamil's variants (KW, for Kamil's WOOF) and two announce-and-pull references, in Kamil's simulator leansim, on the proof distribution scenarios of his reports. Every protocol here is a WOOF in the broad sense: each aims to solve the aggregate distribution problem, getting every aggregate proof to every node fast. Both families run on top of Waggle: the KW variants are leansim's Waggle mode, and the SW profiles reach their peers through SEACAST's Waggle binding (seacast-rs in leansim's Rust host, seacast-go over go-waggle in a Go host). So the comparison is between protocols on the same messaging layer. Of the references, AP-Waggle runs on Waggle too; AP-RR and the two gossipsubs do not.

## In short

- **SW-Pull+2 performs on par with KW4, the strongest of Kamil's variants, in the normal setting, and handles adversaries much better. That is why we recommend it.**
  - **Under attack it takes 34 to 62 % less time than KW4.** Withholders announce but never answer a request; liars also announce every chunk of a proof. With 20 % withholders it takes 1,502 against 3,400 ms with 1 proof (−56 %), 3,576 against 5,397 with 4 staggered proofs (−34 %), and 3,046 against 4,757 with 4 together (−36 %). With liars it takes 1,633 against 3,650 ms at 20 % (−55 %) and 2,608 against 6,875 at 40 % (−62 %). Every honest host gets every proof in each of these cells.
  - **In the normal setting it is level with KW4, at about 12 % more bytes.** With 1 proof it takes 1,185 against 1,238 ms (−4.3 %), at 4.35 against 3.86 MB a host (+12.7 %). With 4 staggered proofs it takes 3,173 against 3,175 ms, at 17.24 against 15.37 MB (+12.2 %). It was not run with 4 or 8 proofs released together without adversaries.
  - **The price under attack is bytes.** It sends 7 to 19 % more than KW4 with withholders (5.16 against 4.81 MB with 1 proof, 20.83 against 19.21 with 4 staggered, 27.66 against 23.26 with 4 together), and 32 % and 67 % more with 20 % and 40 % liars (5.11 against 3.87 MB; 6.51 against 3.90). Part of the liar gap is KW4's own: its honest hosts serve no liar, so liars lower KW4's bytes.
  - **How it works.** No host pushes. A host keeps at most one ask open at each peer for a proof, asks another peer after 400 ms, and may keep two asks open beyond the chunks it lacks. Those two spare asks are what keeps a withholder or a liar from stalling it (next point).
  - **Limits.** The liars measured announce every index of a proof; liars that announce only what honest peers announce were not run (see "The compromise"). SW-Pull+2 runs seacast-go in a Go host and KW4 runs in leansim's Rust host, so these rows compare two stacks as well as two protocols. The Go host is the slower one (Caveats), so the comparison likely understates SW-Pull+2. A second seed of three attacked cells keeps the margins: at seed 43 SW-Pull+2 takes 32 to 63 % less time than KW4, against 34 to 62 % at seed 42 (Caveats).
- **The two spare asks are a trade-off.** Without them, SW-Pull matches KW4's bytes within 1 % with 1 proof and with 4 staggered, and is slower there: 1,332 against 1,238 ms with 1 proof (+7.6 %; 1,317 ms and +6.4 % on another build) and 3,263 against 3,175 with 4 staggered (+2.8 %). With 4 together it is 4.2 % faster than KW4 (2,789 against 2,911 ms) at 8.0 % more bytes (21.68 against 20.07 MB), and with 20 % liars it sends 24 % more (4.79 against 3.87 MB). The two spare asks cost at most 2 of 13 chunks: 11.8 % more bytes with 1 proof (4.35 against 3.89 MB) and 12.1 % with 4 staggered (17.24 against 15.38). They buy 11 % less time with 1 proof and no withholders (1,185 against 1,332 ms), 2.8 % with 4 staggered (3,173 against 3,263), 25 % with 20 % withholders (1,502 against 2,015) and 47 % with 20 % liars (1,633 against 3,076).
- **SW-Hybrid (fixed), seacast-rs with local fixes to its pull path that are not upstream, also beats KW4 with withholders, at KW4's bytes or fewer, and with liars, at more bytes.** It takes 13 to 51 % less time than KW4 with withholders (for example 3,230 against 6,525 ms with 40 %, at 6.12 against 6.33 MB), and 24 % less with 8 proofs (5,236 against 6,856 ms) at 43 % fewer bytes (31.96 against 55.62 MB). With liars it takes 68 % of KW4's time at 20 % (2,489 against 3,650 ms) and 52 % at 40 % (3,548 against 6,875), at 23 % and 59 % more bytes (4.75 against 3.87 MB; 6.19 against 3.90). Without adversaries and with 1 proof it is 45 % slower than KW4 (1,801 against 1,238 ms) at 2.1 % more bytes (3.94 against 3.86 MB). Without the fixes, SW-Hybrid (leansim PR), seacast-rs as its pull request to leansim sets it, is 58 % slower than KW4 with 1 proof (1,951 ms), leaves pairs undelivered with 4 and 8 proofs, and takes 13,594 ms with 20 % liars, 9 honest pairs never arriving.
- **The variants where every host pushes are fastest with 1 proof and pay in bytes.** SW-Push (Rust) and SW-Push (Go) take 1,038 to 1,413 ms with 1 proof, with or without adversaries, at 1.3 to 2.1 times KW4's bytes. With 4 proofs SW-Push (Go) takes 3,771 ms staggered and 3,747 together, at 2.2 and 2.7 times KW4's bytes (34.37 against 15.37 MB; 54.54 against 20.07), and SW-Push (Rust) leaves 276 pairs undelivered staggered and takes 19,905 ms together. They don't compete at equal bytes.
- **Of Kamil's variants, KW4 is the strongest here, and without adversaries it sends the fewest bytes of the fast variants.** With withholders SW-Hybrid (fixed) sends fewer (above), and announce and pull always does. KW1 is 9 % slower than KW4 with 1 proof (1,347 against 1,238 ms) at 51 % more bytes (5.84 against 3.86 MB). Announce and pull sends the fewest bytes (3.21 MB) and is 60 % slower (1,976 ms).
- **At 3,713 hosts our KW rows reproduce Kamil's published ones**, within 8.4 % in time and 0.9 % in bytes. The SW-Pull, SW-Pull+2 and SW-Hybrid (fixed) were not run at that size.

## The variants

**Each SW profile is a narrow configuration of one framework.** SEACAST (Segmented, Encoded, Availability-sampled broadCAST) is a framework for broadcasting objects of any type to nodes that want all of an object or only samples of it. Its specification covers coding, push and pull between peers, sampling, scheduling across objects, completion and repair, and the wire bindings. The SW profiles below use a narrow segment of it, the one the WOOF problem needs: every node wants every proof whole, so none of the sampling is used, and a proof is small, 13 chunks. Within that segment they differ in a few settings (which hosts push, how many asks a host keeps open at a peer, how long it waits before asking another) and in the implementation: seacast-rs in leansim's Rust host, or seacast-go in a Go host, both on SEACAST's Waggle binding. They are configurations, not versions of SEACAST, and each result describes the configuration measured, not SEACAST as a whole.

Each SW name says which hosts push: Push (every host), Hybrid (only supernodes), Pull (none). Pull+2 is Pull with two spare asks. A tag in parentheses tells apart two rows of one profile: the implementation for the two Push rows, and the build for the two Hybrid rows.

In every SW profile the proof is cut at 16 KiB into 13 data chunks and 13 parity chunks, and any 13 of them rebuild it. A host offers the chunks it holds, and its peers ask for those they lack; a push budget sends chunks without an ask.

| name | runs in | what it is |
|---|---|---|
| KW1 | leansim (Rust) | Kamil's WOOF as he publishes it (leansim `--modes waggle`). Each proof is cut into 64 pieces, which go out as pushes and as answers to requests. |
| KW2 | leansim (Rust) | KW1, with requests answered oldest proof first. Not shown here. |
| KW3 | leansim (Rust) | KW2, with pushes ordered the same way. Not shown here. |
| KW4 | leansim (Rust) | Segmented announce and pull: KW1 with push window 0 and request delay 0, so pieces are announced and pulled at once (its third setting, ordered pushes, has no effect here). The producer pushes each piece to 2 peers; relays push nothing; a host asks for the rarest piece it lacks from a random holder with no request open for that proof, one request per peer and proof, and asks another holder after 550 ms (500 ms plus 16 µs a byte of piece). |
| KW5 | leansim (Rust) | KW4, with requests answered oldest proof first. Not shown here. |
| AP-Waggle | leansim (Rust) | Announce and pull of the whole proof, as frames on one Waggle topic. A reference. |
| AP-RR | leansim (Rust) | Announce and pull over a request-response stream per message (`--modes announce_pull`), the announce and pull of Kamil's proof propagation report. A reference. |
| Gossipsub-rs | leansim (Rust) | leansim's Rust gossipsub with whole proofs. In the appendix only. |
| Gossipsub-go | Go host | The same gossipsub in the Go host: the control for the Go stack. In the appendix only. |
| SW-Hybrid (leansim PR) | seacast-rs in leansim (Rust) | seacast-rs as its pull request to leansim sets it. Hosts push only to and from supernodes, keep at most 6 asks open a peer, and wait 1.0 s before asking another peer. |
| SW-Hybrid (fixed) | seacast-rs in leansim (Rust) | SW-Hybrid (leansim PR) with four local fixes to seacast-rs's pull path and one to its bound on unknown groups. Not upstream. |
| SW-Push (Rust) | seacast-rs in leansim (Rust) | seacast-rs's defaults: every host pushes 2 copies (6 on fast links), with no cap on asks. |
| SW-Push (Go) | seacast-go in a Go host | seacast-go on its Waggle binding, in a Go host that takes the place of leansim's host process. Push budget 2 (6 at 500 Mbit/s and more), gossip, paced asks, rarest first. Beyond the push budget its settings differ from SW-Push (Rust)'s. |
| SW-Pull | seacast-go in a Go host | No host pushes, not even the source; a host keeps at most one ask open at each peer for a proof, waits 400 ms before asking another peer, parks for that proof a peer that hasn't answered within 800 ms, and keeps no more asks open than chunks it lacks. Its bytes match KW4's with 1 proof and with 4 staggered. |
| SW-Pull+2 | seacast-go in a Go host | SW-Pull with room for two asks beyond the chunks a host lacks. The profile we recommend. |

## The scenario

- **Simulator.** leansim runs rust-libp2p over QUIC under the Shadow network simulator (3.3.0, with the fix for its bug #3699, so a host's uplink is the one set). SW-Push (Go), SW-Pull, SW-Pull+2 and Gossipsub-go replace leansim's host process with a Go host, in the same network and the same Shadow.
- **Network.** leansim's mixed network of 3,713 hosts, on a stand-in node map built from Kamil's published totals, since his map is not public. 671 supernodes have 1 Gbit/s each way; the other hosts have 100 Mbit/s down and 50 up. Each host has about 33 peers. Most results use a quarter of it: 928 hosts, 168 of them supernodes, with the same mix of tiers, countries and validators.
- **Work.** 16 committees, whose aggregators release proofs of 200,000 bytes; every host must get every committee's proofs. With 1 proof, one aggregator a committee releases. With 4 staggered (Kamil's headline scenario), 4 aggregators a committee release 0.6 s apart. With 4 or 8 together, they all release at once.
- **Adversaries.** 20 % or 40 % of the hosts, never aggregators, are withholders: they announce, relay and push as usual but never answer a request. Liars do the same and also announce every piece or chunk of a proof from their first announcement on. With adversaries, every figure is the honest hosts'.
- **Timing.** Two releases 12 s apart; the second (round 1) is measured, so every host is connected and warm. The run ends at 40 s.
- **Metrics.** p95 is the time from the release until 95 % of hosts hold every proof of every committee. MB a host is the mean number of bytes a host sends in the measured round. A pair is a (host, proof) delivery; "short" counts the pairs missing at the end of the run. The appendix adds the p95 to the first proof, the last host, and copies a chunk (the bytes of chunks or pieces received over one copy a delivery).
- **Repeatability.** The same cell run twice gives the same numbers to the byte, so a gap between variants is not run noise, though it may be the seed's (see Caveats).

## Results without adversaries

![p95 to every proof, by scenario](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/421e5a1f78fa8753d31fcd51ed47c5339ee34610/woof/figures/fig1-time.png)

*Figure 1. p95 to every proof, 928 hosts, one panel a scenario; each bar is labelled with its time and bytes. Hatched bars leave some pairs undelivered.*

![bytes against time](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/421e5a1f78fa8753d31fcd51ed47c5339ee34610/woof/figures/fig2-front.png)

*Figure 2. Bytes a host sends against the p95, one panel a scenario. The dashed line joins the variants that no other complete variant beats in both. An X marks a variant that leaves pairs undelivered. In the 1-proof panel the line passes close to SW-Pull (1,332 ms, 3.89 MB), which is not on it: KW4 beats it in both.*

p95 to every proof in ms · MB a host:

| variant | 1 proof | 4 proofs staggered | 4 proofs together | 8 proofs together |
|---|---|---|---|---|
| KW1 | 1,347 · 5.84 | 3,669 · 23.22 | 3,092 · 23.67 | not run |
| KW4 | 1,238 · 3.86 | 3,175 · 15.37 | 2,911 · 20.07 | 6,856 · 55.62 |
| AP-Waggle | 1,976 · 3.21 | 3,853 · 12.83 | 3,250 · 12.83 | not run |
| AP-RR | 2,403 · 3.28 | 4,282 · 13.11 | 3,562 · 13.11 | not run |
| SW-Hybrid (leansim PR) | 1,951 · 3.84 | 4,120 · 15.29 (59 short) | 3,641 · 15.24 (3 short) | no p95 · 29.89 (7,134 short) |
| SW-Hybrid (fixed) | 1,801 · 3.94 | not run | not run | 5,236 · 31.96 |
| SW-Push (Rust) | 1,171 · 7.04 | 5,683 · 34.51 (276 short) | 19,905 · 30.17 | not run |
| SW-Push (Go) | 1,042 · 7.96 | 3,771 · 34.37 | 3,747 · 54.54 | not run |
| SW-Pull | 1,332 · 3.89 | 3,263 · 15.38 | 2,789 · 21.68 | 5,801 · 57.19 |
| SW-Pull+2 | 1,185 · 4.35 | 3,173 · 17.24 | not run | not run |

- With 1 proof, the pushing variants are fastest (SW-Push (Go) 1,042 ms, SW-Push (Rust) 1,171) at about twice KW4's bytes (7.96 and 7.04 against 3.86 MB). SW-Pull+2 is next (1,185 ms), then KW4 (1,238).
- With 4 staggered proofs, KW4, SW-Pull and SW-Pull+2 are level, at 3,173 to 3,263 ms; KW4 and SW-Pull send 15.4 MB, SW-Pull+2 17.2. SW-Hybrid (leansim PR) and SW-Push (Rust) leave 59 and 276 pairs undelivered.
- With 4 proofs together, SW-Pull is 4.2 % faster than KW4 (2,789 against 2,911 ms) at 8.0 % more bytes (21.68 against 20.07 MB).
- With 8 proofs together, SW-Hybrid (fixed) takes 5,236 ms at 31.96 MB, SW-Pull 5,801 at 57.19, and KW4 6,856 at 55.62. Without the fixes, SW-Hybrid (leansim PR) leaves 7,134 of 118,656 pairs undelivered (6.0 %): it gives each peer 64 places for unknown groups and doesn't free a place when its group opens, so round 0's 128 groups still hold the places in round 1.

## Withholders and liars

![withholders and liars](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/421e5a1f78fa8753d31fcd51ed47c5339ee34610/woof/figures/fig3-withholders.png)

*Figure 3. Honest hosts' p95 to every proof with withholders and liars, 928 hosts, one panel a scenario.*

Honest hosts' p95 to every proof in ms · MB a host:

| variant | 1 proof, 20 % withholders | 1 proof, 40 % withholders | 1 proof, 20 % liars | 1 proof, 40 % liars | 4 proofs staggered, 20 % withholders | 4 proofs together, 20 % withholders |
|---|---|---|---|---|---|---|
| KW1 | 3,513 · 6.28 | not run | not run | not run | 5,602 · 25.38 | 4,736 · 26.23 |
| KW4 | 3,400 · 4.81 | 6,525 · 6.33 | 3,650 · 3.87 | 6,875 · 3.90 | 5,397 · 19.21 | 4,757 · 23.26 |
| SW-Hybrid (leansim PR) | 4,197 · 4.62 | 9,641 · 5.94 (46 short) | 13,594 · 4.64 (9 short) | not run | 8,306 · 18.41 (169 short) | 6,872 · 18.49 (88 short) |
| SW-Hybrid (fixed) | 2,361 · 4.72 | 3,230 · 6.12 | 2,489 · 4.75 | 3,548 · 6.19 | 4,529 · 18.85 | 4,142 · 19.14 |
| SW-Push (Rust) | 1,238 · 7.63 | 1,413 · 8.52 | 1,228 · 7.31 | not run | no p95 · 34.18 (660 short) | 20,680 · 32.76 |
| SW-Push (Go) | 1,038 · 8.09 | not run | not run | not run | 3,624 · 34.33 | not run |
| SW-Pull | 2,015 · 4.81 | not run | 3,076 · 4.79 | not run | not run | not run |
| SW-Pull+2 | 1,502 · 5.16 | not run | 1,633 · 5.11 | 2,608 · 6.51 | 3,576 · 20.83 | 3,046 · 27.66 |

- KW4 slows from 1,238 ms to 3,400 with 20 % withholders and to 6,525 with 40 %. Liars cost it little beyond that: 250 ms more at 20 % (3,650 against 3,400) and 350 ms more at 40 % (6,875 against 6,525).
- SW-Pull+2 slows from 1,185 ms to 1,502 with 20 % withholders (+27 %) and to 1,633 with 20 % liars (+38 %).
- Liars hurt SW-Hybrid (leansim PR) most: 13,594 ms, with 9 honest pairs never arriving. A host there stops asking while an honest peer offers what it lacks, in four ways, each with a small fix; on the fixes it takes 2,489 ms, at 4.75 against 4.64 MB.
- The pushing variants hardly notice withholders: SW-Push (Rust) takes 1,171 ms without them, 1,238 with 20 % and 1,413 with 40 %, at 1.3 to 1.9 times KW4's bytes.

**Seed 43** of three cells where SEACAST beat KW4 under attack, p95 to every proof in ms · MB a host:

| scenario | variant | seed 42 | seed 43 |
|---|---|---|---|
| 1 proof, 40 % liars | KW4 | 6,875 · 3.90 | 7,492 · 3.91 |
| 1 proof, 40 % liars | SW-Hybrid (fixed) | 3,548 · 6.19 | 3,729 · 6.19 |
| 1 proof, 40 % liars | SW-Pull+2 | 2,608 · 6.51 | 2,787 · 6.38 |
| 4 proofs staggered, 20 % withholders | KW4 | 5,397 · 19.21 | 5,687 · 19.24 |
| 4 proofs staggered, 20 % withholders | SW-Hybrid (fixed) | 4,529 · 18.85 | 4,615 · 18.80 |
| 4 proofs staggered, 20 % withholders | SW-Pull+2 | 3,576 · 20.83 | 3,763 · 20.96 |
| 4 proofs together, 20 % withholders | KW4 | 4,757 · 23.26 | 4,857 · 23.30 |
| 4 proofs together, 20 % withholders | SW-Hybrid (fixed) | 4,142 · 19.14 | 4,200 · 19.12 |
| 4 proofs together, 20 % withholders | SW-Pull+2 | 3,046 · 27.66 | 3,325 · 27.72 |

## The compromise: two spare asks or none

SW-Pull is the setting that matches KW4: one ask per peer, and never more asks open than chunks lacking. It reaches KW4's bytes, but it gives each lacking chunk exactly one ask, and that ask goes to the first peer that announced the chunk. A peer that announces and doesn't answer then holds it for a whole 400 ms window, and a liar announces first. SW-Pull+2 lets two more asks out, so a host also asks other peers.

The liars measured here announce every index of a proof. A one-node test of seacast-go's ask rule shows where the spare asks stop helping:
- With up to two such liars among a chunk's announcers, SW-Pull+2 doesn't wait. With three or four, it waits two windows (about 810 ms at 400 ms windows), against four and five windows without spare asks.
- Liars that announce only what honest peers announce cost one window each, with or without spare asks, since a host asks announcers in the order they announced. No cell ran such liars.

| scenario | KW4 | SW-Pull (no spare asks) | SW-Pull+2 | SW-Pull+2 against SW-Pull |
|---|---|---|---|---|
| 1 proof | 1,238 ms · 3.86 MB | 1,332 ms · 3.89 MB | 1,185 ms · 4.35 MB | −11.0 % time (1,185/1,332), +11.8 % bytes (4.35/3.89) |
| 4 proofs staggered | 3,175 ms · 15.37 MB | 3,263 ms · 15.38 MB | 3,173 ms · 17.24 MB | −2.8 % time (3,173/3,263), +12.1 % bytes (17.24/15.38) |
| 1 proof, 20 % withholders | 3,400 ms · 4.81 MB | 2,015 ms · 4.81 MB | 1,502 ms · 5.16 MB | −25.5 % time (1,502/2,015), +7.3 % bytes (5.16/4.81) |
| 1 proof, 20 % liars | 3,650 ms · 3.87 MB | 3,076 ms · 4.79 MB | 1,633 ms · 5.11 MB | −46.9 % time (1,633/3,076), +6.7 % bytes (5.11/4.79) |

The cost is bounded and paid in every round, attacked or not: at most 2 more of 13 chunks (15 %), 7 to 12 % more bytes measured. What it buys grows with the attack, since without spare asks a liar that announces every index costs a window on every new proof for the price of an announcement. Where bytes matter more than an adversary, SW-Pull is the point of the same rule that matches KW4's bytes.

## The full network: 3,713 hosts

![3,713 hosts](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/421e5a1f78fa8753d31fcd51ed47c5339ee34610/woof/figures/fig4-full.png)

*Figure 4. p95 to every proof at 3,713 hosts. Only the Rust stack's variants without fixes ran at this size.*

p95 to every proof in ms · MB a host:

| variant | 3,713 hosts, 1 proof | 3,713 hosts, 4 proofs staggered | 3,713 hosts, 4 proofs together |
|---|---|---|---|
| KW1 | 1,451 · 5.86 | 3,772 · 23.02 | 3,241 · 23.72 |
| KW4 | 1,367 · 3.89 | 3,262 · 15.48 | 3,075 · 20.24 |
| AP-Waggle | 2,397 · 3.21 | 4,154 · 12.84 | 3,353 · 12.84 |
| AP-RR | 3,061 · 3.28 | 4,825 · 13.12 | 3,967 · 13.12 |
| SW-Hybrid (leansim PR) | 2,144 · 3.81 | 4,448 · 15.22 (103 short) | 3,810 · 15.21 (112 short) |
| SW-Push (Rust) | 1,208 · 6.91 | 5,949 · 34.56 (907 short) | 19,924 · 31.37 (1 short) |

- Kamil published the staggered scenario at this size. Our KW4 takes 3,262 ms at 15.48 MB a host against his 3,253 and 15.46 (+0.3 % and +0.1 %); our KW1 3,772 at 23.02 against his 3,774 and 22.90 (−0.1 % and +0.5 %); our AP-Waggle 4,154 at 12.84 against his 3,953 and 12.84 (+5.1 %, equal bytes). Over KW1 to KW5, our p95s, to the first proof and to all four, land within 8.4 % of his, and our bytes within 0.9 % (KW2 the most, 19.86 against 19.69 MB).
- With 1 proof, going from 928 to 3,713 hosts adds 37 ms (SW-Push (Rust)) to 658 ms (AP-RR).
- The order of the variants holds at both sizes, except that SW-Hybrid (leansim PR) and AP-RR swap with 4 proofs together: AP-RR is faster at 928 hosts (3,562 against 3,641 ms), SW-Hybrid (leansim PR) at 3,713 (3,810 against 3,967).

## Caveats

- **Mostly one seed.** Seed 43 of most cells without adversaries on the Rust stack is in (the appendix). It moves the p95 by at most 6 % and the bytes by at most 2 %, except AP-Waggle and AP-RR with 1 proof at 928 hosts (+23 % and +19 %). With 4 staggered proofs KW4 takes 3,112 ms at seed 43 against 3,175 at seed 42 (−2.0 %), so the tie with SW-Pull+2 (3,173 ms) lies within the seed's spread. With adversaries, seed 43 ran three cells (the table under "Withholders and liars"). Every variant takes longer there than at seed 42: KW4 2.1 to 9.0 %, SW-Hybrid (fixed) 1.4 to 5.1 %, SW-Pull+2 5.2 to 9.2 %. The order holds in all three, SW-Pull+2 first and KW4 last: SW-Pull+2 takes 62.8 % less time than KW4 with 40 % liars (2,787 against 7,492 ms; 62.1 % at seed 42), 33.8 % less with 4 staggered proofs and 20 % withholders (3,763 against 5,687; 33.7 %), and 31.5 % less with 4 together (3,325 against 4,857; 36.0 %).
- **No CPU.** Shadow charges no CPU time, so coding, hashing and signature checks are free, and so are KW4's 64 requests and replies a proof.
- **Latency.** Shadow routes 97 % of peer pairs over chains of latency edges, so absolute times run longer than leansim's latency table implies, for every variant alike.
- **Two stacks.** SW-Push (Go), SW-Pull and SW-Pull+2 run in a Go host, the rest in leansim's Rust host. Go gossipsub is 65 % slower at p95 than Rust gossipsub (2,716 against 1,650 ms with 1 proof) and sends 27 % more (25.26 against 19.96 MB), so a Go row against a Rust row compares two stacks as well as two protocols. Compare the Go rows with each other and with Gossipsub-go.
- **Implementations, not the specification.** The SW rows are seacast-rs and seacast-go with the settings named. SW-Hybrid (fixed) runs local fixes to seacast-rs that are not upstream; SW-Pull and SW-Pull+2 run local seacast-go branches.
- **Builds.** A new build is a new draw, as a new seed is: SW-Pull with 1 proof takes 1,317 ms on one build and 1,332 on another.
- **Announce and pull's timeout.** Our AP-Waggle cells ran with Waggle's fetch timeout at 10 s. Kamil's current leansim sets it to 1 s. His rerun at 1 s, 3,713 hosts staggered, gives 1,859 ms to the first proof and 3,797 to all four, at 13.81 MB a host, against 1,931, 3,953 and 12.84 at 10 s: 3.7 % and 3.9 % faster, at 7.6 % more bytes.

## Not run

- SW-Pull+2: 4 and 8 proofs together without adversaries, and 40 % withholders.
- SW-Pull: 40 % withholders, 40 % liars, and 4 proofs with withholders.
- SW-Hybrid (fixed): 4 proofs, staggered and together, without adversaries.
- SW-Push (Go), SW-Pull, SW-Pull+2 and SW-Hybrid (fixed) at 3,713 hosts.
- KW1 with 40 % withholders and with liars; AP-Waggle, AP-RR and both gossipsubs with any adversary.
- Seeds beyond 43.

## Appendix: full tables

One table a scenario, round 1 at seed 42: the p95 to the first proof and to every proof, the last host to hold every proof, MB a host, copies a chunk and the pairs delivered. The last column gives seed 43's p95 to every proof and MB a host where seed 43 ran. With adversaries every figure is the honest hosts'.

**928 hosts, 1 proof**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW1 |  | 1,347 | 1,628 | 5.84 | 1.497 | all | 1,363; 5.83 |
| KW4 |  | 1,238 | 1,473 | 3.86 | 1.007 | all | 1,253; 3.87 |
| AP-Waggle |  | 1,976 | 2,769 | 3.21 | – | all | 2,423; 3.21 |
| AP-RR |  | 2,403 | 2,910 | 3.28 | – | all | 2,866; 3.28 |
| Gossipsub-rs |  | 1,650 | 2,667 | 19.96 | – | all | 1,747; 20.17 |
| SW-Hybrid (leansim PR) |  | 1,951 | 2,673 | 3.84 | 1.038 | all | 1,941; 3.85 |
| SW-Hybrid (fixed) |  | 1,801 | 2,261 | 3.94 | 1.066 | all | – |
| SW-Push (Rust) |  | 1,171 | 1,385 | 7.04 | 1.998 | all | 1,210; 7.16 |
| SW-Push (Go) |  | 1,042 | 1,224 | 7.96 | 2.283 | all | – |
| Gossipsub-go |  | 2,716 | 4,346 | 25.26 | – | all | – |
| SW-Pull |  | 1,332 | 1,656 | 3.89 | 1.051 | all | – |
| SW-Pull+2 |  | 1,185 | 1,409 | 4.35 | 1.182 | all | – |

**928 hosts, 4 proofs staggered**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW1 | 2,813 | 3,669 | 3,857 | 23.22 | 1.468 | all | – |
| KW4 | 1,319 | 3,175 | 3,348 | 15.37 | 1.005 | all | 3,112; 15.39 |
| AP-Waggle | 1,657 | 3,853 | 4,569 | 12.83 | – | all | 3,797; 12.83 |
| AP-RR | 1,983 | 4,282 | 5,123 | 13.11 | – | all | – |
| SW-Hybrid (leansim PR) | 1,884 | 4,120 | 11,665 | 15.29 | 1.034 | 59,269 of 59,328 (59 short) | – |
| SW-Hybrid (fixed) | not run |  |  |  |  |  | – |
| SW-Push (Rust) | 1,391 | 5,683 | 17,218 | 34.51 | 2.454 | 59,052 of 59,328 (276 short) | 6,007; 34.83 |
| SW-Push (Go) | 1,075 | 3,771 | 6,372 | 34.37 | 2.473 | all | – |
| Gossipsub-go | 5,990 | 15,615 | 17,768 | 120.82 | – | 59,269 of 59,328 (59 short) | – |
| SW-Pull | 1,361 | 3,263 | 3,613 | 15.38 | 1.038 | all | – |
| SW-Pull+2 | 1,205 | 3,173 | 3,458 | 17.24 | 1.172 | all | – |

**928 hosts, 4 proofs together**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW1 | 2,760 | 3,092 | 3,718 | 23.67 | 1.501 | all | – |
| KW4 | 2,632 | 2,911 | 3,489 | 20.07 | 1.300 | all | – |
| AP-Waggle | 1,537 | 3,250 | 4,271 | 12.83 | – | all | – |
| AP-RR | 1,829 | 3,562 | 5,221 | 13.11 | – | all | – |
| SW-Hybrid (leansim PR) | 2,572 | 3,641 | 9,619 | 15.24 | 1.021 | 59,325 of 59,328 (3 short) | – |
| SW-Hybrid (fixed) | not run |  |  |  |  |  | – |
| SW-Push (Rust) | 4,376 | 19,905 | 21,910 | 30.17 | 2.102 | all | – |
| SW-Push (Go) | 2,442 | 3,747 | 5,856 | 54.54 | 3.971 | all | – |
| Gossipsub-go | 5,608 | 12,299 | 20,334 | 137.27 | – | 59,325 of 59,328 (3 short) | – |
| SW-Pull | 2,321 | 2,789 | 3,201 | 21.68 | 1.466 | all | – |
| SW-Pull+2 | not run |  |  |  |  |  | – |

**928 hosts, 8 proofs together**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW4 | 5,491 | 6,856 | 8,355 | 55.62 | 1.815 | all | – |
| SW-Hybrid (leansim PR) | 6,269 | – | 21,531 | 29.89 | 1.047 | 111,522 of 118,656 (7,134 short) | – |
| SW-Hybrid (fixed) | 3,852 | 5,236 | 6,493 | 31.96 | 1.063 | all | – |
| SW-Pull | 3,944 | 5,801 | 8,222 | 57.19 | 1.958 | all | – |
| SW-Pull+2 | not run |  |  |  |  |  | – |

**928 hosts, 1 proof, 20 % withholders (honest hosts)**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW1 |  | 3,513 | 6,102 | 6.28 | 1.417 | all | – |
| KW4 |  | 3,400 | 6,295 | 4.81 | 1.006 | all | – |
| SW-Hybrid (leansim PR) |  | 4,197 | 9,210 | 4.62 | 1.027 | all | – |
| SW-Hybrid (fixed) |  | 2,361 | 3,025 | 4.72 | 1.051 | all | – |
| SW-Push (Rust) |  | 1,238 | 1,496 | 7.63 | 1.911 | all | – |
| SW-Push (Go) |  | 1,038 | 1,164 | 8.09 | 2.153 | all | – |
| SW-Pull |  | 2,015 | 2,388 | 4.81 | 1.054 | all | – |
| SW-Pull+2 |  | 1,502 | 1,854 | 5.16 | 1.137 | all | – |

**928 hosts, 1 proof, 40 % withholders (honest hosts)**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW4 |  | 6,525 | 8,061 | 6.33 | 1.004 | all | – |
| SW-Hybrid (leansim PR) |  | 9,641 | 16,499 | 5.94 | 1.023 | 8,850 of 8,896 (46 short) | – |
| SW-Hybrid (fixed) |  | 3,230 | 4,041 | 6.12 | 1.052 | all | – |
| SW-Push (Rust) |  | 1,413 | 1,716 | 8.52 | 1.805 | all | – |
| SW-Pull | not run |  |  |  |  |  | – |
| SW-Pull+2 | not run |  |  |  |  |  | – |

**928 hosts, 1 proof, 20 % liars (honest hosts)**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW4 |  | 3,650 | 4,862 | 3.87 | 1.002 | all | – |
| SW-Hybrid (leansim PR) |  | 13,594 | 21,958 | 4.64 | 1.031 | 11,847 of 11,856 (9 short) | – |
| SW-Hybrid (fixed) |  | 2,489 | 3,897 | 4.75 | 1.056 | all | – |
| SW-Push (Rust) |  | 1,228 | 1,599 | 7.31 | 1.825 | all | – |
| SW-Pull |  | 3,076 | 4,807 | 4.79 | 1.048 | all | – |
| SW-Pull+2 |  | 1,633 | 3,076 | 5.11 | 1.124 | all | – |

**928 hosts, 1 proof, 40 % liars (honest hosts)**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW4 |  | 6,875 | 10,129 | 3.90 | 1.002 | all | 7,492; 3.91 |
| SW-Hybrid (fixed) |  | 3,548 | 7,487 | 6.19 | 1.062 | all | 3,729; 6.19 |
| SW-Pull | not run |  |  |  |  |  | – |
| SW-Pull+2 |  | 2,608 | 3,822 | 6.51 | 1.087 | all | 2,787; 6.38 |

**928 hosts, 4 proofs staggered, 20 % withholders (honest hosts)**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW1 | 3,293 | 5,602 | 7,670 | 25.38 | 1.406 | all | – |
| KW4 | 2,841 | 5,397 | 7,165 | 19.21 | 1.008 | all | 5,687; 19.24 |
| SW-Hybrid (leansim PR) | 2,786 | 8,306 | 13,488 | 18.41 | 1.026 | 47,255 of 47,424 (169 short) | – |
| SW-Hybrid (fixed) | 2,219 | 4,529 | 5,837 | 18.85 | 1.047 | all | 4,615; 18.80 |
| SW-Push (Rust) | 1,505 | – | 11,479 | 34.18 | 2.184 | 46,764 of 47,424 (660 short) | – |
| SW-Push (Go) | 1,072 | 3,624 | 5,904 | 34.33 | 2.267 | all | – |
| SW-Pull | not run |  |  |  |  |  | – |
| SW-Pull+2 | 1,506 | 3,576 | 4,180 | 20.83 | 1.144 | all | 3,763; 20.96 |

**928 hosts, 4 proofs together, 20 % withholders (honest hosts)**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW1 | 3,165 | 4,736 | 5,861 | 26.23 | 1.398 | all | – |
| KW4 | 3,009 | 4,757 | 6,145 | 23.26 | 1.209 | all | 4,857; 23.30 |
| SW-Hybrid (leansim PR) | 3,032 | 6,872 | 20,380 | 18.49 | 1.019 | 47,336 of 47,424 (88 short) | – |
| SW-Hybrid (fixed) | 2,990 | 4,142 | 5,712 | 19.14 | 1.053 | all | 4,200; 19.12 |
| SW-Push (Rust) | 5,325 | 20,680 | 21,647 | 32.76 | 2.029 | all | – |
| SW-Pull | not run |  |  |  |  |  | – |
| SW-Pull+2 | 2,590 | 3,046 | 4,800 | 27.66 | 1.514 | all | 3,325; 27.72 |

**3,713 hosts, 1 proof**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW1 |  | 1,451 | 1,917 | 5.86 | 1.485 | all | 1,448; 5.84 |
| KW4 |  | 1,367 | 1,838 | 3.89 | 1.007 | all | 1,354; 3.89 |
| AP-Waggle |  | 2,397 | 3,754 | 3.21 | – | all | 2,411; 3.21 |
| AP-RR |  | 3,061 | 3,694 | 3.28 | – | all | 3,127; 3.28 |
| SW-Hybrid (leansim PR) |  | 2,144 | 3,049 | 3.81 | 1.033 | all | 2,178; 3.82 |
| SW-Push (Rust) |  | 1,208 | 1,499 | 6.91 | 1.967 | all | 1,239; 6.99 |

**3,713 hosts, 4 proofs staggered**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW1 | 2,912 | 3,772 | 4,159 | 23.02 | 1.449 | all | 3,604; 22.97 |
| KW4 | 1,590 | 3,262 | 3,727 | 15.48 | 1.007 | all | – |
| AP-Waggle | 1,852 | 4,154 | 5,168 | 12.84 | – | all | 3,905; 12.84 |
| AP-RR | 2,410 | 4,825 | 5,739 | 13.12 | – | all | – |
| SW-Hybrid (leansim PR) | 2,165 | 4,448 | 16,581 | 15.22 | 1.033 | 237,465 of 237,568 (103 short) | 4,571; 15.21 |
| SW-Push (Rust) | 1,545 | 5,949 | 17,055 | 34.56 | 2.468 | 236,661 of 237,568 (907 short) | 6,059; 34.38 |

**3,713 hosts, 4 proofs together**

| variant | p95 first proof, ms | p95 all proofs, ms | last host, ms | MB a host | copies a chunk | delivered | seed 43: p95 all, ms; MB |
|---|---|---|---|---|---|---|---|
| KW1 | 2,887 | 3,241 | 3,858 | 23.72 | 1.490 | all | 3,215; 23.69 |
| KW4 | 2,753 | 3,075 | 4,021 | 20.24 | 1.306 | all | 3,030; 20.20 |
| AP-Waggle | 1,678 | 3,353 | 6,616 | 12.84 | – | all | 3,369; 12.84 |
| AP-RR | 2,043 | 3,967 | 6,366 | 13.12 | – | all | – |
| SW-Hybrid (leansim PR) | 2,712 | 3,810 | 20,802 | 15.21 | 1.021 | 237,456 of 237,568 (112 short) | 3,922; 15.21 |
| SW-Push (Rust) | 4,602 | 19,924 | 21,604 | 31.37 | 2.187 | 237,567 of 237,568 (1 short) | 19,897; 31.48 |
