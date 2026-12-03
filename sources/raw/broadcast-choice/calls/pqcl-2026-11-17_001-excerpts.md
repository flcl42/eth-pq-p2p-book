URL: https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl/2026-11-17_001
Fetched: 2026-12-02 (forkcast 495d23a)

# PQ-CL Breakout #1, 2026-11-17 (ethereum/pm #2304)

Call issue: https://github.com/ethereum/pm/issues/2304 (agenda: 'PQ Consensus Layer working session'; jtraglia comment: breakouts are 'Essentially a coworking space like we had at devcon'). NOTE: this transcript has NO speaker labels (YouTube-style captions); any speaker named in the report is an inference.

Transcript lines are verbatim from transcript_corrected.vtt (machine transcript; names and terms are often mis-heard). Each line is one VTT cue: `cue-start-time Speaker-label: text`. Each passage is under its own heading; lines between passages are omitted. Chat lines are verbatim from chat.txt (`time<TAB>name:<TAB>text`; multi-line messages joined with ` / `; emoji reactions omitted).

## Transcript excerpts (transcript_corrected.vtt, unlabelled)

### 00:07:37-00:11:25 subnets vs committees; aggregates per subnet; 'P2P crowd in Mumbai'

```text
00:07:37 I agree. I think just reducing both the committee and the sentence sounds so much simpler from my perspective, but
00:07:47 It may not actually be simpler.
00:07:51 I have a question. What was the reasoning to decouple them, like leaving the same number of committees, but reducing the subnets
00:08:01 I was assuming I was not paying attention to the detail. I was assuming them to be
00:08:07 the same. So it was just a way of trying to reduce the complexity, potential complexity in changing
00:08:14 The number of committees or there were another reason behind that.
00:08:26 I might not be the best person to answer that. I wasn't around for phase zero respects.
00:08:32 But we did do the same thing for, like, blobs
00:08:36 Maybe someone else can answer.
00:08:40 From my understanding is that we would like to increase a number of validators in a subnet for more optimal aggregation of PQ signatures
00:08:53 But it seems to me that if we keep the committee number the same
00:09:00 This will not
00:09:03 We will not reach that goal with the aggregation
00:09:09 Because then we have, say we have 16 subnets, we have 64 committees
00:09:15 It means that we have four committees per, like, that
00:09:19 propagate their attestation in one subnet. Each of those committee will have a own set of aggregators.
00:09:28 Each subnet will produce four aggregates at least
00:09:32 Which actually requires
00:09:36 than to have
00:09:40 One more round of aggregation or just, you know, do 64 to one or instead of doing 16 to one
00:09:50 I think
00:09:51 So I'm not sure if it makes sense to actually change the number of subnets in this case
00:09:56 Like with 64 subnets, we can just reduce the number of aggregators in each subnet like
00:10:03 Yeah, and we'll have similar situation
00:10:09 I think Enrico is asking why was it originally designed this way where there's a different number of committees or
00:10:16 A config for the number of committees, and a config for the number of subnets
00:10:17 Yeah, essentially, the question is why it's been reduced only the subnets and not the committees
00:10:24 In the PQ, in the PQ
00:10:29 Spec
00:10:32 I think it was a mistake because the number of proofs scales of the number of committees and not the subnets. So I believe we should have reduced the number of committees
00:10:46 As well, but you can also do it with the number of subnets, right? Like, you can have 16 subnets, 64 committees, 4 committees per subnet, and then do a mini aggregation within a subnet. This is like another topology that you can do
00:11:05 Potuz
00:11:07 Talking with the P2P crowd in Mumbai, I got the impression that they were under the mistaken assumption that either subnets or committees or anything would mean that that aggregator would be aggregating a single head vote
00:11:25 And that, I think, was a mistake.
```

### 00:44:00-00:44:36 purpose of spec: viability with gossip-sub

```text
00:44:00 Sorry, I have a question, like, about the spec itself. So, like, the intention of the spec is to basically code it out and see the viability of this
00:44:11 anti-spec working with gossip-sub with, like, all the increased signature sizes within the time limits we have right now. Is that what we are working on?
00:44:22 Yeah, pretty much.
00:44:24 Okay
00:44:26 But also pretty much everything that we're going to figure out in PQ Gasper will also apply to PQDC. Like they're going to have to figure out how to handle withdrawals and
00:44:36 Pre-registrations and exiting validators that don't register, etc.
```

### 00:56:58-00:59:23 exits moved to EL to protect CL P2P stack; 300 KB proofs

```text
00:56:58 Well, one of the big reasons why we moved it to an execution request was so that we didn't have to store the signatures in
00:57:05 Like
00:57:07 Block body, or in the state, or whatever.
00:57:11 Yeah, it's not unrelated to PQ. So the problems we have with BLS changes, which is why we want to get rid of them quickly and why we didn't want to have pre-registration as a BLS change
00:57:25 is that it's very hard for us to protect the P2P stack on the CL side.
00:57:29 And now we're telling, well, we already have this voluntary exit that it is already a problem that we might be dosed by them. And now we're going to move into having each one of these messages much larger.
00:57:40 So it is much safer to just use the EL for this, the execution requests work very well for this.
00:57:50 Right, that's my ask, like, basically, if it's the increase of the size that's of the messages that are going to be propagating in P2P is the concern
00:58:02 Because we changed the size significantly. If it is that, yes.
00:58:05 Yeah, and we're gonna have to touch… we're gonna have to touch that code anyways, right? Because we're gonna have to change the SSZ object that comes. We're going to have to change the validation of that SSZ object. So all of those paths for execution for withdraw, for exits
00:58:20 are going to have to be changed anyways, so we're going to have to, like, change the topic and so forth. So if we aren't changing those things, then we might as well just, like, get rid of it.
00:58:29 If we want to keep the functionality, then we can just add the execution request because it's simple. But even getting rid of this is better than just keeping as it is.
00:58:40 Yeah, I mean, I'm not convinced it's a massive
00:58:43 Is she right? Because it's, what is how many voluntary exits in a block like 16? So it's 32 kilobytes versus the 300 kilobyte proof
00:58:52 I mean, I still think we should do the proper thing.
00:58:54 The DoS is on the P2P stack, not on the block.
00:59:00 You mean just because of redundancy of sending around the two kilobytes
00:59:05 Yeah, or attackers being able to like send this many messages like we need to start validating, and now we validate them after downloading a bunch of stuff.
00:59:16 Right, I see. Yeah, I'm
00:59:19 But we have like a 300 kilobyte proofs that are being sent around. I mean, yeah, there's just my shutting.
00:59:23 Yeah, which is also a nightmare. Yeah. Aggregations are also a nightmare
```

### 01:02:13-01:03:21 16 committees: bandwidth per subnet trade-off

```text
01:02:13 Is that the first thing we should try?
01:02:22 I think so. And then I guess the numbers that we're dealing with is around 2 to 2.5 seconds to do a 16 to 1. I mean, it could be faster than this, but this is like a good
01:02:35 Ballpark number to keep in mind when doing slot scheduling.
01:02:36 Okay, won't it make it more expensive for
01:02:40 Well, aggregators per committee to aggregate to aggregate
01:02:45 And wouldn't there be more like
01:02:49 Like, network bandwidth per committee or per subnet.
01:02:54 Still?
01:02:56 Or what are the trade-offs? I guess is my question.
01:03:05 Yeah, so the trade-offs is that you have less committees, but each committee is now four times bigger, which is, I think, okay, as long as we're okay with also it being 2 to 2.5 seconds to aggregate
01:03:21 all the signatures in the committee.
```

### 01:28:35-01:29:54 why fewer aggregators: duplicate aggregates waste bandwidth

```text
01:28:35 Wait, so we will have 4, 16 committees, 16 subnets, and 4 aggregators per committee, right?
01:28:45 And why do we reduce the number of aggregators? Is this because the aggregate is going to be much bigger than that and we want to reduce the bandwidth consumption
01:28:56 Yeah, so what Camille was saying is that by having very large number of aggregators, then you get a lot of repetitions. And then that's wasted bandwidth
01:29:07 There's a problem, though, that if we have only four aggregators and we might not even find an aggregator in a subnet if we keep the selection as now. If we don't, then I'm worried about situations in which we're forced. And then you might not see
01:29:27 Wait, so…
01:29:28 An aggregator within your kind of branch. So yeah, I feel like these numbers should be analyzed more carefully.
01:29:31 Right, but we also have these
01:29:35 rule in the aggregator in the aggregate propagation, where you are
01:29:40 free to discard
01:29:42 The aggregate that is a subset
01:29:46 of the beats, of the committee bits that you have already seen. I mean like won't it addressed this bandwidth consumption problem
01:29:54 Anyway.
```

### 01:33:34-01:37:47 64 proofs to global topic; staggered aggregate broadcast idea

```text
01:33:34 Can we talk about the issue of getting from whatever number of aggregators to one aggregate that we put on the block
01:33:43 How does it work?
01:33:45 On Mumbai, we were told the proposer would get 16 of these objects and it would need to make a recursion 16 to 1. That would take about three seconds
01:33:54 Now people are talking about like going from 16 to it's not really clear, like from 64 to 16. And then the proposer from 16 to one. How does this work?
01:34:05 The numbers I'm seeing on the chat are not feasible.
01:34:08 So I think the 16 to one might have been a mistake because you need
01:34:13 I can see the rationale in that if you have 16 committees, 16 proofs you do a 16 to one, and then you put that in the next block. But you don't have 16 proofs because each committee has, let's say, 4 aggregators. So you have
01:34:28 4 times 16 proofs
01:34:32 And four of them per commit… oh, yeah, I mean, it's redundancy, right? Like
01:34:37 So you need to have some way to go from
01:34:41 4 proofs per committee to one proof per committee.
01:34:45 or you send all 64 to the global topic, and then you have somebody
01:34:51 aggregate those, or just choose the best ones per committee.
01:35:00 If you do the 4 to 1, this adds one more layer of recursion, right?
01:35:08 Yeah, so the yeah
01:35:09 Which we currently, as far as I can see, we don't have
01:35:14 any extra time. I mean, we're already
01:35:18 We already need an extra second from somewhere
01:35:27 Wait, why don't we have extra time? Like, isn't on the global topic right now, then we have like six seconds
01:35:37 Yeah, so the numbers I was told would be that just the single attestation broadcast would take between two and three seconds to reach the aggregator. Aggregating would take also between two and three seconds, and the recursion would take also between that was at least 3 seconds
01:35:55 So
01:35:57 How do we make this fit with an extra recursion, which I assume the 4 to 1 would also be like 2 seconds or 3 seconds? How do we make them fit in this slot? It's just
01:36:06 Why… why the recursion is so long? Why are you saying two to three seconds?
01:36:12 Well, those are numbers that you guys gave us.
01:36:15 Like
01:36:17 A benchmark that was between two seconds and 3 seconds. I mean, of course, there were benchmarks that were much faster on a powerful Mac
01:36:25 Yeah, okay, this is a machine. Because on the M4, this is around 0.2 seconds
01:36:33 Yeah, yeah. So
01:36:36 We should benchmark actual validators, like M4 ARM boards are not on validators now
01:36:45 What I wrote in the chat is that the four to one should be faster than the 16 to 1, so the two to three seconds was based on the 16 to one
01:36:56 We can definitely benchmark what the four to one is. It should be roughly linear, but we should get numbers to confirm
01:37:03 Yeah, I confirm it would be linear
01:37:06 Can we then
01:37:08 Can we then not play games with aggregators and then have the aggregators themselves try to do a 4 to 1?
01:37:18 Yeah
01:37:19 like, staggered the way that the time at which you send… you broadcast your aggregate
01:37:23 In the happy case, the last aggregate contains all of the previous ones and then can be chosen
01:37:29 And in the unhappy case, the proposer just picks one from the four aggregates that he gets
01:37:34 Yeah, that'll be my preference. Somehow you choose, yeah, somehow you choose the aggregates from each committee to pick the best one or just to aggregate the best, aggregate them all together.
01:37:47 Before sending it to the global topic
```

### 01:46:54-01:50:04 P2P data volume, gossip amplification, benchmark/simulate bandwidth

```text
01:46:54 You always have at least the best. You can always pick the best proof
01:47:00 of the best topic
01:47:05 Right? But this is a
01:47:07 This is from one committee, right?
01:47:09 Yeah, yeah. Yeah. So I think the biggest problem we have is not even like on the recursion itself now. The biggest problem we have is that we already, even reducing the number of aggregators, we already have a lot of data going around in the P2P stack
01:47:24 So how are we going to deal with that? Already that.
01:47:28 Forget about the proposer, like making one proof
01:47:39 Sounds like a good topic for tomorrow.
01:47:42 Given that we only have like
01:47:44 Yeah
01:47:45 8 minutes left today
01:47:51 Yeah, like, even with the 16 aggregators in the global topic, it's already a lot of traffic
01:47:59 And this kind of
01:48:01 Well, food to note at the capacity, even like if we have 6 seconds to propagate them all, which I am not sure about because the proposer will need to have time to do the final aggregation.
01:48:13 If we do three seconds, it's going to be like, yeah
01:48:19 With the gossip amplification. Yeah.
01:48:20 Wait, the aggregates will never have three seconds. The aggregates will never have six seconds
01:48:25 If we're talking about the attestation going out at three
01:48:29 Yes.
01:48:30 Then, so are we counting when the aggregation taking less than one second?
01:48:42 Yeah, probably not six, maybe five seconds. I don't know. That's the worst case. Yeah
01:48:46 Yeah, that's what I was counting on
01:48:48 Yeah, yeah, yeah. But anyway, like, if… if we have… if we have 5 seconds, it's just a lot still with the 16 aggregates. But we are discussing more right? So because there will be duplicates
01:49:02 I mean, like, there will be more than like one aggregator or subnet
01:49:08 or per committee.
01:49:13 That's something like the node should stop doing any other P2P work at this moment in time where these aggregates will be floating in the
01:49:25 In the network because it's already puts a node at capacity, I guess
01:49:40 Yeah, I guess it would be good to just benchmark
01:49:43 this to see exactly how much bandwidth we need
01:49:48 Because it's not super clear to me what the solution would even be. Like if we upgrade the bandwidth requirements, or if we need to do more slot rescheduling. And that's kind of hard to know until you sort of benchmark to see what the numbers are
01:50:04 Or at least have simulations to show what the numbers are.
```

### 01:55:09-01:57:43 aggregates ~300 KB; global aggregate topic

```text
01:55:09 Potuz
01:55:11 I wanted to say something good and bad at the same time about aggregation, which I haven't seen here being discussed.
01:55:19 This last recursion that we are kind of assuming it's 16 to 1, or whatever number of aggregators we have to 1 on the proposer side, that's only in the happy case. Most of the time, proposers are also including attestations and aggregates that weren't included in previous slots
01:55:35 So even in the usual working scenario, we would be aggregating many more than whatever the number of aggregators for the current slot is into the next proof
01:55:46 However, I think this is actually good news because I think we can always make aggregators for slot N to aggregate everything that they had even from before and the proposer will also have much more time than just the 3 seconds for the current slot committee
01:56:02 But also to include aggregates from before
01:56:06 So I think we should include this into whatever simulations we have. And we should make aggregators from previous slots. Yeah, so
01:56:18 Have in mind this for the proposer as
01:56:20 And then nothing for the current slot?
01:56:24 No, you want to do for the current slot, that you always want to do, but the point is that we have a lot of slack on our blocks to include attestations. We have a lot. We can finalize the chain with only 12% of the blocks coming in. We've seen this already.
01:56:39 So I think in principle, we should be much more robust, even if that recursion fails.
01:56:48 Orange, we're gonna have issues, with too much data, though?
01:56:52 If we keep including that
01:56:55 Like
01:56:57 The aggregates are quite heavy
01:57:01 No, the aggregate still is like 300 kilobytes, and then the attestation data itself would increase linearly, but that's just nothing compared to the block size. And so, Francesco, can you explain this thing? I understand that
01:57:15 Oh, okay. So this is really about four choice, on-chain for choice versus like scene subnet. But that's not the case, right? So we will have validators for choice importing attestations from the aggregated topic, which is global
01:57:42 Yeah
01:57:43 Yeah, so this goes for the proposer aggregation, then it's fine if this is delayed, it's just about inclusion, but the aggregator aggregation, like the the first pass that gets stuff into a global topic that needs to actually happen on time
```

## Chat excerpts (chat.txt)

```text
00:35:48	Potuz:	We want to check if gossipsub and gasper will do it or not
01:00:56	Mikhail Kalinin:	Replying to "What is the benefit ..." / yeah, the reason would be to keep the scope simpler, not deploying yet another contract on EL. but I see the trade off on the CL p2p side
01:02:42	Francesco D'Amato:	Has anyone written down a model for this? Or how are these numbers being decided?
01:04:03	Mikhail Kalinin:	Replying to "What is the benefit ..." / EL provides economic guarantees; CL can introduce an LRU cache. But the bandwidth and computation consumption will still be more or less the same whether it is CL or EL
01:04:22	Francesco D'Amato:	Replying to "Has anyone written d..." / Number of subnets, committees, aggregators etc...
01:05:13	Potuz:	Replying to "Has anyone written d..." / Yes, Kamil and Csaba have been running a bunch of simulations, my problem is that they lack context on actual consensus
01:05:28	Potuz:	Replying to "Has anyone written d..." / So under long forks I suspect we can be easily split if we reduce the number of aggregators
01:05:49	Potuz:	Replying to "Has anyone written d..." / Or with the current selection algorithm we may find subnets without any aggregator, etc.
01:11:23	Luca | Vero:	Replying to "How confident are we..." / Even from the ballpark figures I’ve seen and are unlikely to change substantially, DC seems like a much better fit when it comes to solving the PQ aggregation + bandwidth issues
01:15:13	Iván | ethrex:	Replying to "How confident are we..." / I agree that it’ll help solving potential bandwidth issues
01:25:19	Mikhail Kalinin:	Replying to "Have we decided to u..." / I have a more general question. Why do we want to reduce a number of aggregators instead of reducing a number of committees and subnets and keeping aggregators at the expectation of 16 VRF-selected as they are today?
01:29:25	Francesco D'Amato:	Do we get 16 * 4 proofs in the global topic?
01:29:47	Kevaundray Wedderburn:	Replying to "Do we get 16 * 4 pro..." / Currently yes, unless we do a 4 -> 1 on the subnet
01:30:09	Potuz:	Replying to "Do we get 16 * 4 pro..." / Yeah this was the mistake of the P2P crowd that seemed to assume that each subnet would have a single head
01:31:18	Francesco D'Amato:	Replying to "Do we get 16 * 4 pro..." / I mean, how do we avoid getting a single merged proof instead of a bunch more? (With different combinations)
01:32:46	Kevaundray Wedderburn:	Replying to "Do we get 16 * 4 pro..." / I dont see anyway except choosing the best (proposer could do this on the global topic) or one of the aggregators does a 4->1 before pushing to the global topic
01:35:49	Yann Vonlanthen:	Replying to "Focil doesn't matter..." / Playing devils advocate, perhaps there is an argument to be made that for proposer duties it’s easier to do it from a smaller backup machine, while for aggregation this would be costlier, given you need higher bandwidth and compute?  / And thus perhaps still some value in protecting aggregators? Not clear to me
01:37:19	Francesco D'Amato:	Replying to "Do we get 16 * 4 pro..." / Even with a proposer that aggregates everything, what about the traffic in the global topic?
01:41:02	Mikhail Kalinin:	Replying to "Do we get 16 * 4 pro..." / if they are not disjoint then “# [IGNORE] A valid aggregate with a superset of aggregation bits has not already been seen” can help to reduce the traffic
01:42:29	Potuz:	Problem with incentivizing is that you need to allow anyone to send them and then you open the p2p stack for a DOS
01:43:06	Barnabas:	p2p bid could include the aggregate?
01:43:20	terence:	Replying to "p2p bid could includ..." / That’s a DOS though
01:43:33	Barnabas:	Replying to "p2p bid could includ..." / how big is the aggregate?
01:43:44	Kevaundray Wedderburn:	Replying to "p2p bid could includ..." / ~300KB
01:46:12	Yann Vonlanthen:	Replying to "p2p bid could includ..." / I think it’s also DOS if you don’t get a payload right?  / Happy to be proven wrong, but it seems quite a similar assumption to me:  in both cases if you don’t get it from the builder you need to add a worse version yourself / (Not saying it’s desirable, in either case :))
01:47:38	Mikhail Kalinin:	Replying to "Do we get 16 * 4 pro..." / with these numbers even 4 aggregators seem to much. we have 6s seconds to propagate aggregates though. but that’s already a lot
01:47:45	Satyajit:	chunking?
01:51:52	Yann Vonlanthen:	Replying to "relying on the build..." / Also this would only be for a single fork (until DC ships), and would raise fairness for entities running on nodes with low bandwidth until then
01:51:52	Toni Wahrstätter:	Replying to "Should we SFI quick ..."  /  Today we assume the EL owns 6/12s of most resources of a machine. Sounds like CLs will need to do much more compute.
01:57:08	Francesco D'Amato:	Replying to "It’s important to ha..." / We don’t want to assume validators are listening to all subnets
01:58:32	Francesco D'Amato:	Separate point: having a spec is nice, but seems clear that the main thing we need to figure out is the aggregation stuff, which the spec is not really that important for. What is the plan to get more confidence on that? Ideally not just simulations?
01:58:56	Barnabas:	Replying to "Separate point: havi..." / we need a devnet with aggregations on it
01:59:32	Francesco D'Amato:	Replying to "Separate point: havi..." / We need a large globally distributed devnet ideally
01:59:51	Mikhail Kalinin:	Replying to "Separate point: havi..." / can we do devnet for aggreagtes only? without advanced spec
```

## MACHINE SUMMARY (forkcast notes.json / tldr.json / key_decisions.json; machine-made, not verified, may overstate or misattribute)

- tldr.json highlights/pq_fork_design [00:56:57]: CL-triggered voluntary exits replaced with EL execution requests to avoid large XMSS signatures on P2P gossip stack
- tldr.json highlights/pq_aggregation [01:02:22]: Proposal: reduce committees 64→16 (matching subnets); each committee ~4× larger; aggregation cost estimated 2–2.5s to do a 16→1 recursion
- tldr.json highlights/pq_aggregation [01:34:05]: 64 proofs on global topic (~6.25 MiB/slot) identified as primary bandwidth concern; no clean solution reached; flagged as main open blocker
- tldr.json highlights/pq_aggregation [01:44:47]: Direction of travel floated as the first thing to try: 16 subnets / 16 committees / 4 aggregators per committee via RANDAO + balance-weighted look-ahead in beacon state; not settled
- tldr.json action_items [01:59:32]: Stand up a large, globally distributed devnet to validate aggregation viability on real network topology (raised in chat; no owner assigned) | Unassigned
- tldr.json decisions [00:56:57]: CL-gossipped voluntary exits removed; replaced with EL execution requests
- tldr.json decisions [01:45:36]: RANDAO (not VRF) agreed for aggregator selection; committee/subnet/aggregator counts remain open pending bandwidth benchmarks
- notes.json "PQ Fork Activation Threshold" [00:35:42]: - No ENR signaling or new gossip topic for PQ readiness will be added; it is assumed that validators who register PQ keys will be ready for the fork, same as any other hard fork.
- notes.json section "Voluntary Exits as Execution Requests" [00:54:55]: CL-gossiped voluntary exits will be replaced by EL execution requests to avoid large PQ signatures on the CL P2P layer.
    - The PQ spec removes CL-gossiped voluntary exits and replaces them with a new voluntary exit execution request on the EL.
      - Motivation: PQ signatures are much larger than BLS, making CL P2P DoS protection harder; execution requests already have an EL fee market for DoS mitigation.
      - The CL would otherwise need to download and validate large XMSS signatures over gossip for voluntary exits.
    - Potuz: the EL approach is safer; execution requests work well for this. Even removing voluntary exits entirely would be better than keeping the CL gossip path with large PQ signatures.
    - A known issue (from Lido): someone can spam small withdrawal requests to keep the pending-balance-to-withdraw nonzero, blocking operator-initiated exits. This is an existing problem, not PQ-specific, and will not be addressed in the PQ fork.
    - Agreement: proceed with execution requests for voluntary exits; keep scope minimal.
- notes.json section "Committee and Subnet Reduction" [01:02:03]: Committees and subnets will both be reduced to 16; the original spec mistakenly only reduced subnets.
    - The original PQ spec reduced subnets from 64 to 16 but left committees at 64, which was identified as a mistake — the number of proofs scales with committees, not subnets.
      - With 64 committees and 16 subnets, each subnet would have 4 committees producing 4+ aggregates, requiring an extra aggregation layer.
    - Agreement: reduce both committees and subnets to 16, making each committee ~4× larger.
      - This eliminates the need for an intermediate aggregation layer within subnets.
      - Trade-off: larger committees mean each aggregation takes longer (~2–2.5 seconds), but this fits within slot timing.
    - No objections were raised to the 16/16 configuration.
- notes.json "Aggregator Selection: RANDAO vs VRF" [01:04:26]: - Potuz's key constraint: gossip message validation must not require recreating a beacon state; aggregator assignments must be derivable from cached or head state data.
- notes.json "Aggregator Selection: RANDAO vs VRF" [01:04:26]: - Terence summarized the working parameters: 16 subnets, 16 committees, 4 aggregators per subnet, stored in beacon state, balance-weighted selection.
- notes.json section "Aggregation Bandwidth and Slot Timing" [01:33:43]: 64 aggregate proofs (~6.25 MiB) on the global topic is too much bandwidth; reducing to 16 is still large; this is the main unresolved blocker.
    - With 4 aggregators × 16 committees = 64 proofs (~100 KiB each) flowing through the global topic, total bandwidth is ~6.25 MiB per slot — identified as prohibitively high.
      - Even 16 aggregate proofs (one per committee) is considered a lot.
      - Mikhail: 6.25 MiB/s is huge; even 16 aggregates would be too much.
    - Strategies discussed:
      - Having aggregators do a 4→1 merge within each committee before posting to the global topic, but this adds another recursion layer.
      - Staggering aggregator broadcast times so the last aggregator can incorporate earlier ones.
      - The IGNORE rule (drop aggregates that are subsets of already-seen ones) helps but is brittle and not worst-case robust.
    - Proposer-side recursion timing:
      - 16→1 recursion benchmarked at ~1.3s on AVX2 (EX63, 8 threads) in isolation; estimated 2–3 seconds under real-world conditions with other node workloads.
      - 4→1 should be faster than 16→1 and was confirmed as roughly linear, but no number has been benchmarked yet; adding the layer further compresses available time.
    - Attestation broadcast at 3s into the slot leaves ~5 seconds for aggregation + global propagation + proposer recursion — very tight.
    - Potuz noted the proposer must also aggregate attestations from previous slots (not just current), making the actual recursion larger than the committee count.
      - Silver lining: proposers and aggregators can begin pre-aggregating earlier in the slot.
    - Multiple participants (Francesco, Potuz, Luca, Barnabas) suggested that if slot timing cannot accommodate PQ aggregation, a minimal version of decoupled consensus (DC) should be pursued instead of extending slot times.
    - Builder fallback discussed: Potuz proposed that builders (via direct connections) could provide aggregates as a sidecar alongside bids. Titan expressed interest.
      - Strong pushback from soispoke, Pawan, Justin: relying on builders is brittle and incentivizes client forking.
      - Agreement: builder aggregation could be an optional fallback but must not be the primary path.
    - Topic flagged as the main unresolved blocker; to be continued in the next session.

