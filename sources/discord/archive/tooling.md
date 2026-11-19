# #tooling

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2020-08-21

**protolambda** 12:27
This channel is here for anyone building Eth2 tooling, for debugging, data-science, or other purposes. Tooling is a great common-good, and something that can improve insight of developers to improve clients. This channel starts a bit as a catch-all, but if there is a clear need for something specific, we may open additional channels later.

**protolambda** 13:18
Here is a list of many different tools we have. It may not cover everything, but should help you get familiar with the tooling ecosystem:
https://notes.ethereum.org/@protolambda/eth2_tooling

**protolambda** 13:20
Also, shout out to <@&739298725154783314>/bitfly, beaconscan/etherscan, <@!144468805697929216> , <@&595681771690000403> team, <@!604062686623432740> , and others (sorry if I forgot). Pretty much everything is open source, and it's been incredibly useful to a lot of us.


### 2020-08-25

**sproul** 05:12
Heya <@!471975503859810316> , at SigP we've been wondering about how eth2.ethernodes.org works. The number of Lighthouse nodes seems to be dropping and dropping, with several nodes we know of not appearing at all. Could you give us a quick summary of how it works and whether it's up-to-date? We'd like to work out if there are any changes we've made recently that might have broken Lighthouse detection. Feel free to DM me and I'll make a group DM with <@!498009160982724610>

**protolambda** 09:31
What I experienced with rumor is that you need at least the right subset of protocols to be negotiated as part of libp2p identify, otherwise it may fail. Just a guess though, passive crawling is getting more difficult


### 2020-09-01

**cortze** 08:04
Can you be a bit more specific on `you need at least the right subset of protocols to be negotiated as part of libp2p identify` ?

I'm trying to start running a small crawler on medalla with rumor and the connection to my beacon-node fails dialing.

I'm kind of new with Eth2 so there must be something I'm forgetting about

**protolambda** 08:24
Libp2p (the networking library used in eth2) has a thing where it communicates what each end of the connection supports. If you miss things, some node implementations may not like it, and drop the connection, before you can exchange anything meaningful. And normally the libp2p identify protocol runs as one of the first things.

**protolambda** 08:24
As a crawler you would want to register these protocols in your local libp2p host, before connecting

**protolambda** 08:27
Some, like serving blocks, won't have to be implemented for an initial connection to work, but do need to be registered. Then later, you may get a request for blocks, and get dropped. If you send a status message that you're still at genesis, you may avoid such sync requests. But at the same time, if nodes can't get blocks or gossip from you, you'll get disconnected eventually. Good enough to crawl though, for now.

**protolambda** 08:30
There are some example scripts in the rumor repo to help get you started and connected with rumor. Recently Prysm may have changed their behavior, and we're looking at connection issues there. You should be able to connect to other clients just fine, if you use the example to mock protocols

**cortze** 09:13
Thanks proto!
Regarding the mock scripts of the repo, I'm already using them as a template to connect the rumor node to the Lighthouse node that I'm locally running. The only problem is that while I'm getting able to establish the connection with the lighthouse nodes from the attacknet, I'm unable to connect to my local lighthouse node:
It reports:
- When I try to connect ussing the peer multiaddress `args=[peer connect /ip4/127.0.0.1/tcp/5052/p2p/16Uiu2HAm1GXHc6V5t2AhMupFykeP5fJerTiLGrtL2wdyTAY78x8M] error=failed to dial 16Uiu2HAm1GXHc6V5t2AhMupFykeP5fJerTiLGrtL2wdyTAY78x8M: all dials failed  * [/ip4/127.0.0.1/tcp/5052] failed to negotiate security protocol: message did not have trailing newline` 
- When I try to connect ussing the enr `args=[peer connect enr:-LS4QOTPWbZEKW5rnS1TEgah8ztXnuImzHwfJYDpibQyPChvKJf7WPa28-iB7TU7CfWFGXywINu6O4RpwPJlKgjfNBmCCj-HYXR0bmV0c4gAAACAAAAAAIRldGgykOenXVoAAAAB__________-CaWSCdjSCaXCEX6np2YlzZWNwMjU2azGhAlbOELCThFDeCS6wgBu-ealFZyPcvH9jmaAKA6kL6dF-g3RjcIIjKIN1ZHCCMHQ] error= failed to dial 16Uiu2HAm1GXHc6V5t2AhMupFykeP5fJerTiLGrtL2wdyTAY78x8M: all dials failed   * [/ip4/95.169.233.217/tcp/9000] dial tcp4 95.169.233.217:9000: connect: connection refused`

**protolambda** 10:02
One of the lighthouse attacknet nodes is down due to update issue, that may be the problem, will check IP later for you.

**cortze** 10:30
Sorry, the one that is failing to dial is the local medalla client that I have localy

**protolambda** 10:33
Ahhh

**protolambda** 10:33
I see

**protolambda** 10:33
You pointed it at the http api

**protolambda** 10:33
But you need to connect on port 9000

**cortze** 10:33
oh!

**cortze** 10:34
and while would it be refused the connection using the ENR

**protolambda** 10:34
Also, the default port of rumor is 9000 as well. Change one of the other to avoid a port conflict on localhost

**protolambda** 10:35
I think you may have some settings mixed up. 5052 is the default http port

**cortze** 10:38
I see! now seems that the first option works fine

**cortze** 10:40
Thanks a lot!


### 2020-09-03

**cortze** 08:20
Hey proto, which is the best replacement of bash `>` and `>>` in rumor?

I've been using `| tee` also and it doesnt work

**cortze** 08:20
e.g. `peer list all --details | tee peer_list.txt`

**protolambda** 09:00
The rumor commands just log to the global logger, it's iffy what the best approach is to handle the output data. Each log variable is available to query from the environment though. So something like `$__peers` may work

**protolambda** 09:04
I can add a command later to explicitly output json

**cortze** 11:50
I see usefull being able to redirect the stdout of the the rumor shell comands from the same rumor shell

**protolambda** 12:21
Just released rumor `v0.2.5`, with a grab command: any of those logs variables can now be written to stdout, example: `peer list && grab peers > example.json`

**protolambda** 12:22
The environment vars are all bash (so you can iterate/lookup). But grab will just completely format it as json, and work nicely with stdout.

**protolambda** 12:23
Some p2p commands are just more complex than a single output, hence the logging and variables, keeps things easy to access without awk/jq/etc. magic

**cortze** 15:59
I got a panic runtime error while testing the crawler with as many peers as possible, any idea of what can it be?
```panic: runtime error: invalid memory address or nil pointer dereference
[signal SIGSEGV: segmentation violation code=0x1 addr=0x0 pc=0x9f37cb]
goroutine 6910 [running]:
github.com/protolambda/rumor/p2p/rpc/methods.(*Status).Data(0x0, 0x1157125)
    /home/mikelcortes/rumor/p2p/rpc/methods/status.go:22 +0x2b
github.com/protolambda/rumor/control/actor/peer/status.(*PeerStatusReqCmd).Run(0xc001093e48, 0x1418e20, 0xc0003ba780, 0x0, 0x0, 0x0, 0xabfe5f42, 0xdea336716b7fb5b)
    /home/mikelcortes/rumor/control/actor/peer/status/req.go:46 +0x258
github.com/protolambda/rumor/control/actor/peer/status.(*PeerStatusPollCmd).Run.func1.1(0xc0005a4380, 0x1418e20, 0xc0003ba780, 0xc00054f140, 0xc000d08a80, 0x27)
    /home/mikelcortes/rumor/control/actor/peer/status/poll.go:63 +0x115
created by github.com/protolambda/rumor/control/actor/peer/status.(*PeerStatusPollCmd).Run.func1
    /home/mikelcortes/rumor/control/actor/peer/status/poll.go:54 +0xd8```

**protolambda** 17:00
Some nil pointer deep in the req/resp stack (the callback that is called on the result). Not sure what it could be, I'll take a look soon. Did you set your own status? There may be some unexpected combination of commands that led to this.

**protolambda** 17:02
Anyway, before this becomes a rumor support channel, you're welcome to DM as well.

**protolambda** 17:57
Found the cause: rumor gets an unexpected result code (likely the non-standard rate-limit code used by some clients), and didn't make it an explicit error (rpc code is correct, but request command was not), then fails to find the status it never got (nil pointer). Thanks <@!293154341127454721>

**alex.g.t** 22:56
does anyone know any cli tool that would take eth1 priv key, eth2 validator private key and public withdrawl key and send an eth1 deposit? teku s comes close buy they have a prompt for yes/no in the middle of the process

**ajsutton** 22:59
There's a flag to disable that somewhere... Hang on.

**ajsutton** 23:21
<@!386151184869752834> Sorry, got dragged away.  I have a horrible feeling it gets disabled if you set `--verbose-output-enabled=false` It should also get disabled if the output isn't the console (seems to work for our ATs anyway).

**ajsutton** 23:22
Yep. Shame that's not a separate option - I think it was at one point and could be easily enough if that would be helpful.


### 2020-09-04

**alex.g.t** 05:02
that s fine <@340345049063882753> , will try later, thank you very much

**alex.g.t** 05:33
that worked beautifully (disabling tty), thank you


### 2020-09-10

**ppf.** 12:01
eth2stats not working anymore with lodestar? `--beacon.type="lodestar"` => `level=fatal msg="[core] node type not recognized: lodestar"`

**ppf.** 12:06
oh i see its `--beacon.type="v1"`

**protolambda** 12:15
They not just adopted, but also built, a lot of the standard API. Eventually we hope every client adopts it, so tools like eth2stats don't have to special case things


### 2020-11-06

**.paulharris** 03:24
just as an fyi, starting to look at removing the deprecated teku rest api's that aren't in line with the standard. I've flagged it in a few places, not sure how to contact eth2stats exactly, they may be interested? https://github.com/ConsenSys/teku/pull/3168 Anyone here from eth2stats?

**protolambda** 03:31
Eth2stats was originally created by Alethio, but they stopped. The eth2stats dash, server and client are open source though. And I'm maintaining the stats-client with updates for beacon client compatibility. However, no changes necessary here I think. Simply change the type flag from "teku" to "v1" to use eth2stats with a compliant v1 API

**.paulharris** 03:32
ok cool that's not so bad. just making sure i spread that pr around a bit, because anyone using deprecated api will want to know

**protolambda** 03:33
https://github.com/alethio/eth2stats-client
If it doesn't work please open an issue here and I'll look into it

**jgm** 07:17
<@!680234424037670912> would be good to have the standard API fully implemented beforehand, it makes life difficult otherwise

**.paulharris** 07:22
its basically implemented, just a couple of random options like search by parent root

**.paulharris** 07:22
this is basically wrapping up the feature

**.paulharris** 07:22
really want them gone before we do a RC

**jgm** 07:25
Is it all merged?

**.paulharris** 07:25
a couple of pool posts arent

**.paulharris** 07:25
but the rest is

**jgm** 07:26
Okay, I have some tools that use the standard API so will try to run them against current master of teku and see how they go.  Where would be best to talk about any issues I find, or would you rather me just raise them on the github?

**.paulharris** 07:33
happy to get github issues, theres a couple we've implemented unmerged api PR's , hoping they mostly finish before i have to implement more unmerged PR's


### 2020-11-12

**jgm** 13:30
Not really sure where to put this now, but I've updated `chaind` to work with the current master releases of prysm, lighthouse and teku (caveats apply; please see the README).

I'll aim to bring out new releases as any further changes that impact data collection are made in the run up to mainnet launch.

https://github.com/wealdtech/chaind


### 2020-11-17

**arnetheduck** 09:29
we've considered proposing a flat file format that could be used for block (and possibly state) interchange between clients - the objective would a simply flat format that can be consumed mostly like a dump (but that coincides with the block request format such that these can be streamed directly from disk essentially - is there interest in this? https://github.com/status-im/nimbus-eth2/blob/master/docs/e2store.md is an initial writeup - in nimbus, we would likely use something like this for cold storage as well - it's fairly efficient that way, specially with the (optional) index

**protolambda** 15:55
<@!449019668296892420> what are your thoughts about supporting non-linear history in an index format? Maybe one index file, anchored at some root by file name, per unique branch makes sense?

**ralexstokes** 16:00
<@!449019668296892420> i think this would be great! i'll take a look at the write-up this week

**ralexstokes** 16:01
<@!544848504078598144> and I have been working on a way to re-build slashing history in the event it is lost from on-chain data and hitting bottlenecks w/ the HTTP API

**ralexstokes** 16:01
myself and others have also hit bottlenecks here while doing medalla analysis so definitely use cases today that need a better way to access bulk chain data in a client-agnostic way


### 2020-11-18

**russell6361** 04:38
What is the best way to confirm that BLS keys have been created correctly? Since there is no way, as I understand it, to verify the account on chain through including a transaction in a block, was wondering what the recommended approach is here?


### 2020-11-19

**abstrct** 04:00
Echoing Russell’s question, I’d also love to know the best way to validate keys were created properly. I’ve looked at each of the eth2 clients but haven’t found a relevant utility.


### 2020-11-20

**sproul** 02:35
What I did was recover my keys from my mnemonic using a tool other than the deposit-cli. I used Lighthouse (because that’s what I’m most familiar with) but I think `ethdo` would also work. I manually inspected the `deposit-data.rlp` generated by Lighthouse to check the withdrawal credentials (I used `lighthouse account validator create` after restoring a wallet from mnemonic)

**sproul** 02:36
cc <@336569819833040898>

**lightclient** 02:44
TIL: you can respond to people on discord

**arnetheduck** 09:15
the format per se supports non-linear, though for interchange of finalized blocks, it makes sense to constrain it - hm, perhaps a flag is in order for this case - it's a feature of the plain index that calculating the index offset is `O(1)` and that when streaming blocks, there's a linear read which makes it efficient in terms of disk access - this is the significant advantage in terms of performance because disk seeks are no longer random and caches work much better

**arnetheduck** 09:18
one root per branch gets tricky - the branches share ancestors most likely so you need to create a linked list of indices basically - if anything, I'd replicate the git index files here 1:1, one could say it does the exact same thing (actually, it does something slightly more complex because it supports multiple tails)


### 2020-11-24

**sproul** 23:54
I finally got to reading the `e2store` format proposal. It looks good, and simple enough to implement an exporter for. Are you planning to store your finalized blocks in this format on disk <@!449019668296892420>? (for serving sync requests, etc?)

I agree it would be more useful with a standardised index format for block trees (not just finalized chains). The git index format* looks kind of clunky, and seems to require sorted entries. What if we standardised a binary format for the ProtoArray, or a simplified version of it? It wouldn't need to sacrifice the `O(1)` access for the finalized portion if we encode the finalized slot in the header, and read accordingly. I.e. split the file like: `header | finalized_slot | linear finalized index | branching block tree index`. The `e2` format could remain the same

*Git index format: https://github.com/git/git/blob/123712ba41164146cd711dab6fe107b62d443f12/Documentation/technical/index-format.txt


### 2020-11-25

**arnetheduck** 00:02
> git index
I meant that more as an inspiration, than something to necessarily be used verbatim - they've done a good job though, in general, since git is.. fast :)
> block trees
agree that it would be nice - we'd have to sacrifice some of the simplicity though
>  finalized slot in the header
we lose append-only at that point which makes it more vulnerable to corruption, in general - it would also require moving the non-finalized portion around to compact it, so that offsets remain O(1)

the biggest issue I see with storing stuff in this format is that you actually don't store the blocks that resulted in the previous blocks being finalized - that's.. ugly, when loading!

**arnetheduck** 00:03
>  finalized blocks in this format on disk 
y - it's pretty much ideal for this use case - compact, fast etc

**sproul** 00:05
> we lose append-only at that point which makes it more vulnerable to corruption, in general - it would also require moving the non-finalized portion around to compact it, so that offsets remain O(1)
Mmm, true. Perhaps it would make sense as two separate files (finalized + non-finalized)

**sproul** 00:07
I don't think we'd use this internally (I like to let the database do _some_ of the work of managing consistency 😅 ), but we may use the general idea of flattening out our finalized blocks so that they're contiguous on disk

**arnetheduck** 00:10
> flattening
this is pretty much what we intend to do - ie flatten the blocks out of the db into a finalized file - there are indeed some consistency concerns here - a starting point is to get it done as import/export because it would be really useful to have, even with weak subjectivity states

**arnetheduck** 07:49
since there's interest, I'll ship that doc over to the spec repo as a PR, so we can have a more constructive discussion


### 2020-11-30

**protolambda** 21:29
Busy with mainnet launch like everyone else, but found some time to prototype API bindings for Eth2 in Go, bazed the ZRNT types (stricter typing, more json compatible): https://github.com/protolambda/eth2api/
Lmk if anyone has feedback, it's just a prototype now. Covers full current standard spec, but untested. Will test + build stuff on it later this week.

**raulj** 21:30
Nice <@!203220829473996800> , maybe would be good to add to the README the prysmaticlabs/ethereumapis is not up to speed with eth2apis yet

**raulj** 21:30
unsure of the latest news on its stability

**jgm** 21:31
Sounds quite like https://github.com/attestantio/go-eth2-client

**protolambda** 21:32
ZRNT has a lot of custom, stricter, typing. Including things to make it work well with JSON, which is a pain with protobufs unfortunately.

**raulj** 21:32
hey <@!144468805697929216> , whats the latest on the eth2apis in terms of changes to the specification?

**raulj** 21:32
>  Including things to make it work well with JSON, which is a pain with protobufs unfortunately
is this because of handling hex strings in the grpc gateways?

**protolambda** 21:33
that, and integers, etc.

**protolambda** 21:33
My `eth2api` package types so much you almost can't have an input wrong

**raulj** 21:34
we are aiming to get everything up to speed soon after genesis once development goes back to normal, to comply with eth2apis

**jgm** 21:34
I think it's mainly stable now.  Suspect that the remaining PRs won't be incorporated in the near future purely because people have run out of time to implement them.  I certainly wouldn't expect any major changes

**raulj** 21:34
with the proper json support

**raulj** 21:34
> I certainly wouldn't expect any major changes
Noted! thats great news

**protolambda** 21:34
that said, my thing is experimental, don't use it for production just yet. Just sharing here for feedback 🙂

**raulj** 21:40
<@!144468805697929216> other quick question: is pagination still being decided?

**raulj** 21:40
regarding how pagination will work

**jgm** 21:43
It comes and goes, but there never seems to have been enough of a driver for anyone to spec it out.  The idea of all responses being an object is that there can be metadta next to the `data` key, that so if an implementation wanted to implement pagination the relevant keys could be placed in to the top-level response, _e.g._

```
{
  "data": [ ... ],
  "pagination": {
    "next_cursor": "abc123",
    ...
  }
}
```

**protolambda** 21:45
And how about a decision between cursors and page indices?

**raulj** 21:45
got it, so we can proceed with our current pagination approach using the object you outlined above

**raulj** 21:45
that would work for us

**jgm** 21:46
Like I say, it's never gone far enough for anyone to decide.  The general requirement for pagination comes when data can be ordered in some user-defined fashion, and the user only wants a subset of the data.  The API doesn't really have calls that fit that fashion, hence the lack of appetite for the effort of building it.

**raulj** 21:47
I see, thats been one of the most important aspects of the API for us

**raulj** 21:47
so we've been awaiting it eagerly, we might come up with a proposal by end of year

**raulj** 21:47
we were a little surprised when that wasnt part of the api since day 1

**jgm** 21:48
What's the purpose of it for you, out of curiousity?

**raulj** 21:49
it's been a highly requested feature that inspired us to create ethereumapis by block explorers, as it allowed them to integrate it easily and create the pages they needed. It led to beaconcha.in launching with ethereumapis when they first announced

**raulj** 21:49
it's also helpful for us internally, so we dont receive massive responses

**raulj** 21:49
it's used by our slasher as well

**jgm** 21:52
Wasn't it a big part of the problem with beaconcha.in falling behind during lack of finality in Medalla?  I seem to remember that prysm was taking 15-20 seconds to generate the state for the 70K validators, returning 250 of them, then doing it again another 279 times.

**raulj** 21:52
That was due to an incorrect implementation of ListBlocks, not particularly relevant

**raulj** 21:52
if paginated correctly, the response would have been quick

**jgm** 21:53
Although I understand the general idea, it does seem that the only downside of non-paginated is the large responses, but in a server-to-server environment a few hundred MB in one go isn't a lot different to a few hundred requests of 1MB

**raulj** 21:53
other imported endpoints were properly paginated

**raulj** 21:53
say someone comes to you and says: "hey I want all the blocks", pagination is somewhat expected in that scenario

**jgm** 21:53
Anyway, if it's something that you want to implement it isn't a problem to do so, like I say it's just never had a champion.

**jgm** 21:54
There is no API call to request all the blocks.

**raulj** 21:54
how would we go about that in the current API?

**protolambda** 21:55
add a method to fetch a range of blocks maybe? Currently it looks like requesting one at a time, and hoping the server properly re-uses the http connection

**jgm** 21:55
You could request blocks one at a time, I guess.

**raulj** 21:55
Ah ok, so onus is on the server to do that properly then

**raulj** 21:55
I see

**raulj** 21:56
Just curious, but seems like first instinct would be to have a /blocks endpoint that is paginated

**raulj** 21:56
Understand it's too late to change that, of course

**protolambda** 21:56
block sync is a bad example for pagination, I'd just like explicit range control over blocks, expressed in slots, not pages

**protolambda** 21:56
But definitely like pages for e.g. attestation pool iteration

**raulj** 21:56
Yep thats right

**protolambda** 21:58
Don't think it's too late to add things, if there is support for them, and we do versioning properly

**jgm** 21:58
There's always a v2, of course.

**raulj** 21:58
Thanks guys

**raulj** 21:58
we just want to support it asap

**protolambda** 21:59
Adding the API method for block range doesn't even really break anything. Just need implementers to support it

**jgm** 21:59
And something like pagination can be an option, where every request that returns an array can have 'pageNum' and 'pageSize' parameters (if using indexed pagination, for example).

**jgm** 21:59
That way it remains backwards-compatible and can be an optional extension for the servers that want to support it.

**protolambda** 22:00
asking for page consistency issues if you apply pagination by page number to any request

**jgm** 22:00
Sure, then have 'pageSize' and 'cursor' , then

**protolambda** 22:00
I'd prefer to limit it to endpoints where it is useful, and making it consistent (e.g. don't miss an attestation, or see one twice, during pool iteration)

**jgm** 22:01
And that's the other problem with attempting to paginate dynamic resources like attestation pools; they change.

**protolambda** 22:05
If the resource collection can be uniquely identified, numbered pages are great. Cursors might work otherwise, although I don't think implementers would like to get into collection snapshot complexity to keep cursors working

**protolambda** 22:07
blocks -> request by slot range
state validators/balances -> by index range and/or page range
peers -> no pagination (most recent PR, pagination was removed, filtering was deemed better iirc)
pool -> no pagination, event stream instead.

**protolambda** 22:08
Really depends on the endpoint what works best. Plugging in cursor based pagination just anywhere is not going to make things easier

**jgm** 22:23
Sure, doesn't *have* to have pagination, just the ability to make it an option.

Personally I have no interest in pagination; it does nothing for me except make my life more difficult.  I can happily pull information on 100K+ validators from pyrmont without paging, and I don't see it being particularly more difficult with 1MM.  If it is, then fair enough, but outside of resource constraints pagination is only interesting if there is a case where I only want a subset of the pages, and I don't have that.

**jgm** 22:23
I do worry about making beacon node developers' lives harder, though, which is where the idea of making it optional comes in.

**.paulharris** 22:26
pagination might be more handy if you're bandwidth limited, but im not sure the level of issue that is with this demographic

**jgm** 22:35
If you're bandwidth-limited you're probably in the wrong game 🙂

**fridgemagnet5882** 22:35
Hehe

**.paulharris** 22:37
yep you're not going to have a fun time if you're limited on bandwidth running this kind of thing 🙂


### 2020-12-01

**protolambda** 23:00
Update on my eth2api bindings: implemented some go test things to consume example requests/responses as test-vectors, mock a Go API client, and test the bindings.
Plan is now to put some python together to do lots of different requests to a mainnet node with v1 spec API. (which itself could be a test for server API, if you compare output with earlier outputs).
And then all those request/responses can be test-vectors for the API client.


### 2020-12-02

**protolambda** 01:11
Prototype here: https://github.com/protolambda/eth2-api-testgen
Idea is that you write tiny generator functions that yield some URL/inputs/status data, which then get organized and executed against a real eth2 beacon node.

**protolambda** 01:11
Client implementers could use it to hit every v1 API endpoint as test. With some more scripting, you could compare the outputs.

**protolambda** 01:11
And I'll use the outputs as test vectors for the API bindings I'm working on


### 2020-12-03

**protolambda** 02:35
Experimental test vectors for API bindings: https://github.com/protolambda/eth2-api-test-vectors


### 2020-12-09

**zahary.** 13:22
<@!203220829473996800>, is the server expected to return mainnet data to match the test vectors? I see some requests that won't have deterministic results. For example `GET /eth/v1/beacon/blocks/head`:

https://github.com/protolambda/eth2-api-test-vectors/blob/master/tests/beacon/blocks/get_block.json#L40-L50

**protolambda** 13:31
<@!553610810652622860> they are mostly to generate bindings for API clients. It doesn't really matter much which head. Mine were using mainnet. Afraid some vectors can't be consistent due to ever-changing things (peers, head, etc.)

**protolambda** 13:31
See readme of the project (edit: both vectors and the generator), I go through the differences in server/client testing

**zahary.** 13:46
I see. Doesn't the official API also publish a JSON Schema that can be used for the same purpose (i.e. to validate that the response conforms to the expected structure and data types)?

**protolambda** 14:24
Kind of, but all the mock responses are not real enough IMHO. Wanted different behaviors based on query inputs too.

**protolambda** 14:25
And think it's a good start to hit every API endpoint with different query params, and have at least some checks on the results (expected status code). That's already more than what the eth2-comply tool offers


### 2020-12-17

**leobago** 12:32
Hello, I just wanted to share a few metrics that we have gathered from the Eth2 Main net over the past few days, using the network crawler that we are developing

**leobago** 12:32
[attachment: PeersPerCountries.png]

**leobago** 12:33
[attachment: PeersPerClient.png]

**leobago** 12:34
the data was colected over the last weekend

**leobago** 12:35
ofcourse this is not the entire network, just a small snapshot of it, basically just the peers the crawler connected with during that test

**djrtwo** 13:27
I'm a bit surprised by the peer count per client. Basic dumps of local peerstores have generally shown a prysm dominance
How are you calcuating this? libp2p identify protocol?

**protolambda** 13:58
Prysm nodes being less than Lighthouse and Teku would be a big surprise. Something wrong with the data collection there.
Note that prysm notes for a long time were declining incoming connections too aggressively, due to strict peer limits instead of maintaining elasticity like other clients

**protolambda** 13:59
Compare discovery data (prysm has a different default port) with that chart, and it's the complete opposite

**leobago** 14:11
yeah, this is not the peerstore, it is only peers we managed to connect with

**leobago** 14:12
Prysm nodes indeed have more strict peer limit parameters

**leobago** 14:13
Also, overall Teku and Lighthouse are the clients that usually accept more connections

**leobago** 14:30
also we might have left some ports closed during the run, so yes, this is not representative of the network, we will keep updating the figures with longer runs

**djrtwo** 16:36
<@!363800010518822915> Do prysm nodes still have a hard cap on peers? Or is there some upward flexibility beyond the "target" number

**terencechain** 16:40
The default max peer count is set to 30. Prysm has a flag `--p2p-max-peers` to set custom peer count.  We have been recommending 75 to nodes in certain regions to have better connectivity to others

**djrtwo** 16:41
but is `--p2p-max-peers` still a strict max?

**djrtwo** 16:41
it's recommended that there be some elasticity above the number with downward pruning to the target

**djrtwo** 16:41
otherwise, the p2p network can become very rigid and it hard to connect to peers as a new node

**djrtwo** 16:41
(also makes this type of crawling not work well)

**djrtwo** 16:44
I think we touched on this in a public call a couple ago, but not sure if it made it's way to you

**terencechain** 16:47
Ah i see. I'm 99% sure it's a strict max (perspective from my running node). I'll confirm with the team and come back if not. I agree on logic to handle `elasticity above the number with downward pruning to the target` and prysm should have this. Timeline wise, I think this will be done in Jan as ppl are going to holidays

**terencechain** 16:47
we missed the call, thanks for the reminder on this!

**nishant0** 17:04
It hasnt been a strict max for a while, there is an allowance for inbound peers to connect with a node. There have been some issues with the latest libp2p update in the latest release so still investigating that


### 2020-12-21

**leobago** 17:50
Peers can set information about which client and version they use. IP addresses give us some estimation of the geographical distribution. The intention of this is not to make anybody less anonymous. Just study the healthiness of the network.


### 2021-01-01

**potuz** 22:34
That crawler managed to connect with a node in reunion island but not with my node in Rio 😢


### 2021-01-09

**ajsutton** 08:27
<@!144468805697929216> Should chaind only record canonical blocks or does it keep around every block it manages to grab? I see to have wound up with an orphaned block in the db.  Could just be a bug which isn't a big deal for me but if its meant to happen I'll need to make my query smarter as it skews the stats a little.

**jgm** 08:47
It tries to obtain all blocks, including orphaned, although many of them are discarded by beacon nodes.

I do want to add some sort of canonical flag to blocks, but in the meantime the obvious way to find canonical is "start with known finalized block, iterate up the blocks via `f_parent_root`, ignore anything else".  Some sort of recursive query would do the trick.

(If you aren't interested at all in non-canonical blocks you could delete the ones you find from `t_blocks`; doing so should remove all of the data from the linked tables)

**ajsutton** 08:50
hmm, I think my query is already a few orders of magnitude too slow so might just have to wait until a canonical flag appears and put up with the occasional inaccuracy in the mean time.

**ajsutton** 08:50
Though I'm hoping I can get the same result from metrics now that I've worked out the details of what I actually need.

**jgm** 08:59
If you have specific queries you need to run that aren't going quick please throw them over, I can take a look and see if I can speed them up by throwing indices at them or whatever (or update the DB with additional fields)

**ajsutton** 09:02
It's about a page long. I'm basically calculating the attestation rewards for validators in sql.  I think its generally hitting indices well but winds up being expensive to a) decode the attestation bits and find the actual validator indices and b) determine if the target and head roots are correct (joining to the block table which is where the inaccuracy is coming in if the root points to an orphaned block).

**ajsutton** 09:03
It's probably not the type of query you need to run often though so giving it a heap of time to churn through a week of data at a time and produce a report isn't the end of the  world.

**jgm** 09:03
Ah yes.  Calculating the indices is probably quite painful, at the least.  Will see if I can add them in to the DB, as that's generally useful.

**jgm** 09:04
Quick(ish) query to fetch the chain of canonical blocks given a known head:
```
WITH RECURSIVE f_canonical_blocks AS (
   SELECT f_slot, f_root, f_parent_root
   FROM t_blocks
   WHERE f_root = '\x3df28c5831b9362596480cc0c6900c85680eefbe1dd39f0fe474a564dc1a4ed5'
   
   UNION
     SELECT b.f_slot, b.f_root, b.f_parent_root
     FROM t_blocks b
     INNER JOIN f_canonical_blocks cb ON cb.f_parent_root = b.f_root
)
SELECT f_slot, f_root
FROM f_canonical_blocks
ORDER BY f_slot;
```

(At least, I think it is.  Threw it together quickly so have may mucked something up)

**jgm** 09:05
(I'd definitely go the route of deleting non-canonical blocks rather than attempting to filter them each time, if you don't care about them)

**ajsutton** 09:05
Cool, thanks.  I'm tempted to add a few triggers to the database to create some denormalised data like that until I get around to learning Go properly so I can add it to chaind. 🙂

**ajsutton** 09:05
Yeah I could safely delete them I think.


### 2021-01-28

**leobago** 13:26
[attachment: PeersPerClient.png]

**leobago** 13:27
vision of the network with the updated version of the crawler

**leobago** 15:41
[attachment: peerspercountries.png]

**leobago** 15:41
There are many more countries but we just plot those with over 10 peers

**jgm** 15:58
<@!478543974156730369> is the crawler open source?

**leobago** 16:12
Yup, it is open source

**leobago** 16:12
https://github.com/Cortze/rumor/tree/gossip-metrics

**leobago** 16:13
This would be the part that gathers the data

**leobago** 16:15
https://github.com/leobago/BSC-ETH2/tree/master/armiarma

**leobago** 16:16
Here you can find the data analyzer


### 2021-01-29

**evanvanness** 18:55
Are the 3% unknown just running some setting to not identify themselves?


### 2021-02-02

**leobago** 09:07
yes, that is most likely the case, it could also be some other tools similar to this one


### 2021-02-08

**jgm** 18:27
I am pleased to announce that version 0.2.0 of `chaind` has been released.  This is a feature release, focused on bringing in additional information from blocks and adding a new module, the finalizer, that updates block and attestation information once finality is achieved.

Changes in this release:
  - automatically create initial tables if the database does not contain them
  - add f_canonical, f_target_correct and f_head_correct to t_attestations; NULL if not yet sure
  - add f_canonical to t_blocks to state if a block is canonical (true), non-canonical (false) or not yet sure (NULL)
  - add provider functions to fetch aggregate validator balances
  - add f_aggregation_indices to t_attestations to provide explicit indices for attestations
  - add t_eth1_deposits table to hold data about deposits on the Ethereum 1 chain (N.B. not currently populated)
  - add f_block_1_root and f_block_2_root to t_proposer_slashings table
  - make log level configuration hierarchical; if a log level is not present it will use the next one up the hierarchy
  - add t_chain_spec table, holding the chain specification
  - add t_genesis table, holding the chain genesis information
  - add t_deposits table, holding Ethereum 1 deposits recognized on the beacon chain and provided in the beacon block
  - t_validators table no longer uses '-1' as an indicator for the Ethereum spec value `FAR_FUTURE_EPOCH`, instead it uses NULL
  - add upgrader to update the database schema when changes are made

`chaind` can be obtained from https://github.com/wealdtech/chaind/releases


### 2021-02-16

**arnetheduck** 14:36
quickly threw together a little desktop eth2 block / RPC explorer - https://github.com/status-im/nimbus-eth2/pull/2304 - it's likely not going to be an "official" nimbus tool any time soon, more like a fun weekend toy - nonetheless, it's useful for looking at block data, if nothing else


### 2021-03-02

**butta** 10:45
Hi everyone,

I think i have messaged all eth2 client teams in the past few weeks about adding a feature that would send System related data to a specific endpoint. The idea was to provide an endpoint so that users can track their staking devices remotely on the beaconcha.in app.

There are certainly some privacy concerns doing this. One possibility would be to only send data client devs feel is "Ok" to send, and/or to provide pre configured flags such as `--beaconcha.in/../privacy=low`

Using third parties services usually comes with trade-offs (trust). Both applications (explorer and mobile app) are open source and anyone is able to spin up their own monitoring system

<https://docs.google.com/document/d/1qPWAVRjPCENlyAjUBwGkHMvz9qLdd_6u9DPZcNxDBpc/edit>

cc <@!668862899569295360> , <@!340345049063882753> , <@!361447803194441738> , <@!399309815517544451> , <@!291925846556540928>

**butta** 10:45
<@!203220829473996800>

**butta** 10:47
Would love to hear your opinion 🙂

**butta** 11:22
My main argument is that we need to make solo staking more attractive. Exchanges currently "own" >40% of the network (Coinbase still pending). Arguably the data itself is less worrying than users staking through exchanges.

**arnetheduck** 12:14
I've noted some of this in the doc and some of it in conversation, but I'd be curious to hear more arguments around these two points:
* centralising certain sensitive information like validator counts seems like a risk - specially when tied to IP address of the node as well as identities online (even when not exposed publically)
* putting push support for sending data to a specific web site in _all clients out there_ seems like a risk, even when disabled by default - a standalone scraper like eth2stats seems like a more distributed solution where clients are not exposed to additional surface area for attacks beyond what they're already exposing through rpc / metrics - the counter-argument here is ease of use, as eth2stats requires an additional binary to run

**benjaminion** 13:45
I share <@!449019668296892420>'s concerns to an exent. I think we are ok to add this functionality in Teku if users woud value it. But I think we would leave the endpoint unspecified: users could choose to push the data to beaconcha.in by specifying the URL for that, or elsewhere if they preferred some other aggregator (like eth2stats or their own thing perhaps). It would be off by default.

**zahary.** 13:53
This may be move valuable and free of controversy if it acts as a locally running agent that collects data from the RPC end-point and submits it to beaconcha.in. This way, it will support all present and future clients and it wouldn't require the client teams to spend resources implementing the feature and to explain the security/convenience trade offs to the users.

**butta** 14:42
this feature is not meant to be beaconcha.in specific feature though. Which a seperate agent would be


### 2021-03-05

**arnetheduck** 17:08
https://github.com/status-im/nimbus-eth2/blob/0bae91b79565364c10e8267fadc7dd8cc1517296/docs/e2store.md#era-files - some notes about an import/export format for blocks and states - for example, it's fairly nifty to have files like these around when dealing with weak subjectivity sync - they could also be circulated with out-of-band techniques and used for multi-block test cases - some stats in the PR: https://github.com/status-im/nimbus-eth2/pull/2382 - planning to post to eth2 repo at some point (per earlier discussions) but early comments welcome!

**arnetheduck** 17:11
tldr; an era file contains 8192 blocks and one state, for a total of around 60-70mb, 10 of which is the state itself (snappy-compressed) - 8192 matches the number of block roots in that state, meaning the blocks can be verified and trust needs only to be established for the state

**arnetheduck** 17:12
sadly, the historical roots in states mix both state and block roots in the same top-level hash - if they were separate, it would be easier to blocks from distant past using historical roots from a recent state

**arnetheduck** 17:15
the grand total so far that we've generated for mainnet is about 3gb of blocks and 500:ish mb of states, when storing one state per 8192 blocks (snappy-compressed)

**djrtwo** 18:09
oh nice. this might serve as a good EIP/erc


### 2021-03-08

**paulhauner** 06:47
This is also my opinion, it'll be opt-in and won't prefer/suggest any endpoint. We'll mention in the help-text that it can lead to exposure of IP address, etc.

**paulhauner** 07:03
The issue with eth2stats or a locally running agent is that it's some other piece of software that runs (probably) on your validator machine. If we don't make assumptions about the authenticity of its code/binary/docker-image then our attack surface is opened greatly by it.

Personally, I don't run eth2stats at all because it's crashed my servers more times than I'd like to count during the early stages of eth2. I totally respect it and those who work on it, it's just that it's failed too many times to be considered "worth it" for me.

The advantage of a push-based approach is that there's no extra code to trust and the client has full control over the process. If the remote server takes too long to respond, we simply stop sending things to it. If it turns out that people are getting hurt by the feature then we can disable it in a release.

**protolambda** 11:51
Eth2stats was fun, but legacy more than a year already. It made more sense with testnets. Privacy, stability and attack surface are all valid concerns. No mainnet instance of the site for this reason. If there's some opt-in service in the client that can do a similar thing, in a secure and stable way, that's better. I'm still worried about privacy and additional client complexity, but we can't have everything.


### 2021-03-09

**arnetheduck** 07:36
agree that setting the endpoint to an explicit url provides some balance as it now becomes obvious where the data is going, instead of being hidden in the client code - this is certainly an improvement - it also decreases the probability of successful exploits of the kind where by accident, people run clients that contact a hard-coded web site after for example a dns hijack (say in countries with aggressive firewalls or even a registry lapse caused by human error)


### 2021-03-25

**sproul** 01:29
Posting here for lack of a better channel: are any other implementers finding the `slot=2**64 - 1` tests in the spec tests slightly annoying in the context of Altair?

In Lighthouse we do slot-based decoding of blocks and states that looks like something like this:

```python
if decoded_slot < altair_slot:
    # decode as phase0 block
else:
    # decode as altair block
```

For the tests we can set `altair_slot=0` when we want to always decode types as Altair, but if we try the opposite, i.e. `altair_slot=INT_MAX`, then blocks with `slot=INT_MAX` will attempt to decode as Altair even though we want them to decode as Phase0. I can kind of hack around this, but I've reached a point where I'm considering changing things _just to be compatible with the tests_, which seems suboptimal.

<@!340345049063882753> I know Teku is doing something similar in decoding, did you run into this issue?

**ajsutton** 01:39
I haven't run into that yet but I think that's because I'm cheating. Teku doesn't hard code the idea of having phase 0 then Altair, it's perfectly happy to have a config where Altair is the only version of the spec.  So when we run the Altair tests altair_slot is effectively always 0 and there is no phase 0 support at all (and for phase 0 specs Altair just doesn't exist).

I've also only got as far as the ssz_static tests for Altair but I think that's what you're referring to?

**sproul** 02:40
Ah ok interesting. I think I can do a reasonably lightweight hack to make it work.

(and yeah, this is for the ssz_static tests)

**ajsutton** 04:41
<@602753420033785856> if you get to the Altair fork choice tests I’d be interested to know if they work for you. I don’t seem to be able to parse the initial block even though Altair block ssz_static tests are passing. Could be a simple misconfiguration for the test runner or something but I haven’t had a chance to dig into it really well (and strange parsing failures are not exactly easy to work out with SSZ)


### 2021-03-29

**kerhott** 02:31
Is this the right place to talk about `eth2.0-deposit-cli`? I wanted to sync about a PR

**protolambda** 10:16
<@598717165163642891> sure, what is your question?

**butta** 11:41
[attachment: firefox_2021-03-29_13-33-43.png]

**butta** 11:41
added more metrics to the pool section, this should give us more transparency

**butta** 11:42
added (not pushed to public yet)
*slashed validator amount
*market share

left: income per deposited ETH

**potuz** 11:48
In the state column the numbers are respectively active, slashed and total after the "/"?

**potuz** 11:48
Does total include pending validators?

**butta** 11:52
yes

**butta** 11:52
no it does not

**potuz** 12:04
So why they don't add up like in Stkr?

**potuz** 12:04
So offline validators are not included in "active"?

**butta** 12:06
yep, <https://beaconcha.in/pools>

**butta** 12:06
click on the "state"

**butta** 12:06
it will show you all inactive

**butta** 12:07
did it this way so we can figure out which pools have issues in case the participation rate drops

**butta** 12:27
will change to `active/total slashed`

**butta** 13:18
<@!755590043632140352>  pending is included now

**butta** 13:52
https://i.imgur.com/D5GwDKC.png

**butta** 13:52
added income per deposited eth (I/D ETH)

**butta** 13:52
the difference is real
kraken at 0.017 income per deposited ETH
while stakefish is twice as much

**butta** 13:53
<@!755590043632140352>  i think your like numbers ^ 😄

**potuz** 13:59
Ah wait this is accumulated? This may confuse users

**potuz** 13:59
If it is

**butta** 13:59
> take all eth deposited and the income of the pool, then divide the total income by total deposit to revel profit per one eth

**potuz** 14:00
Cause Kraken may have deposited a lot of validators not long ago, you may want to normalize by number of epochs active

**potuz** 14:00
Otherwise this is very misleading

**butta** 14:00
that is true!

**protolambda** 14:00
IMHO divide by deposit is a very bad metric, because it has a bias towards older validators, even if they perform worse

**protolambda** 14:01
Nice stats page otherwise though, great work

**butta** 14:02
will see if we can add this

**butta** 14:02
was about to push it

**butta** 14:03
😅

**butta** 14:13
https://i.imgur.com/J2wjiYo.png

**butta** 14:13
looks like this if a pool has many inactive validators

**potuz** 14:33
<@!97774605351010304> another thing you could add to that page that would be useful is the average or total validator stats, considered as a pool. This would give a proxy to solo staker vs pool performance

**butta** 14:34
I am trying to find metrics that indicate that solo stakers peform better than large staking pools so we can default sort the table by that. 
Could you give me more details?

**potuz** 14:40
I wouldn't be sure that solo stakers perform better than pools. Anyway, what I meant about a Total row would be in the same order as your columns there:

**potuz** 14:43
Total   -- All --- N/A --- 100%  --- Total Eth deposited in the contract --- total eth rewarded so far --- income divided by number of attestations (supposing you already implemented this for pools instead of dividing by ether) ---- total active validators ---- total slashed validators / total validators --- Avg att. Eff. -- Streak (this last one is likely to be 0 constantly)

**butta** 15:05
i see..

**butta** 15:05
kk

**kerhott** 16:44
<@!203220829473996800> I opened a few PRs some weeks ago:
https://github.com/ethereum/eth2.0-deposit-cli/pull/184
https://github.com/ethereum/eth2.0-deposit-cli/pull/183

Wanted to check if there's anything I can do to get some traction there

**cf0009** 17:09
I was actually looking for this! Thanks


### 2021-03-30

**hsiaowei** 04:16
Hi! Sorry about the delay! reviewing your PRs now 👀

**kerhott** 05:18
Thanks for reviewing, hwwhww!


### 2021-03-31

**butta** 15:30
redisigned it this way. Excluding pending/exited validators. Only active ones are considered. 

Do you think block proposals should be excluded from this calculation? larger pools will obviously propose more blocks
[attachment: unknown.png]

**butta** 15:30
cc <@!755590043632140352>

**protolambda** 15:39
>  Only active ones are considered. 
Active the whole period, at the start, or active at the end of the period? If at the end, onboarding new validators will affect the performance negatively

**butta** 16:24
only active once will be considered for a time period, once that time period is over, and deposits have occured, then those will be included in the next calculation

**butta** 16:25
the results are always behind by ~2*timeframe

**butta** 16:26
> Active the whole period
whole, yes

**butta** 16:26
the set of validators that are considered is same for the whole period

**potuz** 16:46
Oops, replied on dm Butta

**butta** 16:49
😄


### 2021-04-01

**butta** 10:42
[attachment: firefox_2021-04-01_12-37-32.png]

**butta** 10:42
<@!755590043632140352>

**butta** 10:43
looks very different now 🙂

**butta** 10:44
* adding line chart to track historical performance
* "TOTAL" row (will not be able to include att. eff and streak though (query will blow up))

**potuz** 10:48
I am shocked by  some of those numbers, there's whale-15 that has 209 validators that haven't missed a single attestation in 83 days, I find that highly unlikely,

**potuz** 10:50
As for the total row: I trully don't really care about att. eff.  and also streak I find kind of irrelevant. The one indicator that ultimately matters is rewards/#attestations.  Having a total row including this will be already good enough to compare solo stakers with pools

**butta** 10:51
> I am shocked by  some of those numbers, 
Let's wait for other people to run the numbers as well. we are not the source of truth 😛

**butta** 10:51
there can be mistakes

**potuz** 10:53
The very first validator from that eth1 address is this one https://beaconcha.in/validator/0x943e3936ed17ba93677e50d1e4f886297c2287db77aa3cba3bc830ec73db8c63c7eb1b3bebff12602d7d54ecc33a903c that has a streak of 12K < 18K, so that row I assume is wrong

**butta** 10:54
but 2 block proposals

**butta** 10:54
<:PeepoDetective:585621159027015680>

**butta** 10:55
let me check

**potuz** 10:55
I grabbed a couple of random validators from that address and they have smaller streaks

**butta** 10:56
oh i thought you were referring to the I/D

**butta** 10:56
sec

**butta** 11:01
found the issue , thanks <@!755590043632140352>

**butta** 11:01
it took the average of all, which obviously drags the number down if there are new validators.

**butta** 11:01
we will apply the same logic for the streak as for the income

**butta** 11:01
(take a time period)


### 2021-04-06

**ajsutton** 21:33
<@!203220829473996800> Has zcli been updated for Altair yet? And does it have any ability to do the snappy decoding so it can work with the reference tests? Or alternatively are there better tools I should be using?
Specifically I think the altair anchor blocks for the fork choice tests are invalid (teku can't parse them but is passing all the Altair ssz static tests) but I'm not sure why.  `zcli pretty block` is my usual way of checking validity and then giving me a starting point to dig into things.

**protolambda** 22:08
No, did not update ZCLI yet. There's a PR open with a big refactor, mostly done, but left with a bit of sync-committee management (it gets inserted into state before I rotate data in cache, new optimization challenges...). Maybe later this week I'll try updating, I can see how the making the ssz_snappy format more readable would help. That's strange the fork choice test data isn't decoding, I'll take a quick look.


### 2021-04-07

**butta** 13:40
http://shardcha.in

**butta** 13:40
<a:eyees:394401244111831042>

**potuz** 14:14
Doesn't have an https version


### 2021-05-12

**arnetheduck** 08:44
<@!97774605351010304> is is an intended feature that deposits are counted as income? https://prater.beaconcha.in/validator/210308#incomeChart - 2 deposits = 64eth income which looks .. odd

**butta** 08:47
not intended to happen, looking <:PeepoDetective:585621159027015680>

**arnetheduck** 08:48
lol, you never know, I mean maybe it's a thing to pay 32eth to be first on beaconchain for a week, almost like an nft 😉

**butta** 08:50
seems to affect some validators around index `210304`

**butta** 08:50
did goerli have issues around those blocks?

**butta** 08:51
lol, it just fixed itself <@!449019668296892420>

**ppf.** 08:52
but it was definitely wrong for a short time

**ppf.** 08:52
i was reexporting some wrong epochs, but i guess it was unrelated

**butta** 08:57
this one still wrong though

**butta** 08:57
weird

**arnetheduck** 08:57
well, they can plausibly have that balance

**butta** 08:58
rank was 1, which corrected itself to 210159

**butta** 08:58
income chart is wrong

**arnetheduck** 08:58
maybe blockchains' aren't as immutable as we thought

**butta** 08:59
beaconcha.in, the source of truth <:pray:836624926164516875>

**ppf.** 11:34
thanks! fixed


### 2021-05-13

**ifdussaut** 12:30
Hi, I think https://prater.beaconcha.in/ has not been updating for several hours. It says that there are no validators and that the last epoch is 11352. Querying my beacon client I see that the chainhead is in epoch 11460 and the finalized epoch in 11458. Anybody else is seeing this?

**jgm** 12:36
Yeah looks like it's not updating <@!97774605351010304> ^^

**butta** 12:47
kk

**butta** 15:05
explorer catching up now

**butta** 15:05
can take a while 😅

**megamanx666** 19:08
is the mainnet explorer also catching up?  i have a node running on mainnet that says it is currently synced to epoch 39663 but beaconcha.in says it is at epoch 36741


### 2021-05-14

**butta** 07:57
just saw your message, i am not seeing this issue ? :/

**butta** 07:57
cross checked on beaconscan and both are at the same height

**megamanx666** 14:18
Yup, user error on my end.  Thanks for checking though <@97774605351010304>


### 2021-05-16

**arnetheduck** 08:22
hey <@!97774605351010304> , looks like there's a small bug in the history: https://beaconcha.in/block/1027792 - this block was orphaned, next block has the same parent (https://beaconcha.in/block/1027793)


### 2021-05-17

**potuz** 00:18
How did you find that one!

**protolambda** 09:08
This bug happened to the explorer on Nocturne as well

**potuz** 11:11
But in nocturne it was because prysm accepted an invalid block, here this block is valid, just ignored by the next proposer

**potuz** 11:12
What amazes me is the age of the block that <@449019668296892420> was looking at

**arnetheduck** 11:13
~~I execute the blocks one by one using pen and paper, and compare with beaconcha.in 🙂~~

actually, there are nodes on mainnet that for some reason serve the orphan block - this is wrong of course, unless the node stopped there and hasn't finalized anything else

**potuz** 11:41
Oh you mean are still serving that block? That is weird indeed

**ppf.** 14:22
so I think that we need to look further back (not just 10 blocks) when updating the canonical-status

**ppf.** 14:23
we are using the canonical-field of prysms alpha1-block-endpoint

**ppf.** 14:23
and only update it looking at the last 10 blocks

**ppf.** 14:23
i guess we need to check the last 32 blocks

**ppf.** 14:24
or run an extra service which constantly checks for orphaned blocks in the database

**arnetheduck** 15:17
technically, any block can become orphaned  that has not yet been finalized

**ppf.** 15:18
so here is something i just found:
```
$ curl -s "prysm-mainnet-1:3500/eth/v1alpha1/beacon/blocks?slot=1202976" | jq '.blockContainers[0].canonical'
true
```

**ppf.** 15:18
prysm says this is a canon block, it is not

**arnetheduck** 15:18
yeah, weird for sure - the only way I can think of that happening is if they somehow got stuck on that block and can't sync further - I saw it in the logs of a node I was syncing and it looked wrong

**ppf.** 15:18
it looks like prysm only says that the blocks are not canon after some time

**ppf.** 15:19
(we do not look back for more than 10 epochs, and only more than 1 epoch if finalization-issues)

**arnetheduck** 15:19
well, if prysm still thinks it's canonical, that might affect what it sends as well.. maybe <@!363800010518822915> has any ideas?

**ppf.** 15:20
i have a list of wrongly marked blocks here: https://gist.github.com/guybrush/fa0124420caada884492bedcfa695e55

**ppf.** 15:27
the pyrsm-api reports that these blocks are canon back to 1131967 (this is the first block that is correctly marked as not canon)


### 2021-05-18

**elbeem4277** 13:00
<@97774605351010304> I'm not sure if it has been mentioned before, but it seems that this chart is wrong when zoomed out: https://beaconcha.in/charts/staked_ether The problem seems to be that highcharts takes the sum of each day's values instead of picking one value in each bucket. Compare the values when zoomed in to e.g. one month, and when zoomed out to YTD.

**elbeem4277** 13:03
The same bug manifests on the charts "Validators" and "Validator balance" as well.

**ppf.** 13:38
hm I can not reproduce the described behavior

**ppf.** 13:39
can you maybe post a screenshot which shows what you mean? maybe I do not understand

**elbeem4277** 13:49
Here:
[attachment: Screenshot_20210518-154907_Samsung_Internet.jpg]

**elbeem4277** 13:51
BTW, it only happens when the window is narrow enough, such as on mobile. Try making the window narrower.

**ppf.** 13:54
ah! right I see it now


### 2021-06-09

**butta** 07:55
you can now connect your Lighthouse node & Prysm (alpha) with your beaconcha.in app and monitor your staking device performance
https://kb.beaconcha.in/beaconcha.in-explorer/mobile-app-less-than-greater-than-beacon-node

**butta** 07:55
Let me know if you run into any issues 🙏

**chfast** 21:12
Not sure this is right place to ask this, but is there a way to get _input data_ for a transaction to the deposit contract using eth2.0-deposit-cli?


### 2021-06-10

**potuz** 00:00
I don't know if the cli gives you the raw data, but you can concatenate the entries in the `deposit_data.json` as 
`0x` + 
```
method_id[4]  : 22895118
 pubkey_ptr[32]: 0000000000000000000000000000000000000000000000000000000000000080
 withdr_ptr[32]: 00000000000000000000000000000000000000000000000000000000000000e0
 sign_ptr[32]  : 0000000000000000000000000000000000000000000000000000000000000120
 data_root[32] : 32 bytes of the data_root field
 pubkey_0[32]  : 0000000000000000000000000000000000000000000000000000000000000030
 pubkey[48]    : 48 bytes of the public_key field
 pubkey_1[16]  : 00000000000000000000000000000000
 withd_pad0[32]: 0000000000000000000000000000000000000000000000000000000000000020
 with_cred[32] : 32 bytes of the withdrawal_credentials field
 sig_pad0[32]  : 0000000000000000000000000000000000000000000000000000000000000060
 sig[96]       : 96 bytes of the signature. 
```

**potuz** 00:00
or you can use `ethdo`  that surely gives you the data string


### 2021-08-01

**mmdc** 03:19
Hi, is it possible to view what was the eth1_withdrawal_address from beaconcha.in website?

**butta** 09:16
<https://beaconcha.in/validator/107239#deposits>
[attachment: unknown.png]

**butta** 09:17
https://github.com/gobitfly/eth2-client-metrics-exporter

**butta** 09:17
Metrics exporter for Nimbus + Prysm, docker images to come
Intended use case was the beaconcha.in mobile app, but feel free to use it for something elese

**potuz** 21:30
Notice that the withdrawal credentials is not the withdrawal address but its hash

**pietjepuk** 21:35
Huh? https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/validator.md#eth1_address_withdrawal_prefix

**jgm** 21:35
If it's an eth1 withdrawal address it contains the address itself.

**potuz** 21:35
yeah right...

**potuz** 21:36
I should say: high chances that it's a hash instead of an address 🙂

**potuz** 21:37
ohh I misread the question, I didn't see specifically asked for eth1 addresses

**mmdc** 21:54
yes, I also researched it a bit. if it starts with `0x01...` it is an eth address. otherwise, it is bls withdrawal prefix. they are hashed so it is not possible to tell the original address.


### 2021-09-07

**potuz** 23:43
<@147269256042643456> i wander why watchtheburn shows a different issuance than etherscan.io. for example in this block <https://etherscan.io/block/13181559> that according to etherscan was rewarded 2.44ETH net, it appears as 2.69 on watchtheburn


### 2021-09-08

**mohamed.mansour** 00:06
Let me check on this, /cc <@!860004003902259231>

**stevencook** 00:16
hmm so far baack

**mohamed.mansour** 00:16
<@!755590043632140352> WTB says Block Reward was 3.8125, Tips 0.381 and Burned 1.1206, which seems correct

**stevencook** 00:17
yeah i'm wondering how you got 2.69? net issuance?

**mohamed.mansour** 00:17
h,,,

**mohamed.mansour** 00:18
<@860004003902259231> it seems we have a different uncle calculation

**mohamed.mansour** 00:18
etherscan says their uncle is 1.5, we say it is 1.8125

**stevencook** 00:18
i include inclusion rewards as part of total rewards

**stevencook** 00:19
```
2+1.75+0.0625
= 3.8125
```

**potuz** 00:19
Yeah it's the net issuance that they are reporting differently

**mohamed.mansour** 00:20
The inclusion rewards match, it is that 1.75 doesn't match

**mohamed.mansour** 00:20
Maybe we have to reprocess that block?

**potuz** 00:20
2.69 vs 2.44

**mohamed.mansour** 00:20
Maybe it was one of those blocks that Geth sends multtiple blocks?

**stevencook** 00:21
if there was a reorg / new block, we send update to client, but it may not update table

**stevencook** 00:22
we do not include tips in Rewards

**potuz** 00:22
Also in that particular block, tips being 10% up to 3 digits is just a coincidence?  Haven't even looked at the block, but found the numbers funny

**stevencook** 00:22
Rewards are block Rewards, and Tips are tips from users

**stevencook** 00:24
tips being 3 digits likely just how the formatter in the web client treats the data

**stevencook** 00:24
should probably be fixed to not round

**stevencook** 00:24
```
number    timestamp   base_fee      burned             gas_target  gas_used  priority_fee  rewards             tips               transactions  type2_transactions
--------  ----------  ------------  -----------------  ----------  --------  ------------  ------------------  -----------------  ------------  ------------------
13181559  1631057090  0x152a5f070c  0xf8d06a8d9b9c42c  0xe4e1c0    0xbc1719  0x63d0bfe80   0x34e8b88cee2d4000  0x549b8b3a5160ebc  0xc9          0x0
```

**potuz** 00:24
Fine but still

**potuz** 00:25
The fact that they are 10% is what I found funny

**stevencook** 00:25
ohh 10% of rewards

**stevencook** 00:25
that's just coincidence

**stevencook** 00:25
🙂

**stevencook** 00:26
you can see the actual data being presented if you open chrome dev tools and see the messages coming in from subscription (it's all in hex (big int) string)

**stevencook** 00:27
the lag is generally ~100msec after geth receives block

**mohamed.mansour** 00:52
<@!755590043632140352>  does it make sense now?  any way we can make it less complicated?

Calculation `#13181559`:
-WTB  Block Reward = Static Block Reward `2` + Uncle Reward `1.8125`
- Etherscan removes the uncle inclusion rewards from the uncle rewards
- Etherscan Block REwards is in terms of the miner, WTB rewards is in terms of that block.

**potuz** 00:57
Oh thanks!, I think WTB's number is the actual number I was after, and it's the right number to show as net issuance for a block. Thanks for looking into this.

**mohamed.mansour** 00:58
Steve is the champ here, he is my goto for all the calculations 😄 and wrote most of the geth-proxy 🙂

**mohamed.mansour** 07:44
<@!755590043632140352> updated the site now, with new features and we added more tooltips to explain the calculations.


### 2021-09-10

**treyzania** 06:12
offtopic but: it's amusing to me this block number ends in 1559

**treyzania** 06:12
given the topic of discussion

**stevencook** 16:03
how did i miss that, very funny 🙂


### 2021-09-11

**potuz** 01:46
<@!860004003902259231> <@!147269256042643456> I'm sorry but still don't understand:
[attachment: fo2.jpg]

**potuz** 01:46
why aren't tips considered for the net issuance again?

**potuz** 01:46
just because are tips from users?

**potuz** 01:47
ahh nvm... this was already included in Steven's comment. I guess this is fine, just that in blocks like these in skews the measurements a lot

**stevencook** 04:10
yeah tips have nothing to do with net issuance

**stevencook** 04:12
tips simply change hands whereas net issuance is difference between new eth and burned eth

**potuz** 09:37
<@97774605351010304> what's "voting validators" and "votes" in the block view? I wonder how the latter can be larger than the former as in this block? <https://beaconcha.in/block/2043652>

**butta** 09:39
voting validators = amount of unique validators

**butta** 09:39
votes = amount of votes, some validators appear twice - <https://beaconcha.in/block/1#votes> (validator #251)

**potuz** 09:50
Oh thanks!


### 2021-10-12

**slimjamesc** 14:09
Anyone know if there was a tool for claiming ICO ETH using a private Bitcoin donation key?  I lost the ETH claim receipt..  There must be some way of verifying those claim receipts so I imagine there may be something like this.  Or if you know anyone that could help.  I donated a bitcoin back in the day..  Thank you..

**slimjamesc** 14:09
Or .. wrong channel?

**pietjepuk** 15:44
From looking at [0] and [1] , you really seem to need to have access to the seed to generate that receipt. Your private Bitcoin key doesn't come into play, as it was just a regular transaction (to an address associated with the random seed). 

[0] https://www.reddit.com/r/ethereum/comments/2bilqg/note_there_is_a_paranoid_highsecurity_way_to/ [1] https://github.com/ethereum/pyethsaletool/blob/master/pyethsaletool.py#L124-L135 and


### 2021-12-15

**dapplion** 11:49
<@!97774605351010304> Monitoring some deposits today the estimate of beaconcha.in was waay of. If you track the current queue churn you can give the user the exact epoch of activation once eth1_data is voted.

**dapplion** 11:50
If you point me to the current implementation I can help improve it to get more precision

**dapplion** 11:51
The estimate will be even better that etherscan's one which is better but still naive


### 2021-12-16

**butta** 12:19
https://github.com/gobitfly/eth2-beaconchain-explorer/blob/master/templates/validator/overview.html#L99
https://github.com/gobitfly/eth2-beaconchain-explorer/blob/master/handlers/validator.go#L68

**butta** 12:19
does this help?


### 2022-01-13

**prestonvanloon** 22:56
Does anyone have any tool to do ssz stuff? I want to get a hash tree root value of a given beacon state to rule out a potential bug

**scottypoi** 23:06
there is a simple serialize browser tool at www.simpleserialize.com

**prestonvanloon** 23:10
thanks! that was freezing when trying a beacon state (2.7mb). I forgot about proto's zcli and that is working for me. Thanks!


### 2022-01-18

**arnetheduck** 20:04
we've got a bunch of them here as well: https://github.com/status-im/nimbus-eth2/blob/stable/ncli/ncli.nim


### 2022-01-27

**01ahmad** 20:12
heya all 👋

**01ahmad** 20:13
not sure what the right channel is for this so pardon me and plz feel free to redirect

**01ahmad** 20:13
so quick question re: `lodestar` client configuration files

**01ahmad** 20:13
it looks like the `--rcConfig` flag points to a (*yaml or json*) file which should contain cli options minus the preceding `--` as config options, which makes sense

**01ahmad** 20:14
tho not quite sure what the `beacon --configFile` flag should point to

**01ahmad** 20:14
seems as tho the client doesn't process global or beacon specific options

**01ahmad** 20:14
(a bit more detail @ https://discord.com/channels/593655374469660673/743858262864167062/935668034092290078 if interested)

**g11tech** 20:15
yes, options in format of key: value pair

**01ahmad** 20:16
hmm <@!792822129019584562> not sure I understand

**g11tech** 20:17
any cli argument is key (without --), value is what you would provide as arg value

**01ahmad** 20:17
right, makes sense for the rcConfig

**01ahmad** 20:17
but missing what goes in the `beacon --configFile`

**g11tech** 20:18
you don't need --configFile

**01ahmad** 20:18
so it has no purpose?

**g11tech** 20:19
although you can provide json nested input args in it

**01ahmad** 20:19
i mean, i'm working on some infra to support automation w/r/t operating a lodestar client

**01ahmad** 20:19
oh ok

**g11tech** 20:19
sort of deprecated is the better word

**01ahmad** 20:20
ah ok .. and replaced by rcConfig?

**g11tech** 20:21
but essentially you can do chain: {blah1,blah2} to provide chain.blah1 chain.blah2 args

**g11tech** 20:22
yes, rcConfig is better as there is no confusion for how args are being mapped in a nested structure in --configFile (and some args are not mapped, so even more confusion for a user)

**g11tech** 20:22
--rcConfig is a cleaner interface

**g11tech** 20:23
rcConfig example: ```
rootDir: /data/interop/datadir/lodestar
paramsFile: /data/interop/datadir/testnet/config.yaml
genesisStateFile: /data/interop/datadir/testnet/genesis.ssz
network.discv5.enabled: true
network.discv5.bootEnrs:
  - enr:-Ly4QPOzB5o4ldodVGk2MK9ms-E8NL6NYHBz8xGBiy-am9vYZ0zHX7TQDM--XtLb48jg9N6oOdMvwBmZ3DtDFY9dmzcCh2F0dG5ldHOIAAAAAAAAAACEZXRoMpCSRWn8AgAAAf__________gmlkgnY0gmlwhH8AAAGJc2VjcDI1NmsxoQJmMbzA19NBqAFPuBQZiLsQT-BQ1FOQyzElspkbYm2JSYhzeW5jbmV0cwCDdGNwgiMog3VkcIIjKA
eth1.disableEth1DepositDataTracker: true
eth1.enabled: false
execution.urls: http://localhost:8545
enr.ip: 127.0.0.1
enr.tcp: 9001
enr.udp: 9001
port: 9001
discoveryPort: 9001
```

**01ahmad** 20:23
oh ok copy that

**01ahmad** 20:23
right on thx!


### 2022-02-02

**Deleted User** 07:57
<@&595685821026271242>


### 2022-02-06

**dapplion** 17:55
To clients devs: do you build your final binaries locally or in CI? Do you have any guards against CI/CD attacks that may inject malicious code?


### 2022-02-11

**holiman** 14:30
To CL devs: What would, technically, be the minimal needed parts for a service, which has only one job: notice when a validator misses a slot. Would it have to have the full bn client + el node (to detect deposits?). I assume it would. If so, a follow-up question: if the service was resynched from a trusted checkpoint every week, and it were deemed 'ok' to not notice new validators entering, could the eth1 client be skipped?

I'd like to set up some service which just basically exports an rss feed of missed attestations. The beaconcha.in thing requires setting up an account and registering 'your' validators, I think it would be better to have a public feed where folks can subscribe (and filter locally). Ideally I'd want it to consume as little resources as possible, e.g. wouldn't have to validate anything really

**holiman** 14:32
For geth, it's on CI. We're not proud of it, and we've recently setup an on-prem server for this purpose (a first step might be to dual-build, and let the on-prem validate the ci binary. but that requires reproducible builds)

**pietjepuk** 14:44
I don't think the EL node is needed for that (at least before the merge). An EL node is currently only needed to make valid beacon block proposals if those proposals are supposed to contain new deposits.

**holiman** 14:47
So a pure beacon node is sufficient. That's good!

**potuz** 14:54
not for long, post merge you will have to have an EL, for such a service, and being you building it, I'd suggest mocking the minimum EL RPC service that will return everything as valid. You only care about seeing attestation, not about any duties, so you'll be following anyway the consensus layer canonical chain.

**jgm** 19:19
That may be a busy RSS feed.  There were over 275,000 missed attestations yesterday (out of a total of 65,757,886).


### 2022-02-12

**holiman** 11:02
Damn. Well, maybe rss isn't the best format, some binary custom format would be better. Maybe dumped out every 20 minutes, or something


### 2022-02-20

**luigylemon** 23:31
Can anyone recommend an Open Source tool to monitor client diversity and other health metrics on the beacon chain?


### 2022-02-21

**abcoathup** 01:18
For client diversity look at: https://pools.invis.cloud/


### 2022-03-11

**circle.toshi** 21:22
Does anyone know of any good bridges from BTC to eth?


### 2022-05-31

**chfast** 11:41
Is there a way to get the next slot in which a given validator will propose a block?

**jgm** 11:49
In general, no.  You can see the proposal duties for the current epoch, and (with some degree of chance it will change) the next epoch, but that's abou it.


### 2022-06-17

**.ethere** 18:52
Hi, do you have this dash from <@206016661470314496>  migrated to Prometheus metrics instead of influx? https://gist.github.com/karalabe/149429fa436c86d08d6c1c64ba52f10d 
i would appreciate if you share the .json file thanks


### 2022-07-10

**lekevicius** 13:13
<Not sure if this is the right channel, please redirect me if not>

Hi. I'm considering how concerned we should be about centralization in blockchain explorers.
Etherscan is kind of the only game in town and absolutely the only Schelling point for confirming, reviewing transactions and contracts.

- Etherchain.org (looks like beaconcha.in sister project) is the best alternative, shows events. So it's not too bad. I don't think it's open-source?
- Blockscout is also quite good, although underdeveloped compared to Etherscan. And it's open-source! So that is very good.
- OKLink is surprisingly well developed for transaction viewing, but the rest is very confusing.
- Ethplorer is way underdeveloped. At least it's aware that contracts exist, but nothing about method calls or events.
- Blockchair seems to be trying to show contract events, but it has no ABI or anything similar, so all data is just a lot of hex numbers.
- Blockchain.com is very primitive, treats all Ethereum transactions like Bitcoin's.

Ideally, we would have an open-source block explorer with great UI.
Blockscout seems like a good starting point, but needs UI improvements to be competitive with EtherScan.

With account expiry and witness data, this centralization problem might become a bit more painful.

Is this discussed elsewhere?


### 2022-07-11

**parithosh** 17:06
afaik otterscan is also a great explorer, it comes packaged with the Erigon client I think. I've only used it sparingly, so I've no idea of how it compares to etherescan, etc.

**lekevicius** 19:59
Pretty decent, actually. The transaction viewer seems to be good, and it looks to have contract decoding.

From my additional research it seems that technically both Blockscout and Otterscan are very good bases, but both could benefit from UX/UI improvements.
Design and open-source software has very complicated relationship, but would be good to address this over the next 3-5 years, fund alternatives and encourage competition between blockchain explorers.

Etherscan is great, but people shouldn't think that it is "Ethereum", and just today I met a less technical person who actually said they submitted an "Etherscan transaction"...


### 2022-07-22

**killari.** 05:57
did they submit it using Etherscan? The wording seems correct to me if they did


### 2022-08-23

**terencechain** 21:23
https://twitter.com/tbenr/status/1562176272427622402 <@504202741933932544> this looks amazing!! any chance other clients can use it down the road? 😄 cc <@755590043632140352>

**tbenr** 21:29
It should be a big problem to make it compatible with other data format. If clients could share their protodump file here I can make it work for them.
btw it is here: https://github.com/tbenr/protovis
the code is very messy and unclean. just a result of copy\paste here and there 🙂

**potuz** 21:34
is it dependant on protoarray in a deep way?

**tbenr** 21:37
it has the concepts of node slot (and epoch, for the background grid), weight (for dot sizes) and executionblock hash (for pandas and merge point). It also has validation concept (for node color)

**tbenr** 21:38
so it is pretty tailored for the protoarray

**tbenr** 21:48
it doesn't have the concept of justification\finalization yet. But it shows the data for the nodes
[attachment: unknown.png]

**potuz** 22:13
Perfect, thanks I'm working on something similar but then I'll just focus on a different part and rely on your tool. It takes a JSON with those fields?

**potuz** 22:15
We just removed the forkchoice dump endpoint cause it was a good time for a breaking change and it was borked due to having different forkchoice implementations. I will reinsert it only for the tree structure, not the protoarray one. But the dump should be a strict superset of the information you have there. with the caveat that I don't have the checkpoints, just the epochs.

**potuz** 22:16
I already have a user request: I would draw the weights in a different way: I'd draw larger the descendant of the heaviest chain: so that when observing a branch I can quickly identify the canonical and first/second contending branch

**tbenr** 22:45
Yes, json

**tbenr** 22:50
I was thinking about better identify canonical chain. I'll check it.

**tbenr** 23:06
If you share your dump json I can make it load and start being multi client

**tbenr** 23:07
Share also your endpoint path


### 2022-08-24

**potuz** 00:26
Thanks, none exist yet, so if it helps I can make my JSON being as close to be compatible with yours

**tbenr** 01:46
k, just an array of objects similar to the screenshot

**m.kalinin** 12:21
Each node could also have its weight (percentage of voted balance). Each tip may have a total weight of its ancestor which would quickly show us what is the canonical chain and what is the first, second, etc competitor

**m.kalinin** 12:21
Visualisation looks very nice!

**tbenr** 12:24
I'm improving it to do that. I like the current visualization of the nodes but now i'm ordering and labeling the tips based on that reverse weight propagation.

**tbenr** 12:39
[attachment: unknown.png]

**tbenr** 12:40
`1` is canonical (and optimistic in this case)

**m.kalinin** 13:03
What is represented by a shortened hash under each node? Is `4th` an invalid one?

**tbenr** 13:04
is the block root

**tbenr** 13:04
yes, 4 is invalid

**tbenr** 13:09
I deployed current version here:
http://129.152.1.237:3000/

you can load test data

**tbenr** 13:10
you can load this dump which is an actual dump from the reorgs occurred on goerli
[attachment: protoarray_dumps.json]

**m.kalinin** 13:11
This is super cool! It is a bit confusing that there are multiple nodes representing the same block tho

**tbenr** 13:13
🤔 what do you mean by that? give me an example

**m.kalinin** 13:18
Hmm, it seems I've got confused by the fact that hashes in the test data have the same prefix  😀

**tbenr** 13:19
ahh yes 'cose i changed manually the test data, by changing just a couple of digits, so may looks the same but they are not.
it wont load nodes with same block root, should give an error

**tbenr** 13:21
if you import `protoarray_dumps.json` you can see a real world scenario

**m.kalinin** 13:29
Real data looks great! Oh, it can pull data directly from teku instance 👍

**tbenr** 13:30
yes and it follows it by maintaning an history

**tbenr** 13:30
it works once you solve cors issues 🙂


### 2022-08-26

**potuz** 01:27
Hi Enrico, do you think protovis can handle prysm's schema? Or do we need to make changes? We just merged that forkchoice endpoint to start getting emails when there are forks

**potuz** 01:28
<https://github.com/prysmaticlabs/prysm/blob/4c600cb1963840475033f8985f7d7f1b8ed5fec4/proto/prysm/v1alpha1/debug.proto#L101>

**.paulharris** 01:28
that's what that new endpoint is aimed at, hopefully we can have a standard response that gives enough info

**ajsutton** 01:28
But Enrico has said he should be able to support Prysm's custom form in the JavaScript. It will just be simpler to build these tools if every response isn't completely custom.

**potuz** 01:30
Yeah I feel that standardizing the endpoint only makes sense if it's a blocker for Enrico or someone else writing similar tools.

**.paulharris** 01:30
i mean it was in direct response to the issue he raised about it... that's the only reason i started the pr

**ajsutton** 01:31
I like the idea of having the basics in a "standard" api, albeit in the debug category and preferably with the caveat that we might change the standard much. more often than other APIs.

**ajsutton** 01:32
But we weren't sure how well it would fit for other clients and how useful it would be - hence the issue to start a discussion.

**potuz** 01:34
What I worry is that we all seem to track different things in forkchoice that are basic quantities in one implementation and derived in others. Justified root is one, voted balance is another one and the such. If we take an intersection of all these, we may end up without the hability of computing the derived quantities

**ajsutton** 01:35
Yeah I really want to avoid or at least really minimise calculations to support this API.

**ajsutton** 01:36
That's why I like the idea of having an extra_data type field clients can stuff more info in.  Then even if the real basics are all that's standardised (absolute worst case: slot, block_root) then the other info can still be made available in client specific form.

**ajsutton** 01:36
Of course if we only had slot and block_root in common it wouldn't be worth it at all, but if there's a reasonable amount of info in common it seems useful.

**potuz** 01:44
I agree, I know nothing about APIs but would it be possible to have a minimal set of required quantities and possibly more, not wrapped in an "extra_data" field? I believe this is the least disruptive of all to all clients cause then they just need to agree on the names of the minimal set

**.paulharris** 01:45
yes absolutely if people are willing to be permissive, which historically we've not bene great with

**potuz** 01:45
And it seems to be that those writing tooling can just take some fields that are guaranteed to be there

**.paulharris** 01:45
i embedded it lower so that its going to be less controversial than having optional fields at the top, because sometimes that seems to lead to issues with some implementations

**.paulharris** 01:46
currently i didnt set any of those fields required, so really any or none could be included

**potuz** 01:50
I am a complete ignorant in this regard and can barely read the implementation. But it looks to me that the PR requires just the array of nodes. We have a bunch of global store fields that we embed in the response along with this array that I feel are useful and everyone has: justification/finalization checkpoints, proposer boost info, head root, etc

**.paulharris** 01:53
if theres extra info outside the array that's easy to do to. at htis point i'll wait and see what <@504202741933932544> needs rather than update the pr while he's asleep, but it could easly be an object that contains an array of nodes plus summary information at the top level, i just started it roughly in line with what was in the earlier issue that he had raised, and i haven't read his script yet to see what's in use

**potuz** 01:57
Perfect, so my understanding is that this can be put in a way in which teams only need to agree to provide certain mandatory fields with some mandatory names (and in some mandatory order maybe?) But can have arbitrary extra fields named as they want. 

If that's the case I'm happy to support this and glad that you guys are taking a lead with the tooling. I think from the fields as they are now the only one we would need to actively change is the execution optimistic status cause we only have a boolean: in my mind INVALID status in forkchoice is an implementation detail (we do have it in the protoarray implementation, but not in the tree implementation)

**.paulharris** 01:59
yeh i think if we can find out the minimum needed for visualization, then thats probably a good guide for what shoudl be considered mandatory in this instance, and anything else can be somehow made optional or not be provided depending on if ppl want to support unknown fields

**.paulharris** 02:00
some implementaitons are permissive of unknown fields and just ignore them, and some tend to do bad things, so it's just a matter of making sure we're on the same page with the intent etc.

**ajsutton** 03:06
I figured the Prysm implementation of the optimistic status would basically be `execution_optimistic ? OPTIMSTIC : VALID` and you'd just never have any nodes in the output that are INVALID because you prune them. Whereas if we only have a boolean clients that have an invalid node would have to filter them out and we get less info.  And knowing that the EL invalidated something is actually really helpful when debugging issues.

**ajsutton** 03:08
Also the downside of having custom field names in the same object as the standard ones is you risk getting conflicts when introducing additional standard names if some clients were using it for something else.  But I'm not overly worried about that since we could just pick a slightly less perfect name for the standard (or the client specific one gets changed and there's some potential confusion until everything upgrades - it's not a critical API).

**potuz** 04:20
Yep, that's right, that's why I'm in favor of including this one and we will just make that conversion

**ajsutton** 04:21
ah yes sorry, I misinterpreted your previous message.

**tbenr** 07:27
I'm alive, catching up...

**tbenr** 07:29
in the meantime i moved the hosted app here: https://tbenr.wtf:3000

**tbenr** 07:38
yeah sounds good to have the minimal set in the root object and then an extra-info object with client specific stuff. continuing the discussion on GH

**potuz** 10:19
Ok so this is different that what I had in mind, this requires an extra data field instead of just adding those fields directly to the root object. It's a minor annoyance buy if it's avoidable it will be better.

**tbenr** 10:36
https://github.com/ethereum/beacon-APIs/pull/232#issuecomment-1228335259


### 2022-09-08

**nicobilinkis** 16:36
hey, anyone from Lighthouse or Nimbus here?

**lightclient** 17:24
better to just ask your question


### 2022-09-12

**potuz** 21:04
<@97774605351010304> what happened to the consensus explorer? https://goerli.beaconcha.in/block/3875413

**butta** 21:05
it’s a merged explorer now

**butta** 21:05
/slots/{slot}

**butta** 21:05
or /block/{block}

**potuz** 21:06
thanks! slots is what I was missing

**butta** 21:06
/address/{address}

**butta** 21:06
and transactions

**potuz** 21:06
all the links are broken, if I click on "parent root" it goes to block, not slot

**potuz** 21:07
can we go back to the previous version until we are merged? or this isn't deployed in mainnet yet?

**butta** 21:08
will be fixed tomorrow

**butta** 21:08
Doubt, this is the pre-stage before we deploy on mainnet in 2 days.

**potuz** 21:13
thanks! please do not change mainnet until it's final at least? we do go to do quick checks in the explorer. Although I suppose there'll be other explorers around. I was analizing a reorg in Goerli, and it's easy to click there than searching for roots in a forkchoice dump

**butta** 21:15
What do you mean with final? 
We plan to deploy it pre-merge for better UX for average users

**butta** 21:16
pls let me know if you find further bugs. The one above should be an easy fix

**potuz** 21:18
No please, this explorer is working fine, do not update it until at least we have finalized it after the merge. People still have other execution explorers and you're not likely to gain many new users by having this feature premerge


### 2022-09-13

**butta** 09:11
<@755590043632140352> the bug has been fixed. https://goerli.beaconcha.in/slot/3875413

**butta** 09:11
also added the block number to the slot view for better ux

**potuz** 10:44
This may be confusing: if you look at the block you linked, and you go to the corresponding link in the block number. You will be led to this block which is correct: <https://goerli.beaconcha.in/block/7580064>. If you do the same for the previous slot <https://goerli.beaconcha.in/slot/3875412> which was an orphaned block in that reorg, you will be led to the same payload, with the wrong blockhash this time as the payload included by 3875412 was different than that of 413

**butta** 10:46
fyi we have an erigon node and a geth node, so the slot view should work, even if erigon dies. We are testing this on goerli right now.

**butta** 10:46
will take a look

**potuz** 10:55
It's the same issue in consensus: you can have two different blocks in the same slot, and you can have in execution two different blocks at the same height, so linking by root is better than number

**butta** 13:12
we manually fixed it for this one. Should work for future slots as intended

**potuz** 13:27
Thanks, do you know if you stopped showing orphaned blocks? I could have sworn that I saw blocks 3880144 and 3880143 in the explorer, but now they are shown as missed

**butta** 13:28
i don't think we ever showed `orphaned` as orphaned

**butta** 13:28
we only had "missed"

**potuz** 13:29
I mean show the block, the blocks that I linked above for example 412, was there full when I posted the link, and now it's shown as "missed"

**potuz** 13:30
So that block changed status from when I posted the message a little less than 3 hours ago, to now

**butta** 13:31
based on your comment we manually changed the slot <https://goerli.beaconcha.in/slot/3875412> to missed (which is also "orphaned" on our end)

**butta** 13:32
the _block_ https://goerli.beaconcha.in/block/7580064 points to _slot_ <https://goerli.beaconcha.in/slot/3875413>

**potuz** 13:33
Right, I mean it was very useful to have the block 412

**butta** 13:33
are you referring to _slot_ 412 or _block_ ?

**potuz** 13:33
slot

**potuz** 13:33
the orphaned one that was there 3 hours ago and is no longer there in the explorer

**potuz** 13:33
it was very useful to have it

**butta** 13:33
the orphaned one, was pointing to the wrong EL block

**butta** 13:34
we never displayed orphaned slots

**butta** 13:34
it only happened because the exporter is too fast now (lol)

**potuz** 13:35
oh that's a pity, even with the wrong EL block it's very useful to me.

**0x2e** 14:38
correction: we should be showing orphaned blocks (see <https://prater.beaconcha.in/slot/1316133>) but have been having some issues with the flagging process for a while now. it _may_ be fixed on prater now, but we can't really know for sure until such an orphan happens again.
regarding 3875412, we have ||maybe accidentally|| deleted the orphaned blocks instead of marking them as so, which is why they currently show up as missed

**potuz** 14:59
I've been looking at all recent reorgs and I can't find the orphaned blocks. Where they perhaps deleted accidentally in the same event perhaps? I ask cause this is the main use I have for the explorer, It'd be very nice if we could still see the orphaned blocks, I don't mind if they are incorrectly tagged.

**0x2e** 15:06
yes i do believe we might have accidentally purged all of the incorrectly tagged slots on prater, sorry about that - can you give me a recent reorged slot if you have one handy? just so i can confirm its not our fix missbehaving

**potuz** 15:08
3880145, 3877486, 3877371, are the last three that orphaned the previous slots.

**0x2e** 15:15
mm ye these are before the point in time where we "fixed" 412 <:OH_peepoSweat:843933594371620954>  if you get the chance, could you check with a newer reorg, once one occurs?


### 2022-09-14

**0x2e** 08:01
okay there are 2 new orphaned blocks in our prater db, `3884621` and `3881527`. they do currently appear as missed on the website, but since the data is still there we should be able to quite easily fix that

**0x2e** 08:32
i think we have fixed most bugs with orphaned blocks now. they show up correctly as orphaned (<https://prater.beaconcha.in/slot/3884621>) and new orphans should be correctly tagged after a few minutes.

**tjayrush** 11:12
Does anyone know what happens if the TTD reaches the terminal mark on the EL, but the CL is still syncing? I think this is going to happen with my setup. I'm not validating, so not worried about that, just interesting in how it will work. I expect that the EL will just stop and wait to be told what to do and when the CL finishes syncing, it will only then Merge. I'm trying to figure out what to expect. My EL is fully synced.
[attachment: unknown.png]

**pietjepuk** 11:16
Why are you not using checkpoint sync? You'll be synced to head in a minute or two with it 🙂 See e.g. my endpoint ( https://checkpointz.pietjepuk.net/ ), and press the "Get started!" button, or use any other endpoint you trust here https://eth-clients.github.io/checkpoint-sync-endpoints/ . You can also join the EthStaker Discord if you need more help with this ( https://discord.io/ethstaker )

**m.kalinin** 11:20
As you have described it, EL should stop at the terminal block and wait for CL to chime in and drive it through the transition and beyond

**tjayrush** 11:24
Didn't know I could. Will it just restart if I change the parameters? I currently start prysm with `bazelisk run //cmd/beacon-chain:beacon-chain -- --mainnet --datadir "/mnt/md0/erigon-devel/" --jwt-secret "/mnt/md0/erigon-devel/jwt.hex"`

**pietjepuk** 11:28
I don't know tbh. I suggest you just try with the instructions, you'll know soon enough if it works or if Prysm complains about something (e.g. about not wanting to checkpoint sync if it was already syncing from genesis).

**tjayrush** 13:28
Thanks <@397389662085185547> That completely worked. I simply re-started my Prysm node after adding two parameters `--checkpoint-sync-url` and `--genesis-beacon-api-url`. I don't think I need the `genesis` one because I got a message saying it was ignored. The rest synced to the head very quickly and appears to be working fine. Thanks.

**potuz** 17:21
this very same block that you are linking here appears as orphaned and finalized... the notion of finalized is that the block will never cease of being non-canonical?

**0x2e** 17:24
mm i guess you could interpret it as that? maybe `missed (orphaned)` would be a better label for orphaned blocks. the finalized badge simply indicates if the epoch the slot is in is final


### 2022-09-17

**potuz** 23:22
I can confirm the last reorg on prater the orphaned block appears as orphaned in the explorer <https://prater.beaconcha.in/slot/3912341> <@602753420033785856> I got this block late but it was head in our node and the slot still had a few seconds to go, the next proposer was LightHouse, was this one of your reorgs?

**sproul** 23:27
I’m not running any interference on Goerli, think it might just be a slow Lighthouse node striking again

**potuz** 23:28
No, it may actually be that you got it very late

**potuz** 23:28
I can check in our clusters

**potuz** 23:28
At home I got it at 10 seconds

**potuz** 23:31
yep, Prysm's clusters got that block 13 seconds late

**potuz** 23:32
funny that I got it so early, perhaps my own node's clock is off 🙂

**sproul** 23:33
good to know!

**sproul** 23:34
or maybe it was produced nearby and propagated poorly?

**potuz** 23:35
Doubt it, it's a lodestar block. Chances of that close to Brasil are very minimal. But it's true that Goerli is pretty fragmented with a few very large nodes

**potuz** 23:40
My clock is fine, weird it takes 3 seconds for a block to propagate


### 2022-10-08

**kevinbogner** 12:04
Hello, I want to analyze fees earned split by clients. 
https://github.com/sigp/blockprint provides data on which client produced the block.
Where can I get data on 'fees earned'? Can I simply get it from Etherscan or am I being naive here?
This should give me a nice initial overview. Ofc then I can apply some filters like for MEV-boost


### 2022-11-01

**coldcolgate** 16:09
I'm currently using the eth2spec python lib to generate merkle proofs for the beacon state root.  I've been using a "dummy" state up until now but wanted to know if theres was a way to get the actual beacon state in a usable format

**potuz** 20:34
you can get it from a debug endpoint `curl -X GET "http://127.0.0.1:3500/eth/v2/debug/beacon/states/finalized" -H "accept: application/octet-stream" --output state.ssz`


### 2022-11-04

**coldcolgate** 04:31
Is there any way to un-serialize the ssz file

**coldcolgate** 04:31
Since I'm trying to generate the proofs using the python lib

**potuz** 08:24
Then don't get the ssz file and just get the JSON

**potuz** 08:24
Remove everything since the -H


### 2022-12-07

**coldcolgate** 11:03
I'm trying to play around with constructing beacon chain proofs using the eth2spec python library.  However, it doesn't seem like the eth2spec 1.1.10 has anything after phase 0/1.  When will bellatrix and capella specs be added?

**ralexstokes** 15:38
not sure if we are actively maintaining releases e.g. via PyPI, but you can always just grab from source


### 2022-12-08

**coldcolgate** 05:44
can you point me to any instructions on that process?  thanks!.  All I actually want is to use some of the container classes to construct a dummy beacon state, specifically the withdrawal related stuff added in capella

**ralexstokes** 15:46
https://github.com/ethereum/consensus-specs/blob/dev/tests/core/pyspec/README.md


### 2023-01-23

**poojaranjan** 15:54
**Shapella: Testing & Tooling** with <@199561711278227457> & <@892053833121923094> 
https://www.youtube.com/watch?v=BqtzyabfTlI


### 2023-02-24

**gweigod_** 05:35
hey all, looking to run a checkpoint sync consensus client (as the provider) - please let me know if this repo is the most recent/easiest way to setup one: https://github.com/ethpandaops/checkpointz 

I don't need any fancy bells and whistles, thanks!

**gweigod_** 05:36
also to confirm, there's no ability (or reason) to run a checkpoint sync EL, it all depends on the CL?

**pietjepuk** 09:04
Checkpointz is not a consensus client, you need to run a CL+EL client pair to point Checkpointz at.

**pietjepuk** 09:05
Correct, it's just about telling a CL client "this is the head of the chain". Then CL and EL clients take the syncing from there, downloading state and backfilling blocks.


### 2023-02-26

**gweigod_** 05:33
Ah makes sense - ok thanks for the help!


### 2023-04-12

**butta** 16:41
Validator page shows EL/CL for every reward now. 

Reward exporter is open source 🫡 

<https://github.com/gobitfly/eth-rewards>
[attachment: chrome_k7QLZ2D46g.png]


### 2023-05-05

**mxs_** 07:41
<@550420431744794624> <@415109946682769408>  I'm considering working on/sending a PR for: https://github.com/ethereum/staking-deposit-cli/issues/140 as I have a use-case for it; is it something you think could make it? Asking first as the issue is quite old and you may have other plans there

**hsiaowei** 08:06
Hi <@566569593586450445>, I'm open to it. I think it only needs to implement the optional `--pbkdf2` flag.

<@550420431744794624> may have more inputs since he implemented the `Pbkdf2Keystore`. 🙂


### 2023-05-15

**carlbeek** 17:11
Hey <@566569593586450445>,

Also open to having it, but not exactly sure why it is needed. I'm mostly just nervous to add too many (rarely used features). The reason it was originally included in this repo is the CLI is a "reference" implementation of EIP2335. AFAIK, sCrypt is pretty much strictly better than PBKDF2. I could see some library not supporting sCrypt tho, so I understand that appeal. I see https://github.com/ethereum/staking-deposit-cli/pull/361 is a thing, was that you and if so why was it closed. I'm happy to get something like this included provided it is hidden behind a flag as <@415109946682769408> mentioned.


### 2023-05-25

**mxs_** 21:11
Yes, I thought I was doing the PR on a side repo and didn't mean to trigger your attention until I have time to have something 100% ready, will re-open it once the CI passes and ping you 🙂 The intent is to have faster key generation for automation that relies on official tools from the Ethereum community, I can elaborate a bit more if you want. But basically, I don't want to use something not 'official' to do so (even though there are many ways to do it faster). Totally understand the point about being conservative on such tools, I think it's a niche feature as well for most folks but since it's almost there, if it's not made the default the impact is limited IMHO (the draft PR was short). It concretely divides key generation time by ~2. I'm also aware of other usecases, some software at scale can load keys way faster when in PBKDF2 (for stuff like web3signer, you can 10x with scrypt in some scenario, so if you have thousands of keys to load we are talking like O(10) min or so, just to boot).


### 2023-06-01

**carlbeek** 17:00
An alternative would be to use different (lower) sCrypt parameters. Depending on your use case though, PBKDF2 may still be faster as sCrypt (very roughly) aims to have the sum of its CPU and memory hardness be a constant.


### 2023-06-20

**mxs_** 20:09
https://github.com/ethereum/staking-deposit-cli/pull/361 Updated the PR with your comments


### 2023-07-26

**.bfs** 15:39
let's say im running a devnet and want to test a validator deposit/activation. how do I do this without using the ethereum launchpad site?

**.bfs** 15:39
as far as i can tell, the staking deposit cli only generates the keys/deposit manifest

**sky.cactus** 15:47
There used to be a testnet version of the site, not sure if it is still around.  Try throwing a goerli or sepolia subdomain on the launchpad site maybe?  Or see if there is a network chooser somewhere on it?

**.bfs** 15:48
can't use the testnet version since it's a devnet and only running locally

**.bfs** 15:50
im pretty sure the launchpad site is just submitting an exec layer transaction and that's it, but I don't wanna go into the weeds to set up a transaction if there's another tool that can do it easily

**.bfs** 16:08
yeah so all the data needed to call deposit() on-chain is in the deposit_data.json file that gets emitted by the tool. launchpad just takes those values and turns them into a tx

**kevinbogner** 16:29
for devnet I've used https://github.com/protolambda/eth2-val-tools to generate `deposit_data` and https://github.com/wealdtech/ethereal to execute them

**kevinbogner** 16:29
Pari also wrote a guide here https://parithosh.com/2021/06/09/2021-09-06-eth2-deposits/

**.bfs** 16:39
thanks


### 2023-09-08

**mxs_** 07:59
Hello, a more concrete usecase where this PR could have helped a bit, for folks part of the Genesis on Holesky and have to generate O(100 000) keys or so


### 2023-09-23

**grumby** 03:37
I hope this is the right channel for this question. Is there any documentation that describes how to define the domain value when signing a Voluntary Exit message?

**jgm** 07:10
https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#domain-types

**grumby** 13:13
I have the DOMAIN_TYPE value, but my confusion is around what values get included when defining the domain value. 

I had been including the current fork version, but that stopped working some weeks ago. I’ve seen other implementations include the current fork version and previous fork version.

**grumby** 13:15
I may also be misunderstanding the requirements around defining the domain. Am I incorrect in assuming the values used to derive the domain must be consistent?

**jgm** 13:50
From this point forwards, voluntary exits are signed with the capella fork. This remains true for future forks (which wasn't the case before).


### 2023-10-16

**matt.nelson** 16:56
Hey who is a good person to discuss dead links on the launchpad? Besu links have some old ones that 404

**parithosh** 20:51
I think <@415109946682769408> might be able to help?  😃


### 2023-11-26

**tomo4767** 21:19
Hello. I'm wondering what would happen if I enter existing mnemonic in staking deposit cli, and then I put different address on flag `execution_address` that I entered in creating mnemonic? And after that I turn off machine that is validating, and run validators on new machine with keys I created with different withdraw address?

**jgm** 22:11
Nothing interesting.  Once the address is on-chain it can't be changed.


### 2023-12-05

**nc1234** 11:11
Hi guys, just wondering if it is possible to generate the spec tests on my local machine that are identical to the releases here https://github.com/ethereum/consensus-spec-tests/releases . I have dug around cant seem to find a way to do it. Thanks!

**m.kalinin** 12:24
Try this guide: https://github.com/ethereum/consensus-specs/tree/dev/tests/generators#consensus-test-generators


### 2024-03-22

**christopherbrumm** 14:04
Does anyone know where to get checkpoints from before Dencun?

Like https://checkpointz.pietjepuk.net/

**parithosh** 14:38
If you have a running node, you can query API for the state of an epoch pre-dencun. 
https://lighthouse-book.sigmaprime.io/checkpoint-sync.html#manual-checkpoint-sync


### 2024-07-05

**dimitry8570** 18:57
Add legacy tests to hive:

https://github.com/ethereum/hive/pull/1130


### 2024-07-06

**sibkatya** 19:36
Hi guys) If my enclave is stopped, is there any way to quikly restart it? Smth like `kurtosis start --enclave my-enclave`. Or I  need to re-run it using source and args every time?

**barnabasbusa** 21:50
you shouldn’t need to stop it. Only time you should stop it is when you kill it. 
Your slots will keep progressing forward based on time and your chain will get unfinalized very fast


### 2024-08-18

**jimmygchen** 14:34
<@412614104222531604> is there an easy way of increasing prometheus data retention with kurtosis?  when I'm running 10 nodes with kurtosis, it's only keeping 2-3 hours of data
I found that it's hard coded here https://github.com/kurtosis-tech/prometheus-package/blob/main/main.star#L91
so it seems like to modify this, I'd have to fork both `prometheus-package` and `ethereum-package`?

**barnabasbusa** 14:45
That’s the only way right now 😦

**barnabasbusa** 14:45
if you can wait till tomorrow I can make it configurable

**jimmygchen** 15:27
Oh no rush at all! I can live with it now, thanks ☺️


### 2024-08-19

**barnabasbusa** 09:21
https://github.com/ethpandaops/ethereum-package/pull/745 this PR will make this configurable.

**barnabasbusa** 09:22
Gotta wait for the upstream package to get it's customizable pr approved first, then we can merge it in.

**barnabasbusa** 09:22
hopefully end of day its gonna be ready

**jimmygchen** 11:30
nice! thanks 🙏


### 2024-08-22

**jimmygchen** 12:47
Hi <@808969530608451584> 👋 
Is there a limit on how many blobs goomy blob can send in a slot? I tried running it with the following args in kurtosis but it doesn't seem to be sending more than 6 blobs in a slot :

```
# Configuration place for goomy the blob spammer - https://github.com/ethpandaops/goomy-blob
goomy_blob_params:
  # Up to 3 blobs per tx, and 12 tx per slot
  goomy_blob_args: ["combined", "-b 3", "-t 12", "--max-pending 3"]
```

I'm wondering if it's because we're hitting max-pending or if the spammer isn't sending the txs, I see `BlobsPerBlock` constant defined here but not used anywhere. It could well be an issue in CL/EL though, but thought it may be  worth checking if I'm using it correctly.
https://github.com/ethpandaops/goomy-blob/blob/master/utils/constant.go#L3

**pk910** 12:57
That constant is not used, it's just a leftover 🙂
there shouldn't be anything that prevents you from sending more blobs.  But I'd increase the max-pending count a bit,  because it won't send more than 3 transactions even with a throughput of 12  then

**jimmygchen** 13:10
ah thanks for the pointer!


### 2024-08-28

**jimmygchen** 01:33
I've been getting this error when running `kurtosis` & `ethereum-package` locally. Is anyone else having the same issue? or is there something I need to update on my end? looks like there's a mismatch in config name:

```
Adding service with name 'dora' and image 'ethpandaops/dora:latest'
There was an error executing Starlark code
An error occurred executing instruction (number 53) at github.com/ethpandaops/ethereum-package/src/dora/dora_launcher.star[100:21]:
  add_service(name="dora", config=ServiceConfig(image="ethpandaops/dora:latest", ports={"http": PortSpec(number=8080, transport_protocol="TCP", application_protocol="http")}, public_ports={}, files={"/config": "dora-config", "/validator-ranges": "validator-ranges"}, cmd=["-config", "/config/dora-config.yaml"], env_vars={}, max_cpu=1000, min_cpu=100, max_memory=2048, min_memory=128, node_selectors={}))
  Caused by: Unexpected error occurred starting service 'dora'
  Caused by: An error occurred waiting for all TCP and UDP ports to be open for service 'dora' with private IP '172.16.0.19'; this is usually due to a misconfiguration in the service itself, so here are the logs:
  == SERVICE 'dora' LOGS ===================================
  time="2024-08-28T00:30:15Z" level=fatal msg="error reading config file: tried to set known chain-config, but unknown chain-name"

  == FINISHED SERVICE 'dora' LOGS ===================================
  Caused by: An error occurred while waiting for all TCP and UDP ports to be open
  Caused by: Unsuccessful ports check for IP '172.16.0.19' and port spec '{privatePortSpec:0xc000ab6840}', even after '240' retries with '500' milliseconds in between retries. Timeout '2m0s' has been reached
  Caused by: An error occurred while calling network address '172.16.0.19:8080' with port protocol 'TCP' and using time out '200ms'
  Caused by: dial tcp 172.16.0.19:8080: i/o timeout

Error encountered running Starlark code.
```

**jimmygchen** 03:22
oh it works fine if I use the 4.2.0 tag. Seems to be related to the change in this PR: https://github.com/ethpandaops/ethereum-package/pull/748

**parithosh** 06:43
Do you usually work off of pinned releases?

**jimmygchen** 06:43
nah i usually just use the latest without any commit / tag 😅

**jimmygchen** 07:11
Is this a known issue? I can raise an issue on the repo if it's not already fixed

**parithosh** 08:22
not yet, we'll look into it in a bit and get back to you!

**parithosh** 08:23
so using ethpandaops/ethereum-package breaks and leads to the error and using v4.2.0 works? if so could you send us the kurtosis config you used?

**barnabasbusa** 08:50
are you running with latest dora image?

**barnabasbusa** 08:50
can you run with `--image-download always` most likely you have an older dora:latest image cached locally

**pk910** 08:52
yea,  it pretty much sounds like an old image, because all that chain config stuff, incl. the error message you posted is no longer there in the latest release

**jimmygchen** 09:55
Ah right, that makes sense . Maybe it’s just an old image! I’ll test it out tomorrow

**jimmygchen** 09:56
Is it worth pinning the image versions in the package too?

**barnabasbusa** 10:40
I think that would be a pain

**barnabasbusa** 10:40
We recommend ppl to just not use local images

**barnabasbusa** 10:40
and always run with --image-download always

**barnabasbusa** 10:41
it adds about 3/4 sec extra each time to check if you are on latest


### 2024-08-29

**jimmygchen** 05:28
ah ok, as in always pull latest?

The problem is `ethereum-package` itself at a specific commit is compatible with specific versions of the tooling (e.g. dora in this case).

so if I pin `ethereum-package` to v4.2.0 and pull latest image, it would not be compatible.

**barnabasbusa** 06:03
yeah that’s fair, we might do some version pinning for releases


### 2024-09-30

**am1r_021** 18:12
During the interop call this morning, a repo was shared with information about wanted tooling that can be worked on, I lost the link, wouild someone here be able to share it?

**jochembrouwer** 18:23
This one maybe? https://github.com/ethpandaops/tooling-wishlist


### 2024-10-01

**chfast** 10:41
<@393119312350543872> Are you still working on the tool to dump block/tx from live network to blokchain tests format?

**dimitry8570** 10:59
No, that was a prototype. I believe it was also refactored a lot since then

**danceratopz** 11:08
It only works for legacy transactions. The example provided does work and fills. 

```bash
uv run gentest -c config.json 0xa41f343be7a150b740e5c939fa4d89f3a2850dbe21715df96b612fc20d1906be tests/paris/test_0xa41f.py
fill tests/paris/test_0xa41f.py
```
(this comes from a slightly corrected - due to uv - docstring of `src/cli/gentest.py`).

We should really pick this up if it'd be useful to you. I assume you're not interested in legacy transactions, do you have a particular tx hash you'd like to generate a test for?

**chfast** 11:43
By legacy you mean pre gas burn?

**danceratopz** 11:43
Yes

**chfast** 12:37
What I want to do with this is dump a whole sequence of block into single blockchain tests. Likely some recent blocks. This can be a good performance test for EVM with real word data. But I don't think you should develop it for me. But having the tool in EEST sounds link a good place.


### 2024-10-11

**noonaut** 14:45
Hello everyone, I'm not sure this is the right channel to ask this (please if there is a better one just LMK and I'll go there!). I'm working on integrating assertoor to the still in development [lambda-ethereum-consensus-client](https://github.com/lambdaclass/lambda_ethereum_consensus), I want to make sure the prereqs for integrating it given that it's outside of the known clients for assertoor and I'm getting a `error fetching sync status: get node syncing not supported` but we have a version of `/node/syncing` endpoint in place (There is a [WIP PR open ](https://github.com/lambdaclass/lambda_ethereum_consensus/pull/1324)reproducing it). Thanks in advance and sorry if this is the wrong place!

**parithosh** 20:37
Is your beacon api implimenation spec complaint? https://github.com/ethereum/beacon-apis


### 2024-10-14

**noonaut** 14:52
Paritosh thanks for the answer, It's not fully implemented, no. But `/node/health` `node/identity` and `/node/syncing` are in place (we have some more endpoints already implemented but no the full spec) could it be that there are a minimum set of endpoints expected? the `get node syncing not supported` hinted to a difference in that particular endpoint but it was in place and answering as other nodes as far as i could check.

Edit: I'm going to check the `clientlogic.go` in assertoor to see if i could spot an edpoint missing at the time of creation.

**parithosh** 16:27
cc <@808969530608451584> in case something else is missing


### 2024-10-15

**pk910** 15:08
Heya <@381944070630801418> 
can you send me more assertoor logs?  I guess the error is happening earlier and the `get node syncing not supported` is a result of that as the underlying go-eth2-client service is uninitialized.

**noonaut** 16:01
Thanks <@808969530608451584> for taking the time to look at this, I think I found what is missing, it's related to an issue first in the genesis endpoint and then in the config/spec. I didn't posted updates because I wasn't able to get the time to tackle it just yet! But I think I have more information to work on now!

**noonaut** 16:02
I'll make sure to come back with more data but I'm pretty clear now on what is missing


### 2024-12-23

**akagi201** 02:57
Hi guys, Is there a tool for execution node multiplexer? I want to run one beacon node like lighthouse, with many EL nodes like geth, reth. How can I do that?

**ajsutton** 03:00
I don’t think there’s anything that exists yet but https://github.com/TennisBowling/executionbackup would be a very good starting point. It would likely need to be updated to handle the extra couple of fields that op stack needs in forkChoiceUpdated calls.

**ajsutton** 03:01
Shoot wrong discord. You can just use the execution backup as is for L1. It works great. 😊

**akagi201** 03:38
Great thanks to you

**.fjl** 09:21
There is also factor, which we use to run geth for testing purposes: https://github.com/holiman/factor


### 2024-12-30

**radekkapka** 12:14
Kurtosis suddenty stopped producing logs 😦
```
[31mERRO[0m[2024-12-30T13:07:02+01:00] An error occurred receiving user service logs stream for user services 'map[159ff4893805431e8db74e6ecdb8bbcd:true]' in enclave 'silky-brook'. Error:
rpc error: code = Unknown desc = An error occurred streaming user service logs.
 --- at /home/circleci/project/engine/server/engine/server/engine_connect_server_service.go:367 (EngineConnectServerService.GetServiceLogs) ---
Caused by: No logs file paths for service '159ff4893805431e8db74e6ecdb8bbcd' in enclave '66734907b01d4600b401d50ad45c081f' were found. This means either:
                    1) No logs for this service were detected/stored.
                    2) Logs were manually removed.
 --- at /home/circleci/project/engine/server/engine/centralized_logs/client_implementations/persistent_volume/stream_logs_strategy/per_week_stream_logs_strategy.go:63 (PerWeekStreamLogsStrategy.StreamLogs) ---
```
It happened on my own Kurtosis branch that used an older commit, but even after using the canonical `ethpandaops` one I still see the same issue. Restarting the Kurtosis engine didn't help, netiher did restarting my computer...

**radekkapka** 12:15
The network works 100% fine, blocks are being produced etc

**parithosh** 13:49
hmm how are you fetching the logs?

**radekkapka** 16:43
like I always did, e.g. `kurtosis service logs --all rusty-sea cl-1-prysm-geth`

**radekkapka** 16:44
I copy-paste the enclave name and the service name, so there is no typo

**parithosh** 16:46
hmm, yeah i can repro it as well! for now could you just use docker logs? this was definitely working as of a few days ago, lemme see if something broke upstream


### 2025-01-02

**parithosh** 15:26
for whatever reason, the date manager was broken and it was detecting that it was 2025 already on the 30th of dec. So it was looking for a log file in a folder with the `2025` prefix instead of `2024`. We've still not fixed it, but its `2025` now, so the log finder should work again 😄

**radekkapka** 16:52
haha 🙂

**radekkapka** 16:52
so it will break again for 2 days on Dec 30th? 🤣

**parithosh** 17:04
We'll find out if the patch works in ~360d 😄


### 2025-02-06

**danielknopik** 16:39
Not sure if this is the right place to ask, but is there a nice tool to easily get the data needed by `ethereum_package`s `additional_preloaded_contracts` from a contract on a live chain? I guess manually fetching the storage slots is tricky, especially with maps (but I am not that familiar with the EVM...). Or maybe something that traces a contract creating transaction and gives me the contents of the storage slots?

**parithosh** 18:33
hmm im not sure, i haven't tried doing so in the past :/ maybe <@808969530608451584> has for some contract?


### 2025-03-02

**aga7hokakological** 18:04
While I was running hive simulator I got test failure. Does (node not syncing & can't get node peer-to-peer) can be considered a problem/issue?


### 2025-03-05

**ppf.** 11:53
https://github.com/ethpandaops/ethereum-metrics-exporter is not maintained anymore? is there something newer?

**samcm** 12:05
Ethereum metrics exporter


### 2025-03-10

**0xalpharush** 20:27
Does anyone have suggestions how to generate exits or proposer slashings on a Kurtosis network? I started running asertoor but it takes like 48-72 hours. If there's a way to configure validator singing keys, maybe I can run two clients with the same keypair and cause slashing. But I'm at the limits of my kurtosis knowledge and would appreciate any pointers 🙏 
https://github.com/ethpandaops/assertoor/issues/67


### 2025-03-18

**niranb** 00:55
<@763914540378226719> Should panda-pulse be able to run against any grafana instance within an ethpandaops/ethereum-package kurtosis setup? I have a kurtosis-based test harness set up for reducing the bandwidth available to a node (https://github.com/niran/blob-benchmarks), and I'd love to avoid reimplementing the checks that panda-pulse already has.

**mattyevans** 00:57
<@638864671608406077> Nice! your mileage may vary, but I can definitely provide you with dashboard json that should get you most of the way there. I'll message you

**jgm** 09:29
Is anyone at the EF interested in paying for an audit of a batch deposit contract for validators that supports pectra?  The most commonly-used one on mainnet, abyss, does not allow for deposits <>32ETH, so I have written a new one at https://github.com/attestantio/batch-validator-depositor but it is unaudited.

**jgm** 09:30
Go away, scammer.

**jgm** 09:31
<@&595685821026271242>  ^

**barnabasbusa** 09:40
any reason you didn't add functionality to ethdo to do batch deposits?

**jgm** 09:42
`ethdo` just generates deposit data.  It's on my list to add in direct transaction data for the above batch deposit contract, but I've only just written it so one thing at a time 🙂

**barnabasbusa** 10:11
btw does ethdo support electra beacon state?

**barnabasbusa** 10:11
I have just built latest master and getting decode issues

**barnabasbusa** 10:12
```
ethdo epoch --connection http://beacon.holesky.ethpandaops.io summary --timeout 120s
Connections to remote beacon nodes should be secure.  This warning can be silenced with --allow-insecure-connections
Error: failed to process
failed to parse validators: failed to obtain validators []: failed to decode electra beacon state
incorrect offset
```

**jgm** 10:27
I'm seeing the same problem with that command, but it works if I point it to a local beacon node.  Can you try it with a local node?

**ustas.eth** 23:21
Hey! I'm trying to run kurtosis with the following config

```
participants:
  - el_type: geth
    cl_type: lighthouse
    cl_image: "sigp/lighthouse:v7.0.0-beta.3"
    # el_extra_params: ["--verbosity 5"]
    count: 2
network_params:
  seconds_per_slot: 6
  min_validator_withdrawability_delay: 2
  electra_fork_epoch: 1
  prefunded_accounts: '{"0x8646861A7cF453dDD086874d622b0696dE5b9674": {"balance": "1ETH"}, "0x13d1913d623E6a9D8811736359E50fD31Fe54fCA": {"balance": "1ETH"}}'
  deposit_contract_address: "0x00000000219ab540356cbb839cbe05303d7705fa"
additional_services:
  - dora
  - el_forkmon
  - forky
```

The `min_validator_withdrawability_delay: 2` param doesn't seem to work for some reason, I'm still getting `ExitValidationError(Invalid(TooYoungToExit { current_epoch: Epoch(2), earliest_exit_epoch: Epoch(256) }))`. Does anybody know what I'm doing wrong?


### 2025-03-19

**jgm** 07:01
As per https://github.com/ethereum/consensus-specs/blob/dev/specs/electra/beacon-chain.md#modified-process_voluntary_exit the value you want to change here is `SHARD_COMMITTEE_PERIOD`

**mininny** 07:23
Hi team, I have question about the devnets. Is there a reason terraform/ansible in cloud server is used over kurtosis in kubernetes set up? I'm just curious what are some pros/cons that you guys considered.

**parithosh** 07:59
Usually the issues we find either need disk level access or manual tools/etc in order to debug the problems. That tends to be easier with tf/ansible, giving us more freedom in the bughunting as well as client devs just being more comfortable with binaries/docker rather than k8s. 

For some tools, like kurtosis-chaos, we can only use k8s - so that's more focussed on output of tests rather than performance. 

note that while it should be the same, we've never done a perf comparison between running via ansible and k8s


### 2025-03-20

**mininny** 03:32
I see, thank you! 🙂

**parithosh** 08:27
for your purpose, maybe quick iteration on kt + k8s might actually make sense. atleast worth trying out and i'd be curious as well 😄


### 2025-03-21

**jgm** 12:46
Bumping this, anyone from the EF able to respond, or point me in the right direction for the person to ask?

**parithosh** 12:49
I think <@199253896399421440> might be the person to take this on

**fredrik** 16:34
thanks for the ping <@199561711278227457> , will speak with <@144468805697929216> 🙂

**mininny** 16:54
By any chance, is there tooling for managing the p2p connection between execution clients in a devnet? I was thinking we could have a tool to use admin_addPeer to add peers to a node when it's struggling to connect to other peers

**parithosh** 17:22
i dont think we have one right now, but it would indeed be nice 🙂


### 2025-03-25

**mininny** 13:56
Is xatu not expected to work with fulu yet? I see that it uses https://github.com/attestantio/go-eth2-client which follows the beacon API. Since fulu changes aren't made yet, xatu won't work properly, right?

**barnabasbusa** 13:57
<@84562395988508672> ^

**mininny** 14:54
I was working on this over the weekend: https://github.com/testinprod-io/Peeroor and got it to roughly work. But I figured we could just easily set the nodes as staticpeers in CLI command...(one benefit would be peering without restarting the nodes) Would love to know if you think this would be worth finalizing for actual usage?

**parithosh** 15:04
This is awesome! 😄
did you already try this on all RPCs btw?

**mininny** 15:05
Like the execution client types?

**parithosh** 15:05
Yup

**mininny** 15:06
Not yet, I've just tested it with geth. But think I'll get to use it this week for other devnets 😆

**parithosh** 15:07
sounds great! we'd also likely use it if its working well 😄

**mininny** 15:09
Give me a week and I'll test it and add some finishing touches! 🙂


### 2025-03-26

**samcm** 00:17
Yeah none of the block/state processing will work yet, but all of the timing data is fork-agnostic and should be ok. Feel free to PM me regardless and I can have a look


### 2025-03-27

**jimmygchen** 06:55
Hey <@412614104222531604> , I think it would be really useful to add eleel (https://github.com/sigp/eleel) support to kurtosis ethereum package, so we could run more CL nodes locally without having to run the same number of ELs - has this been considered? (although there's a little task that needs to be done before this can happen https://github.com/sigp/eleel/issues/33)

**parithosh** 08:46
hmm are you thinking of this for peerDAS testing?

**barnabasbusa** 09:19
Im not sure if I'm sold on doing this tbh.

**barnabasbusa** 09:19
It really messes up the general 1:1 presumtion that we generally have

**jimmygchen** 09:22
Yes so we can run more CL nodes on a single machine for CL specific testing

**barnabasbusa** 09:23
Can you please create an issue on ethereum package

**barnabasbusa** 09:23
I'll think about how we could do this nicely

**barnabasbusa** 09:24
also issue 33 will be a blocker for sure

**jimmygchen** 09:24
I would still run devnet without it by default. And only use it when I want to run more CL nodes for some scenarios

**barnabasbusa** 09:24
thats def a pre-req for anything

**barnabasbusa** 09:24
would you wanna run just more BN  but 1 vc?

**barnabasbusa** 09:24
or 1:many:many ?

**barnabasbusa** 09:24
or 1:many:1?

**jimmygchen** 09:26
Hmm didn’t think about that. I think I’d still go with 1 CL: 1 VC so if things go wrong, it shows in Dora

**jimmygchen** 09:27
Yeah I think that’s fair. Eleel is def more useful for running tests on live networks where EL sync takes longer

**barnabasbusa** 09:27
```
It is suitable for monitoring and analytics but should not be used to run validators and will cause you to miss block proposals if you attempt this.
```

**barnabasbusa** 09:27
not worried about this?

**jimmygchen** 09:28
Oh yeah that’s a good point I forgot about this. It doesn’t have block production, will check with Michael if it’s on the roadmap

**barnabasbusa** 09:29
lol

**barnabasbusa** 09:29
We can still test eleel without block prod

**barnabasbusa** 09:29
and without vcs

**parithosh** 09:34
if its purely for cl testing, you could also just set really low ram/cpu limits on the EL and its basically "not there"


### 2025-04-04

**danceratopz** 07:29
Hive UI Improvements & Feedback


### 2025-04-08

**noonaut** 16:19
Hey everyone! I was trying to do some tests running kurtosis/ethereum-package with `electra_fork_epoch: 0` in the [lambda_consensus repo](https://github.com/lambdaclass/lambda_ethereum_consensus) and been having some issues with CLs stoping at launch (tested with various, Lighthouse/Lodestar/Teku/Besu). Moving to `electra_fork_epoch: 1` solves the issue but i wanted to try with an electra genesis. 

I'm testing a couple of things, like updating our fork of ethereum-package ([we are a couple of weeks behind main](https://github.com/lambdaclass/ethereum-package/compare/lecc-integration-electra...ethpandaops:ethereum-package:main), but wanted to ask here in the meantime because I saw this issue opened and thought it might be a known one: https://github.com/ethpandaops/ethereum-package/issues/911

BTW here is a kurtosis config with lighthouse:

```yaml
participants:
  - el_type: geth
    el_image: ethereum/client-go:v1.15.6
    cl_type: lighthouse
    cl_image: sigp/lighthouse:v7.0.0-beta.5
    count: 3
    validator_count: 32

additional_services:
  - tx_spammer
  - dora

network_params:
  electra_fork_epoch: 0
```

And the error:

```
Adding service with name 'cl-1-lighthouse-geth' and image 'sigp/lighthouse:v7.0.0-beta.5'
⣷   ████████████████████ Execution in progressERRO[2025-04-08T13:18:26-03:00] Unexpected error happened reading the stream. Client might have cancelled the stream
rpc error: code = Internal desc = grpc: error while marshaling: string field contains invalid UTF-8 
INFO[2025-04-08T13:18:27-03:00] ================================================== 
INFO[2025-04-08T13:18:27-03:00] ||          Created enclave: lambdanet          || 
INFO[2025-04-08T13:18:27-03:00] ================================================== 
```

**barnabasbusa** 17:04
can you check with the upstream repo? as we been testing with electra genesis for a while

**noonaut** 17:27
Awesome, then it's probably that, I'm testing in a moment

**noonaut** 17:43
Yes it worked! it was fixed throughout last weeks, thanks <@412614104222531604>!


### 2025-04-25

**danceratopz** 09:48
Running a Hive View Summary UI with Test History


### 2025-05-02

**robocopsgonemad** 13:46
anyone know of a kurtosis config that has a bit more at the application layer? lets say I wanted to spin up a dummy network that also had a couple apps on it, like uniswap or ens and all the corresponding UIs

**robocopsgonemad** 13:46
does anything like that exist?

**robocopsgonemad** 13:47
bonus points if it includes some basic mev searching and block building

**robocopsgonemad** 13:47
also - not married to kurtosis, if there is some other devops tool for spinning up a whole ecosystem, awesome

**robocopsgonemad** 13:49
so a kurtosis enclave, an ethpandaops tooling stack, deployment of app contracts and the corresponding UIs, an automated mev searcher, mev boost relays and buliders

**parithosh** 13:57
enable spamoor, setup the uniswap-swaps scenario, enable mev_type: flashbots,  profit??

https://github.com/ethpandaops/spamoor

**parithosh** 13:58
and if there are more apps you'd like, add them as scenarios or to the same one. The tool is agnostic to the app

**parithosh** 13:58
and spamoor already works in kurtosis

**robocopsgonemad** 14:01
my hero

**robocopsgonemad** 14:05
so maybe all i'd need to do is implement a frontrunner that works with the uniswap-swaps scenario?

**robocopsgonemad** 14:06
it's the "searching through the mempool" part that I need to make sure is being exercised, is spamoor the right tool for that?

**parithosh** 14:11
Yeah so spamoor will toss the txs in the mempool, you would have API access to the mempool, you can then configure your frontrunner to read the mempool and do whatever you need it to do. Does that sound like what you'd want? 

also you could use the port_publisher feature to make sure the ports are open to the entire localhost

**robocopsgonemad** 14:12
yes, it does sound like what i want. now i just need to find a frontrunner i don't need to write, thx


### 2025-05-03

**barnabasbusa** 17:51
if you actually enable spamoor and mev too, then spamoor will spam automatically erc 20 swaps only to rbuilder’s tx pool which is now set to be private

**barnabasbusa** 17:51
so there would be juicier transactions


### 2025-05-07

**robocopsgonemad** 11:44
i'll try it. will it sandwich them if I jack up the slippage on the uniswap-swaps scenario?

**barnabasbusa** 11:57
I think we need to hire a subway worker to get sandwiches

**inspector.butters** 11:58
eat fresh


### 2025-05-14

**juarce_yac** 17:07
Hi. I'm trying to use ethereum package to test my network locally (I was using anvil previously, but now I need access to a consensus client). 
When I try to run ethereum-package with a list of preloaded_contracts, I get the following error:
```
Creating genesis
There was an error executing Starlark code
An error occurred executing instruction (number 20) at github.com/ethpandaops/ethereum-package/src/prelaunch_data_generator/el_cl_genesis/el_cl_genesis_generator.star[64:26]:
  run_sh(name="run-generate-genesis", run="cp /opt/values.env /config/values.env && ./entrypoint.sh all && mkdir /network-configs && mv /data/metadata/* /network-configs/ && mv /data/parsed /network-configs/parsed", image="ethpandaops/ethereum-genesis-generator:4.1.0", files={"/opt": "genesis-el-cl-env-file"}, store=[StoreSpec(src="/network-configs/", name="el_cl_genesis_data"), StoreSpec(src="/network-configs/genesis_validators_root.txt", name="genesis_validators_root".... allocation for 0xafF0CA253b97e54440965855cec0A8a2E2399896\nAdding static premine wallets...\nAdditional contracts file: /opt/additional-contracts.json\nAdding additional contracts...\nApplying allocations to genesis files...\n/apps/el-gen/generate_genesis.sh: line 146: /usr/local/bin/jq: Argument list too long\n"

Error encountered running Starlark code.
```

It seems the list of preloaded contracts is too long.

My network params is available here (https://github.com/yetanotherco/aligned_layer/blob/1936-fixethereum_package-update-contracts-to-new-eigenlayer-version/network_params.yaml)

And you can run it using the following command:

```
kurtosis run --enclave aligned github.com/ethpandaops/ethereum-package --args-file network_params.yaml
```

Is there a way to fix this error?

**barnabasbusa** 17:50
Hi. I'm trying to use ethereum package


### 2025-05-19

**jameshe5018** 19:00
<@412614104222531604> for kurtosis what's the most up to date settings for mev_params?
```
mev_params:
  mock_mev_image: pawanjay176/rustic-builder:latest
  mev_boost_image: ethpandaops/mev-boost:ssz
```
i want to use regular not ssz

**barnabasbusa** 19:01
you wanna use with fulu?

**jameshe5018** 19:02
no just electra

**barnabasbusa** 19:03
https://github.com/ethpandaops/ethereum-package/blob/main/.github/tests/mev-pectra.yaml

**jameshe5018** 19:06
thank you, will try this out


### 2025-05-20

**jameshe5018** 14:19
<@412614104222531604> sorry for ping, probably a dumb question all of a sudden i broke kurtosis somehow ( i was trying to get lens to work with docker desktop) have you seen this error before?
> INFO[2025-05-19T16:51:00-05:00] No Kurtosis engine was found; attempting to start one... 
> INFO[2025-05-19T16:51:00-05:00] Starting the centralized logs components...  
> INFO[2025-05-19T16:51:00-05:00] Centralized logs components started.         
> INFO[2025-05-19T16:51:00-05:00] Reverse proxy started.                       
> INFO[2025-05-19T16:51:01-05:00] Loading docker auth from config file: /Users/james/.docker/config.json 
> Error:  An error occurred running the pre-validation-and-run function
>   Caused by: An error occurred creating a new Kurtosis engine client
>   Caused by: An error occurred starting the engine with the engine existence guarantor
>   Caused by: An error occurred guaranteeing that a Kurtosis engine is running
>   Caused by: An error occurred launching the engine server container
>   Caused by: An error occurred launching the engine server container with default version tag '1.8.0'
>   Caused by: An error occurred launching the engine server container
>   Caused by: An error occurred creating the engine using image 'kurtosistech/engine' with tag '1.8.0' and debug mode 'false'
>   Caused by: An error occurred creating Docker config storage.
>   Caused by: An error occurred creating  Docker config storage in volume.
>   Caused by: An error occurred getting all registries from Docker config: error executing credential helper 'docker-credential-desktop list': 
>   Caused by: exec: "docker-credential-desktop": executable file not found in $PATH

**barnabasbusa** 14:22
looks like you are not logged into dockerhub?

**jameshe5018** 14:28
hmm weird i am logged in , someone online said change the     "credsStore": "desktop", to    "credStore": "desktop", for docker/config.json no idea how that changed in the first place.
got me a little further

**jameshe5018** 14:50
do you guys use lens or some other tool outside of dockerdesktop + extensions to interact with the containers launched from kurtosis?

**jameshe5018** 14:51
I want to be able to see the logs side by side, i don't think docker desktop lets you do that

**parithosh** 14:55
We normally just use the docker cli 😛
Open two panes in your terminal and docker logs ... -f --tail=20 on both of them

**parithosh** 14:55
docker logs ... 2>&1 | grep "search term" to search through logs

**taku8797** 16:25
Hi all! 

I'm exploring using Kurtosis to deploy a single cl and el node pair on a google kubernetes engine. The idea is to have others also deploy their own single GKE node pairs and we can connect and peer up using loadbalancer services. 

The issue I'm having is that the genesis file created differs when I run the kurtosis command to create this setup on a gke using github.com/ethpandaops/ethereum-package. I have narrowed the difference being caused by the *timestamp* field that is inserted by the ethereum-genesis-generator. 

Is there a way to use an already existing genesis file when spinning up a network using kurtosis?

Thanks!

**barnabasbusa** 17:49
Can you paste your config file here that you are running.

**barnabasbusa** 17:49
We are not aware of any kubernetes bugs that would involve the timestamp fields

**barnabasbusa** 17:49
also which timestamp field is incorrect ?

**barnabasbusa** 17:50
The only supported method is currently to use a brand new network, an existing devnet (hosted by us), and existing testnet, like sepolia, hoodi or mainnet.

**taku8797** 18:08
<@412614104222531604> This is my kurtosis config file:
```
config-version: 2
should-send-metrics: true
kurtosis-clusters:
  docker:
    type: "docker"
  minikube:
    type: "kubernetes"
    config:
      kubernetes-cluster-name: "minikube"
      storage-class: "standard"
      enclave-size-in-megabytes: 10
  cloud:
    type: "kubernetes"
    config:
      kubernetes-cluster-name: "ethereum-cluster"
      storage-class: "standard"
      enclave-size-in-megabytes: 10000
```
And this is my network parameter file:
```
participants:
  - el_type: geth
    el_log_level: "trace"
    cl_type: lighthouse
    cl_log_level: "trace"
    count: 1
network_params:
  network_id: "9223372036854"
  prefunded_accounts: '{"0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266":{ "balance": "10000000ETH" }}'
additional_services:
  - dora
```

**taku8797** 18:16
Sorry the timestamp is in the genesis file so it is for the creation of the genesis block. The only way then for a new network spun by kurtosis to have the same genesis file as another network spun by kurtosis is if somehow I can specify the genesis file to use when I call `kurtosis run`. I'm not sure if this is possible?

**barnabasbusa** 18:26
no, not possible

**taku8797** 20:06
Alright thank you


### 2025-05-21

**jameshe5018** 22:30
<@412614104222531604> can I add tracing easily through the ethpandaops project? maybe not but thought i'd ask

**jameshe5018** 22:31
like open telemetry compatible

**jameshe5018** 22:38
maybe i just run the jaeger first then run kurtosis


### 2025-05-22

**samcm** 01:12
We don't have any otel/jaeger support atm (in either kurtosis, or our devnet stack) but we can add it if its useful?

**samcm** 01:12
@other clients - do you support tracing? 👀

**jameshe5018** 01:13
oh ok thanks sam, i will try doing it manually 🤔

**jameshe5018** 01:13
see if that works

**jameshe5018** 01:14
we had some rough regressions on our endpoints, i wonder if pandaops will do any tests against apis in the future

**barnabasbusa** 05:20
aren’t apis tested by spec tests?

**jameshe5018** 13:27
no, just tests the underlying business logic, there's also no performance regression tests as I can test

**jameshe5018** 14:05
we embarassingly missed releasing getPendingConsolidations twice

**prestonvanloon** 14:15
We are looking to see if it's feasible to use spectest data for integration testing of the API


### 2025-06-09

**mrkoberman** 10:41
Anyone here need to run kurtosis with sudo included on a Linux(NixOS) machine?


### 2025-06-10

**pk910** 09:15
you usually don't need to run kurtosis as root.
you might need to add your unprivileged user to the docker group to be able to launch docker containers.
ie. `sudo usermod -a -G docker <username>`


### 2025-06-20

**arnetheduck** 08:49
the thing you've all been waiting for! a (qt-based) GUI for making web3 JSON-RPC requests to your node: https://github.com/arnetheduck/nora-poc - in reality, it's a dummy project for prototyping some particular nim macros, but hey, it works and even runs on android should you need to check something on the go 🙂
[attachment: image.png]

**jameshe5018** 21:35
<@412614104222531604> this is possibly another niche case, for prysm we have a flag for adding beacon node fall back urls for rest endpoints, it looks something like --beacon-rest-api-provider=http://primary-beacon:5052,http://fallback-beacon:5052, is this something i can inject in kurtosis? it's a lot of manual wiring to make sure the validator client is deployed via docker compose + added to the right network to manually attempt to do this flag 
not sure if you have suggestions

**barnabasbusa** 22:02
would need to modify the ethereum package for this

**barnabasbusa** 22:02
but could probably be done in a few mins

**barnabasbusa** 22:03
happy to make you a pr if it’s a one off test on monday

**barnabasbusa** 22:03
if you want something more permanent I’ll have to take a deeper look


### 2025-06-21

**jameshe5018** 00:56
sounds good thanks!


### 2025-06-23

**jameshe5018** 14:06
following back up on this, i'll take a one off test if available 😅


### 2025-06-24

**mrkoberman** 12:36
That is already set. Not sure if it is because I am running on nixos and there is no kurtosis nixpackage so as first solution I just copied the kurtosis binary into PATH.


### 2025-07-01

**jameshe5018** 16:33
i ran into this today, was there some change for the snooper? ( i just used snooper_enabled: true)
```
Error while validating final environment of script
    Caused by: Failed fetching the required image 'ethpandaops/rpc-snooper:latest'.
    Caused by: An error occurred pulling image 'ethpandaops/rpc-snooper:latest'
 --- at /home/circleci/project/container-engine-lib/lib/backend_impls/metrics_reporting/metrics_reporting_kurtosis_backend.go:38 (MetricsReportingKurtosisBackend.FetchImage) ---
Caused by: An error occurred while fetching the architecture of the image
 --- at /home/circleci/project/container-engine-lib/lib/backend_impls/docker/docker_manager/docker_manager.go:1411 (DockerManager.FetchImage) ---
Caused by: an error occurred while running image inspect on image 'ethpandaops/rpc-snooper:latest'
 --- at /home/circleci/project/container-engine-lib/lib/backend_impls/docker/docker_manager/docker_manager.go:1774 (DockerManager.getImagePlatform) ---
Caused by: request returned Bad Gateway for API route and version http://%2Fvar%2Frun%2Fdocker.sock/v1.43/images/ethpandaops/rpc-snooper:latest/json, check if the server supports the requested API version
```

**jameshe5018** 20:05
<@412614104222531604> on kurtosis cli 1.10.1 and latest ethereum package , running into errors while running prysm stable , can you double check if it's working for you? i think it might be something messed up in the ethereum package based on https://github.com/ethpandaops/ethereum-package/pull/845 seems like some kind of regression

**barnabasbusa** 20:06
can you post your config yaml?

**jameshe5018** 20:06
i tried it with
```
participants:
  - el_type: geth
    cl_type: prysm
  - el_type: nethermind
    cl_type: prysm
```

**jameshe5018** 20:11
would be more strange if it's just my side erroring

**jameshe5018** 20:11
```
Adding service with name 'cl-1-prysm-geth' and image 'gcr.io/offchainlabs/prysm/beacon-chain:latest'
Service 'cl-1-prysm-geth' added with service UUID '2bc0107745f34095b69a38ea7fb82808'

Running 'GET' request on service 'cl-1-prysm-geth'
There was an error executing Starlark code 
An error occurred executing instruction (number 31) at github.com/ethpandaops/ethereum-package/src/cl/prysm/prysm_launcher.star[96:28]:
  request(service_name="cl-1-prysm-geth", recipe=GetHttpRequestRecipe(port_id="http", endpoint="/eth/v1/node/identity", extract={"enr": ".data.enr", "multiaddr": ".data.p2p_addresses[0]", "peer_id": ".data.peer_id"}))
  Caused by: An error occurred while getting service 'cl-1-prysm-geth'
  Caused by: An error occurred getting service '2bc0107745f34095b69a38ea7fb82808'
  Caused by: An error occurred getting user services in enclave '9e71d517695b47eebd36c5ef78e94990' using filters '&{Names:map[] UUIDs:map[2bc0107745f34095b69a38ea7fb82808:true] Statuses:map[]}'
  Caused by: An error occurred getting user services matching filters '&{Names:map[] UUIDs:map[2bc0107745f34095b69a38ea7fb82808:true] Statuses:map[]}'
  Caused by: An error occurred getting Kurtosis service objects from user service Docker resources
  Caused by: An error occurred getting IP & port info from container '/cl-1-prysm-geth--2bc0107745f34095b69a38ea7fb82808'
  Caused by: An error occurred getting public port spec for private port 'quic-discovery' with spec '13000/UDP' on container '/cl-1-prysm-geth--2bc0107745f34095b69a38ea7fb82808'
  Caused by: No host machine port binding was specified for Docker port '13000/udp' which corresponds to port spec with num '13000' and protocol 'UDP'

Error encountered running Starlark code.
```

**jameshe5018** 21:48
i hope it's some regression and not on my machine 😅 tried a lot of things today all seem to be erroring with kurtosis

**barnabasbusa** 22:03
seems like you might be targetting non main branch ?

**barnabasbusa** 22:03
How are you running it?

**barnabasbusa** 22:03
This config you posted with latest main branch is working just fine : `kt run github.com/ethpandaops/ethereum-package --args-file test.yaml --image-download always --verbosity detailed`


### 2025-07-02

**jameshe5018** 02:19
what kurtosis cli version are you running? is it 1.10.1?

**jameshe5018** 02:20
i ran it the same way 🤔 i run on a mac on the latest docker desktop i was running via kt run github.com/ethpandaops/ethereum-package  but was also trying to clone it runing it with kt run .

**jameshe5018** 02:45
i tried that as well still runing into issues no idea what i'm doing wrong

**barnabasbusa** 06:09
yes I’m on 1.10.1

**barnabasbusa** 09:31
do you run with --image-download always by any chance?

**jameshe5018** 13:43
yeah i've been running --image-download-always ( I only skip it if i build the image locally)
kurtosis clean -a && kurtosis run github.com/ethpandaops/ethereum-package --args-file=/Users/james/git/kurtosis/config6.yml --image-download always

**jameshe5018** 13:43
but for the simple setup just to test the stable release i add it

**barnabasbusa** 13:43
can you try to run on a diff machine?

**jameshe5018** 13:44
I just have this mac 😅 i can see if i can set it up on linux but it wouldn't be the same test


### 2025-07-10

**mrkoberman** 15:29
We build a k6 extension for load testing Ethereum RPC nodes. Gasper allows you to simulate multiple wallets sending transactions concurrently to measure node performance and reliability. https://github.com/MysteryForge/gasper.

With this extension, you have the full power of k6 at your fingertips, scripting, thresholds, metrics, and integrations, combined with purpose built tools to test Ethereum JSON-RPC APIs at scale.

Metrics are exported to InfluxDB and visualised in Grafana, so you can monitor performance using the tools you already know and trust.

**barnabasbusa** 15:55
We build a k6 extension for load testing


### 2025-07-15

**mrkoberman** 10:39
Hi, we have developed a svc to track mgs, tps and some other metrics(with more to come). This is the URL to the grafana dashboard if anyone find it useful. Cheers

https://blockspeed.mysteryforge.xyz/


### 2025-07-22

**radekkapka** 10:51
I reinstalled the kurtosis-cli and I am on version 1.10.2 now, but I can't start the engine
```
Error:  An error occurred running the pre-validation-and-run function
  Caused by: An error occurred creating a new Kurtosis engine client
  Caused by: An error occurred starting the engine with the engine existence guarantor
  Caused by: An error occurred guaranteeing that a Kurtosis engine is running
  Caused by: An error occurred launching the engine server container
  Caused by: An error occurred launching the engine server container with default version tag '1.10.2'
  Caused by: An error occurred launching the engine server container
  Caused by: An error occurred creating the engine using image 'kurtosistech/engine' with tag '1.10.2' and debug mode 'false'
  Caused by: An error occurred attempting to create logging components for engine with GUID '291229edcd104b21a189b7f26ed1645c' in Docker network with network id 'e6785646b8f004f8b6f6d52bb7888d348877b467a836bc77ac67c3e06b6a20c9'.
  Caused by: An error occurred getting existing logs aggregator.
  Caused by: An error occurred getting the logs Aggregator object using container ID '7ac5ee8c9216850ae4ebbadf900f6e619d5d0a90cdf377e1120239555c23e8cf', labels 'map[com.kurtosistech.app-id:kurtosis com.kurtosistech.container-type:kurtosis-logs-aggregator]' and the status 'running'
  Caused by: An error occurred getting the logs collector container's private port specs from container '7ac5ee8c9216850ae4ebbadf900f6e619d5d0a90cdf377e1120239555c23e8cf' with labels: map[com.kurtosistech.app-id:kurtosis com.kurtosistech.container-type:kurtosis-logs-aggregator]
  Caused by: Expected to find port specs label 'com.kurtosistech.ports' but none was found
```

**parithosh** 10:53
can you make sure there are no running containers (use docker stop ....) and then try a docker system prune -a && docker volume prune -a? then kurtosis engine restart? this should be a clean slate

**radekkapka** 10:59
Unfortunately it didn't help. I also restarted my computer but I still see the same error

**parithosh** 10:59
cc <@412614104222531604> or <@394701976077860865> ? Jihoon also had issues with docker desktop yesterday. Orbstack worked for him tho (is also what bbusa and i use)

**barnabasbusa** 11:04
Yeah we saw these issues before

**radekkapka** 11:05
I am on Linux and I don't even have Docker Desktop installed (I think)

**radekkapka** 11:06
```
systemctl --user start docker-desktop
Failed to start docker-desktop.service: Unit docker-desktop.service not found.
```

**barnabasbusa** 11:08
whats your docker version?

**radekkapka** 11:27
26.1.3

**radekkapka** 11:30
I udated it to 28.1.1

**radekkapka** 11:30
but I still see the same error 😦

**barnabasbusa** 12:00
can you prune all images again, and see if you can remove any leftover random docker networks?

**barnabasbusa** 12:00
and stop kurtosis engine first

**tedinho.** 12:17
Hey, can you try the steps outlined in this issue, seems to be the same error: https://github.com/kurtosis-tech/kurtosis/issues/2709#issuecomment-2866494635

**radekkapka** 12:21
Thank you <@394701976077860865> , running `docker container stop kurtosis-logs-aggregator` followed by `docker container rm kurtosis-logs-aggregator` fixed the problem


### 2025-07-28

**killari.** 12:13
not sure if this is the right channel. But this site seems to be down https://hivetests.ethdevops.io/ ?

**killari.** 12:16
the link is here: <https://github.com/ethereum/hive> I guess the link should be <https://hive.ethpandaops.io>

**parithosh** 12:31
^ Yup we've migrated the hive instances all into hive.ethpandaops.io, can update the repo


### 2025-08-01

**.fjl** 10:19
btw, where are the test definitions for hive.ethpandaops.io maintained?

**.fjl** 10:19
I noticed yesterday it's running the sync suite totally wrong

**parithosh** 10:28
should be running via this CI: https://github.com/ethpandaops/hive-tests/actions/workflows/generic.yaml

Results are pushed to s3 and then picked up by the website

**.fjl** 10:31
ahh I see how this is set up

**.fjl** 10:31
it generates the runs via matrix

**.fjl** 10:31
that doesn't really work for the sync test because it needs to be run with all the clients

**.fjl** 10:31
the sync test suite itself will generate test runs for each EL client combination


### 2025-08-04

**robocopsgonemad** 15:47
has anyone developed a good CLAUDE.md for building kurtosis enclaves? I'm gonna vibe up a test stack for encrypted mempool prototyping


### 2025-08-06

**usmans.info** 02:04
<@199561711278227457> <@412614104222531604> Can you point me in right direction please, how can I specify my own Besu log configuration file in the kurtosis configuration? Here is the snippet of my configuration, I am unable to figure out how to use/specify an external logging file for Besu:
```
participants_matrix:
  el:
   - el_type: geth
     el_image: ethereum/client-go:latest
   - el_type: besu
     el_image: hyperledger/besu:develop
     el_log_level: "warn"
     el_extra_env_vars: {"BESU_XENABLE_EXTRA_DEBUG_TRACERS": "true"}
  cl:
   - cl_type: teku
     cl_image: consensys/teku:develop
     count: 1

network_params:
  preset: minimal
```

**barnabasbusa** 07:20
you can mount an extra configuration file using [el_extra_mounts](https://github.com/ethpandaops/ethereum-package/blob/main/README.md?plain=1#L201)

**usmans.info** 11:04
Thanks mate, that is super helpful. While we are at it, is there a way to deploy changed el_image without doing `kurtosis clean -a`? i.e. I build my besu image and I would simply like to redeploy the changed image instead of bringing the whole network down and bring it up again.

**barnabasbusa** 11:22
Yes just change the image name and rerun targeting the same enclave name as before

**barnabasbusa** 11:23
—enclave yourenclave

**barnabasbusa** 11:26
just make sure you’re using a different local name, like besulocal1
then besulocal2


### 2025-08-18

**nimbuu** 13:36
has anyone successfully self hosted kurtosis, it seems really difficult, the script mentioned on the docs leads gets this error everytime "Cannot reach the enclave manager backend - is the Enclave Manager API running and accessible?"


### 2025-08-20

**jameshe5018** 15:42
<@84562395988508672> just wondering do we have anything to see a force graph of peer/subnet connections? 😅  just for educational purposes and testing (clients might not have the required endpoints for such a tool, but thought i'd ask)


### 2025-08-26

**jameshe5018** 21:12
```
participants_matrix:
  el:
    - el_type: geth
      el_image: ethpandaops/geth:fusaka-devnet-3
  cl:
    - cl_type: prysm
      supernode: true
      count: 2
      cl_image: gcr.io/offchainlabs/prysm/beacon-chain:latest
      cl_extra_params: [--minimal-config=true]
      use_separate_vc: true
      use_remote_signer: true
      remote_signer_type: "web3signer"
      remote_signer_image: "consensys/web3signer:develop"
      vc_image: gcr.io/offchainlabs/prysm/validator:latest
      vc_extra_params: [--minimal-config=true]
```
<@412614104222531604> is use_remote_signer no longer an option? 🤔

**jameshe5018** 21:13
oh wait maybe it's not a cl option for participants_matrix

**barnabasbusa** 21:42
Yeah maybe a matrix only limitation try just participant plz

**barnabasbusa** 21:42
and raise an issue for the matrix


### 2025-08-28

**tbenr** 10:27
this morning kurtosis is giving me this

```
INFO[2025-08-28T12:26:05+02:00] Enclave 'lbr' created successfully
There was an error interpreting Starlark code
Evaluation error: module has no .get_cluster_type field or method
        at [github.com/ethpandaops/ethereum-package/main.star:105:28]: run

Error encountered running Starlark code.
```
i tried engine restart, nothing. Any clue?

**tbenr** 10:29
nothing changed since yesterday.. same scenario file

**tbenr** 10:34
oh i think it is due to https://github.com/ethpandaops/ethereum-package/pull/1162

**tbenr** 10:40
ok it was a kurtosis version issue


### 2025-09-01

**nimbuu** 11:22
does assertoor has any issue with network_params: preset: minimal ???


### 2025-09-02

**barnabasbusa** 07:48
shouldn't.


### 2025-09-03

**tbenr** 11:11
while figuring out the recent reth mainnet issue I come across this problem on dora mainnet: https://light-mainnet.beaconcha.in/slot/12496298


### 2025-09-06

**rocknet** 14:35
Is anyone else getting 400 responses from Cloudflare for rpc.hoodi.ethpandaops.io?  I get these response headers:
Nel: "report_to":"cf-nel","success_fraction":0.0,"max_age":604800}
Report-To: {"group":"cf-nel","max_age":604800,"endpoints":[{"url":"https://a.nel.cloudflare.com/report/v4?s=2q4D2CNxwGyFS8KmheNpBc47bpYk%2B1D3mlB6WGeSh%2FWNobiDm6SMd2bIa49Iqy7CzW38kJiDvWAEeePb9L1XboPMkcFj0AhwePLthZ8botU6MjUIvQ%3D%3D"}]}

AI says it means it was blocked at the edge and may be a misconfiguration at cloudflare?

I'm using Brave at https://app.safe.protofire.io/new-safe/create to try to create a safe on Hoodi


### 2025-09-08

**barnabasbusa** 07:16
Is anyone else getting 400 responses


### 2025-09-10

**.dimitris** 16:32
Heya,

I'm using the kurtosis `ethereum-package` to run my own devnet between my friends, but I'm having trouble with accessing `blockscout` externally.
The enclave runs, dora shows that the blockchain is healthy and we can connect to it just fine through 3 separate geth instances and their RPC endpoints.

However, when we try to access Blockscout's port (via `http://server-ip:3000`), a lot of Content Security Policy errors come up, and blockscout fails to load data. Anything that can be done to modify how blockscout works inside the enclave's services? Anyone that has ran into CSP problems before, when serving the devnet publicly and trying to access blockscout remotely?


### 2025-09-11

**radekkapka** 12:30
Can anyone give me some tips on how to add a custom process to Kurtosis? Do I need to clone and modify `ethereum-package`? I want to run a very simple HTTP server that can be configured with a few flags

**parithosh** 13:56
yeah you'd need to clone and modify ethereum-package, you can run your local mods by doing `kurtosis run . --args-file=...` and it'll use the local changes. Note we already have `apache` for basic file sharing.

**pk910** 13:57
blockscout consists of multiple service containers. The one you're looking at is the api container (which exports port 4000).
To see the frontend, you'll need to use the frontend container which usually exports port 3000:
```
========================================== User Services ==========================================
UUID           Name                                             Ports                                                  Status
cb069eb93ae9   blockscout                                       http: 4000/tcp -> http://127.0.0.1:32810               RUNNING
0ffcd44a4089   blockscout-frontend                              http: 3000/tcp -> http://127.0.0.1:3000                RUNNING
```

**.dimitris** 14:02
Am I misreading something from your post? It's port `3000` that I'm trying to access it from (from a non-local machine) and it's not showing anything useful because it fails to load data, console shows a lot of CSP errors. Should I be trying from 4000?

**.dimitris** 14:05
I've left an issue about it on the repo too, if a visual helps. 

https://github.com/ethpandaops/ethereum-package/issues/1182


### 2025-09-19

**hopinheimer** 19:03
hey <@&1416139337179074590> ! I had a small request for feature. I'm currently work on setting up LH VC to have parallel streams from multiple BNs. I did tried to use `use_separated_vc` and pass endpoints to other BNs in the network it did not work. am I doing something wrong and can achieve this or it would be a nice feature to have

**parithosh** 20:19
Are you doing this in kurtosis or elsewhere? If it’s kurtosis, can you give us a example

**barnabasbusa** 20:37
it’s not something kurtosis supports out of the box. use separate vc is meant for teku and nimbus that by default have a vc process baked into their beacon


### 2025-09-20

**hopinheimer** 14:20
Ohh yess in kurtosis. Using the ethereum-package.

**hopinheimer** 14:21
Ahh I see gotchya! Is there a possibility this might be implemented in the future? I’m currently just running it on the holesky nodes to test rn

**barnabasbusa** 14:56
can you pls create an issue on the ethereum package repo?

**barnabasbusa** 14:57
I think it should be easy enough to implement

**hopinheimer** 14:58
Yeah I can do that

**hopinheimer** 15:03
https://github.com/ethpandaops/ethereum-package/issues/649

I found an issue tracking the same


### 2025-09-22

**barnabasbusa** 09:26
Ah right

**barnabasbusa** 09:26
I'll try to get a PR up for this soon

**barnabasbusa** 09:32
https://github.com/ethpandaops/ethereum-package/pull/1189

**sendmoodz** 16:54
<@425274498732916736> what's the typical timing w evmone releases relative to forks? we are planning to use clz in our next protocol version which we would like to go into audit/code freeze in mid october so it would be great to have a solidity release by oct 10

**sendmoodz** 16:55
re https://github.com/argotorg/solidity/issues/16118#issuecomment-3304469974

**chfast** 17:50
You should talk with Argot about it. All I can say from my side is that evmone doesn't have proper maintainers in this moment.

**sendmoodz** 19:22
but the change is already implemented. isn't triggering a release on some kind of automation?

**chfast** 19:24
Not fully.


### 2025-09-23

**hopinheimer** 01:28
thank you!!

**barnabasbusa** 07:50
let me know if this impl works for you.


### 2025-10-15

**kyriakos.c1_91872** 12:15
👋 I have some questions regarding https://github.com/ethpandaops/ethereum-package, is this the right place to ask ?

**parithosh** 15:20
👋 I have some questions regarding https


### 2025-10-20

**charlie_mack** 10:28
Hey <@&1416139337179074590>. I'm a late comer for this years EPF and am only just getting around to working on a project. The [state growth spammer](https://github.com/ethpandaops/tooling-wishlist/blob/master/open-ideas/state-growth-spammer.md) sounds super interesting. To your knowledge is anyone working on this at the moment?

**parithosh** 11:56
Hey! Yeah <@703742742135570499> has worked on a few of those scenarios and we use them on perf-devnet-2 to bloat the state 🙂

**cperezz.eth** 13:27
I suggest to either look to:
https://github.com/ethpandaops/spamoor/pull/72
https://github.com/ethereum/execution-spec-tests/pull/2256

More updates in: https://cperezz.github.io/bloatnet-website/logbook.html


### 2025-10-21

**charlie_mack** 07:23
I suggest to either look to:


### 2025-10-23

**stefa2k.eth** 15:41
test <@199561711278227457>

**stefa2k.eth** 15:42
Hi all,

I'm Stefan from RockLogic/StereumLabs and we're launching StereumLabs today for private early access. StereumLabs provides neutral Ethereum client & server analytics.

We'd love to onboard Ethereum client teams first and give you early access to metrics and dashboards. You can also import your own Grafana Dashboards and run them on our dataset.

Current scope:
- Mainnet metrics for all EC/CC combinations (except Ethrex, coming in the next days)
- Dashboards designed by MigaLabs <@478543974156730369> coming soon
- Next: PeerDAS node-type comparisons and multi-version runs to study client behavior over time

Access is at no cost for Ethereum client teams - normal terms of service apply.

I hope to have caught your interest! To get access head down to https://stereumlabs.com/ and request early access after creating an account! We'll get you onboarded quickly.

Huge thanks to both <@199561711278227457> for helping us out and the Ethereum Foundation for supporting us with a grant!


### 2025-10-29

**stefa2k.eth** 09:40
<@466006586477772831> we got your early access request but I think there was a typo in the email address. Let me know if you received my email for unlocking 🙏

**jimmygchen** 09:55
Got it, thanks <@400651184186327060>


### 2025-11-05

**stefa2k.eth** 16:40
<@802137197410123776> 👋 👆


### 2025-11-21

**tbenr** 20:26
I noticed FULU is not present but BPOs are (https://light-mainnet.beaconcha.in/)
cc <@808969530608451584>
[attachment: image.png]

**tbenr** 20:26
is it expected? 🙂

**pk910** 20:28
Well, not right, but explainable:
https://light-mainnet.beaconcha.in/clients/consensus?o=index
dora took the spect from node2, which isn't updated yet 😄

**pk910** 20:30
dora doesn't have logic to use the "most used" spec values.  It just uses the spec from whatever node serves it fist during startup

**pk910** 20:32
fixed by restarting it 🙂   but yea,  good call, I need to fix it at some point to use the "majority spec values"

**tbenr** 20:36
oh I see. ok good 🙂


### 2025-12-02

**not.rithik** 05:26
Hi, I'm a student with a background in formal verification and protocol architecture. I came across https://security.ethereum.org/wishlist and I'd like to try my hand at writing a differential llm based testing tool.

**not.rithik** 05:27
Would anyone have any suggestions on which EL/CL implementation specs I can test it on? Something that hasn't had a lot of testing gone into it would be ideal to test the tool

**not.rithik** 05:28
If this is the wrong channel to be asking this question, please let me know - I'll ask in <#910910348922589184> or <#753271902520213625> if those are the appropriate channels

**alex.vlasov** 16:36
Hey <@264490359541858304> 
there is a number of execution/consensus clients: https://clientdiversity.org/#clients . Some of them have pre-alpha | alpha | beta status, so are not as well tested as stable ones. Additionally, there are standalone EVM or consensus implementations, which might be of interest too. Two examples are: https://github.com/ipsilon/evmone and https://github.com/protolambda/zrnt. There are multiple research implementations too.
The specs themselves can be found here: https://github.com/ethereum/execution-specs and https://github.com/ethereum/consensus-specs

In my opinion, in the context of an LLM tool, a particular choice of implementation should not be very relevant, as LLMs should be able to adapt, provided with a reasonable guidance from user.
Of course, to simplify initial efforts, it makes sense to focus on a particular aspect of the EL or CL spec (e.g. in the case of CL that can be fork choice, state transition, etc). From the "testedness" point of view, it makes sense to focus on the recent protocol changes (e.g. gloas, fulu, electra for EL and amsterdam, osaka, prague in case of EL), which hasn't yet received extensive testing. So, it might be the best to combine both approaches, e.g. compare `fork choice` changes introduced in the `gloas` CL update.

**alex.vlasov** 16:46
Additionally, both consensus and execution specs are executable and written in Python, Therefore, it might be reasonable to diff test the EL/CL executable specs vs EL/CL implementations:
- CL/EL specs are simpler and easier to work with than production-oriented implementations
- Python is a very popular language, so there should be less problems from LLM perspective.


### 2025-12-03

**not.rithik** 04:18
Thanks for pointing me towards these. I'll take a look at them all later this week!


### 2025-12-09

**greystroke** 01:37
https://exblob.figtracer.com/
A cool tool to monitor blobs


### 2025-12-13

**figtracer** 01:09
appreciate it! 🙏

it has progressed quite a bit since then

**greystroke** 01:10
It not my tool,  I'm just sharing it

**figtracer** 01:12
i made it 😅 i’ve updated it quite a bit since then, a lot more features coming soon

**greystroke** 01:12
Lol, sorry.  I didn't want to seem to be taking credit for it.

**figtracer** 01:13
noo, i didn’t take it that way; it’s for the community. the folks at Reth made it happen

**not.rithik** 21:43
Thanks for sharing these links. I've been reading through fork choice changes in gloas as well as flashbots mev and ePBS to understand how the consensus mechanism here works. It is quite a bit to digest! Once I'm done getting a better understanding of how this worked previously vs how the fork choice works after the gloas update, I'll test the nimbus client against one of the others. Once that's done, I'll diff test with more clients 😄 I'll drop a reply here if I find any differences in implementation that leads to different behavior between clients, and a little more about the approach I'm taking to generate the tests


### 2025-12-15

**alex.vlasov** 09:33
Nice plan!
We have been working on generating tests for fork choice/ePBS too (though w/o LLMs at the moment).
If you are interested we can schedule a zoom to discuss our approaches.

**not.rithik** 11:11
Awesome! Can you give me this week so I can spend more time studying the current mechanisms in depth? Once I have a solid understanding, I'd love to schedule a call :D

**alex.vlasov** 18:16
Sure! Take your time.


### 2025-12-22

**not.rithik** 01:41
Hey, I think I've done all the reading I needed to and now I can start testing. Would you like to meet on Thursday/Friday? Also do let me know your timezone so we can coordinate the meeting. Mine is IST (UTC + 5 30)

**alex.vlasov** 13:50
Hey, can we meet on Thursday? My Time Zone is GST (UTC + 4:00), pretty close.

**not.rithik** 19:28
Yes sure that works


### 2025-12-23

**alex.vlasov** 06:57
replied privately


### 2026-01-01

**cperezz.eth** 11:59
If anyone is looking for a fun afternoon and HAS AN NVIDIA GPU (or one that supports CUDA). 

I created https://github.com/CPerezz/worst_case_miner/blob/master/src/cuda_miner.rs to mine deep branches within the MPT to run some tests within bloatnet.

And I can't test the cuda miner as I lack a GPU. So if anyone wants to take the task of testing it works, I'd be really cool.

cc: <@267659707697594368> <@1116017667774611496> maybe you want to take a chance (since you expressed interest on stateful tests?)

**brycehytan** 12:41
worst_case_miner/src/cuda_miner.rs at ma...

**brycehytan** 12:52
Hi <@199561711278227457> 

I was going through the tooling wishlist here and chanced upon this idea https://github.com/ethpandaops/tooling-wishlist/blob/master/open-ideas/txpool-viz.md 

> Note: This task is currently being worked on, please reach out for more details.
May I ask who I can reach out to for more details?

I'm also open to other other recent ideas that are higher in the priority list. Thank you!


### 2026-01-12

**kyriakos.c1_91872** 13:10
👋 has anyone tried deploying Xatu using [redpanda](https://github.com/redpanda-data/redpanda)  instead of Kafka?


### 2026-01-14

**samcm** 00:04
👋 has anyone tried deploying Xatu using

**nimbuu** 08:47
hola 👋 is it possible to load additional tests from a local file for assertoor, will `assertoor_params`  work for with local yaml files??


### 2026-01-23

**0w3n6325** 15:31
<@&1416139337179074590> Hi, I work on the titanrelay. I'm trying to research ways that we can improve block propagation. Quite a lot of blocks on mainnet are first gossiped onto the network from our nodes.

Could someone hook me up with access to the Xatu clickhouse so I can measure how long it takes for nodes to receive our blocks?

**parithosh** 18:36
Yeah <@84562395988508672> or <@763914540378226719> can help out there


### 2026-02-09

**sambhavjain6766** 14:08
Hey <@&1416139337179074590>, I was exploring the tooling wishlist and have started exploring the debugger agent. I had a questions regarding the implementation:
Should this be implemented specifically as for Claude code or as a more generic MCP service that any AI model can integrate with? Also like we are supposed  use the existing skills present and follow the same pattern as in ai cookbook if we are making it as a claude code only


### 2026-02-11

**rodiazet** 10:35
Question about topping up a validator. I topped up my validator using https://launchpad.ethereum.org/en/top-up , and I have a question. The fields `signature` and  `withdrawal_credentials` in the `DepositEvent` are empty. Reviewing other similar transactions like this one i.e. https://beaconcha.in/tx/0xb1494f433a63666ef42a5643d2f214ea509e222c7bf62f4769706657f0dd2312#events , which also tops up existing validator deposit, it has these fields non-empty. Did I do something wrong or the top-up page does something different or maybe it's ok and the the deposit will be added, to the validator's deposit, when it will be fully processed?

**barnabasbusa** 10:54
Question about topping up a validator. I


### 2026-02-13

**macfarla** 01:19
Q for <@&1416139337179074590> re snooper - we have noticed that logs get very large, especially with getBlobs responses - is there any config settings to turn down the volume? 
request meta data and key data like block hash is generally the useful bit... e.g. understanding the pattern of requests and which block they relate to.
Probably quite rare we need the full block body/blob data

**samcm** 01:30
Q for @ethpandaops re snooper - we


### 2026-02-28

**sambhavjain6766** 17:28
Hey <@&1416139337179074590> <@199561711278227457> following up on my earlier question on the debugger agent 
I have started working on it and i am currently working on it to build it as a mcp server 

Also prepared an initial approach outlining the architecture and tooling approach https://www.notion.so/Debugging-Agent-Architecture-and-Tools-2faa862238e980ab83b8e8cf847e4c89

if someone is working on this i would be very happy to collaborate or i am moving forward with the approach , Any feedback would mean a lot


### 2026-03-03

**parithosh** 11:29
Hey! We decided to take this on ourselves, we're gonna be doing a sprint on it. You can see the first bits here:
https://github.com/ethpandaops/ethereum-package/pull/1326
https://github.com/ethpandaops/mcp/blob/master/runbooks/debug_devnet.md

So we're doing skills + plugins for tackling tool use. The approach seems to be very token efficient. We're going to try building more complicated things on top as we improve confidence.


### 2026-03-05

**sambhavjain6766** 11:07
Got it checking this out 
Are other ideas in tooling wishilist also taken or can i work on grafana client dashboards or minimum validator participation

**parithosh** 11:17
client dashboards is still open. i dunno if minimum validator participation is something anyone new to the protocol can take on without significant reading into.

**sambhavjain6766** 11:45
got it , will focus on client dashboards


### 2026-04-08

**omerfirmak** 12:30
hey everyone, quick question. Is there an actively-maintained-evm-only benchmarking framework out there?


### 2026-04-09

**kyriakos.c1_91872** 00:28
👋 after a long break I managed to get back to actually deploying xatu inhouse... I've made some good progress but I think I've done _something_ wrong 🙂 

Most of the tables are populated in clickhouse, apart from the libp2p_... ones. My new best friend (claude) says there used to be a cl-mimicry command that was generating the data used to populate those tables, but that's no longer there. 

I picked up on that and found that the command was removed at 1e7e750e8ad8f12704c30c86dbef1c49b864483a "Remove cl-mimicry command (clmimicry is now just a wrapper package for tysm)". I went looking for tysm in the ethpandaops github org with little luck so far. Can you please point me to the right repo ? Is there an alternative way to get p2p data in clickhouse?

**samcm** 01:40
👋 after a long break I managed to get


### 2026-04-23

**certifiedcryp** 08:23
Really interested in this… currently also in between tpm go tools & zig


### 2026-06-24

**leolara** 10:09
The STEEL blog post on the testing method some of us worked on a while back is finally out: Specs as Models: Applying Category-Partition Testing to Ethereum's Consensus Layer. The writing and review took a while, so it is landing well after the work itself.

https://steel.ethereum.foundation/blog/2026-06-11_specs-as-models/

The idea in one line: the consensus specs are executable Python, so we read them as a formal model and enumerated the input scenarios of each function systematically. Every `assert` is a partition boundary. Every `if` a dimension of variation. From there we got a precise, auditable answer to a question we usually answer by intuition, "how complete are the tests for this function?"

**leolara** 10:10
What it produced when we applied it:

process_proposer_slashing: 25 distinct scenarios, 18 covered by the suite at the time (72%). The gaps became 20 new tests in PR [#4871](https://github.com/ethereum/consensus-specs/pull/4871), coverage up to 96%.
While documenting process_withdrawals for Gloas, the analysis surfaced a real spec defect: update_next_withdrawal_validator_index did not handle the BUILDER_INDEX_FLAG. It showed up during documentation, before any fuzzing or manual review (PR #4835).
The method held across three different function shapes: sequential validation, a multi-phase pipeline, and routing logic. The post also covers loop handling.
One part I found most useful: the partition tables can be handed to AI agents as a precise spec for test generation. That is what makes it scale across many functions during a fork.

A bit of history that I like. This method is old, and it used to be more automatic than what we did here. Dick and Faivre showed in 1993 how to take a formal spec in VDM, reduce its predicates to disjunctive normal form, and let a tool derive the partitions on its own. The catch was that the formal spec had to live separately from the code, the same cost that made eth2.0-dafny such a large effort. Python specs are executable, so they avoid that second model, and the partitioning falls back to people and AI doing it by hand. A formal and executable language like Lean 4 could in principle bring that automation back on a single source of truth. I have been exploring this on my own with an foundation in Lean 4 (Etheorem https://github.com/etheorem/etheorem), as a personal research interest.

The post is written so the method can be picked up and applied by anyone who wants it. The full procedure is there: the spec-doc step, the partition tables, and the worked examples.

Thanks to <@1019999229151821936> and <@547171287831805972> for the review and help.


### 2026-07-02

**junsong_eth** 04:38
https://github.com/ethpandaops/assertoor/pull/202

by any chance, can this PR be reviewed soon? I've been integrating assertoor with Prysm's legacy e2e tests, and the fix works well with my setups. Would be great if I can use the docker image from ethpandaops instead of my local one. Thanks!

cc. <@808969530608451584>


### 2026-07-04

**gbolahan** 16:10
Hey folks! After trying to contribute some state-diff and backfill PRs to Grandine and Lighthouse, I kept wishing I could do some interesting things to work with ERA/ERA1 archives. Most of the existing support lives inside client codebases or libraries, and I wanted something I could just `cargo install` and use.

So I built a standalone Rust toolkit called `brandon`. It can read, random-access, build, verify, and convert Ethereum ERA archives.

The v0.1 : if you ever need to quickly extract a block, strip receipts, or rebuild a stale index on an archive, it's a one-liner now:

```bash
brandon read mainnet-00000-5ec1ffb8.era1 --slot 42 --format raw -o block.bin
brandon convert strip file.era1 -o slim.era1 --strip-receipts
```

It's client-agnostic, and the library is designed to stay lightweight—the ERA1→ERA converter, for example, lets you bring your own SSZ library instead of forcing a particular consensus implementation.

Install with:

```bash
cargo install brandon
```

Repo: https://github.com/galadd/brandon

If anyone has ERA archives from Erigon, Caplin, or other clients lying around, I'd love to know if Brandon breaks on them or if there are edge cases I've missed.

(Long-term I'm aiming for an `ffmpeg`-style UX where you can do something like `brandon block 12345 --json`, but I'm trying to get the foundation solid first.)


### 2026-07-13

**nc1234** 06:47
<@&1416139337179074590> I don't know exactly who to ping but I am having a great time exploring xatu data with `panda`. It looks like some of the CBT tables on hoodi are not updating. I let AI summarize this:
```
Raw/gossip-derived tables are fine (fct_attestation_first_seen_chunked_50ms, fct_attestation_observation_by_node, fct_block_first_seen_by_node all current), so raw ingestion looks healthy — this looks like CBT transformation jobs stopped. Three clusters by last-data date (checked via max(slot/hour_start_date_time) per table):

Frozen since 2026-06-24 (18 tables — everything that depends on canonical-chain processing: correctness, duties, reorgs):
fct_attestation_correctness{,_canonical,_by_validator,_by_validator_canonical}, fct_attestation_first_seen_by_validator, fct_attestation_vote_correctness_by_validator{,_hourly}, fct_attestation_inclusion_delay_hourly, fct_attestation_liveness_by_entity, fct_attestation_participation_rate_hourly, fct_block_proposer{,_by_validator}, fct_block_proposal_status_hourly, fct_head_vote_correctness_rate_hourly, fct_missed_slot_rate_hourly, fct_reorg_hourly, fct_sync_committee_participation_by_validator{,_hourly}

Frozen since 2026-06-26 (13 tables — all EL/state: fct_execution_{gas_limit,gas_used,tps,transactions,receipt_size}_hourly, fct_contract_storage_*, fct_storage_slot_state_by_*, fct_opcode_*)

Older strays: fct_validator_balance{,_hourly} dead since 2026-04-13; fct_block_blob_first_seen_by_node since 2025-10-28; fct_storage_slot_state_with_expiry_* since 2025-10-29; fct_execution_state_size_hourly empty.
```
mainnet data is perfectly fine though. Is this something you guys are aware of?


### 2026-07-23

**junsong_eth** 15:23
I've just noticed `ethereum-package` is not populating `global_log_level` to Prysm VC. This [PR](https://github.com/ethpandaops/ethereum-package/pull/1454) should fix this issue and make my life much easier when playing with Prysm. Thanks!


### 2026-07-25

**01ahmad** 22:24
gmgm 🫡 I received a XATU code awhile back and am wondering if those are valid for Contributoor data sharing (https://ethpandaops.io/contribute-data/)

**01ahmad** 22:24
can't seem to find the old code so likely need a new token (otherwise would test directly)


### 2026-07-29

**savid** 21:33
Contribute Data | ethPandaOps


### 2026-09-25

**kedieo** 14:29
Hello, 

The OkContract team has just released an open-source compiler, **osolc**, a Solidity compiler written in Zig. (https://x.com/VitalikButerin/status/2103455209322320022?s=20) 

The main goal is to make Solidity builds significantly faster, while keeping compatibility with existing Solidity workflows.

Our builds:
10 min → 2 min
Incremental large changes: 700s → 99s

Would love to get some feedback 

https://github.com/okcontract/oksolc


## Thread: @ethpandaops I don't know exactly who


### 2026-07-13

**samcm** 06:47
Good to hear you're having a good time with Panda! 😄

**samcm** 06:48
Yeah hoodi is in a bit of a sad state, lemme see if i get improve things


## Thread: Contribute Data _ ethPandaOps


### 2026-07-29

**savid** 21:33
hey <@588026925008683231> you'll need to fill out the form and I'll set credentials up for you. If you have already filled it out DM me and i'll try and find your original application. thanks!


### 2026-08-01

**01ahmad** 15:44
hey got it <@181594452228308992>  - dm sent


### 2026-08-03

**01ahmad** 15:51
gmgm & ping <@181594452228308992> 🫡


### 2026-08-13

**01ahmad** 15:19
gmgm <@181594452228308992> anything I can do to help with this?

**01ahmad** 16:11
cc <@412614104222531604> <@808969530608451584> <@199561711278227457>


### 2026-08-17

**01ahmad** 15:41
gm guys cc <@199561711278227457> just following up from the earlier discussion in ACDT


### 2026-08-18

**barnabasbusa** 05:42
cc <@181594452228308992> <@84562395988508672>

**samcm** 05:44
<@588026925008683231> we've fixed the form (https://ethpandaops.io/contribute-data/), but there isn't any garauntees on when we'll be opening up more slots for contributoor atm. We usually do it in waves every few months

**01ahmad** 13:35
Ok cool thanks <@84562395988508672> - noted re: the slots tho are prior registrations not retained over time? Per my initial post, I was provided a slot awhile back under the XATU program but can't seem to find the code previously used.

**01ahmad** 13:38
Also considering the fix you mentioned, does that mean your team hasn't received the form submissions I've provided over the past couple of weeks?

**samcm** 14:12
Yeah thats correct 😅 sorry!

**01ahmad** 18:23
nw and copy that - resubmitted
[attachment: Screenshot_from_2026-08-18_13-22-27.png]


## Thread: Q for @ethpandaops re snooper - we


### 2026-02-13

**samcm** 01:30
I don't think there is, but we can add a flag pretty easily

**barnabasbusa** 06:24
agreed the time we spend on printing that raw json is too long. We should look into default truncating the getblob responses in the logs


### 2026-02-14

**samcm** 04:38
The time printing it doesn't really matter - its decoupled from the req/resp hotpath


## Thread: Question about topping up a validator. I


### 2026-02-11

**barnabasbusa** 10:54
yes, it should still be valid even if your signature and withdrawal_credentials are empty. Assuming you had a valid deposit before for that validator. 

Beaconchain is also showing this on their dashboard, if you click on dashboard/deposits and hover next to the validity field.
[attachment: Screenshot_2026-02-11_at_11.53.47.png]

**barnabasbusa** 10:54
also if you navigate to your specific top up deposit, it should be decoded for a successful beaconchain deposit with withdrawal cred 0x00..

**rodiazet** 11:04
Ok. Thanks. Yes my validator is already running and attesting about from a year now.


## Thread: 👋 after a long break I managed to get


### 2026-04-09

**samcm** 01:40
Heya <@1309183459582808086>, you're on the money so far! We removed cl-mimicry and use Tysm for most of that data now. Unfortunately Tysm is in a private repo atm because we use it for other testing purposes that can't be public

**samcm** 01:43
What tables in the libp2p section are you looking for exactly? We have a fork of lighthouse and teku which can hook in to the beacon_block, attestation, aggregate_and_proof, and data_column_sidecar data.  Unfortunately they don't support any of the lower level libp2p ones (like `ihave` etc.)

If that's all you're looking for, these are the repos:
https://github.com/ethpandaops/dimhouse
https://github.com/ethpandaops/temu

**kyriakos.c1_91872** 08:45
I'm not after something specific. I just did a spotcheck on the clickhouse UI to see if the system works and noticed that these tables are empty. 

I just want to be sure I didn't miss any components 🙂

