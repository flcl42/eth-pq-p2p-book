URL: https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl/2026-11-24_004
Fetched: 2026-12-02 (forkcast 495d23a)

# PQ-CL Breakout #4, 2026-11-24 (ethereum/pm #2315)

Call issue: https://github.com/ethereum/pm/issues/2315 (no agenda beyond 'PQ Consensus Layer working session'; Kev says at 00:06:23 he posted the item list on Discord, not available here).

Transcript lines are verbatim from transcript_corrected.vtt (machine transcript; names and terms are often mis-heard). Each line is one VTT cue: `cue-start-time Speaker-label: text`. Each passage is under its own heading; lines between passages are omitted. Chat lines are verbatim from chat.txt (`time<TAB>name:<TAB>text`; multi-line messages joined with ` / `; emoji reactions omitted).

## Transcript excerpts (transcript_corrected.vtt)

### 00:19:18-00:20:09 proof size vs proving speed; overview of networking before trade-offs

```text
00:19:18 Kevaundray Wedderburn: Yeah.
00:19:19 Tom Wambsgans: Probably the proofs are already, like, it depends on the rate, but typically it's between 200 to 300 kilobytes.
00:19:30 Tom Wambsgans: So, Kamil… sorry, Kamil, if the proof gets 15% bigger, Proving gets 7.5% faster.
00:19:49 Kevaundray Wedderburn: Yeah, Potuz also had a comment that I agree with, with making the STARK more complicated. I think it would be good to have a good overview of both lean VM and networking before we, potentially start making trade-offs and making it more complicated, assuming that it adds, like, a lot of complexity.
00:20:09 Tom Wambsgans: Yeah, totally agree. I think it's still fine, like, the change I had in mind is still fine, but I totally agree with this. Shouldn't over-engineer LeanVM without everything settled up.
```

### 00:35:12-00:36:55 staggered aggregators saving bandwidth

```text
00:35:12 Potuz: I haven't… I haven't gotten anything on this devnet yet. I was, looking at, Justin's… Justin opened, I don't know if it was a comment or a PR for this, but the idea was to, like, stagger, aggregators every 500 milliseconds.
00:35:30 Potuz: So that the second… the next aggregator doesn't include… doesn't broadcast their aggregate if they…
00:35:36 Potuz: They don't… they aren't adding many keys.
00:35:45 Kevaundray Wedderburn: Yeah, my understanding was that no one has implemented it, but perhaps, okay, sorry, yes, so a vlad from Silver says they've implemented it?
00:35:57 Kevaundray Wedderburn: Vlad, did you want to unmute?
00:36:03 vlad: Well, I say we, I mean Claude.
00:36:07 vlad: But I can't tell you much about it.
00:36:11 Kevaundray Wedderburn: Okay, makes sense. And is this… this isn't on the current devnet that's broken, right? Just to clarify?
00:36:19 vlad: Oh, it is, yeah. So we stagger when we release.
00:36:22 Kevaundray Wedderburn: Okay, I see.
00:36:25 Kevaundray Wedderburn: Potuz, did you have any follow-up questions? I guess they'll be on, like, just…
00:36:30 Potuz: That is a comment. Vlad, did you guys implement that comment there?
00:36:34 Potuz: I just posted in the chat.
00:36:41 Potuz: Because it would be nice to align on this, and have every client implementing this, and see if we are bottlenecked on aggregation or not.
00:36:50 vlad: I did…
00:36:51 Potuz: We're saving bandwidth by this, that would be fantastic.
00:36:55 vlad: I based it off the spec, I'll have a look what's implemented. I'll point you to the actual code, if I can find it.
```

### 00:45:43-00:58:31 methodology doc; Kamil fast proof broadcast on Waggle (LH); Csaba SEACAST Go/Prysm; need a P2P spec

```text
00:45:43 Kevaundray Wedderburn: Okay, on the… on to the next part, or I guess the last part, which is the networking.
00:45:50 Kevaundray Wedderburn: Since there are things happening in the chat, I'll just quickly…
00:45:56 Kevaundray Wedderburn: Okay, this is not related, we can… we can skip that. So on to the networking part. Csaba, I think it was last week, Tuesday, we mentioned having a document for just saying the networking methodology, as in, how do we…
00:46:10 Kevaundray Wedderburn: Should we use simulations? Should we use devnets? How do we do it to sort of come to reasonable conclusions? Did you have an update on this document?
00:46:21 Csaba: Yeah, I think it was more like Friday, but maybe not. It failed. Yeah, I have a draft, a first draft. I would let a…
00:46:32 Csaba: Do one more iteration in it, and do these…
00:46:34 Csaba: Tonight or tomorrow morning than just now, but,
00:46:40 Csaba: as… as you prefer, in some sense.
00:46:46 Csaba: Yeah. So, I would say tomorrow morning.
00:46:50 Kevaundray Wedderburn: Okay, great, yeah, this would be great. Maybe Pari is someone that can…
00:46:55 Kevaundray Wedderburn: review it. He had an idea where we use simulation and devnets for, let's say, 100 nodes, then 200 nodes, and then 300 nodes, and then we check that the simulation and the devnets are sort of matching in terms of what we care about.
00:47:12 Kevaundray Wedderburn: And then if you want to go to, let's say, 1,000 or 10,000 nodes, then you can sort of extrapolate from the simulations, so you never need to run massive devnets. I don't know if this is a good idea, but it does sound…
00:47:23 Kevaundray Wedderburn: At least, like, reasonable… Thing to do.
00:47:28 Csaba: Yeah, yeah, absolutely. So I have a part on more generic principles, and one on more specific kind of.
00:47:35 Csaba: like this, with numbers, things, best practices, so… so absolutely, if Pari is… is here, and he would like to review, that could be… and contribute, that's even better.
00:47:47 Csaba: That's perfect.
00:47:49 Kevaundray Wedderburn: Okay, great, yeah. Thanks, Csaba.
00:47:53 Kevaundray Wedderburn: And then the next networking section, that was general networking was just on seacast and Waggle. Kamil… you posted in the Discord, I think you have a proof of concept with Waggle plus seacast, and…
00:48:06 Kevaundray Wedderburn: you had some findings. Is it… could you post a link and then maybe say at a high level, like, what findings you were able to extrapolate?
00:48:16 Kamil Salakhiev: Yeah, how do we start? Like, yeah, what I posted was,
00:48:23 Kamil Salakhiev: Yeah, first of all, like, I think, yeah, now we have PQ devnet-0, which is great. Yeah, I asked my agent to collect some data, it seems like the peak uplink and downlink bandwidth we have is around 40 megabits, and yeah, we also have bandwidth profiles for the slots, so we kind of see
00:48:41 Kamil Salakhiev: like, yeah, how much bandwidth we have now with gossip sub, and then once we switch to something else, yeah, assuming we have the same networking setup, yeah, we should be able to compare, like, how much…
00:48:54 Kamil Salakhiev: Waggle, or seacast, or anything, yeah, actually, it makes sense, which is good. Yeah, I also, wrote this,
00:49:05 Kamil Salakhiev: Yeah, just a small write-up about, like, FastProof Broadcast Protocol. Yeah, the main focus was about, like, what kind of messages we send on a wire, and, like, how to… just to avoid sending the lean XMSS signature with every chunk, yeah, we just signed the…
00:49:21 Kamil Salakhiev: Merkle root of the, like, chunked proof message, and then, yeah.
00:49:28 Kamil Salakhiev: That… this about… like, yeah, it was mainly about that. Yeah, I was not… then there is a Lighthouse branch where, yeah, I just took the PQ devnet Zero branch, and then just, like, coded, the… this protocol on top,
00:49:46 Kamil Salakhiev: Yeah, I should say this is not a seacast, it's just some parts of seacast. Yeah, I'm still… yeah, I'm doing the prototype with seacast simulations, just to actually see… because, like, the seacast protocol is huge, and yeah, we're still trying to figure out, like, how much
00:49:59 Kamil Salakhiev: of it… I mean, I'm just trying to figure out, please, how much of it we actually need to implement, and then just
00:50:06 Kamil Salakhiev: To avoid… end up with some…
00:50:08 Kamil Salakhiev: Like, so that we don't need to implement, like, too much to get, actually, maybe 90% of the seacast performance. But yeah. So, yeah, we basically have Lighthouse branch. If we want, we can already spin up a devnet, with that and compare, if… yeah, if we really want to.
00:50:26 Kamil Salakhiev: From… yeah, what else? Yeah, I also, like, did a bunch of simulations, so, yeah, basically with this Waggle approach, you're already saving a lot of bandwidth compared to gossip-sub, but I already reported that last time.
00:50:39 Kamil Salakhiev: Yeah, basically, on average, we… with Waggle and chunking approach, we receive 1.7 duplicates per message. Comparing to gossip-sub, we receive approximately 7 of them.
00:50:49 Kamil Salakhiev: Well, I did, like, simulations with around 4,000 peers and 32K validators.
00:50:55 Kamil Salakhiev: Yeah.
00:50:57 Kamil Salakhiev: So…
00:50:59 Kevaundray Wedderburn: So, did we… just to clarify, so we haven't gotten any findings from the POC branch yet, but it is possible to hook this into the Lighthouse implementation, is that correct?
00:51:12 Kamil Salakhiev: Yeah, we have Lighthouse implementation, I have instruction how to spin up Kurtosis network, and yeah, we can start devnet if… yeah, if people want to.
00:51:23 Kevaundray Wedderburn: Okay, yeah, it might be good to sync with, I guess, Barnabas and, Mark or Eitan, just to see how do we…
00:51:30 Kevaundray Wedderburn: maybe have a single client devnet with this Waggle plus a seacast implementation, and then just compare it against the Lighthouse implementation with gossip sub, just to get, like, rough numbers,
00:51:48 Kamil Salakhiev: Okay, should we just discuss that, I think?
00:51:51 Kevaundray Wedderburn: Yeah, that'd be great. Okay. Csaba, I think you also mentioned there was a Go implementation. Can you say more about the readiness of this, and if you have any findings?
00:52:05 Csaba: So the Go implementation is running on Kurtosis. It's implementing seacast on top of Sadiq.
00:52:13 Csaba: So what you should know about seacast is that it has four bindings, and one of them is… is Waggle. I went with first implementing the gossip sub binding, simply because it was just closer to the… closest to the
00:52:26 Csaba: current codebase, and the underlying Waggle code is… is moving target, so I wanted to have this first, and now I'm putting it on top of Waggle.
00:52:38 Csaba: That's what I have. I have some performance numbers in small tests… small kurtosis devnets, I don't think.
00:52:47 Csaba: I should eat them up. It's just numbers in another scenario anyway, compared to mainnet. So depending on what kind of numbers we… we want, what kind of scenario we agree on, I can produce numbers.
00:53:02 Csaba: The… the implementation has its uglinesses, obviously, thanks to Claude, and and thanks to… there's a thing in place in that… that…
00:53:12 Csaba: repositories are kind of bloating to the main builds the… Which…
00:53:18 Csaba: Prysm itself is, is, is moving on, changing, but,
00:53:23 Csaba: That is an implementation. It just has these huge piles, which are,
00:53:29 Csaba: changes to the underlying networking stack, which I'm moving in, and I'm still cleaning up that.
00:53:36 Csaba: should be…
00:53:38 Csaba: this version should be ready, today, I think, for testing against other things, if we are compatible. I think I will be compatible with the, Silver implementation.
00:53:51 Csaba: That was one byloading, that I've seen, that was… I had to change, but that's an easy change. Although… and we haven't done it, so, you know, things can come up there, but, they are based on the same specification.
00:54:06 Csaba: Specification is detailed, so that also contributes to its size, but it also contributes to… to being compatible.
00:54:14 Csaba: Let's hope.
00:54:15 Kevaundray Wedderburn: Okay, alright then. Yeah, thanks, Csaba. I guess if you could post a link into the Discord when you're ready on this Go implementation, and then ping, I guess, Terrence and potentially Barnabas, we could probably have a single
00:54:29 Kevaundray Wedderburn: Prysm devnet, with the same thing that we're doing for Lighthouse with Kamil's implementation, just to sort of extrapolate information from there, before sort of doing multi-kind devnets, which have their own issues.
00:54:43 Csaba: What? Yeah, absolutely, absolutely.
00:54:46 Kevaundray Wedderburn: This is the… did you say end of the day, or…
00:54:50 Csaba: I think end of the day, I will have the implementation in a clean state.
00:54:54 Csaba: It might get to tomorrow, because they're just testing times.
00:55:00 Csaba: I prefer to release after I was running it and kurtosis, in different settings, so, it just makes things,
00:55:07 Csaba: being tested in the light phase and not in a bigger thing. I just… it just… there is a… a reasonable things, which is not slowing it on the… on the large configuration.
00:55:21 Kevaundray Wedderburn: Okay, Barnabas, just before Mark, Barnabas said, single client devnets make no sense. Barnabas, can you…
00:55:28 Kevaundray Wedderburn: Maybe say more?
00:55:30 Csaba: That's what I said as well, that we should test the single client in Kurtosis. We might agree on the configuration, however, I think that that would be important to have these kurtosis configs, in which we agree on settings, so that we have, to some extent, compatible tests. Otherwise, everyone is just vibing its own
00:55:50 Csaba: That's…
00:55:52 Kevaundray Wedderburn: Okay, yeah, I mean, that's great. If we don't… if we think single-client devnets, sort of don't make any sense, then we can do multi-client after doing local kurtosis, tests,
00:56:02 Kevaundray Wedderburn: like, setups.
00:56:06 Kevaundray Wedderburn: Mark?
00:56:08 Kevaundray Wedderburn: Did you have a question?
00:56:11 ethDreamer (Mark): Yeah, I mean, I…
00:56:12 ethDreamer (Mark): I tried to get some measurements, if people want to see that, like, at least What the initial…
00:56:22 ethDreamer (Mark): I don't know, measurements to devnet zero look like I have… Just a small graph.
00:56:30 Kevaundray Wedderburn: These are measurements for, what exactly?
00:56:35 ethDreamer (Mark): Timing, I don't know, can people see this?
00:56:40 Kevaundray Wedderburn: Oh, this is for Etis. Do you mind if we go through the networking, just Waggle plus seacast part, and then we can… I can add this to the… to this… to offer it?
00:56:53 ethDreamer (Mark): Yeah, I mean, it's… it's preliminary, but… or, like, it… things were slower than I was expecting, so it's…
00:57:02 Kevaundray Wedderburn: Yeah, okay, that's cool. I'll just go through the Waggle plus seacast stuff, and then I'll just… I think we can go to it after.
00:57:10 Kevaundray Wedderburn: Vlad, I think you also had an implementation of seacast that you're working on, that you plan to have ready, maybe this week?
00:57:19 vlad: Yeah, so I'm working off Csaba's spec, and I hope to be compatible with his Prysm implementation.
00:57:29 Kevaundray Wedderburn: Okay, that's great. I think Kamil will probably… you want to modify your implementation to be cross-compatible with, like, Csaba and…
00:57:38 Kevaundray Wedderburn: as well.
00:57:39 Kamil Salakhiev: That's a question I had, like, what protocol we agree on, because the seacast is a general protocol, and for these kind of messages.
00:57:47 Kamil Salakhiev: Yeah, we have other specifics, for example, seacast doesn't specify how we, like, sign the messages, when we send the signatures, things like that.
00:57:58 Kamil Salakhiev: Do we want to maybe first have some spec that we… everyone agree on?
00:58:04 Kamil Salakhiev: And then we can iterate, because currently it's a bit… sounds to be a bit of chaos to me.
00:58:09 Kevaundray Wedderburn: If Csaba's… if Csaba's got his one to be interop with Silver's one, then maybe you can just modify it to interop with all three of them. We can just think… we can talk about this async, but it doesn't seem like a hard problem, like…
00:58:24 Kevaundray Wedderburn: like, you can just make, yeah, just make a spec for the P2P part, right?
00:58:30 Kamil Salakhiev: We need a spec.
00:58:31 Kevaundray Wedderburn: Okay, cool. That's all of the seacast plus Waggle part… Done,
```

### 00:58:59-01:01:34 Mark: devnet-0 attestation/aggregate timing

```text
00:58:59 ethDreamer (Mark): This data wouldn't reflect that,
00:59:02 ethDreamer (Mark): I can run the analysis again to get… get numbers again, but…
00:59:09 ethDreamer (Mark): Yeah, no, this is just initial measurements off of devnet Zero, like… an attempt to, like, kind of measure the…
00:59:16 ethDreamer (Mark): Critical timings in the slot, and the first surprising result was that, like, attestations were…
00:59:22 ethDreamer (Mark): all the way up to 9 seconds at first. I don't… it sounds like there was a fix, something was going on in the network, can anyone fill me in there?
00:59:30 Eitan: Yeah, well, one part was, we just weren't targeting the right,
00:59:35 Eitan: CPU architecture, so that, like, increased signing speeds by, like, two-fold. And also, lighthouse-wise, we weren't sending out our attestations until all of them were signed, instead of just sending them as soon as each one was signed.
00:59:47 Eitan: I think those two things were… made the biggest impact.
00:59:51 ethDreamer (Mark): Okay.
00:59:55 ethDreamer (Mark): I, yeah, I can… I can rerun this analysis to see what it looks like after the attestations are there, so I guess we could ignore that first bar, but then…
01:00:03 ethDreamer (Mark): Then there's, committee proving, which…
01:00:07 ethDreamer (Mark): At least at the current sizes, seems to be well within, because it starts at 4.5 seconds, so…
01:00:13 ethDreamer (Mark): That seems well within. You only have until 6 seconds at our current timings to, like, broadcast these.
01:00:19 ethDreamer (Mark): And then, the aggregates are received, like, All the way through here.
01:00:27 ethDreamer (Mark): In the initial implementation, I had had, like, the additional merge start at 8 seconds.
01:00:34 ethDreamer (Mark): So there's still some… there's gonna be some aggregates that are behind.
01:00:39 ethDreamer (Mark): And that's probably why there's a second merge, that happens.
01:00:44 ethDreamer (Mark): To probably get those extra aggregates. I guess it seems like it can go quite long.
01:00:50 ethDreamer (Mark): One of the things we hadn't really… discussed…
01:00:55 ethDreamer (Mark): was, like, you could be a proposer for slot S plus 2, but if you're an aggregator for slot S plus 1 at the same time, then those two operations are gonna compete for the prover.
01:01:09 ethDreamer (Mark): So, like, I initially tried to have a scheduler so that…
01:01:12 ethDreamer (Mark): This kind of thing wouldn't happen, so that the…
01:01:18 Potuz: Just drop the aggregate in that case.
01:01:25 ethDreamer (Mark): You mean just abandon this duty?
01:01:28 ethDreamer (Mark): the…
01:01:28 Potuz: Yeah, just don't aggregate if you're proposing next slot.
01:01:34 ethDreamer (Mark): Sure.
```

### 01:03:39-01:04:05 Kev summary on SEACAST+Waggle

```text
01:03:39 Kevaundray Wedderburn: Pari to review, Csaba's document once it's released, which will be tomorrow.
01:03:45 Kevaundray Wedderburn: And then, yeah, I guess we still need to get more information on seacast plus Waggle,
01:03:51 Kevaundray Wedderburn: the seacast plus stuff, you can just think of it as, sort of, pipelining. We may not use it, or we… I mean…
01:03:58 Kevaundray Wedderburn: We may do, but we may use it in, in DC.
01:04:02 Kevaundray Wedderburn: But I think we have enough resources to sort of just look at
01:04:05 Kevaundray Wedderburn: What are the numbers? What are the performance increases?
```

## Chat excerpts (chat.txt)

```text
00:18:21	Barnabas:	Btw its sounds like we are going to be compute limited a lot sooner than when we gonna become bandwidth limited (at least speaking from solo staker POV).
00:19:20	Kamil Salakhiev:	How much larger proofs, how much faster proving we can get? @Tom Wambsgans
00:20:39	Mikhail Kalinin:	Replying to "Btw its sounds like ..." / VC is one time. proof is what matters for a slot schedule and comparing to bandwidth it doesn't seem like with this recent improvements cpu is more of a bottleneck than the bandwidth
00:35:49	vlad:	we impled this @silver
00:35:49	terence:	Not in prysm, im on consensus commit 4595f0fc9
00:39:53	vlad:	staggered release: https://github.com/gattaca-com/pq-silver/commit/b32180007371b4cde166fd3c91de09a57117a0b9 / timing is in ticker.rs
00:50:56	Barnabas:	are you gossipping waggle and gossipsub?
00:52:51	Kamil Salakhiev:	fast proof broadcast protocol I used for LH branch https://notes.ethereum.org/@kamilsa/rk_I4TMJme  / LH branch itself https://github.com/kamilsa/lighthouse/tree/leanvm-proof-broadcast
00:55:01	Barnabas:	I think single client devnets make no sense
00:55:13	Barnabas:	Single client devnets can just take place on kurtosis
00:55:27	vlad:	will have silver compatible with prysm / seacast sooon
00:56:55	Barnabas:	can we not make all these p2p changes backwards compatible too where we keep gossiping on gossipsub ?
00:57:45	Potuz:	Replying to "I think single clien..." / This statement doesn’t make sense, if the point is to see how seacast performs, single client is better than multiple clients
00:57:56	Barnabas:	can we not do a specification for p2p?
00:58:04	Kevaundray Wedderburn:	Replying to "I think single clien..." / That was my thinking, but thought I was missing something
00:58:29	Potuz:	I like the spec that just doesn’t make p2p changes unless absolutely necessary in the next fork 😝
00:58:30	Barnabas:	Replying to "I think single clien..." / benchmarking this can also happen on kurtosis tho
00:58:45	Barnabas:	Replying to "I think single clien..." / as the bandwidth usage is going to be obvious on kurtosis already within the containers
00:58:48	Potuz:	Replying to "I think single clien..." / Not for P2P, you need separated nodes
00:59:01	Barnabas:	Replying to "I think single clien..." / yeah for latency, but I don’t think we are there yet?
00:59:16	Potuz:	Replying to "I think single clien..." / It seems we are
00:59:26	Kamil Salakhiev:	We absolutely necessary need p2p changes🙂
01:01:27	Mikhail Kalinin:	Replying to "I like the spec that..." / P2P changes as a prerequisite for PQ-Gasper sounds appealing to consider PQ-DC instead
01:01:31	Csaba:	Replying to "I think single clien..." / We need kurtosis tests, single client, with the basics covered, so we avoid debugging them in large and expensive setups
01:02:53	Csaba:	Replying to "I think single clien..." / We could sync on kurtosis configs, as I said.
```

## MACHINE SUMMARY (forkcast notes.json / tldr.json / key_decisions.json; machine-made, not verified, may overstate or misattribute)

- tldr.json highlights/networking [00:48:06]: Kamil: Lighthouse branch implements fast-proof broadcast (Merkle-root signed chunks); simulations show 1.7 duplicate messages vs ~7 with gossipsub at 4K peers/32K validators
- tldr.json highlights/networking [00:52:05]: Csaba: Prysm (Go) seacast implementation targeting end-of-day/tomorrow; compatible with Silver (vlad) implementation; single-client Kurtosis testing recommended before multi-client devnet
- tldr.json highlights/networking [00:58:29]: Need for a shared P2P spec (message signing, chunking details) flagged; Kamil and Csaba to align on wire protocol before cross-client testing
- tldr.json highlights/p2p_timing_measurements [00:59:09]: Mark: initial devnet-0 timing data showed attestations arriving up to 9s; Lighthouse fixes (correct CPU target, per-attestation sending) resolved the worst of it; committee proving starts at 4.5s, within 6s window
- tldr.json highlights/p2p_timing_measurements [01:00:50]: Proposer/aggregator prover contention identified: if proposing slot S+2 and aggregating S+1, tasks compete for prover; Potuz: just drop the aggregate in that case
- tldr.json action_items [00:46:50]: Review and contribute to Csaba's networking methodology document once published (tomorrow) | Pari (and interested parties)
- tldr.json targets [00:46:50]: Csaba networking methodology doc — morning of November 25
- notes.json "PQ Devnet-0 Status and Key Generation Failures" [00:06:10]: - At approximately 04:00 UTC, the network reached the 4096-slot boundary requiring new XMSS key generation; some clients (notably Prysm) waited until the last slot to begin generating keys.
- notes.json "LeanVM v0.17 Update" [00:16:31]: - Potuz and Kevaundray agreed not to make the STARK more complicated until the full setup (proving config + networking) is settled.
- notes.json section "Staggered Aggregation Implementation Status" [00:34:50]: Only Silver (vlad) has implemented staggered aggregation; Barnabas wants it in a follow-up network, Potuz argued it would reduce chaos.
    - Potuz asked whether staggered aggregation (aggregators releasing every 500ms, skipping broadcast if not adding many keys) has been implemented.
      - Reference commit: [consensus-specs commit 4595f0fc9](https://github.com/ethereum/consensus-specs/commit/4595f0fc9be7e3611f0187a2ff5fee00e120f751).
    - Silver (vlad) confirmed they implemented it, sharing the [commit link](https://github.com/gattaca-com/pq-silver/commit/b32180007371b4cde166fd3c91de09a57117a0b9); timing logic is in `ticker.rs`.
    - Prysm (Terence) confirmed it is not implemented; ethpandaops devnet doc lists staggered aggregators as not in pq-devnet-0.
    - Barnabas recommended staggered aggregation for a follow-up network to avoid adding chaos to the already-broken devnet-0.
      - Potuz disagreed, noting it should reduce chaos, not add it.
    - Kevaundray deferred the question of what goes into the next devnet until the current one is fixed.
- notes.json "Aggregator Role Design" [00:37:57]: - Potuz explained the mechanics: aggregators would still be sampled randomly from a restricted set; it's not a DoS vector because selection is random and limited per subnet.
- notes.json section "Networking Methodology and Seacast/Waggle Implementations" [00:45:43]: Seacast/Waggle work spans Kamil's Lighthouse branch, Csaba's Go (Prysm) implementation and vlad's in-progress Silver one; Kamil asked for a shared P2P spec.
    - Csaba is drafting a networking methodology document covering principles, best practices, and specific configurations for benchmarking; expected tomorrow.
      - Pari's approach: validate simulations against devnets at 100/200/300 nodes, then extrapolate simulations to 1,000–10,000 nodes.
      - Action: Pari to review Csaba's document once released.
    - Kamil (Lighthouse branch) reported on a Waggle-based fast proof broadcast protocol (only parts of seacast, by his own description):
      - [Protocol write-up](https://notes.ethereum.org/@kamilsa/rk_I4TMJme) and [Lighthouse branch](https://github.com/kamilsa/lighthouse/tree/leanvm-proof-broadcast).
      - Simulations with ~4,000 peers and 32K validators: Waggle+chunking yields 1.7 duplicate messages received vs. ~7 for gossipsub.
      - Current devnet-0 peak bandwidth observed at ~40 megabits up/down.
      - Branch is ready for Kurtosis testing with instructions available.
    - Csaba has a Go implementation of seacast on top of Prysm, running on Kurtosis:
      - Implements seacast's gossipsub binding first (closest to existing code), now adding Waggle binding.
      - Expected compatible with Silver's implementation; ready for testing by end of day or tomorrow.
    - Silver (vlad) is building a Rust seacast implementation based on Csaba's spec, targeting interop with Prysm.
    - Kamil raised the need for a shared P2P specification covering message signing, signature transmission, and other details not specified by seacast itself.
      - Kevaundray suggested Kamil align his Lighthouse branch to interop with Csaba's and vlad's implementations (both built on Csaba's seacast spec); Kamil replied that a spec is needed first. To continue async.
    - Barnabas and Csaba agreed that single-client testing should happen in Kurtosis first, with shared configs, before spinning up multi-client devnets.
      - Potuz disagreed for P2P specifically, noting separated nodes are needed to test networking properly.
    - Barnabas asked whether seacast/Waggle changes could be made backward-compatible to roll out on devnet-0; Csaba noted the issue is not backward compatibility but the hidden costs of restarting from scratch.
- notes.json "Attestation and Proving Timing Measurements" [00:58:48]: - Committee proving starts at ~4.5 seconds, well within the 6-second broadcast deadline at current sizes.

