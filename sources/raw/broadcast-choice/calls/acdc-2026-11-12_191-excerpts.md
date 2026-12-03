URL: https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/acdc/2026-11-12_191
Fetched: 2026-12-02 (forkcast 495d23a)

# ACDC #191, 2026-11-12 (ethereum/pm #2291)

Call issue: https://github.com/ethereum/pm/issues/2291. Only passages bearing on P2P/broadcast of large objects or PQ votes are excerpted.

Transcript lines are verbatim from transcript_corrected.vtt (machine transcript; names and terms are often mis-heard). Each line is one VTT cue: `cue-start-time Speaker-label: text`. Each passage is under its own heading; lines between passages are omitted. Chat lines are verbatim from chat.txt (`time<TAB>name:<TAB>text`; multi-line messages joined with ` / `; emoji reactions omitted).

## Transcript excerpts (transcript_corrected.vtt)

### 00:56:11-00:57:50 Potuz: Gasper/PQ constraints, bandwidth

```text
00:56:11 Potuz: what would be… what are the steps that we need to fork and make Ethereum PQ resistant?
00:56:18 Potuz: And what we found there is that, for the very first time, we… we couldn't, fork
00:56:26 Potuz: For example, today, if we had 6-second slots, it just would not be possible.
00:56:31 Potuz: So it seemed to me that we kept this magical thing that some
00:56:37 Potuz: Features would appear in the future that would enable for features that we want to ship now, that we have ready now, that we want now.
00:56:45 Potuz: Quick slots is one of them. If we had 10-second slots, I'm pretty certain that Gasper and PQ would not work with 10 seconds, and we know this for a fact now, because we had this week to plan for it.
00:56:59 Potuz: And I believe that's probably part of the reason why Ethlabs is deprioritizing quick slots. But the same kind of things happen with FOCIL.
00:57:08 Potuz: FOCIL with ILs that are kilobytes and several kilobytes, it's very unlikely to be able to be possible with Gasper. We are already not sure if we can actually make Gasper with 12 seconds.
00:57:23 Potuz: So, all of these features depended on a roadmap that we had, in which we were forking PQ in the L fork.
00:57:31 Potuz: that would come with a couple Consensus and with other solutions that would enable for, like, having more bandwidth, or more compute time, or whatever it is, or less compute time, whatever it is. But the problem is that we could never commit to anything, because we never commit to what's going to happen to fork in advance on Ethereum.
00:57:50 Potuz: So what I would want is that we say, this is a priority, or this is not a priority, and then we can start scoping things. We cannot really be talking about FOCIL or quick slots now, if that's going to constrain what PQ is going to be in the future.
```

### 00:58:11-00:59:40 soispoke: ILs propagated on CL P2P

```text
00:58:11 soispoke: One thing that is worth, sort of, like, thinking about is,
00:58:16 soispoke: whether or, you know, full sold does need to be supporting, like, PQ transactions from day one, if that's the risk. And I think, like, another, like, very important thing for people to understand is that it's hard to imagine, like, objects
00:58:32 soispoke: in the protocol that are, like, more ephemeral and bounded than ILs, than inclusion list. Like, those are, like, literally, they are, there are four slots, they are propagated, on the CLP2P network.
00:58:47 soispoke: they never go on-chain, and you can put, like, as many BNs as you want, on it. And, you know, it can… we can ship those seal without it supporting every type of transactions that exist, especially with friends, that was sort of, like, already the thinking. We cannot…
00:59:06 soispoke: Include, all types of transactions in FOCIL.
00:59:10 soispoke: And that's fine, it's part of it. It can be bounded, like.
00:59:13 soispoke: I don't think we should be aiming for, like, fully generalizable FOCIL that supports every sort of, like, crazy large RPQ transactions, but there is a nuance there, because we can ship FOCIL as a primitive,
00:59:30 soispoke: That is sporting a limited amount of transactions based on what we think is reasonable and wouldn't slow down PQ progress without, sort of, like,
00:59:40 soispoke: just, like, completely abandoning the future, I think, but yeah.
```

### 01:00:52-01:01:24 Ben: smaller CFI'd Hegota EIPs to be re-examined

```text
01:00:52 Ben Edgington: So, what else should we be, considering? So, we're thinking about what to leave out, in maybe quick slots FOCIL.
01:01:00 Ben Edgington: There are some smaller EIPs, CFI'd for Hegota. Maybe we need to look at those as well if we are going to double down on, PQ delivery. What do we need to include,
01:01:15 Ben Edgington: you know, if we are to pivot to, prioritizing PQ stuff over other things,
01:01:24 Ben Edgington: for example, PQ Gasper versus PQ Decouple Consensus. I guess this intersects with my last question, which is.
```

### 01:01:53-01:03:13 Jihoon: P2P object size; P2P must handle larger objects

```text
01:01:53 Ben Edgington: Gone Jihoon.
01:01:57 Jihoon: Yeah, I wanna… I'll share, something regarding PQ FOCIL. I was looking into it recently.
01:02:04 Jihoon: And… From a sales standpoint, I think the biggest concern would be the P2P object size.
01:02:12 Jihoon: And I'm still receiving feedback from people who are working on PQGasper or PQDC.
01:02:21 Jihoon: But to me, it seems like it can be kept to a level comparable to
01:02:26 Jihoon: other objects, I mean, there are other objects, such as attestations, because we are not using 12 seconds for all objects, we use it
01:02:35 Jihoon: In a different window for different objects, and before we…
01:02:41 Jihoon: When we make a decision on whether
01:02:45 Jihoon: broadcasting this object for this time period is possible or not. I think we need to be more forward compatible. So my intuition is that our P2P, needs to be
01:02:59 Jihoon: capable of handling larger objects than we have today, and hopefully I get more information in a couple of weeks so that we can make an informed decision.
01:03:13 Ben Edgington: Thank you
```

### 01:07:19-01:08:37 Mikhail: PQ Gasper means rethinking aggregation bandwidth

```text
01:07:19 Mikhail Kalinin: I wanted to add on the, PQ Gasper versus PQDC, and the feasibility of PQ Gasper.
01:07:27 Mikhail Kalinin: I think that, until we are quite,
01:07:33 Mikhail Kalinin: deep into the stage of working on PQ Gasper, it will be difficult to assess its visibility, because PQ Gasper… switching to PQ signatures will imply
01:07:46 Mikhail Kalinin: rethinking how the aggregation works in terms of bandwidth, in terms of compute, how the attestation pool, and how the SL clients will handle all this stuff.
01:07:57 Mikhail Kalinin: And, I think, this is quite, white deep changes, so it…
01:08:04 Mikhail Kalinin: probably these few weeks of working on PQ Gasper will actually not give us
01:08:10 Mikhail Kalinin: any, strong evidence of whether it's going to be feasible or not, and if we take this road, we will probably have to switch to PQDC,
01:08:21 Mikhail Kalinin: being quite deep into the process, and I would like us to, keep this in mind, and have a clear understanding of that this can be, can be the possibility.
01:08:37 Ben Edgington: Thank you.
```

### 01:17:37-01:19:05 PQ TLS on CL networking (tangential)

```text
01:17:37 Matthew Keil: There's one thing I put in the chat, but I want to explicitly say it out loud, is have we thought about, post-quantum TLS? I haven't really heard anything about that.
01:17:48 Ben Edgington: Yeah, fair question. Sorry, go on.
01:17:52 Felix (Geth): I am working on this.
01:17:56 Felix (Geth): Great.
01:17:56 Ben Edgington: Thanks, Felix. Kamil, do you want to add to that?
01:17:59 Kamil Salakhiev: Yeah, on the CL side, basically, approximately 80% of the network already uses post-quantum TLS.
01:18:05 Kamil Salakhiev: As far as I know, go-libp2p has…
01:18:08 Kamil Salakhiev: Yeah, hybrid key exchange already enabled, and in rust-libp2p, at least I submitted a pull request, I'm not sure if Lighthouse is using that.
01:18:18 Kamil Salakhiev: So most of the network should be already…
01:18:20 Kamil Salakhiev: supporting put quant EL is not like it's super critical to
01:18:24 Kamil Salakhiev: Have post-quantum security on the networking side, maybe?
01:18:30 Kamil Salakhiev: That I feel, like, the urgency in, but yeah.
01:18:33 Kamil Salakhiev: Basically, we secure there, mostly, at least on CL.
01:18:37 Kamil Salakhiev: On EL may be different situations.
01:18:41 Ben Edgington: Thanks, Kamil. Felix?
01:18:43 Felix (Geth): I can just give a bit further comment on this. So, in general, I mean, the discussion currently is around securing the Consensus protocol, and I mean, I guess next week we're also going to be talking about the execution layer, conversion to PQ, but we are also working on converting the networking layer to PQ. As Kamil says, the priority is a bit lower.
01:19:02 Felix (Geth): Compared to securing, for example, user accounts, or…
01:19:05 Felix (Geth): Validators, but, we still think that a lot of things can be done. But it goes a bit beyond also just configuring the TLS differently. Like, we have to work out some things like node identities and, like, discovery protocol, and all of these areas need some
```

## Chat excerpts (chat.txt)

```text
00:58:54	Jihoon:	I was looking into PQ FOCIL and it looks like it remains addictive to me. The biggest concern would be the p2p object size but it seems it can be kept to a level comparable to that of other objects such as attestations. My intuition is that our p2p needs to be capable of handling large objects.
01:01:16	kingy:	Replying to "I was looking into..." / I think p2p should be better designed for erasure coded chunks of large objects (i.e. waggle) as part of PQ regardless
01:01:41	Yann Vonlanthen:	Replying to "are we ok increasing..." / I think there would be better avenues if we want PQ Gasper than longer slot times. (For example, solo stakes subscribing to subnets only for aggregation duty)
01:01:57	Kamil Salakhiev:	networking seems to be the biggest unknown for most people
01:03:23	Kamil Salakhiev:	we can introduce some more 8411 (fast payload broadcast) style EIPs for other objects
01:04:15	Csaba:	We have nice progress on large message propagation, but it was deprioritised until now
01:04:45	Satyajit:	Replying to "we can introduce s..." / I agree.
01:04:45	Jihoon:	Replying to "@Jihoon what kind of..." / I started from the p2p object sizes. I'll be looking into how our p2p layer handle them and what the slot anatomy would look like in the future.
01:05:12	Jihoon:	Replying to "@Jihoon what kind of..." / I'd reach out to you to learn about some p2p stuff 🙂
01:05:28	Csaba:	Replying to "@Jihoon what kind of..." / Check SEACAST in the meantime
01:05:28	Potuz:	It's not only readiness of the spec, PQ+DC is much much harder fork to test than PQ+Gasper... if we could avoid DC we should
01:05:36	Jihoon:	Replying to "@Jihoon what kind of..." / I have a little context of ongoing p2p work. Would love to learn more!
01:05:42	Lean F | ethrex:	We've been working in FOCIL for a while, and also with its interaction with frame transactions and we want to see it in Ethereum asap.  / Despite that, we also see a potential delay of PQ features because of FOCIL, not only because we still need to sort out its interaction with frame transactions, but also its interaction with PQ decoupled consensus
01:05:42	Csaba:	Replying to "@Jihoon what kind of..." / https://notes.ethereum.org/@cskiraly/seacast
01:06:39	Gottfried Herold:	Replying to "for PQ Gasper we should also specifiy: with aggregation (leanVM) or without" / Is PQ Gasper without aggregation even an option (network bandwidth-wise)?
01:06:39	soispoke:	Répondre à "It's not only read..." / with or without leanVM/aggregation?
01:15:04	Csaba:	I often hear P2P is a big unknown. There are unknowns, but not as in new crypto or ZK primitives. We do have a quite good understanding of what can be done on the performance side if we zoom out a little bit from our limited (gossipsub) usage.  / If you have doubts, questions, feel free to drop me a DM.
01:19:45	Kamil Salakhiev:	PQ TLS (at least on CL) is mostly about harvest now decrypt later attacks. It is less consensus critical
```

## MACHINE SUMMARY (forkcast notes.json / tldr.json / key_decisions.json; machine-made, not verified, may overstate or misattribute)

- tldr.json highlights/fork_status_and_schedule [00:11:41]: consensus-specs PR#5770 (align execution payload gossip validation with fork choice) deferred pending EL clarity on 8037/8038 and Sepolia status; cayman to open payload-root-in-bid PR as alternative
- tldr.json highlights/hegota_scoping [00:51:16]: FOCIL status contested: CL complexity manageable but PQ interaction and DC compatibility unclear; decision deferred to future call
- tldr.json highlights/hegota_scoping [00:57:07]: PQ Gasper explored as faster path; feasibility uncertain — aggregation, bandwidth, and non-finality handling all require deep investigation before committing
- tldr.json highlights/hegota_scoping [01:03:15]: Potuz: top priority is committing to a PQ signature scheme publicly so ecosystem (staking pools, hardware wallets, users) can begin migration planning
- tldr.json highlights/hegota_scoping [01:17:02]: Post-quantum TLS: ~80% of CL network already uses hybrid key exchange via go-libp2p; EL networking (node identity, discovery) needs additional work — Felix (Geth) to present soon
- tldr.json highlights/eip_proposals_hegota [01:20:34]: EIP-8483 (PQ material registration): allows validators/builders to register PQ keys pre-fork via execution requests; system contract deployable immediately once scheme is finalized; hard fork only needed to copy data to beacon state; PFI'd out of band
- tldr.json decisions [00:18:16]: consensus-specs PR#5770 (block hash gossip check) deferred; decision to follow ACDT Monday and Sepolia/8037 resolution
- tldr.json decisions [01:20:34]: PFI for Hegota: EIP-8483 (Post-Quantum material registration for validators and builders)
- tldr.json decisions [01:23:25]: EIP-8198 (Quick Slots) moved from CFI to DFI; champion Caspar Schwarz-Schilling (Ethlabs) withdrawing it to prioritize PQ
- key_decisions.json [00:18:16]: consensus-specs PR#5770 (block hash gossip check) deferred; decision to follow ACDT Monday and Sepolia/8037 resolution
- key_decisions.json [01:20:34]: PFI for Hegota: EIP-8483 (Post-Quantum material registration for validators and builders)
- key_decisions.json [01:23:25]: EIP-8198 (Quick Slots) moved from CFI to DFI; champion Caspar Schwarz-Schilling (Ethlabs) withdrawing it to prioritize PQ
- notes.json section "Execution Payload Gossip Validation and Block Hash Check" [00:11:59]: Decision on adding block_hash gossip validation (via RLP or payload root in bid) deferred pending EL decisions on 8037/8038 and Sepolia status.
    - Justin Traglia presented [consensus-specs PR #5770](https://github.com/ethereum/consensus-specs/pull/5770), which adds gossip checks to execution payload envelope validation for Glamsterdam, including a controversial execution block_hash check requiring RLP encoding capability in the CL.
    - Most CL clients already have a function for computing the execution block hash; Mikhail confirmed all CLs can do the check based on Discord discussions.
    - Cayman (Lodestar) argued for the cleaner alternative: adding a payload root field to the bid, avoiding bringing EL commitment machinery into the CL. He agreed to open a PR for this approach after the call.
    - Enrico (Teku) said Teku already implements the check using a Besu dependency and has a PR to reuse the same machinery for gossip validation, but changing the bid structure now feels too late.
    - Grandine confirmed they already have the block_hash check implemented.
    - Potuz noted that adding a root check to the bid would be a hard blocker for future slot-type auctions, since it creates a commitment on transactions that is harder to remove. However, he agreed it is better than doing RLP on the CL.
    - Terence raised the question of whether Sepolia is already broken; pk910 noted Sepolia is basically end-of-life and should not block decisions.
    - Barnabas emphasized not overcomplicating the CL just for the sake of saving Sepolia; a new testnet can be launched next year.
    - Decision deferred to after the ACDT call on Monday, pending clarity on 8037/8038 EL decisions and Sepolia status. A breakout may be organized.
- notes.json section "Devcon L1 R&D Workshop Recap" [00:20:04]: Will summarized the two-day Devcon workshop covering Glamsterdam retro, Hegota planning, and an emergent multi-day PQ/AI urgency discussion.
    - The EF protocol cluster organized a two-day workshop before Devcon, as is tradition.
    - Day 1 focused on Glamsterdam retro and Hegota planning: volatile frames, devnet planning, 8037 networking breakouts, and integrating AI into the development process. Three rooms were recorded; recordings are being processed.
    - Day 2 focused on ISTAR and the PQ roadmap, starting with a presentation from Project 11 (a blockchain-agnostic quantum consultancy group) on migration paths and deadlines for governments and financial institutions.
    - Justin Drake presented an updated PQ roadmap based on the Cambridge Post-Quantum Workshop held two weeks prior.
    - The Cambridge workshop consensus on Q-Day shifted from 2032 (a year ago) to 2029 (current consensus), reflecting acceleration in AI capabilities and challenges to ECC.
    - Discussion during the workshop led to a spontaneous multi-day continuation in "Room 203" at Devcon, with scenario planning, CL/EL breakouts, and exploration of more aggressive fork timelines.
    - Justin Drake had previously presented "Mission 2028" with 3 post-Glamsterdam hard forks; the Room 203 discussions explored even more aggressive approaches.
    - EF cryptography team members (George Kadianakis, Dmitry Khovratovich, Antonio Sanso, Gottfried Herold) were present on the call for PQ/AI questions.
- notes.json "Post-Quantum / Post-AI Urgency Assessment" [00:27:04]: - ETH Labs offered to withdraw Quick Slots (EIP-8198) from Hegota to demonstrate commitment.
- notes.json section "Hegota Scoping and FOCIL" [00:50:49]: Hegota scoping is being reopened; FOCIL's compatibility with PQ is the most urgent open question, with no decision made yet.
    - Caspar confirmed ETH Labs is withdrawing Quick Slots from Hegota; Barnabé Monnot confirmed this with a link to [his comment](https://github.com/ethereum/pm/issues/2291#issuecomment-6825223023).
    - Ansgar outlined concrete implications on the CL side: FOCIL definitely in Hegota at DEFCON 3, likely postponed at DEFCON 2; PQDC at DEFCON 3, choice of PQDC vs PQ Gasper at DEFCON 2; quick slots and small feature EIPs questionable at 3, definitely out at 2.
    - Potuz argued scoping should not be based on future features that depend on a roadmap we never commit to; FOCIL with multi-kilobyte ILs is unlikely to work with PQ Gasper at 12-second slots.
    - Soispoke argued FOCIL is relatively simple on the CL side, its interactions with frames are conceptually clear, and it should not be framed as a major blocker for PQ. He noted ILs are highly ephemeral (4-slot lifetime, never on-chain) and need not support all transaction types.
    - Matthew Keil asked for concrete design questions that need answering before deciding on FOCIL, particularly regarding EL integration complexity with frames.
    - Caspar noted FOCIL compatibility with PQ is unclear, and without FOCIL the CL could move independently from the EL (EL ships frames while CL works on PQ consensus).
    - Lean F (ethrex) confirmed they have been working on FOCIL and its interaction with frame transactions but see a potential delay to PQ features.
    - Vitalik noted in chat that for FOCIL to work for PQ privacy use cases, it would need to support up to 128 kB, and each IL would need an aggregate STARK even post-EIP-8288.
    - Ansgar proposed that the FOCIL decision (confirm for Hegota or postpone) be made at the call in 2 weeks, not today.
    - Toni Wahrstätter argued the focus should be on shipping frames on the EL side first, since the CL PQ transition is instant but the EL transition requires user migration, hardware changes, etc.
    - Barnabé Monnot gave his view: FOCIL + quick slots are fine for DEFCON 3 / end-2028 delivery with DC, but neither is fine for shipping end-2027 with PQ Gasper.
- notes.json "PQ Gasper vs. PQ Decoupled Consensus" [01:03:31]: - Mikhail Kalinin cautioned that assessing PQ Gasper feasibility requires deep work on aggregation bandwidth, compute, and attestation pool changes; a few weeks may not yield strong evidence, and switching to PQDC mid-process is a real possibility.
- notes.json "PQ Gasper vs. PQ Decoupled Consensus" [01:03:31]: - Networking was identified by multiple participants as the biggest unknown; Csaba offered to help with P2P questions and referenced [SEACAST](https://notes.ethereum.org/@cskiraly/seacast) work on large message propagation.
- notes.json section "PQ Networking and TLS" [01:17:47]: ~80% of CL network already uses hybrid PQ TLS; Felix is working on broader PQ networking including node identities and discovery.
    - Matthew Keil raised the question of post-quantum TLS readiness.
    - Kamil Salakhiev reported that approximately 80% of the CL network already uses hybrid PQ key exchange via GoLibP2P; he submitted a PR for rust-libp2p as well.
    - PQ TLS on the networking side is less consensus-critical but still important, primarily for harvest-now-decrypt-later attacks.
    - Felix (Geth) confirmed he is working on PQ conversion for the networking layer beyond just TLS configuration, including node identities and the discovery protocol. He plans to present on this soon.
    - EL networking PQ status may differ from CL and needs further attention.
- notes.json section "PQ Material Registration EIP (EIP-8483)" [01:19:37]: EIP-8483 (PQ material registration) was accepted as PFI for Hegota; no objections raised.
    - Justin Traglia proposed [EIP-8483](https://github.com/ethereum/EIPs/pull/12609) for PFI into Hegota, with a corresponding [consensus-specs PR #5809](https://github.com/ethereum/consensus-specs/pull/5809).
    - The EIP allows validators and builders to register PQ keys ahead of a future fork by introducing two new execution request types.
    - Registration data is opaque, not locking into a particular signature scheme; re-registration is possible if the scheme changes.
    - System contracts can be deployed on the EL within weeks (no fork needed), allowing registration to begin as soon as the signature scheme is finalized.
    - At the Hegota fork, the CL would begin consuming queued registrations from the EL into the Beacon state.
    - Potuz emphasized the urgent part is agreeing on the design, auditing the contract, and deploying it so the community can start registering; the fork part itself is simple.
    - Dima Gusakov (Lido) asked about the risk of registering material that becomes "trash" if the scheme changes; Potuz and Traglia clarified that a new system contract could be deployed if needed.
    - Barnabas asked about Beacon state size impact; Potuz estimated ~40 MB for 1 million validators, noting the current state is ~400 MB, and the data is consumed and dropped after the PQ transition fork.
    - Kevaundray Wedderburn noted the PQ registry should be in Hegota and highlighted related EIPs: EIP-8151 (disable legacy ecrecover) and EIP-8298 (setcodefrom) for EOA upgrades.
    - No objections to PFI; Ben Edgington confirmed the EIP is accepted as PFI, with CFI to be considered at a future call.
- notes.json section "Quick Slots DFI and Remaining Hegota EIPs" [01:28:54]: Quick Slots (EIP-8198) moved from CFI to DFI for Hegota; discussion of other CFI'd EIPs deferred to the next call.
    - Caspar Schwarz-Schilling (ETH Labs), as champion of EIP-8198 (Quick Slots), proposed to DFI it from Hegota to make room for PQ priorities.
    - Barnabé Monnot, as co-champion, did not object.
    - No objections raised; Quick Slots moved from CFI to DFI.
    - Soispoke requested that the other CFI'd Hegota EIPs also be discussed; Ben Edgington confirmed this will happen at a future call, not today.
    - Ansgar urged that the quick slots sacrifice not be in vain and that the freed capacity actually accelerate PQ work.

