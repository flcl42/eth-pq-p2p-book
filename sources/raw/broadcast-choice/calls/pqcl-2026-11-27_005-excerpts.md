URL: https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl/2026-11-27_005
Fetched: 2026-12-02 (forkcast 495d23a)

# PQ-CL Breakout #5, 2026-11-27 (ethereum/pm #2319)

Call issue: https://github.com/ethereum/pm/issues/2319 (no agenda in issue). The Discord agenda was pasted into chat by 'Mega | ethlambda' at 00:22:28-00:22:33 (included below).

Transcript lines are verbatim from transcript_corrected.vtt (machine transcript; names and terms are often mis-heard). Each line is one VTT cue: `cue-start-time Speaker-label: text`. Each passage is under its own heading; lines between passages are omitted. Chat lines are verbatim from chat.txt (`time<TAB>name:<TAB>text`; multi-line messages joined with ` / `; emoji reactions omitted).

## Transcript excerpts (transcript_corrected.vtt)

### 00:22:03-00:23:34 Barnabas: A/B Waggle vs same spec

```text
00:22:03 Barnabas: I, I think,
00:22:06 Barnabas: Once, like, all the initial cracks are ironed out, we could actually do a bigger test.
00:22:11 Barnabas: To see if it would work in, a much larger network as well.
00:22:16 Barnabas: At some, smaller, validators as well, but just superloads.
00:22:21 Barnabas: See if we can do some rate limiting, and
00:22:27 Barnabas: And then we could, analyze if, if we could actually get it, working on gossip sub.
00:22:37 Kevaundray Wedderburn: Do any clients have any, comments on the devnet's progress, or are you blocked on anything?
00:22:47 Barnabas: We have every single CL on the devnet, as of, PQ devnet 0 and 1. Both of them have working clients, all 8 of them.
00:22:59 Barnabas: So, I'm not currently blocked on any of that.
00:23:03 Barnabas: I would… I would say if you want to start testing, Waggle, with the same spec.
00:23:09 Barnabas: as in, same spec, try to do, like, AB comparison, same amount of nodes, it doesn't need to be too big. I think that would be a more useful test.
00:23:19 Barnabas: Just to see in order of, magnitude, like… How much smaller,
00:23:24 Barnabas: How much less bandwidth, the exact same setup, produces on, Waggle.
00:23:34 Kevaundray Wedderburn: Okay, that makes sense. Yeah, we can touch on that when we go to the networking part of it.
```

### 00:46:34-01:12:20 networking: simulations, gossipsub sufficiency, jxs on partial messages/Waggle, chunking vs superset rule, network-specs repo, DC networking

```text
00:46:34 Kevaundray Wedderburn: The next part is networking.
00:46:39 Kevaundray Wedderburn: Or Barnabas has a question on disabling consolidations, I think…
00:46:47 Kevaundray Wedderburn: We should probably take that async, it seems a bit…
00:46:51 Kevaundray Wedderburn: contentious right now, and probably a lot of people haven't thought about it in detail just yet, but maybe on the next call, when Justin Traglia's here, he can take care of it.
00:47:03 Kevaundray Wedderburn: Yeah, so networking, Csaba, if you're on the call, any thoughts on, sort of, the network methodology document? And can we also get, like, an update on the blockers for your simulation?
00:47:19 Kevaundray Wedderburn: If you're on… Yeah.
00:47:21 Csaba: Yeah, so I'm just… having a tough cough. So…
00:47:27 Csaba: Yeah, the document is not steady. I had to…
00:47:31 Csaba: code and run more than, than work on that, unfortunately, a little bit. I tried to synthesize
00:47:40 Csaba: things in that, and it takes a bit more time than I was hoping for. Paddy has a copy, and we are… we will be working on that. But it's… it's not for today. On these simulations, in general,
00:47:58 Csaba: where we stand. So…
00:48:05 Csaba: From my side, I'm now learning simulations, and then the simulations can mean different things.
00:48:13 Csaba: But I'm, I'm running simulations using the, the Go codebase, and I'm learning simulations, simulating.
00:48:22 Csaba: the phases of, of the attestations and the aggregation phase, and… and I'm, I'm working on, on scaling that.
00:48:31 Csaba: And I'm also working on parameterizing it with the right parameters. So, the underlying logic is that when you are doing these studies, you have kind of
00:48:41 Csaba: For all parts of the equation.
00:48:43 Csaba: One is having the simulation framework, that you are using, and there we need changes for this simulation.
00:48:51 Csaba: Then you have, you need the protocols that you are simulating, you need to understand the traffic patterns, and, and you need the light parameters, for the, for the setting. Maybe I was skipping something.
00:49:05 Csaba: But anyway,
00:49:07 Kevaundray Wedderburn: Zooming out, let's say these simulations are done, what questions would be answered?
00:49:17 Kevaundray Wedderburn: I guess not as a… like, yeah, if you're talking to, like, a core dev, like, what questions will be answered once these simulations are finished?
00:49:24 Csaba: So,
00:49:27 Csaba: question that will be answered is if we are using, PQC as well, or if we are using, let's start with that. If we are using that, the variety which is in the specs now, does the target. So if we are using the current spec version, and we are using
00:49:45 Csaba: different networking things, including just Gossip Sub,
00:49:49 Csaba: different networking solutions, including gosip-sub, what will be the performance under happy, happy cases
00:49:59 Csaba: mainnet realistic-like, conditions.
00:50:03 Csaba: That's kind of the goal.
00:50:06 Csaba: then there are different phases to that. And then, there will be different phases after that, because we don't just have happy cases, we have non-happy cases, and…
00:50:16 Csaba: For us, it's very important to…
00:50:18 Csaba: To make sure those are, those are the… so that's kind of the…
00:50:23 Csaba: So there will be phases, but the phase that we are targeting now is, at least, but I think everyone, so I can, I can say everyone is, I guess, targeting that is, is this… having all the… the complexity of the traffic in a SLOT, included.
00:50:39 Csaba: And, in a simulation on, on the realistic,
00:50:46 Csaba: settings, main attesting settings, I'm just shamelessly using what Anton was doing, so,
00:50:53 Csaba: I might want, relying on that, so it's… we will need discussions on, like, what's not good in that, if that is something, and we should go through these steps a bit.
00:51:03 Kevaundray Wedderburn: When do we expect to sort of have these simulations?
00:51:07 Kevaundray Wedderburn: Like, it's the park.
00:51:10 Csaba: I would say, like, I could share a work-in-progress document in which I have simulations with up to 1,000 nodes, but it doesn't make too much sense because they are not reviewed and not, you would pick up wrong numbers from it.
00:51:27 Csaba: the… I would expect, in a week, we will have good syncs.
00:51:31 Csaba: just to… so to run a simulation of this size, you would need 5 hours of runtime, often, or even more. So, and then it's just one data point, and then you have to repeat it a bunch of times with different seeds and different, so that you have anything statistically relevant.
00:51:47 Csaba: So that takes lots of time, and if we make a mistake in the setup, we have to repeat it. So that's kind of the cycle which makes it slow. We can have results fast, data will just not be reliable, so…
00:52:01 Csaba: you have to handle them collect. That's the essence.
00:52:05 Kevaundray Wedderburn: Okay, and I'm guessing we're not just gonna take your simulations and then say, like, draw conclusions from this. Kamil or maybe Anton, are you guys doing something similar to, like, cross-check to make sure the numbers are correct, or something like this?
00:52:21 Kamil Salakhiev: Yeah, as far as I know, Csaba is doing simulations, I'm doing simulations, Anton is doing simulations, so yeah, we're trying to, yeah, compare everything. Yeah, I'm comparing gossip-sub, seacast, and the simplest protocol.
00:52:34 Kamil Salakhiev: And also, just announcing the pool, because that also…
00:52:38 Kamil Salakhiev: Surprisingly performing well in some of my simulations.
00:52:42 Kamil Salakhiev: So yeah, it would be great to kind of, once we have this document from Csaba, we just then maybe agree on, like, what simulation approach we're taking, and then, yeah, decide, like, okay, what's the best
00:52:55 Kamil Salakhiev: protocol would be… but yeah, I think we're talking about proofs broadcast simulation, just to be clear. It's not only large object broadcast in general.
00:53:05 Kamil Salakhiev: Right? Because, like,
00:53:07 Csaba: Yeah, yeah, yeah, broadcasts. It's mostly… so… so we can… we can do it in different ways, but, like, what I'm doing now is… is… is combining the attestation broadcast and, and the, and the…
00:53:19 Csaba: And the aggregates, into… into one simulation, so you…
00:53:23 Kamil Salakhiev: Yeah, yeah, I have these as well, so we can compare this.
00:53:26 Csaba: So, so that's the,
00:53:29 Csaba: that's kind of the setting. But then, to be realistic, we would… we will have to, like, verify how it interacts with this and that, and that will take time to just…
00:53:41 Csaba: To increase the confidence in the results.
00:53:44 Kevaundray Wedderburn: Kamil, when do you expect to have your simulations done, and is it clear that you guys are simulating roughly the same thing? Because it sounds like, Csaba's doing gossip sub.
00:53:54 Kevaundray Wedderburn: and seacast, and you're doing… it sounds like you're doing something else,
00:54:00 Kamil Salakhiev: I'm doing seacast as well, but yeah, it's, yeah, after the last two…
00:54:04 Kamil Salakhiev: call, we just, yeah, discussed that, hey, maybe we should just implement seacast and test it on a devnet, but I opened the seacast spec, it was just too huge, and I think…
00:54:15 Kamil Salakhiev: yeah, many clients, they just… I mean, not many people actually understand how it works, and yeah, we… not many people actually tested how it works, so that's what we do now. In my team, so yeah, I can share later after I finish speaking.
00:54:30 Kamil Salakhiev: Just links to my results, it seems like it's not… at least from performance perspective, and also the bandwidth, like, how much…
00:54:39 Kamil Salakhiev: it produces, I mean, how much is efficient. At least for the proofs broadcast in my setup, it was not as efficient, and there are simpler approaches where it's just more human-readable and understandable spec, and at the same time, performance is either comparable or better. So, we should just, yeah, agree…
00:54:58 Kamil Salakhiev: Like, what's, yeah, what's the cost implementation?
00:55:03 Kamil Salakhiev: What's the custom… is it a question to me? Or, I don't know.
00:55:07 Kamil Salakhiev: Yeah, it would be great to agree, yeah, the simulation methodology, and then, yeah, just, gather all together, and, yeah, decide, together with CLS, just what to actually to implement.
00:55:20 Kamil Salakhiev: Yes.
00:55:21 Kevaundray Wedderburn: Yeah, I think it would be first great to agree on what we're trying… what question we're trying to answer, then agree on the different networking stacks we're using to answer the question outside of gossip-sub, because it seems like everyone's aligned on that part.
00:55:36 Kamil Salakhiev: Yeah, you're.
00:55:36 Kevaundray Wedderburn: Like, if we have, like, a complicated seacast implementation, and then you have a simple one, it seems like
00:55:43 Kevaundray Wedderburn: We should just decide on maybe doing the complicated one and simulating with that.
00:55:47 Kevaundray Wedderburn: And then doing the simple one versus, like, one person doing complicated, another person using the simple one, because it'd be good to cross-check results between different simulation models to make sure that the results are kind of sane right.
00:56:00 Kevaundray Wedderburn: So maybe we can… Async, agree on… What networking,
00:56:09 Kevaundray Wedderburn: Stacks we're gonna, like, cross-check each other with.
00:56:13 Kevaundray Wedderburn: if we can even preliminary just do Gossip Sub, and maybe just figure out that it's not enough, like, this to me is, like, a good, at least a good, like, short milestone. It seems like you guys are coming towards the conclusion that gossip sub is not good enough.
00:56:29 Kevaundray Wedderburn: So I don't know if we need…
00:56:30 Kamil Salakhiev: Bravo Honestly, I think everyone have a conclusion that gossip-sub is not good enough.
00:56:34 Kamil Salakhiev: And, yeah, we have PQ devnet Zero, data that…
00:56:40 Kamil Salakhiev: So, at least we see some bandwidth profiles that show that we spend a lot of bandwidth on the aggregations, so we already have something to… with what we can actually compare performance of seacast or some other Waggle-based protocols.
00:56:54 Kamil Salakhiev: Yeah. We also have, like, Lighthouse fork, which I implemented, which has this proof-process protocol on top of Waggle.
00:57:02 Kamil Salakhiev: And then we have, I think Teku is also working on that. So yeah, if we really want, I mean, we can even have a devnet.
00:57:09 Kamil Salakhiev: Somewhere next week, I believe, so yeah.
00:57:12 Kamil Salakhiev: But, yeah, we'll see.
00:57:14 Kevaundray Wedderburn: Csaba, are you also agreeing with gossip-sub not being good enough?
00:57:21 Csaba: I don't have the numbers to say that at the moment. I would expect it not to be good enough. I have a version that I'm running, which is called,
00:57:30 Csaba: seacast-style 0+, because it has a strange name.
00:57:34 Csaba: It comes from the origin of Light Up, which is a gossip sub with very few modifications, no segmentation. The main thing is that it is without segmentation.
00:57:42 Csaba: And it's… it's verifying how far that would go, because those are the simple code changes. So I… I do want to verify that, those are the original gossip sub, plus this… this one.
00:57:56 Csaba: But I kind of think we will not end up using gossip-sub.
00:57:59 Kamil Salakhiev: Just to be clear, the gossip-sub as is, is not good enough from your perspective, Csaba, is it correct?
00:58:06 Csaba: No, I would have to see those numbers, so I'm not saying that. My expectation is that, but I just didn't look at the numbers yet, so…
00:58:19 Kevaundray Wedderburn: Okay, and Mikhail or Anton, have you guys done simulations to maybe answer the question as to whether gossip sub is good enough? Because it would be good to just cross off one networking stack from the list.
00:58:33 Anton Nashatyrev: In the future.
00:58:34 Csaba: Excellent.
00:58:35 Anton Nashatyrev: That's hard.
00:58:36 Csaba: I just wanted to say that.
00:58:38 Csaba: numbers are bad. Now I checked.
00:58:44 Anton Nashatyrev: Yeah, so, I did… I also did a number of simulations, and, you know, like, results, pretty controversial, so from one run to another, I just, like, made some changes, like, trying to align with Kamil's results.
00:59:00 Anton Nashatyrev: Turned out, like, different.
00:59:02 Anton Nashatyrev: options, turn out, like, we, have a little bit different, gossip sub-implementation in JVM and Rust, which, which, matters.
00:59:16 Anton Nashatyrev: To be honest, I have, like, my current numbers are not that bad for gossip sub, but, this is probably some kind of good gossip sub.
00:59:27 Anton Nashatyrev: I mean, in terms of, implementations.
00:59:31 Anton Nashatyrev: So, I wouldn't say it, like, it's, it, gossip-sub is, like, no way…
00:59:40 Anton Nashatyrev: I would love to have more tests.
00:59:44 Kevaundray Wedderburn: Okay, yeah, then we can't cross it off in this meeting, then. Someone… jxs?
00:59:52 jxs: Hello, so I'm Juong.
00:59:54 jxs: part of the Lados team. I… one of the authors of Waggle, and maintainer of gossipsub, and just to clarify.
01:00:02 jxs: if we're speaking about gossip sub baseline, it doesn't support chunking by… in the protocol itself. And as soon as you are
01:00:11 jxs: chunking the proofs, it makes sense to use a protocol that supports chunking, and there's currently two options, which is gossip-sub-partial messages, which we implemented cell deltas on, but then we moved into Waggle. So, I don't even think it makes sense to compare
01:00:27 jxs: gossip-sub-baseline, because you're doing the dissemination on top of a protocol that was not conserved for it.
01:00:38 Anton Nashatyrev: Yeah, MSA.
01:00:39 Mikhail Kalinin: Yep, sorry, go ahead and…
01:00:41 Anton Nashatyrev: The funny, the funny thing is, that,
01:00:45 Anton Nashatyrev: Chunking, that, doesn't, doesn't demonstrate,
01:00:51 Anton Nashatyrev: like, good results. So, we are, we are talking about, sending, full message.
01:01:00 Kevaundray Wedderburn: Okay, if people agree, then it means that we shouldn't be looking at gossip sub baseline, but the gossip sub that's being used, in cell-level deltas.
01:01:11 Kevaundray Wedderburn: Csaba?
01:01:14 Csaba: Yeah, so, so the… oh, I forgot what I wanted to say. The, I think we…
01:01:22 Csaba: we all agree that segmentation is removing latency, because it's, it's a known fact from networking, except under some networking conditions. It's just a store-and-forward delay, so we know that.
01:01:38 Csaba: There is still… with segmentation, you are introducing limitations, because you have to validate all the segments, and that has to… you have to modify it a bit, etc.
01:01:47 Csaba: So… so there is reason to just look at the performance. I wouldn't exclude it, because once you have the simulation framework, it's just running one more simulation, really. Just looking at also the gossip-sub-performance. It just doesn't make sense to exclude it from a study.
01:02:02 Csaba: Now, if we really miss that 5 hours of simulation done, and that's, changing between, hitting the post-quantum deadline or not, then… then I would not do it. But otherwise, it's just…
01:02:15 Csaba: a bit of a pointless debate, I have to say, that we are having here, because it's just really whether once you have the simulation framework in which you trust, until that, it doesn't make sense anyway. Once you have that in which you trust, you can just run it together with the original, and then you can just sweep
01:02:35 Csaba: the space and decide which one, and you just… it's tick boxes that you are running, basically. So that's why I'm saying it doesn't make sense from the simulation perspective. Now we can also say we are learning it out.
01:02:48 Kevaundray Wedderburn: IO, as he's hands up,
01:02:51 Kevaundray Wedderburn: Just to… sorry to cut you off, Csaba.
01:02:54 Csaba: Yeah. No, it's okay, it's okay.
01:02:56 Kevaundray Wedderburn: Mikhail?
01:02:57 Mikhail Kalinin: Yeah, I wanted to say that the segmentation… Anton mentioned that, you know, chunking the message for aggregates doesn't,
01:03:05 Mikhail Kalinin: look promising. That's… that's because, like, we have these,
01:03:11 Mikhail Kalinin: We have this rule, we have this, seen superset rule.
01:03:15 Mikhail Kalinin: Which actually means that you can discard and aggregate, which comes, like, with this, you know, less bits than what you have already seen.
01:03:26 Mikhail Kalinin: And the chunking actually makes this, you know, makes this check.
01:03:31 Mikhail Kalinin: Useless, so it makes this optimization useless.
01:03:36 Mikhail Kalinin: with… probably with the staggered aggregate propagation, this could work. Like, we chunk this first message, then the next one will come only after all these chunks are received, you can recover the message, and, you know, you can basically discard
01:03:51 Mikhail Kalinin: the next aggregate, based on that rule. Yeah, that's… that's the comment. So, it's like, yeah.
01:03:59 Mikhail Kalinin: And if… yeah, Csaba mentioned that chunking is one of the, like, improvements?
01:04:07 Mikhail Kalinin: for propagating, like, the aggregates as well, probably, I don't know. So, it might not work from the beginning, but for staggered aggregation, it could work, or there could be other optimizations
01:04:20 Mikhail Kalinin: Like Vlad was mentioning in Discord. Yeah, just comment on that.
01:04:25 Kevaundray Wedderburn: Right. I see two hands up and Csaba unmuted. I think let's move on from this. It seems like we can't make any conclusions with respect to networking at the moment, but next week, we should have, Csaba's results, and we can compare it with Kamil's results, and I guess Mikhail and Anton, by next week, you probably will also have results, which…
01:04:47 Kevaundray Wedderburn: Will allow us to nerf…
01:04:49 Kevaundray Wedderburn: baseline Gossip Sub is okay, and whether seacast plus Waggle is okay with PQ Gasper.
01:04:57 Kevaundray Wedderburn: Is that correct, or…
01:05:01 Kevaundray Wedderburn: Did I miss something? Okay.
01:05:07 Kevaundray Wedderburn: Kamil, it might be good for you to just, like, or you, Anton, and Mikhail and Csaba to maybe confer together, and then…
01:05:15 Kevaundray Wedderburn: like, have some results that, maybe we can all, interpret, because you have your results there, and then Csaba has a different, like, format and stuff like this. But could we have that by next week, or is that,
01:05:30 Kamil Salakhiev: Not by Monday, I would say.
01:05:33 Csaba: Except for that is the…
01:05:35 Csaba: The thing is, yeah, pushing numbers just… it doesn't make sense, I think, in this stage, because we are in the phase where… well, those numbers will… will just change because you find another in your simulation frame, whether calling the protocol implementation that you have, or, it's just…
01:05:53 Kevaundray Wedderburn: Yeah, this is less about pushing numbers, it's more about…
01:05:57 Kevaundray Wedderburn: can we have confidence in the numbers we push by next week? Like, if the simulations are done, can you guys, like, confirm and get confidence?
01:06:07 Csaba: Yeah, I don't think we can have confidence by Monday,
01:06:10 Csaba: Because confidence comes from costly viewing each other's work, and there's just not that many days until Monday, so…
01:06:19 Csaba: Yeah, that's why I would…
01:06:21 Kevaundray Wedderburn: but not Monday, let's just say next week, Friday, is that,
01:06:25 Csaba: Yeah, I would keep that as a target, and then if we are ready before, which I think we'll be, it's fine, but, you know, let's not over-promise.
01:06:35 Kevaundray Wedderburn: Okay, yeah, it'd be good to know what the blockers for this are, like, on the way, because…
01:06:40 Kevaundray Wedderburn: I think these numbers, or at least whatever conclusions we can draw from them, are pretty important.
01:06:48 Csaba: I think that's the blocker that is important, and thus we need to take care in just reviewing details, and you have to review the details. I was posting one example.
01:07:00 Csaba: which I don't want to go into too much, but it changes a lot how you simulate the link below it, and it's just 30% of difference between two simulators.
01:07:10 Csaba: We have to look at…
01:07:12 Kevaundray Wedderburn: Okay, makes sense. Yeah, I guess if you guys can confer, together, I guess also jxs…
01:07:21 Kevaundray Wedderburn: such that there's sort of a unified view on, like, what makes sense. That would be great. If we can do that by Friday, I guess, that would be good.
01:07:30 Kevaundray Wedderburn: Which would mean your simulations would need to be done by, like, Tuesday or Wednesday or something like this.
01:07:37 Kevaundray Wedderburn: If that sounds reasonable as, like, a tentative deadline, then… Yeah, let's try that.
01:07:43 Kevaundray Wedderburn: Yeah, I'm just.
01:07:44 Kamil Salakhiev: really briefly, I'm saying that, yeah, it should not only come from… I mean, decisions should not only come from numbers, as Csaba was saying, but yeah, we also should, like, consider implementation complexity at the end of the day, so everyone can understand what they actually implement. So, yeah, we'll see it.
01:08:00 Kevaundray Wedderburn: I agree. I think implementation complexity is, like, one thing, but we also just need to know, like, is it even viable? So maybe once we have that, then we can sort of go into stuff like implementation complexity.
01:08:13 Kevaundray Wedderburn: But if Friday next week sounds good, then…
01:08:16 Kevaundray Wedderburn: Let's keep it as that.
01:08:20 Kevaundray Wedderburn: Mikhail, maybe we'll skip over the question that I had. It was just on if you had more information, regards to networking with decoupled Consensus. The reason I was asking it was because
01:08:35 Kevaundray Wedderburn: we… if we freeze leanVM, we want to know that it's workable with DC, but I think this seems like…
01:08:42 Kevaundray Wedderburn: A given, right?
01:08:44 Kevaundray Wedderburn: Like, with the current leanVM numbers, it probably just works with DC.
01:08:49 Kevaundray Wedderburn: Or is that assumption?
01:08:51 Mikhail Kalinin: Yeah, so I would pass the first part of the question, what's with DC networking to Yann.
01:08:58 Mikhail Kalinin: Or Sukun, if he is on the call. But for the second part, I think, you're saying we want to freeze the VM, like, you're saying, basically, that we are stopped working on the optimizations, right, and use it as is?
01:09:14 Mikhail Kalinin: Oh, okay, I see. So, alright, I don't know…
01:09:18 Mikhail Kalinin: Yeah, I see why it could make it, but it would be great to keep working on it, you know, it's kind of, like, sounds to me more of an ongoing work, but, you know, if that's the final numbers.
01:09:32 Mikhail Kalinin: I think, at least in the coupled Consensus, we have,
01:09:37 Mikhail Kalinin: more room to… more… more capabilities to work around those numbers than in PQ Gasper. That's what I can see here.
01:09:45 Kevaundray Wedderburn: Okay, makes sense.
01:09:49 Kevaundray Wedderburn: That's all of networking.
01:09:54 Kevaundray Wedderburn: Are there, sorry, no, it's not. There is a new repository that I created, and I think, maybe moving forward, it would be good to start putting specs for networking in one place, or at least open up an issue on that repository. I know, Csaba, you mentioned Felix had a…
01:10:13 Kevaundray Wedderburn: A rapper that… he…
01:10:17 Kevaundray Wedderburn: sent in the P2P networking channel. I think Felix as well about this other repository, it's just called Network Specs on the Ethereum repository. It would be good to just, yeah, start
01:10:28 Kevaundray Wedderburn: Start having a canonical place where the specs are, even if it's just pointing to another place.
01:10:35 Csaba: Yeah, that's absolutely part of the plan. That's why we were setting it up, and it was a long-running, like, missing thing, with ERC at different places, and the Consensus pack, and…
01:10:51 Csaba: I can respect linking to these in very strange ways, so…
01:10:56 Csaba: It's, that's what we are fixing now. It's, again, just…
01:11:00 Csaba: We want to fix it well.
01:11:02 Csaba: So… Takes a bit of time.
01:11:06 Kevaundray Wedderburn: Okay, yeah, thanks. Yeah, if you open up an issue here, just to say where do Waggle specs, like, are, or Kamil maybe you can say where your, seacast specs are, and Csaba, you can say where your seacast specs are, just so everything is in, sort of, one place.
01:11:22 Kevaundray Wedderburn: And then when Felix migrates everything over to here, then…
01:11:26 Kevaundray Wedderburn: Okay, where your simplified seacast-looking thing is, I don't know what it is, yeah.
01:11:31 Kevaundray Wedderburn: But yeah, okay, cool.
01:11:35 Kevaundray Wedderburn: the miscellaneous items… oh, somebody put their hands up, Mikhail?
01:11:41 Mikhail Kalinin: Yeah, I just wanted to, back to Pete.
01:11:45 Mikhail Kalinin: DC network, and if Yann wants to share more about that thing.
01:11:53 Yann Vonlanthen: Oh, thanks. No, I don't have much right now, maybe we can go into the next week's call. But, yeah, I would just also, like, concur with what your point, like, I think
01:12:04 Yann Vonlanthen: Because we can pipeline, I think…
01:12:07 Yann Vonlanthen: the networking… like, I think the aggregation on leanVM itself is less likely to be a…
01:12:12 Yann Vonlanthen: the bottleneck, I think it should be…
01:12:15 Yann Vonlanthen: It should still be on networking, so yeah, I'm not worried about leanVM.
01:12:20 Kevaundray Wedderburn: Okay, thanks, Simon.
```

### 01:14:24-01:15:06 Francesco Risitano: what leanVM performance is needed

```text
01:14:24 Kevaundray Wedderburn: The… Francesco?
01:14:29 Francesco Risitano (Tau): Yeah, just in terms of the simulations, I was wondering if we could structure the question to be, what performance do we need from leanVM?
01:14:40 Francesco Risitano (Tau): to have these various different regimes be practical for PQ Gasper, or, you know, DC.
01:14:48 Francesco Risitano (Tau): Etc, as opposed to just taking,
01:14:52 Francesco Risitano (Tau): like, leanVM as a fixed, with fixed performance. Maybe there's potential that some performance can be squeezed, and
01:15:01 Francesco Risitano (Tau): It just gives us more potential to consider the options.
01:15:06 Kevaundray Wedderburn: Okay, yeah, we can talk about it async. You can maybe ping Csaba or Kamil and Anton.
```

### 01:16:03-01:26:42 next devnet: segmented broadcast of proofs; SEACAST vs Kamil's protocol; 'this CFI'

```text
01:16:03 Barnabas: Maybe we can try to scope out the next step there?
01:16:07 Barnabas: What big changes do we want in them?
01:16:11 Kevaundray Wedderburn: It seems like nothing at the moment. It more seems like we just need the networking to be done
01:16:21 Kevaundray Wedderburn: Or these simulations to be,
01:16:24 Kevaundray Wedderburn: Yeah, sort of done for us to see what to do next.
01:16:28 Barnabas: I mean, sure, but, like, we could, already maybe do the devnet with, seacast, and the devnet with, Waggle, do some analysis on them, instead of just relying on simulations, we could actually run them physically.
01:16:44 Barnabas: See how they perform in, like, a real demo scenario, get everybody to implement.
01:16:52 Barnabas: One or the other, like, we don't need every client to implement both,
01:16:56 Barnabas: But I think it would be good to have every single client implement at least one of them.
01:17:01 Barnabas: So that we can have, like, different implementations, by different clients, and then we could, like,
01:17:08 Barnabas: aggregate the result of… of those runs, and yeah, just have a… have a network up, that has similar load as devnet1.
01:17:17 Barnabas: It's the number of keys and everything.
01:17:22 Kevaundray Wedderburn: Yeah, I see a lot of people thumbs up that, okay, that sounds good. So then, should it be a devnet that does seacast plus Waggle?
01:17:32 Barnabas: Like, I am not sure where the implementation stands, from the different clients, so maybe the CL clients can chime in. Which one did they look into, like…
01:17:46 Barnabas: Which one would they prefer to do?
01:17:57 Kevaundray Wedderburn: I believe we only have a Rust version and the Go version of seacast, but…
01:18:04 Kevaundray Wedderburn: Teku is implementing this early next week.
01:18:08 Kevaundray Wedderburn: So maybe we just do seacast plus Waggle.
01:18:15 Kamil Salakhiev: seacast is not a one thing.
01:18:18 Kamil Salakhiev: In the car.
01:18:20 Kamil Salakhiev: seacast is not on top of Waggle, as far as I know, so it's just a bit confusing when it sounds like seacast plus Waggle.
01:18:29 Kamil Salakhiev: If you mean seacast on top of Waggle, there is no such thing, as I understand, correct me if I'm wrong.
01:18:35 Csaba: That's only specified, but not yet implemented. So that's what I was doing now, is basically de facto-ing the implementation so that the
01:18:44 Csaba: the Waggle port is easy, but it's not yet implemented. It is specified.
01:18:51 Kevaundray Wedderburn: Okay, vlad,
01:18:56 vlad: So, so what is implemented is seacast over gossip.
01:19:00 vlad: Which is implemented in Silver, and I believe in Prysm also. So that is testable, or soon testable.
01:19:09 Csaba: Yeah.
01:19:09 vlad: And I think there's another pair of clients that can be tested, which is the Waggle.
01:19:14 Kamil Salakhiev: We don't have proof broadcast for seacast in Prysm.
01:19:21 vlad: Yeah.
01:19:21 Kevaundray Wedderburn: Fair.
01:19:22 Kevaundray Wedderburn: Could we just say seacast plus, Waggle… Sorry, seacast on top of gossip?
01:19:29 Kevaundray Wedderburn: Just because it's probably the easiest thing, from where we are right now. At least it's what everyone else has implemented.
01:19:38 Kamil Salakhiev: Yeah, I don't want to make this music too long, but yeah, that means we need fork gossip to actually implement this thing.
01:19:44 Kamil Salakhiev: And that's… I don't think we… everyone agree… would be agreed on.
01:19:52 Kamil Salakhiev: Sorry, it's a bit confusing. Yeah, we need to resolve that somewhere early next week, yeah.
01:20:01 Kevaundray Wedderburn: Okay, maybe, vlad, you could implement seacast plus on top of gossip, and then we just get numbers for that, and then Kamil, it seems like you have seacast
01:20:11 Kevaundray Wedderburn: in Lighthouse on time.
01:20:12 vlad: But I have to…
01:20:13 Kamil Salakhiev: No, I don't have seacast, okay, just saying, I never implemented seacast protocol. It's maybe a subset of seacast protocol. We can call it seacast Superlight Kamil version.
01:20:24 Kevaundray Wedderburn: Right, so you have segmented broadcasting, let's just call it that, on top of cost.
01:20:29 Kamil Salakhiev: Yes, okay, on top of Waggle, yes.
01:20:32 Kevaundray Wedderburn: Oh, God.
01:20:35 Kevaundray Wedderburn: Okay, and what does Prysm have? Is it seacast on top of gossip?
01:20:44 Csaba: So what is implanted today is, what was implemented yesterday was seacast on top of, gossip.
01:20:50 Csaba: What happened between yesterday and today is that, now it's easy to… so there are four defined bindings, and now it's easy to… to just make a binding. And one possible binding is the… is the Waggle. And that was… the goal of that was so that we can also have the seacast on Waggle. It's not in code as of today.
01:21:08 Kamil Salakhiev: But this CFI is for execution payload, it's not for proofs broadcast, right?
01:21:13 Csaba: It is for proof keys as well. Yeah, it's post-execution period, it's… it's…
01:21:17 Kamil Salakhiev: But currently, it's only for execution payload.
01:21:20 Kevaundray Wedderburn: Okay, so we… I think what we can do then is… what we have, or let's just say what we're trying to test is segmented broadcasting on top of Gossip. So, Vlad is doing it with seacast on top of gossip.
01:21:32 Kevaundray Wedderburn: Kamil you're doing it with this, like, seacast light slash simple thing on top of gossip, and Csaba, it seems that you already have it on top of Gossip, and you're trying to implement it on top of Waggle. But it seems like on top of Gossip, segmented broadcasting, we can test this in the next devnet, right?
01:21:48 Csaba: Yeah, yeah, and it's just got to sub, so it's, like, not… no one has to implement nothing new.
01:21:54 Csaba: So that, well, no, it's the bindings which have to change, but it's, it's a custom gossip.
01:22:00 Kevaundray Wedderburn: Okay, great. That seems like the easiest thing to move forward with.
01:22:05 Kevaundray Wedderburn: Yeah, so let's maybe just add that to the next devnet, is that okay, Barnabas?
01:22:12 Barnabas: I have no idea, what are we adding to the next abducts Right.
01:22:17 Kevaundray Wedderburn: let's just say segmented broad… segmented broadcasting on top of gossip, and then Csaba, Kamil, and Vlad can sort of agree on
01:22:27 Kevaundray Wedderburn: Whatever implementation it is.
01:22:30 Barnabas: But what are we segmenting? Like, the execution payload, or just the… proofs.
01:22:36 Kevaundray Wedderburn: Just to prove, we don't need to do anything with the payload right now, right?
01:22:44 Kevaundray Wedderburn: Okay, so… yeah, maybe we do that, sorry.
01:22:51 Barnabas: So this is… this is going to be very, very small scope change, right? Just the aggregation proofs are going to go into an alternative P2P stack, and everything else stays on gossip-sub.
01:23:03 Barnabas: That's the only one thing we want.
01:23:07 Kevaundray Wedderburn: Yeah, so it's… yeah, exactly, so it should be a small chain… well, I don't know if it's small, but…
01:23:12 Kevaundray Wedderburn: Yeah.
01:23:20 Kevaundray Wedderburn: Is that okay with you folks? And then Vlad, Csaba, and Kamil, maybe you guys can agree on what the segmented broadcasting protocol is, given… if we want multi-client, devnet?
01:23:34 Kamil Salakhiev: Yes, but also it would be helpful to get some input from clients as well.
01:23:37 Kamil Salakhiev: Because at the end of the day, they should be implemented. But yeah, we have all the… we can do this next week, and yeah, we will invite everyone. Yeah. We also have P2P calls next week, so…
01:23:48 Kamil Salakhiev: People…
01:23:49 Kevaundray Wedderburn: can just agree on some protocol. I don't know if clients really care right now. It's like, can we just have, like, segmented broadcasting? Like, if you can just agree on one of them?
01:24:00 Kamil Salakhiev: I think they will care, to be honest.
01:24:02 Kevaundray Wedderburn: Like, not in the initial, like, we're just trying to figure out if…
01:24:06 Kevaundray Wedderburn: Like, if this is even viable, or what the performance diff is.
01:24:10 Kevaundray Wedderburn: Like, maybe in the long term, but right now, it's like, we're just looking at broadcasting and seeing how it affects, like, proof propagation.
01:24:17 Kevaundray Wedderburn: So if you guys can maybe just get something that's the same, and then we just integrate it in the client's…
01:24:31 Kamil Salakhiev: Yeah, let's agree. Let's agree that we agree on something next week.
01:24:38 Kevaundray Wedderburn: Could we agree on something today? I mean, async today? Like, it seems like we just need to say, is it seacast? Is it seacast Lite?
01:24:46 Kevaundray Wedderburn: Not in the call, but could we somewhat, like, post a message in the Discord just to agree on, like, what protocol we're gonna be putting in the next devnet?
01:25:02 vlad: Thanks, honey.
01:25:03 vlad: We can, we can…
01:25:06 vlad: have more than one devnet. I mean, we could try more than one thing as well.
01:25:09 vlad: Right?
01:25:11 Kevaundray Wedderburn: Yeah, if we want sort of a multi-client devnet, I think we'd need to agree on, like, one protocol, but we can also have multiple devnets.
01:25:19 vlad: I think as it stands, there are two different pairs of clients that implement Somewhat different things.
01:25:26 vlad: So you could have devnets of…
01:25:28 vlad: Silver Prysm, and then Lighthouse Teku doing different things. You can compare them. I mean, it's not exactly…
01:25:34 vlad: Apples for apples, but it's… Reasonable, and then we can…
01:25:40 vlad: So I think that's… that's pretty much ready.
01:25:43 vlad: And then we can converge on.
01:25:47 vlad: Yeah, so the confusion is there are two… tracks were formed, I guess.
01:25:54 vlad: Whoop.
01:25:55 vlad: For reasons, and one of them is… is seacast over gossip, and the other is Kamil's, approach for the, segmented broadcast.
01:26:05 vlad: And there are two different pairs of clients on each track.
01:26:08 vlad: But we could test them both, presumably.
01:26:13 Kevaundray Wedderburn: Right, okay, let's take this async,
01:26:19 Kevaundray Wedderburn: Because this… yeah, it seems like…
01:26:22 Kevaundray Wedderburn: Yeah, it feels like we just need to agree on the protocols we're testing.
01:26:26 Kevaundray Wedderburn: I don't really understand why there's so many of them with different combinations, but if we want to test the different combinations, we can also do that as well. I don't think it's, like, we don't need to spend more time on the call about this.
01:26:42 Kevaundray Wedderburn: Okay, cool. If there's nothing else, and yeah, we're all fine with removing the Friday call, then I think the next call will be on Tuesday. This will be with Justin Traglia, so I'll be, back in the audience, just chilling with you folks.
```

## Chat excerpts (chat.txt)

```text
00:22:32	Mega | ethlambda:	Replying to "Can you copy&paste r..." / Staking contracts / Traglia, Barnabas and jsign to pick a launch target for the pre-registry contract (four months out, or once the signature scheme is final) so audits can be planned. / Start the other staking contracts in parallel: a new deposit contract and an update to 8205. Consolidations and exits need no new contract (cc sjors). / Networking: General / cskiraly to give feedback on the network methodology doc and blockers for the simulations and PoCs. / Kamil to update on the simpler Seacast version and explain why it's being considered. / Proposal to limit experiments to GossipSub vs Seacast + Waggle. / Request for an issue in ethereum/network-specs tracking where each spec item stands. / Networking: DC / m.kalinin to share any news on DC networking and whether the leanVM numbers to be frozen also work with DC.
00:22:33	Mega | ethlambda:	Replying to "Can you copy&paste r..." / Misc / Manu and Gotti to confirm whether the new ERC PR was reviewed, and yorick to give feedback. / Discuss what's blocking the Gasper vs DC decision. DC would be needed if an aggregator role is required (depends on leanVM performance) or if 64 STARK proofs can't propagate in 6s (depends on simulations). / Proposal to remove the Friday call.
00:54:58	vlad:	what seacast impl?
00:58:21	Yann Vonlanthen:	Some simulations I ran that point to gossipsub not being not good enough for Gasper: https://github.com/yannvon/dc-networking/blob/main/posts/pq-gasper-on-gossipsub.md
00:59:31	Mikhail Kalinin:	"numbers are too bad" to consider Gossipsub or not too bad?
01:00:00	Mikhail Kalinin:	Replying to ""numbers are too bad..." / cc @Csaba
01:03:58	vlad:	have this check in silver / seacast - aggregates use 40% less bandwidth vs. gossip
01:04:17	vlad:	Replying to "have this check in..." / this = superset check on chunks
01:04:32	Kamil Salakhiev:	Replying to "have this check in s..." / announce and pull has even less bandwidth🙂
01:05:04	Mikhail Kalinin:	Replying to "have this check in s..." / no latency increase?
01:05:04	Kamil Salakhiev:	my proofs broadcast simulations results https://kamilsa.github.io/leansim/reports/proof-propagation-report.html
01:06:53	jxs:	Gossipsub doesn't support stagger sending in the protocol, Waggle does
01:07:41	Boma:	Are we going to still run Waggle and SEACAST devnet. Cc @Kamil Salakhiev @Kevaundray Wedderburn
01:08:30	jxs:	but we are discussing different layer protocols, waggle builds on top libp2p's multistream-select, just like gossipsub. / From what I understand from seacast, it's a collection of chunking and erasure coding techniques that  build on top of one of the other two protocols
01:09:52	Francesco Risitano (Tau):	Can we reverse the question and ask what numbers do we need from leanVM to have high confidence in PQ Gasper working
01:10:15	Tom Wambsgans:	Replying to "Can we reverse the q..." / agree
01:10:54	Kamil Salakhiev:	Replying to "Are we going to stil..." / we should have teku and LH interop next week implementing fast proofs broadcast (not seacast). If we want we can have devnet.
01:11:04	Kevaundray Wedderburn:	Link: https://github.com/ethereum/network-specs
01:11:25	Kamil Salakhiev:	I don’t have seacast spec🙂
01:11:30	Kamil Salakhiev:	Replying to "I don’t have seacast..." / my spec is this https://notes.ethereum.org/@kamilsa/rk_I4TMJme
01:11:38	Kamil Salakhiev:	Replying to "I don’t have seacast..." / I need name for this🙂
01:11:50	Kamil Salakhiev:	Replying to "I don’t have seacast..." / open to suggestions
01:17:21	Kamil Salakhiev:	we should have LH and Teku implementing fast proof broadcast early next week
01:17:57	vlad:	seacast on gossip impls in silver and prysm
01:18:13	Barnabas:	Replying to "seacast on gossip im..." / can you rebase on devnet 1 ?
01:19:29	Tom Wambsgans:	for recursion we would need 10% improvement (doable) to get such number on the NUC 14 pro, 4 cores (see https://leanvm.org/ ). For XMSS we would need a 2x, which we can get either by 1) less DVT friendliness, or 2) add caching + pre-aggregation of the of the top-layer (more complexity)
01:21:46	Pablo | Lambda:	In ethlambda we are testing Payload Dissemination via Waggle
01:21:46	vlad:	seacast over gossip for envelopes + aggregates is implemented in silver and prysm
01:23:38	Barnabas:	Replying to "In ethlambda we are ..." / you should be testing proofs tho not execution payload
01:23:55	Barnabas:	I think clients are confused in to what they need to implement
01:24:23	raxhvl:	Replying to "I don’t have seac..." / Woof - Waggle Proof
01:24:41	Csaba:	Replying to "I think clients are ..." / That’s why doing studies before devnets makes sense in some version of the world ;-)
01:25:02	Csaba:	Replying to "I think clients are ..." / But we do have Silver and Prysm running in Kurtosis
01:25:42	jxs:	Prysm also has waggle implementation done by Sukun
01:25:44	Kamil Salakhiev:	Replying to "I don’t have seacast..." / love it. Lets call it woof
01:26:07	Barnabas:	Can we have all these networking impl on top of devnet 1 spec not devnet 0 spec please
01:26:22	jxs:	if we are segmenting/chunking, it doesn't make sense to use Gossipsub, Gossipsub was created for full messages
01:26:26	Barnabas:	Replying to "Prysm also has waggl..." / is it on top of devnet 1 spec?
```

## MACHINE SUMMARY (forkcast notes.json / tldr.json / key_decisions.json; machine-made, not verified, may overstate or misattribute)

- tldr.json highlights/devnet_status [00:23:03]: Barnabas proposes AB comparison with Waggle at same node count as devnet-1 to measure bandwidth reduction
- tldr.json highlights/staking_contracts [00:44:08]: Voluntary exits moving to EL: same message semantics as current voluntary exits, triggered via contract rather than CL P2P
- tldr.json highlights/networking_simulations [00:49:17]: Simulations (Csaba, Kamil, Anton) aim to answer: does current spec work on mainnet-realistic conditions via gossip-sub and alternatives?
- tldr.json highlights/networking_simulations [00:55:36]: Kamil and Csaba expect the gossipsub baseline to be insufficient, but Anton's numbers were not that bad, so it is not ruled out yet; Kamil's simulations show simpler segmented-broadcast approaches comparable to or better than seacast
- tldr.json highlights/networking_simulations [01:25:55]: Two implementation tracks exist: seacast over gossip (Silver + Prysm) and segmented broadcast over Waggle (Lighthouse + Teku); proposal to run separate devnets for each and compare proof propagation
- tldr.json action_items [01:04:47]: Csaba, Kamil, Anton, and jxs to cross-validate simulation results and publish unified findings by Friday next week | Csaba / Kamil Salakhiev / Anton Nashatyrev
- tldr.json action_items [01:21:22]: Networking teams (Vlad, Kamil, Csaba) to agree async today on which segmented-broadcast protocol to test in next devnet | vlad / Kamil Salakhiev / Csaba
- tldr.json decisions [01:22:51]: Next devnet will add segmented broadcasting of aggregation proofs on top of the devnet-1 spec, everything else staying on gossipsub; which protocol(s), and whether to run one devnet per track, to be agreed async
- tldr.json targets [01:05:51]: Cross-validated networking simulation results — Friday (next week)
- tldr.json targets [01:17:21]: Lighthouse + Teku fast proof-broadcast interop — early next week
- notes.json "leanVM Performance and Freezing" [00:24:31]: - Yann Vonlanthen noted that due to pipelining, aggregation performance on leanVM itself is unlikely to be the bottleneck in DC; networking is more likely the constraint.
- notes.json section "Networking Simulations and Protocol Comparisons" [00:47:03]: Three independent simulation efforts are underway comparing GossipSub, seacast, and simpler segmented broadcasting; confident cross-checked results targeted for Friday next week.
    - Csaba is running simulations using the Go codebase, simulating attestation and aggregation phases with mainnet-realistic parameters, with work-in-progress runs of up to 1,000 nodes.
      - Each simulation run takes ~5 hours; multiple runs with different seeds needed for statistical significance.
      - Work-in-progress results exist but are not reviewed; confident results targeted for end of next week (Friday).
      - Running the GossipSub baseline and a lightly modified GossipSub variant without segmentation.
      - Csaba checked numbers during the call and confirmed GossipSub baseline numbers "are bad."
    - Kamil is running parallel simulations comparing GossipSub, seacast, and a simpler announce-and-pull protocol.
      - Announce-and-pull surprisingly performed well in some simulations.
      - Has proof broadcast simulation results published at a [report page](https://kamilsa.github.io/leansim/reports/proof-propagation-report.html).
      - Found seacast spec too large and not widely understood; simpler approaches showed comparable or better performance.
      - Has Lighthouse fork implementing proof broadcast protocol on top of Waggle; Teku also working on it.
      - Lighthouse and Teku interop on fast proof broadcast expected early next week.
    - Anton also ran simulations with somewhat controversial results differing across runs.
      - Found JVM and Rust GossipSub implementations differ in ways that matter for results.
      - Current GossipSub numbers "not that bad" but acknowledges this may reflect an optimized GossipSub variant.
    - Yann shared simulations pointing to GossipSub not being good enough for PQ Gasper: [write-up](https://github.com/yannvon/dc-networking/blob/main/posts/pq-gasper-on-gossipsub.md).
    - jxs (Waggle co-author, GossipSub maintainer) noted GossipSub doesn't support chunking in-protocol; once you chunk proofs, a chunking-aware protocol (Waggle or GossipSub partial messages) is more appropriate.
    - Mikhail noted that chunking undermines the "seen superset" optimization for aggregates (discarding aggregates with fewer bits than already seen), though staggered aggregate propagation could mitigate this.
    - Vlad reported seacast over GossipSub for envelopes and aggregates is implemented in Silver and Prysm; aggregates use ~40% less bandwidth vs. plain GossipSub.
      - Some latency increase with superset check on chunks.
    - Agreement that simulation methodology needs alignment before drawing conclusions; 30% differences observed between simulators due to link-layer modeling differences.
    - Target: simulation results with cross-checked confidence by Friday next week; simulations need to be done by Tuesday/Wednesday.
    - Francesco Risitano (Tau) suggested framing the question as "what leanVM performance do we need" for each regime rather than taking leanVM as fixed.
- notes.json section "Network Specs Repository" [01:09:54]: New ethereum/network-specs repository created as a canonical location for networking specifications; teams asked to file issues pointing to their specs.
    - Kevaundray created a new repository: [ethereum/network-specs](https://github.com/ethereum/network-specs).
    - Purpose: centralize networking specs that are currently scattered across ERCs, consensus specs, and various notes.
    - Csaba confirmed this is a long-planned fix; they want to do it properly, which takes time.
    - Teams asked to open issues in the repo pointing to where their protocol specs live (Waggle, Kamil's protocol, seacast variants).
    - Felix is expected to migrate additional content to the repo.
- notes.json section "Networking Devnet Planning" [01:16:03]: Two parallel devnet tracks proposed: Silver/Prysm testing seacast-over-GossipSub, and Lighthouse/Teku testing Kamil's segmented broadcast protocol over Waggle.
    - Barnabas proposed running devnets with segmented broadcasting protocols for A/B comparison against GossipSub baseline, using the same node count and validator setup.
    - Current implementation landscape:
      - Silver and Prysm: seacast over GossipSub implemented (for envelopes and aggregates, not proof broadcast specifically in Prysm).
      - Lighthouse and Teku: implementing Kamil's fast proof broadcast protocol ([spec](https://notes.ethereum.org/@kamilsa/rk_I4TMJme)), expected early next week.
      - ethlambda: testing payload dissemination via Waggle.
      - Prysm also has a Waggle implementation (by Sukun), but not for proofs.
    - Kamil clarified seacast is not built on top of Waggle; his protocol is distinct and needs a name ("Woof" jokingly proposed).
    - Csaba noted seacast-over-Waggle is specified but not yet implemented; seacast-over-GossipSub is implemented.
    - Vlad suggested running two separate devnets: Silver/Prysm pair and Lighthouse/Teku pair, each testing their respective protocol, then comparing results.
    - Barnabas requested all networking implementations be rebased on devnet 1 spec (not devnet 0).
    - Barnabas confirmed scope: only aggregation proofs go through alternative P2P stack; everything else stays on GossipSub.
    - Barnabas noted client confusion about what exactly to implement; Csaba commented that studies before devnets would have helped.
    - Agreed to add segmented broadcasting of aggregation proofs to the next devnet; which protocol(s), and whether to run one devnet per track, to be settled async and on next week's P2P call.
    - Kamil emphasized implementation complexity should factor into protocol decisions alongside performance numbers.

