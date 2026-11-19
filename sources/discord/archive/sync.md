# #sync

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-03-18

**karalabe** 10:24
Sync failed, no peers found

**Deleted User** 10:25
the peers are here, they are just not syncing

**karalabe** 10:28
panic: unexpected message

**karalabe** 10:28
😄

**tkstanczak** 11:04
Peers 2/2, synced 3/3 messages

**donschoe** 11:05
Impossible reorg, please file an issue oldnum=3 oldhash=cc596e…129218 newnum=3 newhash=cc596e…129218.

**pipermerriam** 14:42
Good to have you all here. I'm going to try and get a rough draft together as a starting point for what this group would be focusing on with respect to sync.

**pipermerriam** 14:44
I'll be aiming to have this not be anchored to any specific client implementation details or sync algorithm.

**madeof_tin7509** 17:00
I plan on bringing this up on the next call, but it makes sense to have other calls be on an off week for the main stateless one. So probably 2-3 weeks from now on Tuesday I am thinking.

**madeof_tin7509** 17:01
Depending on progress and interest from the group

**madeof_tin7509** 17:02
Would an inaugural call help before we have some of this information fleshed out about group goals and such?

**pipermerriam** 17:18
Maybe, but I would prefer  to enter that call with some basic group understanding of the goals and direction (which we call solidify during the call)

**madeof_tin7509** 17:19
Let’s add that to the agenda 👌


### 2020-03-20

**pipermerriam** 18:58
Just posted this: https://ethresear.ch/t/merry-go-round-sync/7158

**pipermerriam** 18:59
It's quite incomplete but it aims to pose a starting point for  the "merry go round" concept we've been tinkering with for sync.

**Deleted User** 19:26
<@!364458974906548225> Brilliant! You are my hero

**pipermerriam** 19:27
hope you already read it.  It still has an uncomfortable level of ambiguity for my tastes but until we get some agreement on direction this was about as specific as I felt like I could get.

**Deleted User** 19:27
not yet, but I appreciate your effort!

**Deleted User** 19:28
reading it

**pipermerriam** 19:28
👍 I really like the name which you should get full credit for

**Deleted User** 19:42
ok, I will write up my proposal for how state should be divided into pieces, based on the state enumeration

**Deleted User** 19:43
I was calling it "Swarm Sync", but I like the name Merry-Go-Round better because it is more original and also a closer high-level analogy (what it feels like), whereas "Swarm sync" is a low-level analogy (how it works)

**pipermerriam** 19:56
very curious to read what you've been thinking about WRT how to enumerate the state.

**Deleted User** 20:25
I started to write it, and found a flaw in my thinking 🙂

**Deleted User** 20:28
so I will think more and then write

**pipermerriam** 20:29
I'd be happy to learn about your flawed idea as well since our "bad" ideas can still often lead to new inspiration.

**Deleted User** 20:29
ok. I will finish the flawed write-up then 🙂

**Deleted User** 20:30
and will point out the flaw as a disclaimer

**Deleted User** 20:41
done: https://ethresear.ch/t/merry-go-round-sync/7158/3

**pipermerriam** 22:06
<@456226577798135808> you mentioned that your trie implementation effectively unifies the account and contract storage tries.  Do you see this as something that could be extended to how we transmit witness/proof data?  Basically, shouldn't it be possible to create  a witness for any of:

- pure account data
- mix of account data and contract storage data
- pure contract storage data

this allows for us to just start treating the tries as if they are unified when transmitting proofs.

**pipermerriam** 22:09
Another thing I haven't quite figured out is how to capture contract storage in the concept of key prefixes.  

- A prefix that is less than 32 bytes specifies some set of accounts.
- A prefix of exactly 32 bytes specifies exactly one account (and all of the storage)

Can we just extend it to allow up to 64 byte prefix so that the latter 32 bytes indicate paths into the contract's storage?


### 2020-03-21

**Deleted User** 06:51
Yes, for the witnesses, the tries are unified, and yes, the storage item keys are already effectively 64 bytes


### 2020-03-22

**pipermerriam** 01:40
Awesome, that seems like it will play very nicely with the rough concept I'm still thinking about for sync (using block hash to determine the current 'hot spot' in the tree)


### 2020-03-23

**mandrigin** 19:31
I guess (after merkelization is done) we will also have code subtries with 64 bytes paths. address hash + code chunk hashes

**pipermerriam** 19:39
That sounds right to me too, though we may need an intermediate byte to differentiate between address + storage paths and address + code-merkle paths


### 2020-03-24

**pipermerriam** 22:30
<@!211091239112671234> are there any write-ups on the new sync mechanism that you guys are working on (warp?/leaf?)


### 2020-03-25

**holiman** 06:06
Yes, not sure if ready to share (cc <@206016661470314496> ?)

**karalabe** 13:38
Hey all, I've added some more details today to that spec

**karalabe** 13:38
https://github.com/ethereum/devp2p/blob/8679dbd339ad0dcad6929b37be0e7eede7b3d1cd/caps/snap.md

**karalabe** 13:38
Here's the proposal ^

**karalabe** 13:38
I'm trying to write a PoC sync code for it now to generate some actual measurements and numbers


### 2020-03-28

**pipermerriam** 21:35
<@!206016661470314496> thanks for writing this up.  Very helpful to have an objective definition of the protocol to help understand it.

**pipermerriam** 21:36
Unrelated, I've been working on drilling into one idea for MGR sync which I think is actually fleshing out quite well: 

https://notes.ethereum.org/n2bIgRe5SReOM7BZle4jaQ


### 2020-03-29

**Deleted User** 17:18
Thank you both <@!206016661470314496> and <@!364458974906548225> . Regarding the last write up, I just wanted to comment that I definitely intend to take some of the "paths not taken" 🙂


### 2020-03-30

**pipermerriam** 00:07
👍 some of those "paths not taken" are simply because I haven't come up with a way to solve the underlying problems.  Excited to see anything anyone has in that direction.


### 2020-04-08

**pipermerriam** 14:33
<@!187490121698770945> did you ever get a meeting scheduled to talk over sync.  Curious how people would feel about the 14th (next tuesday) or the 21st (the following tuesday)


### 2020-04-10

**madeof_tin7509** 01:34
Coming back to life over here. That sounds good to me.

**madeof_tin7509** 01:35
I’d like to do the Sync one before the next stateless call

**trent_vanepps** 01:35
were you sick?

**madeof_tin7509** 01:37
Some mental health stuff, no covid. I don’t do well with isolation. 🤷‍♀️

**madeof_tin7509** 01:37
I’m sleeping again, and so doing a lot better.

**madeof_tin7509** 01:38
Sorry to all for falling behind on this stuff.

**madeof_tin7509** 01:42
<@206016661470314496> <@307777296406806529> 
Have a syncing sub group. What are the other approaches being worked on.

**madeof_tin7509** 01:44
I’d like to hear from all of the teams working, a sort of forum on what is going on so teams have a chance to sync on different approaches.

**madeof_tin7509** 01:45
Not tied to that specifically and would love to hear what you all would like to get out of the meetings.

**madeof_tin7509** 01:45
Or thoughts on format

**madeof_tin7509** 01:46
I’d love for more exposure of current work so teams can see pieces they may not have considered otherwise.

**mrchico_** 15:56
> <@!206016661470314496> <@!307777296406806529> 
> Have a syncing sub group. What are the other approaches being worked on.
<@!187490121698770945> I think you mean <@211091239112671234> 🙂

**holiman** 16:48
14th and 21st seems equally good to me

**pipermerriam** 18:48
14th/21st work for Trinity team,  can we get anyone from Pegasys/TurboGeth/Nethermind to chime in on whether your team can attend a call?

**pipermerriam** 18:50
<@456226577798135808> <@!552133098075193354> (and maybe <@!388410641091657729> but not sure that is the righ Thomas from nethermind....)

**Deleted User** 18:50
I should be able to do both dates. Though I am not really ready for this call yet

**pipermerriam** 18:50
So 21st would be better?

**Deleted User** 18:51
no, 14th is fine as well. I don't think 1 week will change a lot

**pipermerriam** 18:54
My goals for the call would be: 1. make sure everyone understands the concept/goals that we need to achieve under the new sync algo 2. evaluation of current sync approaches and how they measure up   3.. brief high level evaluation of ideas thus far.

**Deleted User** 19:03
sounds good

**trent_vanepps** 19:28
<@!364458974906548225> you're thinking <@!489256758989029405>  😄


### 2020-04-11

**tkstanczak** 08:37
both dates ok

**tkstanczak** 08:37
thanks Trent


### 2020-04-13

**timbeiko** 20:44
<@!213672586264051717> and <@!585486628529766433> would be the right people from our side 🙂

**sandra_johnson** 21:56
Ideally one of TeamX, also from PegaSys, would like to be on the call, but being in Brisbane, Australia, the times are usually not ideal for us (understatement 😉 ). So please can you add me to the call <@!187490121698770945> & if unable to attend, could we please get a link to the recording so I can share it with the rest of our team? We are in regular touch with <@!552133098075193354> , <@!585486628529766433> and <@!213672586264051717> , so they can also fill us in on anything we miss.


### 2020-04-14

**m.kalinin** 06:45
When is the call?

**0xraino** 13:53
Literally any date works for me

**m.kalinin** 13:55
April 14th is already now 🙂 That is why I am asking

**pipermerriam** 13:55
Sorry for the confusion everyone. I'm working with James to get this scheduled.  We'll plan on the 21st (week from today)


### 2020-04-15

**madeof_tin7509** 06:41
Yes, invites will go out tomorrow.

**madeof_tin7509** 06:43
^ reply with an <:eth:595688122163920896> symbol and I'll add you to the invite. If you don't see an invite by Thursday than DM me on discord or telegram or however you feel.


### 2020-04-16

**pipermerriam** 16:11
<@!425615769280315392>


### 2020-04-17

**sandra_johnson** 05:49
Since the Sync call will be at 2am in Brisbane 😴 , could the meeting please be recorded so that we can listen to it in the morning?

**pipermerriam** 13:32
Yes, the call will be recorded


### 2020-04-20

**_prototypo** 03:49
<@!364458974906548225> (and maybe <@456226577798135808>) On your recent call with PegaSys' Team X you mentioned that the merry-go-round sync would be maybe 15-20 MBytes in 15seconds for a 24-hour sync. That would mean 1-1.3 MByte/s or roughly 10Mbps. That would  would be difficult for many people to sustain on their networks, especially once one adds in protocol overheads and possibly encryption. Is your answer for those on slow networks to simply use a slower merry-go-round?

**_prototypo** 03:51
<@!364458974906548225> Also, 15-20MBytes/15 sec == only 84-115 GB/day. Is that enough for a full sync? I understand full state is larger than that...

**Deleted User** 06:39
<@!692550965856829481> I gave this number as an example, to let you imagine what it might be like. I did not test whether this is going to work on not

**Deleted User** 06:40
The state is not larger than 84-115 Gb. Again, we need to see how large it is if we count in the proofs, but i would expect something like 60 Gb perhaps

**gichiba** 06:52
> Since the Sync call will be at 2am in Brisbane 😴 , could the meeting please be recorded so that we can listen to it in the morning?
<@!688889240125308981> I'll also do another machine-translation and digest of the call if that's helpful

**gichiba** 06:53
(I'm also in Asia time, although not *quite* as far east as you)

**pipermerriam** 15:11
Call in 25 hours

**pipermerriam** 15:14
<@!692550965856829481> here is a document that attempts to specify a protocol that satisfies the desired criteria.  Maybe reading that will shed some light on the broader concept.

https://notes.ethereum.org/n2bIgRe5SReOM7BZle4jaQ

This is by no means a complete protocol but just an attempt to take a stab at defining something as a starting point.  I know others (alexey) have fundamentally different approaches they are looking into.


### 2020-04-21

**_prototypo** 01:59
Great, thanks to you both

**pipermerriam** 02:10
Call in 14 hours

**madeof_tin7509** 02:31
Zoom link has been added to the invite, and it should have pinged your all.

**madeof_tin7509** 02:31
I think I have everyone who asked to be added to the list added. I’m going back to confirm.

**madeof_tin7509** 02:35
Let me know if you would like a change in email, or to be added to the call list.

**madeof_tin7509** 14:15
1h and 45 minutes out for the sync call

**0xraino** 15:19
<@!364458974906548225> Putting together some questions I had while reading over the mgr note you last posted. I'm going to post them here but feel free to respond on the call if you'd prefer.

**pipermerriam** 15:20
<@!213672586264051717> you could also consider posting them here: https://ethresear.ch/t/merry-go-round-sync/7158/4

**0xraino** 15:24
For those catching up, these are questions following https://notes.ethereum.org/n2bIgRe5SReOM7BZle4jaQ:

* On what order of magnititude do you envision the `EPOCH_SIZE` being?
* If we're intending to swarm, would we need a consistent flexibility policy to prevent different clients from bending different directions in the subtree?
* What namespacing collisions is the 33rd byte of the keyspace trying to prevent?
* Given that the hotspot is prefixed by a 32 byte pseudo-random value, wouldn't it take many epochs to have high probability of covering the entire trie? Do you see the length of the hotspot prefix being a tunable parameter while we develop the protocol or is there an important property to be conserved by keeping the prefix length the same as the block hash length that I'm not seeing?

**pipermerriam** 15:35
> * On what order of magnititude do you envision the `EPOCH_SIZE` being?
"short" 16/32/64 blocks
> * If we're intending to swarm, would we need a consistent flexibility policy to prevent different clients from bending different directions in the subtree?
I don't fully understand this question.  I *think* you are asking whether we need a way to try and ensure that clients are focusing on the same data.  I believe this would probably be addressable via extra-protocol mechanisms like an implementers guide with clear instructions on the "proper" client behavior.
> * What namespacing collisions is the 33rd byte of the keyspace trying to prevent?
The first 32 bytes are the `keccak(address)`.  Under this we need the ability to address into two sub-trees.  The contract storage, and the merklized code (projecting that we will do this).  In order to address unambiguously into the sub-trees we need an extra something to namespace the paths into those trees so we can easily differentiate whether something is referencing code or contract storage
>  Given that the hotspot is prefixed by a 32 byte pseudo-random value, wouldn't it take many epochs to have high probability of covering the entire trie? Do you see the length of the hotspot prefix being a tunable parameter while we develop the protocol or is there an important property to be conserved by keeping the prefix length the same as the block hash length that I'm not seeing?
Nothing importand about prefix length matching block hash length.  This is an area that needs more brains and thought but my general intention here would be for the protocol to take this into account and have the parameters tuned properly so that sync can happen "optimally" in optimal conditions with a very low probability that clients would have to wait around for the hotspot to land in the rarea of the tree they are waiting to finish.

**0xraino** 15:43
> I think you are asking whether we need a way to try and ensure that clients are focusing on the same data.  I believe this would probably be addressable via extra-protocol mechanisms like an implementers guide with clear instructions on the "proper" client behavior.
Yeah, you got it. That makes sense.

**0xraino** 15:43
Everything make sense actually, thank you!

**madeof_tin7509** 15:43
My internet is being buggy, working it out before the call. 

Reminder:20 minutes out btw

**pipermerriam** 17:03
<@!187490121698770945> did you happen to start recording at the beginning.  I ended up forgetting and hitting record about 10 minutes in

**madeof_tin7509** 17:06
Yeah I did 👍

**madeof_tin7509** 17:06
It’s converting now I’ll see how it looks

**madeof_tin7509** 17:14
It looks good

**madeof_tin7509** 17:15
I’ll upload it, create a link and DM it to you.

**madeof_tin7509** 17:15
And anyone else who would like one

**pipermerriam** 17:16
If you can send me the raw file that would be ideal

**pipermerriam** 17:16
wanna try this: https://webrtc.github.io/samples/src/content/datachannel/filetransfer/

**madeof_tin7509** 17:16
I meant uploaded the raw file

**madeof_tin7509** 17:17
But, Let me take a look at WebRTC

**pipermerriam** 17:17
either is fine, send me a link when you have something.


### 2020-04-22

**gichiba** 03:29
<@!364458974906548225>  <@!187490121698770945>  can I has link too, to transcribe and digest?

**madeof_tin7509** 05:29
Done!

**gichiba** 09:01
aaaaaand a transcript: https://notes.ethereum.org/@afhGjrKfTKmksTOtqhB9RQ/HyW2vY6uL


### 2020-04-29

**tkstanczak** 15:52
state is 40.5GB ->I see that someone was asking

**tkstanczak** 15:53
/// <summary>
        /// Size in bytes, daily growth rate and the date of manual update
        /// </summary>
        public static Dictionary<int, SizeInfo> ChainSize = new Dictionary<int, SizeInfo>
        {
            {ChainId.Goerli,  new SizeInfo(878.MB(), 2.MB(), new DateTime(2020, 4, 24))},
            {ChainId.Rinkeby,  new SizeInfo(13700.MB(), 8.MB(), new DateTime(2020, 4, 23))},
            {ChainId.Mainnet,  new SizeInfo(40700.MB(), 40.MB(), new DateTime(2020, 4, 23))},

**tkstanczak** 15:53
this is from nethermind

**tkstanczak** 16:03
<@!211091239112671234> I have this super simple idea that may address something that Felix mentiones as a problem of high request size to response size ration in GetNodeData

**tkstanczak** 16:03
I mentioned that to him at 2018 DevCon but I think I did not understand that enough to convince him that it works but I still think it is viable

**tkstanczak** 16:04
it puts a minimal effort on the servind node - much less effort than any other discussion that we discuss here

**tkstanczak** 16:04
when sending GetNodeData we can send:

**tkstanczak** 16:04
hash and count

**tkstanczak** 16:05
then what we expect is that the server loads the hash and deserializes it and then traverses the trie in the preagreed mode (depth first preferably)

**tkstanczak** 16:05
as long as it fills the count

**tkstanczak** 16:05
then it sends back response

**tkstanczak** 16:05
it would help both the beam sync and fast sync

**tkstanczak** 16:05
and is sooooo much simpler than any other thing

**tkstanczak** 16:06
and I kept trying to tell myself that it is not a solution but the more we discuss everything the more I believe this is the lightest solution to out problems

**tkstanczak** 16:06
am I wrong here?

**tkstanczak** 16:07
it works with the current network state because if you have the node you are obliged to have full count of nodes (you may stop at traversal to sibling but this will be rare)

**tkstanczak** 16:07
also any fast synced node can serve it

**tkstanczak** 16:08
the only additional effort is having to parse the nodes to serve (so no longer able to serve without CPU / IO only)

**tkstanczak** 16:08
but this can be super optimized without allocating as you only need a very small memory cache for this and a few basic RLP decoding operations)

**tkstanczak** 16:08
it should be very very light

**tkstanczak** 16:11
<@!364458974906548225> have you entirely dropped the research into the sync mode where you can download parts of the state trie by issuign GetNodeData(account_address)?

**tkstanczak** 16:14
as for the merry-go-round sync, my intuition says it is not a viable option so I will most likely not be researching or testing it - are you guys really convinced it is useful?

**tkstanczak** 16:15
this is how I feel the merry go round sync would end:

**tkstanczak** 16:15
[attachment: unknown.png]

**tkstanczak** 16:15
endless adjusting on who syncs what and what state can be server, very manual

**tkstanczak** 16:15
but I will definitely hop on if I am proven wrong

**Deleted User** 16:16
I am definitely not convinced that it will work, but I am also not convinced that it won't work 🙂

**tkstanczak** 16:16
you see - the beam sync was a clear, simple idea, based on existing primitives, and it has some great self-protecting properties

**tkstanczak** 16:16
I am not saying I am convinced - my intuition tells me it will not work

**Deleted User** 16:17
that's fine - we do not have to all research everything and have same opinions

**tkstanczak** 16:17
or rather - that it will lead to significant problems with network stability

**tkstanczak** 16:17
yeah, totally agree

**tkstanczak** 16:17
I do not want to discourage you any more than to mention that this is my opinion now

**tkstanczak** 16:17
and this is the thing of research - if nobody goes that route we will not know

**tkstanczak** 16:18
and we may learn a lot by going there

**Deleted User** 16:18
we will keep you updated as our research/development continues

**tkstanczak** 16:18
I will listen carefully - this is to explain why I will not be very active on the swarm/merry go round sync

**tkstanczak** 16:19
<@456226577798135808> I will be definitely interested to learn how to get the turbo geth capabilities available in Nethermind

**tkstanczak** 16:19
and how it will affect nodes ability to fast sync in the current form

**tkstanczak** 16:20
the thing is, if turbo geth offers archive node capability and is not cloned anywhere then we have a single client network (whether it is good or bad)

**tkstanczak** 16:21
so we want to know whether the effort in turbo geth was more of a research but easy to reimplement or more of an implementation

**tkstanczak** 16:21
as this tells us whether it is viable option for us to add it to the client

**tkstanczak** 16:22
would you have time to jump on a call to explain how exactly you arrange accounts/ structure the db and regenerate the state roots?

**Deleted User** 16:23
I am trying to finalise our first release at the moment, and at the very least freeze the db format. There is one remaining issue left before we can do that, and after that I will be happy to have a call and explain

**tkstanczak** 16:27
great, looking forward to it and good luck with the effort

**pipermerriam** 17:32
<@!489256758989029405> I respect your skepticism.  We've starting the very basics of some work to start prototyping a version of MGR in trinity.   Currently it is just work support the concepts we need for things like how we traverse the trie, but I expect we'll continue to evolve it into a full prototype to demonstrate viability and do some gathering of real data from the real network.

**tkstanczak** 17:41
that sounds very exciting

**tkstanczak** 17:42
are you going to implement beam sync or you are dropping it from Trinity?

**holiman** 18:27
> when sending GetNodeData we can send: hash and count

<@!489256758989029405> maybe I'm missing something... but I don't see how that fundamentally changes anything. I see it as a slider, on one end there's a lot of work for the requestor, on the other end the server does all the work. That change pushes the slider a bit towards the "server does all the work" side, but it doesn't really lower the amount of total "work". Sure, a bit lower traffic going upstream, but that's about it. And since the "server" is the scarce resource, I'm not sure that it's a good change. But again, maybe I just don't understand; if you write it up more properly it'd be easier to discuss (and also share with others)

**jason.carver** 18:36
> are you going to implement beam sync or you are dropping it from Trinity?

Yup, beam sync is staying! In fact, I think it would be a critical cooperative component of MGR. MGR spins to a new state root at every epoch. A high-level goal of MGR is to allow clients to serve data from a previously-downloaded range of keys. Beam Sync is the best approach I can think of to enable that goal of client-serving. (I guess patching up the old key range via `GetNodeData` would be the runner-up). Also, MGR doesn't serve the high-level goal of a startup time within a few minutes. So I don't see any reason to drop beam sync, for now.

**jason.carver** 18:38
Another goal of MGR is to eventually drop `GetNodeData`, but since MGR relies beam sync (which currently relies on GND), it seems that we haven't quite designed our way to meeting that goal yet.

**tkstanczak** 20:32
<@211091239112671234> I mainly wanted to ask Geth team as Felix mentioned the upstream traffic was the biggest issue with fast sync (and he sounded like he represented Geth team's opinion)

**tkstanczak** 20:33
I couldn't find Felix here on the list <@194432762315407360>

**tkstanczak** 20:33
ah ok

**tkstanczak** 20:33
here he is

**.fjl** 20:46
Yeah, I check this channel sometimes but sync is not my main interest TBH


### 2020-05-06

**madeof_tin7509** 23:57
It’s been a while since the last Sync call. We last talked about scheduling the next one for two weeks from now. We still feeling that way?


### 2020-05-07

**madeof_tin7509** 00:00
Two Weeks? Three Weeks? normal time on Tuesday’s 16:00 UTC tentatively.

**madeof_tin7509** 00:01
Added some reaction emojis to get a rough feel.

**pipermerriam** 00:03
(I'm still wanting to do some more investigative work that I haven't done yet as well as a new write-up of the general goals and ideas that have been floated thus far to try and aggregate everything into one place)

**madeof_tin7509** 00:09
I put it on a calendar to remind me to ask this time 🙂


### 2020-05-15

**0xraino** 14:57
This is a half-baked idea but instead of calculating a schedule in advance, couldn't a server node choose a rate of leaf serving and allow the client node to construct the branches from the leaves? This way we naturally take longer on the denser parts of the trie.

**pipermerriam** 15:08
<@213672586264051717> yes, but I think we lose the implicit swarming behavior we're shooting for in that sort of scheme since the various clients would go out of sync and end up requesting disparate data.

**pipermerriam** 15:08
Here's a repost of something I just wrote up internally that I thought might be worth sharing:

regarding Jason's comment here: `https://github.com/ethereum/trinity/issues/854#issuecomment-628934284`  (I really hate the snippets that discord automatically includes)

With a global view of the state trie you can partition it into roughly even chunks like [alexey's diagrams here](https://ethresear.ch/uploads/default/original/2X/6/623b715d0c15a89296778365ab45ccd84f4fc78e.png)

With respect to the goals of Merry-Go-Round sync: If we require a global view of the state to determine the schedule then there is some set of trade-offs that implies and they currently make me uncomfortable because I think they imply hard problems.  Specifically, I think that this is primarily centered around a "Coordination Problem" where those without a global view cannot distinguish between a legitimate schedule and a bullshit one.

Which is why I'm very motivated to find what I'm thinking of as a "naive" approach.  My initial thoughts were to use randomness to poke our way into the tree randomly and "probabalistically" cover the tree iteratively.  Jason points out that the imbalanced nature of the heavy subtries likely makes the randomness approach innefective since contracts like ?IDEX? are incredibly huge and thus the likelyhood of actually landing within that tree is actually less likely than a keccak hash collision.

So...... it is starting to look like there may be a trade-off in play unless a clever solution can be found.  Either accept the complexity of coordination costs or find a new approach to "balance the imbalanced tree".

**pipermerriam** 15:13
I *think* that it is still possible that the random approach can work, if the tolerances for how broadly a client can traverse across the tree are sufficiently broad.  This would mean that for a client to sync ?IDEX? then it would still require that the random pointer into the trie land within range of the contract enough times to fully sync the subtrie.  I think there is research needed to determine if this is viable or not.

**0xraino** 15:25
<@!364458974906548225> I guess what I was trying to say is that any leaf-density -> duration calculation done in the large implies that there's an average rate we want to go iterate through the leaf nodes in the small.

What I'm suggesting is we have a network-wide parameter which is how many of the leaves of the current state trie we want to swarm around (`leaf interval`) in, say a duration of `d` blocks (`d` also a network-wide parameter). We start at the first node in the state that wasn't in the previous duration's `interval`. All nodes in consensus should agree on this so we keep in lockstep, swarming around these `interval`s.

**0xraino** 15:26
I realize I made it sound like the interval was a node-specific parameter before 😛

**Deleted User** 15:27
<@!213672586264051717> that strategy requires consensus on "what did we all do in the previous interval", which is not a trivial problem

**Deleted User** 15:28
imagine nodes joining in the middle of it, how do they know what everybody was doing before?

**Deleted User** 15:29
that is the reason I favour pre-ordained schedule - it eliminates this kind of need for consensus on the past actions

**Deleted User** 15:31
it is possible that MGR becomes wildly successful, and we can employ miners to regulate the consensus on MGR schedule, then, of course, design space widens, but at the cost of putting sync in the hands of miners

**Deleted User** 15:33
at the moment, we have consensus on the block hashes, and state, etc., therefore these are the things we could use to "seed" the schedule

**Deleted User** 15:34
if you however remove the requirement of synchrony of action, then it deteriorates into one of the existing request-response sync algorithms we have now

**pipermerriam** 15:39
<@456226577798135808> do you have any thoughts or intuition on the randomness approach.  Specifically as to whether heavy sub-tries would pose a problem.  Suppose that for any pointer in the trie the default is to serve up to 10% of the keyspace in either direction (20% of the trie available at any given time, and synch epoch of something like 10 minutes worth of blocks).   I'm not sure what the actual probability function is, but I think those numbers result in roughly 100% coverage within ~10 epochs.  I'm just not sure whether my intuition holds for really heavy subtries and how problematic they would be  (no realy question, just looking for people to poke holes in the idea).

**Deleted User** 15:43
my intuition makes me sceptical on the randomness approach, because, as you know the "measure" of state_key => density is not very uniform. And unless you can come up with an easy way to transform this measure into a more uniform measure, the randomness approach will leave large parts of the state unexplored. But I do not think such transformation of measure can be compactly described - it basically depends on the "shape" of the state itself

**Deleted User** 15:44
it would work if the state was very compressible and could be generated by some very small function, but I doubt this is the case

**Deleted User** 15:45
and if it is the case, that small function might be incomputable (it is similar to computing Kolmogorov's complexity, which is incomputable in general)

**Deleted User** 15:48
but I might be wrong - perhaps one can enumerate all large contracts, assign weights to them, and produce the measure transformation from that

**Deleted User** 15:48
and perhaps such transformation can fit in couple of Mb string

**Deleted User** 15:49
that string needs to be computed by someone who has the entire state though

**Deleted User** 15:49
which kind of goes against one of your desires

**Deleted User** 15:50
what we do in our approach is we explicitly maintain the measure state_key => density, so we can always use it to slice up the state uniformly

**Deleted User** 15:52
you can use something like that too, but perhaps with a lower precision - low enough that the description of the measure becomes small enough to share around


### 2020-08-27

**cyber_hokie** 18:00
Is there any meaningful research going on around database migrations between client dbs? For example, a tool to migrate dbs from OpenEthereum to Geth would be really helpful given the current rollback of OE stable requiring a re-sync

**Deleted User** 18:03
I think OpenEthereum is providing (or going to provide) a migration program

**Deleted User** 18:03
as far as I know, they are testing it right now

**Deleted User** 18:06
but the answer to your question is basically "no"

**cyber_hokie** 18:10
Thanks Alexey!

**__lithp__** 19:38
I have a script which can read a Geth / Parity database and turn it into a format Trinity/py-evm understands

**__lithp__** 19:39
But I don't think there's anything which solves the general case


### 2020-10-15

**0xalizk** 15:37
I have two questions 
(1) what minimum hardware spec would you recommend to run an archive node in terms of cores, RAM, SSD and 
(2) is there a reason to run a full node besides an archive node (would some queries be faster?)?

**vorot93** 15:42
<@!636212126939217941>
1) turbo-geth archive node consumes between 500 and 750 GB on SSD, depending on pruning settings for optional data (e.g. receipts).
2) The difference is that archive node keeps *all* historical states on disk, while non-archive node deletes old states after a period of time. If you already maintain an archive node, there is no sense in keeping a pruned node in addition.

**0xalizk** 15:48
thanks <@!329594653097721856> makes sense


### 2020-11-13

**vorot93** 19:53
<@&688090867927482525> <@&595683059651706974> <@&652918665943056397> I have talked to <@&595684226221735986> and they seem to have their own ideas wrt eth/65, so I suppose we can ignore my eth/65 split proposal

**vorot93** 19:54
If we need the new transaction type on the network we should just roll out eth/66 and eth/67 and expect all other clients to just catch up

**vorot93** 19:55
rust-sentry and the new txpool service will support whatever the new innovations are in the protocol

**.fjl** 19:56
Yeah, I think the same thing

**.fjl** 19:59
The eth versioning situation is that we already have a proposal for eth/66, which would add the request IDs. But nobody has implemented that, so we should just remove the protocol version number from the request id EIP and define eth/66 as eth/65 + new TX type.

**vorot93** 19:59
It’s not hard to implement eth66

**vorot93** 19:59
Nobody has just championed that yet

**pipermerriam** 19:59
Why is nobody implementing ETH/66?

**.fjl** 20:00
I mean, it's not available in any implementation today, right?

**vorot93** 20:00
> Why is nobody implementing ETH/66?
<@364458974906548225>  🤷🏻‍♂️

**vorot93** 20:00
I can implement it in sentry in 5 minutes if there’s demand

**vorot93** 20:01
So that’s the question for <@&688090867927482525> really

**.fjl** 20:01
I think right now, most implementations are at eth/64

**.fjl** 20:01
Trinity has 65, I think

**vorot93** 20:01
Let’s get this ball rolling ffs

**.fjl** 20:01
I would prefer that everyone implement eth/65 first

**vorot93** 20:02
It’s in sentry already

**.fjl** 20:02
Because it improves the TX propagation a lot

**vorot93** 20:02
I’m going to set eth65 as baseline in rust-sentry

**pipermerriam** 20:02
I'm just surprised to see the suggestion to drop eth/66

**vorot93** 20:02
If some implementations are lagging behind and unable to connect - too bad

**.fjl** 20:03
I'm not suggesting we drop it

**.fjl** 20:04
I'm suggesting we reschedule things so that the implementations which are behind right now, namely besu, nethermind, can implement eth/65 (TX relay fixes) and then eth/66 (new TX format) without adding the request IDs.

**.fjl** 20:05
Just trying to avoid a situation where the new TX format depends on request IDs

**.fjl** 20:06
I do like the request IDs, and they should go in, just think it's less urgent than new TX format

**pipermerriam** 20:06
👍

**vorot93** 20:07
what’s the purpose of adopting a protocol if we as the dev community are lenient wrt implementation?

**pipermerriam** 20:07
I still don't quite grasp why upgrading to these new protocol versions is difficult...

**vorot93** 20:07
maybe we should stop protocol development then?

**vorot93** 20:07
much less time wasted on EIPs that go straight into trash can

**pipermerriam** 20:08
> what’s the purpose of adopting a protocol if we as the dev community are lenient wrt implementation?
Is this in reference to maintaining support for the old versions like 64/63? Or maybe better said, that we're taking into consideration that lots of clients are still on old versions?

**vorot93** 20:09
Yes, and to excuses for not adopting already agreed upon protocols

**pipermerriam** 20:14
Still probably a function of Geth being the 5000 pound gorilla.  It defines the network for the most part and so if it support the old protocols then there's little incentive to upgrade.

If market share were more evenly distributed then individual client choices would have more impact since 1) it should be of less conesquence for any single client to drop support for an older protocol version 2) individual clients adopting the newer versions would make them more appealing 3) the combination of these effects *should* create a rolling incentive to keep close the the latest protocol because the further behind you get the less clients you can actually connect with.

Instead, all that matters today is that you support at least the oldest version geth supports.... So we kind of have to wait for geth to drop support for old versions before it even matters if we move forward.

**pipermerriam** 20:15
To be clear, this isn't a criticism of geth.  They are thankfully very conservative in their choices which occasional causes me mild frustration, but more importantly, they have maintained a very stable network largely on their own for a long time.  💯

**draganrakita** 20:17
You know <@!329594653097721856>, this is exactly reason why you were kicked from OE. We didnt discussed anything, just said that you dont need to speak in OpenEthereum name.

**lightclient** 20:26
Was there a discussion somewhere where we decided to create new eth/N versions to support typed txs? I thought on the ACD we (roughly) decided that overloading the existing wire protocols was best?

**.fjl** 20:32
I think it's just a coincidence this came up here right now

**.fjl** 20:32
But we did discuss this in the geth team today

**.fjl** 20:33
I think rolling a new protocol version is the only good way to get this done

**.fjl** 20:34
If we just enable new Tx types on eth/65, peers can't know if the other side supports the new type and it might lead to unintended disconnects

**.fjl** 20:34
Basically, the good order to roll it out is

**lightclient** 20:35
If the tx_pool doesn't accept typed txs until after the fork, wouldn't this mean that no clients would propagate typed txs until we're confident everyone has upgraded?

**.fjl** 20:35
(1) new eth protocol (2) new tx type allowed in chain (3) new tx type allowed in txpool

**.fjl** 20:36
<@543900561460822016> yes, in theory it would be possible to do it this way

**.fjl** 20:36
I.e. just really make sure it won't propagate the new txs until after the fork

**.fjl** 20:38
I'd personally feel safer with having a new version. This would also ensure that, come Berlin, all clients support at least eth/65.

**.fjl** 20:39
Then we could drop support for eth/64 right after

**.fjl** 20:39
Doesn't that sound nice <@329594653097721856>

**vorot93** 20:39
we should still roll out eth66 as is

**vorot93** 20:40
and new tx type would be eth67

**lightclient** 20:41
<@!194432762315407360> I don't have a super strong preference, better safer than sorry I suppose. Are there any other advantages of rolling out tx types in a new wire format?

**lightclient** 20:42
(beyond avoiding disconnects with clients inappropriately sharing typed txs, and forcing eth/65 adoption)

**.fjl** 20:43
On ACD, we also discussed that from a protocol spec point of view, it'd be pretty rude to just send a different object than what's specified

**lightclient** 20:44
yes, but if it's prior to the fork wouldn't the peer be breaching spec anyways?

**.fjl** 20:45
No, because the p2p network is not directly tied to the hard fork

**lightclient** 20:46
hmm, yes it isn't ideal (e.g. trying to make an implicit agreement about tx structure)

**.fjl** 20:47
It's actually really good they're not tied

**.fjl** 20:47
For example, it means we could build support for block witnesses into the protocol even if the consensus doesn't support them yet

**.fjl** 20:48
The fork is only about allowing new type txs in blocks.

**.fjl** 20:48
Because that's all a chain fork can do, change the rules for what's OK or not OK in a block

**lightclient** 20:49
fair point, i'm convinced bumping the wire protocol with typed txs is the correct approach

**.fjl** 20:50
Very cool

**holiman** 20:55
> This would also ensure that, come Berlin, all clients support at least eth/65.

Another way to phrase it is: all clients (besu, geth, OE) become forced to implement it, or they can't get any transcations... :/

**vorot93** 20:56
Can’t connect actually

**vorot93** 20:56
64 would not be in the supported caps in hello message

**.fjl** 20:58
About the backwards compatibility: I think it's important to keep some amount of backwards compatibility regarding the protocols. The Geth perspective is: we'd be happy to drop support for old versions, yes, but it's not always possible because we really value client interop

**holiman** 20:58
But actually, 65 would also need to be replaced, right, because they also speak 'transactions' and hashes... ?

**.fjl** 20:59
hehe, yeah, we didn't actually remove the transactions message in eth/65

**.fjl** 21:00
oh wait, it's actually supposed to be this way, sorry

**.fjl** 21:00
the 65 relay is like: send transactions to sqrt(peers), send hashes to everyone else

**.fjl** 21:00
(like for blocks)

**vorot93** 21:01
why not gossip hashes?

**holiman** 21:01
Regardless, if we speak 'eth65', and you send me a new-type tx, that's a protocol violation, right?

**vorot93** 21:02
<@!211091239112671234> it should be

**.fjl** 21:02
that would be the idea, yes

**.fjl** 21:02
and it's also the behavior we have right now

**holiman** 21:03
Ok. I'm not sure it's the behaviour we have right now. I mean sure, but that's because nobody has released a client with a more "lenient" tx parser... Which isn't an unsurmountable obstacle..

**vorot93** 21:04
Or we could just roll out new protocol

**.fjl** 21:04
<@!211091239112671234> my issue with this approach is mostly that we won't have a precise indicator for this 'has the new tx parser' feature. It's much more clearly defined with rolling out a new protocol version.

**vorot93** 21:04
And not make hacks upon hacks

**.fjl** 21:06
<@!364458974906548225> what I wanted to say about your earlier message

**.fjl** 21:07
it's surprising to hear this perspective ('clients don't bother to implement more than the minimum geth supports'). I always kind of think clients would be happy to implement new protocols if they are clearly better than the old version. It should be in the interest of client developers to have a better networking protocol.

**_shemnon** 21:07
> Another way to phrase it is: all clients (besu, geth, OE) become forced to implement it, or they can't get any transcations... :/
To be clear, this is a downside?  😉

**.fjl** 21:08
I think it would be good to have support for eth/65 in all clients because it's much better than eth/64

**holiman** 21:09
It's a downside if you guys feel that it's unfeasible and can't be done in any reasonable time. It's ok if you're all "yeah it's in our next sprint anyway"

**_shemnon** 21:09
Clients can get awat with not implementing DevP2P upgrades because there is no stick like a hard fork.  That's the #1 thing keeping EVM and block processing in order.

**_shemnon** 21:10
Plus a lot fo the DevP2P upgrades are of the form of "here it is" rather than the type of discussion we get for on-chain things.

**.fjl** 21:10
Wait, that's not true

**.fjl** 21:10
For all past protocol updates, we published the EIP months in advance

**.fjl** 21:11
And then implemented it, and tested it

**vorot93** 21:11
FWIW eth65 and eth66 are *clearly* advantageous to what we had before

**holiman** 21:11
It might not be true in a technical sense, but perhaps it's true in a subjective way, since it doesn't get as much discussed on ACD meetings

**_shemnon** 21:11
But other clients don't participate in the same way as hard forks.  There's no ephemeral nets, no rollout on test nets, no interoperability fairs.  The spec may be published months in advance but that can't be mistaken for buy-in.

**vorot93** 21:12
eth65 negates much of network spam and eth66 allows for streamlined sync implementation

**.fjl** 21:12
<@!403707149043105803> we are actually working towards much better compliance tests for eth at the moment

**holiman** 21:12
> eth66 are clearly advantageous
Yes, but it doesn't give an instant payoff, since the old code-paths will still remain for a forseeable future, so we can't rewrite the entier msg handling stack to be message-id-based anyway. I mean it's MUCH better, but that's the reason we never rushed to implementing it

**vorot93** 21:13
Yeah, there is kind of a moral hazard here

**_shemnon** 21:14
But my point is that because it is mostly optional (unlike hard forks) clients can dissent and not feel the need to vet the implementation to a deadline like the hard forks require.  If one client said "over my dead body" for a hard fork EIP it gets shelved.  The DevP2P allows clients to advertise or not and the protocol flows around it.

**_shemnon** 21:16
If we want more emphasis on keeping Devp2p in sync there need to be more hard cut offs, whatever it looks like.

**_shemnon** 21:16
Compliance tests and a "scoreboard" is a great start.

**.fjl** 21:16
<@!403707149043105803> I've tried raising my networking EIPs on ACD calls in the past. It never worked, people were a bit interested, but mostly didn't get it. Maybe ACD is different now, more focused, IDK. I've come to the conclusion that EIPs are not the best way to discuss networking updates. It's much easier to just build / spec the thing, then talk client implementers into supporting it with solid reasoning, stating advantages.

**lightclient** 21:17
> If we just enable new Tx types on eth/65, peers can't know if the other side supports the new type and it might lead to unintended disconnects
re this: does that mean the wire protocol would need to be bumped everytime a new tx type is added in a hard fork?

**.fjl** 21:17
For eth/65, the big advantage, which peter also announced at the time, is that it reduces tx relay traffic by an order of magnitude.

**.fjl** 21:18
IMHO that should be a really good reason for everyone to just implement it.

**.fjl** 21:18
<@!543900561460822016> no, it's really only for supporting typed TXs in general.

**.fjl** 21:19
<@!403707149043105803> the current test results are listed here: https://hivetests.ethdevops.io/

**.fjl** 21:19
(it's the 'eth protocol' test)

**_shemnon** 21:20
But when you talk advantage vs a live/die type thing, some bizdev person is always going to syphon off resources to revenue generating tasks and say that their pile of cash is bigger (and most of the time it is).  But if there were other metrics, like a compatability scoreboard, that would help in getting resources.  The hivetests website helped us alot in our last few sprints.

**lightclient** 21:20
<@!194432762315407360> so sending a tx type that a peer doesn't understand would not be grounds for connection termination?

**.fjl** 21:20
We're going to improve the test suite over time, it's very new.

**.fjl** 21:21
<@!543900561460822016> this is something we should discuss, it's an interesting question how this should be handled.

**_shemnon** 21:21
It (the hivetests website) is also helping us get our crypto faster since we can point to something and show objective impact.  Task prioritization has been quite a struggle since covid.

**.fjl** 21:22
<@!403707149043105803> Are you working on besu?

**_shemnon** 21:22
yes

**.fjl** 21:22
very cool

**.fjl** 21:22
I've been working on hive a lot last couple weeks, to get more test suites up

**.fjl** 21:24
Wasn't really sure who I should contact for besu issues, I've pinged `@davemec` on a PR couple days ago, but no response yet.

**.fjl** 21:25
Anyway, we'll keep working on eth/65 specific tests, and will hopefully add tests for typed TXs in relay soon.

**vorot93** 21:39
let me just say that I totally agree with Danno here and this is my line of thinking as well

**vorot93** 21:39
unless we make devp2p upgrades mandatory in practice, they will remain dormant for many months and years

**vorot93** 21:40
we still haven't fully transitioned to EIP-8 handshakes - and that upgrade is back from 2015!

**.fjl** 21:40
yeah, that's quite annoying

**.fjl** 21:40
I would really like to turn off the legacy handshake decoding

**vorot93** 21:41
rust-sentry does not support legacy handshakes

**vorot93** 21:42
as a result OE cannot connect to sentry nodes 🤦‍♂️

**.fjl** 21:42
Yeah, we should fix that in OE

**.fjl** 21:42
You know OE, can't you just send a PR to change it?

**vorot93** 21:42
https://github.com/openethereum/openethereum/pull/81

**.fjl** 21:42
OE also doesn't do the snappy compression

**vorot93** 21:42
the ball is in OE's court to merge this

**.fjl** 21:43
very cool, thanks for that PR!

**vorot93** 21:44
also, eth/65
https://github.com/openethereum/openethereum/pull/38

**vorot93** 21:44
Closed as "not a requirement for berlin fork"

**.fjl** 21:45
I see

**vorot93** 21:46
unless protocol upgrades become a stick, at least some people won't bother

**karalabe** 21:50
Hmm, well, I think there's going to be an ever stronger push from us since we want to drop - eventually - trie-node-by-hash requests

**vorot93** 21:51
GetNodeData?

**karalabe** 21:51
yup

**karalabe** 21:51
That single request alone locks in the database format

**vorot93** 21:51
turbo-geth just drops these requests afaik

**karalabe** 21:52
yes, but a minority client can get away with a lot of things a majority cannot 🙂

**vorot93** 21:52
OE too
https://github.com/openethereum/openethereum/pull/14

**draganrakita** 23:24
Including new things is not instant magical thing, and it always depends on priority and resources. Rushing things is out of question (Our OE predecessors did that and we needed to revert a lot of things).

**draganrakita** 23:25
`eth/65` is not as ready as vorot hinted and EIP-8 needs to be changed it is of low priority, but ether way it is scheduled to be merged after berlin


### 2020-11-14

**.fjl** 17:51
<@429719902363058177> thanks for your perspective!

**.fjl** 17:52
It would be nice to get the EIP-8 related change merged as soon as possible. It is really low risk to put that in, and it would really help the ethereum network to remove support for the legacy handshake.

**draganrakita** 19:51
And it will be merged, just after berlin.


### 2021-01-29

**pipermerriam** 17:23
I'm looking to archive this channel.  👍 / 👎 (will proceed based on vote sometime next week)


### 2021-01-30

**_shemnon** 06:11
(to explain my -1) I'm expecting there will be discussions around Geth's Snap Sync this year and this would be the appropriate channel for htat.


### 2021-02-20

**chaserxy** 13:58
for geth archive node,
* how much SSD do you need?
* how much HDD?
* for the SSD, do you need NVMe, or will SATA speeds suffice?

**pipermerriam** 15:23
I'm syncing a geth archive node right now.  It's still 1year7months behind the tip of the chain and consuming 2.7 TB of disk.  I'm expecting it to be close 6-7TB by the time it is fully synced.  Disk is 3x 4TB SSD's in a logical volume.

**chaserxy** 16:58
sorry, I  should've been clearer -- I know how much an archive node weighs (https://etherscan.io/chartsync/chainarchive), what I wonder is how much of that can I store on the HDD.

**pipermerriam** 17:27
To the best of my knowledge, geth is going to need all of it on fast disk because it is just one massive leveldb database and there's no distinction between archive state and recent active state (it all lives in done database)

**ryanleeschneider** 18:45
There's the ancient DB but I'm not sure how much if any of the archive state is moved to there, I can check on Monday.

**chaserxy** 22:13
ugh. now please tell me it needn't be all NVMe's...

**chaserxy** 22:14
thanks Ryan, that would be quite helpful for me.

**pipermerriam** 22:24
Ancient dB doesn't house state data to the best of my knowledge


### 2021-03-01

**karalabe** 11:26
You can only store the ancient folder on an HDD, which is essentially just the chain (blocks)

**karalabe** 11:26
That's 200GB

**karalabe** 11:27
In the grand scheme of things, for an archive node, that's a drop in the bucket


### 2021-03-04

**chaserxy** 23:11
thanks, Peter. what IOPS shall one shoot for? SATA or NVMe?

**lightclient** 23:47
<@!451873750502342686> I've stored ancients on a SATA HDD before, no issue


### 2021-03-06

**chaserxy** 03:09
<@!543900561460822016> I meant both with SSDs, whether I need the extra (expensive) speed of NVMe's, or will SATA SSDs suffice. as Peter said, it's not worth for archives to add another drive just for storing ancients.


### 2021-03-08

**ryanleeschneider** 20:03
We see significant "spikes" in IOPS on our archive nodes every ~2.5h but otherwise the throughput isn't that high (for an idle node not handling RPC traffic), here's a bit of dstat on such a node (not during the spikes):
```
$ sudo dstat --disk --disk-tps
-dsk/total- -dsk/total-
 read  writ|#read #writ
1274k 6171k|  43    78
   0  8192B|   0     2
8192B 8192B|   1     2
   0  8192B|   0     2
   0    16k|   0     4
  24k 8192B|   3     2
  40k   12k|   4     3
8192B 8192B|   1     2
   0  8192B|   0     2
 112k 8192B|  11     2
   0  8192B|   0     2
2400k 8192B| 255     2
 448k 8192B|  47     2
  44k 8192B|   6     2
   0  1556k|   0    18
  60k 1540k|   6    19
   0  8192B|   0     2
8192B 8192B|   1     2
   0  8192B|   0     2
   0  1224k|   0   306
   0  8192B|   0     2
1372k 8192B| 154     2
```

My guess is the spikes are related to leveldb background work but I haven't had time to debug, and they don't seem to be affecting our RPC performance.


### 2021-03-09

**chaserxy** 14:25
thanks Ryan, that's useful! so an already-synced archive node generates negligible IOPS. during the initial sync though I guess it's much higher. do you think SATA speeds are realistic in syncing an archive node from scratch?

**ryanleeschneider** 17:16
Depends on what kind of time frame you're willing to wait, definitely the more IOPS the better but both are going to be somewhat slow-going.


### 2021-03-10

**vorot93** 09:56
On a side note, have you considered deploying turbogeth?

**ryanleeschneider** 17:30
Yes!  It's on my roadmap to try out for sure, but we've been pretty busy with other stuff and so keep using the "alpha" status as an excuse to prioritize other work. 🙂  I really want to try out the rpc daemon for obvious reasons.

**chaserxy** 18:23
I'm thinking on the order of 1-2 weeks. if both SSD types finish under that, I'm fine with both.

**ryanleeschneider** 20:03
It's been awhile since I've last synced geth as an archive node from genesis, probably sometime in early 2020,  so perhaps things have gotten better due to optimizations (or worse due to the size increasing) but at that time even on NVMe drives it took ~30 days.


### 2021-03-12

**pipermerriam** 17:34
I'm on the last 1-2 days of an archive sync.  ~30 days is accurate.


### 2021-03-29

**jochembrouwer** 20:51
How does <@&595686066309169185> implement the parallel account fetcher for beam sync? If I naively implement it my node starts spamming other nodes with only single node requests, does trinity somehow batch this?

**jochembrouwer** 20:51
We are working at beam sync here; https://github.com/ethereumjs/ethereumjs-monorepo/pull/1171. Just ran and verified a block 😄

**jason.carver** 20:53
Yeah, roughly speaking it walks down the trie one level at a time for each batched request. So obviously the root node is still a single node, but the next one down is 16, then the next is 256, then you hit the request limit pretty quickly, anyway.

**jason.carver** 20:55
Here's the step where we gather the missing trie node hashes for the next request: https://github.com/ethereum/trinity/blob/b83677e491ece266e5b719c8e017a78e0be8d8fa/trinity/sync/beam/state.py#L249-L268

**jochembrouwer** 20:59
Great 😄


### 2021-04-22

**chaserxy** 21:40
are any of the eth1 clients capable of running in light client mode such that it's suitable for production environments?


### 2021-04-23

**.vbuterin** 19:10
geth-light has existed for years, no?

**.vbuterin** 19:11
I guess the main challenge for "production environments" is that servers are not always easy to find

**.vbuterin** 19:11
It sometimes works excellently and sometimes you have to try three times to send a transaction

**.vbuterin** 19:11
at least that was how it was last time I tried


### 2021-04-24

**chaserxy** 20:35
I dunno. I haven't tried in ages, but the article series from Piper (https://snakecharmers.ethereum.org/the-winding-road-to-functional-light-clients/) spells to me that the LES protocol is practically broken. or at best unsuitable for production.
[attachment: unknown.png]

**chaserxy** 20:38
asking bc I want to convince a project to use ENS resolution, but they need to be trustless and thus can't rely on Infura.

**pipermerriam** 20:54
<@!451873750502342686> They can run their own LES infrastructure, dedicated full nodes to serve their light clients.  Development of the networking infrastructure (portal clients) outlined in that blog post series is underway but likely not ready for real use cases for 12 months or so...


### 2021-04-25

**chaserxy** 17:13
thanks for the heads up! unfortunately that's no good for this use case. the project itself is a decentralized network, so the dev team running Ethereum full node servers and all other nodes relying on those defeats the purpose. looking forward to portal clients though!

**chaserxy** 17:15
<@!202397237962211328> I may be mis-assessing the usability of LES above, correct me if that's the case.

**zsfelfoldi** 22:08
there are ongoing efforts to improve the situation 🙂 I'd say it's often pretty good, some other times it's indeed hard to find servers. There is already an API in place that allows you to run your own light server full node and prioritize your own clients there. If you do that then you can have many totally reliable light nodes while running a single full node. If you don't want to run your own full node then you clients will depend on the public service supply that currently consists of some altruistic nodes giving away free service. An in-protocol incentive system is coming soon and will hopefully improve the server availability. Improved topologies (somewhat similar to Piper's gossip network plans) are also planned and are related to the incentivization efforts.

**zsfelfoldi** 22:10
Functionality-wise geth-light can provide more or less the same API as full nodes, as long as there are working server connections.


### 2021-04-26

**chaserxy** 00:32
thank you! you got me excited about the upcoming incentivization! where should I look to learn more about it?


### 2021-04-27

**zsfelfoldi** 00:31
Unfortunately the available docs are pretty ancient (from around devcon5 where I first presented the theories):
https://github.com/zsfelfoldi/incentives
Since then there was a lot of progress with the implementation, though as it usually happens with these things the devil in the details made it harder than it originally appeared 🙂 So now a few things are different but I am currently working on some new docs, I'll upload them in the same repo. Now the ETA for test operation on Rinkeby is Q3 2021.

**chaserxy** 01:10
very cool, I'm looking forward to that materializing! by the way, your Devcon 5 video that you allude to on the Github page is online here: https://www.youtube.com/watch?v=ipoApuPzjm0


### 2021-05-28

**pipermerriam** 14:41
Given that SNAP has been fully deployed and we have <#731173407064064011> for a generic catch-all, I'm looking to archive/graveyard this channel as part of a broader effort to clean up how many channels we have.

