URL: https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl/2026-11-20_003
Fetched: 2026-12-02 (forkcast 495d23a)

# PQ-CL Breakout #3, 2026-11-20 (ethereum/pm #2313)

Call issue: https://github.com/ethereum/pm/issues/2313. Pre-call jtraglia comment (verbatim): 'The rule for propagating aggregates was reverted to the superset rule.' and 'The aggregation committee now staggers their aggregations. Each aggregator has a different attestation collection cutoff and broadcast deadline. The times are separated by `AGGREGATOR_DELAY_BPS` which is currently 5% of the slot duration (~500ms). [...] An aggregator only broadcasts if no aggregate it has received includes all of its attesters; this avoids sending ones that would not be propagated.' Speaker label 'Kamil' in this transcript = Kamil Salakhiev.

Transcript lines are verbatim from transcript_corrected.vtt (machine transcript; names and terms are often mis-heard). Each line is one VTT cue: `cue-start-time Speaker-label: text`. Each passage is under its own heading; lines between passages are omitted. Chat lines are verbatim from chat.txt (`time<TAB>name:<TAB>text`; multi-line messages joined with ` / `; emoji reactions omitted).

## Transcript excerpts (transcript_corrected.vtt)

### 00:13:31-00:18:50 staggered aggregation; announce bit list then pull; gossip-sub 'works the worst'

```text
00:13:31 Justin Traglia: There is another spec thing I'd like to bring up. I implemented Potuz's idea of staggered aggregations, and I kind of like it. This doesn't apply to the devnet that we're currently working on.
00:13:44 Justin Traglia: are working towards.
00:13:45 Justin Traglia: But I would like to get feedback from others on… this.
00:13:51 Justin Traglia: So pretty much, the four aggregators per committee, send out their aggregations, like, 500 milliseconds apart. They stop collecting
00:14:01 Justin Traglia: attestations at different times, and they broadcast at different times.
00:14:06 Justin Traglia: With the… I forget the word for it, but the delayed inclusion for proposers.
00:14:15 Justin Traglia: Proposers have, like, a whole nother slot to… Pretty much, merge these,
00:14:22 Justin Traglia: Aggregates into their block proof.
00:14:25 Justin Traglia: So I think it works pretty well.
00:14:28 Justin Traglia: And it might reduce network traffic, too. I can share a link if you guys are interested.
00:14:36 Mikhail Kalinin: So, it's like the first aggregate is broadcast at 6 seconds, right? Then we have a half of a second for the next one, and so on, right?
00:14:49 Justin Traglia: Yeah, something like that.
00:14:52 Justin Traglia: I can share a table. One second.
00:15:03 Justin Traglia: Or actually, it'll take me a minute to find.
00:15:07 Kevaundray Wedderburn: Did we abandon the idea of sending the bit list first? So instead of sending, like, the 300 kilobyte proof, we sent, like, the bit list corresponding to it?
00:15:18 Kevaundray Wedderburn: And then have nodes pull.
00:15:27 Justin Traglia: I don't know.
00:15:29 Kamil: I think this will depend on, like, what approach we take for the proofs broadcast. If we just… yeah, indeed, if we do just announce and pull, that's what we do.
00:15:39 Kamil: Yeah, if we just… decide to proceed with gossip-sub, which would be a bad idea, in my opinion.
00:15:46 Kamil: Then, yeah, we're gonna do this.
00:15:49 Kamil: Also with Waggle, we can…
00:15:52 Kamil: Also use this approach, like, announcing first, if we want.
00:16:10 Justin Traglia: Okay, any other feedback on aggregations, or maybe it's too early to tell?
00:16:21 Mikhail Kalinin: Yeah, it looks… looks fine. So it's… it's like we have, we're gonna have, like, 2.4 seconds for… to produce an aggregate, right, according to this, table.
00:16:34 Justin Traglia: Yes.
00:16:35 Mikhail Kalinin: Yeah, yeah, proofs.
00:16:36 Justin Traglia: Yeah, you could also just… if it takes longer, you would publish it later. I don't think it's a big deal.
00:16:43 Mikhail Kalinin: Yeah. So, one of the ideas that Anton had is, that this staggering could… could happen naturally if,
00:16:52 Mikhail Kalinin: Even if the cutoff will be at the same time, different aggregators will likely have different
00:17:01 Mikhail Kalinin: CPUs and capacities, sorry, capabilities, so they will just, you know, finish the aggregation at a different time. Yeah, but anyway, I think, yeah, it looks, looks good. I mean…
00:17:15 Justin Traglia: Okay.
00:17:16 Mikhail Kalinin: Early to say anything.
00:17:19 Justin Traglia: I agree with you, it could happen naturally. I think an important distinction here is that the cutoff time for attestation collection is different, so the time at which aggregators would start producing the aggregate is different.
00:17:32 Justin Traglia: Okay.
00:17:34 Mikhail Kalinin: Yeah, another thing, to Kev's question, so this, we are trying to build something on top of gossip-sub, as is now.
00:17:45 Mikhail Kalinin: I guess, and what you suggest is, like, as also Kamil said, it's, like, it's not… it's beyond the gossip sub.
00:17:55 Mikhail Kalinin: Protocol.
00:17:56 Kamil: Where's the
00:17:58 Kamil: In my experiments, gossip sub works the worst so far. I mean, it's expected, it's a large message.
00:18:06 Kamil: You're supposed to.
00:18:07 Mikhail Kalinin: Yeah, so… when we will be talking about the, network aggregate… network simulations, yeah, we also want to share something with Anton, but yeah, let's do it, when… when we have a…
00:18:21 Mikhail Kalinin: Time slot for this today.
00:18:27 Kamil: Can I also confirm, just really quick, with this staggered aggregators approach, aggregators, they aggregate whatever they have at hand at some moment in time, like… it's not like we wait for them to collect some threshold number of signatures before they aggregate, right?
00:18:44 Justin Traglia: Correct. At a certain point in time, you just produce an aggregate with what you've seen so far.
00:18:50 Kamil: Okay, thanks.
```

### 00:26:19-00:40:30 Kamil/Csaba simulations; Waggle vs SEACAST layering; Lighthouse 8411-on-Waggle; gossipsub baseline devnet

```text
00:26:19 Justin Traglia: Okay, let's move on. Kamil, did you answer the question about simulations to figure out how to handle 32,000 signatures in a slot?
00:26:28 Justin Traglia: What's… what's that answer?
00:26:31 Kamil: Sorry, could you repeat?
00:26:34 Justin Traglia: Sorry, in the…
00:26:37 Justin Traglia: thread have asked, has there been any progress made on the simulations to figure out how we.
00:26:42 Kamil: Right.
00:26:42 Justin Traglia: handle 32,000 signatures in a slot.
00:26:45 Kamil: Yeah, yeah, yeah, I was mostly focusing on the aggregations broadcast.
00:26:51 Kamil: I think, yeah, considering this staggered approach, I… yeah, I actually want to rerun some things, just to see how it looks.
00:26:59 Kamil: But yeah, overall, it seems, yeah, gossipsub, It was expected,
00:27:06 Kamil: Is a really bad fit here, because…
00:27:09 Kamil: Yeah, it's all… it's even slower than just naive announce and pull, at least in my simulations.
00:27:14 Kamil: And then, yeah, since it's large messages, we should apply chunking, but then there will be a question, like… sorry, I don't want to go too much into the technical details. Yeah, long story short.
00:27:25 Kamil: Yeah, I won't prepare a report, just maybe a small write-up with some simulation results. It seems like Waggle should be a really good fit here, for this kind of broadcast, things, because it's… it's both,
00:27:39 Kamil: Really good fit for the chunking of the large messages, and also just announcing
00:27:46 Kamil: Like, what kind of, chunks we have.
00:27:50 Kamil: But yeah, then… I'll just grab some more details there. So far, yeah.
00:27:56 Kamil: just some… details that the gossip sub announcement pool might work, actually,
00:28:04 Kamil: But, honestly, I don't want another pool, because it's…
00:28:09 Kamil: Yeah, anyway, sorry, don't want to go too much into the technicals here.
00:28:16 Justin Traglia: Thank you.
00:28:18 Justin Traglia: Mikhail?
00:28:22 Mikhail Kalinin: I just wanted to share about the simulation that Anton was doing, but I guess Csaba…
00:28:28 Mikhail Kalinin: You go first, and then I will.
00:28:32 Csaba: No, yeah, I haven't seen…
00:28:34 Csaba: Anton simulation, so I'm speaking of mine, so what I was doing, I was working with seacast.
00:28:40 Csaba: The other goal is to… To optimize both the delay and the bandwidth consumption of the large messages.
00:28:49 Csaba: I think we have quite good numbers. I was posting some numbers, there.
00:28:56 Csaba: And,
00:28:58 Csaba: When you have multiple of these large messages flying around, it really boils down into an overall bandwidth question.
00:29:07 Csaba: So, I think what we should understand, but that defines on all these parameters that we have.
00:29:13 Csaba: How many of these?
00:29:16 Csaba: Messages would fly around with what size at the same time, and whether…
00:29:21 Csaba: the overall bandwidth is something scalable or not. I don't think it will be.
00:29:26 Csaba: But I don't have the order numbers to…
00:29:29 Csaba: to put it together at the moment. What I do have is… is measurements, on the individual
00:29:37 Csaba: Large message broadcasts, if you are taking the bandwidth out of
00:29:43 Csaba: Behind them, basically, so squeezing down the… The broadcast to…
00:29:49 Csaba: the links down to 10 megabit or even below, and performance is still good. And if it's slowing down a little bit, it's also in exchange, it's using less bandwidth, so it's a good indication that the traffic is handled.
00:30:06 Csaba: The correct way, and it's elastic.
00:30:12 Csaba: But I do not have the dissimilaration which is kind of putting it together. I think Anton has more on that.
00:30:19 Justin Traglia: Tom and Kev, are your questions, or your hands raised to ask something about what Csaba said?
00:30:25 Tom Wambsgans: No, it was about the benchmarks for me.
00:30:27 Justin Traglia: Okay, Kev, what about you?
00:30:29 Kevaundray Wedderburn: Yeah, a question on Csaba and Kamil… for Csaba and Kamil.
00:30:34 Justin Traglia: Okay, go for it.
00:30:36 Kevaundray Wedderburn: So, just to sort of zoom out, it seems like we're saying gossip sub is just not enough, is that…
00:30:43 Kevaundray Wedderburn: Just an affirmative now.
00:30:46 Csaba: I… I didn't learn that. We just know that gossip sub is definitely slower in these large messages than anything else which we develop, because gossip sub is just not meant for these large messages. But I didn't learn whether it's enough or not.
00:31:03 Csaba: The way I'm looking at it is that we would be in a much worse situation
00:31:10 Csaba: with gossip-sub than we are today's,
00:31:15 Csaba: And we will be just much more on the edge, so I do not see good reasons not to improve on these things when we have the techniques already.
00:31:23 Csaba: So that's… that's why I would just…
00:31:26 Kamil: segmentation.
00:31:27 Csaba: Clearly.
00:31:28 Kamil: Google WorkVo.
00:31:30 Kamil: Yeah, with gossip Sub, I just observed that, just the aggregation traffic, because of aggregation traffic, we sometimes hit, like.
00:31:39 Kamil: 200, sometimes 300 megabits, limits, on bandwidth, like, when we receive and send.
00:31:46 Kamil: disaggregations and… That's just too much, I mean, that's way beyond 7870.
00:31:52 Kamil: Even in current form, before we update it, if we want to update it.
00:31:56 Csaba: So, yeah.
00:32:00 Kevaundray Wedderburn: I mean, that sounds like it's not enough, right? Like, Gossip Sub is not something we can use.
00:32:07 Csaba: Yeah, that's what I want to speak about. So, gossip-sub has this problem that it's pushing aggressively, and that means that bandwidth is not utilized efficiently, and that's why we have, like… in gossip-sub, there are all these proposals to be in pool mode.
00:32:22 Csaba: But they never really started flying, being implemented, whatever. So in these new protocols, we are relying much more on pool and
00:32:33 Csaba: And…
00:32:34 Csaba: That would mean a bit more latency, but with the segmentation, we are eliminating that latency. So, so whether or we are just much better off.
00:32:42 Kamil: Just one simple thing to explain. For example, if we…
00:32:46 Kamil: If, for example, we decide to go with chunking, then we would need to kind of sign
00:32:53 Kamil: for example, one approach was, like, we chunk this large message, then we build the Merkle tree on top, then we sign the Merkle root.
00:33:00 Kamil: Because we obviously cannot sign each chunk individually, because, yeah, because of some Linux MSS.
00:33:05 Kamil: Limitations, and then… but that signature is, like, 24, yeah, 100 bytes, and…
00:33:14 Kamil: We want to avoid sending this signature to everyone, that's a lot of traffic. And what we can do, for example, with Waggle.
00:33:21 Kamil: Or maybe with partial messages, but partial messages are not supported by many clients.
00:33:26 Kamil: Yeah, we can pure, purely decide if we already sent that signature or not.
00:33:32 Kamil: For example, yeah, one chunk we send with a signature, and then next chunks we send without signatures. And in gossip-sub, we do not have this property, we just…
00:33:39 Kamil: forward to send the same message to every peer in our mesh. We cannot have this, like, pure peer logic.
00:33:46 Kamil: Yeah, correct me if I'm wrong, but that's… unless we do have some kind of, I don't know, partial messages implemented, it's just not possible to do with gossip, as I see in current form.
00:33:59 Csaba: So, yeah, you can… we can still… could abuse a little bit gossip sub, and I think we could fit zynks on it, but… but we are… we are hitting the limits of.
00:34:08 Kamil: I mean, yeah, we can, but…
00:34:11 Kevaundray Wedderburn: Maybe we're getting into the details of this, it'd just be very good to know if, like, gossip sub is not what we want to move forward with, and just speedrun to the thing that we do want to move forward with, because it seems like it's gonna be a blocker, right?
00:34:24 Kevaundray Wedderburn: Like, how quickly.
00:34:25 Kamil: Green Carolina.
00:34:26 Kevaundray Wedderburn: We just speedrun.
00:34:28 Kamil: Yeah, as far as I know, most of the teams, they're already prototyping the Waggle, so obviously Lighthouse even have, like, 8411 implementation with Waggle, and…
00:34:36 Kamil: Teku and others, yeah, they also…
00:34:40 Kamil: looking into that, and already started some implementations. Yeah, we do have, like, Waggle working groups, where people, contribute and, I mean, just, yeah, share their updates.
00:34:50 Csaba: Let me be…
00:34:51 Kamil: I think, yeah.
00:34:53 Csaba: Just one thing to explain on this, because it's sometimes confusing, I see, for people. So, Waggle is giving a baseline, which is freeing up of many of these gossip sub…
00:35:02 Csaba: limitations, and then on top of that, you have the protocols defined for each one of these. So when I'm speaking of seacast, I'm speaking of the protocol on top of Waggle, basically, which is defining exactly the behavior. When we are speaking of Waggle, it's about
00:35:17 Csaba: Feeing ourselves from these limitations in the stack that we were speaking of.
00:35:23 Csaba: That's… might be a bit confusing.
00:35:28 Kevaundray Wedderburn: Yeah, makes sense. I'm just wondering…
00:35:31 Kevaundray Wedderburn: can we get Waggle plus segmented broadcast, like.
00:35:34 Kevaundray Wedderburn: as soon as possible, and just have it working in at least one of the clients, so that we can have, like, a single client devnet that just shows.
00:35:42 Kamil: worth it.
00:35:42 Kevaundray Wedderburn: performances.
00:35:43 Csaba: Yes, we covered.
00:35:44 Kamil: Lighthouse fork with 8411 implemented with Waggle, so we can port that for proofs messages, I believe.
00:35:51 Csaba: I also have an implementation which is layering LIP on top of that Tragl on top of that seacast, which is doing the segmented…
00:36:00 Kevaundray Wedderburn: So it's… it's Lighthouse that will be the client that you… that we'd use?
00:36:06 Csaba: I'm doing it in Prysm, but, bot dado.
00:36:11 Csaba: Different things.
00:36:12 Kevaundray Wedderburn: Okay.
00:36:12 Csaba: Mine is on, in, in top of quality P2P.
00:36:16 Csaba: Others are working on other implementations, but we also didn't agree on the algorithm yet fully.
00:36:22 Kevaundray Wedderburn: Okay, so it's Lighthouse and Prysm, and then we're basically gonna do Waggle, with segmented broadcasting.
00:36:29 Kevaundray Wedderburn: But the current dev nets are gonna use, lib P2P, we've gossip-sub,
00:36:34 Kevaundray Wedderburn: Can we, yeah, I don't wanna… maybe it doesn' part of the…
00:36:38 Kamil: Yeah, I think it's a good start to just have it with gossip-sub, and then use it as a baseline, so that, yeah, once we have Waggle, we can compare.
00:36:45 Csaba: Yeah, so in TeslaSuite, it would definitely make sense to learn also the,
00:36:52 Csaba: the baseline, because that's where we, it's just the light methodology, not to jump onto the new one, but we need… we have both implemented, and then…
00:37:02 Csaba: We run the two against each other.
00:37:05 Kevaundray Wedderburn: I mean, if we know we're not gonna do gossip sub, it just seems we should just straight up just go for Waggle plus segmented broadcasting. Like, if we definitely know it's better as well.
00:37:15 Kevaundray Wedderburn: like, maybe the first devnets will have gossip sub, just because, like, it's easier for clients, but it seems like we just need to speedrun to…
00:37:23 Kevaundray Wedderburn: The implementation that we're gonna be using.
00:37:29 Csaba: Yeah, it does make sense in some sense, but it also… you lose lots of information on the pass, so that's why I would… it depends on how much we have to speed on, obviously. If we really have to speed on everything, then we just vibe code it and go with the best we have.
00:37:45 Csaba: I'm fine with that, but, but there are different…
00:37:50 Csaba: Things that we can learn as well, depending on how expansive is the test machinery that we are using.
00:38:02 Justin Traglia: Okay.
00:38:02 Csaba: I wouldn't make a large-bed learning with gossip sub just to see the numbers there, but, but I would do, definitely, comparisons of the two in some relatively realistic scenarios.
00:38:18 Csaba: that's what we are already doing, that's what I'm doing, but… but not on the… not… not on a… not in a testbed, but in a… in a simulated network. I'm… I'm confronting these implementations.
00:38:31 Barnabas: Good afternoon.
00:38:32 Justin Traglia: How about… Are we okay with moving on, or…
00:38:36 Barnabas: just… One more… one more question, like, could clients just implement Waggle and just duplicate all the data?
00:38:43 Barnabas: And then what we could do is just expose the metrics on Prometheus, or some other way, and we can just detect, like, how fast something arrived using Waggle, and how fast it arrived at gossip-sub, and then we can do, like, an A-B test.
00:39:02 Barnabas: I know it's gonna be duplicating the data, but these nodes have sufficient bandwidth to be able to handle
00:39:10 Barnabas: I think 2.5GB per second, so we should be good.
00:39:15 Csaba: what you should understand is Waggle is not giving you the numbers, because Waggle is a low-level, which is just, defines you the concepts.
00:39:23 Csaba: you need a protocol on top which is defining you this. They can imprint Waggle, but Waggle is not giving you the performance. You need the application layer protocol on top, which we can measure.
00:39:36 Csaba: And we have different variants there. Just, you know, I know it sounds a detail, but it's an important detail, because when you say, just implement Waggle, that just gives you a pipe.
00:39:51 Csaba: But otherwise, yes, we need Waggle, and we need, on top of that, the protocol.
00:39:59 Justin Traglia: Okay, Mikhail, I'm gonna choose you, because I think what you're gonna say is semi-adjacent to this.
00:40:07 Mikhail Kalinin: Yeah, I'm… I'm gonna take, like, maybe 7 minutes, but if… yeah, if Emile has a quick stuff…
00:40:15 Tom Wambsgans: Yeah, very quick, so for the… if you allocate 6 peak cores.
00:40:20 Tom Wambsgans: LeanVM, and you have the EL running alongside on the rest. It's 2 seconds for the 16 to 1 aggregation.
00:40:30 Tom Wambsgans: I've put the numbers in the Discord, so the idea is that if you give a bit more than 4 cores to LeanVM, then it works.
```

### 00:41:20-01:02:19 Mikhail/Anton gossipsub simulation; Csaba 2-3x; cross-checking

```text
00:41:20 Mikhail Kalinin: So, I first have a question to Csaba.
00:41:24 Mikhail Kalinin: With these recent simulations, we were doing, basically, the exercise where you have, say, 32 or 64 messages, like, 200 kilobytes each.
00:41:35 Mikhail Kalinin: Maybe you already have, any kind of, like, close to that simulation setup in any of your posts that you can share.
00:41:47 Csaba: Not in the, in the multiple messages starting from, from different position, sources, so that… I just started to… to beat it up.
00:41:56 Csaba: out, so I don't have thought that I was doing the single message fast.
00:42:01 Csaba: Diffusion simulations.
00:42:02 Csaba: As I understand, your use case is the…
00:42:05 Csaba: From multiple sources, you are sending in these messages.
00:42:09 Csaba: And they propagate together.
00:42:12 Mikhail Kalinin: Yeah, yeah, that's basically the aggregates from multiple aggregators.
00:42:17 Csaba: I don't have, that fully built out yet, so I think I can, I can share on that.
00:42:23 Csaba: I think I can have Not yet, Steady?
00:42:30 Mikhail Kalinin: Alright, good. Just was wondering if you have it. Okay, so, I'm just… Anton was doing some simulations, and we have some thoughts just to share on the gossip subtopic, and we are saying that we should, like.
00:42:46 Mikhail Kalinin: So, like, the only solution would be to move to something more fancy and more optimal in terms of P2P protocol, but I think there are other
00:42:55 Mikhail Kalinin: ways forward. I mean, at least considering those ways forward would be, like, pretty valuable to make the right decision. Probably, like, that's the right decision to move to… to use a different,
00:43:08 Mikhail Kalinin: different P2P, PubSub protocol. So, just, like, a quick summary of, of the recent,
00:43:16 Mikhail Kalinin: simulation. So it was, the simulation setup is just 16 subnets. First of all, 800…
00:43:25 Mikhail Kalinin: thousand validators, the number, the slightly higher number than we have today in the mainnet.
00:43:31 Mikhail Kalinin: So it's, like, it's not, like, a million validators, as it was in some previous simulations. We had 16 subnets, we had 2 aggregators per subnet, so it's, like, already at the minimum, I think, number of aggregators that is reasonable to have.
00:43:50 Mikhail Kalinin: The aggregation due is 6 seconds, as it is in Glamsterdam. The size of the attestation is
00:43:57 Mikhail Kalinin: 100 and 200, sorry, 1,200 bytes, basically. So it's, like, it's not the DVT case.
00:44:05 Mikhail Kalinin: The size of the aggregate is 200 kilobytes, yeah. And, also, this simulation used gossip-sub as is, with a reduced D parameter. The D parameter was used as 4, so 4 is kind of like, I guess.
00:44:24 Mikhail Kalinin: also the minimal reasonable value, right? And so, yeah. Okay, so… so what's the observations from that? Kind of, like, quite, I would say.
00:44:35 Mikhail Kalinin: Minimal viable,
00:44:38 Mikhail Kalinin: setup is basically that, let me speak in the, you know, in the terms of EIP7870, where we have attester, which is, like,
00:44:49 Mikhail Kalinin: Attester and local block builder, so in this simulation, attester was not subscribed to the backbone, so it was not participating in the attestation gossip.
00:45:00 Mikhail Kalinin: Because, yeah, otherwise it would be even worse for, for this kind of… this type of nodes. So the… these nodes receive the,
00:45:09 Mikhail Kalinin: P99 aggregates at 11.
00:45:12 Mikhail Kalinin: 70 seconds into a slot, and this kind of nodes, they were at capacity during the aggregates phase, and some of the aggregates obviously leaked into the next slot, so it was kind of, like, at capacity at the start of the next slot as well, which is pretty
00:45:31 Mikhail Kalinin: Quite bad, for these type of nodes.
00:45:35 Mikhail Kalinin: Then the local block builder is kind of fine. P99 is at 8.8… at 8 seconds, it's not at capacity, it's kind of fine. Then the, observation number 3 is that it's kind of like, if we cast,
00:45:54 Mikhail Kalinin: aggregates… broadcast aggregates at 6 seconds, it means that we will have,
00:45:59 Mikhail Kalinin: From 3, in the worst case, to maybe 4 seconds to receive all the attestations and compute and aggregate.
00:46:07 Mikhail Kalinin: this kind of, like, fits into the benchmarks. I haven't seen recent benchmarks, but at least those that Potuz has shared, it's kind of, like, fits into…
00:46:19 Mikhail Kalinin: Into this, but…
00:46:21 Mikhail Kalinin: also, during that time of aggregating, I think that the machine, the CPU, will also be kind of at capacity. Yeah, one interesting observation here is that for the case where we have the worst case scenario is that we are
00:46:40 Mikhail Kalinin: All attestations are broadcast at 3 seconds, but it means that there is likely the slot is empty, so we have no payload, so we can probably dedicate more cores to the aggregation, and when we have a…
00:46:55 Mikhail Kalinin: non-empty slots, so the attestations will start arriving earlier, because the block will be published earlier.
00:47:02 Mikhail Kalinin: And, yeah, we will have a payload, and we… yeah, it will be executing as well, so some CPU will be spent on the payload, but in this case, we have, like, maybe one more second to compute the aggregate.
00:47:16 Mikhail Kalinin: Yeah, that's just something, you know, to think about. So we'll have to do, probably, some smart,
00:47:23 Mikhail Kalinin: scheduling for… for tasks that are CPU intensive. So, what can we do with that?
00:47:33 Mikhail Kalinin: like… We'll have, like, keep attester node, attester type of node, not subscribe to Backbone.
00:47:41 Mikhail Kalinin: We can increase this… its bandwidth. It's even, like, if it's not subscribed to a backbone, it's… it's very,
00:47:49 Mikhail Kalinin: It would be not unreasonable to increase the bandwidth, because the node is always at capacity, and this is like… yeah, this is the simulation, this is the optimistic, the optimistic case, anyway. So, optimizing the aggregation algorithm, of course, yeah, it's something that…
00:48:08 Mikhail Kalinin: we should… should work on regardless. Maybe think about increasing the CPU requirements. This is one of… another option.
00:48:16 Mikhail Kalinin: Reducing number of validators, of course, consolidation, yeah, but that will be helpful regardless of other things that we do. Yeah, then we can switch to a more fancy PubSub protocol, or increase slot times, kind of these things, so…
00:48:32 Mikhail Kalinin: I don't know what we want to do with all of that. There are many path forwards with it, but yeah, I would… my personal opinion would not be to increase any bandwidth requirements or CPU requirements, and yeah, look into something else in this case. So, it basically means that
00:48:54 Mikhail Kalinin: I don't know, basically means that we need something… yeah, and of course, from my side, increasing slot time is not an option.
00:49:05 Mikhail Kalinin: So, like, the only… one of the viable options is, like, the consolidation, but we… I don't know if… how much can we rely on this. So, yeah, it's very likely that the PubSub protocol should be changed, and I don't know if it will give us much in this case.
00:49:24 Mikhail Kalinin: Yeah, well, we need to do more work on that, but yeah, for the gossip sub, I think it's quite,
00:49:31 Mikhail Kalinin: It's quite tied in terms of…
00:49:34 Mikhail Kalinin: the situation as is. Yeah, and if we have DVT-compatible signatures, the situation will be even worse in the first part of the slot.
00:49:47 Mikhail Kalinin: That's basically all, we have, on that matter.
00:49:55 Kamil: addictive.
00:49:58 Justin Traglia: Thank you, Mikhail.
00:50:02 Justin Traglia: I just had one question. Did your simulation take into account the min attestation-inclusion Delay change that Potuz and I
00:50:11 Justin Traglia: Made yesterday.
00:50:13 Mikhail Kalinin: Oh, it's, it's actually just, for…
00:50:16 Mikhail Kalinin: You know, this simulation does not do anything with that, it's just basically to, it was a…
00:50:25 Mikhail Kalinin: Yeah, so if… if we add these additional work of the proposer in a slot.
00:50:33 Mikhail Kalinin: to aggregate attestations. Yeah, we didn't do that, but…
00:50:36 Mikhail Kalinin: I think, what matters here is that,
00:50:40 Mikhail Kalinin: what we try to simulate is the… the aggregates are just coming before the start of the slot. That's… that's, that was the…
00:50:50 Mikhail Kalinin: Main metric.
00:51:03 Kamil: What was the networking setup, like, how many peers we had with 7870, limits, and…
00:51:12 Kamil: How many super nodes?
00:51:14 Mikhail Kalinin: Yeah, yeah, that's a good question. It's just… it was just a summary. I think Anton will publish some, you know, more detailed,
00:51:23 Mikhail Kalinin: Description of this, you know, simulation a bit later.
00:51:29 Kamil: Also, you mentioned…
00:51:30 Mikhail Kalinin: It was something like 1,000 nodes, I guess, right? Yeah. With the distribution of, you know, with different types of nodes, like, you know… A hundred of home, attester nodes, like…
00:51:44 Mikhail Kalinin: Hundreds of supernodes and all others, like, in the middle.
00:51:51 Kamil: Okay, and also you mentioned removing backbone. Does that mean that attester is only subscribed to one subnet in your simulation, or it's…
00:52:00 Kamil: Oh, it's still subscribed, too.
00:52:02 Mikhail Kalinin: It's not subscribed to any subnets in the backbone. Yeah, and like, middle… middle nodes are also subscribed just to one subnet.
00:52:13 Mikhail Kalinin: For 2-2 or more is for, for supernodes.
00:52:18 Mikhail Kalinin: Oh, okay.
00:52:22 Mikhail Kalinin: Yeah, so it sounds like already some compromises, just to make this, you know.
00:52:29 Csaba: And, and what implementing these, these simulations?
00:52:35 Mikhail Kalinin: Sorry, say it again, Csaba.
00:52:36 Csaba: It's what implementation… was used in this simulation, so what level of simulation is this? Is it learning your…
00:52:47 Mikhail Kalinin: It's, you mean, like, what, gossip-sub implementation? It's, it's… Deco.
00:52:56 Csaba: But is it shadow simulation, or…
00:52:58 Mikhail Kalinin: No, no, no, no, it's not shadow simulation, it's, let's, I don't know.
00:53:06 Csaba: It's using.
00:53:06 Mikhail Kalinin: Thank you.
00:53:07 Csaba: And then you run it over some simulator. Yeah, just… I wait till you publish it, and then…
00:53:13 Csaba: Then we can have a look.
00:53:16 Mikhail Kalinin: Yeah, okay. So, I just… I will say here that Anton has a simulator which is quite close to…
00:53:26 Mikhail Kalinin: should be close to shadow. To Shadow, but the mechanics, like, the underlying thing is different.
00:53:33 Csaba: Yeah.
00:53:34 Csaba: No, no, I know which one. Okay, yeah.
00:53:36 Csaba: Good.
00:53:46 Justin Traglia: Okay, any more questions or comments for Mikhail and Anton?
00:53:55 Kamil: Can we just agree that I mean, yeah, Mikhail and Anton, like, do you share the opinion that
00:54:02 Kamil: just using gossip-sub is not enough, and we should…
00:54:05 Kamil: Reconsider and do some more fencing mechanisms.
00:54:09 Kamil: For example, for proofs broadcasts.
00:54:12 Kamil: Just… Your opinions?
00:54:20 Mikhail Kalinin: I think if we don't switch from gossipsub to anything else, we will have to deal with,
00:54:27 Mikhail Kalinin: bandwidth requirements increase, something like that. I don't think we…
00:54:32 Mikhail Kalinin: We should do that without trying to come up with some more advanced PubSub protocol.
00:54:39 Mikhail Kalinin: But, from my perspective, like, any, anyway, like, minimal attestation node, it has pretty… pretty small bandwidth, so,
00:54:51 Mikhail Kalinin: receiving, say, 64, aggregates, like, I'm not sure any protocol could handle it, just… it's just, like.
00:55:04 Csaba: on that, there is a huge difference between using gossip sub and using something which
00:55:09 Csaba: wanted to go into gossip sub… new gossip subversions, which is the advertising pool modality, because there you save a lot on bandwidth.
00:55:18 Csaba: But, and you find it in all of the protocols which try to replace that.
00:55:26 Csaba: I'm good.
00:55:26 Mikhail Kalinin: Okay.
00:55:29 Csaba: No, what I wanted to say is just, in general, as a methodology, it's good if we publish these things, and I know you will, and then we have some time to look through it, and then… because it's so easy to mess up these numbers, I would also be happy if someone would look into my simulations for the same reason.
00:55:47 Csaba: But it's just good if we can cross-check each other's simulations, and we have time for that, and…
00:55:56 Mikhail Kalinin: Yeah, of course.
00:55:57 Csaba: Yeah.
00:55:58 Mikhail Kalinin: Political Rights, it's the way.
00:56:00 Mikhail Kalinin: We should go, I think.
00:56:03 Mikhail Kalinin: Yeah, it would be also great to see, Csaba's simulations on aggregates.
00:56:10 Csaba: Yeah, all in the same traffic pattern. So, yeah, it's… I'm just saying it needs a bit of time, because we have to look into these, otherwise we are just throwing around numbers, and it's not that your number is better than my number. My simulations have the same problem, that if you and I don't know who doesn't have time to look into it.
00:56:29 Csaba: We have this list, like we have it with a testbed, that we are just messing up the setup, and and we think everything is working, and then maybe the bandwidth was not even
00:56:38 Csaba: Restricted, and everything was flying at gigabit.
00:56:41 Csaba: So we just need time to do these close checks.
00:56:47 Mikhail Kalinin: Right, and also, you mentioned the pool, thing, right? We are kind of limited here in time. I mean, we have 6 seconds to deliver all of those aggregates.
00:56:59 Mikhail Kalinin: I don't know how much, kamil?
00:57:06 Kamil: No, I just wanted to ask, is it 6 seconds, or did we decide to, like, have one more slot, so that not the next proposer, but proposer that follows the next proposal, we actually should have this aggregate?
00:57:19 Mikhail Kalinin: It's 6 seconds for the first layer aggregates, because we want them observed by the next slot proposer, not included on-chain, but it must receive it.
00:57:31 Kamil: Okay, so it should receive it, but not yet, recursively aggregate them. Okay, got it.
00:57:39 Mikhail Kalinin: Yeah, exactly.
00:57:40 Mikhail Kalinin: So, yeah, to Anton's comment, probably these 6 seconds and this number of messages, like, 64 aggregates, it's probably, like, whatever the protocol we use, it will still be putting some nodes at bandwidth capacity.
00:57:57 Mikhail Kalinin: Even, like, with more fancy stuff. But yeah, that needs to be checked, so it's, like, not something that if we replace gossip-sub with something more advanced, it will definitely solve the problem.
00:58:10 Csaba: Yeah, but it has a factor of 2 to 3 bandwidth deduction in the new protocols.
00:58:18 Csaba: And also, there is this… so in the networking itself, if we have more time, then we can be much more bandwidth sufficient. We are spending more bandwidth because we want to be fast, and that's why we should understand how much time we have also. And also, we need protocols which
00:58:36 Csaba: Can… Okay, so that is typically uplink boundaries.
00:58:42 Csaba: Uplink and downlink asymmetry, and we can also play with that.
00:58:48 Csaba: Anyway, those are details.
00:59:01 Justin Traglia: Alright.
00:59:03 terence: I have a slightly side comment, but it's probably related to this, is that today, our builder revealed the deadline is EXT 2nd, and then we kind of made the assumption that
00:59:16 terence: as a builder, whether you're a powerful builder or you're not a powerful builder, that you will be able to observe, say, X percent of attestations.
00:59:24 terence: within, like, a few seconds. I think we need to probably revisit that assumption now?
00:59:31 terence: Under this model, because the signature seems like it takes a while to
00:59:35 terence: Or it takes longer to receive. Yeah, this is something we can study offline.
00:59:45 Mikhail Kalinin: Yeah, that's, that's a good, very good point, and also, like, we need to know when the block actually… I mean, the Beacon block is actually out, is it, like, 0 seconds, or it's, like, 500 milliseconds into the slot, or just even, like, 1 second, or whatever? There are also timing games, but I don't know, yeah, let's chat about this offline.
01:00:14 Kamil: Also, just kind of ensure that we're trying to optimize,
01:00:20 Kamil: Yeah, because there might be two types of problems. Either we optimize as many nodes as possible to get at least one aggregate per subnet as soon as possible, or we optimize for, like, for all these nodes to get all 64 aggregates as soon as possible.
01:00:37 Kamil: Yeah, just ensuring that, yeah, we want to optimize for, like, getting all aggregate, right? Based on what I hear.
01:00:45 Kamil: Sure.
01:00:49 Mikhail Kalinin: I would say that we just want as many attestations to be propagated
01:00:57 Mikhail Kalinin: To be broadcast and seen by all nodes.
01:01:00 Mikhail Kalinin: As many as possible, till the end of a slot.
01:01:04 Mikhail Kalinin: I mean, like, as many as possible, it doesn't mean, like, if we, if we see 95%, probably it's fine.
01:01:12 Mikhail Kalinin: But it could be just one aggregate per subnet that carries that much attestations that would be,
01:01:20 Mikhail Kalinin: It would probably be enough, but there is no guarantee, right, that this will make it.
01:01:26 Csaba: Yeah, so that's, again, a point where…
01:01:30 Csaba: So we do want robustness, and gossip-sub-on that is not really good in handling
01:01:39 Csaba: Distributing load and handling the fact that you… you're not over-distributing one, and… and… The others have…
01:01:49 Csaba: Are not…
01:01:53 Csaba: diffused, and then at the end of the day, you are, you just don't have these robustness properties. So, I think, you know, if we are at the edge, and it would be just one or two, then it would be a problem.
01:02:07 Csaba: Because then gossip subjects doesn't have the good properties to make sure that you have it.
01:02:16 Csaba: I don't know if it was clear.
01:02:19 Csaba: Maybe not.
```

### 01:28:32-01:28:50 devnet-0 still tests basic propagation

```text
01:28:32 Justin Traglia: I don't think it's useless. I mean, there's still gonna be some good information from this.
01:28:37 Justin Traglia: I'm like… Can the aggregators produce aggregates in time? Like, basic network propagation proposer doing the merging of proofs?
01:28:50 Justin Traglia: Nope.
```

### 01:32:34-01:34:47 configurable subnet count to emulate mainnet-sized subnets

```text
01:32:34 Justin Traglia: Yeah, we do need to maybe define what we want to extract from the devnet in, like.
01:32:41 Justin Traglia: what conclusions to make from it. I'm not sure if we can do that right now. Maybe Barnabas, or Kev, or someone else has some ideas?
01:32:50 Barnabas: Yeah, so what I would actually propose is we do something like 10,000 validators, and
01:32:58 Barnabas: Can we hardcore, like, or can we config how many subnets we want to have?
01:33:02 Barnabas: Can we use a config value for that?
01:33:05 Barnabas: So that we could, like, override it for the devnet, so that we would see the same number of validators per subnet as we would
01:33:14 Barnabas: You may not.
01:33:15 Barnabas: We're just using fewer subnets, not 16, but just, like.
01:33:20 ethDreamer (Mark): Yeah, I mean, that would take a code modification, but I think it's something we should do if we don't want to, like, blow up our…
01:33:26 ethDreamer (Mark): Or… like, AWS budget, or whatever you want to say. Like…
01:33:33 ethDreamer (Mark): But yeah, that's a good idea, because then we could run…
01:33:37 ethDreamer (Mark): With subnets that are dimensioned like mainnet, without having to have that many nodes.
01:33:42 Barnabas: Yeah, exactly. So that would be my initial idea.
01:33:48 Barnabas: And that includes.
01:33:49 ethDreamer (Mark): Good point.
01:33:50 Barnabas: I just don't know how easy it is on the client devs to add this.
01:33:58 ethDreamer (Mark): I don't know.
01:33:59 Justin Traglia: config, isn't it?
01:34:01 ethDreamer (Mark): No.
01:34:01 Justin Traglia: attestation.
01:34:02 ethDreamer (Mark): It's dependent on the number of validators.
01:34:05 ethDreamer (Mark): It's not, like…
01:34:07 Justin Traglia: -Oh.
01:34:08 ethDreamer (Mark): There's a formula for it, but, like, we can fork that function.
01:34:13 ethDreamer (Mark): For this, and then… do that. I don't know how big a change that is, but…
01:34:18 ethDreamer (Mark): I can have an AI investigate it, I think we should. I mean…
01:34:22 ethDreamer (Mark): I don't know that we necessarily want to do that for the very first subnet, or the very first devnet. Maybe we can? I don't know, I can go look at it. But if not, if we still think it's useful to launch with default parameters in a smaller subnet si- er, a smaller devnet size, then…
01:34:38 ethDreamer (Mark): We could do that, I don't know, but I think that is, like, you're right, that's probably the best thing that we could do to really investigate if aggregation times are gonna be an issue.
01:34:47 Barnabas: I mean, it's not the AWS budget that is blowing up here, it's just straight-up launching that many validator keys is very expensive on Post Quantum, because the key loading process right now, sequential takes just way too long, due to the power of 31 keys.
```

### 01:46:47-01:46:54 keep calls until aggregations and P2P are figured out

```text
01:46:47 Barnabas: I think till we at least figure out the aggregations and the P2P topics.
01:46:52 Barnabas: The more time we have, the better.
01:46:54 Barnabas: Because those… those will definitely take, the longest time to figure out.
```

## Chat excerpts (chat.txt)

```text
00:14:19	Dustin:	smoothes out bandwidth usage I guess
00:21:18	Kamil Salakhiev:	Replying to "Can we have some val..." / in my sims gossipsub is 15% slower and consumes 7 times more bandwidth than just naive announce and pull for proofs broacast
00:23:40	nina | silver:	4 seems too few for leanvm from our simulations
00:27:42	Justin Traglia:	Do we need to talk about networking methodology? Sorry I sort of skipped that.
00:28:13	Barnabas:	Could we just do A/B testing with waggle and gossipsub on the same network?
00:28:31	Barnabas:	Replying to "Could we just do A/B..." / not a simulation but do it on the devnet
00:36:03	Barnabas:	I kind of hate how we keep going back and forth between gossipsub and waggle.  / Can the networking team please make a decision here and just tell us whether or not we need to migrate to waggle? Then we can stop going back and forth discussing this.
00:39:25	cayman:	The sublety that Csaba mentioned is that "move to waggle" is incomplete framing in the way that "this code is formally verified" is incomplete (which properties are formally verified?). / Every single "topic" needs some independent thought and additional speccing to be concrete and implementable. Waggle by itself is just some squishy substrate..
00:39:45	Kevaundray Wedderburn:	Yeah its waggle + seacast
00:41:34	terence:	Can someone link the thread, I can’t find it, discord search is trash
00:41:58	Mega | ethlambda:	Replying to "Can someone link the..." / https://discord.com/channels/595666850260713488/1572297783359180801
00:58:44	Mikhail & Anton:	we are limited in time in this case
00:58:45	vlad:	could we add a p2p RPC for attestation aggregtes with availability advertised in ENR? would allow capable nodes to do work on behalf of peers
00:58:48	Barnabas:	pq txs also bigger on p2p?
01:00:23	Csaba:	Replying to "pq txs also bigger o..." / 20txs/sec , that gives you the number of pq sigs per sec
01:02:10	Justin Traglia:	Replying to "could we add a p2p..." / I'm not sure we could advertise this in ENRs, but req/resp for aggregates is an interesting idea.
01:03:22	Csaba:	Replying to "pq txs also bigger o..." / EIP-8077 is improving on the networking for the traditional mempool
01:04:04	Csaba:	Replying to "pq txs also bigger o..." / For the recursive aggregation, see https://ethresear.ch/t/eip-8288-the-networking-side-of-recursive-aggregation/26263
01:04:11	Kevaundray Wedderburn:	@Mikhail & Anton  or maybe @Csaba  / @Kamil Salakhiev   do you know when we would be able to test with seacast + waggle?
01:06:57	Kamil (afk):	Replying to "@Mikhail & Anton  or..." / I think we should be able to have LH with segmented proofs broadcast somewhere next week. And maybe run the devnet the week after? / But would be great to first have some devnet with gossipsub as a baseline
01:07:44	Kevaundray Wedderburn:	Replying to "@Mikhail & Anton  or..." / Makes sense, I think the clients are already doing gossipsub for the first devnet
01:08:08	Csaba:	Replying to "@Mikhail & Anton  or..." / I already have a seacast-on-waggle implementation running
01:09:01	Csaba:	Replying to "@Mikhail & Anton  or..." / Other seacast implementations are also in preparation
01:09:25	Kevaundray Wedderburn:	Replying to "@Mikhail & Anton  or..." / Is this on Prysm?
01:09:50	Csaba:	Replying to "@Mikhail & Anton  or..." / Mine is for prysm. I do have to check it with prysm, to be fair
01:10:04	Kevaundray Wedderburn:	Replying to "@Mikhail & Anton  or..." / I’m guessing you can run a devnet with prysm?
01:10:06	Csaba:	Replying to "@Mikhail & Anton  or..." / @vlad
01:10:28	Csaba:	Replying to "@Mikhail & Anton  or..." / @Kevaundray Wedderburn that’s a very good guess :-)
01:11:35	Kevaundray Wedderburn:	Replying to "@Mikhail & Anton  or..." / Or maybe differently, have you run a devnet with it? 😄
01:11:49	Csaba:	Replying to "@Mikhail & Anton  or..." / No, otherwise I would say it ;-)
01:12:09	Csaba:	Replying to "@Mikhail & Anton  or..." / It wasn’t the highest priority until like 3 minutes ago
01:14:11	Csaba:	Replying to "@Mikhail & Anton  or..." / I was actually focusing a bit more on a clean spec and the lean proofs
01:15:03	vlad:	Replying to "@Mikhail & Anton  ..." / i am working on seacast for rust and runing in a fork of silver CL
01:15:40	Anton Nashatyrev:	Replying to "@Mikhail & Anton  or..." / TBH I’ve tried to vibecode SeaCast today, and even got the ladder equivalent to Csaba’s implementation, but simlation results with aggregates appeared to be worse than Gossip (D=4). I don’t thinkl these are reliable results, and I suppose I need to check the implementation
01:16:17	Csaba:	@anton is also integrating several techniques I’ve developed for seacast in his simulations, I’m just not sure how much he is actually doing seacast atm
01:18:38	Csaba:	Replying to "@Mikhail & Anton  or..." / @Anton Nashatyrev I’m cleaning up the specs in these days, did find some under defined parts. Lets look into it
01:18:51	vlad:	Replying to "@Mikhail & Anton  ..." / https://github.com/gattaca-com/seacast-rs
01:20:40	vlad:	Replying to "@Mikhail & Anton  ..." / work-in-progress 👆
01:35:40	Yann Vonlanthen:	The one thing I think one would have to be careful of is that aggregation traffic would be much lower, but other than that I think it’s a good methodology
01:37:10	Csaba:	Replying to "The one thing I thin..." / In fact this is one of the key differentiators between simulations and testnets. Scaling down works, gut interpreting results becomes challenging.
```

## MACHINE SUMMARY (forkcast notes.json / tldr.json / key_decisions.json; machine-made, not verified, may overstate or misattribute)

- tldr.json highlights/networking_p2p [00:31:27]: gossip-sub insufficient for PQ aggregates: simulations show 200–300 Mbps bandwidth spikes, 7× more bandwidth than announce-and-pull
- tldr.json highlights/networking_p2p [00:43:16]: Anton's simulation (800K validators, 16 subnets, 2 aggregators/subnet, D=4 gossip-sub): attester nodes at capacity, P99 aggregates arrive at 11.7s; local block builder P99 at 8s
- tldr.json highlights/networking_p2p [00:34:28]: Path forward: Waggle + seacast (segmented broadcast); Lighthouse has 8411 Waggle implementation; Csaba's seacast-on-Waggle implementation for Prysm running; seacast-rs (Rust) also WIP
- tldr.json highlights/networking_p2p [00:55:57]: Cross-checking simulations requested before drawing conclusions; Csaba: newer pull-based protocols give a 2–3× bandwidth reduction vs gossip-sub
- tldr.json highlights/aggregation_benchmarks [00:21:31]: Expected ~1,500 XMSS signatures/subnet at 800K validators / 16 committees; staggered aggregation (500ms apart) got early positive feedback
- tldr.json highlights/organizational [01:44:57]: Tuesday call preferred over Friday; 3 weekly calls to continue while aggregation and P2P questions remain open; Justin OOO all next week (Thanksgiving), Kev moderating
- tldr.json action_items [01:44:19]: Add configurable subnet count to config.yaml spec so devnets can simulate mainnet-sized committees with fewer validators | Justin Traglia (or next week if not completed)
- tldr.json decisions [00:36:20]: First devnet will use gossip-sub as baseline; Waggle + seacast devnet to follow once at least one client has segmented broadcast ready (targeting ~next week for Lighthouse)
- tldr.json targets [01:07:00]: Lighthouse segmented proofs broadcast (Waggle) — targeting approximately next week; Waggle+seacast devnet the week after
- notes.json "PQ Devnet-0 Status and Key Loading Bottleneck" [00:05:21]: - Barnabas ran a 1,000-validator network but observed no aggregation happening; Lighthouse (ethDreamer) stated aggregation should be implemented but has not been tested at that scale. Barnabas believes aggregation only begins above ~512 validators.
- notes.json "Sync and Spec Open Questions" [00:10:50]: - Justin Traglia countered that devnet-0 is still valuable for testing aggregation times, network propagation, and proposer proof merging even without sync.
- notes.json section "Staggered Aggregation Proposal" [00:13:43]: Justin Traglia implemented Potuz's staggered aggregation idea; 4 aggregators broadcast 500ms apart with delayed proposer inclusion.
    - Justin Traglia implemented staggered aggregations in the [PQ validator spec](https://github.com/ethereum/consensus-specs/blob/pq/specs/_features/pq/validator.md#construct-aggregate): 4 aggregators per committee stop collecting attestations and broadcast at different times, 500ms apart.
    - Proposers get an entire additional slot to merge aggregates into their block proof (min attestation-inclusion delay change).
    - Mikhail noted the table leaves about 2.4 seconds to produce an aggregate, and that staggering could also happen naturally due to varying CPU capabilities across aggregators.
    - Justin clarified the key design choice: the cutoff time for attestation collection differs per aggregator, not just the broadcast time.
    - Kamil confirmed aggregators aggregate whatever they have at the cutoff, with no threshold requirement.
    - Kev asked whether the announce-then-pull approach (sending bitlist first, nodes pull the ~300KB proof) was abandoned; Kamil said it depends on the networking protocol chosen.
    - Feedback was generally positive but acknowledged as early-stage.
- notes.json section "Networking: Gossipsub vs. Waggle/Seacast" [00:26:50]: Gossipsub is too bandwidth-heavy for large PQ aggregates; Waggle+seacast implementations are progressing in Lighthouse and Prysm.
    - Kamil's simulations show gossipsub is ~15% slower and uses ~7× more bandwidth than naive announce-and-pull for proof broadcast; bandwidth spikes of 200–300 Mbps observed for aggregation traffic alone, far exceeding EIP-7870 limits.
    - Csaba confirmed gossipsub pushes aggressively, wasting bandwidth; newer protocols using advertise-and-pull with segmented broadcasting achieve a 2–3× bandwidth reduction.
    - Waggle provides the low-level transport freeing clients from gossipsub limitations; seacast is the application-layer protocol on top defining the actual broadcast behavior.
      - Csaba has a seacast-on-waggle implementation running for Prysm, still to be checked against Prysm itself.
      - Kamil confirmed Lighthouse has an [EIP-8411](https://discord.com/channels/595666850260713488/1572297783359180801) implementation with waggle that could be ported for proof messages.
      - vlad is working on [seacast-rs](https://github.com/gattaca-com/seacast-rs) (Rust implementation) running in a fork of silver CL.
      - Anton (Mikhail's team) vibecoded a seacast implementation but got worse-than-gossipsub results; acknowledged results may be unreliable and need checking.
    - Kev pushed for speedrunning to waggle+segmented broadcasting since gossipsub is confirmed insufficient; Csaba and Kamil agreed but emphasized using gossipsub as a baseline for A/B comparison.
    - Barnabas proposed dual-stack A/B testing on devnets (run both gossipsub and waggle, expose metrics via Prometheus); Csaba clarified waggle alone is just a pipe—a protocol on top is needed.
    - Decision: first devnets will use gossipsub as baseline; waggle+seacast devnets to follow once implementations are ready (Kamil estimated Lighthouse with segmented proofs broadcast within a week, devnet the week after).
    - Barnabas expressed frustration at repeated back-and-forth on gossipsub vs. waggle and asked the networking team to make a definitive decision.
- notes.json section "Network Simulation Results (Mikhail/Anton)" [00:40:07]: Gossipsub simulation with 800K validators and D=4 shows attester nodes at bandwidth capacity; aggregates arrive P99 at 11.7s into the slot.
    - Mikhail shared Anton's simulation setup: 800K validators, 16 subnets, 2 aggregators per subnet (minimum reasonable), aggregation due at 6 seconds, attestation size ~1,200 bytes, aggregate size 200KB, gossipsub with D=4.
      - ~1,000 nodes with distribution: ~100 home/attester nodes, hundreds of supernodes, rest in between.
      - Attester nodes not subscribed to backbone; middle nodes subscribed to 1 subnet; supernodes to 2+.
    - Key findings:
      - Attester nodes receive P99 aggregates at 11.7 seconds into a slot—at bandwidth capacity, with some aggregates leaking into the next slot.
      - Local block builder nodes are fine: P99 at 8 seconds, not at capacity.
      - 3–4 seconds available for attestation receipt + aggregate computation, fitting current benchmarks but leaving CPU at capacity during aggregation.
    - Possible mitigations discussed: increase bandwidth requirements, increase CPU requirements, reduce validator count via consolidation, switch PubSub protocol, increase slot times.
      - Mikhail's personal preference: not increase bandwidth or CPU requirements, not increase slot times.
      - terence raised concern about builder attestation observation assumptions needing revisiting under PQ timing constraints.
    - Csaba noted the difference between push (gossipsub) and pull approaches has a factor of 2–3× in bandwidth; also emphasized uplink/downlink asymmetry as a tuning lever.
    - Both Mikhail/Anton and Csaba agreed to publish detailed simulation results for cross-checking; acknowledged the importance of validating each other's setups.
- notes.json section "Devnet Subnet Sizing and Measurement Methodology" [01:32:34]: Proposal to make subnet count configurable via config.yaml so smaller devnets can simulate mainnet-sized subnets; targeting devnet-1.
    - Barnabas proposed running ~10,000 validators but overriding the number of subnets (e.g., fewer than 16) to match mainnet validator-per-subnet ratios, enabling meaningful aggregation testing without massive infrastructure.
    - ethDreamer (Lighthouse) agreed this is probably the best approach for investigating aggregation times; noted the subnet count is currently derived from a formula (not a simple config), so a code modification is needed.
    - Justin Traglia volunteered to look into adding a configurable subnet count to config.yaml; if not done in time, someone else can pick it up next week.
    - Decision: save this for devnet-1; devnet-0 will launch with default parameters and smaller scale.
    - Yann cautioned that scaling down is easy but interpreting results is hard—aggregation traffic patterns differ significantly at smaller scale.
    - Csaba agreed this is a key differentiator between simulations and testnets.

