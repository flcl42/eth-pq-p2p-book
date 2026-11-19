# #interop-_

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2026-01-30

**philngo** 19:11
Just got the fixed release out: https://github.com/ChainSafe/lodestar/releases/tag/v1.39.1


### 2026-02-02


### 2026-10-03

**qu0b** 11:20
pk yeeted it already

**nflaig** 15:47
anyone has working ciruit breakers aside lodestar?
[attachment: image.png]

**potuz** 19:27
Prysm should default to having circuit breakers

**nflaig** 19:31
https://gist.github.com/nflaig/ae80a6ecf6461aefc6a8080f1a20f463 (see findings), maybe it's not in your release?
[attachment: image.png]

**nflaig** 19:34
maybe didn't quite trigger it? I guess logs could tell but this epoch https://dora.plataberget.ethpandaops.io/epoch/11510, shouldn't it trigger global circuit breaker?

**nflaig** 19:38
also why are there so many missed slots

**nflaig** 19:43
<@755590043632140352> you accept bids via api?

**potuz** 20:23
What does this mean?

**nflaig** 20:26
sorry silly question, I know you do since you take titan/ultrasound bids, I have a lodestar powered builder here https://builder-plataberget.nflaig.dev/ built by <@921369499733725205> and <@844595788550373406>, but need more testing, planning to run that on sepolia at the fork

**nflaig** 20:34
`teku-besu-1/2` really like building on their orphaned branch

**pawandhananjay** 20:40
we don't have it on our trunk branch yet. Still under review

**tersec** 21:25
this is still happening exactly as before -- the protocol defines a 1s timeout on https://github.com/ethereum/execution-apis/blob/465d1b98d43e94ff3d57e904fd7d4bea7f6b804c/src/engine/amsterdam.md#engine_getpayloadv6 and Reth consistently exceeds that

**tersec** 22:02
<@&836981603216654336> `nimbus-besu-2` fake INVALIDs:
```
2026-10-03 20:59:46.873+0000 | ForkJoinPool.commonPool-worker-1 | INFO  | MainnetBlockValidator | Invalid block 319859 (0xe91e33a531748232f91652b20cefeb55f550c01d7bf344f95a6da11c90fee528): Optional[Block access list hash mismatch, calculated: 0x09081b8321a38e95e286c1222b72cd30517f2c44880661f69229f9122c1637b9 header: 0xb5cc7e3264a3e8c4febde1968f708dade781de2023f1bff72ced795063c66a17]
```
https://dora.glamsterdam-devnet-8.ethpandaops.io/block/319859
```
2026-10-03 20:50:34.665+0000 | engine-ordered-execution-0 | INFO  | MainnetBlockValidator | Invalid block 319860 (0x937faac899308e71ba28ffd673405c8b6a2241fab3da1524c0939c09f427bea4): Optional[Block access list hash mismatch, calculated: 0x085763b67f3dc238cc52b3b0ebcb9710ea82c4b24a85c2022c90c7d4248cd931 header: 0xe637d425edc65d43ee45e658537662bc93850bb923d00fd837a062c171c24cc6]
```
https://dora.glamsterdam-devnet-8.ethpandaops.io/block/319860

```
2026-10-03 20:51:56.308+0000 | engine-ordered-execution-0 | WARN  | EngineNewPayloadV5 | Invalid new payload: number: 319864, hash: 0x3efc7fe77841d10e4fa3a148fe8e7fdc36fba87a74088da18399a3ffb5fd4297, parentHash: 0x16dd7d8c25caefed224b1c58f68ea8f7590820497d592c06473eb8b835c4ea1a, latestValidHash: 0xe91e33a531748232f91652b20cefeb55f550c01d7bf344f95a6da11c90fee528, status: INVALID, validationError: Block descends from bad block 319863 (0x16dd7d8c25caefed224b1c58f68ea8f7590820497d592c06473eb8b835c4ea1a)
```
https://dora.glamsterdam-devnet-8.ethpandaops.io/block/319863 and block 319864

```
2026-10-03 20:54:23.941+0000 | engine-ordered-execution-0 | WARN  | EngineNewPayloadV5 | Invalid new payload: number: 319867, hash: 0xfba4910b07e505c7c20cd45e49e5c26f244c7e6200535818fe6f387a17194972, parentHash: 0xb99381329bc2b85a2bff9e6d26821779f177e53a1e6ce9e20867efda593eabd5, latestValidHash: 0xe91e33a531748232f91652b20cefeb55f550c01d7bf344f95a6da11c90fee528, status: INVALID, validationError: Block is a known bad block.
```
~20 lately


### 2026-10-05

**daniellehrner** 04:16
Thanks for the pointing that out. There are 2 issues, 1 is that we use the release version on the devnet which is missing 1 fix that is in main, but not in the release version. Another one is a bug that Stefan found (https://github.com/besu-eth/besu/pull/11420). The PR needs a bit of work, but we can merge that soon

**nflaig** 10:25
<@&1498675099480363029> seems like you take up to 500 seconds to execute some of the payloads I am producing on devnet-8
[attachment: image.png]

**ivanlitteri** 10:48
@ethrex seems like you take up to 500

**ben_a_adams** 10:52
What blocks are you running here? Seem quite harsh?

**nflaig** 11:15
will share more info in the thread we have

**nflaig** 11:16
<@&898338229407870986> <@&595681804422479873> it seems like you pick builders bids and produce blocks on optimistic/unvalidated payloads, there is no way this is safe

**nflaig** 11:16
https://github.com/status-im/nimbus-eth2/issues/9203

**ben_a_adams** 11:38
<@412614104222531604> was devnet8 upgraded to Nethermind 2.1 (I assume so, and not just sf2)

**barnabasbusa** 11:39
https://dora.glamsterdam-devnet-8.ethpandaops.io/clients/execution

**ben_a_adams** 11:39
dora provides all

**nflaig** 12:52
geth is not looking so hot either now
[attachment: image.png]

**nflaig** 12:53
on lodestar I see geth pairs being up to 16 slots behind

**mariusvanderwijden** 13:13
Yes, I think its a real issue post-glamsterdam

**mariusvanderwijden** 13:14
Our cache basically isn't big enough (not 100% accurate)  which turns the cost for jumpdest from ~2600 to 150, since the account is supposed to be warm

**nflaig** 13:16
it's not a systemic issue though, this specific case only affects geth which takes ~30-40 seconds to execute these payloads while ethrex and nethermind as an example only take 300-500ms

**mariusvanderwijden** 13:17
Yeah, that's why I don't see it as critical, its a small fix for geth, we need to resize our cache basically

**nflaig** 13:18
yeah I used geth to build these and had to resize cache to even construt them 😄

**ben_a_adams** 13:35
Did you do it to yourself?
[attachment: image.png]

**nflaig** 13:59
no I am running geth myself and it's lagging behind

**nflaig** 13:59
but I do build payloads myself

**mariusvanderwijden** 14:02
This should fix it: https://github.com/ethereum/go-ethereum/pull/35881

**nflaig** 14:02
geth is dead on the devnet right now pretty much

**nflaig** 14:03
I can simulate that branch

**mariusvanderwijden** 14:06
I knew the move to 64k contracts would bite us in the ass at some point

**nflaig** 14:07
all geth nodes are now more than one epoch behind head pretty much

**nflaig** 14:23
looks like geth recovered now after stoping the attack

**nflaig** 14:24
[attachment: image.png]

**chfast** 14:53
what attack?

**nflaig** 14:53
submitting payloads that take 30-40 seconds for geth to run

**chfast** 14:54
yeah, but what kind of payloads?

**mariusvanderwijden** 14:54
this

**mariusvanderwijden** 14:55
If our cache is full, we recalculate the jumpdest for accounts that are already warm

**mariusvanderwijden** 14:55
Nico basically reverse engineered our caching algorithm to trigger this

**mariusvanderwijden** 14:56
Cache = bad

**chfast** 15:16
I didn't think about it 🙂

**nflaig** 17:47
sorry got side tracked, so with your branch the payload is processed ~100x faster

**nflaig** 17:52
left some AI comments on your pr 😁


### 2026-10-06

**potuz** 08:43
Shouldn't this be in for the sepolia fork?

**mariusvanderwijden** 10:05
Ideally yes, but not worth delaying the fork over

**potuz** 10:13
sure but you guys haven't merged it, a large chunk of validators for Sepolia will be running the vulnerable code

**chfast** 11:53
When glamsterdam-devnet-8 EOL?

**barnabasbusa** 11:53
mainnet fork date + 1-2d

**qu0b** 11:53
until mainnet forks*

**nero_eth** 11:58
why plural?

**nero_eth** 11:59
ah, it's a verb.. my fault

**potuz** 12:34
now you jinxed mainnet

**potuz** 12:59
<@360491619402776577> I have a little problem on devnet-8, my node filled its disk so I needed to restart it and geth is catching up, problem is that it's doing less than 2 blocks per second and it reverted to 35K blocks ago.  I will wipe it and sync it again with snap sync, but I want to know if this is a regression that has been fixed upstream or not. I am running 89def4a from 9/21, so probably this is already improved in master, but on mainnet it could be an issue if we can't catch up to head.

**nflaig** 13:00
good luck syncing geth through my payloads on current release 😄

**potuz** 13:01
yeah that's surely the issue, but my node died after those payloads so it shouldn't be that

**potuz** 13:01
although for some reason it reverted to 35K blocks ago, so it could well be that

**mariusvanderwijden** 13:06
Yep it should be fixed upstream, we were requesting BALs that were too new, so it would fall back to sequential sync

**potuz** 13:08
thanks, snap syncing now with current master

**nflaig** 13:12
curious, how did it kill geth, my node was just few epochs behind but recovered eventually

**mariusvanderwijden** 14:00
<@&652918665943056397> seems like your nodes are offline on sepolia?

**ben_a_adams** 14:00
We are looking into it

**nero_eth** 14:01
seems like participation fell by 10-15% since the fork

**nero_eth** 14:02
but still fine

**ben_a_adams** 14:02
Need to bump a CL version looks like

**mariusvanderwijden** 14:02
Also nimbus seems to be downvoting the gas limit atm

**spencer_tb** 14:10
wen 200m gas limit?

**barnabasbusa** 14:10
they haven't implemented the gas schedule

**terencechain** 14:11
<@586161934425128960> 
```
14:09:42 WARN  prod-2         Could not submit builder preferences builder=https://builder-sepolia.nflaig.dev error=error submitting builder preferences: unexpected status 503, expected [202]: did not receive expected response from API
14:09:42 WARN  prod-2         Could not submit builder preferences builder=https://builder-sepolia.nflaig.dev error=error submitting builder preferences: unexpected status 503, expected [202]: did not receive expected response from API
```

**nflaig** 14:11
yeah my builder isn't active yet

**nflaig** 14:11
need deposit to be finalized

**nflaig** 14:12
should see first bids in epoch `353027`

**terencechain** 14:12
Ah duh. I missed that connection. Thanks!

**nflaig** 14:13
my logs
```
warn: Req req-4f submitBuilderPreferences failed reason=Builder is not ready
```
I mean could alos just return 204 instead of an error I suppose

**barnabasbusa** 14:14
first builders should be live now

**nflaig** 14:16
all won bids is me so far, not sure about other builders

**barnabasbusa** 14:17
you are just too rich

**barnabasbusa** 14:17
`EPF builder by Kris & Marko` this is lodestar builder?

**parithosh** 14:17
no i think its the EPF builder by Kris & Marko

**parithosh** 14:17
lmfao

**nc1234** 14:17
looks like lighthouse-geths are not seeing any bids
[attachment: image.png]

**barnabasbusa** 14:18
you can ignore that

**barnabasbusa** 14:18
those hosts are no longer up

**barnabasbusa** 14:18
gonna update dora

**nflaig** 14:18
yeah of course it's lodestar

**nflaig** 14:19
I mean Marko and Kris worked on it as part of EPF, but it's `lodestar builder`

**tersec** 14:19
what happened to all the effort to get builders at fork

**barnabasbusa** 14:20
we gonna do it for hoodi

**barnabasbusa** 14:20
and mainnet

**barnabasbusa** 14:20
we tested it on the sepolia sf, but it was just too much headache to do for sepolia due to the custom deposit contract.

**pawandhananjay** 14:21
did you do malicious scenarios too for builder onboarding in the sf?

**pawandhananjay** 14:22
<@808969530608451584> the propagation UI on dora is so cool!

**barnabasbusa** 14:22
no, we didn't as we did all those in previous devnets

**pk910** 14:25
credits to <@84562395988508672> and the whole xatu stack behind it 🙂

**barnabasbusa** 15:44
Congrats to all <@&1417820113981145228> and <@&1460290804898861117> in shipping a smooth fork for sepolia! Its been a journey!

**potuz** 15:49
it' s not over until mainnet

**barnabasbusa** 15:49
we will have heze at full blown testing by the time we hit mainnet 😂  so its never over

**povilas8490** 18:55
Can someone from pandas deploy new Grandine image to glamsterdam-devnet-8?

**nflaig** 20:04
did you do malicious scenarios too for

**barnabasbusa** 22:10
done

**barnabasbusa** 22:10
all trunk images have been rolled on devnet 8 again


### 2026-10-07

**barnabasbusa** 08:11
we are at 200M gas on sepolia!

**qu0b** 19:41
<https://dora.glamsterdam-msf-1.ethpandaops.io/> mainnet shadowfork with jochemnet images, but transactions don't get replayed because the images are from april. I'm thinking of relaunching the network with more recent images

**qu0b** 23:10
fork in 5 min

**qu0b** 23:21
went too smooth 😄

**qu0b** 23:21
builder at the fork
[attachment: image.png]


### 2026-10-08

**nflaig** 00:55
cc <@&688101493978562687>

**m0_ox** 01:53
I caught this too a little while ago independent of the devnet. Added this case to the report and my fuzzer reproduced with fixtures if interested as well. Posting here in case it helps.

**m0_ox** 01:55
[attachment: message.txt]

**bshastry** 05:32
**Symptom (00:49–00:51 UTC):**

**taratorio** 06:41
why does the shadow fork have `7,896 MGas` blocks? cc <@577788234810130432>

**taratorio** 06:57
it is not an issue that can happen on mainnet with 200Mgas blocks, however it highlighted something that we should not be doing - we still had code from the very first iteration of the BAL implementation which was doing DOS protection based on RLP size, not based on the current block gas limit based rule. will remove that code and we should be compliant

**parithosh** 06:57
Not sure, he set it up while we’re were asleep and said explicitly “don’t look at the gas limit”😅 
So I’m guessing there’s a reason and we’d need to wait for him to wake up for it

**taratorio** 06:58
all good, it actually highlighted some old code leftovers that we have forgotten to remove. ill tidy this up shortly

**qu0b** 07:38
Sorry quite a few things did not go as planned for this network

**taratorio** 07:41
hmm but wait actually probably we should have some RLP size limit. otherwise you might get a very large RLP that you need to decode before you get to the `bal_items <= block_gas_limit // ITEM_COST` check in the current spec. i think this relates to  what was raised in https://discord.com/channels/595666850260713488/1364000387195076608/1547191157476433940. so maybe we should add such a rlp size limit to the spec to avoid such client discrepancies  <@792404665068158998> ? for example i checked how long it takes to decode a BAL RLP close to 10MiB (the devp2p limit) filled with majority storage reads and it took around 385-500ms

**taratorio** 07:52
actually this is probably not worth the discussion. it can be optimised down to ~20-ish ms so not a big deal without the rlp size limit

**nero_eth** 08:11
yeah I tried some decoding bombs too after <@806184091690598420> brought it up in the bal channel and couldn't find any issues as well.
The size limit we have is the 10 mib payload size limit.

**nero_eth** 08:12
but yeah, there are simple heuristics - not spec'ed - allowing clients to optimize rejecting invalid blocks early

**taratorio** 08:12
ok, ill just update erigon's limit to 10mib and we're fine
this was more of an issue with extremely high gas usage on the shadow fork tbh

**nero_eth** 08:13
the CLs should enforce the limit already, so, you'd be protecting against a malicious/faulty CL

**nero_eth** 08:14
actually, might still make sense for sync, bal exchange etc.

**taratorio** 08:18
we already have the 10mib protection at the devp2p layer (larger messages get dropped)
the only uncovered case is untrusted relays as <@806184091690598420> mentioned since those might circumvent the CL enforced limit?

**taratorio** 08:21
it's easy to add the 10mib early rejection when decoding to cover that case too but it might be better if it is mentioned in the EIP for clarity

**bshastry** 11:44
Transient consensus split during fork-transition

**jtraglia** 12:07
When are we going to update files in https://github.com/eth-clients/hoodi for glamsterdam?

**jtraglia** 12:17
Maybe cc <@412614104222531604> 😁

**tersec** 12:19
well, the exact date is not technically agree on yet? but yeah, Nimbus directly vendors these, so for Nimbus, a fork is real exactly when it shows up in the relevant `eth-clients` repo

**jtraglia** 12:22
Yeah I think we need to agree on this at ACDE in a couple hours. It would be good to have a PR ready to be merged as soon as the decision is made though.

**tersec** 12:22
Should https://discord.com/channels/595666850260713488/1557224783110742098 delay this?

**tersec** 12:23
Not sure how important people think that is

**jtraglia** 12:23
Shouldn't change the config, but we're going to make a release with this very soon (today).

**jtraglia** 12:23
So yes, clients should target v1.7.0-beta.4 for hoodi.

**tersec** 12:23
is there test coverage for the change?

**jtraglia** 12:24
Yes there is. If you don't implement this, a test will fail.

**tersec** 12:24
ok, good

**barnabasbusa** 12:33
GitHub - eth-clients/hoodi: The hoodi te...

**jtraglia** 14:25
Hey <@&1417820113981145228> we just kicked off the v1.7.0-beta.4 release. It should be ready in ~5 hours. This release contains [a semi-important fix](https://github.com/ethereum/consensus-specs/pull/5719). If you notice an issue before the release is published, please notify me & we can cancel/fix/restart.
* https://github.com/ethereum/consensus-specs/actions/runs/37791931016

**jtraglia** 14:27
Here's the full comparison from the previous release:
* https://github.com/ethereum/consensus-specs/compare/v1.7.0-beta.3...v1.7.0-beta.4

**nflaig** 14:56
cc <@&688101493978562687>

**jtraglia** 18:28
Hey everyone, please review this when you get a chance:
https://github.com/eth-clients/hoodi/pull/31

**jtraglia** 19:28
The consensus-specs v1.7.0-beta.4 release is now available:
https://github.com/ethereum/consensus-specs/releases/tag/v1.7.0-beta.4

**potuz** 19:33
So ILs in focil-devnet-1 are useless 🙂 txs are either already included before, or never satisfied lol

**potuz** 19:36
Hi <@&1070471163219824730> how do I get reth to reply to `engine_getClientVersionV1` for an unknown CL version? My graffiti doesn't carry reth in it because it's not a known CL 
https://dora.focil-devnet-1.ethpandaops.io/slot/16394

**nc1234** 20:27
Yea a lot of non-compliant payloads, and they are coming from different places (self built teku-ethrex, teku-besu, lodestar-ethrex, and buildoor-lodestar-nethermind). Not sure what's going on

**barnabasbusa** 20:32
I stopped buildoor, was experimenting with some il withholding

**barnabasbusa** 20:33
We probably gonna need some proper censoring el to test it properly


### 2026-10-09

**tersec** 09:27
<@&688101493978562687> is down on `devnet-8`
[attachment: 2026-10-09T0926440141043450000.png]

**chfast** 09:32
to be fixed soon™

