URL: https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/acdc/2026-11-26_192
Fetched: 2026-12-02 (forkcast 495d23a)

# ACDC #192, 2026-11-26 (ethereum/pm #2305)

Call issue: https://github.com/ethereum/pm/issues/2305 (fjl comment: 'If it's not too late, I would like to quickly present my proposal for the new networking specs repository'). No statement on EIP-8411, EIP-8334, Waggle or SEACAST in transcript or chat; only indirect PQ/P2P remarks excerpted.

Transcript lines are verbatim from transcript_corrected.vtt (machine transcript; names and terms are often mis-heard). Each line is one VTT cue: `cue-start-time Speaker-label: text`. Each passage is under its own heading; lines between passages are omitted. Chat lines are verbatim from chat.txt (`time<TAB>name:<TAB>text`; multi-line messages joined with ` / `; emoji reactions omitted).

## Transcript excerpts (transcript_corrected.vtt)

### 00:56:17-00:57:07 Ben: reconsider whole Heze scope next call

```text
00:56:17 Ben Edgington: So my own summary of the summary, act with a degree of urgency, revisit the roadmap to prioritize PQAI, but exercise care with respect to delivery risk and making compromises.
00:56:30 Ben Edgington: So, I believe this warrants reexamining the scope of Heze. I don't want to make decisions today. I plan to use the next call to reconsider the whole scope of Heze, everything with CFI'd so far.
00:56:45 Ben Edgington: But I do want to take a close look at Heze's headliner, EIP 7805, fork choice enforced Inclusion List, commonly known as FOCIL.
00:56:55 Ben Edgington: Now, for the governance bit…
00:56:58 Ben Edgington: If we're considering DFIing a headline a feature, I just want to put it on record that it would be an extraordinary decision, by definition.
00:57:07 Ben Edgington: The headliner process is intended to make it very hard to remove them, and I'd want to hear near unanimity from client teams over this, including EL teams.
```

### 01:02:50-01:03:56 soispoke: proof propagation machinery; IL size with XMSS

```text
01:02:50 soispoke: But yeah, so that's, like, sort of, like, the interaction we need to think about here.
01:02:56 soispoke: And then, yeah, then the sequencing will be…
01:03:00 soispoke: do no aggregation, plus FOCIL, and then, you know, actually ship a full 8288.
01:03:06 soispoke: plus, deal with aggregation on the CL side, and then by then, like, sort of, like, all the requirements and machinery needed to handle proofs will be in anyways, because we need it for both layers. We actually need it for the data layer as well, and that means, you know, you can just…
01:03:25 soispoke: now propagate proofs quite easily, and, and also will basically just do the same.
01:03:32 soispoke: And then the second part is, yeah, IL is actually being signed with PQ signatures.
01:03:39 soispoke: That, you know, basically you just replace BLS by leanXMSS, and it adds 2.4 kilobytes to each, inclusion list. So it's, like, I mean, it's not nothing, but it's, like, very different from adding this sort of, like, 300 kilobytes, proofs.
01:03:56 soispoke: Also, I would argue, like, honestly, I'm not super convinced.
```

### 01:14:33-01:15:35 Jihoon: PQ Gasper raises 'Which P2P changes to adopt'

```text
01:14:33 Jihoon: I've shared two articles for us to make an informed decision. One is about technical details on PQ FOCIL. It's not perfect because PQ Ethereum itself is still being designed.
01:14:46 Jihoon: But I wanted to give a good overview of how FOCIL would transform during the PQ transition. And the other one is my opinion on Hegota scoping.
01:14:56 Jihoon: In terms of resource pipelining.
01:14:59 Jihoon: Thomas and I actually haven't really discussed on this front, but we converged to a similar conclusion.
01:15:05 Jihoon: The PQ Consensus, either it be PQGasper or PQDC, is still in the research phase. PQGasper raises difficult questions, such as increasing hardware and bandwidth requirements, whether to introduce an aggregate role, which is not exactly transferable to PQDC,
01:15:25 Jihoon: Which P2P changes to adopt, whether to remove sync committee. On the other hand, PQDC makes it easier to adopt hash-based signature.
01:15:35 Jihoon: I'm personally excited to see PQDC on mainnet, but unfortunately, it is still in active research, in my opinion. Its design space is still being explored, and we are waiting for its initial spec.
```

### 01:24:13-01:24:39 Caspar: same high-context people incl. networking specs

```text
01:24:13 Caspar Schwarz-Schilling: at the end of the day, FOCIL, in my opinion, just very clearly competes for the same bottleneck of resources, and…
01:24:20 Caspar Schwarz-Schilling: Yeah, I think…
01:24:23 Caspar Schwarz-Schilling: it goes basically through the same set of very high-context people, and that is a lot of people across research and Devs, from networking specs to the architecture itself, etc. And right now, we have all of them spending their time on PQDC versus Gasper.
01:24:39 Caspar Schwarz-Schilling: And the point here is really that there's a lot of work to do, and if we're serious about prioritizing post-quantum
```

### 01:35:11-01:35:23 Ben: decide whole Heze/Hegota scope in two weeks; review CFI'd items

```text
01:35:11 Ben Edgington: Okay, I'm going to draw a line under that for now. We will come back to that in two weeks' time, and try to make decisions about the whole, Heze Hegota scope, so please be…
01:35:23 Ben Edgington: reviewing the CFI'd items, in the meantime, and SFI'd even, and we will revisit those and, rework the scope. Greg, do you have a quick point?
```

## Chat excerpts (chat.txt)

```text
01:03:25	Felix (Geth):	I would like to make the case here that EIP-8288 have some structural similarities, at least when it comes to networking. I feel there is a design that adds ordering information into the aggregate, and this could be another avenue to ship FOCIL.  / It always felt inelegant to me to relay transaction bundles in the CL, and this is much worse with PQ transactions.
01:33:35	Potuz:	@Nico Flaig it does take away time and research for PQ because PQ would NEED to adapt to FOCIL objects being in the P2P stack
01:35:15	Mikhail Kalinin:	We know very little (almost nothing) about PQ-CL at the mainnet scale yet, how bandwidth and compute will be distributed over a slot and many other things.  / It's an unknown, based on that it's quite difficult to say that PQ-FOCIL is future compatible in its current design
```

## MACHINE SUMMARY (forkcast notes.json / tldr.json / key_decisions.json; machine-made, not verified, may overstate or misattribute)

- tldr.json highlights/hegota_focil_discussion [00:54:28]: FOCIL headliner status under review; decision deferred to next call (two weeks)
- tldr.json highlights/hegota_focil_discussion [00:58:34]: FOCIL champion soispoke: without EIP-8288 aggregation, PQ FOCIL works out-of-box with ~16 PQ txs/slot; preferred path is minimal FOCIL + frames, no aggregation
- tldr.json highlights/hegota_focil_discussion [01:35:35]: Barnabas's chat tally: Erigon, Nethermind, Vero, Ethlabs, Prysm, EthPandaOps, Geth against FOCIL in Hegota (Nethermind: "at risk" rather than remove); Besu open to a minimal FOCIL; Lodestar for keeping it; ethrex undecided; no decision today
- tldr.json highlights/hegota_focil_discussion [01:23:50]: Caspar: FOCIL competes for same high-context bottleneck as PQ; governance should respond to changed threat landscape
- tldr.json highlights/hegota_focil_discussion [01:36:40]: Toni (chat): Hegota as a mainly EL fork with smaller CL features and clean-ups; I* the opposite, with DC
- tldr.json action_items [01:35:07]: Review all CFI/SFI items for Hegota ahead of next call; full scope rebalance discussion planned | All client teams
- tldr.json targets [01:35:07]: Hegota full scope decision — next ACDC call (~December 10, 2026)
- notes.json "CL Builder-Payload Validation Fix (PR 5770 vs PR 5820)" [00:35:25]: - [PR 5770](https://github.com/ethereum/consensus-specs/pull/5770): imports RLP into the CL to recompute and verify the block hash during gossip validation. Non-consensus-breaking but introduces RLP dependency into the CL.
- notes.json "FOCIL (EIP-7805) Status in Hegotá" [00:54:10]: - **Caspar (Ethlabs)**: the question is simple—reprioritize everything toward PQ or not. If yes, FOCIL must go; it competes for the same bottleneck of high-context people across research, networking, specs, and architecture.
- notes.json "FOCIL (EIP-7805) Status in Hegotá" [00:54:10]: - **Potuz (Prysm)**: PQ design depends on whether FOCIL is in the fork; FOCIL affects PQ viability because PQ would need to adapt to FOCIL objects in the P2P stack. Ship PQ first, then adapt FOCIL to it—not the reverse.
- notes.json "FOCIL (EIP-7805) Status in Hegotá" [00:54:10]: - **Mikhail Kalinin**: very little is known about PQ-CL at mainnet scale (bandwidth, compute distribution within a slot); hard to claim PQ-FOCIL is future-compatible.

