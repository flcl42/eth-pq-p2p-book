# #snap-sync

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2022-08-30

**djrtwo** 14:18
<@628018527470616606> can you give an intro? I'll pin the message

**lukaszrozmej** 14:20
Discussions about snap sync protocol, implementation details, improvement proposals, quirks https://github.com/ethereum/devp2p/blob/master/caps/snap.md

**robocopsgonemad** 14:30
snappy!

**danielethdev** 14:33
👋


### 2022-08-31

**jochembrouwer** 00:08
Hiya, I got a question about the internals of Geth's VerifyRangeProof of Trie.

https://github.com/ethereum/go-ethereum/blob/d10c28030944d1c32febba3f45ae8c175ab34063/trie/proof.go#L516

I am a bit confused by this case. What if I do a `GetAccountRange` request and the other node responds with only one key/value pair. I have requested left key X and right key Y. How do I know that whatever key Z gets reported, there are no trie items between X and Z? This is not included in the proof (right?). The only case I could see this work failsafe is when X === Y? (Or is there some internal conversion within the devp2p layer?) Thanks 🙂


### 2022-09-03

**danielethdev** 07:34
Question to the Geth team: on average how long does Snap Sync take on mainnet and how long the ranges phase and the healing phase?

**sky.cactus** 07:40
Does snap sync get you enough data to sync a consensus client off of?

**holiman** 07:42
No, el-data only. As for the other questions, will answer later

**holiman** 15:03
<@869907361085685780> I just synced a couple of azure nodes (IO isn't awesome on those). Without block download (because geth can sync with ancients intact from earlier), the account/storage snap download phase took on the order of 12 hours. 
```
synced=100.00% state=198.53GiB accounts=187,249,438@41.75GiB slots=765,336,548@152.83GiB codes=654,682@3.95GiB
```
The heal-phase depends heavily on 1) IO performance and 2) amount of peers. Too many peers overload the cli right now (we're working on it). For our more beefy aws-machines, we can usually do the whole thing in 12 hours. Can dig up some charts per phase for those later

**holiman** 15:05
> I have requested left key X and right key Y,  and the other node responds with only one key/value pair.

Then none of those keys existed, right? So you only got the account in between. And thus the proof needs to show that indeed, following the trie downwards towards X leads to a dead end, trie-path-wise. 

Did I misnunderstand the question?

**danielethdev** 15:25
So in case when the whole thing takes around 12h , do you know what is the ratio between the snap and the healing phase? I don't need precise numbers just some high level view.

**holiman** 15:29
Best case a few hours. Worst case never finishes 😦 it's that worst case we're working on improving now

**danielethdev** 16:21
Thanks. The charts would be very interesting. I've observed that our snap sync become less deterministic recently in terms of time.


### 2022-09-05

**jochembrouwer** 10:23
I have found this page at some point but cannot seem to find it again. Is there a page somewhere which explicitly defines what `P` and `B_32` is? (e.g. in https://github.com/ethereum/devp2p/blob/master/caps/snap.md#getaccountrange-0x00 -> `[reqID: P, rootHash: B_32, startingHash: B_32, limitHash: B_32, responseBytes: P]`)

**g11tech** 13:43
also a related question to this, if rootHash for e.g. has leading `00` bytes, like 0x000001222..., then can it be send like '0x01222'...? if its a full 32 bytes long, wouldn't it be better to strip off those zeros and save data bandwidth?

**holiman** 16:30
I'm sure there is, but I don't have a link. However, a B_32 is fixed-size 32 byte, so a hash. Whereas P is arbitrary size byte array

**holiman** 16:31
Why would a roothash ever have any significant number of leading zeros?

**holiman** 16:33
One network optimization to be aware ofz though, is 

> accBody: Account body in slim format

**holiman** 16:33
I.e: not in trie consensus format

**g11tech** 16:44
thanks! yes (<@508125616940515329>) realized that

**g11tech** 16:46
yea roothash is a bad example, account hashes (for e.g. in AccountRange/GetStorageRanges etc could have leading 00ss for syncing on range)

**g11tech** 16:46
but yes mostly unlikely there as well, as highly probable hash of something not having leading zeros

**g11tech** 16:47
so the real data would most likely not have it i guess

**holiman** 16:48
Also, let's not forget that the whole thing is snappy compressed too, so inefficiencies like repeated patterns are somewhat made moot by that

**g11tech** 16:49
ohh yes, that would compress it away! thanks <@211091239112671234> 🙏  for this

**holiman** 17:01
Syncing a OVH-cloud dedicated machine now, from scratch. 
** Account/slot + blocks **
```
Sep 05 16:36:54 orangina geth INFO [09-05|14:36:54.938] State sync in progress synced=0.46% state=928.60MiB accounts=987,692@197.46MiB slots=3,460,491@700.24MiB codes=9783@30.90MiB eta=-384.452ms
...
Sep 05 18:49:50 orangina geth INFO [09-05|16:49:50.639] State sync in progress synced=43.51% state=84.41GiB accounts=80,070,378@18.18GiB slots=320,709,853@64.37GiB codes=320,861@1.85GiB eta=2h52m35.845s
Sep 05 18:50:06 orangina geth INFO [09-05|16:50:06.364] Imported new block receipts              count=104  elapsed=249.467ms number=10,008,538 hash=4c2276..3d295e age=2y4mo1w   size=2.10MiB
...
Sep 05 21:54:56 orangina geth INFO [09-05|19:54:56.489] State sync in progress synced=79.83% state=155.63GiB accounts=147,158,882@33.36GiB slots=595,514,278@119.02GiB codes=542,235@3.24GiB eta=1h19m40.984s
...
Sep 06 00:47:10 orangina geth INFO [09-05|22:47:10.797] State sync in progress synced=100.00% state=198.65GiB accounts=184,202,366@41.79GiB slots=765,616,475@152.87GiB codes=658,358@3.99GiB eta=-3m14.052s
```
So it started at `16:34`and at `18:50` it had downloaded 10M blocks(+bodies), `84GiB` state, at an estimated `43%`. It's own estimate is that it will finish that phase roughly five hours after it started. 
It completed the account/slot parts at `00:47`, so in roughly `8h:13m`.


### 2022-09-06

**holiman** 06:24
** State heal phase **
```
Sep 06 03:31:59 orangina geth INFO [09-06|01:31:59.859] State heal in progress                   accounts=287,729@16.01MiB     slots=487,201@36.89MiB      codes=265@2.17MiB        nodes=2,788,627@756.36MiB pending=0
Sep 06 03:31:59 orangina geth INFO [09-06|01:31:59.885] Rebuilding state snapshot
Sep 06 03:31:59 orangina geth INFO [09-06|01:31:59.910] Resuming state snapshot generation root=bc64d4..fc1edd accounts=0 slots=0 storage=0.00B dangling=0 elapsed=18.838ms
```
The state-heal phase lasted between `00:47` and `03:31`, so a bit shy of `3 hours`. After that, it was done syncing. But the post-sync phase of generating the snapshot started. 
** Post-sync generation phase**

The state snapshot was done generating at `06:59`, after ~`3h 30m` of churning. 
```
Sep 06 06:59:01 orangina geth INFO [09-06|04:59:01.452] Generating state snapshot root=6d3e7e..6eac5d in=fff705..0f4ade at=7c4f29..298178 accounts=181,020,084 slots=780,146,452 storage=64.08GiB dangling=0 elapsed=3h27m1.560s eta=1.701s
Sep 06 06:59:02 orangina geth INFO [09-06|04:59:02.019] Generated state snapshot accounts=181,045,218 slots=780,171,462 storage=64.08GiB dangling=0 elapsed=3h27m2.127s
```

** TLDR; **

Zero to synced: `16:34` - `03:31` --`~11h`
Zero to serviceable as a sync source: `16:34`-`06:59`-- `~14h 30m`

**holiman** 06:27
The traffic pattern. The higher rates in the beginning is due to the block bodies. The hump-looking pattern is because leveldb needs to pause and do compaction, from time to time, which hogs the entire system.
[attachment: Screenshot_2022-09-06_at_08-25-59_Single_Geth_-_Grafana.png]

**holiman** 06:28
The actual content of the ingress traffic
[attachment: Screenshot_2022-09-06_at_08-28-09_Single_Geth_-_Grafana.png]


### 2022-09-16

**danielethdev** 13:32
Thanks for the charts.


### 2022-09-18

**g11tech** 07:29
<@211091239112671234> I have a Q, when we sync range lets say account range, and there is no data between origin and limit, would the proofs returned will have proof of absence for both origin and limit?

**holiman** 07:36
Yes

**g11tech** 07:37
and if there is not sufficient data between origin and limit (i.e. bytes is big enough), then proof of absense of limit will be there? (lets say limit key doesn't exist in the state)

**g11tech** 07:44
basically this is what the spec says: ```
The responding node is allowed to return less data than requested (own QoS limits), but the node must return at least one account. If no accounts exist between startingHash and limitHash, then the first (if any) account after limitHash must be provided.
```

**g11tech** 07:46
Doubt 1 ) so if there is no data between `startingHash` and `limitHash`, then it should give an account after `limitHash` + as well as proof of absense for `startingHash` ?  (assuming `startingHash` is not in the state)

**g11tech** 07:48
Doubt 2) If there is no data on/after `startingHash` i.e. last account in the state was before `startingHash`, we would get a proof of absense for `startingHash` as well as `limitHash`?

**g11tech** 07:49
Basically spec (https://github.com/ethereum/devp2p/blob/master/caps/snap.md) doesn't talk about proof of non existence for `limitHash`


### 2022-09-20

**g11tech** 08:09
^^^ <@211091239112671234>


### 2022-09-21

**g11tech** 07:31
any one has any idea on how the response will be for ending condition (no more accounts after startingHash)


### 2022-09-26

**holiman** 06:44
See https://github.com/ethereum/go-ethereum/blob/master/eth/protocols/snap/handler.go#L281. The `    for it.Next() {` will be false, so if the range is "too late" no accounts will be returned. Later on, we will add the proof for the request origin: 
```
    // Generate the Merkle proofs for the first and last account
    proof := light.NewNodeSet()
    if err := tr.Prove(req.Origin[:], 0, proof); err != nil {
```
As for the last: 
```
    if last != (common.Hash{}) {
        if err := tr.Prove(last[:], 0, proof); err != nil {
```
Since we never entered the for-loop. the `last` will be unset, and we will not add the proof for that one. 

TLDR: only one (exclusion-) proof  in the resposne, for the request.origin account

**holiman** 06:45
LMK if something is still unanswered

**g11tech** 19:54
thanks for the explanation <@211091239112671234> , but is still a sufficient proof to accept that there are no more accounts? I think the locally created merkle tree should be able to tell me that it has the rightmost branch (just for discussions sake we sync the merkle tree account leaves from left (0x0000...) to right (0xffff...)

**g11tech** 19:55
i just need to establish that this is my stopping condition for lets say account range fetcher

**holiman** 20:03
Well, if there's nothing to the right side of the range... Then the proof you've been given covers the entire remaining trie, doesn't it?

**holiman** 20:03
Trie is complete, no more hashes on the right side

**g11tech** 20:04
right, thats what i wanted to confirm in my understanding

**holiman** 20:04
So stuff the proofs on the left into a trie. Then shove in leafs, building up the internal nodes. And then calc the root.

**g11tech** 20:06
yes i should be able to acertain that i can build root from all accounts i have synced

**g11tech** 20:07
+ left proof

**g11tech** 20:09
in other words if i can build root from the left proof + accounts (lets say the last range request that returned the accounts)  without right proof, then the sync is done


### 2022-09-27

**holiman** 04:32
Nah.... It's not about completing sync, but verifying a trie subslice. You'll never complete a sync in this phase


### 2022-10-07

**jochembrouwer** 13:29
Hi all, I am wondering in what scenario one would need to use `GetTrieNodes` in snap sync. If you request bytecode, accounts or storage slots then you will get all the nodes which you should insert (which you can retrieve from the responesss since the proof has the rightmost value nodes). So I do not see how there could at any point be missing trie nodes (but there are, right, in the "state heal" process..?)

**mariusvanderwijden** 13:32
The snapshot moves out from under you in 15 mins. If sync takes longer, you need to piece multiple ones together. That‘s the healing part

**jochembrouwer** 14:06
I think I slightly get this point. But let's say we are (somewhat naively) only connecting to one peer to receive accounts linearly. Then indeed at some point we will have to change `rootHash`. However this is the point which I do not yet get: this would invalidate many trie nodes which I have currently. It would not be possible to just keep going linearly and if you reach the end of the trie keys (0xFFFF..FF), you start at the start (0x0000..00) again until you finally get all the trie nodes. I think I'm missing a key point of the snap sync here. I do dump the trie nodes which I generate when verifying range proofs into a trie, right..?

**mariusvanderwijden** 16:56
But that would require your peer to send you everything again. And in this Time the pivot could move again

**mariusvanderwijden** 16:56
Yes

**mariusvanderwijden** 16:57
Only smallish parts of the true are invalidated by moving the pivot so you start healing the true by only fetching these trie nodes with gettrienodes


### 2022-10-19

**holiman** 11:48
Getting _all_ the leaves for one trie-root in one large dump -- that was the essence of parity's warp-sync. It was impossible to verify until the whole thing was downloaded, and also the server-part had to pause the world to generate the dump, and it took longer than the dump-lifetime to actually generate it. So _ideally_ we would not pivot, but practically the pivoting + healing is what makes the protocol work


### 2023-01-17

**mjfh** 13:11
has `snap/1` support declined in general? i see lots of `geth` failed handling error messages (aka empty replies) with `mainnet` and `goerli` -- same with my `nimbus` test software

**mjfh** 13:12
is there a test net preferred for  running`snap/1`?

**mariusvanderwijden** 13:18
It shouldn't have, we still use snap/1, I think erigon might return empty replies, but geth should reply correctly

**mjfh** 13:33
odd ... but thanks


### 2023-09-19

**suburbandad_** 02:30
moving question to the right channel - do we have any test coverage for snap protocol outside of geth?

**suburbandad_** 03:03
I am implementing the remaining bits of the snap server protocol in besu from the snap.md protocol doc.  The thread from last year hits on pretty much exactly (some of) the questions I have

questions:
 * if there is nothing at start hash, limit hash, or any intervening accounts, what do we need to provide proofs for?  absence of start, limit, and presence of first account past the limit?
* if we have start hash but not limit hash, I would assume we provide proof of absence of limit hash, but the thread above seems to contradict that?  when exactly should we provide proof of absence?
* on the FF..FF range, do we just omit the first account past the limit in the response and expect the client to know there isn't anything left to download?

**suburbandad_** 03:10
is the presence of the first account past the limit just a convenience for the client so they know where to start the next range from... so no proof necessary for it ?  (and similarly not having it at the end of the FF..FF range can be forgiven since the client should know the keyspace is exhausted and not care about the next range)

**holiman** 07:42
I'll go through the questions, gimme some time.. Re testing, there is a tester implemented in geth, in `cmd/devp2p`. It is used by the hive-tests (`./devp2p rlpx snap-test`: https://github.com/ethereum/go-ethereum/blob/master/cmd/devp2p/rlpxcmd.go#L57). In order to test it, you need to feed the CUT with a chain of your choosing, and then the `devp2p` verifies that it can obtain it from the CUT.

**holiman** 07:44
For the questions, here is the relevant part in geth: https://github.com/ethereum/go-ethereum/blob/master/eth/protocols/snap/handler.go#L323

**holiman** 07:47
1. For question one, we add a proof for `req.Origin`, that is, the start hash. In this case, it will be a absence-proof. Then at L329, we detect that `last` is unset (no accounts added), and do _not_add another exclusion-proof for that. So afaict, there's only the exclusion-proof for the start-hash.

**holiman** 07:50
2. "we have start hash but not limit hash" -- not sure I follow. What do you mean by "have limit hash" -- we do not expect to ever land on _exactly_ the limit hash. You provide a proof of the last element that you saw fit to inlude. Ideally, that last element exceeded the `limit hash`.

**holiman** 07:51
3. Not sure I understand the question. Please clarify the ranges

**suburbandad_** 18:41
After talking with <@680337202521440470> a bit this morning, I have a better understanding and expectation about when and for what we are providing proofs.  

I wasn't sure if we should consider the out-of-range accountHash as the right side and provide a proof for it.  Just to be sure I am interpreting it correctly, it sounds like we do not provide proofs for accounts that are outside the requested range.  They are just there to signify an empty range and provide a shortcut to the next non-empty range.

Another bit of clarification, regarding storage range requests, am I reading this correctly that should we ignore start and limit hash when a storage range request has multiple account hashes?  Or should we honor start hash for the first account? 

https://github.com/ethereum/devp2p/blob/master/caps/snap.md?plain=1#L247-L250

**suburbandad_** 18:55
this is great, thanks.  geth noob question - can I supply an empty chain.rlp file or does it need to at least have the genesis block ?

**holiman** 19:00
Needs a genesis. I can give you a better usage example tomorrow

**holiman** 19:03
You are not interpreting correctly. If we deliver a range of accounts, [a,b,c,d], then we provide proof for d, even if it is outside of the range you requested. 

Reason is: we already dug it up from db, and you want it, so better to deliver it than throw away, only to serve some useless exclusion proof on the right-hand side

**holiman** 19:05
The proofs need to affix the left side, and the right side, of the slice of data. All internal nodes must be created by filling the trie with leafs.

**holiman** 19:06
(So you need to remove the right-side proofs of the left-hand proof and vice versa)

**holiman** 19:10
For the question about storage handling, I'll answer tomorrow when I'm by my laptop

**suburbandad_** 20:22
gotcha~~,  excepting the case you mentioned above when the range is empty where all we need is the left proof (of exclusion).~~


### 2023-09-20

**holiman** 06:06
Re the storage range requests. The start/limit concerns _only_ the first account. After the first account is served, ignore it for the remaining

**holiman** 06:07
Clarifying for other readers: I think the fact that we don't provide _two_ proofs for the empty range is an implementation detail -- we probably realized that the rhs and lhs proofs would contain the exact same nodes, so no point adding the same nodes one more time.


### 2023-09-25

**matkt0** 15:46
We have a question regarding the GetTrieNodes method. In implementing snapsync as a client, I started from my interpretation which seems to work but I would like to have a confirmation for the snapsync implementation as a server.

When you say "Partial paths (<32 bytes) should be compact encoded per the Ethereum wire protocol, full paths should be plain binary encoded."

When we receive trie node requests, we can have in the list of elements just a path which means that we will look for this element in the account trie but we can also have several elements and the first element will be the account path and then the path of the slots that we look for in the storage trie of the account.

**matkt0** 15:46
In the first case (case where we receive a path for the account trie). If the path is complete and we are therefore looking for an account whose leaf is really at the bottom of the tree. **So we should not compact encode the path but looking at the code it seems that we are always waiting for compact encoded pat**h https://github.com/ethereum/go-ethereum/blob/c3742a9ae0822e220868a04c62ecb93305e9ed57/eth/protocols/snap/handler.go#L513 

I'm also not sure to understand "plain binary encoded"

In the second case when we receive an accountPath then slots. I want to say that the accountPath is necessarily the accountHash ? and then it's necessarily slot paths compacted or not https://github.com/ethereum/go-ethereum/blob/c3742a9ae0822e220868a04c62ecb93305e9ed57/eth/protocols/snap/handler.go#L527



Am I right?

**suburbandad_** 15:58
Similarly, should we handle/expect that account slots for this message type might be full paths rather than partial paths?


### 2023-10-03

**suburbandad_** 02:52
<@211091239112671234> - any tips on using snap-test, like where am I going wrong here?

```
geth init --datadir ./geth geth-genesis.json
geth --datadir ./geth export chain.rlp
devp2p rlpx snap-test "enode://blah-blah-besu" chain.rlp geth-genesis.json
```

yields: `block at index 0 has wrong number 0`

**suburbandad_** 02:56
I did notice this during export, but wasn't sure it was a problem since it was just a snapshot warning:
`WARN [10-02|19:55:10.129] Failed to load snapshot                  err="missing or corrupted snapshot"`

**holiman** 05:27
Your second command there is wonky. Directly after init a new genesis, you ask it to export it's chain?? Should be `geth --datadir ./geth import chain.rlp`

**holiman** 10:51
And the import will exit, so you need to end it with e.g `geth --datadir ./geth --nodiscover`

**suburbandad_** 14:38
ok, so I need to full sync geth, dump the full chain data to a file, and then feed that back to snap-test?


### 2023-10-07

**holiman** 16:26
Sorry, didn't notice your reply. I will experiment and get back to you, I don't 100% recall how snap-test works


### 2023-10-08

**holiman** 17:00
No, the testcases are hardcoded to expect a specific chain, it checks that the responses contain exactly the accounts  /  proofs it expects. So in order to test besu, you need to make besu import the blocks and then point snap-test to it. We have a hive-test which does exactly this, so ideally that test would just pass

**holiman** 17:01
https://hivetests.ethdevops.io/suite.html?suiteid=1696153349-5fc711e3ab9c02568fcd45fb956bd219.json&suitename=snap#


### 2023-11-03

**suburbandad_** 19:59
<@211091239112671234> - I am trying to snap sync geth from besu, but I am consistently disconnecting with this error (which seems unrelated to snap): `not enough non-genesis headers delivered`

trying to get more detail, I have enabled a handful of trace level logs:
```
> debug.vmodule("downloader=5")
null
> debug.vmodule("snap=5")
null
> debug.vmodule("eth=5")
null
> debug.vmodule("p2p=5")
```

but I can't seem to get output for this peer debug log in skeleton.go:818 : 
`peer.log.Debug("Invalid non-genesis header count", "have", len(headers), "want", requestHeaders)`

where does that log line go and how can I enable it ?

**suburbandad_** 20:27
NVM - it seems the console session was stale.  Since the return is null when changing the logger it wasn't clear it wasn't issuing the log change.  After restarting geth console and re-issuing the log commands I am seeing the output.

**suburbandad_** 21:13
weird.  besu is defaulting to a maximum header response size of 192.  Are the max response sizes documented somewhere?  I notice we are capping block bodies at 128, receipts at 256, etc:
https://github.com/hyperledger/besu/blob/main/ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/EthProtocolConfiguration.java#L26-L34


### 2023-11-06

**holiman** 14:42
Here's what <@206016661470314496> had to day about it

> 
> When downloading headers, the only way to do it concurrently is to download fixed chunks, and then piece the chunks together
> Everything else we can just fill whatever's delivered based on the headr chain
> but with the header chain. itself, there;s nothing to map it onto
> so dynamic chunks would make the code very complex
> we retrieve 512 headers in one chunk
> We could retrieve less, but then sync gets slow due to latency issues 
> I don't remember how large a header is, but the idea is to try and have 256-512KB network packets
> downloader docs say a header is 500B
> so 500 headers == 256KB
> that seems like a sane default
> bodies and receipts are large, so capping them makes sense
> capping headers (at 192) makes a lot less sense imo

**suburbandad_** 17:03
seems reasonable, and it is not a big deal to bump Besu's max header limit.  It was just a surprising requirement.  I will check with folks who know more about the alternative consensus mechanism header sizes to see if the 192 limit is something to do with ibft or qbft.  

however, for the sake of testing the PR, I bumped to 512 and it seems to progress.  Geth is dropping besu with a handshake issue, but hopefully will have good results soon.


### 2023-11-11

**suburbandad_** 04:46
I am back and forth on one particular case with snap server - how should snap server respond to a single account partial storage range request that is empty?  e.g. accountHash X, range 0x10..00 -> 0x1f..ff.

It looks like geth drops this range request and would return an empty response.  https://github.com/ethereum/go-ethereum/blob/master/eth/protocols/snap/handler.go#L406C3-L450C22

But when besu mimics this behavior and returns no keys and no proofs for an empty single account range, the response is indistinguishable from the worldstate not being available.  So it gets retried over and over.

what is the right behavior here?

**suburbandad_** 17:26
when I send empty list of slots, geth logs:
```
{"err":"invalid proof, want hash e08bf15352f9d549a2a5030d3aae5399b275231ceeffa0184a316f390fb3938a, got 56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421","lvl":"warn","msg":"Storage slots failed proof"
```

when I send empty list of slots, and a proof of non-existence of the start hash, I get 
```{"err":"more entries available","lvl":"warn","msg":"Storage range failed proof"```

should snap server send the first slot after the range, similar to account range?


### 2023-11-12

**suburbandad_** 00:34
IDK if searching for first key after the range is *the* answer, but it seems to be *an* answer.  geth is progressing through worldstate sync nicely with only besu as a source


### 2023-11-13

**holiman** 08:08
Yes, first slot after range. Reasoning: the server iterates leafs, and eventually goes beyond the range. Instead of discarding the last element, it includes it. (This goes for all responses, not just empties)

**suburbandad_** 13:08
Ah ok.  The besu implementation is checking strict range boundaries, and only seeks past the range if we encounter an empty range.  Our storage interfaces limit and wrap db iterators for safety reasons, but it might be worth changing some of the plumbing to avoid the extra seek in case of an empty range 🤔


### 2024-01-03

**scorbajio** 02:38
Hey, team! I have a flat-database related question I thought I'd ask here since flatDB is related to snap sync: I've been discussing an idea for modifying the current WIP flatDB implementation happening for the ethereumjs execution client to not hash account and slot keys when putting or getting them in and from the flat database in order to preserve the key preimages for having access to them for the verkle transition as well as for being able to support things like dumping storage from a deployed contract for creating alloc data for `genesis.json` files. The idea would be to skip hashing account and slot keys during the database key generation process and instead only hashing them when needed for e.g. calculating roots using the stackTrie (where hashed key-value leaf data is needed for root calculation). I wanted to see if there are any thoughts on it or potential blockers with this idea that are not being noticed or if it has already been tried perhaps.


### 2024-02-16

**lukaszrozmej** 16:03
Is anyone apart from Geth serving snap sync data now?
We will be merging soon: https://github.com/NethermindEth/nethermind/pull/6722 and probably releasing it some time after cancun. We still don't have best layout for it but it is good enough to be enabled. We are still working on hopefully better layouts

**.fjl** 19:43
are you guys running the snap protocol tests?

**.fjl** 19:46
it's super awesome to see another server implementation!


### 2024-02-18

**lukaszrozmej** 01:20
I think we don't, we shoud

**.fjl** 09:45
They run in hivetests.ethdevops.io, so if you merge it, we can enable the feature flag in hive to run them


### 2024-02-24

**lukaszrozmej** 03:43
Not sure if it is enabled on the public runner, but we should pass tests now


### 2024-02-26

**matt.nelson** 22:55
We are getting ready for the same


### 2024-03-01

**lukaszrozmej** 18:33
Released on experimental https://twitter.com/NethermindEth/status/1763559297613439203?t=DxPKli0hdZUwd2PkbV6QNQ&s=19

Hope it will go to main release post Dencun


### 2024-03-06

**.fjl** 21:26
Nethermind is now passing the snap tests on hive!

**.fjl** 21:26
Great work guys!

**.fjl** 21:27
Syncing geth from nethermind is also successful

**.fjl** 21:28
But the other direction has issues

**.fjl** 21:36
https://hivetests.ethdevops.io/suite.html?suiteid=1709755346-51b88b8cf4088be172aae7a9c281c7f4.json&suitename=sync#test-3


### 2024-03-21

**suburbandad_** 20:39
heya, I am testing geth against besu snap server again ahead of merging it.  It was working well, but the latest releases are disconnecting due to an eth/68 error:
```
{"lvl":"info","msg":"Looking for peers","peercount":1,"static":1,"t":"2024-03-21T20:36:04.277930546Z","tried":1}
{"conn":"inbound","id":"e6965d1ab68da4126cbea17ffab3225bddfa404a28d952c1f8cbfececa1a0809","lvl":"trce","msg":"Starting protocol snap/1","t":"2024-03-21T20:36:04.277912467Z"}
{"conn":"inbound","id":"e6965d1ab68da4126cbea17ffab3225bddfa404a28d952c1f8cbfececa1a0809","lvl":"trce","msg":"Starting protocol eth/68","t":"2024-03-21T20:36:04.27812292Z"}
{"conn":"inbound","err":"fork ID rejected: local incompatible or needs update","id":"e6965d1ab68da4126cbea17ffab3225bddfa404a28d952c1f8cbfececa1a0809","lvl":"trce","msg":"Protocol eth/68 failed","t":"2024-03-21T20:36:04.278407848Z"}
```

**suburbandad_** 20:40
is there additional logging I can enable to give more detail about the eth/68 error?


### 2024-03-22

**suburbandad_** 01:39
Nethermind is syncing from Besu , but I haven't tried the other direction yet

**mariusvanderwijden** 01:40
Forkid rejected is very early in the protocol I think, so maybe an issue with dencun?

**suburbandad_** 01:57
it is peculiar because that node is peered with several other geth nodes.  Perhaps it is an early forkid...

**.fjl** 03:37
I also saw a forkid issue in hive recently, maybe there is a bug in besu related to it

**suburbandad_** 13:30
what is the forkid for cancun mainnet?  

I confirmed this morning that sync'd besu nodes do not have any cancun-ready geth or reth peers

**suburbandad_** 15:34
disregard fork issue - our CI pipeline deployed a non-cancun ready geth.  We have very few canary nodes with geth peers for some reason though.

**.fjl** 18:01
looks like it was fixed recently

**.fjl** 18:02
on hive, eth tests failed due to wrong forkID with `besu/v24.1.2-dev-c45a8632/linux-x86_64/openjdk-java-17`

**.fjl** 18:02
the issue was resolved on the next run with  `besu/v24.1.2-dev-61c7e18a/linux-x86_64/openjdk-java-17`

**suburbandad_** 23:10
geth 1.13.14 syncing nicely from besu.  Our next release should have snap server, behind a feature flag.


### 2024-04-04

**matt.nelson** 15:50
Hi folks - we have a release candidate with snap sync server behind a feature flag --> would love feedback https://github.com/hyperledger/besu/releases/tag/24.4.0-RC2

**matt.nelson** 15:59
youll have to build from source in this case, if you want a binary, it will be avaialble after more burn-in testing


### 2024-04-06

**.fjl** 14:01
Is this available in the docker image we use in hive?

**.fjl** 14:02
We should enable this feature in hive!


### 2024-04-18

**matt.nelson** 18:02
I beleive <@524738020033691659> opened a PR on hive to enable it via besu config

**suburbandad_** 22:22
I have not yet.  The snap tests have gotten much more prescriptive since last I tested besu's snap implementation with them.  We are still failing the majority of tests due to size and count expectations.  Once besu pr 6894 merges I will open a hive PR

**suburbandad_** 22:25
fwiw, the snap specification is much more loose than the hive test expectations enforce.  There is latitude for QoS in the spec, but not in the tests: https://github.com/ethereum/devp2p/blob/master/caps/snap.md


### 2024-04-20

**.fjl** 09:52
If you have complaints about specific tests, we can fix it!

**.fjl** 09:53
I was more interested in the 'sync' simulator results because it shows the compatibility


### 2024-04-22

**suburbandad_** 16:22
locally, besu w/snap is passing the hive sync simulator (`./hive -sim sync -client besu`).  Once pr 6894 merges (soon), it will simplify the diff to be a single parameter change for these tests to pass.

It is the snap protocol tests that we are failing the majority of due to response expectations.

There are a couple sources of difference for besu return counts/sizes when responding to snap requests.  The main issue is that, besu storage layer and apis make it cost prohibitive to honor exact soft request size limits, mostly due to the difference in encoding size between rlp and raw.  

The second source of diff is easier to address, we are sending raw empty code hash and empty root hash.  We can/will fix this account encoding, and that should get us closer to the hive snap test expectations.


### 2024-04-24

**.fjl** 12:25
Ok

**.fjl** 12:25
Fyi, the sync test is a multi-client test

**.fjl** 12:26
So you need to run it with `-client besu,nethermind,go-ethereum` for example, to check the cross syncing capability


### 2024-04-29

**lukaszrozmej** 11:02
https://github.com/NethermindEth/nethermind/releases/tag/1.26.0

When someone resyncs with this version they should snap serve on mainnet


### 2024-12-20

**timbeiko** 17:54
Do we need to keep this channel around <@628018527470616606> <@194432762315407360> <@524738020033691659> ?


### 2024-12-26

**lukaszrozmej** 14:17
Dunno recently I heard <@&1070471163219824730> might be implementing snap sync

**closer__** 20:45
no need to keep around the channel for our sake, we‘ll find all necessary info when the time comes 🙂


### 2025-01-06

**timbeiko** 16:04
Thanks <@628018527470616606> <@519796549279023105> , moved 🪦

