URL: https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl/2026-12-01_006
Fetched: 2026-12-02 (forkcast 495d23a)

# PQ-CL Breakout #6, 2026-12-01 (ethereum/pm #2321)

Call issue: https://github.com/ethereum/pm/issues/2321. Pre-call ethDreamer comment (verbatim excerpt): 'I propose making these two items part of the next PQ devnet so we can better assess PQ-Gasper's viability at mainnet scale: - Rotating committee geometries (consensus-specs PR 5879) [...] - Common client measurements (github.com/ethDreamer/pq-measurement-spec) [...] We should agree on the questions and measurements before adding further features, so each devnet produces evidence that guides the next step.'

Transcript lines are verbatim from transcript_corrected.vtt (machine transcript; names and terms are often mis-heard). Each line is one VTT cue: `cue-start-time Speaker-label: text`. Each passage is under its own heading; lines between passages are omitted. Chat lines are verbatim from chat.txt (`time<TAB>name:<TAB>text`; multi-line messages joined with ` / `; emoji reactions omitted).

## Transcript excerpts (transcript_corrected.vtt)

### 00:07:19-00:15:48 Mark: measurement spec, rotating geometries, gossipsub baseline first

```text
00:07:19 Mikhail Kalinin: Yeah, I wanted to ask if we, did, any… sort of mark.
00:07:30 ethDreamer (Mark): Sorry, I just… I saw a notification that Potuz needs a link, but I don't know where you… oh, there it is.
00:07:36 ethDreamer (Mark): He's joining us.
00:07:37 Mikhail Kalinin: Okay, so, yeah, my question is that, we have, staggered aggregator propagation in this, network.
00:07:48 Mikhail Kalinin: In this devnet, right?
00:07:51 Justin Traglia: Yes, we do.
00:07:51 Mikhail Kalinin: So…
00:07:52 Mikhail Kalinin: Did we get any measurements of how is that performing? And also, did we… do we have any measurements on the aggregation?
00:08:02 Mikhail Kalinin: like… any of these kind of information that we got already from this devnet.
00:08:14 Justin Traglia: So we…
00:08:15 ethDreamer (Mark): We… We have some.
00:08:19 ethDreamer (Mark): But, like… not the level that I think we need.
00:08:26 ethDreamer (Mark): I mean, this is kind of the whole…
00:08:29 ethDreamer (Mark): thing I kind of wanted to discuss.
00:08:33 ethDreamer (Mark): because I've been… I've been working with Sam…
00:08:36 ethDreamer (Mark): To, like, improve our measurement strategy, and even just quantify our measurement strategy.
00:08:42 ethDreamer (Mark): I've been… like…
00:08:46 ethDreamer (Mark): looking at all the… all the data that we have so far, we have a lot from, like, Xatu already, but, like, there's holes, that are being addressed. I have a proposal out. I put it on the, like, agenda for this call for the things that I think clients should be measuring.
00:09:03 ethDreamer (Mark): And, like, it's a spec that, like, anyone can just point their agent at and get all the…
00:09:11 ethDreamer (Mark): you know, get all your nodes to measure things. My understanding is there should be…
00:09:18 ethDreamer (Mark): like, we should have the capacity to ingest… to actually, like, instrument every client. And once we do that, we can measure things like, like, actual propagation time of messages, because normally…
00:09:32 ethDreamer (Mark): like, Xatu's instrumented so that you just…
00:09:36 ethDreamer (Mark): have, I don't know, a subset of nodes on the network that is…
00:09:42 ethDreamer (Mark): Observing messages, and you can tell between maybe the first node to see something, and the last node to see something, you can get a rough measurement of latency, but we can actually, like, instrument every node on the network, and we know exactly when nodes published a message, and we know when nodes saw it, so we can get much more accurate measurements.
00:10:00 ethDreamer (Mark): We can trace, like,
00:10:07 ethDreamer (Mark): participation, basically, through the network with these changes. And…
00:10:15 ethDreamer (Mark): Oh, good, Prysm has it now,
00:10:18 ethDreamer (Mark): Yeah, I… I think, ideally, every client should do this. I think I… one thing I…
00:10:23 ethDreamer (Mark): I do want to say is, like, we should remember what we're doing here. The whole point of all of these devnets is to get accurate measurements and try to project to mainnet as best we can. We're essentially doing, like, more accurate versions of these simulation studies.
00:10:42 ethDreamer (Mark): That, other networking teams and stuff are trying to do, but the problem with those simulation studies is they're not real clients.
00:10:49 ethDreamer (Mark): And we talk a lot about how we can accelerate Ethereum development with AI, and, like, this is a very clear-cut example. Running these devnets, getting these measurements is exactly where, like, we can just
00:11:02 ethDreamer (Mark): like, throw things in clients, get measurements, get much more accurate results, and we never could do that before. So, like, I think we should really adopt this strategy of, like.
00:11:13 ethDreamer (Mark): like,
00:11:15 ethDreamer (Mark): adding these measurements in, and there's… there's… and just… and just running the devnets and getting… getting the results, and then analyzing the results. Another thing…
00:11:27 ethDreamer (Mark): That's on the list is… There's…
00:11:33 ethDreamer (Mark): Committee geometry changes, like, basically the number of, like, signers per committee and the number of committees per slot, all of that is dependent usually on the number of validators in a network.
00:11:45 ethDreamer (Mark): And…
00:11:48 ethDreamer (Mark): we don't really want to run, like, a mainnet-sized devnet, just given how expensive that is. So, we can…
00:11:57 ethDreamer (Mark): Force manipulate these geometries.
00:12:00 ethDreamer (Mark): Locally, and that will do things like, for example, if we do…
00:12:04 ethDreamer (Mark): Like, a low number of signers per committee, but high committees per slot, then we're gonna be stressing bandwidth, and, like, just…
00:12:11 ethDreamer (Mark): like, message validation. If we do high numbers of signers, but low committees per slot, then we're stressing, proving times. So…
00:12:25 ethDreamer (Mark): the other proposal that I have in here is to just set an array of these geometries, so that we can have a single dev net, and we could get, like, say, 4 measurements out of that.
00:12:36 ethDreamer (Mark): And the network will just cycle through these geometries while we continuously get measurements. The reason to do that is, like, you can have a single devnet, and now you've run, like, 4 different geometry experiments, and you can see exactly not just the extremes, but how things change and scale between the extremes, and it just makes getting the measurements much easier.
00:12:56 ethDreamer (Mark): And then, let's say we do…
00:13:01 ethDreamer (Mark): Let's say, like, there's a lot of,
00:13:03 ethDreamer (Mark): there's, like, a lot of proposals to do networking changes here. I think the first, the very first thing that we need to do on the next devnet is actually just get a baseline measurement with gossipsub.
00:13:14 ethDreamer (Mark): And then… with these, like, geometry experiments running, because we'll have 4 data points with gossipsub.
00:13:21 ethDreamer (Mark): then we can change something, say we add Waggle or whatever, we'll do it again, we'll get another 4 measurements with Waggle, then say we add seacast, we'll do it again, and, like, we just keep getting…
00:13:34 ethDreamer (Mark): all of these, and we could see exactly what the… what these changes, actually… how they improve the network. And we can tell if, like, the juice is worth the squeeze, because
00:13:44 ethDreamer (Mark): It's really hard to go off just simulation measurements, and it, like.
00:13:49 ethDreamer (Mark): in my opinion, this is the whole point of the devnet, so… That's my spiel.
00:13:57 ethDreamer (Mark): you know, it just doesn't… it doesn't take a lot of work to put these in, because you could just have your AI agent do it, and not stress too much, because none of this is going to be production code. This is all for instrumentation and measurement.
00:14:11 Justin Traglia: Yep. Thank you, Mark. Mikhail?
00:14:15 Mikhail Kalinin: My question, one of my questions is, will we be able to reliably,
00:14:23 Mikhail Kalinin: scale the result that we get from this 23-node devnet onto the mainnet scale, in terms of bandwidths.
00:14:31 ethDreamer (Mark): I think we need at least, 6 times the size devnet. Like, we need a 65,000 validator devnet in order to even measure the…
00:14:41 ethDreamer (Mark): The 2,048 slots.
00:14:43 ethDreamer (Mark): signers per committee that we have on Mainnet.
00:14:47 ethDreamer (Mark): And then we can take the…
00:14:51 ethDreamer (Mark): Like, we have… we'll have an experiment with 16…
00:14:56 ethDreamer (Mark): committees per slot, and we'll have an experiment with the signers, same number of signers per slot, but we won't have both at the same time like Mainnet will. But measuring those two lets us see those two extremes.
00:15:10 ethDreamer (Mark): And, we can run, like, nodes that, for example, like.
00:15:16 ethDreamer (Mark): they will merge… like, we can kind of simulate the mainnet-style merging by merging multiple slots. Like, we could take 16 slots and try to measure the merge time.
00:15:28 ethDreamer (Mark): Of merging all of those in a row, like.
00:15:32 ethDreamer (Mark): But that… I think that's, like, our best strategy to try to… to measure those stresses. Can we simulate mainnet exactly? No, but I think this, like, we need to do the experiment that we're talking about to get as close as we can.
00:15:48 Mikhail Kalinin: yeah, thanks for that.
```

### 00:19:45-00:25:29 Csaba on devnets vs simulations

```text
00:19:45 Csaba: Yeah, so the… I really like this kind of experiment control and observability,
00:19:53 Csaba: I just want to emphasize that it's not going against the simulations. They still complement each other.
00:20:01 Csaba: it's just different phases of observation, so… But yeah, let's, I'm also, as I said, I'm working on a document, to kind of more of a methodology, which will start the way I like it, or I see it, but obviously, ideally, it will be something shared.
00:20:19 Csaba: And not just my view, so I hope we can merge views, at one point. I'm just a bit delayed with that.
00:20:26 Csaba: So, yeah, fully.
00:20:28 Csaba: is favorable.
00:20:36 Justin Traglia: Okay, I'd be curious to hear…
00:20:39 Justin Traglia: from other clients, if we should do what Mark's proposal is.
00:20:43 Justin Traglia: So the rotating committee geometries and the common client measurements.
00:20:49 Justin Traglia: It seems like there's pretty strong support for this.
00:20:52 Justin Traglia: We could, probably get this in within a few days, and have pq-devnet-2 on Thursday or Friday.
00:21:00 Justin Traglia: And start getting this information.
00:21:08 ethDreamer (Mark): Yeah, like, I've been working with Sam to, like, kind of update the Xatu's,
00:21:15 ethDreamer (Mark): infrastructure so that we can expose these measurements. He… this morning, he…
00:21:21 ethDreamer (Mark): said that Xatu is updated and ready,
00:21:25 ethDreamer (Mark): for at least those changes, there's a couple of other changes that, like, are just gonna make joins easier,
00:21:34 ethDreamer (Mark): with other Xatu data?
00:21:36 ethDreamer (Mark): But… So…
00:21:40 ethDreamer (Mark): it's like, yeah, what I'm trying to do is get all of the measurement infrastructure in place on devnet 1, and ideally the clients would implement the two PRs.
00:21:51 ethDreamer (Mark): And then we could just…
00:21:52 ethDreamer (Mark): we can verify that all the measurement infrastructure is working, and we can get all of the data that we want, and then the next, ideally, the next devnet, we start rotating committees with all the infrastructure in place, and we just grab the data.
00:22:10 Justin Traglia: Probably.
00:22:14 Csaba: Yeah, I just wanted to say that this is still…
00:22:17 Csaba: quite an expansive way of exploring strategies, so… Yeah, just in general.
00:22:25 Csaba: I've seen the question from… who was it, Mikhail, I think?
00:22:30 Csaba: I just don't think…
00:22:33 Csaba: until there's many things moving, I think, so we should, we should use this to… to…
00:22:42 Csaba: I don't know, client implementation incompatibilities, and, and, and inefficiencies, and… And validate.
00:22:52 Csaba: Our understanding of how these things work.
00:22:57 Csaba: But usually this kind of tooling is not really good to just, like, explore bigger…
00:23:05 Csaba: strategy questions, like optimal aggregation strategy, and so on and so forth, because they easily
00:23:12 Csaba: Explored into a place where you have to do lots and lots of lots of things.
00:23:17 Csaba: That's on the, on the simulation side. There is also the, the,
00:23:22 Csaba: The curative side of things, I still think,
00:23:28 Csaba: devnets are sometimes used for things which could be used, tested in local on a single machine, where you just do interop testing with a few nodes, and that would be good.
00:23:40 Csaba: If our clients would do that and not try to do that on the bigger networks.
00:23:46 Csaba: I think that's more for the vibe-coded clients, that they should do it. The established ones, I think, are doing it. But it's important to have these kind of small setups which you can run on your own. You can run the other nodes as well, and just iron out those things, which then make things fall on larger tests.
00:24:18 Justin Traglia: Okay, I really would like to come to a decision on if we should do these for the next devnet.
00:24:23 Justin Traglia: And the measurements for the current devnet.
00:24:27 Justin Traglia: Is there anyone that's against this?
00:24:31 Csaba: I'm just against over, like, depending on the number of nodes, how much you can extrapolate from it is always a question. So, if you are speaking of a few nodes, you can have as many validators as you want, it's still just a few nodes, and the network is pretty much, determined by that.
00:24:50 Csaba: The home nodes, the whole network composition is… It's quite complex, so…
00:24:55 Csaba: I'm not sure we are capturing all the details, but that doesn't mean make it irrelevant or not important to do, it's just we should be careful with the interpretation.
00:25:06 ethDreamer (Mark): I will say one of the other…
00:25:10 ethDreamer (Mark): things, I'm pretty sure it's in the measurements, I'll have to check, but since we can kind of trace participation as it propagates, like, the staggered… we'll have a much better visibility into the staggered,
00:25:21 ethDreamer (Mark): attestation strategy, and, like, how much…
00:25:26 ethDreamer (Mark): Like, extra participation you get by waiting.
00:25:29 ethDreamer (Mark): I just want to point that out, because I saw Potuz was talking about it, and…
```

### 00:27:49-00:30:07 small-devnet/simulation matching; Waggle/SEACAST comparison devnets

```text
00:27:49 Justin Traglia: Csaba?
00:27:51 Csaba: Just one more point I forgot to add,
00:27:54 Csaba: because for the large-scale still simulation is the best what you have, I think. But there is this technique, which you usually do, is that you run this small devnet,
00:28:05 Csaba: And then you make sure your simulation is match… simulating the same scenario in small is matching the small devnet results, which are the Consult results.
00:28:13 Csaba: And it's kind of a much more proof of the two being matching than trying to match simulation numbers on mainnet. Or, in other words, the simulation… how much are the simulations telling about mainnet is… will be the same
00:28:30 Csaba: as how much…
00:28:32 Csaba: the devnet setup scaled to large would tell about mainnet, but we just cannot scale the devnet setup too large.
00:28:40 Csaba: So… so it's just, yeah, how these things come together is… in that it's a… it's a good place to… to have this.
00:28:48 Csaba: these consort experiments on devnet automated.
00:28:59 ethDreamer (Mark): what was I gonna say? The other thing is, like…
00:29:05 ethDreamer (Mark): I had designed some of the measurements so that, like, if we end up doing… like, I know a lot of the networking guys want to do a lot of those changes, like, whether it's Waggle or seacast or whatever.
00:29:17 ethDreamer (Mark): I don't know… Like… like…
00:29:23 ethDreamer (Mark): this… this is designed to be a good baseline of gossipsub as well.
00:29:30 ethDreamer (Mark): and then to get multiple data points with gossipsub, with the rotating committees, the idea, I thought, was, if we then do things like Waggle, we get the same multiple data points, but…
00:29:43 ethDreamer (Mark): The… like, would there be reservations about running another 64,000, you know, K… sized.
00:29:53 ethDreamer (Mark): devnet with those things.
00:29:57 ethDreamer (Mark): To try to have the measurements be the same, basically.
00:30:04 ethDreamer (Mark): Like, or…
00:30:07 ethDreamer (Mark): Like, if we run 65,000 validators, is that, like, kind of something we only want to do once because it's expensive?
```

### 00:31:52-00:34:21 same-scale devnet with gossipsub then 'something else'

```text
00:31:52 Kamil Salakhiev: It's how many nodes?
00:31:55 Kamil Salakhiev: Sorry, if I missed…
00:31:56 ethDreamer (Mark): If we took the same density of what we have on the current network, it's 130.
00:32:02 ethDreamer (Mark): If we just, like.
00:32:06 Barnabas: No, no, no, we would want to do some, home node style nodes, also.
00:32:13 Barnabas: So I'm thinking about 80% of the stake would be with super nodes, 20% of the stake would be with the home node types.
00:32:20 ethDreamer (Mark): Well, the…
00:32:21 Barnabas: runner.
00:32:22 ethDreamer (Mark): fine, but can we instrument the home nodes as well? Like… Yeah, yeah. The environment?
00:32:27 Barnabas: Yeah, we do. So they are… they have fewer cores, they have fewer RAM, they will have a bandwidth limit as well.
00:32:35 Barnabas: We already do this on all the EVM nets.
00:32:41 ethDreamer (Mark): And then… What was the question?
00:32:49 ethDreamer (Mark): No, that sounds good.
00:32:54 ethDreamer (Mark): Yeah.
00:32:59 ethDreamer (Mark): Yeah, I can't remember what I was gonna ask.
00:33:06 Justin Traglia: Logistically, this might happen, like, next week, correct?
00:33:10 Justin Traglia: We should try to get everything working on devnet1 first this week. That's the plan.
00:33:15 Barnabas: I think we could aim to do it by Friday.
00:33:20 Barnabas: But then again, Friday is not very good, because then nobody's looking at the data, and if you want to just run for, like, 2 days, then…
00:33:28 Barnabas: Fair enough.
00:33:29 Justin Traglia: It might be better.
00:33:29 Barnabas: Triple News.
00:33:30 Justin Traglia: Monday and Tuesday, or Tuesday and Wednesday of next week.
00:33:35 Barnabas: Yeah.
00:33:38 Barnabas: off next Monday, so maybe we can do it Tuesday or Wednesday.
00:33:42 Justin Traglia: Yeah, that would be fine.
00:33:45 Kamil Salakhiev: And we can do, like, one devnet with just gossipsub, and then another, the same scale, with something else, right?
00:33:55 Kamil Salakhiev: So, say, yeah. Okay, good.
00:33:58 ethDreamer (Mark): Yeah, I mean, that's also why I wanted the rotating committees, because it changes things like bandwidth and stuff, so that, like, you get actually a better comparison of the two networking stacks.
00:34:21 Justin Traglia: Okay, I think we're all on the same page here. Any last questions on this topic? I would like to move on to some more networking things.
```

### 00:35:46-00:57:07 Waggle/SEACAST/WOOF/announce-and-pull update; Potuz on cost of changing stack; gossipsub simulations

```text
00:35:46 Justin Traglia: Okay, thanks.
00:35:48 Justin Traglia: Moving on, is there someone from the networking team that could give us an update on, like, Waggle, seacast, and that whole debate, and if we even need this?
00:36:03 Csaba: Can you repeat the question?
00:36:06 Justin Traglia: Is there any update on Waggle on seacast?
00:36:10 Justin Traglia: I have more numbers.
00:36:12 Kamil Salakhiev: Yeah.
00:36:13 Csaba: That's so cool.
00:36:14 Csaba: That is now the two implementations of, of seacast over Waggle,
00:36:22 Csaba: in, placement in silver. The…
00:36:28 Csaba: Those are running on devnets. There are also simulation numbers.
00:36:32 Csaba: If… if the zinc list seems to work well, I can publish the… the results.
00:36:43 Kamil Salakhiev: Yeah, we're also running the simulations, I think, yeah, on our side, so I think it's me, Anton, and some, maybe other people. Yeah, honestly, it seems, at least for me, for now, like, with staggering approach, when we do simulations, even announce and pull works good enough.
00:36:59 Kamil Salakhiev: And, performance of, Waggle.
00:37:03 Kamil Salakhiev: is almost the same, so… And obviously, like, from bandwidth consumption perspective, yeah, announce and pull was the best.
00:37:09 Kamil Salakhiev: Yeah, honestly, I still think, like, for now, yeah, I tentatively said that, like, announce and pull might be actually even the best approach, but yeah, maybe I would just confirm for…
00:37:23 Kamil Salakhiev: Yeah, work a bit more for another day to get precise.
00:37:27 Csaba: So…
00:37:28 Kamil Salakhiev: Numbers.
00:37:32 Justin Traglia: vlad?
00:37:35 vlad: Oh, hi, yeah, so just on the announce and pull, I was… I mean.
00:37:41 vlad: I've been doing some local testing, so a big caveat is just local testing.
00:37:45 vlad: But it's… I think announce and pull the latency is…
00:37:49 vlad: It's a lot worse, and it gets worse the more hops you have.
00:37:53 vlad: I don't know, I think there's definitely a trade-off. I mean, it definitely reduces bandwidth use dramatically compared to gossip.
00:38:00 vlad: like, you know, 50% to 80% less, in my tests, but I think the latency cost is…
00:38:07 vlad: Shouldn't be just ignored, I don't think.
00:38:10 Kamil Salakhiev: Yeah, latency was the same as EF with Waggle, that's what I'm saying.
00:38:14 Kamil Salakhiev: So, if we run, like, large-scale simulations, at least, okay, we can… I don't want to, like, debate how exactly we measure things, but yeah, in my setup, with 4K nodes, like, with close to mainnet distribution of validators per node, and, like, basically… But before.
00:38:33 Csaba: Before going into this, what do you mean is the same? Do you have a seacast implementation?
00:38:39 Kamil Salakhiev: Oh, I did seacast, it was slower, but yeah, we… but yeah, I don't wanna, like… don't quote me on that, like, yeah, I will let you or someone else to implement.
00:38:47 Csaba: But I don't want to, but if you're saying,
00:38:51 Kamil Salakhiev: Yeah, yeah, I was not… let's say I dropped a comparison with seacast, like, no proper…
00:38:55 Potuz: Is the diameter about 3?
00:38:58 Kamil Salakhiev: Diameter? No, it's not 3. No, it's not 3.
00:39:01 Potuz: Well…
00:39:02 Kamil Salakhiev: So, actually, like, how do we measure the diameter? Because, like, with announce and pull, yeah, we basically announce to every peer, to every connection. It's, like, not… not like we have mesh or something. It's, yeah, we say we have 50 peers in… connected to us, and, with, like, 4K nodes, how big is the enter? I don't know, do the math.
00:39:20 Potuz: So, you're doing 50 nodes, so each node of the fork, and it's 50 nodes, like, uniformly random?
00:39:31 Kamil Salakhiev: I think so, yes, uniformly random, yeah.
00:39:35 Kamil Salakhiev: So, it's 4K nodes, and yeah.
00:39:39 Potuz: I would… I'm a bit surprised. I would have agreed with Vlad. I mean, the TTL is about, like, 200 milliseconds per hop.
00:39:48 Potuz: And you're getting a diameter that I would suspect that is larger than what mainnet has.
00:39:55 Potuz: Think about this.
00:39:57 Kamil Salakhiev: Yeah, well, the thing is, like, yeah, we have lots of these large objects, and yeah, it seems like with congestion, congestion really plays a role here, because once we enable staggering, we start receiving the very first proof much sooner than, like, when we received the first proof per committee.
00:40:16 Kamil Salakhiev: When we did not have that, and…
00:40:19 Kamil Salakhiev: Yeah, it's also, like, a bit of, like, a question, what exactly do we want to optimize for? Because, like, yeah, we had these discussions before, but, like, if we really, really want to, like, optimize for every peer to have at least one proof per committee.
00:40:34 Kamil Salakhiev: Yeah, then…
00:40:36 Kamil Salakhiev: Doing something like, chunking and everything, yeah, makes a lot of sense, with some tweaks, like,
00:40:42 Kamil Salakhiev: Yeah, then we can get results better than announce and pull.
00:40:46 Kamil Salakhiev: But yeah, otherwise, the difference between announce and pull and just simple segmentation with Waggle, it's not big.
00:40:57 Kamil Salakhiev: Like, if we just wait for all four peers to be arrived.
00:41:01 Kamil Salakhiev: Yep.
00:41:04 Justin Traglia: October.
00:41:05 Kamil Salakhiev: August, more concrete results, yeah, because I'm still… it's still just, yeah, I have, like, my local results, yeah.
00:41:13 Kamil Salakhiev: Oblating them a bit.
00:41:15 Csaba: So, yeah, I think we just don't have the simulations which are con… Confronting the two.
00:41:21 Csaba: One thing I just wanted to highlight is that,
00:41:25 Csaba: In seacast, we do have a parameter which is telling you how much you push and pull, so… and there are also tunings on that, so, it's… it's…
00:41:34 Csaba: Just… doesn't mean that you have simulated one something that, Is… it's…
00:41:43 Csaba: how to say it, that it's relevant. But, but let's see.
00:41:51 Justin Traglia: Do you have your hand raised?
00:41:54 Kevaundray Wedderburn: Yeah, so I just want to confirm that we're testing 3 different protocols, Announce and pull, a Woof, which is over Waggle for proofs, and then seacast over Waggle.
00:42:07 Kevaundray Wedderburn: And then, Kamil you're testing announce and pull.
00:42:12 Kevaundray Wedderburn: And Woof and Csaba and Vlad, you're testing seacast, over Waggle.
00:42:20 Kamil Salakhiev: Yeah, from my side, it's right.
00:42:22 Kamil Salakhiev: Yeah.
00:42:24 Kevaundray Wedderburn: And are we doing simulations for announce and pull, or are we testing those in devnets?
00:42:32 Kamil Salakhiev: No, we're just doing simulations now.
00:42:34 Kamil Salakhiev: Yeah, we have to finish with simulations, then have a spec, and yeah, once we have clients, we can start doing it.
00:42:42 Kevaundray Wedderburn: And for Woof, we're doing simulations, and for seacast, we're also doing simulations.
00:42:48 Csaba: So for seacast, we have a spec, which have parameters we can obviously tune, but we…
00:42:54 Csaba: We run it with one parameterization, and we can run it with different parameters, and we can run it in… I mean, the push-pull thing is not something that we just invented, that it can be done. It's one of the parameters that we can tune. It is…
00:43:11 Csaba: specified, and we have implementations. That's kind of a…
00:43:15 Csaba: a small difference, that we are not trying to invent one new way of doing it, because it was invented already to do this. So, yeah, but, it's…
00:43:26 Kevaundray Wedderburn: And when are these simulations gonna be done? Just thinking about when we're gonna have enough information to start making some decisions?
00:43:35 Csaba: Yeah, I think on… on…
00:43:36 Csaba: last Thursday or Friday, I said one week, there are also partial results already. I just don't like publishing partial results, because they tend to be non-relevant in many cases, and that just makes things discussion.
00:43:53 Csaba: harder if you… if you compare, but you're not compelling to the other thing, and then you're sure, but it's not… not… not right. It's just not, like, it's just not a good way of progressing.
00:44:05 Kevaundray Wedderburn: Okay, so seacast over Waggle, we're still expecting, let's say, Friday or by the next, call to have, results. And then Woof, which is also over Waggle, Kamil, I guess we're expecting results…
00:44:20 Kevaundray Wedderburn: Soon, TM?
00:44:23 Kamil Salakhiev: I mean, we have measurements and everything. Yeah, I think, what I don't have is, like, proper write-up about announce and pull. That's the only thing missing. And then, yeah, we have to, like, have…
00:44:34 Kamil Salakhiev: Proper comparison of all three in some single document, maybe to have a decision, that would be good.
00:44:40 Kamil Salakhiev: Would be great to collaborate with Csaba, maybe, and Vlad, to kind of agree on, like, what exactly they set up, where we're testing things.
00:44:48 Kamil Salakhiev: Yeah.
00:44:50 Kevaundray Wedderburn: Okay, so does that mean Csaba needs to, also test Woof?
00:44:54 Kevaundray Wedderburn: To cross-check your… your work?
00:44:57 Kamil Salakhiev: I don't know, I'm… Yeah, we can do this, I don't mind.
00:45:03 Csaba: Yeah, I think it would be good if we manage to cost-check each other's, because that just gives more confidence, because there's the implementation, there's so many moving pieces, which, one would say on a devnet you don't have those, but you do have those, because you have 10 implementations, each one with.
00:45:18 Kamil Salakhiev: Perfect.
00:45:19 Csaba: adults and resources. We have all these things to add on out.
00:45:24 Csaba: Yeah, let's…
00:45:24 Kamil Salakhiev: Maybe I agree on, yeah, we all, like, we share a spec for all three things in some single place, and then, yeah, maybe in some PQCL or PQ networking channel on Discord, and then, yeah, that's kind of, like, the thing that we…
00:45:39 Kamil Salakhiev: be testing.
00:45:41 Csaba: I also have set a scenario document, which I… which is based on Anton's, things, so, I wanted to share that.
00:45:48 Csaba: managed to do it because our course was running low late, but then we can also think on the scenarios, and then we just try to simulate the whole… the same thing, and…
00:46:01 Csaba: See if… if they are not matching.
00:46:03 Kevaundray Wedderburn: Right, and when do we think we can have this?
00:46:06 Kevaundray Wedderburn: M…
00:46:08 Kamil Salakhiev: I think we can have spec at least… well, we have spec for Woof, we need spec for announce and pull, I would project early morning tomorrow,
00:46:19 Kamil Salakhiev: Yep.
00:46:20 Kevaundray Wedderburn: Do we need the specs first before you guys cross-check your, sort of, simulations, or do we do the cross-checking first and write the specs after?
00:46:28 Csaba: It's hard to… and implement without a spec. That's… that is that little detail that…
00:46:35 Kamil Salakhiev: here.
00:46:36 Csaba: That's why… We can compare names before, but not protocols, and that's why we prefer to have specs.
00:46:44 Kevaundray Wedderburn: Okay, so can we get the cross-checking…
00:46:48 Kevaundray Wedderburn: And confidence in the results by next call, or do we need more time?
00:46:54 Kevaundray Wedderburn: Including the specs.
00:46:56 Csaba: I think first,
00:46:59 Csaba: Things we can have, by next call, and then confidence will be come… will come in the call after that.
00:47:07 Kevaundray Wedderburn: Okay.
00:47:08 Csaba: That's how I would expect things.
00:47:11 Kevaundray Wedderburn: Okay, makes sense. Right, so I guess we can't make any sort of decisions now, but we should also have the network methodology doc.
00:47:21 Kevaundray Wedderburn: By the end of this week, or maybe the next call as well.
00:47:27 Csaba: I'd say, I'd say for the next call,
00:47:30 Csaba: End of week is absolutely possible. Next call is… should be… I hope.
00:47:36 Kevaundray Wedderburn: Okay, thanks.
00:47:40 Justin Traglia: Boma?
00:47:42 Boma: Yeah, sorry, I wanted to ask if there's, like, a client implementation on Woof?
00:47:47 Boma: to interact with.
00:47:51 Kamil Salakhiev: Yeah, there is Lighthouse.
00:47:53 Kamil Salakhiev: Range, I can show…
00:47:56 Boma: It's still on pq-devnet-0, so I'm talking about, devnet 1.
00:48:01 Kamil Salakhiev: Yeah, it's on devnet 1.
00:48:10 Kamil Salakhiev: Yeah, I'll just share it. Yeah, I'll share it in the meantime.
00:48:21 Justin Traglia: photos.
00:48:23 Potuz: Yeah, so what are the three things that we need to compare on the networking stack? One is Announce and pull, the other one is, seacast, then, each one of them, well, seacast, I guess, is over something else, but Announce and pull can be both gossipsub or Waggle.
00:48:40 Kamil Salakhiev: It would better be Waggle, because with, gossip… well, no, no, we cannot do this with gossipsub. Well, we can, but, you know, it would be ugly.
00:48:49 Potuz: I understand that you guys…
00:48:51 Potuz: You guys want to have Waggle, and that it's… everything is very ugly because what's up.
00:48:59 Potuz: And we have the simulations with both.
00:49:01 Kamil Salakhiev: No, we cannot have with gossip… I mean, I think we had a consensus on the last call that we are not doing gossipsub, if I'm not mistaken, because, like, everyone agrees that it fits very poorly here.
00:49:12 Kamil Salakhiev: We cannot really do… well, correct me, but yeah, it would be very…
00:49:15 Potuz: But, so, are we agreeing that it fits very poorly without having the simulations, with and without?
00:49:20 Kamil Salakhiev: gossipsub is very poorly suited for the announce and pull.
00:49:24 Kamil Salakhiev: we should rather just do request-response protocol on top of libp2p if we want to do announce and pull, but there we have, like, the redundant multistream-select step, which gives, like, one RTT. With Waggle, we do not have this, and that gives…
00:49:40 Kamil Salakhiev: Some benefits.
00:49:41 Potuz: I, I, I, I understand that…
00:49:44 Potuz: But still, I mean, if there's only 3 hops, then…
00:49:49 Potuz: paying one RTT and keeping the stack that is already on clients is something that we might want to go with, so that's why I'm asking whether we can have the simulations with and without.
00:49:59 Kamil Salakhiev: We can just, yeah, we can, I would just say, maybe not with, like, gossipsub, but just request-response protocol.
00:50:06 Kamil Salakhiev: If everyone is fine with additional RTT.
00:50:09 Kamil Salakhiev: Then we can do without Waggle as well, yeah.
00:50:12 Potuz: I actually think that it's better to have
00:50:15 Potuz: like, what are the actual trade-offs? It's… we gain something on networking, but on the other side, we can gain of, like, testing time and deploying time on clients. Changing this networking stack is something that it takes a very long time to test, and…
00:50:33 Potuz: It's even hard to test without an actual dev net. Well, an actual testnet.
00:50:43 Csaba: Just one correction on what you said,
00:50:45 Csaba: So seacast has… has bindings, to… to work on top of Waggle.
00:50:52 Csaba: to work on top of the P2P streams, but also to work on top of gossipsub. The gossipsub binding has compromises, that's, mapped out.
00:51:01 Csaba: the…
00:51:02 Csaba: one of the compromises, to do a good binding is that DAS gosip-sub as the protocol, the gossipsub implementation center is the gossipsub APIs, and we need, things added in the API and underlying…
00:51:16 Csaba: changing interpretation to have a good binding. But, otherwise, it is still on top of gossipsub.
00:51:25 Csaba: these compromises.
00:51:27 Csaba: it comes with that. So, I mean, the best binding we have on top of natively on QUIC.
00:51:32 Csaba: than does,
00:51:34 Csaba: a level where we are on top of Waggle, our libp2p streams, and then there's a level where we are on top of gossipsub.
00:51:41 Potuz: I guess the only point I'm making is that Teku took several years to change their networking stack. They haven't still deployed. Things that we had agreed to deprecate several years ago haven't been deprecated yet.
00:52:00 Potuz: we had something similar with Nimbus over QUIC, and, I don't know, Yamux, for how long we wanted to get rid of. These things take time.
00:52:11 Potuz: And I'm pretty sure that if we're going to change the networking stack, it's going to be probably the
00:52:16 Potuz: On the engineering part, it's going to be the worst part to test and to deploy.
00:52:21 Potuz: So if…
00:52:22 Potuz: If… if we are going to do this, then it would be good to have the actual numbers as to justifying why we're going to do this.
00:52:35 Justin Traglia: Yep, I totally agree.
00:52:37 Justin Traglia: I feel like we should try to come to a decision on this as soon as possible as well. I feel like the networking
00:52:42 Justin Traglia: component.
00:52:43 Justin Traglia: It's critical to almost everything.
00:52:47 Justin Traglia: Any other discussions on this before we're moving on?
00:52:59 Barnabas: Did we have any simulations whether the current gossipsub could handle this?
00:53:05 Csaba: Yeah, and.
00:53:06 Barnabas: Not good.
00:53:07 Barnabas: I mean…
00:53:08 Csaba: In my simulations, it's not really handling it,
00:53:15 Barnabas: Well, that's not really… I mean, like, if you would remove… if you would remove this account…
00:53:21 Csaba: It means that without changes to the protocol, the, the lower tile, nodes, which are sitting on, on weak links, are, are suffering. So, home nodes and, and those, gossipsub is just not
00:53:34 Csaba: Too friendly to those. So, then we could introduce gossipsub changes.
00:53:41 Csaba: And we could, we could go that way,
00:53:44 Csaba: We can insert bigger changes, but gossipsub as it is defined today, in my simulations, is not making it,
00:53:52 Csaba: And then it, once you have problems in a slot, it is overflowing into the next slot, and then it makes the next slot even worse, so it's not making it and not recovered link.
00:54:03 Csaba: There's the…
00:54:04 Barnabas: How many validators are you testing this with, by the way?
00:54:07 Csaba: Can you repeat this?
00:54:09 Barnabas: How many validators are you testing it with?
00:54:12 Csaba: It was, Anton Sinadio, it… I have to check the numbers, I think 800,000 or something.
00:54:21 Barnabas: Right, because I think we can…
00:54:24 Barnabas: We can really push now to, like, have a big reduction in the Validator count on mainnet.
00:54:32 Barnabas: I know that we can probably not calculate with, like, 100K, but, I would aim to actually push mainnet towards 100K.
00:54:40 Barnabas: By, like, end of next year.
00:54:45 Csaba: Yeah, it depends a bit on timelines.
00:54:48 Csaba: We can define the… once we have the simulations, we can… changing that permit at 100,000 won't be the… the difficult part.
00:55:01 Justin Traglia: Will, pq-devnet-2 provide more information on whether or not gossip is feasible? Yes.
00:55:09 ethDreamer (Mark): That's the whole point of pq-devnet-2. That's why, like, this is… I felt exactly the same way, and I was just like, we need to get measurements well before we just start changing everything, because we'll have no idea, like, if it's necessary, if we don't get the measurements first.
00:55:24 Justin Traglia: Yep.
00:55:26 Justin Traglia: I would… yeah.
00:55:27 Justin Traglia: like Potuz and Mark are saying, like, only change.
00:55:31 Justin Traglia: Like, drastic changes to networking, if they're necessary.
00:55:36 Justin Traglia: Yeah, let's do pq-devnet-2 as soon as possible.
00:55:42 Justin Traglia: Vlad?
00:55:45 vlad: Sorry, I missed the beginning of the meeting, so I don't know if…
00:55:48 vlad: this was already covered, but for pq-devnet-2,
00:55:52 vlad: What exactly would be measured? And…
00:55:56 vlad: It seems that if you have all the nodes, like, in data centers with excellent bandwidth, then perhaps you don't.
00:56:02 vlad: Get the results.
00:56:04 vlad: we might need.
00:56:06 vlad: I was just wondering if there's a…
00:56:07 vlad: Anyone had any idea how to test, like, the… home staker nodes in that environment.
00:56:15 ethDreamer (Mark): there's… I mean, there's a spec out for, like, the measurements that are being added,
00:56:21 ethDreamer (Mark): For this, a lot of them have to do with, like, more robust measurements around attestations. We're gonna be measuring proving times and merging times and that stuff, but then there's just, like, there's already a whole suite of measurements that Xatu measures as is, and so, like, a lot of them are just kind of filling the gaps between what we
00:56:41 ethDreamer (Mark): like, already have, and… and, like, there's still changes to the infrastructure that needs to happen over the coming days so that we can properly join things from different sources, and, like, kind of derive some data. And so, like, yeah, I'm… that… that's… that's kind of what I'm working on, but there's a whole lot of,
00:57:02 ethDreamer (Mark): Whole lot of them. Yeah.
00:57:07 vlad: Okay, cool.
```

### 01:07:34-01:07:51 XMSS key layers vs networking issues with larger signatures

```text
01:07:34 Justin Traglia: What is our deadline for…
01:07:36 Justin Traglia: coming to a decision on this. Like, is this urgent, or, like…
01:07:40 Justin Traglia: Later down the line, if we… if there's, like, networking issues with the larger signatures.
01:07:45 Justin Traglia: We would then decide to do the non-DVT-friendly one.
01:07:49 Justin Traglia: Ert.
01:07:51 Justin Traglia: I'm just curious if there's a deadline.
```

### 01:11:50-01:14:12 Gasper vs DC deadline; Barnabas: relaunch with three stacks; WOOF/announce-and-pull same codebase

```text
01:11:50 Justin Traglia: Kev?
01:11:54 Kevaundray Wedderburn: Maybe not a… maybe more of a holistic question, as in…
01:12:00 Kevaundray Wedderburn: when do we think we want to make a decision on PQ Gasper and PQDC, or do you think we should still just hold off until…
01:12:08 Kevaundray Wedderburn: We have more networking information.
01:12:12 Justin Traglia: Great question.
01:12:13 ethDreamer (Mark): I mean, I…
01:12:14 Justin Traglia: Aye.
01:12:14 ethDreamer (Mark): We need the data from devnet, too, to…
01:12:18 ethDreamer (Mark): really understand that. That's why I, like.
01:12:21 ethDreamer (Mark): I mean, that's the goal of that. That is the whole goal.
01:12:25 ethDreamer (Mark): It's like…
01:12:26 Justin Traglia: I mean, we're not gonna make a decision next week. I think our deadline should be end of January, and if we come to a decision before that, that would be great.
01:12:35 Justin Traglia: like…
01:12:36 Barnabas: what we could also do is, if we already have that large devnet setup.
01:12:42 Barnabas: It would be nice to have a few more implementations, for all the three networking changes, and then we could basically just relaunch the network on the same set of nodes.
01:12:55 Barnabas: With the same validator set, with the same structures, and, run through, all the geometries.
01:13:03 Barnabas: Again.
01:13:05 Barnabas: And then we can be able to basically see how, different network architectures scale.
01:13:12 Barnabas: But that would basically require everyone to implement all of that, all of the different networking stacks.
01:13:17 Barnabas: I'm just not sure if that's something we wanna do,
01:13:21 Barnabas: Hopefully, by tomorrow, we can dial that down to maybe…
01:13:26 Barnabas: one or two possible changes, instead of doing all three for everyone.
01:13:33 Barnabas: Not sure if that's reasonable from the networking guys.
01:13:44 Kamil Salakhiev: For movement.
01:13:44 Justin Traglia: Other points… oh, sorry, sorry.
01:13:47 Kamil Salakhiev: I just want to say that for Woof, in theory, we can make it in a way that, just by simple configuration change, we turn it from segmented broadcast into announce and pull. So it might, like, announce and pull and Woof can share the same codebase, basically.
01:14:02 Barnabas: Yeah, that would be great.
01:14:06 Kamil Salakhiev: Okay.
01:14:07 Justin Traglia: I just want to say, if things with PQ Gasper do look bad.
01:14:12 Justin Traglia: I would like to see a PQDC devnet before making a final decision to go with that.
```

### 01:17:58-01:18:57 networking decision follow-up at 'ETP' [P2P] call tomorrow

```text
01:17:58 Justin Traglia: Before I forget to talk about it, I would like to talk about,
01:18:03 Justin Traglia: scheduling for the next calls. Would we like to have a call tomorrow, or would we like to have a call Friday?
01:18:09 Justin Traglia: Maybe just again on Friday?
01:18:13 Justin Traglia: Okay.
01:18:14 Justin Traglia: One vote for Friday from Kamil.
01:18:21 Barnabas: Could you still get, like, a follow-up on the networking decision, tomorrow?
01:18:26 Barnabas: So that, client teams can take a look at what to include.
01:18:30 Justin Traglia: You know, tomorrow, or just as early as possible.
01:18:37 Kamil Salakhiev: I think we'll discuss this extensively tomorrow on ETP call.
01:18:41 Kamil Salakhiev: as well.
01:18:43 Kamil Salakhiev: So it would be good to see more clients there.
01:18:49 Justin Traglia: Okay, if there was a call tomorrow, let's cancel it. We'll just have a call again on Friday.
01:18:57 Kevaundray Wedderburn: Okay, I think currently there's only one call a week at the moment, so you have to pencil in the Friday one again.
```

### 01:24:16-01:27:30 fork planning: Hegota CL = pre-registrations; full PQ later

```text
01:24:16 Potuz: I just wanted to zc on… because I hear people being confused about, like, when PQ comes, or what is the fork, so I've been calling PQ in Hegota,
01:24:30 Potuz: just because I consider the bundle to be Hegota. But I think we do agree that on the CL side, the next fork will have the consumption of pre-registrations, is that correct? Whatever the next fork is called, on the CL side, we will consume the preregistrations.
01:24:50 Barnabas: It is Hegota, the next one.
01:24:52 Potuz: whatever that thing is called. Okay.
01:24:56 Justin Traglia: Russian, yes.
01:24:58 Potuz: And do we expect to shift the full PQ transition shortly after, or are we counting on having a very large time
01:25:10 Potuz: and then potentially this… the EL fork in Hegota with their main changes, like frames, and we only with the small changes, like, consuming the registrations.
01:25:23 ethDreamer (Mark): I think…
01:25:24 ethDreamer (Mark): you know, like, the next thing, shipping preregistrations is obvious, and then what comes after that is, like, is it PQDC? Is it PQ Gasper?
01:25:34 ethDreamer (Mark): And how long that takes, but… But I think it's…
01:25:38 ethDreamer (Mark): Infinitely simpler to ship the preregistrations and have them in the state Ahead of time.
01:25:43 Potuz: I completely agree, and this we can do in a week, so that's… that I am already dismissing as part of whatever
01:25:50 Potuz: strategy we are. But the question is, are we still aiming to ship PQ Shortly after.
01:25:59 Potuz: that trivial fork on the CL side. I don't know if I want to call it H or I, or whatever it is. It's definitely a second fork.
01:26:07 Potuz: But the question for me is timing, is are we aiming to ship this
01:26:13 Potuz: Now, are this… is this what we're working, or we are going to have another fork, which we're also going to coordinate with EL,
01:26:22 Potuz: Properly called the iFork.
01:26:26 Kevaundray Wedderburn: Yeah, I'd say the latter, given we want to get frames out as quickly as possible, so it's likely that if Frames goes out quickly, let's say June or something, we're not gonna have, like, Gasper or DC, like, ready for them.
01:26:39 Potuz: I completely agree, it's just that my set of mind was exactly that, like, as soon as Frames is ready, we just ship that fork, we consume registration, but at the same time, we're also rushing on the EL to ship Gasper, if possible, and we do it, like, just a few months after, as soon as that is ready.
01:26:56 Potuz: Instead of having the regular cadences of fork that would put the iFork in the end 28.
01:27:03 ethDreamer (Mark): Yeah, I agree, and if it were up to me, honestly, I would just…
01:27:08 ethDreamer (Mark): freeze what we already have in H-star, put in the pre-registration, ship that as fast as possible, and then just get to work on just making this decision, and whenever that's ready, then the EL ship that as fast as possible, like, but…
01:27:21 ethDreamer (Mark): I mean, from where we're sitting right now, we don't even know the strategy. It's like, I feel like we could ship the preregistration fork at least
01:27:27 ethDreamer (Mark): Quite a bit faster than we can ship the remainder.
```

## Chat excerpts (chat.txt)

```text
00:09:00	Kamil Salakhiev:	for now it seems blobs produce more bandwidth burst than proofs (this is devnet 1)
00:11:10	terence:	Replying to "Instrumentation stan..." / https://github.com/ethDreamer/pq-measurement-spec
00:12:59	terence:	Replying to "Instrumentation stan..." / Yes. Over OTLP/HTTP. Flags: / --enable-tracing / --tracing-endpoint (default http://127.0.0.1:14268/api/traces) / --tracing-process-name / --trace-sample-fraction (default 0.20)
00:12:59	Csaba:	It is still not against simulations (which by the way run real code)
00:20:53	Mikhail Kalinin:	do we have understanding of what would be the optimal aggregation strategy?
00:22:18	Barnabas:	Replying to "do we have understan..." / thats a simulation
00:23:33	Mikhail Kalinin:	Replying to "do we have understan..." / how will the bench differ from a 23 nodes devnet where you receive almost all messages at once? what bandwidth limitation do we have?
00:24:14	Potuz:	which btw I wonder if you guys have checked this on 23 nodes
00:25:11	Potuz:	Replying to "which btw I wonder i..." / I don't know I am reading that they are using this number, nothing special, just too low
00:25:33	Mikhail Kalinin:	Replying to "which btw I wonder i..." / 1) it's a prime number, 2) it's too low, yes
00:27:52	Potuz:	can we crowdsource this instead of having this on datacenters from Panda? there are some measurements that would be better to take on a decentralized chain, doesn't matter how many keys, but it does matter number of nodes. Perhaps we can ask for help from ethstaker or the staker's union?
00:31:21	Csaba:	Replying to "can we crowdsource t..." / I did join networks to do measurements, but it is different from having some “realistic” proportions
00:32:19	Kevaundray Wedderburn:	Could we discuss measurements async and agree whether we want to add telemetry in clients?
00:40:58	vlad:	low bandwidth proposers get hammered with announce and pull?
00:43:12	Francesco Risitano (Tau):	Is announce and pull on gossipsub or waggle?
00:43:13	Potuz:	so @vlad perhaps latency is not that much of an issue
00:43:20	Kamil Salakhiev:	Replying to "Is announce and pull..." / on waggle
00:43:20	Potuz:	if you can remove 80% of bandwidth
00:43:30	Kamil Salakhiev:	Replying to "Is announce and pull..." / we save 1 rtt if we do it on top of waggle
00:43:48	vlad:	or you can have low latency AND bandwidth saving ..
00:44:08	Potuz:	Replying to "Is announce and pull..." / I think if each message just travels for 3 hops max without repetitions then we don't really care about rtt
00:45:53	vlad:	we have clients impls of seacast /waggle for silver, lighthouse and prysm that I have been testing
00:48:38	Kevaundray Wedderburn:	Announce and pull / Woof (over waggle) / Seacast over waggle
00:49:48	Francesco Risitano (Tau):	I think we should place more focus on robust methodology, simulation audit/validation and instrumentation standardisation.  I don’t think we should rush to decide on the protocol as it will likely evolve over time. Having a robust foundation to compare solutions is the real value add imo.
00:52:48	ethDreamer (Mark):	This is why I insisted on a baseline measurement for gossipsub
00:53:28	Potuz:	exactly! I feel people are just ditching gossipsub and they may well be right, but it would still be worth to have the actual numbers
00:53:55	Potuz:	whatever monster gossipsub is, it is what we have right now, if we can ship with gossipsub PQ we should
00:54:19	Kamil Salakhiev:	I am testing 32k validators / 4k nodes
00:55:46	Kamil Salakhiev:	Replying to "I am testing 32k val..." / its not real clients, only networking part
00:56:28	Barnabas:	Replying to "Screenshot 2026-12-01 at 15.52.37.png" / this is what I’ll propose for devnet 2
00:56:53	Barnabas:	Replying to "Screenshot 2026-12-01 at 15.52.37.png" / diff bandwidth caps for each group
00:57:02	Francesco Risitano (Tau):	With sims you can simulate uplink and downlink between peers
01:13:35	vlad:	took an agent 40m to impl seacast/waggle in lighthouse
01:14:00	Oisin Kyne:	Replying to "Is the “in protocol ..." / i think they’ll be the same as the normal lean sigs? and that the plan is to leanVM aggregate everything before they make it to the chain? (though i know some pq-gasper threads are eyeing skipping the sig agg aspect for speed)
01:14:50	Mikhail Kalinin:	Replying to "Is the “in protocol ..." / Having 2KiB vs 1KiB XMSS sigs has difference because attestations will be propagated before the aggregation
01:15:28	Barnabas:	we should also maybe get some leanSPHINCS txs on devnet 2 btw
01:15:40	Potuz:	Replying to "Is the “in protocol ..." / @Mikhail Kalinin in Mumbai it was said that the difference between 1 or 2KB for single attestations wasn't that bad due to the size of the TCP packets
01:15:43	Barnabas:	so we have some pq tx load too
01:16:28	Kevaundray Wedderburn:	Replying to "we should also maybe..." / Seems better to have it working in the happy case first, then for execution payload perhaps 8411 will be needed
01:16:31	Kevaundray Wedderburn:	7870
01:17:22	Kamil Salakhiev:	smallest complexity is bump 7870 and assume 50/100mbit nodes
01:25:23	Barnabas:	frames in hegota
01:29:08	Potuz:	we don't need anything, we need measurements from that devnet to decide on Gasper's viability
```

## MACHINE SUMMARY (forkcast notes.json / tldr.json / key_decisions.json; machine-made, not verified, may overstate or misattribute)

- tldr.json highlights/measurement_strategy [00:08:15]: ethDreamer proposes common client measurement spec (github.com/ethDreamer/pq-measurement-spec) and rotating committee geometries across 4 configurations per devnet to baseline gossipsub before testing Waggle/seacast
- tldr.json highlights/measurement_strategy [00:21:08]: Goal: instrument every node via Xatu for precise propagation/proving/merging measurements; Prysm already supports OTLP; other clients asked to implement measurement spec before devnet-2
- tldr.json highlights/networking_protocol_comparison [00:35:48]: Three protocols under comparison: Announce-and-pull (over Waggle), Woof/segmented broadcast (over Waggle), seacast (over Waggle, with gossipsub bindings); Woof and announce-and-pull may share codebase via config flag
- tldr.json highlights/networking_protocol_comparison [00:36:43]: Kamil simulation (32K validators/4K nodes): announce-and-pull latency similar to Waggle segmentation with staggering; GossipSub as-is fails in Csaba's simulations at ~800K validators, overflows into next slot
- tldr.json highlights/networking_protocol_comparison [00:51:15]: Potuz: changing networking stack takes years to test/deploy (Teku example); only justify if measurements prove necessity — ship PQ with GossipSub if feasible, change later
- tldr.json highlights/xmss_dvt_key_design [01:06:07]: Tom: single-layer 2^16 DKG ≈ 100 GB bandwidth, lasts ~1 year of attesting; Han notes number excludes additional duties overhead — final cost slightly higher
- tldr.json action_items [00:43:35]: Networking teams (Kamil, Csaba, Vlad): publish shared spec for all three protocols and cross-check simulations; write-up targeting next call (Friday) | Kamil Salakhiev, Csaba, vlad
- tldr.json decisions [01:18:49]: No call tomorrow; next PQ-CL call scheduled Friday; networking also to be discussed on a networking call tomorrow
- notes.json "PQ-Devnet-1 Status" [00:05:27]: - Network is under sustained load: ~200 transactions and 6–10 blobs per block on average.
- notes.json "PQ-Devnet-1 Status" [00:05:27]: - 23 nodes total on the network.
- notes.json section "Measurement Infrastructure and Instrumentation" [00:08:19]: Mark proposed a client measurement spec and Xatu upgrades so every node reports propagation, proving and aggregation data; Prysm already has OTLP tracing.
    - Mark (Lighthouse/ethDreamer) presented a [measurement spec](https://github.com/ethDreamer/pq-measurement-spec) for standardised client instrumentation, designed to fill gaps in existing Xatu data.
      - Current Xatu setup only observes a subset of nodes; with full instrumentation, exact message publish and receive times can be traced across every node.
      - Sam has updated the Xatu infrastructure; a few more changes are needed for proper data joins.
    - Prysm confirmed it already supports OTLP/HTTP tracing (`--enable-tracing`, `--tracing-endpoint`, `--tracing-process-name`, `--trace-sample-fraction`).
      - Other clients asked to implement the measurement spec so images can be replaced on devnet-1 for verification.
    - Mark emphasised that the entire purpose of devnets is accurate measurements projected to mainnet, complementing (not replacing) simulations.
      - AI-assisted implementation can accelerate adding instrumentation since none of it is production code.
    - Csaba agreed on the value of experiment control and observability, and is preparing a methodology document.
      - Stressed that devnets and simulations complement each other: devnets validate simulations at small scale, then simulations extrapolate to mainnet.
      - Cautioned that 23 nodes limits what can be extrapolated regardless of validator count; network composition (home nodes, bandwidth diversity) is complex.
    - No objections to adding the measurement spec to clients for the current devnet.
    - Francesco Risitano called standardised telemetry a "no brainer."
- notes.json section "Rotating Committee Geometries for Devnet-2" [00:11:45]: Agreement to run rotating committee geometries on devnet-2 with 65,000 validators across ~200 nodes, cycling every 8 epochs to stress bandwidth and proving.
    - Mark proposed rotating committee geometry experiments: varying signers-per-committee vs. committees-per-slot to stress bandwidth and proving times independently.
      - Low signers / high committees stresses bandwidth and message validation; high signers / low committees stresses proving times.
      - Default rotation period is 8 epochs (~1 hour), yielding ~3 rounds per day; configurable if needed.
      - Prototyped in Lighthouse and working; no other client has implemented it yet.
      - [PR on consensus-specs](https://github.com/ethereum/consensus-specs/pull/5879) for the rotating committees.
    - Minimum 65,000 validators needed to test mainnet-sized committee (2,048 signers per committee).
      - Current devnet (10,000 validators) is insufficient; 6× scale-up required.
      - Benchmarks show merging 16 committees in one slot vs. merging 16 slots produces nearly identical times, validating the approximation strategy.
    - Barnabas confirmed 65,000 validators is feasible but requires ~200 nodes (105 super nodes at 500 keys, ~100 home-style nodes at ~8 keys).
      - Key generation alone may take a day or more.
      - Estimated cost: ~$40,000/month; plan is to run for only 1–2 days.
      - Home-style nodes will have fewer cores, less RAM, and bandwidth caps, matching existing EVM devnet practice.
      - leanVM optimisation ([commit](https://github.com/leanEthereum/leanVM/commit/fef5de5088e6abbe17db7f2f9be663e85d4e4c8c)) improved key generation ~5× which helps.
    - Plan: verify all measurement infrastructure on devnet-1 this week, then launch devnet-2 targeting Tuesday of next week.
      - Barnabas will test rotating committees on Kurtosis first.
    - Potuz suggested crowdsourcing nodes from ethstaker or staker's union for more realistic decentralisation; acknowledged low response rates in the past.
      - Justin Traglia offered to run a node from home; several others expressed interest.
    - After rotating committee baseline with gossipsub, the same devnet infrastructure can be relaunched with Waggle/seacast to compare networking stacks with identical geometry data points.
- notes.json section "Networking Protocols: Waggle, Seacast, Announce-and-Pull" [00:35:58]: Three networking approaches are in simulation; cross-checked results expected by the call after next, and a gossipsub baseline from devnet-2 comes first.
    - Three protocols under evaluation:
      - **Announce and pull** (over Waggle or libp2p request-response) — Kamil running simulations with 4K nodes / 32K validators.
      - **Woof** (segmented broadcast over Waggle) — Lighthouse implementation exists; can be configured to behave as announce-and-pull.
      - **Seacast** (over Waggle, with tunable push/pull parameter) — Csaba and Vlad have implementations in Silver, Lighthouse, and Prysm; spec exists with parameterisation.
    - Kamil's preliminary simulation results: with staggering, announce-and-pull latency is about the same as Waggle-based segmentation, with the best bandwidth consumption.
      - Vlad cautioned that announce-and-pull latency degrades with more hops; in his local tests it cut bandwidth by 50–80% vs. gossip, but the latency cost shouldn't be ignored.
      - Potuz calculated diameter should still be ~3 hops for 4K vertices with degree 50 (uniformly random).
      - Kamil noted congestion plays a large role: staggering reduces contention and improves first-proof arrival time.
    - Csaba's simulations show gossipsub as currently specified cannot handle PQ attestation load: home nodes on weak links suffer, problems overflow across slots.
      - Tested at ~800,000 validators.
      - Gossipsub could work with modifications, but unmodified gossipsub is not viable.
    - Potuz strongly argued for getting gossipsub baseline measurements before committing to stack changes, citing multi-year deployment timelines for networking changes (Teku's stack migration, Nimbus QUIC, Yamux deprecation).
      - Mark agreed: devnet-2's primary purpose is establishing that gossipsub baseline.
    - Action items and timeline:
      - Kamil to publish announce-and-pull spec by early next day.
      - Csaba to share scenario document and seacast simulation results.
      - Cross-checking between teams: Csaba to test Woof, Kamil to coordinate on seacast — requires specs first.
      - First results by next call; confident cross-checked results by the call after that.
      - All specs and coordination to happen in PQCL / PQ networking Discord channel.
    - Barnabas proposed that once the large devnet is set up, networking stack variants could be swapped in on the same node/validator set for direct comparison.
      - Requires all clients to implement all networking options; feasibility uncertain.
- notes.json "Single-Layer vs. Two-Layer XMSS Keys and DVT" [00:57:17]: - ~5 Mbit/s continuous bandwidth per key for MPC hashing.
- notes.json "Single-Layer vs. Two-Layer XMSS Keys and DVT" [00:57:17]: - 100+ keys (typical Lido-sized deployment) → ~500 Mbit/s sustained bandwidth.
- notes.json "Single-Layer vs. Two-Layer XMSS Keys and DVT" [00:57:17]: - Two-layer with 2^16 leaves: hours to days depending on bandwidth — feasible.
- notes.json "Single-Layer vs. Two-Layer XMSS Keys and DVT" [00:57:17]: - [PQ DV key gen math](https://github.com/ObolNetwork/pqdv) shared.
- notes.json "Single-Layer vs. Two-Layer XMSS Keys and DVT" [00:57:17]: - Tom Wambsgans shared [threshold lean-XMSS slides](https://github.com/han0110/threshold-lean-xmss/blob/main/doc/slide/slide.pdf): DKG for one sub-tree of 2^16 WOTS is ~100 GiB bandwidth, lasting ~1 year of epoch-based attestations.
- notes.json "Single-Layer vs. Two-Layer XMSS Keys and DVT" [00:57:17]: - Oisin: caching is a compute vs. bandwidth tradeoff — full two-layer means ~15% longer payloads but easier verification; caching means smaller payloads but more lookups.
- notes.json "Key Derivation ERC" [01:09:04]: - Barnabas announced a new key derivation proposal was merged into the ERCs repo: [ethereum/ERCs PR 2214](https://github.com/ethereum/ERCs/pull/2214).
- notes.json "Spec Updates and Devnet-2 Logistics" [01:19:58]: - Kevaundray suggested getting the happy case working first; for execution payloads EIP-8411 may be needed.
- notes.json "Spec Updates and Devnet-2 Logistics" [01:19:58]: - No call tomorrow; next PQCL call on Friday. Networking will also be discussed on a networking call tomorrow.

