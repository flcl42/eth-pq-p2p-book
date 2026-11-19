# #cell-level-deltas

Eth R&D Discord, category: Consensus Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-04-16

**nixo.eth** 22:22
<@106441459183423488>


### 2026-04-17

**barnabasbusa** 08:11
<@931591385545584640> <@720075860807254059> <@1000001410538151996>

**matthewkeil** 08:12
Hello 👋

**danielknopik** 08:12
👋

**jtraglia** 18:03
Is this the channel for "Cell Dissemination via Partial Message Specification" work?


### 2026-04-20

**danielknopik** 08:13
yeah, EIP-8136 & https://github.com/ethereum/consensus-specs/pull/4558

**barnabasbusa** 10:45
<@106441459183423488> can we get a gloas rebased pr too similar to this?

**marcopolo__** 15:38
yes, I'll open something today

**marcopolo__** 15:40
<@412614104222531604> can we run the blob-devnet-0 network in a partial-message-only mode for a bit?

**barnabasbusa** 16:07
it’s like that for 4 days now

**marcopolo__** 16:18
Why are there other non-partial-message nodes in the network then?

**marcopolo__** 16:19
What did you change? Maybe I'm misunderstanding the setup

**marcopolo__** 16:23
The goal with this change is to exercise only the partial message paths and remove the ability to fallback on full data columns.

**barnabasbusa** 16:27
which ones?

**marcopolo__** 16:31
I saw some teku nodes, but I guess they just missed their slot?

**marcopolo__** 16:31
Are the `-2` nodes running with partial messages on or off?

**barnabasbusa** 16:39
teku nodes aren’t online

**barnabasbusa** 16:39
all of them running partial on

**barnabasbusa** 16:58
you still see some nodes with the flag off ?

**marcopolo__** 17:40
I still see full data column traffic. I'm looking through the logs. I suspect this is due to gossiping IHAVEs

**marcopolo__** 22:41
Here's the bandwidth drop after we went to partial message only from the mixed state.
[attachment: Screenshot_2026-04-20_at_3.40.06_PM.png]

**marcopolo__** 22:43
The bandwidth savings are there, but I think it could be better. I suspect there's an issue where nodes are still gossiping full data columns with `IHAVE` even if the peer supports partial messages.

Take a look at this graph that just shows avg gossipsub datacolumn bandwidth for full data columns:
[attachment: Screenshot_2026-04-20_at_3.37.54_PM.png]

**marcopolo__** 22:49
We see the drop, but lighthouse supernodes are still sending a fair amount of full data columns out. <@1000001410538151996> , could you take a look? My hunch is that you might still be sending `IHAVE`s to peers about your full data columns. Those peers then request them and you end up sending out full data columns. This would be consistent with the behavior we see with non-supernode lighthouse nodes increasing their full datacolumn traffic.

The non-supernodes for Prysm also still see a fair amount of full datacolumn traffic. And notice it's a bit bursty. I think this is due to the "fanout" topics not properly being marked as partial message capable. Aarsh (sorry, I don't know how to tag you directly), I think there's a bug where we aren't passing in the "[Requests/SupportsPartialMessage](https://github.com/libp2p/go-libp2p-pubsub/blob/5cde33c38137d80c2d7cf3c2a5152ce7e7e05f49/pubsub.go#L1617)" `TopicOpt` when we join the topic to do a fanout (a publish to a column we aren't subscribed to).

**marcopolo__** 22:59
Aarsh, we need to pass these topic options anytime we would join a data column sidecar topic: https://github.com/MarcoPolo/prysm/blob/e8480a86afbf850505f5e023754b7266257d3175/beacon-chain/sync/subscriber.go#L627.

We currently only do that in `trySubscribeSubnets`, but that only does it for subnets we join. We don't do it for subnets we haven't joined but publish to when we are the proposer. For example, we probably need to do it [here](https://github.com/MarcoPolo/prysm/blob/e8480a86afbf850505f5e023754b7266257d3175/beacon-chain/p2p/pubsub.go#L104), and [here](https://github.com/MarcoPolo/prysm/blob/e8480a86afbf850505f5e023754b7266257d3175/beacon-chain/p2p/pubsub.go#L83), and anywhere else we call `.JoinTopic`. It might make sense to have this done by `JoinTopic` if it is datacolumn topic and we have the partial message flag set.

**marcopolo__** 23:00
This experiment was super helpful. Ty <@412614104222531604>

**barnabasbusa** 23:01
let me know if i can do anything else

**marcopolo__** 23:14
Glamsterdam question: What's the purpose of the `slot` field in the DataColumnSidecar? cc <@833706406699073536>

**marcopolo__** 23:44
Spec changes for Gloas started here: https://github.com/ethereum/consensus-specs/pull/5141 please review folks


### 2026-04-21

**__kasey__** 00:00
Specifically in gloas? Hmm I guess it’s mainly a light gossip verification check. Enqueue if block not seen & ensure it matches the slot of the block with the corresponding root.

**jtraglia** 00:11
Hmm I had to look it up. "ease of implementation" -- <@755590043632140352> [here](https://github.com/ethereum/consensus-specs/pull/4645). Now that I'm looking at it again, it doesn't feel all that valuable. I believe `DataColumnSidecar.beacon_block_root` alone would be sufficient.

**potuz** 00:44
No, this was an early request from Teku and I agreed at the time. The issue is that you may get the sidecar before you even heard of the block

**potuz** 00:44
It's easier to cache it and wait.

**potuz** 00:45
Same reason we added it to the envelope

**potuz** 00:45
When it's not strictly necessary, it makes our lives easier

**danielknopik** 08:57
someone seems to connect to the devnet, `16Uiu2HAm7yo4YKp6WLRMcvCdJL5VMLLwL1JxoJiGteJdo7q3mAh5`, which does not seem to be a ethpandaops node. It is not partial messages enabled.

**danielknopik** 08:59
actually, it is two nodes, one supernode, one non-supernode

**danielknopik** 08:59
I'll keep looking for other explanations though

**danielknopik** 10:01
We also have a bug where we forward full messages to peers requesting partials, so that causes additional traffic. Will roll out a fix

**aarshshahoffchain** 13:03
Hello 👋

**aarshshahoffchain** 13:06
<@106441459183423488> Yeah, I'll raise a PR for this 👍

**marcopolo__** 20:02
For reference, these are the charts I'm keeping an eye on: https://grafana.observability.ethpandaops.io/d/bfbnwkabmnoxsb/marco-cell-level-deltas-devnet-dashboard?orgId=1&from=now-12h&to=now&timezone=browser.

Daniel and Aarsh, after your changes take a look at the `Avg Gossipsub datacolumn bandwidth` chart. You should ideally see non-partial traffic reduce more. 

After we get those changes in and we fix the issues, I'd propose that we run the network full-columns only for a couple hours, then switch to partial-only so we can capture that drop. The drop we captured above was from mixed network to partial-only.


### 2026-04-22

**aarshshahoffchain** 12:33
I have deployed the fix for this to the blob-devnet-0 branch for Prysm. Should get deployed in an hour or so.

**danielknopik** 13:47
my fix isnt deployed yet, hope to do so by EOD


### 2026-04-23

**jtraglia** 13:45
Hey <@106441459183423488> regarding your PR to update Gloas specs, in general things look good. But I would prefer we wait to merge this until we make Gloas gossip validation specs executable, see [this issue](https://github.com/ethereum/consensus-specs/issues/4611). I believe it would make these checks a lot easier to understand. Does this seem reasonable to you? There is no rush, right?

**jtraglia** 13:46
I am hoping to have Gloas gossip specs updated within a few weeks. Currently at Deneb.

**marcopolo__** 15:49
I agree I would like executable specs, but why block the merge? This is defining what the existing fulu feature looks like in gloas. And matches the existing full data column changes. 

I’m happy the help get the validation rules updated as an executable later.

There is some urgency in that I’d like to have this implemented during interop next week.

**marcopolo__** 15:49
<@592004585506340885> (sorry didn’t reply to the message properly)

**jtraglia** 15:52
I see. Hmm. Okay let's get this merged soon then.

**jtraglia** 16:10
<@106441459183423488> but just to explain my original motivation... I find the whole added, removed, modified sections for validation checks to be incredibly hard to keep track of 😅 I was hoping to delay this so reviewing would be easier.

**marcopolo__** 16:12
I also don’t like that style. Would it be better if I just all the rules up front?

**jtraglia** 16:13
Nah, you're maintaining the current style in that file. I will fix everything later.


### 2026-04-24

**danielknopik** 09:45
Cell Level Deltas now in Lighthouses `unstable` 🚀

**danielknopik** 10:58
<@412614104222531604> I suggest you keep the devnet pointed at my branch though, so I can use it to push any fixes/improvements before they hit `unstable`

**jtraglia** 14:02
<@106441459183423488> merged your PR 🙂

**marcopolo__** 14:03
Thank you!

**marcopolo__** 14:28
<@1000001410538151996> is fix for the full data column traffic running on blob-devnet-0?

**danielknopik** 14:29
yeah, but the effect is not as I expected, so I am investigating further

**danielknopik** 16:03
Ok, the remaining traffic seems to only related to the non-partial-messages nodes running outside of the network. 

I do not have an explanation why LH seems have more traffic to those nodes than prysm. Maybe one of the things to investigate next week.

**danielknopik** 16:06
On the bright side - LH seems to have these nodes in its mesh still after days of almost only partial message activity, so non-partial messages nodes seem to survive in an otherwise partial message only network. Good to know.

**danielknopik** 16:07
Seeing that most of the times, cells "win the race" as per marcos dashboard, we also do not survive only because of those nodes

**danielknopik** 16:08
I fear that for pure partial messages networks we have to stick to local devnets and simulations


### 2026-04-25

**barnabasbusa** 04:08
do we suspect some random ppl running nodes against this network?

**barnabasbusa** 04:08
I wonder if some random CL nodes might be misconfigured and don't get banned - maybe with a different fork version?


### 2026-04-26

**danielknopik** 06:42
These nodes subscribe to the correct topics, so they have the correct fork digest


### 2026-04-27

**aarshshahoffchain** 08:08
<@1000001410538151996> 

"Seeing that most of the times, cells "win the race" as per marcos dashboard, we also do not survive only because of those nodes
I fear that for pure partial messages networks we have to stick to local devnets and simulations"

Please can you elaborate on what you mean ? What do you mean cells "win the race" and "we also do not survive only because of those nodes" ?


### 2026-04-28

**aarshshahoffchain** 05:54
I've been digging into the blob-devnet-0 metrics and the most confounding thing to me is that for Prysm supernodes, bandwidth usage is way higher when partial messages are enabled than when it is not:
[attachment: image.png]

**aarshshahoffchain** 05:55
This is for bytes sent out. Even though we've already made the fix to only send the header once per peer per topic.

**aarshshahoffchain** 06:01
But that's not the case for lighthouse. This seems correct:
[attachment: image.png]

**aarshshahoffchain** 06:01
I'll dig into what's going in. Something's wrong on Prysm in this case.

**aarshshahoffchain** 06:02
<@1000001410538151996> I assume you only send the header once per peer per groupId/block ?

**aarshshahoffchain** 06:26
Hmm, this dosen't look right too. Prysm super nodes when partial=false consume way way less bandwidth than LH super nodes with partial=false.
[attachment: image.png]

**aarshshahoffchain** 07:00
<@106441459183423488> Is there a way to query Gossipsub to see whether a given peer supports the partial message extension or get a list of partial message peers for a given topic ?

**danielknopik** 07:13
note that `partial` does not denothe whether the node is in partial node, but just whether the actual traffic is partial or full

**danielknopik** 07:14
currently, all nodes we host support partial messages

**danielknopik** 07:14
yes

**danielknopik** 07:18
"win the race" as per this metric (https://github.com/ethereum/beacon-metrics/pull/21/changes#diff-440458e6e1041f20e92ba447736eb7ec38102c8cffbd5b01583973e730c804b0R67): "How often the partial message first completed the column."

**danielknopik** 07:28
"we also do not survive only because of those nodes": If there was a serious issue with partials, this metric would show that full columns would finish the columns much more often - implying that data availability checking would not complete anymore without the remaining full message nodes

**aarshshahoffchain** 08:10
Ah, right. It's the actual partial cells traffic a node is pushing out vs full columns a node is pushing out (even though it support partial messages , it has to send full messages to nodes that don't support it)

**aarshshahoffchain** 08:11
<@1000001410538151996> 

"Ok, the remaining traffic seems to only related to the non-partial-messages nodes running outside of the network. "

Out of curiosity, How did you determine this ? Does rust-libp2p have a way for you to lookup if a given peer support partial messages or not ?

**danielknopik** 08:42
I looked at rust-libp2p's log, and got the peer ids we are sending full messages to

then, I used Dora to check if these nodes are known to us and lighthouses /debug/peers endpoint to get metadata such as the versions used. the nodes use some old lighthouse version

**aarshshahoffchain** 08:52
<@1000001410538151996> Where can you lookup peerIDs on Dora ?

**danielknopik** 08:55
https://dora.blob-devnet-0.ethpandaops.io/clients/consensus

right now it might be broken because it is showing only one node 🤔 cc  <@412614104222531604>

**aarshshahoffchain** 11:27
<@106441459183423488> Is there a way we can lookup if a given peer supports partial messages for a given topic in go-libp2p-pubsub ? I wanna build some instrumentation around  what peers in our mesh for a given topic request/support partial messages vs full messages.

**aarshshahoffchain** 11:28
Otherwise, I can try and PR this. Looks like this (does this mesh peer support partial messages for a given topic ?) should be in go-libp2p-pubsub rather than the app layer.

**barnabasbusa** 12:19
its working now

**aarshshahoffchain** 14:56
<@106441459183423488> <@833706406699073536> Yeah, the other problem worth discussing is that given how scoring for partial peers works in (go-libp2p-pubsub + prysm), a peer that sends only one cell gets the same scoring bump for the "MeshMessageDeliveries" and the "FirstMessageDeliveries" components that a full message peer gets when it delievers a full message.  This means that a partial message capable peer that sends only one cell at a time can eventually score much higher in gossipsub than a full message peer and it's easy for the mesh to be overtaken by partial message peers only. What makes this worse is that a partial message capable peer that sends any cell at all always gets credit for "FirstMessageDeliveries" even if we have seen that cell already because cells are validated and peer feedback is given asynchronously in a go-routine in Prysm (see partial.go).

There is a random element in mesh membership where we graft random peers into the mesh irrespective of their score and this can help full message peers but (oppurtunistic grafting + pruning based on scores) means we will eventually start filling up the mesh with only partial message capable peers.

**aarshshahoffchain** 14:58
Does that make sense ? I'd love to discuss solutions to this in our WG call. In the meantime, I'm gonna get instrumentatio (logging/metrics)  in place to prove this and think about what changes we need in scoring to prevent this.

**marcopolo__** 17:47
<@1000001410538151996> Can you point me to the lighthouse equivalent of the "DA Waited Time" metric I have in my dashboard?

**danielknopik** 18:59
`beacon_block_delay_available_slot_start`
```
        // The time the block became available after the start of the slot. Available here means
        // that all the blobs have arrived and the block has been verified by the execution layer.
```

**marcopolo__** 21:01
<@1425510242749251606> have you seen the "Average mesh size per consensus_client" chart? That gives you what you want I think.

**marcopolo__** 21:05
<@1425510242749251606> , I don't think this fix works: https://github.com/OffchainLabs/prysm/commit/e28374e26f38439c69c32a27fdf22681045f6efe. The `DataColumnSubnetTopicFormat` has formatting strings inside ("%d", "%x"). That won't match your strings.Contains.

You probably meant: `strings.Contains(topic, GossipDataColumnSidecarMessage)`


### 2026-04-29

**aarshshahoffchain** 06:39
<@106441459183423488> Pushed the fix and confirmed on Loki it's working


"""
[2026-04-29 06:25:50.63]  INFO p2p: Joining data column sidecar topic with partial messagestopic/eth2/ee30a857/data_column_sidecar_122/ssz_snappy ...
"""

Will look at the bandwidth metric in a few hours to confirm the drop 👍

**sukunrt** 07:46
is there a doc for scoring? the specs dont have much detail here.

**aarshshahoffchain** 08:57
<@477396362917576713> You can just look at go-libp2p-gossipsub scoring for partial messages to start with. It's very binary (good message/bad message) and gives as much credit for a  partial message (no matter how small it is) as it does for a full message (with the added pressure of full message peers having to be first/near-first for a message from time to time where as partial message peers have no such presurre/penalty).

**aarshshahoffchain** 08:57
We can discuss in more detail in tomorow's WG call and I can put together a doc after that that includes our discussions tomorrow.

**aarshshahoffchain** 10:00
<@106441459183423488> Okay this looks good now post deployment. Thanks !

The impact is more pronounced for non-super nodes  because even earlier, super nodes would subscribe to all data column topics with the partial extension enabled and so when they did  do a broadcast as a proposer, the broadcast would go via the partial extension. That is not the case for non-super nodes. They join a topic lazily during the broadcast (and because of the bug, the partial extension was disabled during this lazyy join).
[attachment: image.png]

**danielknopik** 12:38
can we prepone the working group call tomorrow? <@106441459183423488> <@1425510242749251606> 
right now it collides with dinner. 1h or 1,5h earlier would be ideal. can combine with a breakout here

**aarshshahoffchain** 13:05
Works for me

**marcopolo__** 14:22
let's schedule for an hour earlier

**marcopolo__** 20:24
<@412614104222531604>, did you add network latency between nodes on this network?

**barnabasbusa** 20:26
we a tool https://github.com/ethpandaops/brakebear for this

**marcopolo__** 20:27
yes?

**marcopolo__** 20:27
Looking at logs, I thought I saw ~80ms latency between nodes, but just wanted to check

**barnabasbusa** 20:32
yeah we were discussing this to add some additional latency

**barnabasbusa** 20:32
happy to remove it

**marcopolo__** 20:32
nono, I want it. Thank you

**danielknopik** 21:10
Awesome, done


### 2026-04-30

**__kasey__** 09:51
It looks like the calendar event already moved but just to confirm we're talking about 3pm UTC, right?

**aarshshahoffchain** 11:04
<@106441459183423488> <@477396362917576713> I'd like for us to spend some time  discussing scoring of partial messages in Gossipsub in today's WG call please.

**__kasey__** 12:50
<@412614104222531604> do you remember why you chose this geth image for blob-devnet-0? `jrhea-test-json-premarshal-blobsbundle`

**barnabasbusa** 13:04
it was to test different marshalling methods

**barnabasbusa** 13:04
to make it quicker to unmarshall engine api

**__kasey__** 13:05
ahh nice. Is there an image that has this + gloas changes?

**sukunrt** 13:18
I think this is the primary open question right now % the getBlobsV3 latency. 
I sent this list of questions to marco last night. His comments are inline. Might be useful for the discussion.
[attachment: gossip-scoring-partial.md]

**sukunrt** 13:38
There's a getBlobsV4 proposed for gloas for sparse blob pools. We should update the gloas specs to use this for fetching blob data. https://github.com/ethereum/execution-apis/pull/774

**aarshshahoffchain** 14:32
Hey is the WG call right now or in 30 mins ?

**__kasey__** 14:38
Should be 30 (aka 22)

**barnabasbusa** 14:51
sorry dont think I'll be able to make that

**barnabasbusa** 14:51
happy to adjust anything you guys need on the devnet

**danielknopik** 17:01
Marius implemented hasblobs fairly quickly https://github.com/ethereum/go-ethereum/pull/34859


### 2026-05-01

**aarshshahoffchain** 06:31
Okay, so we use HasBlobs to fetch the list of available cells and then use GetBlobsV3 to actually fetch  the cells ?

**aarshshahoffchain** 07:25
<@1000001410538151996> Were there any discussions with the other EL implementations on their timeline for this ?

**danielknopik** 07:27
ethrex seemed to be eager. Actually wast able to get to talk to everyone yesterday as everyone was heading to dinner already

**danielknopik** 07:27
I will implement this in lighthouse today and ask barnabas to deploy marius's branch so that we get an early feeling for the impact 💪

**aarshshahoffchain** 07:34
Wait <@1000001410538151996> Did you see the latest message by Kamil on the cell level deltas TG  group ? Looks like GetBlobV4 is much much faster than GetBlobsV3

**aarshshahoffchain** 07:35
If that is true, we can just get away with using GetBlobsV4 rather than using HasBlobs at all man.

**danielknopik** 07:35
which is suspicious

**danielknopik** 07:35
sounds more like a bug in GetBlobV3. There is no reason why V4 should be 100x faster....

**danielknopik** 07:36
or the benchmark is borked

**aarshshahoffchain** 07:45
Yeah I agree, but if it is a bug in GetBlobsV3, might as well wait for the fix instead of going down the HasBlobs route no ?

**marcopolo__** 14:57
The fact that several different EL implementations behave this way makes me doubt this is a bug. It seems like this is a expensive operation.

HasBlobs on the other hand does seem like it can be implemented efficiently using only in-memory data.

<@1425510242749251606>, to answer your question, you would use hasBlobs to get the availability bitmap and send that right away while you make a background request to getBlobs.

**marcopolo__** 14:58
<@477396362917576713> do you have the notes from yesterday?

**bosulmun** 15:13
> HasBlobs on the other hand does seem like it can be implemented efficiently using only in-memory data.

It is true. The data on TG group is based on sparse blobpool branch, and getBlobsV3 under sparse blobpool is slower than that on master. Regarding the latency on getBlobsV3 in devnet, we can check otel on grafana to get more information. Still investigating how to enable that ...

**sukunrt** 15:38
Havent polished them though

https://hackmd.io/gXPFY4lmQ_OXmjvs37O9eg

**.just_kk** 16:00
In geth master benchmarks GetBlobsV3 is good. ~1ms or so. Not clear why it was slow in the  devnet

**marcopolo__** 16:05
how are you benchmarking this? Are you even touching the disk?

**marcopolo__** 16:08
<@412614104222531604> a couple questions from looking at https://dora.blob-devnet-0.ethpandaops.io/slots.
1. why are there missed slots? Why does teku appear?
2. why is there so much variation in the blob count per slot? Is it due to the missed slots above?

**barnabasbusa** 17:39
1. teku was shut down to reduced noise of non partial messages. As of today their implementation should be done, i should be able to roll it out soon

**.just_kk** 19:42
I checked
Indeed benchmarks were using in memory db. Let me run a Kurtosis and check it there


### 2026-05-02

**sukunrt** 12:20
Does this mean json encoding decoding is fine and not the bottleneck?

**.just_kk** 15:31
Yeah, more likely problem with slow database access


### 2026-05-04

**aarshshahoffchain** 09:54
<@1057495364564946944>  Why is getBlobsV3 on sparse blob pool slower than getBlobsV4 ?

**bosulmun** 10:41
Because the sparse blobpool does not keep blobs in the mempool(only cells), while getBlobsV3 expects them. So we need to recover them on demand. Regarding this problem I want to take a closer look and see whether we can cache some of them

**marcopolo__** 22:06
Here's a shadow (ethshadow) simulation of a 128 node network with 64 supernodes and split between prysm and lighthouse with different getBlobs latencies.

[250ms latency](http://149.248.12.203:3000/d/bfbnwkabmnoxsb/marco-cell-level-deltas-devnet-dashboard?orgId=1&from=2000-01-01T00:00:00.000Z&to=2000-01-01T00:40:00.000Z&timezone=browser)

[0ms latency](http://149.248.12.203:3000/d/bfbnwkabmnoxsb/marco-cell-level-deltas-devnet-dashboard?orgId=1&from=2000-01-01T00:00:00.000Z&to=2000-01-01T00:40:00.000Z&timezone=browser)

Don't read too much into this yet, I need to double check the setup. But I'm very happy that I was able to get a simulation with our actual code running.

**marcopolo__** 22:10
I think we can scale this up to 1000 simulated nodes. and even more if we rent a beefy server. Did you know you can rent ec2 instances that have 32TB of ram?


### 2026-05-05

**danielknopik** 10:19
speaking from experience, they can be a bit picky with approving quotas for these. better than microsoft and google though...

**danielknopik** 10:20
btw, the dashboard seem to be dead on my end


### 2026-05-06

**danielknopik** 14:01
<@412614104222531604> to gather some data on getBlobs latency and potential hasBlobs impact, could you please deploy https://github.com/ethereum/go-ethereum/pull/34859 for geth to blob-devnet-0? I am working on a LH prototype I want to test on there

**barnabasbusa** 14:06
all geth can run this?

**danielknopik** 14:07
yes. it just introduces the new engine api call, so by itself it should not influence the network (famous last words)

**barnabasbusa** 14:11
rolled on lighthouse-geth-super-1

**barnabasbusa** 14:12
also added tracing OTEL

**barnabasbusa** 14:12
not sure if you also want that enabled for lighthouse?

**danielknopik** 14:12
would be great!

**barnabasbusa** 14:18
Rolled all geth/lighthouse

**barnabasbusa** 14:18
enabled tracing on all geth/lighthouse pairs

**barnabasbusa** 14:18
we still good with `ethpandaops/lighthouse:dknopik-partial-columns` ?

**danielknopik** 14:18
yep, using that branch to point at whatever i want deployed.

**barnabasbusa** 14:18
ok

**barnabasbusa** 14:19
sgtm

**danielknopik** 14:19
ty!

**.just_kk** 14:53
FYI, running kurtosis locally with 20 blobs/block (latest-unstable lighthouse with partial messages enabled + geth). GetBlobsV3 is like ~30ms on average, which I think should be fine.

What was the setup when we had slow GetBlobsV3?
[attachment: image.png]

**marcopolo__** 19:13
FYI, running kurtosis locally with 20


### 2026-05-07

**.fjl** 10:05
regarding sparse blobpool devnet, can we please get Tempo drilldown enabled on the pandaops Grafana

**.fjl** 10:06
also for some reason it seems the geth instances from this devnet are not submitting any traces

**bosulmun** 10:09
*cell level delta devnet

**bosulmun** 12:42
<@412614104222531604> The hasBlobs changes didn't include the premarshal optimization. I’ve rebased them. Could you replace geth nodes with this PR again? 🥲 https://github.com/ethereum/go-ethereum/pull/34859 And also if you can enable the traces on grafana it will be very good for finding the reason of slow getBlobs responses

**barnabasbusa** 12:44
<@84562395988508672> <@181594452228308992> is this easily achievable?

**barnabasbusa** 12:45
https://discord.com/channels/595666850260713488/892088344438255616/1359822239087722598 you can trigger a new build on the pr, and the image gonna be rolled out automagically


### 2026-05-08

**aarshshahoffchain** 07:16
Hi, hoping to  get the prysm build out for using HasBlobs today as well

**danielknopik** 11:19
<@412614104222531604> on blob-devnet-0, Teku is running again, without partial columns enabled, is that intentional?

**barnabasbusa** 11:23
nope

**barnabasbusa** 11:23
Ill check

**barnabasbusa** 11:26
i have exited teku validators

**barnabasbusa** 11:26
and yeeting those machines

**barnabasbusa** 11:26
will onboard them once their implementation is fully cooked

**aarshshahoffchain** 11:46
Hey <@412614104222531604>  

Do we have a geth image for https://github.com/ethereum/go-ethereum/pull/34859 that I can use for Kurtosis testing locally ?

**barnabasbusa** 11:51
yes

**barnabasbusa** 11:52
https://hub.docker.com/r/ethpandaops/geth/tags?name=has-blobs

**barnabasbusa** 11:52
you can search

**barnabasbusa** 11:52
and you can also trigger any image builds ad hoc if you missing an imaeg

**barnabasbusa** 11:52
https://discord.com/channels/595666850260713488/892088344438255616/1359822239087722598

**barnabasbusa** 12:18
apologies I accidently killed all lighthouse nodes, they should be resyncing now with checkpoint sync

**jtraglia** 19:51
<@106441459183423488> <@477396362917576713> I've just made this PR to split out this feature from the core specs. Thoughts?
* https://github.com/ethereum/consensus-specs/pull/5226


### 2026-05-11

**parithosh** 08:01
<@412614104222531604> did you push your changes for blob-devnet-0? the image ansible config shows is `jrhea-test-json-premarshal-blobsbundle` but bosul wants to run `mariusvanderwijden-has-blobs`

**parithosh** 08:01
also are otel traces enabled?

**barnabasbusa** 08:02
did you pull latest changes? 😂

**barnabasbusa** 08:02
https://klipy.com/gifs/uno-uno-reverse-4--k01KRB0Y5ZBRZ3BP8KCE18XHN54

**barnabasbusa** 08:02
https://github.com/ethpandaops/blob-devnets/blob/master/ansible/inventories/devnet-0/group_vars/all/images.yaml#L12

**parithosh** 08:02
ah lol

**barnabasbusa** 08:02
https://github.com/ethpandaops/blob-devnets/blob/master/ansible/inventories/devnet-0/group_vars/geth.yaml#L29-L31

**parithosh** 08:02
tqtq

**aarshshahoffchain** 09:52
<@412614104222531604> Is there a way to ensure in the Kurtosis config that the spammor only submits blobs tx to a specific client ?

**aarshshahoffchain** 09:52
My current spammor config is:

"""
spamoor_params:
  image: ethpandaops/spamoor:master
  max_mem: 4000
  spammers:
    - scenario: eoatx
      config:
        throughput: 200
    - scenario: blobs
      config:
        throughput: 20
"""

**barnabasbusa** 09:53
yeah

**barnabasbusa** 09:53
you can do `client_group`

**aarshshahoffchain** 09:53
Can you help me with a sample config please ?

**barnabasbusa** 09:54
```
spamoor_params:
  image: ethpandaops/spamoor:master
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
        client_group: prysm-geth-1
```

**aarshshahoffchain** 09:55
Thanks !

**barnabasbusa** 09:56
[attachment: Screenshot_2026-05-11_at_11.56.00.png]

**barnabasbusa** 09:56
looks like thats not an actual group lol

**barnabasbusa** 09:56
you can use client_group: 1 tho

**barnabasbusa** 09:56
I'll add the full name of the client in it too

**aarshshahoffchain** 09:58
I am doing this for local testing so will the use the right group.

**aarshshahoffchain** 10:25
Okay, pushed the change to use HasBlobs for prysm to blob-devnet-0. Will wait an hour for it to get deployed and then look at the logs/metrics to ensure it is working.

**aarshshahoffchain** 12:18
<@412614104222531604> Do the geth images for prysm on blob-devnet-0 also have the HasBlobs changes ?

**barnabasbusa** 12:18
yes

**barnabasbusa** 12:19
you can trigger an image build manually too if you wanna make it faster

**barnabasbusa** 12:19
https://discord.com/channels/595666850260713488/892088344438255616/1359822239087722598

**aarshshahoffchain** 12:27
Okay, looks good at the start. Will let it soak for some time and revisit logs/metrics:
[attachment: image.png]

**barnabasbusa** 12:45
can I get a tldr on getBlobv3 vs hasBlob vs getBlobv4?


### 2026-05-12

**sukunrt** 10:33
<@412614104222531604> I don't know the state of development but this is how I understand it. 

- getBlobsV3: takes a list of versioned hashes and returns the entire blob, not just the cells we're interested in.

  In partial messages, fetching existing blobs from EL is in the forwarding path for gossipsub. In metrics we see this call taking 100-500ms time. So we have two options to improve this. 

- getBlobsV4: This is a proposed API for sparse blobpool change. This API returns only the cells we need and not the entire blobs. Compared to V3 this will improve performance because there's less data to send across to the CL. 

- hasBlobs: This should fix this completely. It will return whether or not the blobs/cells are present in the EL. It won't return the data itself which is fine for us because all we care about is which blobs are available and which aren't for the purpose of sending our partsMetadata to our partial message peers. We can fetch the data in parallel with the getBlobsV3 or getBlobsV4 call.   

I think we're going for hasBlobs because it'll help supernodes and ELs can cache presence / absence of blobs in memory and not need a disk access for this API.

**barnabasbusa** 10:35
can we do v4 without v3? 
What's the implementaiton dependnecy graph look like?

**danielknopik** 11:08
I am not an EL dev, but i see no reason why a client should not be able to support v4 only. 

but I believe all clients already support v3

**barnabasbusa** 11:09
All ELs support v3
geth supports v4

I'm asking about the CL depenedency mainly, as only 2 clients have done v3 and no upstream project has done v4 yet

**barnabasbusa** 11:09
And the question is whether CLs could just to v4 without v3

**danielknopik** 11:13
ah, makes sense

AFAIK, there is no use case that is covered by v3 but not by v4. Or in other words, once LH is extended to support v4, it will always use it if the connected EL supports it

**danielknopik** 11:14
and of course other CL clients can just implement v4 as soon as it is widely supported on EL

**aarshshahoffchain** 11:25
Yeah and there is absolutely no need to add support for v4 right now atleast for the partial cells workstream

**aarshshahoffchain** 11:25
(HasBlobs + GetBlobsV3)  should be enough. IIUC, we didn't find any conclusive evidence that v4 is faster than v3.

**aarshshahoffchain** 11:26
<@412614104222531604> Could you check what's going on on blob-devnet-0 ? Red across the board :
[attachment: image.png]

**barnabasbusa** 11:32
cc <@1057495364564946944> is there a speed diff in the EL side in going from v3 to v4?

**barnabasbusa** 11:33
cc <@316280621783580673> <@277500722655002624> nethermind is crashing hard:`ssh devops@prysm-nethermind-super-1.srv.blob-devnet-0.ethpandaops.io`

**__flcl** 11:34
Oh yeah fixing it rn

**aarshshahoffchain** 11:34
For the non-sparse blobpool PR I meant * (i.e. there is no diff in perf b/w v3 and v4)

**barnabasbusa** 11:35
Right so if we have sparse blobpool that could work with v3?

**barnabasbusa** 11:35
I mean you would still need to update all the engine methods to use v4 no ?

**aarshshahoffchain** 11:36
If we have sparse blobpool, v4 is faster than v3 yes. So upgrading the  CL to v4 in that case will get us a perf improvement.

**__flcl** 11:36
We support v4 now, just need to push to the branch

**barnabasbusa** 11:37
can you add the v4 support to your branch too?

**barnabasbusa** 11:37
I think it could be good to bundle v3/v4 testing together potentially

**barnabasbusa** 11:37
unless you still trying to finish up v3 testing

**barnabasbusa** 11:37
also where does the hasBlob stuff play a role? Is that sitting between v3 and v4?

**aarshshahoffchain** 11:39
That is a lot more work and I'd like to do it outside the partial cells workstream as a seperate workstream of it's own. As I said, without the sparse blobpool, there is no meaningful perf diff b/w v3 and v4.

What HasBlobs gets us is a quick way to answer "what blobs do I have in the EL mempool" without doing a disk read (GetBlobsV3/V4 always hit the disk). Then we can quickly advertise our missing cells so nodes can start sending us those. IMO, it's orthognal to V3/V4.

**aarshshahoffchain** 11:40
We can do (HasBlobs + GetBlobsV4) or (HasBlobs + GetBlobsV4)

**.just_kk** 11:41
Can we please get tempo traces from the geth running with GetBlobsV3? It is still not clear why it is so slow. I can't find it in the grafana

**barnabasbusa** 11:42
you mean v3 or v4

**danielknopik** 11:44
Note that there was some talk about caching the blobs to make GetBlobs faster, which might make the HasBlobs idea obsolete

**danielknopik** 12:58
Other topic, how about testing this on hoodi? :)

**aarshshahoffchain** 13:00
<@1000001410538151996> I think we should let the (HasBlobs + GetBlobsV3) changes soak on blob-devnet-0 and then move to Hoodi once the metrics look good ? But, totally up for it. I think it will give us a lot more meaningful feedback/confidence on our work.

**barnabasbusa** 13:08
have you merged to unstable?

**barnabasbusa** 13:09
I'm happy to roll unstable on hoodi, but not a random feature branch

**danielknopik** 13:10
partial columns in general are merged, the recent stuff such as hasblobs not yet

**barnabasbusa** 13:11
Should I roll unstable on the devnet then?

**danielknopik** 13:13
Personally, I prefer if you keep `partial-columns`, so that i can point it at stuff i want on the devnet (like the recent hasblobs experiment) without having to ask you to switch the deployed branch every two days. But we can also switch if you prefer

**barnabasbusa** 13:14
its up to you

**aarshshahoffchain** 13:18
<@412614104222531604> Which nodes on Hoodi are you rolling this to ?

**barnabasbusa** 13:20
first im just gonna roll on 5k validators

**barnabasbusa** 13:20
lh also has 100k validators on hoodi

**barnabasbusa** 13:20
you can also ask them to roll out on a fwe

**danielknopik** 13:20
wrong daniel :D

**danielknopik** 13:21
yeah I am also going to discuss this internally, should be fine

**barnabasbusa** 13:21
oops 😂

**barnabasbusa** 13:21
well I'm gonna roll unstable on hoodi

**barnabasbusa** 13:21
if it has partial cells anyways

**barnabasbusa** 13:21
and once you have the hasBlobs feature added and merged to unstable i can redeploy it

**danielknopik** 13:22
yeah, dont forget `--enable-partial-columns`

**barnabasbusa** 13:22
right

**barnabasbusa** 13:25
Done

**barnabasbusa** 13:27
oh f

**barnabasbusa** 13:27
host is out of disk 😂

**barnabasbusa** 13:27
500GB of blobs

**barnabasbusa** 13:33
yote those blobs

**barnabasbusa** 13:33
might run out of disk again

**barnabasbusa** 13:33
not sure why its 500 gb of blobs when it should be really at most 404 gb

**barnabasbusa** 13:34
https://dora.hoodi.ethpandaops.io/blobs at least according to this


### 2026-05-13

**jtraglia** 04:49
<@106441459183423488> <@477396362917576713> and others, if you have time, please review the [`validate_partial_data_column_sidecar_gossip`](https://github.com/jtraglia/consensus-specs/blob/7d9a1482b14107305c6d7fd8d0948995c6b947fd/specs/fulu/partial-columns/p2p-interface.md#partial-messages-on-data_column_sidecar_subnet_id) function I've created in [this PR](https://github.com/ethereum/consensus-specs/pull/5246). There are [a bunch of tests](https://github.com/jtraglia/consensus-specs/blob/7d9a1482b14107305c6d7fd8d0948995c6b947fd/tests/core/pyspec/eth_consensus_specs/test/fulu/networking/test_gossip_partial_data_column_sidecar.py) too 😅

**aarshshahoffchain** 05:30
<@412614104222531604> What would it take for you to deploy Prym's partial columns work to all the Hoodi prysm nodes run by EthPanda ?

**aarshshahoffchain** 05:32
Note that develop is our release branch so we can't merge to it yet. Can we get the feature branch deployed to Hoodi ?

**aarshshahoffchain** 05:32
<@1000001410538151996> Also wanted to understand what "unstable" is for LH. Is it your release branch/if not, what's it used for ?

**barnabasbusa** 06:17
it’s their release branch

**aarshshahoffchain** 06:39
Seeing a lot of these getBlobs timeouts in both prysm-geth & lh-geth logs on blob-devnet-0:

Both LH and Prysm with Geth are unhealthy at https://dora.blob-devnet-0.ethpandaops.io/validators/summary

"""
026-05-13 11:59:15.776    
May 13 06:29:15.776 ERROR Error fetching or processing blobs from EL    error: RequestFailed(EngineError(Api { error: HttpClient(, kind: timeout, detail: request or response body error) })), block_root: 0x8556915d82e42ce7c9c60580597c6dc243ddde3a548aea413b55a62f0ca9015f, index: 0
"""

"""
27    
[2026-05-13 06:31:56.82] ERROR sync: Failed to process sidecars from execution from block error=process data column sidecars from execution: reconstruct data column sidecars: fetch cells and proofs from execution client for block 0x299cb41a976b61ee202f533fe43c89eb6b42f2020e62c4298529980e8619f424: get blobs V2/3: timeout from http.Client root=0x299cb41a976b61ee202f533fe43c89eb6b42f2020e62c4298529980e8619f424 slot=802211
    2026-05-13 12:01:56.827    
[2026-05-13 06:31:56.82] ERROR sync: Could not handle p2p pubsub error=process data column sidecars from execution - slot 802211, root 0x299cb41a976b61ee202f533fe43c89eb6b42f2020e62c4298529980e8619f424: reconstruct data column sidecars: fetch cells and proofs from execution client for block 0x299cb41a976b61ee202f533fe43c89eb6b42f2020e62c4298529980e8619f424: get blobs V2/3: timeout from http.Client 
"""

**danielknopik** 07:50
yeah, it is our trunk/main/master


### 2026-05-14

**marcopolo__** 14:41
Hey folks, I won’t be able to make today’s meeting. But I expect to make future ones. Could someone please take notes so I can review later?

**marcopolo__** 14:43
If someone else wants to drive this meeting feel free, but we could also exchange notes async.

**sukunrt** 14:48
I can take notes / drive. But i would prefer to move it to next week unless people have something pressing to discuss. 

The thing on my mind is the has blobs api and the corresponding changes. Do people want to discuss that on a call today?

**__kasey__** 16:11
I was in the meeting waiting on the host for a minute but no one else was around. Maybe we just push to next week. FYI Aarsh has [a pr](https://github.com/OffchainLabs/prysm/pull/16774) up for using hasBlobs to accelerate the initial bitmap determination.

**__kasey__** 16:12
We also discussed using hasBlobs (if available) whether or not partial messages is enabled. We can use it in the loop where we keep polling the EL if the initial getBlobsV2 fails (or v3 fails to return all cells). The assumption being that this call is a lot cheaper, so we can avoid wasted resources/time when the set of blobs in the EL hasn't changed.

**aarshshahoffchain** 16:51
Hey Folks,

I'll be out from tomorrow to 24th May. See you'll when I'm back. In the meantime, we're gonna work on getting one last review for the partial cells works in the prysm team and we can then merge that work into our develop branch.


### 2026-05-15

**danielknopik** 09:09
Rolled out to sigp hoodi nodes as well. fingers crossed the few partial-enabled nodes in the network actually peer with each other! :)


### 2026-05-19

**raulvk** 17:19
hm, on the getBlobsV3 Geth perf investigation. i suspect this trace is a red herring: on surface it looks like serialization is the hotspot. but i think what's lurking underneath is series of page faults that end up hitting disk because Go KV stores return mmap'ped slices.

this would also explain the high variability we're seeing across calls with same/similar blob counts. as a next step, i would take a cpu profile -- that will get to the bottom. pinging <@209113407750799360> <@1057495364564946944> <@857052906495017000>
[attachment: image.png]

**bharath.vedartham** 18:04
i think you want <@412614104222531604> 😛

**barnabasbusa** 18:06
I think Barbalute knows more about this than me 🤣Maybe <@604062686623432740> can help too?

**jonny.derp** 19:04
im just stumbling across this convo so i might not have all the context. 117ms for the encoding step for GetBlobs seems high. I ran some benchmarks awhile back and clocked the encoding step for GetBlobs (72 blobs) at something around 20ms.

**barnabasbusa** 19:08
has your improvements made it back to master?

**barnabasbusa** 19:09
we are running marius’s hasBlobs branch

**jonny.derp** 19:10
not yet, but very close. Felix wanted to clean up the custom encoding to make it a bit more maintainable going forward. I think he's done and ready to merge 🤞

**raulvk** 19:18
i did wonder why barnabas had changed his alias when i tagged him

**jonny.derp** 19:21
what's the setup? are you just connected to a testnet and capturing random calls to GetBlobs? if so, there's going to be a variance  between 1 blob and 72.


### 2026-05-20

**jonny.derp** 18:34
okay it just merged fyi

**barnabasbusa** 18:35
<@360491619402776577> can you rebase your hasblob branch please?


### 2026-05-21

**mariusvanderwijden** 06:26
Rebased

**.fjl** 07:17
we have just merged hasblobs to master

**barnabasbusa** 09:53
Rolled latest geth/master to blob-devnet-0

**jtraglia** 14:00
<@477396362917576713> do you want to review this before the PR is merged? Hoping to merge it soon.

**sukunrt** 16:49
Whoops sorry. I can review tomorrow. 

If you want to merge thats also fine, we can fix any issues in a followup pr.

**jtraglia** 16:49
No worries, sounds good! I will merge it today so I can get started on Gloas gossip functions.


### 2026-05-27

**aarshshahoffchain** 08:47
Hey Guys 👋 

I'm back

**bosulmun** 12:53
Hi, we found that Prysm and Lighthouse are using different buckets for the getBlobs latency histogram, and this seems to be the reason for the 10s latency spike.
I opened a PR on Prysm to fix this (https://github.com/OffchainLabs/prysm/pull/16844) 
Before combining the two metrics ->
[attachment: image.png]

**bosulmun** 12:54
We are working on improving the latency, but it would be nice to have more accurate statistics in the meantime 🙂


### 2026-05-28

**danielknopik** 07:10
https://dora.blob-devnet-0.ethpandaops.io/ 503s for me. cc <@412614104222531604>

**barnabasbusa** 08:18
checking

**barnabasbusa** 08:24
back up now

**aarshshahoffchain** 12:24
Hey <@1057495364564946944> https://github.com/OffchainLabs/prysm/issues/16844 has been deployed to the partial cells branch for blob-devnet-0. Should be up in some time.

**aarshshahoffchain** 13:47
<@412614104222531604> Please can you create a service token for me on the blob-devnet-0 Grafana ? Using username/password with Grafana MCP is really tricky

**barnabasbusa** 13:57
what are you trying to do?

**aarshshahoffchain** 14:09
<@412614104222531604> Setup a Grafana MCP so I can ask Claude to read Charts -> look at the corresponding code and periodically flag is something looks off.

**aarshshahoffchain** 14:10
https://grafana.com/docs/grafana/latest/developer-resources/mcp/

**aarshshahoffchain** 14:11
It can also query logs, flag errors etc. It's really cool (once I get it working that is)

**marcopolo__** 16:00
Meeting agenda: 
```
### 2026-5-28
- Client Updates
    - Prysm
    - Lighthouse
- Hoodi Status & Discussion
- Simulation Updates @marco
```

**aarshshahoffchain** 16:03
I've joined the call

**marcopolo__** 16:04
I'm here?

**marcopolo__** 16:04
maybe a split meeting?

**marcopolo__** 16:04
Where are you all at?

**aarshshahoffchain** 16:04
Huh, what's the link for today ?

**aarshshahoffchain** 16:04
I'm at https://meet.google.com/mxx-dbdi-pzg?authuser=0

**danielknopik** 16:04
apologies, I can not join today

**marcopolo__** 16:04
Should be the same as always (but my invite got messed up)

**danielknopik** 16:05
there is a bug fix/general enhancement i rolled out recently https://github.com/sigp/lighthouse/pull/9361

**danielknopik** 16:05
otherwise no updates, gloas work fell behind testing and final fixes for the upcoming release

**aarshshahoffchain** 16:12
<@1000001410538151996> Are you guys already working on Gloas changes for partial columns ? Do you have an ETA on when you'd have that in your release branch ?

**danielknopik** 16:13
Yes we are. No ETA yet, I hope in the week after next

**marcopolo__** 16:18
<@412614104222531604> can I get permissions to view grafana.observability.ethpandaops.io again?

**barnabasbusa** 16:31
@Barnabas can I get permissions to

**marcopolo__** 17:03
<@412614104222531604> , this point came up during the call today.

Could we deploy the tip of Prysm's develop branch with the cell-level-deltas changes to hoodi once that's merged? Or do we need to wait behind a queue of other Prysm releases that need to be tested on Hoodi first?

**barnabasbusa** 17:04
develop is fine

**marcopolo__** 17:05
^ <@833706406699073536>

**marcopolo__** 17:05
Meeting notes here: https://hackmd.io/BcJbP0D2TYue15rho9bvfA#2026-5-28


### 2026-06-08

**danielknopik** 15:21
<@412614104222531604> when you have time, can you please take a look at `blob-devnet-0`? a couple of nodes seem to be stuck/crashlooping again

**danielknopik** 15:26
I fixed a bug that caused LH to not partial message publish completed columns in some cases, causing excess traffic as peers kept sending cells even though the column was already complete. After deployment network traffic dropped quite a bit :) cc <@106441459183423488> <@1425510242749251606> <@833706406699073536>

**marcopolo__** 15:31
Ah it wouldn’t let peers know it already completed its column?

**danielknopik** 15:32
yeah, in some cases when the initial getBlobs returned all blobs


### 2026-06-11

**aarshshahoffchain** 08:52
<@477396362917576713> 

Please can you review/merge this ? It's really spamming our debug logs

https://github.com/libp2p/go-libp2p-pubsub/pull/714

**marcopolo__** 14:38
Merged. But they are actually useful for debugging. We have another way of logging rpcs, so it’s not an issue

**marcopolo__** 14:42
We don’t have anything on the agenda today, so I suggest we cancel the meeting unless there’s some sync discussion that would be useful. Folks can share updates async.

**aarshshahoffchain** 15:43
Prysm Update:

- We're close to finishing our internal review and testing of all the non-Gloas partial columns work and merging that into the develop branch (ETA early next week) so we can start Hoodi testing.
- I'm gonna start working on the Gloas changes for Partial columns now. Should have it ready for review next week.


### 2026-06-16

**danielknopik** 09:39
<@412614104222531604> gentle reminder. It looks like some nodes are outside of the weak subjectivity window and need resyncing.

**barnabasbusa** 09:39
ah sorry

**barnabasbusa** 09:39
Checking

**barnabasbusa** 09:51
looks like the bootnode for example ran out of disk

**barnabasbusa** 09:52
so I think you might not be cleaning up the blobs properly

**barnabasbusa** 10:00
`218G  /data/lighthouse/beacon/blobs_db    ← this is the culprit`

**barnabasbusa** 10:00
we had 218GB of blobs stored on the bootnode

**barnabasbusa** 10:01
which should be impossible as we have configured the blob expiry to be much less

**danielknopik** 10:31
hmm, I remember we fixed an issue with the calculation when the devnet launched, is it possible that we did not clear bootnode-1 properly after the fix?


### 2026-06-18

**aarshshahoffchain** 14:05
Hey Team,

FYI -> We merged our main partial columns (non-Gloas) work to our develop branch. I'm now working on getting the last bit of work (the change to use HasBlobs) merged  to develop as well and then will work with <@412614104222531604>  to get this deployed on Hoodi.

**aarshshahoffchain** 14:05
I am not working on getting the Gloas changes for partial columns. Just to re-confirm, we agreed to completely remove the Partial Data Column Header in Gloas right  <@106441459183423488> ?

**danielknopik** 15:13
are we having a call today?

**aarshshahoffchain** 15:39
<@1000001410538151996> I think it'll be next week.

**danielknopik** 18:40
yep, spec is here: https://github.com/ethereum/consensus-specs/blob/master/specs/gloas/partial-columns/p2p-interface.md


### 2026-06-19

**aarshshahoffchain** 06:57
Hey 

I'm looking at https://github.com/ethereum/consensus-specs/blob/master/specs/gloas/partial-columns/p2p-interface.md

Can someone please explain why we've added the slot to the GroupId in Gloas  (we only had the block root as the GroupId in Fulu ) ?

**danielknopik** 08:53
if you receive a partial message for an unknown block root, you can use the slot to determine whether you should start looking for that block and queue that message for reprocessing. E.g., if some node is lagging pretty hard and gossips you a message for an old slot, you can discard that message instead of starting block lookup.

**aarshshahoffchain** 11:21
Hmm, the one problem we have now is that we no longer have the signed block header in partial columns.

**aarshshahoffchain** 11:23
So, nodes can send us whatever block root/slot they want to us as part of the Group Id and make us spend CPU on KZG verification.

**aarshshahoffchain** 11:39
Oh nvm, we can't verify a partial cells until we have seen the beacon block for that slot anyways. And if we already have the beacon block, we're good.

**aarshshahoffchain** 12:20
<@106441459183423488> <@1000001410538151996> I don't think we will ever have to queue a partial column message for Gloas.

1) A node should only ever get cells from another node AFTER it has published it's parts Metadata
2) A node can only publish it's parts Metadata after it has looked up it's own EL for which it needs the KZG commitments from the block.

**aarshshahoffchain** 12:20
As the block is the only source of KZG commitments in Gloas.

**aarshshahoffchain** 12:21
So we should only ever get partial columns from other peers after we have the block.

**danielknopik** 12:22
1) is incorrect. A node can always choose to eager push

**danielknopik** 12:23
2) is also not correct. For example, Lighthouse propagates any columns it receives eagerly before getBlobs returns


### 2026-06-22

**aarshshahoffchain** 09:50
<@1000001410538151996> 

Keep in mind I am  ONLY talking about post-Gloas.

1)  "A node can always eager push" -> sure, but only it's own parts metadata. We're removing the header in Gloas and also -> we're removing the code path where a block proposer eager pushes it's cells because we agreed that in Gloas, it made no sense to do so as you need the block to verify the cells anyways (even the data columns no longer have the KZG commitments). 

In fact, we're adding code in Prysm where we will Downscore peers who send us cells before we've sent them our parts metadata after looking up our EL. See https://github.com/OffchainLabs/prysm/pull/16873. 

2) "is also not correct. For example, Lighthouse propagates any columns it receives eagerly before getBlobs returns"

You can propogate columns but you can only do so after you have the KZG commitments from the block to verify that column. So you can't/wont propogate the columns unless you've seen the block for it because otherwise you are propogating unveirified columns.

Basically, what I sam saying is that given how partial cells work post Gloas, (I send you my parts metadata after looking up the EL -> only then do you send me the cells I am missing -> we've removed eager pushing of header/cells in Gloas -> so I should only ever get cells from a peer AFTER I've seen the block for that groupId as the block is the only source of KZG commitments in Gloas and you need the KGZ commitments to lookup the EL to then send your parts metadata to peers), there should NEVER be a scenario where we get cells for a column for a block before we've seen the block.

**aarshshahoffchain** 09:51
Please let's go over this in our call this Thursday. I feel like we're not fully onbaord with the post Gloas changes 👍 

<@106441459183423488> Can we go over the Gloas changes for partial columns this week ? I am happy to put together a pre-read.

**aarshshahoffchain** 09:53
----------------------------------------------------------------------------
One more thing I want us to discuss is if we need to support partial cells for Fulu or if we can just release this work post-Gloas and not deal with the complexity of having to support both the Fulu and Gloas partial column protocol in the code which will be a lot of branching.

For eg: "If slot is Fulu -> handle header otherwise discard it if it's Gloas" etc etc

**aarshshahoffchain** 09:54
If we can have consensus that we will release this along side/post Gloas, we can remove a fair bit of branching and complexity from the implementation rather than having to support both Fulu and Gloas Partial Columns. I am not sure if we have a strong enough reason to support Fulu Partial Columns.

**danielknopik** 10:29
The strongest argument for not waiting for Gloas is that Gloas is still not on the horizon, with frequent spec discussion and changes still.

**aarshshahoffchain** 10:54
I see. Okay, we can make a decision this Thursday. It's the code complexity that comes from "if Gloas, do this else if Fulu, do that" that I'd like to avoid if we can. Gloas has no partial data column header, no eager pushing of cells/headers, no header verification, uses only blocks as the source of KZG commitments unlike Fulu (where data column sidecars and headers also serve as a source of KZG commitments) etc.

**aarshshahoffchain** 10:54
But if we can/must ship before Gloas, we can/must.

**danielknopik** 10:56
I don't think we necessarily need to agree. I'd be really happy if prysm would ship it before gloas, but that is in the end up to you. Luckily, this is backwards compatible.

**aarshshahoffchain** 10:56
Yeah ofcourse.

**aarshshahoffchain** 10:57
Do we know how far along other implementations are wrt partial cells/where their head is at wrt shipping this before/after Gloas <@412614104222531604>  ?

**barnabasbusa** 10:59
I dont think any other team is seriously considering supporting partial cells pre gloas tbh

**barnabasbusa** 11:00
blob demand has been quite devastating, so doesn't seem to be a urgent need for it to happen as we don't expect another BPO anytime soon?

**danielknopik** 11:01
I know you are aware, but this is useful beyond increasing blob capacity, as it reduces bandwidth usage anyway.

**barnabasbusa** 11:01
we are hovering at 3.9blobs/slot usage now.

**barnabasbusa** 11:01
yeah but this alone doesn't make it a prio for other clients to spend serious time on adding a feature like this when there are so many unresolved issues are still present with gloas

**danielknopik** 11:01
sure

**barnabasbusa** 11:02
but none the less, I think if you wanna add it to your next release feel free to do so

**barnabasbusa** 11:02
and you may advertise it as a feature for lighthouse

**danielknopik** 11:02
dont worry, we will

release ci is running

**barnabasbusa** 11:02
"run lighthouse or prysm to free up bandwidth utilization"

**barnabasbusa** 11:02
oh you guys enabling it by default in the next release?

**danielknopik** 11:03
on hoodi and sepolia

**aarshshahoffchain** 11:04
<@1000001410538151996> Do you guys have Gloas support  for Partial Columns already merged to your release branch as well ? Or you're only talking about the pre-Gloas changes ?

**danielknopik** 11:04
only pre-gloas. changes adding gloas support are almost ready for review.

**aarshshahoffchain** 11:06
<@412614104222531604> I expect Prysm to get all our pre-Gloas Partial columns changes merged to our release branch as well in the next day or two. 
Will ping you to upgrade the EthPanda Hoodi nodes when ready 👍

**aarshshahoffchain** 11:08
Oh cool. Let's go over the points in https://discord.com/channels/595666850260713488/1494463076404297840/1518553849038635098 on Thursday. Wanna ensure we're fully  aligned with some of these edge cases wrt eager pushing and downscoring peers post-Gloas.

**barnabasbusa** 11:14
you can also run these against the prysm validators no?

**aarshshahoffchain** 11:15
Sure but didn't we already upgrade the EthPandaOps Hoodi  LH nodes  with the partial column changes ?

**barnabasbusa** 11:16
yeah we did

**aarshshahoffchain** 11:18
Yeah, so would you be okay deploying the Prysm develop changes to the EthPandaOps Hoodi nodes as well ? Sorry, feel like I'm missing something.


### 2026-06-23

**aarshshahoffchain** 12:33
https://hackmd.io/@aarshshah/By4yNpPGzx/edit

**aarshshahoffchain** 12:33
To discuss on Thursday.

**danielknopik** 13:40
No permission to view :(

**aarshshahoffchain** 13:53
Can you try again ?

https://hackmd.io/@aarshshah/By4yNpPGzx

**aarshshahoffchain** 14:06
Okay, this should fix it. My bad. https://hackmd.io/@aarshshah/By4yNpPGzx


### 2026-06-25

**marcopolo__** 15:01
<@1425510242749251606> , can you link me to a reference for the current structure of a gloas slot (what happens when)? Thank you!

**aarshshahoffchain** 15:54
Hmm, don't have one handy though this paragraph in the Gloas EIP shows the changes in sequencing:

"""
Currently, validators have the time between receiving the full beacon block (including an execution payload) and the attesting deadline (4 seconds in Ethereum mainnet) to perform both consensus and execution state transition functions, check blob data availability and evaluate the new head of the blockchain. The remainder of the slot time is spent doing less CPU-intense and critical task. By separating the validation of the execution and consensus part of the block, validators are only tasked to perform the consensus state transition function in this critical time before attesting, while execution and data availability validation is deferred for most of the remainder of the slot (between the builder’s reveal time and the next attestation deadline).
"""

https://eips.ethereum.org/EIPS/eip-7732
Lemme ask around in the team for a better one.

**.just_kk** 15:57
Timings could be slightly off, but that what I saved in my notes when I was digging into blobs in glamsterdam
```
## Glamsterdam (ePBS)

1. **User submisision:** Blobs are sent by the user and received by some EL node and stored in its blobpool
2. **Gossip propagation:** Blobs are further propagated to other EL nodes, who also store the blob in the blobpool
3. **Builder Bidding:** Builders selects a subset of blobs from its blobpool and broadcast a `ExecutionPayloadBid` containing commitments to selected blobs
4. **Block proposal** (t=0 seconds) Proposer chooses the bid, puts it into the `BeaconBlock` and propagates it
5. **Beacon attestation** (t=4 seconds, or once `BeaconBlock` is received) Attesters receive the `BeaconBlock`. They check consensus rules and issue an attestation
6. **Builder's payload reveal** (t=4 to 6 seconds): The builder broadcasts the `SignedExecutionPayloadEnvelope` (and the actual blob sidecars) to the entire global p2p gossip network
7. **PTC attestation issuing** (t=8 seconds): The PTC members check their clocks to ensure the envelope arrived on time, verify the signature/blockhash against the bid, and check their assigned PeerDAS subnets to ensure `blob_data_available` is true. If everything looks good, they broadcast a `PayloadAttestationMessage`.
8. **Execution:** In parallel to 7. the rest of the network receives the envelope and executes the transactions from it, verify the final state root, and use new state as foundation to create a new block in the next slot
```

**aarshshahoffchain** 16:22
<@106441459183423488> This is good: https://satushh.github.io/gloas/#3-slot-timeline-what-happens-when


### 2026-06-26

**danielknopik** 11:22
Follow-up from yesterday: our nodes do not seem to prefer LH peers more than before the update


### 2026-06-30


### 2026-07-09

**marcopolo__** 05:30
Anything folks want to chat about synchronously? Otherwise I'd suggest we post async updates.

**danielknopik** 07:50
For LH: Now that more nodes on hoodi are updated, we start seeing some benefits :)

On Australian nodes, total node bandwidth average has dropped from around 3MiB/s to 2MiB/s, which is pretty nice. Also, all nodes are now clustered more tightly wrt data availability delay, basically removing the 200ms Australia penalty.

The benefits are not as pronounced on our European nodes.

There is also a fix we are going include into a patch release soon, <@1425510242749251606> you might want to check if you have a similar bug https://github.com/sigp/lighthouse/pull/9604

**.just_kk** 08:37
btw, we measured the number of nodes with partial messages enabled (not only gossipsub 1.3 support). On hoodi the estimate is ~150 nodes (out of ~2000 nodes)

**aarshshahoffchain** 15:40
Lemme check

**aarshshahoffchain** 15:45
**Async Prysm Update**

- Fulu Partial Columns work is now released.  We're also testing it on our dev cluster (Hoodi and Sepolia) currently. The partial columns feature flag is disabled by default but our docs show how to use/enable it.
- We have a PR up for Gloas changes for Partial Columns at https://github.com/OffchainLabs/prysm/pull/17065. Review is almost close to done. Waiting on a nethermind fix to their` GetBlobsV3` calls on their devnet-6 image  (as only Nethermind is fully ready with the Gloas changes on devnet-6) so I can do e2e Kurtosis testing for Gloas Partial Columns.

**marcopolo__** 15:50
Exciting updates!


### 2026-07-17

**.just_kk** 12:04
RE: Supernode behavior.

Maybe this was already discussed before. If I am not mistaken, both Prysm and Lighthouse supernodes are currently waiting for at least 64 columns to be completed before reconstructing all of them at once. I think that was implemented before cell-level deltas, when supernodes were receiving columns in full.

Rows can now reach 64-cell threshold at different times. Would it make more sense to implement row-based reconstruction to start propagating reconstructed cells sooner?

I understand supernodes rarely need to reconstruct beause they get most blobs from the EL, but this will change with blocks in blobs.

Curious to hear your opinions

cc <@106441459183423488> <@1425510242749251606> <@1000001410538151996>


### 2026-07-18

**marcopolo__** 00:57
Interesting idea. I'd like to see data on how much this would help first. It sounds a bit complicated


### 2026-07-21

**aarshshahoffchain** 14:56
Hey <@1000001410538151996> <@412614104222531604> 

We're ready with the partial columns changes for Gloas:
https://github.com/OffchainLabs/prysm/pull/17065

We'd now like to do some interop testing for this with Light house. What's the best way/network to go about doing it ?

Also <@1000001410538151996>  -> Are you ready to starte interop testing for this ?


### 2026-07-23

**danielknopik** 10:04
hey Aarsh! awesome!

I propose we just use glamsterdam-devnet-7 for testing this. I am currently integrating LH's glamsterdam-devnet-7 branch with partial columns

Do we want to use progressive containers for the partial message structures? I think we should.

**danielknopik** 10:05
not sure if there is a call today, but unfortunately i can not attend

**aarshshahoffchain** 12:23
<@1000001410538151996> Yeah, we can use "glamsterdam-devnet-7".  Btw, what do you mean by "Do we want to use progressive containers for the partial message structures" ?

**danielknopik** 13:06
I am referring to the use of `ProgressiveList` instead of `List` here: https://github.com/ethereum/consensus-specs/blob/17016b664f92398c828f011900e8de050836cb55/specs/gloas/partial-columns/p2p-interface.md?plain=1#L50-L51

I was unaware this was actually already changed in the spec - I still need to adapt this in LH, should be no problem though

**aarshshahoffchain** 14:28
Okay, yeah, we'll also adapt it for Gloas partial columns.  Working on it now.

**aarshshahoffchain** 16:02
Hey I have joined the call.Are we having it today <@477396362917576713>  ?

**aarshshahoffchain** 16:03
Only I and Kamil were there, so we're cancelling it.

**sukunrt** 16:05
I just joined the call. Do you want to discuss anything?

**aarshshahoffchain** 16:59
<@477396362917576713> All good actually. Next step is Gloas interop testing with LH.


### 2026-07-24

**danielknopik** 15:11
I merged gloas partials into our glamsterdam-devnet-7 branch, so it should be deployed at some point. they are enabled by default


### 2026-08-03


### 2026-08-06

**barnabasbusa** 10:48
<@106441459183423488> <@1000001410538151996> <@477396362917576713> <@642887713246150666> here are the authors of https://eips.ethereum.org/EIPS/eip-8136

**barnabasbusa** 10:48
Marco, Daniel, or Sukun can you pls take a look at Poojas's open PR to move the eip from draft?

**poojaranjan** 10:50
Thanks <@412614104222531604>

**poojaranjan** 10:52
<@629444115796590613> <@1000001410538151996> <@477396362917576713> 
thanks for approving the PR 
It is currently failing a check - libp2p link is not allowed
Do you think the documentation can be updated?
https://github.com/ethereum/EIPs/pull/12035#issuecomment-5183318354

**danielknopik** 13:17
I am happy with just removing the link. :)

**poojaranjan** 13:51
Updated the specs. CI is running since last 17 mins. Once that is done, I hope it will merge 🙂


### 2026-08-11

**aarshshahoffchain** 12:35
Hey <@1000001410538151996> 

I wanna do Prysm <> LH interop testing for Gloas partial columns. Please can you tell me what LH image to use (EL will be "ethpandaops/nethermind:glamsterdam-devnet-7") ?

**danielknopik** 12:46
`ethpandaops/lighthouse:glamsterdam-devnet-7` *should* be good to go

**aarshshahoffchain** 12:49
<@1000001410538151996> Would you be able to share your Kurtosis config please for Gloas partial columns testing ?


### 2026-08-19

**aarshshahoffchain** 06:55
Hey <@642887713246150666> Please can you take a look at this ?

https://github.com/ethereum/EIPs/pull/12191

**aarshshahoffchain** 06:55
Thanks <@477396362917576713> man !

**poojaranjan** 13:30
Just an update: this has been shared with the editors and added to the agenda for the next [Office Hour](https://github.com/ethereum/pm/issues/2192) session.
`eth-bot` is currently down, but we hope the issue will be resolved soon.


### 2026-08-20

**marcopolo__** 15:32
We don't have anything on the agenda, so let's cancel this meeting. Please post any updates async! on my end I don't have anything new to report.

**danielknopik** 15:54
Gloas support finally merged. Furthermore it looks like we will enable partials by default on mainnet in the next Lighthouse release (ahead of glamsterdam)


### 2026-08-21

**aarshshahoffchain** 05:46
We have a PR up for Gloas support pending some review/merge but Kurtosis testing is fully green.

**aarshshahoffchain** 05:46
Will ping when it's merged into our develop branch.

**aarshshahoffchain** 05:49
Hey <@1000001410538151996> Are the Gloas partial column changes for Lighthouse already up on glamsterdam-devnet-7  and enabled ? I'm plannning to push our changes there today for Gloas inter-op testing on devnet-7


### 2026-08-25

**danielknopik** 09:22
hey, sorry, I missed this, but yea, they are


### 2026-09-04

**aarshshahoffchain** 10:43
Hey <@1000001410538151996> 

I came across a bug in the Lighthouse Gloas partial columns code while doing Kurtosis inter-op testing:

LH defines the Partial Column GroupId as {slot, beacon_block_root} at https://github.com/sigp/lighthouse/blob/fa18cdb9ea4eecaad920f67e52a2013e53b3e8c3/consensus/types/src/data/partial_data_column_sidecar.rs#L336-L340

But, the spec says it's {beacon_block_root, slot} at https://github.com/ethereum/consensus-specs/blob/v1.7.0-beta.0/specs/gloas/partial-columns/p2p-interface.md#modified-partialdatacolumngroupid  which is what we've implemented in Prysm.

**aarshshahoffchain** 10:44
Would you be able to patch this ? I plan to deploy the Gloas partial columns code for Prysm on devnet-8 soon.

**lucassaldanhaconsensys** 10:45
<@1425510242749251606> we are still falling behind partial column support in Teku, but could you share what kurtosis configuration you are using to run these interop tests? I am keen to try to being Teku up to spec soon.

**danielknopik** 10:47
ah, apparently this was changed a while ago 🤔  https://github.com/ethereum/consensus-specs/commit/b70c9ec87c639aa5c91de4f606870688bc312230#diff-7dccdd0e4f706e5a9503316db2a896724035a1b6f0feec17f42b0e69d77f95a6L48

will fix asap!

**aarshshahoffchain** 11:08
Hey <@720075860807254059> Ofcourse. It's at https://github.com/OffchainLabs/prysm/pull/17348#issue-5140755184


### 2026-09-15

**aarshshahoffchain** 12:35
Hey <@1000001410538151996> Is "ethpandaops/lighthouse:dknopik-partial-columns" the correct latest image to use for partial columns Gloas testing or should I be using something else ?

**danielknopik** 12:40
Nope, that one is outdated

**danielknopik** 12:40
Use unstable

**aarshshahoffchain** 13:01
Sorry, what image is that ?


### 2026-09-16

**danielknopik** 12:38
`ethpandaops/lighthouse:unstable`


### 2026-09-28

**danielknopik** 20:12
<@1425510242749251606> will you enable partial data columns by default together with gloas?


### 2026-09-29

**aarshshahoffchain** 05:35
<@1000001410538151996> Yes, the change to enable it by default (for both Fulu and Gloas) is now merged to our develop branch.


## Thread: @Barnabas can I get permissions to


### 2026-05-28

**barnabasbusa** 16:31
gh not working?

**marcopolo__** 16:52
nope

**marcopolo__** 17:00
I'm @marcopolo on GitHub

**marcopolo__** 17:01
[attachment: Screenshot_2026-05-28_at_10.01.03_AM.png]

**marcopolo__** 17:03
nvm, saw your dm


## Thread: Can we please get tempo traces from the


### 2026-05-12

**barnabasbusa** 11:41
<@84562395988508672>

**barnabasbusa** 11:42
Sam should be on this

**barnabasbusa** 11:43
He is doing the plumbing in the backend for this

**barnabasbusa** 11:43
there are some infra changes afaik but its planned to be fully resolved by next week i think

**barnabasbusa** 11:44
Would be also good to have the same id/tags/whatever for the CL as well, so a single span can run between EL <> CL without losing context

**.just_kk** 11:44
Even if we get some raw traces dump file (without grafana) it already should be good enough to analyze. Just in case that way it is faster

**parithosh** 11:45
run a local instance of something to capture the trace dump for now <@412614104222531604> ?

**barnabasbusa** 11:45
can't we just point to localhost?

**barnabasbusa** 11:45
and dump it locally?

**barnabasbusa** 11:48
yeah gonna do this

**barnabasbusa** 11:48
spinning up a local collector

**barnabasbusa** 11:48
how many MB/days worth of traces you need?

**.just_kk** 11:49
1 hour of data should be enough

**barnabasbusa** 11:49
ok give me 10 min

**barnabasbusa** 11:49
sorry for delaying it so much

**barnabasbusa** 11:50
I'll point fingers to sam 😂

**.just_kk** 11:50
if 1 hour is too much data then 10 minutes should be good too. Ideally from the timespan covering that 10 seconds  request duration
[attachment: image.png]

**barnabasbusa** 11:50
I'm gonna do 1h/5GB file rotation

**barnabasbusa** 11:50
whichever comes first

**barnabasbusa** 11:54
claude suggests 5GB is about 1 minute 😂

**barnabasbusa** 11:54
I highly doubt its that much

**.just_kk** 11:55
I have 800Mbps ethernet here, I am prepared to whatever dump size would be:)

**barnabasbusa** 11:56
made it a 15GB limit

**barnabasbusa** 12:54
okay so it was a geth bug 😂

**barnabasbusa** 12:54
we should be able to see the streaming of traces coming into grafana now

**barnabasbusa** 12:54
https://grafana.observability.ethpandaops.io/explore?schemaVersion=1&panes=%7B%22jzw%22:%7B%22datasource%22:%22aew9v3da583cwa%22,%22queries%22:%5B%7B%22refId%22:%22A%22,%22datasource%22:%7B%22type%22:%22tempo%22,%22uid%22:%22aew9v3da583cwa%22%7D,%22queryType%22:%22traceqlSearch%22,%22limit%22:20,%22tableType%22:%22traces%22,%22metricsQueryType%22:%22range%22,%22filters%22:%5B%7B%22id%22:%22c7b7c52d%22,%22operator%22:%22%3D%22,%22scope%22:%22resource%22,%22tag%22:%22service.instance.id%22,%22value%22:%5B%22blob-devnet-0-lighthouse-geth-super-2%22%5D,%22valueType%22:%22string%22%7D,%7B%22id%22:%22service-name%22,%22tag%22:%22service.name%22,%22operator%22:%22%3D%22,%22scope%22:%22resource%22,%22value%22:%5B%22geth%22%5D,%22valueType%22:%22string%22%7D,%7B%22id%22:%22span-name%22,%22tag%22:%22name%22,%22operator%22:%22%3D%22,%22scope%22:%22span%22,%22value%22:%5B%5D,%22valueType%22:%22string%22%7D%5D%7D%5D,%22range%22:%7B%22from%22:%22now-1h%22,%22to%22:%22now%22%7D%7D,%22uew%22:%7B%22datasource%22:%22aew9v3da583cwa%22,%22queries%22:%5B%7B%22query%22:%22f456b7e4344c9fae44774c22cc1fd165%22,%22queryType%22:%22traceql%22,%22refId%22:%22A%22,%22limit%22:20,%22tableType%22:%22traces%22,%22metricsQueryType%22:%22range%22%7D%5D,%22range%22:%7B%22from%22:%221778586632704%22,%22to%22:%221778590232704%22%7D%7D%7D&orgId=1

**barnabasbusa** 12:54
here you go
[attachment: Screenshot_2026-05-12_at_14.54.44.png]

**barnabasbusa** 12:56
the geth bug: https://github.com/ethereum/go-ethereum/pull/34948

**barnabasbusa** 13:03
hope this helps

**barnabasbusa** 13:03
reverted the local trace thing

**.just_kk** 13:04
looks good! thanks a lot 
investigating now

**.just_kk** 13:04
cc <@1057495364564946944> <@194432762315407360> please take a look too

**.fjl** 13:47
it's funny. we always run with explicit sampling ratio so we didn't notice it

**.just_kk** 16:06
cc <@477396362917576713>


## Thread: FYI, running kurtosis locally with 20


### 2026-05-06

**marcopolo__** 19:13
https://grafana.observability.ethpandaops.io/d/bfbnwkabmnoxsb/marco-cell-level-deltas-devnet-dashboard?orgId=1&from=now-6h&to=now&timezone=browser&viewPanel=panel-11

Can you look at the metric from lighthouse's persepctive `beacon_engine_getBlobsV3_request_duration_seconds_bucket`?

**marcopolo__** 19:21
here is what we see across networks from prometheus/grafana: https://grafana.observability.ethpandaops.io/explore?schemaVersion=1&panes=%7B%22m0l%22%3A%7B%22datasource%22%3A%22UhcO3vy7z%22%2C%22queries%22%3A%5B%7B%22refId%22%3A%22A%22%2C%22expr%22%3A%22histogram_quantile%28%5Cn++0.50%2C%5Cn++sum+by+%28network%2Cexecution_client%2C+le%29+%28%5Cn++++rate%28beacon_engine_getBlobsV2_request_duration_seconds_bucket%7Bexecution_client%3D%5C%22geth%5C%22%7D%5B5m%5D%29%5Cn++%29%5Cn%29%22%2C%22range%22%3Atrue%2C%22instant%22%3Atrue%2C%22datasource%22%3A%7B%22type%22%3A%22prometheus%22%2C%22uid%22%3A%22UhcO3vy7z%22%7D%2C%22editorMode%22%3A%22code%22%2C%22legendFormat%22%3A%22V2+%7B%7Bnetwork%7D%7D+%7B%7Bexecution_client%7D%7D%22%7D%2C%7B%22refId%22%3A%22B%22%2C%22expr%22%3A%22histogram_quantile%28%5Cn++0.50%2C%5Cn++sum+by+%28network%2Cexecution_client%2C+le%29+%28%5Cn++++rate%28beacon_engine_getBlobsV3_request_duration_seconds_bucket%7Bexecution_client%3D%5C%22geth%5C%22%7D%5B5m%5D%29%5Cn++%29%5Cn%29%22%2C%22range%22%3Atrue%2C%22instant%22%3Atrue%2C%22datasource%22%3A%7B%22type%22%3A%22prometheus%22%2C%22uid%22%3A%22UhcO3vy7z%22%7D%2C%22editorMode%22%3A%22code%22%2C%22legendFormat%22%3A%22V3+%7B%7Bnetwork%7D%7D++%7B%7Bexecution_client%7D%7D%22%7D%5D%2C%22range%22%3A%7B%22from%22%3A%22now-3h%22%2C%22to%22%3A%22now%22%7D%7D%7D&orgId=1

**marcopolo__** 19:23
We have [more blobs](https://dora.blob-devnet-0.ethpandaops.io/slots) in blob-devnet-0

**marcopolo__** 19:23
but even in sepolia/hoodi we are closer to 100ms rather than 30ms

**.just_kk** 19:37
I can't see GetBlobsV3 tempo traces from geth there like I had in my local kurtosis (thread first message). <@412614104222531604> can we please add them?

I can only see GetBlobsV2 traces for some reason

**barnabasbusa** 19:52
it might be missing from geth? cc <@604062686623432740> <@1057495364564946944>

**barnabasbusa** 19:52
which geth image you tried ?

**.just_kk** 19:55
some default geth image selected by kurtosis
[attachment: image.png]

**barnabasbusa** 20:03
that’s latest

**barnabasbusa** 20:03
can you try to use master? they might have not updated the latest stable for a while

**barnabasbusa** 20:04
ethpandaops/geth:master

**.just_kk** 20:26
hm.. I can see getBlobsV3 traces locally with ethpandaops/geth:master. Don't know why they are not visible in the devnet dashboards


## Thread: first im just gonna roll on 5k


### 2026-05-12

**aarshshahoffchain** 13:20
<@412614104222531604> For my own understanding, which validators are these ? Does the EF run it's own validators on Hoodi ?

**aarshshahoffchain** 13:21
How many do you have for Prysm ?

**barnabasbusa** 13:24
yeah we are running under ethpandaops group

**barnabasbusa** 13:24
prysm should have 50k

**barnabasbusa** 13:24
lighthouse also has 50k

**barnabasbusa** 13:25
https://dora.hoodi.ethpandaops.io/validators/activity

**aarshshahoffchain** 13:31
Thanks !


### 2026-05-13

**aarshshahoffchain** 07:14
<@412614104222531604> Could we deloy to Hoodi from a Prysm feature branch ?

**barnabasbusa** 11:03
I don’t think we should. Any reason prysm can’t run these?

**barnabasbusa** 11:03
I’m happy to run a trunk branch like develop but not a feature branch

