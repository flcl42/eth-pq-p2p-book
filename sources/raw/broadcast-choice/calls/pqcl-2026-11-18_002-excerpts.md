URL: https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl/2026-11-18_002
Fetched: 2026-12-02 (forkcast 495d23a)

# PQ-CL Breakout #2, 2026-11-18 (ethereum/pm #2310)

Call issue: https://github.com/ethereum/pm/issues/2310. Pre-call jtraglia comment (verbatim, issue #2310): 'To reduce traffic on the `beacon_aggregate_and_proof` topic, only the "best" aggregates are propagated.' and 'These changes increase the amount of data propagated on per subnet, but will result in fewer aggregations (300 KiB proofs) in the `beacon_aggregate_and_proof` topic which is a necessary tradeoff.' Kamil Salakhiev and Csaba left this call for the P2P call (#11, same day) per chat at 01:33:40 and 01:39:05.

Transcript lines are verbatim from transcript_corrected.vtt (machine transcript; names and terms are often mis-heard). Each line is one VTT cue: `cue-start-time Speaker-label: text`. Each passage is under its own heading; lines between passages are omitted. Chat lines are verbatim from chat.txt (`time<TAB>name:<TAB>text`; multi-line messages joined with ` / `; emoji reactions omitted).

## Transcript excerpts (transcript_corrected.vtt)

### 00:22:22-00:26:42 'best aggregate' propagation rule

```text
00:22:22 Justin Traglia: Moving on.
00:22:24 Justin Traglia: This one will be a bit more controversial, and I think we can probably talk about it more later, but…
00:22:29 Justin Traglia: In an effort to reduce traffic on the aggregate topic,
00:22:35 Justin Traglia: I've changed this so that we only propagate the best aggregate, and that's defined as the aggregate with
00:22:42 Justin Traglia: attestations that,
00:22:46 Justin Traglia: the… sorry, the… how do I say it? The validators who attest their balance is greater than other aggregates.
00:22:52 Justin Traglia: But that's only done for, like, aggregates.
00:22:59 Justin Traglia: For the first thought that they can…
00:23:02 Justin Traglia: Oh, I can't use my words today.
00:23:04 Justin Traglia: just for the first slot for aggregates. For, like, late aggregates, we would judge them based on the same, like,
00:23:11 Justin Traglia: superset rule, so that would allow some, like, late attestations. I'm not… this is, like, gonna be, like, a trade-off, and…
00:23:18 Justin Traglia: I expect we'll discuss this more later.
00:23:22 Justin Traglia: Any quick comments on this now, or…
00:23:31 Kamil Salakhiev: Should it be precisely one aggregation? And is that, like, one aggregation per subnet? Am I getting correct? It would be…
00:23:39 Justin Traglia: One, there would be one best aggregate per committee.
00:23:44 Kamil Salakhiev: Yes.
00:23:44 Justin Traglia: the number of committees and subnets are the same. Yeah. We should end up with only 16.
00:23:51 Justin Traglia: Aggregates on the, on the aggregate topic, like…
00:24:05 Mikhail Kalinin: Francesco Susan.
00:24:07 Mikhail Kalinin: Yeah… sorry.
00:24:13 Mikhail Kalinin: Yeah, you can't you go back.
00:24:15 Justin Traglia: grow.
00:24:17 Mikhail Kalinin: Yeah, I just… I have a similar, maybe, comment than Francesco did, but I just, like…
00:24:24 Mikhail Kalinin: How do we actually… Find the best aggregate.
00:24:28 Mikhail Kalinin: Like, even, like, if we do this, to have this rule.
00:24:33 Mikhail Kalinin: Could there be a situation where we have, like, not the best aggregate, seen first, and then we have a better one, and then we have an even… even better than… than the one that before? So, I don't know.
00:24:50 Justin Traglia: Yes, there would be, at least at first.
00:24:54 Justin Traglia: Like, but eventually… The network would stop propagating to, like, other aggregates.
00:25:01 Justin Traglia: I mean…
00:25:01 Mikhail Kalinin: Right, but yeah, what if the, best aggregator is not, like, really perfect, it's not close to the, but those bits are, I don't know what's, like, in a…
00:25:11 Mikhail Kalinin: If a sample just, you know, have more than a half pits set in an aggregate, this is going to be the best one, right? So, and other aggregates will just not make it on that… from that subnet. Is that correct understanding?
00:25:27 Justin Traglia: Could you rephrase it one more time? You said if an aggregate has more than half the…
00:25:32 Mikhail Kalinin: Yeah, what, what if, you know, yeah, just, just some pull, just, propagate the aggregate, sense the aggregate, I don't know, it did not send any, single attestation into the subnet.
00:25:44 Mikhail Kalinin: But they just send an aggregate that has more than a half beats.
00:25:50 Mikhail Kalinin: Like.
00:25:52 Mikhail Kalinin: that outweighs any other potential aggregate from that subnet. It means that all those other aggregates will not make it into a global topic.
00:26:01 Mikhail Kalinin: Correct.
00:26:03 Justin Traglia: Well, what if one of the… well, yes, but what if one of the other aggregates has…
00:26:09 Justin Traglia: You know, more stake.
00:26:11 Justin Traglia: Err.
00:26:15 Justin Traglia: Yeah, I mean, if you submit a…
00:26:18 Justin Traglia: Yeah, how should I say? If you submit a aggregate that has
00:26:22 Justin Traglia: 50%, and the other ones have…
00:26:26 Justin Traglia: Less than 50% of stake, or whatever.
00:26:29 Justin Traglia: Then yeah, the other ones won't make it on-chain, even if they have different attestations in them.
00:26:34 Mikhail Kalinin: Yep. Yep.
00:26:35 Justin Traglia: Yep.
00:26:36 Mikhail Kalinin: Yeah, probably it's not, like, probably it's fine to think about it later.
00:26:42 Mikhail Kalinin: But yeah, I'm just, like, the first thing came to my mind.
```

### 00:27:04-00:38:37 benchmarks; Mikhail bandwidth napkin math; Potuz 'P2P crowd have solutions'

```text
00:27:04 Justin Traglia: Potuz?
00:27:08 Potuz: Yeah, so one issue with this thing of, like, sending this best aggregate is that this is going to essentially guarantee that some attestations will be not included in the next slot, and this will force the next proposer to be doing this recursion on the background.
00:27:25 Potuz: So I think we're always going to be, like, recursing, at every single time, and it's not really clear to me, given the numbers of benchmarks, if proposers even can do this.
00:27:35 Potuz: Like, Manu's actual validating node takes, now, like, 15 seconds to do the recursion, just 16 to 1.
00:27:47 Justin Traglia: Okay.
00:27:48 Barnabas: Did you say 16 seconds?
00:27:51 Justin Traglia: You said 15?
00:27:57 Thomas Coratger: Yeah, Justin, I think this is pretty important to discuss today as well, like, the benchmarks, and the hardware requirements, and what we have observed yesterday, because
00:28:08 Thomas Coratger: the numbers look very, very different from one machine to the other, so I guess this is pretty important to discuss.
00:28:16 Potuz: Actually, from the machines that I've been benched, that I've been benchmarking, most of them go around the same number, which is about 5 seconds to do the 16 to 1. But the problem that I see is that most proposers will be doing much more than 16 to 1, unless we, like, sort of, like, are selective on what are we including in the block.
00:28:42 Thomas Coratger: And you say that for Manu's machine, it is, like, 15 seconds? Do you know what is so different between your numbers and Manu's machine? Probably, it is much, like, much fancier your machine is?
00:29:00 Potuz: Yeah, so that machine is on the cloud, and it's probably a cheaper, a cheaper AWS thing.
00:29:08 Justin Traglia: For reference, Potuz's machine, at least in the US, cost about…
00:29:12 Justin Traglia: $1,200, the one that he benchmarked yesterday.
00:29:18 Justin Traglia: So… I feel like… Yeah. I don't know. That should be reasonable.
00:29:26 Justin Traglia: Hardware for stakers.
00:29:28 Potuz: But notice that already 5 seconds is just impossible then to propose. Like, with the current Gasper, with 5 seconds, that is my machine, which I think is the top of the line, would just be impossible to put… to put attestations in blocks.
00:29:45 Justin Traglia: Well, I would say it's top of the line for solo stakers.
00:29:49 Justin Traglia: But, yeah.
00:29:58 Justin Traglia: Mikhail?
00:29:59 Mikhail Kalinin: Yeah, I was, looking into those numbers, those benches, and, let's say that we, figured… we have figured out how to make those aggregates on-chain, maybe a slot after, like, in the next slot. Like, not in the next slot, but in two slots after.
00:30:18 Mikhail Kalinin: So it will slightly delay, finality in the worst case, maybe not delay, whatever. So it will just delay on-chain inclusion. The main problem, I think, that,
00:30:30 Mikhail Kalinin: that…
00:30:32 Mikhail Kalinin: we… it's quite difficult to solve, is to actually propagate all attestations in aggregates, or just plain attestations within this 9-second interval. So what's… from the, from what Potuz has shared on his machine.
00:30:51 Mikhail Kalinin: I've done some very basic napkin math with the help of the agent, and basically.
00:30:59 Mikhail Kalinin: Like, if we have a… 16 subnets.
00:31:03 Mikhail Kalinin: and 30,000 validators per slot, that's, like, slightly… that's more than we have today, but anyway, it's just, like, to have some slack here is not… I think it's fine.
00:31:17 Mikhail Kalinin: It will take, if… if… and given that the, with the number of signatures, the proof generation time, grows linearly.
00:31:26 Mikhail Kalinin: So I took that from the benchmarks, and with, like, 16 subnets, we will have 5 seconds to aggregate, to produce the aggregate.
00:31:36 Mikhail Kalinin: Which is… quite a lot of time. I mean, like, to produce the aggregate for a subnet.
00:31:42 Mikhail Kalinin: And yeah, that kind of… means that, we have,
00:31:49 Mikhail Kalinin: We have 4 seconds to propagate the attestation, to broadcast the attestation, and then broadcast the aggregates.
00:31:58 Mikhail Kalinin: So we can choose, like, 2 seconds for attestations, 2 seconds for aggregates, or 1 second for attestation. I mean, like, yeah, I… I don't think it's… it all fits,
00:32:09 Mikhail Kalinin: Like, quite well if we are not about to increase the bandwidth requirements for nodes, and this increase could be significant.
00:32:17 Mikhail Kalinin: So, yeah, I think that,
00:32:20 Mikhail Kalinin: This is the most… the biggest problem that, you know, have this on-chain inclusion… Pardon.
00:32:33 Justin Traglia: Thank you. Potuz?
00:32:40 Potuz: I'm sorry, I'm entering a building, I'll be back in 2 minutes.
00:32:46 Justin Traglia: Yeah.
00:32:48 Justin Traglia: Mikhail?
00:32:52 Mikhail Kalinin: Oh, yeah, no, I have nothing to add. I was just doing this stuff, like, you know.
00:32:58 Mikhail Kalinin: Recently, and realized that That's the bottleneck. I don't know. If my computation is correct, of course.
00:33:05 Justin Traglia: Okay, do you have a rough estimate of what bandwidth
00:33:10 Justin Traglia: Nodes would need to have in order to, like, support whatever it is that we do.
00:33:17 Mikhail Kalinin: I don't have, numbers for bandwidths, and probably bandwidths is, like,
00:33:22 Mikhail Kalinin: It's not the thing that we want to optimize.
00:33:25 Mikhail Kalinin: I was just basically asking to, to, to… yeah, so for 16 subnets and 2 aggregators, just 2 aggregators per subnet, that's the minimum, I think.
00:33:35 Mikhail Kalinin: Yeah, we would prefer 4, but for 2 aggregators per subnets, we'll have, like, around 7 megabytes of aggregates.
00:33:44 Mikhail Kalinin: To be propagated and, like, About 2 megabytes of attestations to be propagated, you know, so…
00:33:52 Mikhail Kalinin: Yeah, a very basic, basically, very basic stuff, like, if you have 2 seconds for aggregate,
00:34:00 Mikhail Kalinin: I guess, or, I don't know.
00:34:05 Mikhail Kalinin: 2 seconds for aggregate just means that it's, like, 3.5 megabyte per second,
00:34:12 Mikhail Kalinin: And we… the amplification factor is kind of 8.
00:34:16 Mikhail Kalinin: we can reduce it, I guess. I mean, with gossip-sub, it's gonna be very,
00:34:23 Mikhail Kalinin: Quite the bad, I mean… In terms of bandwidths.
00:34:31 Mikhail Kalinin: Got it. I guess something more than 100 megabit per second.
00:34:36 Justin Traglia: Okay.
00:34:37 Justin Traglia: Potuz?
00:34:38 Potuz: I think the P2P crowd have solutions to being able to broadcast these large objects, at least the aggregates, so if we are fine by delaying inclusion, and just, like, we could even force the proposer to only include attestations from two slots ago, instead of one slot ago.
00:34:57 Potuz: And then, as long as we make sure that we have a solution to broadcast for fork choice, we should be fine.
00:35:07 Mikhail Kalinin: Yes, I agree with that. I mean, like, as long as we have a solution that does not come with a lot of compromises, and
00:35:18 Mikhail Kalinin: then… then yes. I mean, yeah.
00:35:35 Kamil Salakhiev: Mikhail, when you say propagate aggregates, do you mean, like, propagate every aggregate from every subnet? Because, like, as we discussed, we could have cost validation rules where we only propagate, like, the best aggregate.
00:35:47 Kamil Salakhiev: And then we decrease in the bandwidth.
00:35:51 Kamil Salakhiev: In the network.
00:35:55 Mikhail Kalinin: I'm not sure we can have these,
00:35:58 Mikhail Kalinin: How do you do, like, you're saying the best aggregate for each subnet, right? So, one aggregate per subnet.
00:36:07 Kamil Salakhiev: It could be one, it could be two, for example, if you… but yeah, let's say we restrict it somehow, so we do not propagate every aggregate.
00:36:15 Mikhail Kalinin: Yeah, my computation is just with two aggregators per subnet, so it's just two aggregates per subnet.
00:36:22 Mikhail Kalinin: In the worst case.
00:36:35 Kamil Salakhiev: Right.
00:36:35 Mikhail Kalinin: I think that's… yeah, I think this is the problem that we should start thinking about and try to solve on the P2P, and understand what we will have to do in order to, like, make this happen.
00:36:49 Mikhail Kalinin: The problem of inclusion, as Potuz mentioned, we can even force proposer to do inclusion to slots after. That's kind of, like, one of the compromises, but anyway, it's probably not that bad to do.
00:37:05 Potuz: I think we're… we end up doing essentially the same on the couple Consensus. Like, no matter which consensus algorithm we use, we're gonna have to, like, be…
00:37:15 Potuz: Aggregating at the same average speed, or throughput, depending on how long we choose to be our average finality.
00:37:27 Mikhail Kalinin: Yeah, that's kind of true.
00:37:30 Mikhail Kalinin: But with decoupled Consensus, we don't have to, you know, compromise bandwidth requirements or whatever. We have more freedom.
00:37:38 Mikhail Kalinin: Because we don't have to be very…
00:37:45 Mikhail Kalinin: Yeah, there are not that much of a requirement to broadcast a lot of attestations.
00:37:51 Mikhail Kalinin: from the, from a slot, from a sub-round, till the end of that sub-round, so…
00:37:58 Potuz: Well, but, I mean…
00:38:00 Potuz: There's two issues. One thing is broadcast, which is important for fork choice, which is what I think Kev is asking also in the chat.
00:38:09 Potuz: And yes, we need to solve broadcasts, which seems to be a hard problem, but inclusion, on-chain inclusion doesn't seem to be so important to me.
00:38:17 Potuz: At least I don't see a reason why we should be worried about, like, being included so early.
00:38:27 Mikhail Kalinin: Yeah, it's basically my thoughts as well, so if we find a solution for, you know, broadcasting attestation-Q-Gasper till the end of the SLOT,
00:38:37 Potuz: from the point of view of fork choice, it does give the proposer a little bit less certainty, because they cannot assert their view by including the attestations in their own block, but I think we're past those kind of considerations.
```

### 00:39:11-00:43:27 Kev: methodology for networking decisions; Kamil answer

```text
00:39:11 Kevaundray Wedderburn: I have a meta topic, more on how do we make decisions, like, with respect to networking, maybe the networking folks,
00:39:22 Kevaundray Wedderburn: just know this implicitly. So, like, if I had the question of whether I should do 2… a signature size of 2K or a signature size of 4K, like, what is the methodology to actually figuring out that
00:39:35 Kevaundray Wedderburn: that question, like, is it just doing simulations? And…
00:39:40 Kevaundray Wedderburn: hoping it's, at least representative of mainnet, or are there other things to do for me to, like, figure out these networking-related questions?
00:39:56 Kamil Salakhiev: Yeah, when you say… sorry, could you repeat 2K and 4K? You meant the size of the signatures, or the size of the committees?
00:40:03 Kevaundray Wedderburn: It was just, like, an example of, like, if I want to decide between a signature size being 2K or 4K, how… like, yeah, what's the methodology for me to actually choosing an answer here?
00:40:16 Kamil Salakhiev: Yeah, well, we should understand, like, we… we would never be able to give, like, precise numbers, like, how exactly this would look like on a mainnet.
00:40:24 Kamil Salakhiev: What we can do with simulations is basically compare and try to, like, simulate as close environment as possible to the mainnet, and then…
00:40:33 Kamil Salakhiev: Perform all different kinds of optimizations, and then, like, see how…
00:40:39 Kamil Salakhiev: Like, what kind of savings we can get.
00:40:42 Kamil Salakhiev: Yeah, one methodology that I was doing is basically just, I had
00:40:48 Kamil Salakhiev: I just cloded this PQ gateway that sits in front of the Prysm node, and…
00:40:54 Kamil Salakhiev: yeah, it basically increases the size of the signatures from BLS to XMSS, and then, yeah, try this PQ gateway to only, like, send
00:41:03 Kamil Salakhiev: number of the signatures that is to what we expect to have when we have, like, specific size of the committees, and number of the committees that we subscribe. And then, yeah, basically we have this bandwidth profile, and we can basically anticipate, like, how
00:41:16 Kamil Salakhiev: bandwidth would look like. And based on that, we take this as a baseline, and then we do simulations, and then, yeah, we see how
00:41:24 Kamil Salakhiev: Bandwidth decreases, and this gives us some picture, like, how we can actually, well, whether some specific change, is actually meaningful or not.
00:41:38 Kamil Salakhiev: But yeah, otherwise… If you want to have, like.
00:41:41 Kamil Salakhiev: Yeah, it's a good question, like, how do we get…
00:41:43 Kamil Salakhiev: How to increase our confidence to the… Like,
00:41:50 Kamil Salakhiev: Once we have, like, once we ship that to maintenance, so that nothing breaks.
00:41:56 Kamil Salakhiev: I guess the safest thing we can do is just, if we assume the worst possible scenario, like.
00:42:02 Kamil Salakhiev: Very slow notes, and simulations show that still we can aggregate.
00:42:07 Kamil Salakhiev: Within, like, one slot, then everything's fine.
00:42:11 Kamil Salakhiev: But, yeah.
00:42:15 Kevaundray Wedderburn: Yeah, maybe we can't get an answer on the call today, but I think this is probably, like, one of the more important things that we need to figure out, given a lot of
00:42:24 Kevaundray Wedderburn: these DC and Gasper questions are basically related to, networking, and if we can't get confidence in, like, at least choosing a particular answer, it seems like we're just gonna be…
00:42:36 Kevaundray Wedderburn: Like, just stuck, right?
00:42:38 Kamil Salakhiev: Yeah, what would be really helpful is, like, what kind of assumptions we can make. Like, can we make an assumption that we have a node in the network that, is powerful enough, every slot, to produce this, for example, global proof?
00:42:51 Kamil Salakhiev: For every committee, so that proposer doesn't have to perform this work or not. Like, other kinds for some, just like, what would be number of the validators, whether consolidation is going well or not, or whether, like, maybe we should be pessimistic and number of validators actually increases.
00:43:10 Kamil Salakhiev: Yeah, this kind of thing also helps.
00:43:15 Kevaundray Wedderburn: Right, yeah, I'd say probably assumptions are a part of the methodology, and it changes depending on the question, but I'm mostly interested in, like, what is the methodology, like.
00:43:27 Kevaundray Wedderburn: Is it simulations that we do, or massive dev nets with,
```

### 00:45:00-00:52:59 global aggregate producers; P2P DoS limits

```text
00:45:00 Justin Traglia: Barnabas?
00:45:06 Barnabas: it might be a bit outside of the box, but currently we have something like ZK EVM Proving, where we would have…
00:45:14 Barnabas: some mechanism to gossip the aggregates, insert the ZKV improves, and…
00:45:20 Barnabas: People would just be able to verify it, so we only gossip the final aggregate.
00:45:26 Barnabas: And where we get it is,
00:45:30 Barnabas: Yeah, it's… it's up to the… up to the people to produce it and gossip it.
00:45:36 Kamil Salakhiev: Yeah, then we have to figure out how to protect from, like, too many of such aggregates in the network.
00:45:43 Kamil Salakhiev: Yeah, we kind of discussed this kind of idea, like, for having global proofs, but then…
00:45:48 Kamil Salakhiev: Yeah, yeah, it would be great to… Somehow restrict the…
00:45:52 Kamil Salakhiev: Eligible producers of these proofs in every slot, not to have too many of them.
00:46:00 Barnabas: Also, is… is this, like, a very specialized,
00:46:04 Barnabas: Hardware that is required for making these proofs fast.
00:46:10 Barnabas: Or is it, like, SHA? Like, could we have, like, an ASIC machine just do this under, like, a second?
00:46:16 Kamil Salakhiev: Yes, if we have GPU or ASIC, it could be done under a second easily.
00:46:21 Potuz: No need to do that much. I mean, just already, like, moving to ARM processors is already good enough.
00:46:30 Barnabas: Right, but, like, if… if we just have… one or two…
00:46:34 Barnabas: Nodes on the network that would cost it the best aggregate.
00:46:38 Barnabas: Then, like, we don't need everyone to solve this problem, we just need…
00:46:42 Potuz: prominent.
00:46:43 Barnabas: It's almost as long as probably.
00:46:44 Potuz: It is true that if we had a market, or to say, people are advocating to have this as an on-chain duty, and that would definitely solve it. The problem is that we cannot rely on aggregators being centralized.
00:46:57 Potuz: Like, aggregators are the ones that are going to gatekeep finality.
00:47:05 Mikhail Kalinin: We actually have a cap on a number of validators that actually proposer could do this aggregate, like, and does not depend on, you know, aggregators, but that's the other compromise.
00:47:20 Barnabas: Maybe you could just subscribe for this duty, and then you get assigned
00:47:25 Barnabas: And you get penalized if you don't… If you don't provide it.
00:47:28 Barnabas: And you get rewarded if you do.
00:47:38 Mikhail Kalinin: How will… how will it differ from the honest aggregation?
00:47:44 Barnabas: That we would have the aggregates under a second, and we only pay
00:47:48 Barnabas: If it's under the second, or under 500 milliseconds, or whatever we… Deem to be essential.
00:47:55 Mikhail Kalinin: Oh, so you mean to introduce a special role into the protocol, and somebody will just register it as an aggregator? Oh, I see.
00:48:05 Barnabas: Yeah, exactly.
00:48:08 Potuz: Yeah, so as long as… so it is true that if we have, this,
00:48:14 Potuz: This role of producing just the final aggregate.
00:48:19 Potuz: then as long as we have enough of these people, of validators that are registered there, that can produce good aggregates, then we're good. It doesn't need to be so decentralized as the attester said, perhaps, but it does need to be decentralized, and how are we going to guarantee this?
00:48:36 Barnabas: Don't we need just one honest one.
00:48:40 Potuz: No, because you cannot allow anyone to submit this thing on the P2P stack, right? We… I mean, each one of these things is large. We don't want to have very many of them. We want to, like, at most have, say, 4 per slot, then one of those 4 needs to be honest.
00:48:58 Potuz: And then we will just, like, randomly pick from the validators that, register to have this duty. So…
00:49:07 Potuz: Yeah, so this needs to be… we need to have enough of them, to be honest.
00:49:12 Potuz: So that at least every slot, we hope to get one honest one.
00:49:18 Barnabas: I mean, could we not just gossip honest ones?
00:49:22 Barnabas: and drop… anonymous ones?
00:49:27 Barnabas: And then we would basically stop the spam. Like, if you get a…
00:49:32 Barnabas: A dishonest one, just drop it.
00:49:36 Barnabas: And only the honest ones will go around.
00:49:51 Potuz: So, to what Francesco's saying, to make it permissionless and have this rule, but there are attacks even on that, right? Because, like, you can just start sending each time something a little bit better.
00:50:05 Potuz: And then every Validator is going to be broadcasting all of them.
00:50:08 Kamil Salakhiev: Oh, no, you cannot just send every time a little bit better, because if you…
00:50:14 Kamil Salakhiev: In Linux homerset, you can sign only one message per slot, right? So that's…
00:50:18 Potuz: No, but I just simply attack the whole thing. I registered, like, a hundred of them.
00:50:22 Kamil Salakhiev: Oh, yeah, if it's permissionless, yeah, yeah.
00:50:27 Kamil Salakhiev: I think last time we had this converse… well, similar conversation in PQ Networking group.
00:50:33 Kamil Salakhiev: Yeah, people like the idea to only allow subnet aggregators to also produce this, like.
00:50:41 Kamil Salakhiev: Proof of the NR SLOAD.
00:50:43 Kamil Salakhiev: For all committees.
00:50:47 Kamil Salakhiev: I don't know, like, what people think about this.
00:50:52 Barnabas: I mean, we can also just… slash… like… Dishonest aggregators, no?
00:50:59 Barnabas: Or penalize them very heavily, where it doesn't make sense to submit.
00:51:03 Barnabas: Dishonest, spam?
00:51:18 Barnabas: Like, let's say that every single Validator can submit at most one of these aggregates.
00:51:25 Barnabas: If you subscribe for this topic.
00:51:27 Barnabas: And if you… if you provide the bad one, then that's a slashable offense.
00:51:32 Barnabas: Which will burn, like, 5 ETH or whatever.
00:51:35 Potuz: I think the problem of moving into a centralized aggregator is not only on finality, but now it starts affecting fork choice and the head choice, and this becomes more dangerous.
00:51:48 Potuz: Because if we manage to have the aggregates actually being broadcasted on the slots, then Valderst can see them, and it doesn't matter if you don't include them. But now, if we are going not to have these aggregates on the P2P stack, and we're going to rely on someone providing this large proof.
00:52:06 Potuz: So the Validators see that, then now that guy decides also on head, and not only on… on… on finality. It's… it makes me very uneasy.
00:52:31 Kamil Salakhiev: I mean, if 2 to 1 aggregation is cheap, maybe…
00:52:35 Kamil Salakhiev: If we have some global topic and someone sends this global proof.
00:52:39 Kamil Salakhiev: Then anyone can also combine with…
00:52:43 Kamil Salakhiev: Some of their proofs that they have now, like…
00:52:46 Kamil Salakhiev: And then, create even better aggregate.
00:52:49 Kamil Salakhiev: I don't know, like, if it's… If it helps, somehow.
00:52:59 Kamil Salakhiev: Thanks for sharing.
```

### 00:54:47-00:56:36 first-level aggregate 200 KB, recursed 300 KB

```text
00:54:47 Mikhail Kalinin: By the way, I also noticed that the,
00:54:51 Mikhail Kalinin: Proof, not, not the product of recursion, but, the, the, like, first level aggregate It's, like, two…
00:55:00 Mikhail Kalinin: to 110 kilobytes, is that correct? I mean, like, I noticed that, yeah, I checked this.
00:55:06 Tom Wambsgans: Good.
00:55:06 Mikhail Kalinin: locally.
00:55:08 Tom Wambsgans: When you aggregate, you have… you can choose the rate, the rate of the linear code, Reed-Solomon code, and the smaller the rate is, the smaller the proof is. And a smaller proof is slower to produce, to prove.
00:55:26 Tom Wambsgans: But it will be easier to aggregate, and so the idea is that to use rate 1 over 4 in the first, like, in the subnet where you aggregate XMSS, so that it's… the proof is smaller and easier to aggregate for 16 to 1 in the second step.
00:55:45 Tom Wambsgans: In the second step, we use rate 1 over 2, where it's faster to prove.
00:55:53 Mikhail Kalinin: Okay, I see, thank you. So, just to add, the numbers, I was… I've got, like, recently, that I raised a bit early in this… yeah, I was using 210 kilobytes per aggregate, so it's not, like, 300 kilobytes.
00:56:11 Tom Wambsgans: it's 200 in, like, for the… the proof in the subnets is, for XMSS is 200 kilobytes, and then when you do the 16 to 1, you get 300 kilobytes, because.
00:56:24 Mikhail Kalinin: Yeah, yeah, yeah, correct, yeah, right. So I was using, like, I was… I was focused on these subnet aggregates, you know, to make them, happen before 12 seconds into a slot, so yeah, I was… I was using to… to…
00:56:36 Mikhail Kalinin: 110 kilobytes.
```

### 00:59:07-01:02:41 aggregate propagation as the bottleneck; DC difference

```text
00:59:07 Mikhail Kalinin: Yeah, and I agree in general with Potuz, so that's, we should focus on
00:59:16 Mikhail Kalinin: on this aggregate, inclusion, like, aggregate propagation in the first place, and if we… if we cannot solve these,
00:59:25 Mikhail Kalinin: Then, we're kind of, like, stuck, in… with… stuck with PQ Gasper.
00:59:37 Justin Traglia: Stuck us, and we can't move forward with it, and we have to do PQTC instead, right?
00:59:42 Potuz: Well, can someone explain me how PQDC solves this problem? I don't… I don't see a solution. I mean, I understand that it might be more streamlined, but this… the problem is, it's just a very basic problem. We need to, like, have this many attestation, this many aggregates being broadcast at this particular speed if we want to keep finality.
01:00:02 Mikhail Kalinin: Wait, so, but, it's… for finality, it's, it's, it's probably different anyway, but, it's not like…
01:00:12 Mikhail Kalinin: In prints something that's principally different, from what we have in PQ Gasper. The main difference is basically that we have, like, head votes.
01:00:21 Mikhail Kalinin: Like, from a small committee that, can be propagated in time, yeah, and…
01:00:29 Mikhail Kalinin: That's… that's what on the critical path. But here we have, like, all attestations for one slot on the.
01:00:35 Potuz: I understand, but they are not… no longer in the critical path, right? If we forget about inclusion, then they are only in the critical path for fork choice?
01:00:44 Mikhail Kalinin: This is what I'm saying.
01:00:45 Potuz: Yeah.
01:00:45 Mikhail Kalinin: Yes, and, and comparing to, to 500 votes in the decoupled Consensus.
01:00:53 Mikhail Kalinin: I think that's a big difference here.
01:00:55 Mikhail Kalinin: for the fork choice, not for the finality. Even though, like, I believe that on the P2P layer, in the decoupled Consensus, we can have some improvements that we are not allowed to have in, you know, in PQ Gasper.
01:01:10 Mikhail Kalinin: But I don't think it matters, I mean, like, I don't think it's quite important to discuss it right now.
01:01:30 Kevaundray Wedderburn: So I guess moving forward, this means that this is purely a networking, like, question, right? I don't think we're gonna modify the slot schedule. Oh, I mean, you can't, because…
01:01:42 Kevaundray Wedderburn: The votes aren't being propagated on-chain.
01:01:46 Kevaundray Wedderburn: Is that a good way to frame it, Potuz and Mikhail?
01:01:50 Potuz: Well, we can change the slot schedule if we go with the couple Consensus, so it's… that's why then…
01:01:58 Kevaundray Wedderburn: But the votes aren't going on chain, so what does that actually help you with?
01:02:06 Mikhail Kalinin: So, what… what's with decoupled Consensus is that,
01:02:11 Mikhail Kalinin: The committee that broadcasts, head votes is small, it's just, like, 500 validators, something around that.
01:02:22 Mikhail Kalinin: So, we don't need aggregation, we don't need, like,
01:02:26 Mikhail Kalinin: Huge bandwidth to basically propagate these votes, in time.
01:02:32 Mikhail Kalinin: Yeah, so that's the main difference here. And the other attestations, they, they can get… we can have a, like.
01:02:41 Mikhail Kalinin: More time to actually do… propagate their attestations and do aggregation, all these kind of things, independently from the headboats.
```

### 01:04:04-01:08:33 best aggregate per subnet; Kamil sims (announce and pull)

```text
01:04:04 Kevaundray Wedderburn: I was gonna say, I think it would be good to solve this, question that Potuz and Mikhail are bringing up.
01:04:11 Kevaundray Wedderburn: Because it seemed…
01:04:13 Kevaundray Wedderburn: Yeah, just see… I mean, maybe I don't understand it, but it does seem like it does carry over to PQDC.
01:04:22 Justin Traglia: Yeah.
01:04:23 Potuz: PQ-deceive certainly would make this better, probably much better, but it's clear that this is also going to be something to be solved there, too. So I think we need to… an abstract way of
01:04:34 Potuz: at least solving the following problem, which is we want to guarantee that validators will see on time the best aggregates. On DC, probably, this is not even a problem, because this is completely outside of the…
01:04:48 Potuz: of the… of the hot pad. So it is true that, for validators, it's not so urgent to see these attestations.
01:05:00 Mikhail Kalinin: Yeah, I think it's a good exercise to try to solve this problem for PQ with the constraints that PQ Gasper has anyway, so try to think into this on the P2P layer.
01:05:14 Potuz: But now that we identified that this is the bottleneck, can we just not think of ways of propagating to make sure that
01:05:23 Potuz: We… we may not see all aggregates by, say, 2nd 12th, but at least we want to see the best aggregate per subnet.
01:05:49 Justin Traglia: I mean, yeah, that would be great. I think there's complications on how to define best and how to…
01:05:56 Justin Traglia: Include other attestations, like we were saying earlier, though, right?
01:06:09 Potuz: So, are the numbers right, that if we had a single aggregator per subnet.
01:06:15 Potuz: And that single aggregate is being broadcasted around would be… would be… would be… be good?
01:06:21 Potuz: Would the current bandwidth be enough?
01:06:31 Kamil Salakhiev: In my simulations with 13K nodes, it was good.
01:06:35 Kamil Salakhiev: I even had, like, 4 aggregates.
01:06:39 Kamil Salakhiev: And it was okay.
01:06:43 Kamil Salakhiev: But it would be good to kind of define that, okay, everyone is fine with this rule that we'll only propagate the best aggregate per subnet.
01:06:53 Kamil Salakhiev: And, I think in my simulations, I was very pessimistic, I was just doing announce and pull.
01:06:59 Kamil Salakhiev: Actually, we can go…
01:07:01 Kamil Salakhiev: And, you optimize it, so… yeah, we perform all this chunking and all these large message broadcast optimizations.
01:07:08 Kamil Salakhiev: then it could take less than 2 seconds easily, I think.
01:07:30 Kevaundray Wedderburn: Yeah, so I guess on moving forward, at least, zooming out, for me, it'd be good to figure out what is the best PQ Gasper
01:07:40 Kevaundray Wedderburn: Sort of architecture we can do.
01:07:43 Kevaundray Wedderburn: The more I look at it, the more it's starting to look a tiny bit like…
01:07:48 Kevaundray Wedderburn: PQDC, like, with this pipelining or delayed inclusion, it seems like
01:07:54 Kevaundray Wedderburn: PQDC might be the better architecture?
01:07:58 Kevaundray Wedderburn: To fit this in,
01:08:09 Kamil Salakhiev: My main concern is only this 5-second aggregation.
01:08:13 Kamil Salakhiev: EF weekend.
01:08:15 Potuz: These 5 seconds is not an issue if we are delaying the inclusion.
01:08:20 Kamil Salakhiev: Oh, yeah, if we can do this, it's cool. Also, if we can just, yeah, assume that someone produces the full aggregate.
01:08:28 Kamil Salakhiev: And, yeah, we define the rules for propagating that also.
01:08:33 Kamil Salakhiev: Would solve that problem.
```

### 01:10:22-01:11:50 Potuz: 'purely P2P'; Kamil: never mainnet scale

```text
01:10:22 Potuz: Can I suggest something that Mark, I guess, is already hinting? This seems to be a problem that we're not going to be able to solve in this call, and we want to find out, and now we're at a stage in which
01:10:34 Potuz: It is purely P2P and no longer, no longer an issue with this, with LeanVM.
01:10:38 Potuz: Can we agree on delayed inclusion?
01:10:41 Potuz: and then try to finalize the spec, either today, tomorrow, so that we can actually code and see if this problem is… I mean, try to actually launch a devnet. If we see it as a blocker immediately, we can just…
01:10:55 Potuz: bite the bullet, and then assume that we're gonna have a much larger pork, and go with the sea.
01:11:00 Potuz: But without benching, we're not gonna know.
01:11:04 Justin Traglia: Yeah, I'm fine with that, and…
01:11:06 ethDreamer (Mark): I was pretty sure that was the entire point. I feel like this, like…
01:11:10 ethDreamer (Mark): Cause this is the one thing that…
01:11:13 ethDreamer (Mark): you know, for all the talk about AI acceleration, this is the one thing that we can do cheaply that we couldn't have done earlier. Like, we could just…
01:11:20 ethDreamer (Mark): Code it up.
01:11:21 ethDreamer (Mark): Try it, and if it turns out that aggregation times make it untenable, then
01:11:26 ethDreamer (Mark): We go all in on DC.
01:11:29 Kamil Salakhiev: But we'll never be able to actually try it at the same scale as mainnet.
01:11:33 Kamil Salakhiev: That's the problem.
01:11:35 Kamil Salakhiev: Stressful.
01:11:36 Barnabas: Yeah, but that's the P2P side, right? We want to make sure that the CPU… yeah, but we want to make sure that the CPU is also not a bottleneck.
01:11:44 Kamil Salakhiev: Of course.
01:11:44 Barnabas: Of course, that should be the number one point. If the CPU is already then…
01:11:50 Barnabas: I don't really care about the P2P side.
```

### 01:12:43-01:31:55 devnets vs simulations; Potuz on Waggle / minimal fork; Kamil on 8411-style tech debt; action items

```text
01:12:43 Kevaundray Wedderburn: Yeah, I mean, I think this sounds good. I would also ask the question I asked at the beginning if, like, maybe networking folks can figure out how do we make a decision on these things, because 100 node devnets may not actually give us any useful information
01:13:02 Kevaundray Wedderburn: Testing the CPU is, like, something we don't need a devnet for it.
01:13:07 Kamil Salakhiev: Well, previously, I managed to have, like, 13K,
01:13:12 Kamil Salakhiev: node simulation, but it was, like, very tight. I had to simplify some assumption. So, yeah, if we, like…
01:13:19 Kamil Salakhiev: Yeah, I was able to do that, like, with 5…
01:13:23 Kamil Salakhiev: 100GB machine. Yeah, if we have, like, 1TB RAM machine, I'm not sure if such machines even exist. Yeah, it should be feasible to just…
01:13:32 Kamil Salakhiev: Yeah.
01:13:35 Kamil Salakhiev: Have, like, the full maintenance simulation, like, very close to the real scale.
01:13:41 Csaba: So yeah, I was joining a bit late, I couldn't join earlier.
01:13:45 Csaba: But… I also feel that… Testnet is not the… the way to…
01:13:53 Csaba: I'm not sure I fully understand what we are trying to solve, but testnets are typically just not the right way to understand whether
01:14:03 Csaba: It will work simply because our testnets are just not representative of the mainnet anyway.
01:14:09 Csaba: So I would… I would be more for… for measuring whatever needs to be measured for…
01:14:14 Potuz: Why do you say so for testnets? I mean, we had had testnets that were geographically, like, separated and… and with a very large number of nodes, of physical nodes.
01:14:25 Csaba: Yeah, you still don't have the home nodes, you don't have the same data center distribution, you don't have the same bottlenecks. It is telling for some things, but…
01:14:38 Csaba: I think First, we should have the… the cheapest options
01:14:45 Csaba: Done, and in parallel, we can be able to test that as well. But none of them in itself is enough.
01:14:52 Csaba: Igli.
01:14:53 Kamil Salakhiev: I mean, we will never get enough, I mean, we can, yeah, get closer and closer. I think, what we have now, like, we have these…
01:15:03 Kamil Salakhiev: distribution of validators per physical node. Based on that, we can already judge, like, about some performance. So, like, if we have, like, some node with a lot of validators, we can assume it has at least gigabit
01:15:14 Kamil Salakhiev: Bandwidth, then we have the, like, geographical distribution, Yeah, you can do that.
01:15:20 Csaba: As much as you want, but you get, you approximate based on the surface parameters, and then you get
01:15:27 Csaba: to check one point, and then you… you don't really explore how resilient is the system. So, in general, I just don't think it's the… it's the…
01:15:37 Kamil Salakhiev: Yeah, we can also play with resilience, like, we can introduce some chore into the network and so on, and then if we have, like.
01:15:45 Kamil Salakhiev: If we apply all the pessimistic assumptions.
01:15:49 Kamil Salakhiev: well, reasonably pessimistic assumptions, and still the simulation holds, like, we can actually, for example, aggregate everything in 9 seconds, I think it's…
01:15:58 Kamil Salakhiev: pretty good data point that, yeah, some assumptions about, for example, PQ Gasper are actually feasible.
01:16:06 Csaba: Yeah, I'm not against having data points from testnets, I'm just against believing that those are solving all our problems, and we don't have to figure out many things in simulation. But as I said, I was joining late, so I don't want to…
01:16:22 Csaba: Maybe I understand long what was the discussion?
01:16:26 Kevaundray Wedderburn: I mean, it'd just be good if we could just have some agreement on how we solve networking questions. Like, if it's not simulations, and we need devnets, if we need both of them in parallel, if we need, like.
01:16:38 Kevaundray Wedderburn: a particular size devnets, I don't think it really…
01:16:42 Kevaundray Wedderburn: matters, right? Like, what it is, it's just that we just need to come to some agreement on how do we answer, networking-related questions.
01:16:51 Csaba: Okay, so if you exclude simulations, then you would then dev nets, and then you spend lots of money. And then, as Jian was saying, you can't try to do short-lived things to…
01:17:04 Csaba: to reduce spending. Then that's it.
01:17:09 Kevaundray Wedderburn: I mean, it's not really about spending, it's more about what gives us the most confidence that when we deploy this thing into mainnet, it's, like, the thing that we tested is as close as possible.
01:17:21 Kevaundray Wedderburn: to, to, towards the mainnet,
01:17:24 Csaba: Yeah, it's typically the combination of the two. So you have simulation in which you do parameter space exploration, and you make sure that you are levels too many things, and then you do testnets in which, even smaller scale, when you are
01:17:38 Csaba: verifying a few things. You are not verifying the scaling properties in testnet, it's just not needed. The scaling properties is the one thing that we know quite well from simulations. It's the, the implementation effects, it's the,
01:17:55 Csaba: implement… how implementation plays with real network, all these kinds of things that you… that you test on… on testnets. The scaling itself is… is quite…
01:18:07 Csaba: mathematically describable and quite well exploitable in simulation. You will not see sane things happening there.
01:18:16 Csaba: Except if your design is very strange. So, that's why I'm saying scaling is not the thing that you want to explore in the testnet, and that's why we don't have to do the 10,000 node testnet, because,
01:18:29 Csaba: It, it will just not…
01:18:31 Csaba: tell you much more. It will tell you that, yeah, scaling from 1000 to 2000 was adding 100 millisecond delay, and then scaling from 2000 to 4000 will do the same, and then from 4 to 8 will do the same. So it will be plus 300 milliseconds delay. That's what it will tell you.
01:18:51 Csaba: And you spend a bunch on simulating up to 12,000, and then you assume that your network will be like that. But the network is changing as well. Today we have 12,000 nodes, but tomorrow…
01:19:04 Csaba: Who knows? So if our design is just valid, if it's running on 12,000 nodes, we are already in a bit of a shaky situation. We should understand the scaling behavior anyway.
01:19:20 Justin Traglia: Potuz?
01:19:24 Potuz: It'd be nice to have the P2P crowd, like, trying to… to come up with a way of transporting that is just specially catered for aggregates and nothing else.
01:19:34 Potuz: So, perhaps now this is a good time to, like, add this… this… people are thinking of Waggle, or whatever it is, or probably racial coding, whatever changes might be needed that are catered for aggregates that could be good.
01:19:48 Potuz: I would want to have the fork as minimal as possible, so if we could avoid any of these changes, that would be great.
01:19:55 Potuz: And if we start piling too many changes, then I think DC would be already a better option.
01:20:03 Potuz: So… so we want to ask… to answer this question, I mean, do we… how many changes do we actually need, until we, like, say it's already good enough to move to DC because the fork is already ugly and large?
01:20:16 Csaba: Maybe, like… Yeah, I'm sorry.
01:20:19 Kamil Salakhiev: Yeah, sorry, I'm saying that, yeah, that's also, like, a question. Yeah, we can't do, for example, everything with gossipsub, but we, for example.
01:20:28 Kamil Salakhiev: we'll be interchanging some topic, I don't know, like, we have this 8411, we can introduce 8411 style propagation for blocks, for proofs.
01:20:37 Kamil Salakhiev: And we know already that we're introducing technical debt by doing that, because this is not the most… well, this is not the best way to large message dissemination.
01:20:46 Kamil Salakhiev: Are we okay with that, or not? Because if we're not okay with that…
01:20:50 Potuz: But it's not.
01:20:51 Kamil Salakhiev: Yeah.
01:20:51 Potuz: the payload is not an issue as of now. Like, we're… it seems that we're only worried about aggregates.
01:20:57 Potuz: And if the payload becomes an issue, then we can talk about 8411. But it seems that aggregates are the problem that we need to solve, that we have now.
01:21:08 Potuz: So…
01:21:09 Potuz: I would just concentrate on trying to solve for aggregates and nothing else. Like, trying to keep the changes as minimum as possible.
01:21:17 Csaba: So, on the…
01:21:18 Mikhail Kalinin: boom.
01:21:19 Mikhail Kalinin: whichever.
01:21:21 Csaba: Yeah, totally contradicting. So, what we have today, the way things were approached, is trying to map everything on gossip-sub, whatever pattern we had in the network, and that
01:21:33 Csaba: has its limits, we can work on that, and that's the… I don't know if you are speaking of that as minimal change, because the other one is that we are not trying to map an ongoing zip sub, and then there is this aggregation service.
01:21:47 Csaba: Which we have here, and we have also in the 8 to 88 man pool, and there are a few people working on that kind of aggregation, and a few people working on aggregation for the attestation aggregation. The two are quite slated.
01:22:02 Csaba: and definitely we are working on these aggregation services, but what I don't understand when you are speaking of minimal change, are you speaking of
01:22:12 Csaba: Still having gossip subtopics, or not? Because the two are…
01:22:14 Potuz: So the minimal change would be, can we make it
01:22:18 Potuz: without changing anything, with gossipstop. More invasive change would be, do we use… do we use a different system? Do we go with Waggle? Do we go with whatever else you guys are planning?
01:22:31 Potuz: And it's… fine if…
01:22:33 Potuz: if… if we need to use those systems, if we're forced to use in those systems, I think we… well, we don't have an option. But the thing is that testing P2P… actual P2P changes is much harder than not having to test them and knowing
01:22:48 Potuz: what we already have with gossip-sub. So I would try to avoid them if we can, and if we cannot avoid them, then make sure that, okay, so this is the best system that we have for this, and we're gonna move with this.
01:22:59 Potuz: And as long as we start piling too many of these changes, then I think we all are going to agree we just go with DC instead.
01:23:07 Csaba: Okay, so… yeah, I would not try to explore these in a testbed, like, jump on that tomorrow, because that's just… not…
01:23:18 Csaba: good use of resources, I think. We can definitely
01:23:21 Csaba: work on these, like, for the week, and then we can discuss again.
01:23:28 Csaba: It's just… it just needs a little bit of time that we… we map out these… these options from…
01:23:35 Csaba: changing Validator to… To changing more, and kind of what we gain with one or the other.
01:23:45 Justin Traglia: Mikhail?
01:23:47 Mikhail Kalinin: Yeah, I was going to make, like, a point about… testnets, devnets, and simulations.
01:23:54 Mikhail Kalinin: And this is related to the CL and EL parts as well. So suppose we are finding, like, a quite optimal way, how to actually do the topology of aggregation that gives us some optimal parameters. That's pretty much doable in this simulation, so we just can run them, compare, and
01:24:13 Mikhail Kalinin: Yeah, pick the best solution that we see from the simulation.
01:24:19 Mikhail Kalinin: But then when it comes to reality to the real network, we should also consider, like, the EL bandwidth consumption, the EL CPU load, and all these kind of things. And in order to make this simulation quite aware of everything.
01:24:37 Mikhail Kalinin: it's gonna, like… as for me, it's gonna be quite a complicated simulation that it would be even difficult to actually rely on the results that we get from it. And this is where I think that, after all the work we did with the simulations and finding the solutions, I think it's very much important to have,
01:24:56 Mikhail Kalinin: large dev net. In this, in this particular case, it's going to be a large dev net, from where we will… we'll see the, and try to actually produce big payloads,
01:25:07 Mikhail Kalinin: try to, actually have, like, you know, some load on the EL part, as well. And, when we're speaking about post-quantum stuff, we should also consider post-quantum signatures on the EL side, how the mempool will work, and all these kind of things. I just don't… I just don't know how to make it…
01:25:27 Mikhail Kalinin: You know, without a devnet, and have some reliable results.
01:25:34 Mikhail Kalinin: That, will tell us, basically, will suggest us that, is it a go or no go?
01:25:46 Justin Traglia: Yeah, I totally agree. I don't see how we can do this without devnet testnets.
01:25:54 Kamil Salakhiev: You know, it feels to me like we have a lot of data about the…
01:25:58 Kamil Salakhiev: Past, or the history of the network, which we can just, yeah, take and… then…
01:26:06 Kamil Salakhiev: Yeah, process that and see how bandwidth would look like if, for example, signatures on EL would be post-quantum.
01:26:14 Kamil Salakhiev: And then, yeah, this already gives us some estimate, and then just, yeah, take some…
01:26:20 Kamil Salakhiev: Critical data points, like, for example, when we have huge congestion on the network, like, with many transactions, and then consider that as a pessimistic case.
01:26:28 Kamil Salakhiev: And then take average case, and take happy case, and…
01:26:34 Kamil Salakhiev: Yeah, and then we can apply this to simulation.
01:26:38 Kamil Salakhiev: Copes.
01:26:39 Justin Traglia: Probably.
01:26:40 Csaba: Yeah, so from my point, I think it's good to go with a devnet, or a testnet, or anyway, some little implementation. We just don't need the large scale.
01:26:52 Csaba: Which, which simplifies things. And it's good because it just explores
01:26:58 Csaba: different bottlenecks and different, constraints. What you typically don't have in the devnet testnet is… is… is…
01:27:07 Csaba: It's not realistic in many sense, of the real networking conditions, and the networking conditions when things go bad.
01:27:16 Csaba: Or at least you have difficulties exploring those.
01:27:19 Csaba: But what you do have is… is all the realism of… of this cross-traffic and, and interaction between EL and… and that is being in implementation, and it also allows different people to work on different parts, which is, which is very good. So…
01:27:35 Csaba: I would definitely not disclit the simulations, we should do the simulations, we should do the… the devnets?
01:27:43 Csaba: not focus on running something with 10,000 nodes, because I don't think that would add value, but somehow, well, we already have the effects of
01:27:53 Csaba: Which is not a small network, so the neighborhoods are… Are not distorting.
01:28:00 Csaba: And… And then… go with that.
01:28:05 Kamil Salakhiev: then at the end of the day, we'll be given a question like, can the real network actually
01:28:11 Kamil Salakhiev: Perform this whole pipeline on time.
01:28:16 Kamil Salakhiev: We would be able to answer that.
01:28:19 Kamil Salakhiev: If we just do, like… smaller scale simulations.
01:28:25 Csaba: I think…
01:28:26 Kevaundray Wedderburn: Seems like we keep, like, shedding over this point. I wrote down some…
01:28:31 Kevaundray Wedderburn: bullet points on, sort of, what needs to be done, so he can probably, do this async.
01:28:38 Kevaundray Wedderburn: Yeah, I mean, yeah, correct me if I'm wrong, but the first thing is to finish the specs with this delayed aggregator inclusion, which I think Justin Traglia's probably gonna be doing, and then once that's done, clients will vibe code an implementation.
01:28:52 Kevaundray Wedderburn: And, I've written run these on large dev nets, but it seems like we're disagreeing on that. So maybe we just say client will bypcode an implementation that matches the spec.
01:29:03 Kevaundray Wedderburn: And then networking, I guess Caba or Kamil will run simulations to get more confidence. And then something that I think is still important is that
01:29:14 Kevaundray Wedderburn: Can Caba or you, Kamil, write down this methodology, like, with the rationale for why large dev nets don't make sense, why simulations cover our bases, etc?
01:29:27 Kevaundray Wedderburn: So those are the four points that I think That makes sense.
01:29:33 Kevaundray Wedderburn: Csaba, are you happy taking this methodology apart?
01:29:39 Csaba: Yeah, I think I've wrote it down a few times already, so I can… I can defeat its eye, we can do it together with Kamil as well, but I can… I can lead on that.
01:29:49 Kevaundray Wedderburn: Okay, great.
01:29:50 Csaba: Anyway, we can, we can solve it between two of us.
01:29:54 Kevaundray Wedderburn: Yeah, if we have a document, it's just easier to reference back for when these arguments come up as to how do we decide networking questions.
01:30:01 Kevaundray Wedderburn: Kamil was you gonna run the simulations on this?
01:30:06 Kamil Salakhiev: Oh, I do run these simulations every day, yeah.
01:30:11 Kamil Salakhiev: I mean, I keep doing this. I mean, what specific… if you won't have, like, specific requests for something, yeah. One thing I still didn't check is, like, once… yeah, I'm… like, when we do this,
01:30:25 Kamil Salakhiev: large message broadcast techniques for proofs, like how much gain we can get. Actually, this thing I didn't measure yet. So, yeah, that's something.
01:30:35 Kamil Salakhiev: I'm working on now.
01:30:37 Kevaundray Wedderburn: Yeah, maybe we can discuss async just what questions we're trying to solve with these simulations. I think it's kind of…
01:30:45 Kevaundray Wedderburn: Yeah.
01:30:49 Kevaundray Wedderburn: And I guess, yeah, Mark, you mentioned that you're okay with vibe coding an implementation based off of the specs. Potuz, you also seem to be happy to do this, so that we can run these on devnets.
01:31:02 ethDreamer (Mark): And also, isn't there, like, a whole bunch of,
01:31:06 ethDreamer (Mark): I don't know, we have, like, Xatu data, right? I mean, maybe collecting some of those metrics should be useful.
01:31:17 Kevaundray Wedderburn: I mean, yeah, no comment. I guess. If the networking document that shows the methodology says it makes sense, and we all agree, then yeah, it makes sense to me.
01:31:27 Kamil Salakhiev: Yeah, shadow data is helpful, you can just see, like.
01:31:31 Kamil Salakhiev: What bandwidth we see now, and then…
01:31:34 Kamil Salakhiev: Yeah, do some calculations, calculate, like, how bandwidth would look like with XMSS signatures.
01:31:40 Kamil Salakhiev: And then this already helps us answer the question about whether, for example, existing 7870
01:31:47 Kamil Salakhiev: Restrictions, like, if they're good enough, or we just need to, like, bump requirements.
01:31:55 Csaba: And it's also very easy to extract with Panda, so… I think it's… it's useful.
```

### 01:32:51-01:33:11 Potuz: broadcast algorithm a black box for CL

```text
01:32:51 Justin Traglia: Potuz?
01:32:53 Potuz: Yeah, so then… then I think we already are in good shape, because the P2P stuff, the aggregator… the aggregation broadcast algorithm is something that is a black box for us. Like, all of this… if the SDF is already there, the fork is all… the forks are already there, and we are already scheduling both forks.
01:33:11 Potuz: I think we can just then start coding now.
```

### 01:45:46-01:50:58 staggered aggregator send times

```text
01:45:46 Potuz: I think something we could explore is something along the lines of, say we have deterministically four aggregators, we order them, and we have them send in the aggregate at different times.
01:45:58 Potuz: And we make them all as late as possible.
01:46:02 Potuz: So that we expect them all to have all the attestations already, and then we make the later aggregators not send anything if their aggregates are not substantially better.
01:46:13 Potuz: So we make the honest aggregator behavior not to spandon the chain.
01:46:19 Justin Traglia: That's an interesting idea. Do you think 100 milliseconds between the aggregates would be enough?
01:46:25 Potuz: I, I, I…
01:46:27 Potuz: I don't know, the P2P crowd would have to tell me, but I would suspect not, because you want… you want the aggregators to see the previous aggregate.
01:46:39 Justin Traglia: Okay.
01:46:42 Justin Traglia: Maybe $2.50 with 4 aggregators would be the last second of… That, like, period.
01:46:53 Justin Traglia: Would that be sufficient, you think?
01:46:56 Justin Traglia: It… Kev, it is, but there's a…
01:47:00 Justin Traglia: An assumption that the later aggregators will not send.
01:47:04 Justin Traglia: their aggregates.
01:47:05 Justin Traglia: If they're not substantially better, like, 5%, or, like… 5% more steak or something.
01:47:11 Potuz: But it's also not the same, right? Because on the best aggregator method, you still get all of the bandwidth taken, right? I mean, every aggregator that sends later sends a better aggregate, and those things propagate. So you do get a lot of repeated things being propagated.
01:47:28 Justin Traglia: Yep.
01:47:29 Potuz: If the aggregators themselves, they self-censor, because they have seen a better aggregate.
01:47:34 Potuz: Then… then we avoid even sending those.
01:47:39 Kevaundray Wedderburn: I thought that's what we was, doing. So, like, if Justin sends me his aggregates, and his one's better than mine, I drop mine,
01:47:49 Kevaundray Wedderburn: And just use.
01:47:50 Justin Traglia: Yeah, you would've…
01:47:51 Justin Traglia: you would have already… like, if you're… if you're an aggregator as well, you would have already sent yours. Like, we would send them probably around the same time.
01:47:58 Kevaundray Wedderburn: Oh, it's… oh, okay.
01:47:59 Justin Traglia: The network would…
01:48:01 Justin Traglia: like, as a whole, drop the worst aggregate eventually. So it won't make its way to all notes, but it would make it to probably, like, a large percentage of them, or…
01:48:11 Justin Traglia: 10% or something, I don't know.
01:48:13 Potuz: So, I think it's fine. So, we don't want to have, like, 250 milliseconds, probably, for this, because, because you need this aggregate to propagate across the whole chain, right?
01:48:24 Potuz: To get… I mean, it needs to go from one aggregator to another specific node. So, probably you want that number to be larger, say, like, 500 milliseconds, and it's fine if the last aggregator sends very late, because it's not so urgent that that aggregate gets on time.
01:48:44 Mikhail Kalinin: It's not that urgent if we had the first one before.
01:48:49 Potuz: Exactly. And so… so as long as the first few go and are surely reaching attesters on time, then we're fine. And also, keep in mind that these aggregates are important that they reach not at second 12th.
01:49:04 Potuz: So that's for the proposer. The proposer, in principle, could, for example, register to all subnets.
01:49:10 Potuz: So, it's not so important that these aggregates are ready at 2nd 12th, they need to be ready at 2nd 15.
01:49:17 Mikhail Kalinin: Is your node subscribed to all subnets?
01:49:21 Mikhail Kalinin: I mean, the home one.
01:49:24 Potuz: Who me? No.
01:49:27 Justin Traglia: Mine is. Mine's subscribed to all subnets and, data column, whatever subnets.
01:49:35 Mikhail Kalinin: I mean, like, if you're not subscribed to all subnets, in this case, you're… and you're not receiving aggregates, the risk that…
01:49:44 Mikhail Kalinin: Your proposal will… will be reworked out as higher,
01:49:50 Potuz: Yeah, but.
01:49:50 Mikhail Kalinin: Probably for a healthy network, it's not that bad, but yeah.
01:49:56 Potuz: I really think this is… this is just, like, minor… a minor thing, like, if we aren't having, like, the first 2 or 3 aggregates for sure reaching before 2nd 12th.
01:50:05 Potuz: plus all of the single attestations that this node already has seen, the proposer has seen. The proposer is not so important as the attester.
01:50:13 Justin Traglia: I thought the aggregate and proof topic was global.
01:50:16 Justin Traglia: Like, why does the subnets matter?
01:50:19 Potuz: I'm sorry?
01:50:21 Justin Traglia: RM.
01:50:22 Justin Traglia: Maybe I'm mistaken, I thought.
01:50:24 Potuz: Oh, because the proposer needs to choose his head. So for the proposer, it's important that the attestation's reach before 2nd 12th. But for everyone else, it's important that these attestations are reached before 2nd 15.
01:50:38 Potuz: So for everyone else, you have more broadcast time, but for the proposer, it's kind of critical that he knows the right head at second zero.
01:50:46 Potuz: Therefore, the proposer will use the single attestation that its node already has, plus whatever aggregates he's gotten at second zero.
01:50:58 Justin Traglia: Okay.
01:50:58 Mikhail Kalinin: So, yeah, if we rely on unsubscribe to all subnets, and it is not, so then we will have to reconsider the assumptions for GetProposerHead and all this kind of things, so I would, you know.
```

## Chat excerpts (chat.txt)

```text
00:18:18	Justin Traglia:	The reduction of MAX_COMMITTEES_PER_SLOT from 64 committees to 16 committees. This mirrors the earlier reduction of ATTESTATION_SUBNET_COUNT from 64 subnets to 16 subnets. So now there's one committee per subnet again. These changes increase the amount of data propagated on per subnet, but will result in fewer aggregations (300 KiB proofs) in the beacon_aggregate_and_proof topic which is a necessary tradeoff.
00:22:25	Justin Traglia:	To reduce traffic on the beacon_aggregate_and_proof topic, only the "best" aggregates are propagated. The best aggregate is defined as the aggregate which contains attestations with the most effective balance; an aggregate with an attestation from a single 65 ETH validator is better than an aggregate with attestations from two 32 ETH validators. Late aggregates are judged the same as today though, which may include some late attestations.
00:32:32	Justin Traglia:	I think we could/should increase bandwidth requirements btw
00:35:07	Francesco D'Amato:	One nice thing if we were to do DC is that we can quite freely remove the duplication factor by using pull only, because we don’t really care about a bit of extra latency at that point
00:38:05	Yann Vonlanthen:	@Potuz But with DC we can pipeline and do both aggregation and dissemination at the same time
00:38:40	Yann Vonlanthen:	Replying to "@Potuz But with DC w..." / + we get to disseminate votes from t=0s, instead of t=3s
00:39:58	Potuz:	Replying to "@Potuz But with DC w..." / Specially given that the propagation is the problem and if we want to keep the finality time then we need to propagate at the same average speed
00:41:02	Francesco D'Amato:	Replying to "how are people think..." / I mean no aggregation in the critical path of broadcast
00:41:48	Mikhail Kalinin:	Replying to "how are people think..." / this will make the bandwidth requirement higher, at least for 16 subnets
00:42:24	Mikhail Kalinin:	Replying to "how are people think..." / I am not sure if we want to get rid of subnets entirely
00:42:58	Francesco D'Amato:	Replying to "how are people think..." / Which is the number we’ve been throwing around for subnets
00:44:14	soispoke:	Répondre à "how are people thi..." / right to be more clear my q was: how are people thinking about not having any aggregation at all and making other tradeoffs (validator cap, increase hw/bandwidth requirements, longer slots)
00:44:14	Kamil Salakhiev:	can we have 2 best aggregates?)
00:45:43	Francesco D'Amato:	Replying to "how are people think..." / Without any aggregation at all, even if we had 64k validators we’d still have ~5 MB of votes per slot. It’s not completely infeasible but now it requires a fairly aggressive cap and very large beacon blocks
00:56:12	Potuz:	Can we agree that we will keep a delayed inclusion version and then we move to only solving the p2p propagation of aggregates and we remove the recursion from the equation?
01:01:19	Francesco D'Amato:	There’s a few things: / It doesn’t start at 3s, so you have 12/12 seconds instead of 9s / Aggregation (the computation) can be pipelined with broadcasting / Latency doesn’t matter so can completely remove duplication factor with no consequences
01:03:27	Francesco D'Amato:	Also assuming bandwidth isn’t the problem, can pipeline broadcasting of aggregates and broadcasting of new attestations as well
01:05:39	Mikhail Kalinin:	Replying to "What needs to be don..." / find a way to propagate ~30k attestations in 9 seconds
01:06:33	Mikhail Kalinin:	Replying to "What needs to be don..." / understand what bandwidth and computational requirement does it have
01:07:19	Luca | Vero:	DC has the advantage that we could keep current slot times while independently prolonging time to finality, therefore avoiding having to propagate 30k attestations in 9 seconds. / So I don’t think we necessarily have to solve the same problem in DC if we’re fine with prolonging time to finality.
01:08:34	Mikhail Kalinin:	Replying to "What needs to be don..." / confirm time required for signature aggregation, try to find the best topology, prove it with simulations and then potentially try on devnets. This could be a rough plan
01:12:01	Francesco D'Amato:	What is the largest devnet that’s been done?
01:12:14	Potuz:	We’ve ran 1000 nodes for RLNC
01:12:39	Csaba:	They are expensive, and not more telling then simulation
01:13:30	Francesco D'Amato:	Yeah what is the goal of the spec -> devnet -> testing work if what we want to test is p2p but we are not going to be doing a large devnet?
01:13:44	Potuz:	Lol yeah I think we need a large devnet
01:15:21	Justin Traglia:	I'd prefer to not depend on simulations, but rather with realish devnets/testnets.
01:15:22	Mikhail Kalinin:	when I am thinking about a devnet in this context, I have at least 1000 nodes in mind
01:15:33	Yann Vonlanthen:	Replying to "They are very expens..." / For networking they could be quite short lived though (1-2 hours per experiment), so perhaps it would be fine still?
01:15:54	Potuz:	Replying to "when I am thinking a..." / I remember Pari not being happy with the RLNC ones
01:17:14	Potuz:	Replying to "They are very expens..." / The RLNC ran only for a few hours, they are quite expensive, doable I assume by the EF 🙂
01:19:31	Kevaundray Wedderburn:	Could we codify this somewhere? And in terms of running these simulations and potentially devnets who would be doing it?
01:22:27	hangleang:	regarding the aggregation bandwidth, should we announce and pull, rather than push to gossipsub?
01:22:31	Kamil Salakhiev:	Replying to "Could we codify this..." / I do run these kind of simulations https://kamilsa.github.io/leansim/
01:24:02	Kamil Salakhiev:	I agree we should do everything with gossipsub if possible as long as everyone is happy that we know already this will be deprecated in one of the future forks
01:28:37	Barnabas:	we should do small devnet, controled environment, and validate if that even can handle it
01:28:55	Barnabas:	there is no point discussing this if we can’t even get it to work on a small controled devnet
01:33:40	Kamil Salakhiev:	going to p2p call now. Thanks everyone
01:39:05	Csaba:	I also have to jump to the p2p call, sorry
01:59:44	Kevaundray Wedderburn:	Just writing down the action items: / Finish the specs with delayed aggregator inclusion / Clients will vibe code an implementation / Networking will run simulations to get more confidence / Networking folks write down the methodology for answering networking questions with rationale, ie why do we not need large devnets, simulations etc
01:59:44	Francesco D'Amato:	Replying to "It’s probably good t..." / https://github.com/ethlabs-org/eth-consensus-lean/tree/main/specs/goldilocks/tex
```

## MACHINE SUMMARY (forkcast notes.json / tldr.json / key_decisions.json; machine-made, not verified, may overstate or misattribute)

- tldr.json highlights/pq_gasper_aggregation_bottleneck [01:48:24]: Best-aggregate propagation rule reverted; Potuz proposed staggered aggregator send times with self-censorship if not substantially better
- tldr.json highlights/pq_fork_transition [00:18:16]: MAX_COMMITTEES_PER_SLOT reduced 64→16 to match ATTESTATION_SUBNET_COUNT; max validators per committee to be 4×'d
- tldr.json highlights/networking_methodology [01:13:41]: Csaba/Kamil to write methodology doc: simulations for parameter-space exploration; small devnets for implementation realism; large-scale not needed
- tldr.json highlights/networking_methodology [01:30:06]: Kamil running daily simulations; next task: measure bandwidth gain from large-message broadcast optimizations for 200 KB subnet proofs
- tldr.json action_items [01:29:13]: Write networking methodology doc: rationale for simulation vs. devnet approach | Csaba + Kamil Salakhiev
- tldr.json decisions [01:45:41]: Best-aggregate propagation rule reverted from spec; to be reconsidered after delayed inclusion is implemented
- notes.json section "Attestation Committee Reduction and Aggregator Selection" [00:18:11]: Committees reduced from 64 to 16 (matching subnets); aggregators are now 4 per committee, selected by effective-balance-weighted RANDAO sampling.
    - MAX_COMMITTEES_PER_SLOT was reduced from 64 to 16, mirroring the earlier reduction of ATTESTATION_SUBNET_COUNT from 64 to 16, restoring a 1:1 committee-to-subnet mapping.
    - MAX_VALIDATORS_PER_COMMITTEE will be 4× its current value to accommodate potential growth toward 1 million validators; Justin Traglia to make this change.
    - Aggregator selection was changed from VRF self-selection to deterministic RANDAO-based sampling weighted by effective balance. Each committee now has exactly 4 assigned aggregators stored in a new `aggregation_committee_window` field in the beacon state, analogous to the proposer lookahead.
      - Prysm (Potuz) confirmed this is acceptable as long as a stable lookahead exists in the state.
    - Whether PQDC would also use 16 committees was raised; Mikhail said it is likely, as the constraint is PQ-related rather than consensus-algorithm-related.
- notes.json section "Best-Aggregate Propagation Rule" [00:22:00]: The "best aggregate" gossip rule was discussed but ultimately will be reverted; Potuz proposed staggered aggregator sending as an alternative.
    - Justin Traglia introduced a spec change where only the "best" aggregate per committee (highest total effective balance of included attestations) would be propagated on the `beacon_aggregate_and_proof` topic, reducing traffic to ~16 aggregates per slot.
    - Mikhail raised concerns: a malicious or early aggregate with slightly more than half the bits set could suppress all subsequent legitimate aggregates from the same subnet.
    - Potuz noted that this rule guarantees some attestations will be excluded from the next slot's block, forcing the next proposer to perform expensive recursion.
    - The group agreed the rule has censorship and robustness drawbacks; similar proposals have been discussed for years without adoption.
    - Potuz proposed an alternative: order the 4 aggregators deterministically, stagger their send times (e.g., 500 ms apart), and have later aggregators self-censor if their aggregate is not substantially better than what they have already seen.
      - This reduces bandwidth without network-level enforcement of "best."
    - Decision: Justin Traglia will revert the best-aggregate changes and fall back to the existing superset rule; the staggered-sending idea will be explored later.
- notes.json "Aggregation Performance Benchmarks" [00:27:04]: - Mikhail's napkin math: with 16 subnets and ~30,000 validators per slot, subnet-level aggregation alone takes ~5 seconds, leaving only ~4 seconds for attestation and aggregate propagation—tight for the current 9-second window.
- notes.json "Aggregation Performance Benchmarks" [00:27:04]: - 2 aggregators per subnet produce ~7 MB of aggregates plus ~2 MB of raw attestations; with gossipsub amplification factor ~8×, this implies >100 Mbit/s bandwidth.
- notes.json "Aggregation Performance Benchmarks" [00:27:04]: - Proof sizes: subnet-level aggregate proof is ~200–210 KB (rate 1/4 Reed-Solomon); after 16-to-1 recursion, the proof is ~300 KB (rate 1/2).
- notes.json "Delayed Attestation Inclusion" [00:34:44]: - Mikhail clarified that even with delayed inclusion, subnet-level XMSS aggregation (via LeanVM) is still on the hot path—it cannot be removed unless all aggregation is deferred.
- notes.json section "PQ Gasper vs. PQ Decoupled Consensus" [01:00:02]: The group will continue developing the PQ Gasper spec and prototype first; if aggregation propagation proves infeasible, the fallback is PQDC.
    - Potuz asked how PQDC concretely solves the aggregate propagation problem; Mikhail explained that in DC, the head-vote committee is only ~500 validators (no aggregation needed for fork choice), while heavier finality-vote aggregation happens off the critical path with more time.
      - Francesco listed DC advantages: votes start propagating from t=0 s instead of t=3 s; aggregation computation can be pipelined with broadcasting; latency is non-critical so the gossipsub duplication factor can be removed.
    - Potuz acknowledged DC would likely be better but argued the propagation problem partially carries over: the same average throughput of aggregates is needed to maintain a given finality time.
    - Justin Traglia took a temperature check on whether to focus on PQ Gasper or pivot immediately to PQDC.
      - Consensus: continue with PQ Gasper—solving its constraints is a useful exercise, and any solution transfers to PQDC. If too many P2P changes pile up, the group will pivot to DC.
    - Terence shared a [diff of DC on top of the PQ branch](https://github.com/ethereum/consensus-specs/compare/pq...pq-dc) with open questions on head-vote proof aggregation, finality-vote schemes, and builder payments.
    - Francesco shared the [Goldilocks LaTeX spec](https://github.com/ethlabs-org/eth-consensus-lean/blob/main/specs/goldilocks/tex/goldilocks-spec.tex) as final.
- notes.json section "Networking Methodology and Simulation vs. Devnet Debate" [01:12:01]: Csaba and Kamil will document a methodology combining simulations (for scaling) and smaller devnets (for implementation realism) to answer networking questions.
    - Kevaundray asked for a clear methodology for answering networking questions (e.g., 2 KB vs. 4 KB signature sizes): simulations, large devnets, or both?
    - Kamil described his approach: a PQ gateway in front of a Prysm node that inflates BLS signatures to XMSS size, combined with bandwidth profiling and simulations (up to 13K nodes on a 500 GB machine). He shared his simulation tool: https://kamilsa.github.io/leansim/
    - Csaba argued that large-scale devnets (e.g., 10,000 nodes) are expensive and not more informative than simulations for scaling properties, since scaling is mathematically predictable. Devnets are valuable for testing implementation-level interactions (EL/CL cross-traffic, real code paths) but not for exploring parameter space.
      - Both simulations and smaller devnets are needed, but for different purposes.
    - Mikhail countered that realistic PQ devnets must account for EL bandwidth, CPU load, and PQ mempool behavior—hard to capture in pure simulation.
    - Potuz noted previous 1,000-node devnets for RLNC were expensive and short-lived.
    - Action item: Csaba (lead) and Kamil will produce a written methodology document explaining what simulations cover, what devnets cover, and the rationale for not needing massive-scale devnets.
    - Action item: Kamil will continue running simulations, including measuring gains from large-message broadcast optimizations for proofs.
    - Historical mainnet data (via Xatu/Panda) was identified as useful for calibrating bandwidth assumptions under PQ signature sizes.
- notes.json "Devnet-0 Planning and Action Items" [01:32:42]: 3. Networking team will run simulations for confidence
- notes.json "Devnet-0 Planning and Action Items" [01:32:42]: 4. Networking folks will document methodology for answering networking questions

