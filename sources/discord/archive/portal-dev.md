# #portal-dev

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2025-01-22

**kolbyml** 16:12
Hello world 👋

**pipermerriam** 16:24
Next implementers call is Monday 1630 UTC https://github.com/ethereum/pm/issues/1257

Call link will be posted here shortly before the call.

**kolbyml** 16:29
<@364458974906548225> if we are moving to this server can the Portal Client teams have roles so I can ping them for coordination?

**pipermerriam** 16:29
Portal Network in-persom summit is coming up very soon.  March 10th-11th in Berlin.

RSVP Here: https://docs.google.com/forms/d/e/1FAIpQLSeb9XZmd52OQZH0jNG68f_obh3N9_Vc5IIyFDHaL3bmLG4_4g/viewform?usp=dialog

Our focus at this event is execution client integration, though we'll also be covering more broad Portal Network topics.  One RSVP per team please.

**pipermerriam** 16:37
Done

**kolbyml** 16:39
Weird looks like I can ping all the teams, but trin xD.

**pipermerriam** 16:43
<@&1331662419659063337> seems to work, but it doesn't auto-complete.

**kolbyml** 16:46
<@&1331662419659063337>

**kolbyml** 16:46
Oh weird


### 2025-01-27

**pipermerriam** 15:30
Call in 60 minutes

**pipermerriam** 16:23
Portal Implementers call link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda for today's call: https://github.com/ethereum/pm/issues/1257

**chloe_zhu** 21:51
Updated today's call notes: https://hackmd.io/@chloezhux/H1x36pYIJg#Jan-27th-2025---Call-42


### 2025-02-03

**pipermerriam** 15:20
Implementation call #43 in 70 minutes.  

Link will be posted in this channel shortly before the call.

**pipermerriam** 16:18
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1267

**chloe_zhu** 21:15
This week's call notes updated: https://hackmd.io/@chloezhux/H1x36pYIJg#Feb-3rd-2025---Call-43


### 2025-02-04

**jgm** 21:05
EIP-7251 says of the consolidation contract: "Excess consolidation requests getter - if the input length is zero, return the current excess consolidation requests count."  Is this incorrect?  I would assume that it would return the fee, the same way that the withdrawal contract does.

**pk910** 21:36
probably hasn't been updated.  It was returning the excess request count in an earlier version. But both contracts return the required fee now

**.fjl** 22:06
Yeah I forgot to update that

**jgm** 22:17
I put in a PR for it.


### 2025-02-07

**g1.eth** 05:35
Hi Team,

I've recently developed an interest in Ethereum's core framework and want to dive deep into its codebase to understand its architecture comprehensively from the core level than the application level. I want to become a contributor to eth, I’d love your guidance on the best way to approach it for a head start. Given my strong background in blockchain and software architecture also I have gone through bitcoin architecture and its codebase in detail over the past few months , I can pick things up quickly. Thanks for any help that will be provided 

This is the og best community of eth core so asked it here , if this is not right place to ask , Im sorry !

Looking forward to your insights!


### 2025-02-10

**pipermerriam** 05:37
Implementers call in 11 hours

Agenda: https://github.com/ethereum/pm/issues/1286

**pipermerriam** 16:23
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**chloe_zhu** 22:34
This week's call notes updated: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA#Feb-10th-2025---Call-44


### 2025-02-12

**0xunclebill** 09:19
have there been any thought into using the portal network to keep blob history past the data availability window?

**milos88** 12:25
Yes, there were discussions on the topic. It's something that can easily be added on top of the portal network.
But working on it is not a priority at this moment, as there is no clear use case and consumer of this data.


### 2025-02-17

**pipermerriam** 15:12
Implementation call in 70 minutes

Agenda: https://github.com/ethereum/pm/issues/1287

**pipermerriam** 16:24
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**chloe_zhu** 22:47
Just updated this week's call note: https://hackmd.io/@chloezhux/H1x36pYIJg#Feb-17th-2025---Call-45
 - Team updates
 - Ephemeral bodies and receipts handling
 - Updated ephemeral headers deployment plan & approach


### 2025-02-24

**pipermerriam** 15:05
Implementation call in 90 minutes

**grapebaba** 15:52
shisui update:
1. https://github.com/zen-eth/shisui/pull/45 finish spec changes https://github.com/ethereum/portal-network-specs/pull/291
https://github.com/ethereum/portal-network-specs/pull/287
https://github.com/ethereum/portal-network-specs/pull/362
2. trace_offer API is under development.
3. no updates on geth integration.
4. all visas are passed.

**grapebaba** 15:52
sorry, no one can join today's meeting

**pipermerriam** 16:24
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1300

**jason.carver** 16:51
<@&1331662799000043681> are you available for running the history network migration today? cc <@261161007982968833>

**deme1744** 17:04
Yes, I could not make it to the call, but I wanted to check if the update is happening. I can start updating now if it is...

**jason.carver** 17:12
Great! We're wrapping up our trin call and then will be ready. I guess we can do further coordination in <#1331654819508912159>

**chloe_zhu** 19:45
This week's implementer call notes updated: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?both#Feb-24th-2025---Call-46


### 2025-02-25

**jason.carver** 18:24
Does anyone have opinions / attachment to old glados data?
Much of the time I'd say I am looking at data from just the last week, most of the time within the 2-3 weeks. On rare occasions, I've gone as far back as 4-6 weeks. It currently looks like we have ~1yr of data.
The reason I'm bringing it up now is that glados pages load much too slowly. I'm considering deleting old data as one of the options for speeding it up. Obviously there are several paths to performance improvement, but that's probably the lowest engineering time.

**kolbyml** 18:35
I don't think there is that much value in the old data, especially since at this stage the network is mostly just us running nodes. So if you want to prune the database I see no problems with that 👍

**deme1744** 18:38
I also prefer faster page load over long history at this point

**paulj** 23:04
An improved page load would be great. I ended up turning off alerts I had for glados uptime because I kept getting false positives just because of how long it would take to get a `200` response.


### 2025-02-26

**jason.carver** 19:43
I purged data older than 6 weeks, plus added some DB indices. I am officially upgrading the status of the Glados homepage from "unusable" to "barely tolerable"  😆  I think that's as good as it's going to get today. More improvements will come over time.


### 2025-02-28

**kolbyml** 23:17
[attachment: image.png]

**kolbyml** 23:18
Looks like Fluffy increased their node count!

**kolbyml** 23:18
We are at 430ish nodes on history now. Looks like we are going to need to fix that bug where Trin can only commuicate with ~500 unique nodes soon


### 2025-03-03

**pipermerriam** 10:16
I'll be unable to host the upcoming call as I'll in transit at the scheduled time.  The call link will work if you guys choose to go ahead with the call.

**deme1744** 13:17
Yes we did, I had mentioned it a few calls ago but we were waiting with deploying the nodes until the SSZ Union removal (to avoid doing migration for also those nodes).


### 2025-03-08

**pipermerriam** 14:16
No implementation call on Monday.


### 2025-03-11

**kolbyml** 12:22
<@261161007982968833> here are the links to all the e2store file repos E2store file endpoints https://eth-clients.github.io/history-endpoints/


### 2025-03-14

**chloe_zhu** 20:35
Notes on this week's Portal Summit: https://hackmd.io/DWsDCFooT-u7skmgAb-uSA?view Discussion topics incl:
- Portal Network deep dive
- Execution clients Portal integration plan review
- State Network deep dive
- Discv5 upgrade discussion
- EIP-4444 implementation plan review
- EIP-7745 2D log filter data structure presentation


### 2025-03-15

**kolbyml** 06:07
<@1350127664140259328> here are the notes for the Portal Summit

**konstantin93517** 13:24
thank you so much


### 2025-03-17

**qizhou** 07:26
Will take a break for tomorrow’s meeting.  Most updates have been sync’ed during the summit.

**pipermerriam** 15:27
I'm unable to host the implementation call this morning.

**kolbyml** 15:28
https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**chloe_zhu** 20:24
Updated this week's call notes: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#Mar-17th-2025---Call-48


### 2025-03-24

**pipermerriam** 13:59
Implementation call in 90 minutes.

**pipermerriam** 15:22
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1392

**chloe_zhu** 23:20
Updated this week's notes on: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#Mar-24th-2025---Call-48
- Team updates
- Rollout network changes using protocol versioning
- Handling ephemeral state content discussion
- Storage of ephemeral block bodies/ receipts discussion


### 2025-03-31

**pipermerriam** 14:33
Implementation call in 1 hour

**pipermerriam** 15:21
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1406

**chloe_zhu** 20:57
Updated this week's call notes on: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#Mar-31st-2025---Call-49
- Team updates
- Discussion topics incl.
    - Protocol versioning implementation
    - Ephemeral header spec update
    - Connectivity issue on Shisui & Ultralight
    - EIP-4444 coordination update
    - State Network progress
    - Hive test status


### 2025-04-07

**pipermerriam** 14:24
Implementation call in 60 minutes

**pipermerriam** 15:25
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1424

**chloe_zhu** 21:42
This week's implementer call notes: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#Apr-7th-2025---Call-50
- Team updates
- Discussion topics
   - Next step for Bridges
   - Improved Hive test 
   - Team presence for Interop event


### 2025-04-14

**pipermerriam** 14:30
Implementation call in 60 minutes

**pipermerriam** 15:22
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1470

**chloe_zhu** 20:16
Updated this week's Portal implementer call notes: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#Apr-14th-2025---Call-51
- Team updates
- Discussion topic: Overview of Head-MPT State Network spec


### 2025-04-21

**pipermerriam** 14:50
Implementation call in 40 minutes

**pipermerriam** 15:24
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1471

**chloe_zhu** 19:04
This week's implementer call notes: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#Apr-21st-2025---Call-52
- Team update
- Discussion on Head-MPT State Network spec & Implementation roadmap


### 2025-04-28

**pipermerriam** 14:07
Implementation call in 90 minutes

**pipermerriam** 15:23
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1508

**chloe_zhu** 20:52
Updated this week's Portal implementer call notes: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#Apr-28th-2025---Call-53

- Team updates
- Discussion topic: 
   - History network deployment & monitoring plan
   - Pectra readiness & Testnet integration strategy


### 2025-05-01

**gakonst** 11:46
Hi! Just caught up with this chat. Are there any perf numbers on history sync time I could peek at? Tysm!

**pipermerriam** 13:50
I don't have hard numbers.  Joshey and Alexey from reth did some experiments embedding trin in reth for syncing pre-merge.  From memory, the results were around an order of magnitude slower than what you guys current get over DevP2P which matches roughly with our expectations for this experiment. 

We don't believe these results are representative of the throughput that can be expected to be possible from Portal for two main reasons.  Trin currently has a performance bottleneck that hasn't been identitifed which is preventing us from coming even close to saturating our network pipe.  Fluffy (The Nim client) has demonstrated much faster sync speeds in some of their historical tests of this functionality.

**pipermerriam** 13:53
I suspect that the DevP2P approach of pulling from a single source will likely always be able to win in an all-out-speed competition, but there's no technical reason or limitation why Portal can't achieve numbers that are reasonably close in terms of speed.  Fluffy's historical tests suggest it should be trivial for Portal to serve block history at a speed faster than block processing speed which is ultimately the bottleneck for full history sync.


### 2025-05-05

**pipermerriam** 14:33
Implementation call in 1 hour

**pipermerriam** 15:17
Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1524

**chloe_zhu** 22:18
This week's call notes: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#May-5th-2025---Call-54
- Team updates
- Discussion topics
    - History Network tracking
    - Run Portal in Kurtosis


### 2025-05-09

**milos88** 17:24
There are some topics that I want to discuss on the next Monday's call regarding Beacon network:
- The spec says that if client  received `LightClientUpdatesByRange` request and it's missing one of the updates from the range, it must not reply any content
    - This is different from the equivalent [request in the light client spec](https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/p2p-interface.md#lightclientupdatesbyrange).
    - I would propose that if we have the earlest update from the requested range, we send that one and as many as we have that follow
    - Reason being that nodes usually request more than one update only when the are synching, and any update from the begining of the range is usefull for them, as it will make them progress.
    - And nodes would request all the updates, all the way up to the head of the chain, and peer might be missing the very latest update (and would currently not reply with anything)
- The spec for `LightClientOptimisticUpdate` says that node should compute the current slot based on its local clock and use that slot as a staring point for retrieval
    - What if node is several slots behind? Wouldn't it make sense to request the first slot that is missing?
    - Related to this, if a peer requests the optimistic update for a slot that is earlier than the one we have (we keep only the latest), should we reply with the one we have, or not reply with anything?


### 2025-05-10

**pipermerriam** 20:37
I'll get these added to the agenda


### 2025-05-12

**pipermerriam** 13:15
Implementation call in just over 2 hours.

**milos88** 15:14
Implementation call in 15 minutes.

Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1525

**chloe_zhu** 21:44
This week's call notes: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#May-12th-2025---Call-55
- Team updates
- Discussion topics
     - LightClientUpdatesByRange Behavior Change Proposal
    - LightClientOptimisticUpdate Request/ Response Logic Optimization
    - Config Standardization for Testnets


### 2025-05-19

**pipermerriam** 13:23
Implementation call in 2 hours

**pipermerriam** 15:23
Implementation call.

Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

Agenda: https://github.com/ethereum/pm/issues/1539

**chloe_zhu** 21:25
Updated call notes for this week: https://hackmd.io/ynlSQZG9QNaDPR2qhRZ2TA?view#May-19th-2025---Call-56
- Team updates
- Discussion topics
    - Beacon Spec Update
    - Ephemeral Header Gossiping Mechanism Discussion


### 2025-05-26

**deme1744** 15:23
FYI, I can't make it to the implementers call today. Don't wait for me.

**pipermerriam** 15:26
I'm unable to host today.  My apologies for lack of notice.  Call link will still work from previous weeks.  Anyone is welcome to step in if you are so inclined.

**kolbyml** 15:26
Implementation call.

Call Link: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**chloe_zhu** 17:43
This week's call notes updated: https://hackmd.io/@chloezhux/H1x36pYIJg#May-26th-2025


### 2025-06-02

**jason.carver** 12:46
No Portal call today, there is a conflicting EF meeting

**jason.carver** 23:15
Notes from that meeting: the Ethereum Foundation has dropped all direct support for Portal. Almost all of us who were full-time on Portal are no longer working at the EF. I have no idea if any of the technology might survive, but it is literally no longer my job 😆


### 2025-06-03

**rafa3ls** 01:23
Will EF use portal codebase for any use?

**rafa3ls** 01:25
I am missing some announce about this.

**jason.carver** 03:53
https://blog.ethereum.org/2025/06/02/announcing-protocol

**rafa3ls** 04:03
thanks <@425615769280315392> , too much info and I could not see any detailed info about portal, although the changes are clear,it is a shame if it will be throw away, i still see potential for portal tech in some uses

**rafa3ls** 04:17
I had many ideas crossing my mind that would probably not be accepted like incentivize data storage on portal and use bridge nodes to propagate txs on network (receiving some fee as reward), I am not expert in zk ant other techs but I dont know any best alternative to light wallets

**rafa3ls** 04:17
I still have expectation that portal survive as communirty driven project, will see

**dirkjaeckel** 05:16
I am really sorry to hear that.


### 2025-06-04

**smartprogrammer** 21:45
Is the EF planning to kill the portal nodes it is operating?

**jason.carver** 22:02
I don't know if they have decided yet. I would expect <@261161007982968833> to have some new information by next week

**smartprogrammer** 22:02
This would definitely affect decision by clients

**jason.carver** 22:04
If you're looking for early hints, my understanding is that geth is still working on integrating their Portal support. But it's not a commitment and the situation is fluid, of course


### 2025-06-06

**dirkjaeckel** 21:49
Are any of you by chance in Berlin next week? I am reviving a podcast that I started in 2016 and would love to talk about Portal Network (I know, bad timing, but anyway). Here is the [archive](https://oktahedron.diskordia.org/), if you want to check us out first.


### 2025-06-13

**timbeiko** 12:29
Hi all, 

Here are a few important portal updates following the Ethereum Foundation’s recent reorg:

1. The EF will no longer be maintaining its portal implementations (Trin & Ultralight). All code will remain available and open source, but we do not expect active development to continue.
2. We have begun reaching out to external portal implementers about grants and will continue to do so over the coming weeks. If this concerns you and you have not yet heard from the EF, please ping <@543900561460822016> 
3. For pre-merge expiry, we will update https://eth-clients.github.io/history-endpoints and include instructions for all clients on both mainnet and Sepolia. Expect an announcement soon! 

Some teams may choose to use Portal’s history network, but going forward we expect this to be decoupled from history expiry work.

**meldsun** 13:02
<@552133098075193354> Is there a plan to continue maintaining https://glados.ethportal.net/? Likewise, will https://portal-hive-experimental.ethdevops.io/ remain supported, or are there changes expected in how these services are maintained?

**grapebaba** 13:46
It is better to remain them.

**grapebaba** 13:48
<@552133098075193354>  should we DM <@543900561460822016> or just post here?

**lightclient** 14:33
we’re still working through these specifics. if they are maintained, it will be in service of whatever renewed direction the portal project goes in

**deme1744** 18:24
Considering Portal is decoupled from history expiry work. What does history expiry work encompass here still? Is it about defining some era type format(s) and making those available via centralized storage + HTTP? Or is there more to it?

**.fjl** 18:52
The key change, on the EF side, is that Portal as a standalone client is not being considered a goal anymore. The history network is a useful idea and we will pursue integration in Geth still.

This has implications. If you wanted to connect to Portal with a standalone client, you'd need to get light client proofs of headers to verify the canon chain. But if we just see it as a store of history, we don't need the proofs anymore since the EL nodes have the header chain available and can always cross check against it.

**.fjl** 18:55
We will likely still serve the headers in Portal, and you could build a standalone client if you have a source of beacon chain proofs, but the EL nodes won't use the beacon network, at least not in the foreseeable future. It's a scope change. Notably, with this change, there is also no need to run dedicated bridges since all EL nodes generate the history by themselves.

**.fjl** 18:58
We are still discussing here how to best fit this in with the new structure at EF, and who will be able to do the work. Let's aim for a group call some time end of next week to discuss together.


### 2025-06-14

**dirkjaeckel** 18:17
Am I the only one who wishes the original plan for portal would continue?

 I am currently developing an Android wallet based on Trueblocks and Portal. I am using Samba as the portal client. Am I right in assuming that Samba will not be able to verify data without Besu? Running Besu on Android is not feasible.


### 2025-06-15

**deme1744** 09:34
Thank you for clarifying this. It has been my assumption based on what information I managed to gather since the "announcement" but was never explicitly stated.

**deme1744** 09:36
Yes, I understand that, and mentioned something similar here (https://discord.com/channels/890617081744220180/890617082243350560/1382709225582628965). I'm not sure yet if we want to keep Portal version of the beacon network around. The post-merge proofs for headers do rely on BeaconState's historical_summaries proof though. But this can be requested via beacon REST API (for Nimbus at least, not standardized currently) and as you mentioned, the headers aren't required for EL. I would prefer not to slim down Portal history further by dropping those though, but there would be some difficulty in generating these proofs, from an EL PoV.
And yes, having ELs as node injecting the data was always the long term idea. But it was never pushed for/relied on for/until now.

**deme1744** 09:36
A group call would definitely be useful with the interested parties to understand how we scope best what Portal should still contain.

**deme1744** 09:56
In your first point you mention that Portal implementations will not be maintained. But those teams also did most of the research for Portal, not just the implementation. I assume this means any research on this will be stopped? By extension, does that mean that no research in general will be supported (for now?) on providing state for future stateless clients (whichever future of statelessness is selected)?

I noticed this answer related to this: https://nitter.poast.org/tkstanczak/status/1932946876556341483
Which acknowledges a need for this, but at the same time also completely avoids confirming or denying that anything will be done for it. Just "rethinking". A rather unsatisfying answer imo.

**ktl_xv** 16:46
Glados relies on eth-portal-api which is developed together with Trin. Not sure if this library will continue being updated without Trin.


### 2025-06-18

**lightclient** 09:07
Hi all, we'll have a Portal implementers call this Friday at 1430 CET to discuss a proposal to move forward with the Portal project. The TLDR is that we will not support a standalone Portal client for the foreseeable future and instead focus on supporting the EL's needs for history storage and retrieval.

Meeting agenda is here, please post any specific topics you'd like to discuss beforehand: https://github.com/ethereum/pm/issues/1578


### 2025-06-20

**lightclient** 12:17
Call in 15 min 
Agenda: https://github.com/ethereum/pm/issues/1578
Zoom: https://ethereumfoundation.zoom.us/j/83171713683?pwd=voqNPn83vsG9bGbbTDO0gqSokxSeph.1


### 2025-06-21

**nixo.eth** 19:29
are there notes / a summary somewhere from this call? or a recording?

**abcoathup** 23:03
Eth Magicians has AI summary, zoom recording, transcript & chat log (thanks to <@1219940276223606846> for the automation)

https://ethereum-magicians.org/t/portal-implementers-call-call-57-june-20-2025/24583/2?u=abcoathup


### 2025-06-22

**milos88** 15:49
I uploaded the proposal for the new subnetwork: https://ethresear.ch/t/using-portal-network-protocol-for-history-expiry/22658

If there are no major concerns in the next week or so, I will create a PR in https://github.com/ethereum/portal-network-specs/ to spec it out.

**milos88** 15:53
One thing crossed my mind, and I would like to hear the opinions of others as well.
Considering that Portal network is moving in direction where current history subnetwork is no longer going to be supported, how about we rename it to **legacy_history**, and name newly defined one as **history**? I think this might be the cleanest solution for the long run. Thoughts?


### 2025-06-25

**grapebaba** 08:47
When the portal is integrated into the EL, the load of disk io and discv5 will increase a lot, so how to consider the impact on the EL when processing a large number of portal requests

**grapebaba** 08:48
<@510413979080720385> Does nimbus run into this kind of problem?

**deme1744** 09:06
I haven't monitored this yet on an actual setup with CL + EL + Portal node, but I will do this somewhat soonish.
But I think this added load will be too low to cause any issues. When looking at our fleet nodes, they use a very low amount of CPU & memory. Disk access is only being pushed when pruning (we actually run 32 nodes per machine, so 32 nodes are hitting that same disk), but pruning will not occur in a EL + portal setup as we will have static radius. 

And sure, there will be extra discv5 activity but that is still very light weight compared to other p2p traffic going on. Of course, all depends on how many requests are happening on the network. But also there, this should be less than what we have seen so far as we might actually disable gossip (offer/accept) for the beginning?

**deme1744** 09:08
An other instance we have seen where our nodes would be pushed a bit more is when starting up with a 100% radius, as it would be receiving and processing everything initially. This is why this gets typically set to a lower, sane value. Still, it was able to handle this, but it is unnecessary load. And again, as we are using a static radius for EL integration, this conveniently becomes no longer an issue.

**deme1744** 09:09
We have some measures in place to avoid hitting the disk. Obvious ones such as doing the radius calculation before db lookup, and we have a recently accessed content cache.


### 2025-07-02

**milos88** 09:57
I created PR (https://github.com/ethereum/portal-network-specs/pull/407) to define new History Netowrk (old network was renamed to "Legacy History")

**__flcl** 10:22
Do we still use Portal Network Implementers Call?

**milos88** 10:24
No. Do you think there is a need for a regular one?

I think the plan is to have them periodically, when there is something to share and discuss. <@543900561460822016> , can you confirm?

**milos88** 13:24
Created another PR (https://github.com/ethereum/portal-network-specs/pull/408) that adds `chain_id` to the ENR record (better support for devnets, testnets, l2-networks, etc)


### 2025-07-03

**lightclient** 02:43
this is correct

**0xkenj1** 20:32
Hi guys, i would love to learn moreabout portal network, i noticed that `trin` which is the portal network client written in rust is no longer mantained, is there any other client written in rust?


### 2025-07-04

**milos88** 17:01
You can read more about Portal Network on https://ethportal.net/ , but majority of Portal Network is no longer actively maintained/reseearched. The only part that is currently worked on is integration of modified history network inside (some) execution clients.

**milos88** 17:02
Check recent messages for most up-to-date status

**milos88** 17:02
And there is no other rust client (other then trin).


### 2025-07-12

**dirkjaeckel** 15:44
Are there clients that support serving state network data?


### 2025-07-13

**milos88** 17:13
There won't be.
Trin is no longer actively maintained so it will technically support it (as nobody will go and clean up the code).
I don't know about Fluffy and Shisui, but I assume they won't support it for too long (if they still do)


### 2025-07-14

**deme1744** 15:04
Up until a few weeks ago, nimbus  (fluffy) fleet nodes were serving (old, not recent) state data. I have since then however disable the state network on those fleet nodes as I saw no point in keeping that up if no development was going to be done on recent state.

**deme1744** 15:05
The nimbus portal node currently still allows however to run the state network. So if you want to set it up locally, you could use it. But you would have to inject that state data also to test with.


### 2025-07-23

**deme1744** 12:10
Note for others implementing the new Portal history network (https://github.com/ethereum/portal-network-specs/blob/master/history/history-network.md):
The new specs refer to the receipts as defined in the devp2p/eth specifications.
And there there was a change made to receipts for eth/69: https://github.com/ethereum/devp2p/blob/bc76b9809a30e6dc5c8dcda996273f0f9bcf7108/caps/eth.md#eth69-eip-7642-april-2025

This is different of what we were using as RLP encoding for Receipts in the now called legacy history network. So heads up on this.

**deme1744** 12:14
This does make me realize that this also differs from what was done in era1 files.
While the spec (https://github.com/eth-clients/e2store-format-specs/blob/main/formats/era1.md) does not specifically mention which encoding / typing of Receipts to use, it dates from before this eth/69 change, which means the previous typing (this is at least how we got it implemented in Nimbus and I did compare with geth implementation while the original geth PR was up).

I do think it would make sense to align these, but of course era1 files are already in existence....
<@543900561460822016>

**deme1744** 12:36
Looking at the new EraE proposal I did notice that this got addressed.

**lightclient** 13:20
Yes I think the plan is to deprecate `era1` with `eraE` going forward, which does modify the receipt format to match eth/69


### 2025-08-12

**dirkjaeckel** 15:52
As I understand it the history network will continue to exist as an extension to current EL clients as the different client teams commit to implementing it. I heard the Geth team will participate. The scope will change so that stand alone clients are not necessarily supported. But the participating clients will still serve the history data. And AFAICT the current clients verify the data via sync commitees. So... Can I take the Samba client and make sure it is up to date with any changes in the FIND_CONTENT protocol and continue to use that on an Android device to get the historic block data and verify it in the same way it is supposed to be verified already? What am I missing?

**milos88** 16:42
The reasons why stand alone clients are not really supported:
- there will be only block bodies and receipts on the history network (so no headers), and they won't have any proofs attached to them
  - also, at least for now, it will only be pre-merge data (this might change later this year/early next year, but it probably won't go all the way to the head of the chain, like it was the case in the Portal context)
- this is based on the assumption that participants are EL clients (which store all headers)

So depending on your use case, you might no longer have the data you care about, or you might not be able to prove the data.
Does that answer your question?

**dirkjaeckel** 21:19
Maybe I can zoom through all the headers once and only store the block hash (for verifying blocks later) and the state root (for verifying state data)?  And store only 2.2GB instead of 13Gb for the full headers?


### 2025-08-13

**milos88** 06:29
I don't know your use case, but as I said, history network will only store bodies and receipts, and having block hashes is not enough to verify those (you would need `transactionsRoot`, `sha3Uncles` and `withdrawalsRoot` for bodies and `receiptsRoot` for receipts). 
You can store block hashes, and get block header when needed. But Headers won't be available on the history network (so you will have to have a different source for them).

So either:
- store all headers (what EL clients are doing)
- store block hashes only, but have a different source for headers that you can get on demand
- store all mentioned parts of the header

**dirkjaeckel** 07:13
Thank you for the explanation!


### 2025-09-30

**anurajenp** 13:38
Is the portal network still under development?


### 2025-10-01

**milos88** 15:46
Original Portal Network is no longer actively under development (see related [announcement](https://discord.com/channels/595666850260713488/1331655016993394770/1383060817116663848) ).

Modified form of Portal Network for the purpose of history expiry is under development (see [specs](https://github.com/ethereum/portal-network-specs/blob/master/history/history-network.md) ), at least by some EL clients.


### 2025-10-03

**treyzania** 15:54
Are the state network efforts ever expected to be revived?

**lightclient** 15:55
I think they will eventually, but currently no plans at the moment


### 2026-02-11

**kaydenml** 17:01
<@&595685821026271242>


### 2026-02-14

**panda.1127** 03:53
gm


### 2026-04-09

**obajunior1** 02:30
Please 🙏 
Does anyone know why Protocol Guild administrators don’t act to unpause their Deprecated Pilot Contract Pass-through wallet that held certain guild members assets since few years ago ? Now the contract has 0$ completion and inactivity, but still Guild Administrators still not able to unpause their Deprecated Pilot pass-through wallet to keep Ethereum Transparency.


### 2026-06-13

**snoshkar** 01:58
[attachment: image.jpg]
[attachment: image.jpg]
[attachment: image.jpg]
[attachment: image.jpg]


### 2026-06-20

**altroz2146** 16:33
[attachment: image.jpg]
[attachment: image.jpg]
[attachment: image.jpg]
[attachment: image.jpg]


### 2026-06-30

**lauramarshalll8939** 18:09
<@&1126618846711795912>
[attachment: image.jpg]
[attachment: image.jpg]


### 2026-07-02

**jaychaudhari9434** 22:05
<@&1126618846711795912>
[attachment: image.jpg]
[attachment: image.jpg]


### 2026-07-04

**paulw734** 17:07
<@&1126618846711795912>
[attachment: image.jpg]
[attachment: image.jpg]


### 2026-07-12

**selenasainpro38** 12:30
<@&1126618846711795912>
[attachment: image.jpg]

**potuz** 14:21
<@&595685821026271242>


### 2026-07-20

**nixo.eth** 19:59
this channel hasn't been used in ~10 months. if no one has any objections, will archive in ~48 hours


### 2026-08-03

