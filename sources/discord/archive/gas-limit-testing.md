# #gas-limit-testing

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-04-21

**timbeiko** 22:11
⛽ 📈


### 2025-04-22

**funnygiulio** 14:19
<:lfg:1035632866450751628>


### 2025-04-23

**ben_a_adams** 12:44
Is this meant to be linked to the tg?


### 2025-04-24

**timbeiko** 20:45
🔜

**bridge-bot** 20:46
<timbeiko> bridge test 🌉

**bridge-bot** 20:46
<barnabasbusa>
[attachment: azul-the-blue-train-dora.mp4]

**bridge-bot** 21:01
<ben_a_adams> This mean I have to be all dry and serious now?

**ben_a_adams** 21:01
Oh hello

**bridge-bot** 21:08
<ben_a_adams> I have made a great point

**ben_a_adams** 21:08
Well done. I completely agree with your great point

**bridge-bot** 21:09
<ben_a_adams> This could work :)

**ben_a_adams** 21:10
You are very obviously a gentleman and a scholar


### 2025-04-25

**bridge-bot** 05:22
<vdWijden> I don't think this channel should be bridged tbh... it was nice to discuss freely about limitations and bugs here

**sky.cactus** 06:06
Why can you no longer discuss freely?

**bridge-bot** 06:32
<barnabasbusa> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: Why can you no longer discuss freely?
because it’s now public

**bridge-bot** 06:34
<notnotstorm_p> I'm 100% down to burn bridges if it leads to more effective discussions

**bridge-bot** 07:34
<vdWijden> Started trying to sync the network and just downloading the beacon chain is estimated at 4-5 hours right now... for a 10 day old network

**bridge-bot** 07:35
<barnabasbusa> re: **@vdWijden**
> Started trying to sync the network and just downloading the beacon chain is estimated at 4-5 hours right now... for a 10 day old network
beacon chain could be checkpoint synced

**bridge-bot** 07:35
<vdWijden> Do you have a checkpoint server for me?

**bridge-bot** 07:36
<barnabasbusa> @KamilChNethermind probably has a public bn node for you

**bridge-bot** 07:36
<barnabasbusa> or he might even be running checkpointz ?

**bridge-bot** 07:47
<KamilChNethermind> @marcosmaceo can You send it as I'm still out?

**bridge-bot** 07:49
<KamilChNethermind> Will start work in like 15-20 mi s in case Marcos wont be there so can send it

**bridge-bot** 07:50
<vdWijden> No stress, I decided to just let it run and hit the gym in the meantime

**bridge-bot** 08:00
<KamilChNethermind> http://172.233.123.91:4000 - you can give this one a shot

**bridge-bot** 08:01
<KamilChNethermind> http://172.105.161.138:4000 second in case other is down

**bridge-bot** 08:01
<KamilChNethermind> Will work on checkpointz also

**bridge-bot** 08:27
<gakonst> The benches already surfaced fixes for us -- thx guys.

**bridge-bot** 08:59
<KamilChNethermind> re: **@gakonst**
> The benches already surfaced fixes for us -- thx guys.
Amazing - whenever any PR lands let us know - may be some interesting observation for other clients.

**bridge-bot** 11:12
<vdWijden> re: **@KamilChNethermind**
> http://172.233.123.91:4000 - you can give this one a shot
works, thx!

**bridge-bot** 11:17
<vdWijden> Peering isn't great for me, I get these from the static nethermind nodes

TRACE[04-25|13:16:07.350] Protocol eth/68 failed                   id=79c29aa21919219c conn=staticdial err="message too long: 16075644 > 10485760"
ERROR[04-25|13:16:07.350] Expired request does not exist           peer=79c29aa21919219c31b96ccedcebcbf74c685ccd8d93fe8304ae99c717189320
DEBUG[04-25|13:16:07.350] Removing p2p peer                        peercount=2 id=79c29aa21919219c duration=968.695ms   req=false err="message too long: 16075644 > 10485760"

**bridge-bot** 11:17
<vdWijden> DEBUG[04-25|13:16:06.382] Adding p2p peer                          peercount=3 id=79c29aa21919219c conn=staticdial addr=74.207.224.80:30303   name=Nethermind/v1.32.0-u...
TRACE[04-25|13:16:06.382] Starting protocol eth/68                 id=79c29aa21919219c conn=staticdial
TRACE[04-25|13:16:06.382] Starting protocol snap/1                 id=79c29aa21919219c conn=staticdial

**bridge-bot** 11:19
<KamilChNethermind> maybe youi can try adding Geth then?

enode://45f949b1e3fd7d662b564c57f97f995654e3343f9273ed98b26440db5b3597403a054633cdd62d8af05f0a3a74621a8034f5504cc74fdd14b547999600197a75@45.79.196.129:30303

**bridge-bot** 11:19
<vdWijden> TRACE[04-25|13:16:12.549] Protocol snap/1 failed                   id=a79b775f7be230ed conn=staticdial err="invalid message: message msg #3 (12 bytes): invalid message: (code 3) (size 12) rlp: value size exceeds available input length"
DEBUG[04-25|13:16:12.550] Removing p2p peer                        peercount=3 id=a79b775f7be230ed duration=5.724s      req=false err="invalid message: message msg #3 (12 bytes): invalid message: (code 3) (size 12) rlp: value size exceeds available input length"

**bridge-bot** 11:19
<vdWijden> This is also from a nethermind node

**bridge-bot** 11:19
<KamilChNethermind> Will send it to team to check why is that

**bridge-bot** 11:19
<vdWijden> Also get this from erigon: DEBUG[04-25|13:16:14.463] Removing p2p peer                        peercount=1 id=c09ea0f39569fc96 duration=2.215s      req=false err="message too long: 16075644 > 10485760"

**bridge-bot** 11:20
<vdWijden> DEBUG[04-25|13:16:12.248] Adding p2p peer                          peercount=4 id=c09ea0f39569fc96 conn=staticdial addr=50.116.1.114:30303    name=erigon/perfnet-erigo...

**bridge-bot** 11:22
<vdWijden> DEBUG[04-25|13:21:37.347] Adding p2p peer                          peercount=4 id=c096390fab5cf061 conn=staticdial addr=45.79.196.129:30303   name=Geth/perfnet-geth-ps...
DEBUG[04-25|13:21:41.034] Removing p2p peer                        peercount=2 id=c096390fab5cf061 duration=3.687s      req=false err="message too long: 16075644 > 10485760"
lol

**bridge-bot** 11:23
<vdWijden> We're even disconnecting geth nodes... so probably a geth issue here^^

**bridge-bot** 11:28
<vdWijden> > Client implementations should enforce limits on protocol message sizes. The underlying RLPx transport limits the size of a single message to 16.7 MiB. The practical limits for the eth protocol are lower, typically 10 MiB. If a received message is larger than the limit, the peer should be disconnected.

Looks like we need an update here: https://github.com/ethereum/devp2p/blob/master/caps/eth.md

**bridge-bot** 11:31
<ben_a_adams> Should we go lower on max block size?
[attachment: file_1.jpg]

**bridge-bot** 11:32
<ben_a_adams> Should we go lower on max block size EIP than 10MB?
[attachment: file_1.jpg]

**bridge-bot** 11:35
<ben_a_adams> And looks like EL has implicit block limit also of 10MB or will be disconnected from p2p?

**bridge-bot** 11:36
<vdWijden> Yep, removing the limit on my side made it possible to sync, almost at head already

**bridge-bot** 12:01
<ben_a_adams> We (or others) might have built some blocks too big at one point?

**bridge-bot** 12:01
<ben_a_adams> As there is no limit on blocksize for a valid block

**bridge-bot** 12:02
<ben_a_adams> Taps EIP https://github.com/ethereum/EIPs/pull/9658

**bridge-bot** 12:15
<ben_a_adams> re: **@vdWijden**
> Yep, removing the limit on my side made it possible to sync, almost at head already
Would have worked at 16MiB limit? 🤔

**bridge-bot** 12:16
<vdWijden> I set the limit two 20mib, so probably

**bridge-bot** 12:16
<ben_a_adams> Still need to bring the max block bytes down; as is fairly enormous :)

**bridge-bot** 12:18
<ben_a_adams> As then we x2 it for Json hex 🫠

**bridge-bot** 13:15
<nero_eth> Are the nodes running default client arguments or are we allowing higher RPC limits? If not, would be great to have all clients increase their limits such that all valid transactions, no matter of their size, can be tested.

**bridge-bot** 13:25
<KamilChNethermind> Used defaults except of block size and txpool size

**bridge-bot** 13:25
<KamilChNethermind> and some tweaks which were suggested by teams

**bridge-bot** 13:39
<nero_eth> great! what's the rpc endpoint and do you have some ETH for me?

**bridge-bot** 13:40
<KamilChNethermind> Can organize that for sure :) You can give me wallet address

**bridge-bot** 14:01
<ben_a_adams>
[attachment: star-wars-admiral-ackbar.mp4]

**bridge-bot** 14:07
<gakonst> What's the origin of the block size limit 10mb? Why cant we crack it up? I've heard that Go's json pkg is garbage on Engine Api, is that the issue?

**bridge-bot** 14:10
<ben_a_adams> re: **@gakonst**
> What's the origin of the block size limit 10mb? Why cant we crack it up? I've heard that Go's json pkg is garbage on Engine Api, is that the issue?
Issue is there isn't a block size limit; but there is a p2p message limit both in CL gossip and EL devp2p of 10MiB

Raw udp also isn't a great protocol for huge contiguous blocks of data

**bridge-bot** 14:11
<gakonst> re: **@ben_a_adams**
> Issue is there isn't a block size limit; but there is a p2p message limit both in CL gossip and EL devp2p of 10MiB

Raw udp also isn't a great protocol for huge contiguous blocks of data
Where is that limit coming from?

**bridge-bot** 14:12
<ben_a_adams> devp2p https://github.com/ethereum/devp2p/blob/master/caps/eth.md#ethereum-wire-protocol-eth
[attachment: file_3.jpg]

**bridge-bot** 14:13
<gakonst> re: **@ben_a_adams**
> devp2p https://github.com/ethereum/devp2p/blob/master/caps/eth.md#ethereum-wire-protocol-eth
Is this fundamental? Should we just fix it?

**bridge-bot** 14:13
<ben_a_adams> CL gossip https://github.com/ethereum/consensus-specs/blob/dev/specs/bellatrix/p2p-interface.md#gossipsub
[attachment: file_4.jpg]

**bridge-bot** 14:15
<ben_a_adams> re: **@gakonst**
> Is this fundamental? Should we just fix it?
Then you have other DoS attacks to start working around like slow loris etc.

To hit it your block needs to almost completely full of zeros; is that a type of block we want to work hard to enable? Is there any value in such blocks?

**bridge-bot** 14:17
<ben_a_adams> Non-zero blocks (without execution) hit the limit at 400MGas

**bridge-bot** 14:17
<ben_a_adams> zero blocks (without execution) hit the limit at 100MGas

**bridge-bot** 14:18
<ben_a_adams> I suggest there is no value in enabling larger zero blocks; because if there was value, they wouldn't be entirely zeros; but have some content or other execution

**bridge-bot** 14:20
<ben_a_adams> Doesn't seem worth spending time on, so just cap at the current network limits? (or lower as now that cap allows us to directly control max validator bandwidth)

**bridge-bot** 14:23
<nero_eth> re: **@ben_a_adams**
> Doesn't seem worth spending time on, so just cap at the current network limits? (or lower as now that cap allows us to directly control max validator bandwidth)
instead introducing a hard cap  on the RLP size that impacts the pricing mechanism, solving the problem by something like doubling the costs for zero bytes is cleaner.

**bridge-bot** 14:26
<FunnyGiulio> re: **@nero_eth**
> instead introducing a hard cap  on the RLP size that impacts the pricing mechanism, solving the problem by something like doubling the costs for zero bytes is cleaner.
you already have a limit tho - you would just make that limit safer

**bridge-bot** 14:26
<ben_a_adams> re: **@nero_eth**
> instead introducing a hard cap  on the RLP size that impacts the pricing mechanism, solving the problem by something like doubling the costs for zero bytes is cleaner.
higher will absolutely fail; there is in reality a hard cap, changing pricing mechanisms will not change that there is a hard cap; so put the hard cap in on blocksize why pretend its not there?

If in addition; want a more elegant pricing solution so the hard cap is never hit, sure. But don't need to rush something maybe not fully thought out in, and how does the pricing adjust to an increasing gaslimit?

**bridge-bot** 14:27
<ben_a_adams> Do zero bytes become more expensive as the gaslimit increases? (which seems a bit odd)

**bridge-bot** 14:29
<FunnyGiulio> re: **@nero_eth**
> instead introducing a hard cap  on the RLP size that impacts the pricing mechanism, solving the problem by something like doubling the costs for zero bytes is cleaner.
bumping calldata price is not clean. You are not solving the core issue, this is a band-aid on the hard cap

**bridge-bot** 14:30
<FunnyGiulio> The solution to inconsistencies is to fix the inconsistency through making caps and limits "consistent" (in this case)

**bridge-bot** 14:31
<nero_eth> Is this hardcap on the engine api something that cannot change?
After the 10 MiB, what's the next limit we will run into, do we have an overview here?

**bridge-bot** 14:31
<ben_a_adams> re: **@nero_eth**
> Is this hardcap on the engine api something that cannot change?
After the 10 MiB, what's the next limit we will run into, do we have an overview here?
Is CL p2p gossip limit, EL devp2p limit, not engine api

**bridge-bot** 14:32
<nero_eth> Right, but can it be raised?

**bridge-bot** 14:33
<FunnyGiulio> re: **@nero_eth**
> Right, but can it be raised?
Theorically yes but last time the CL devs were not inclined to

**bridge-bot** 14:33
<parithoshj> re: **@nero_eth**
> Is this hardcap on the engine api something that cannot change?
After the 10 MiB, what's the next limit we will run into, do we have an overview here?
likely if we're shoving so much data around, json deserializing becomes a bottleneck (unsubstantiated opinion)

**bridge-bot** 14:33
<lrozmej> 10+mb blocks will cause lot of latency issues

**bridge-bot** 14:34
<FunnyGiulio> Anyway - just generally the extra cap is needed because it is a bug to have inconsistents caps regardless of fee markets. First and foremost, this is a security issue and you will have an hard cap regardless in some shape or form

**bridge-bot** 14:34
<ben_a_adams> Also is 80Mb (8x10MiB); so would take 1.6secs to transfer to single peer at recommended upload for the new hardware specs of a producer

**bridge-bot** 14:34
<ben_a_adams> What does raising it help?

**bridge-bot** 14:35
<ben_a_adams> It only enables degenerate blocks; not useful work blocks, so why do it?

**bridge-bot** 14:36
<KamilChNethermind> Should we increase that on perfnet and try cooking blocks higher than that and see the implications? Guessing vs actually seeing what it will cause?

**bridge-bot** 14:36
<nero_eth> re: **@ben_a_adams**
> What does raising it help?
not saying we should raise. Just trying to understand what limit we are facing here, why it's in place, but makes sense.

**bridge-bot** 14:37
<ben_a_adams> re: **@nero_eth**
> not saying we should raise. Just trying to understand what limit we are facing here, why it's in place, but makes sense.
It is also over raw Udp which is a terrible protocol for larger data transfers; isn't what it was designed for

**bridge-bot** 14:38
<FunnyGiulio> I would not worry about fee markets too much because the cap is there already. Just in another form. It does have the nice property to introduce a form of "shitty" dim calldata but it is an after effect and it is probably a directional improvement rather than an hindrance

**bridge-bot** 14:39
<nero_eth> I'm all for having txpool limits, but for consensus rules, I'd prefer relying on appropriate pricing than a reachable hard cap size. We can have a hard cap in addition, but it would need to adapt with the gas limit and sould initially be set such that it won't be hit.

**bridge-bot** 14:39
<FunnyGiulio> re: **@nero_eth**
> I'm all for having txpool limits, but for consensus rules, I'd prefer relying on appropriate pricing than a reachable hard cap size. We can have a hard cap in addition, but it would need to adapt with the gas limit and sould initially be set such that it won't be hit.
but you already have it - it is  a bug not having it as a rule

**bridge-bot** 14:39
<nero_eth> but today you cannot reach the 10 MiB?

**bridge-bot** 14:39
<ben_a_adams> re: **@nero_eth**
> I'm all for having txpool limits, but for consensus rules, I'd prefer relying on appropriate pricing than a reachable hard cap size. We can have a hard cap in addition, but it would need to adapt with the gas limit and sould initially be set such that it won't be hit.
Sure; not against that. But there is a limit, its just not recognised in block building/validation

**bridge-bot** 14:40
<FunnyGiulio> re: **@nero_eth**
> but today you cannot reach the 10 MiB?
But we will with 150M. It is a protocol bug not to have constistency across the board

**bridge-bot** 14:40
<ben_a_adams> re: **@nero_eth**
> but today you cannot reach the 10 MiB?
Can at 42MGas pre-Pectra and 102MGas post-Pectra with single tx filling block that is all zeros

**bridge-bot** 14:42
<ben_a_adams> re: **@ben_a_adams**
> Can at 42MGas pre-Pectra and 102MGas post-Pectra with single tx filling block that is all zeros
Can a tx that is an entire block of all zeros serve a useful purpose?

**bridge-bot** 14:42
<nero_eth> re: **@FunnyGiulio**
> But we will with 150M. It is a protocol bug not to have constistency across the board
Right, so it's not a bug or a limit today. It's just one of many unreachable limits. If we want to prepare for higher gas limits, we can increase the limits (such that the worst-case block can't hit them) or price things differently.

**bridge-bot** 14:43
<nero_eth> re: **@ben_a_adams**
> Can a tx that is an entire block of all zeros serve a useful purpose?
I agree, this is an attack but having size limit is just not the cleanest solution to this.

**bridge-bot** 14:43
<ben_a_adams> re: **@nero_eth**
> Right, so it's not a bug or a limit today. It's just one of many unreachable limits. If we want to prepare for higher gas limits, we can increase the limits (such that the worst-case block can't hit them) or price things differently.
Is the reason why the gaslimit increase on mainnet was stopped at 36M

Gaslimit increases are coupled to this worse case; so we should remove this unnecessary coupling on the gaslimit

**bridge-bot** 14:43
<FunnyGiulio> re: **@nero_eth**
> Right, so it's not a bug or a limit today. It's just one of many unreachable limits. If we want to prepare for higher gas limits, we can increase the limits (such that the worst-case block can't hit them) or price things differently.
This is not the correct solution. You have issues with inconsistent caps so you make them consistent. At least this is how I see it

**bridge-bot** 14:44
<FunnyGiulio> re: **@nero_eth**
> Right, so it's not a bug or a limit today. It's just one of many unreachable limits. If we want to prepare for higher gas limits, we can increase the limits (such that the worst-case block can't hit them) or price things differently.
I am saying this is a conceptual bug. The clean solution is to fix what conceptually does not work (at least this is how I see it)

**bridge-bot** 14:45
<ben_a_adams> re: **@FunnyGiulio**
> I am saying this is a conceptual bug. The clean solution is to fix what conceptually does not work (at least this is how I see it)
Would still want the limit applied for safety regardless of whatever pricing solution was devised to ensure it was never hit

**bridge-bot** 14:47
<ben_a_adams> 😉
[attachment: file_5.jpg]

**bridge-bot** 14:48
<FunnyGiulio> I am mostly just speaking about "proper" solution here. Raising gas prices gives the removal of such bottleneck as a second order consequence. I think a proper solution is fix what is closer to the first-order cause

**bridge-bot** 14:48
<FunnyGiulio> re: **@ben_a_adams**
> Would still want the limit applied for safety regardless of whatever pricing solution was devised to ensure it was never hit
I am mostly just speaking about "proper" solution here. Raising gas prices gives the removal of such bottleneck as a second order consequence. I think a proper solution is fix what is closer to the first-order cause

**bridge-bot** 14:49
<ben_a_adams> re: **@FunnyGiulio**
> I am saying this is a conceptual bug. The clean solution is to fix what conceptually does not work (at least this is how I see it)
If we can come up with a pricing model that means it is not hit; that doesn't mean we shouldn't also add the hard cap.

No mater the situation, we should add the hardcap, so we should add the hardcap :)

**bridge-bot** 14:52
<nero_eth> What if we instead just limit the amout of calldata bytes that can be used per block, not touching the RPC? This would not affect attestations, EL requests, withdrawals, etc.
We can have some buffer to never even get close to the 10 MiB.

**bridge-bot** 14:54
<ben_a_adams> re: **@nero_eth**
> What if we instead just limit the amout of calldata bytes that can be used per block, not touching the RPC? This would not affect attestations, EL requests, withdrawals, etc.
We can have some buffer to never even get close to the 10 MiB.
Isn't anything to do with rpc?

**bridge-bot** 14:55
<nero_eth> RLP, sorry

**bridge-bot** 14:55
<FunnyGiulio> re: **@ben_a_adams**
> Isn't anything to do with rpc?
It has to do with RPC somewhat as big blocks cause big json ;)

**bridge-bot** 14:55
<FunnyGiulio> re: **@nero_eth**
> RLP, sorry
Now you are just enforcing a cap ;)

**bridge-bot** 14:55
<KamilChNethermind> Yeah this reminds me about tracing of such blocks - we should check those heaviest ones

**bridge-bot** 14:55
<KamilChNethermind> If this is even possible :D

**bridge-bot** 14:55
<ben_a_adams> re: **@nero_eth**
> What if we instead just limit the amout of calldata bytes that can be used per block, not touching the RPC? This would not affect attestations, EL requests, withdrawals, etc.
We can have some buffer to never even get close to the 10 MiB.
Is kinda what it is? everything else is a given

**bridge-bot** 14:56
<nero_eth> re: **@FunnyGiulio**
> Now you are just enforcing a cap ;)
right, I see this as a compromise :D Not saying I'm the biggest fan

**bridge-bot** 14:57
<FunnyGiulio> re: **@nero_eth**
> right, I see this as a compromise :D Not saying I'm the biggest fan
But it is just a worse version of the block cap

**bridge-bot** 14:57
<nero_eth> re: **@ben_a_adams**
> Is kinda what it is? everything else is a given
with a size on RLP, I could throw out attestations to get a big, well-paying transaction on-chain. With applying the limit you want on calldata, you'd contain it's impact.

**bridge-bot** 14:57
<ben_a_adams> re: **@ben_a_adams**
> Is kinda what it is? everything else is a given
given; it that it has to be taken into account

**bridge-bot** 14:57
<FunnyGiulio> The block cap is empirical. It is based on empirical limits. Tx-level cap is not obvious

**bridge-bot** 14:58
<ben_a_adams> re: **@nero_eth**
> with a size on RLP, I could throw out attestations to get a big, well-paying transaction on-chain. With applying the limit you want on calldata, you'd contain it's impact.
attestations are in the CL wrapper, so can't be thrown out by the EL block limit

**bridge-bot** 14:58
<nero_eth> not tx-level caps, still only block level caps. But you could also have a tx-limit cap and some "additional space" claimable by all transactions in the block.

**bridge-bot** 14:59
<FunnyGiulio> re: **@nero_eth**
> not tx-level caps, still only block level caps. But you could also have a tx-limit cap and some "additional space" claimable by all transactions in the block.
But why not a block level cap? This is essentially it

**bridge-bot** 14:59
<FunnyGiulio> It is just a bit worse because you leave out block headers

**bridge-bot** 14:59
<nero_eth> re: **@ben_a_adams**
> attestations are in the CL wrapper, so can't be thrown out by the EL block limit
isn't the limit we're talking about on the CL side?

**bridge-bot** 15:00
<ben_a_adams> re: **@nero_eth**
> isn't the limit we're talking about on the CL side?
no, is the EL payload size

**bridge-bot** 15:00
<FunnyGiulio> CL+EL payload

**bridge-bot** 15:00
<FunnyGiulio> CL worst case is 128kb - this is why my EIP has a margin of 512Kb to account for headers and beacon blcok

**bridge-bot** 15:01
<ben_a_adams> re: **@ben_a_adams**
> no, is the EL payload size
Proposal is EL block cannot be > (10MiB - 512KiB)

**bridge-bot** 15:02
<ben_a_adams> So have 512KiB for whatever the CL wants to add

**bridge-bot** 15:04
<ben_a_adams> Open question if want to go even lower, as that still a heavy amount of data for the recent recommended upload
[attachment: file_6.jpg]

**bridge-bot** 15:05
<ben_a_adams> Open question if want to go even lower, as that still a heavy amount of data for the recent recommended upload of 50Mbps
[attachment: file_6.jpg]

**bridge-bot** 15:06
<ben_a_adams> Open question if want to go even lower, as that still a heavy amount of data for the recent recommended upload of 50Mbps (e.g. how many peers is it being transmitted to? As is 1.6sec for 1 peer as full upload)
[attachment: file_6.jpg]

**bridge-bot** 15:06
<ben_a_adams> Open question if want to go even lower, as that still a heavy amount of data for the recent recommended upload of 50Mbps (e.g. how many peers is it being transmitted to? As is 1.6sec for 1 peer at full upload)
[attachment: file_6.jpg]

**bridge-bot** 15:07
<ben_a_adams> Open question if want to go even lower, as that still a heavy amount of data for the recent recommended upload of 50Mbps (e.g. how many peers is it being transmitted to? As is 1.6sec for 1 peer at full upload, 3.2secs for 2 peers etc)
[attachment: file_6.jpg]

**bridge-bot** 15:09
<ben_a_adams> Open question if want to go even lower, as that still a heavy amount of data for the recent recommended upload of 50Mbps (e.g. how many peers is it being transmitted to? As is 1.6sec for 1 peer at full upload, 3.2secs for 2 peers etc)

Also 1.6sec for attester to download at recommended with perfect internet
[attachment: file_6.jpg]

**bridge-bot** 15:09
<ben_a_adams> Not factoring in blobs

**bridge-bot** 15:10
<nero_eth> I do see why the size cap is a pragmatic short term fix. It's easier than some repricing but not the most appropriate way to solve it.

**bridge-bot** 15:11
<FunnyGiulio> re: **@nero_eth**
> I do see why the size cap is a pragmatic short term fix. It's easier than some repricing but not the most appropriate way to solve it.
Can you elaborate why?

**bridge-bot** 15:11
<FunnyGiulio> because this is really just fixing an inconsistency first and foremost and it does seem to me like the direct solution

**bridge-bot** 15:12
<ben_a_adams> re: **@nero_eth**
> I do see why the size cap is a pragmatic short term fix. It's easier than some repricing but not the most appropriate way to solve it.
Don't let the perfect be the enemy of the good; can just ship things that solve 100% of problem and improve to something better later 😉

**bridge-bot** 15:13
<nero_eth> re: **@FunnyGiulio**
> Can you elaborate why?
it's easy from implementation and reasoning standpoint. In the end we should price resources properly.

**bridge-bot** 15:14
<ben_a_adams> Also means if someone sends you a > 10MiB block you can immediately drop rather than having to fully download, parse, workout how each transactions uses gas and how is that priced before dropping as over gaslimit

**bridge-bot** 15:15
<nero_eth> fair point yeah. And maybe the market will be less affected as we might think, if we don't go insanely high with the gas limit.

**bridge-bot** 15:17
<ben_a_adams> See it as a fast rejection mechanism :)

**bridge-bot** 15:18
<ben_a_adams> Doesn't mean we shouldn't also do better pricing; but gives time to research that while increasing gaslimit, rather than having to wait for everyone to come to consensus on the right pricing approach before increasing gaslimit

**bridge-bot** 15:23
<ben_a_adams> Or is a bug preventing gaslimit increases; fix the bug.

Is a mispricing in markets, fix the pricing

**bridge-bot** 15:24
<ben_a_adams> Slightly independent (also slightly related); first we'd need to do regardless as is security hole

**bridge-bot** 15:26
<ben_a_adams> Secondary, maybe even lower limits as that size block goes beyond recommended bandwidth with slot time allocations

**bridge-bot** 15:27
<ben_a_adams> So if you make a block that big, attach 9 blobs and have the recommend upload -> recommend download you will get reorged

**bridge-bot** 15:28
<ben_a_adams> But might not be a problem as likely won't have the txs to create it unless you are one of the top 2 builders (and have the private orderflow)

**bridge-bot** 15:31
<ben_a_adams> Which is a different issue 😉

**bridge-bot** 15:40
<adietrichs> re: **@nero_eth**
> I do see why the size cap is a pragmatic short term fix. It's easier than some repricing but not the most appropriate way to solve it.
I agree with this - happy to ship this in Fusaka to get that bottleneck out of the way, but more as a short-term patch

**bridge-bot** 15:40
<adietrichs> also - can someone explain again why this size limit is so hard to remove from clients? like, why is it hard to set it to e.g. 100MB?

**bridge-bot** 15:41
<vdWijden> Can we make this group private again please <@552133098075193354> ?

**bridge-bot** 15:44
<sophiagold0> re: **@vdWijden**
> Can we make this group private again please <@552133098075193354> ?
It is

**ben_a_adams** 15:45
Don't think it is

**bridge-bot** 15:45
<sophiagold0>
[attachment: file_7.jpg]

**bridge-bot** 15:45
<kevaundray> re: **@sophiagold0**
> 
I think Marius is referring to the fact that its linked to discord

**bridge-bot** 15:45
<ben_a_adams> re: **@sophiagold0**
> 
Linked to discord

**bridge-bot** 15:45
<ben_a_adams> https://discord.com/channels/595666850260713488/1364000461568610415

**bridge-bot** 15:46
<ben_a_adams>
[attachment: file_8.jpg]

**bridge-bot** 15:54
<ben_a_adams> re: **@adietrichs**
> also - can someone explain again why this size limit is so hard to remove from clients? like, why is it hard to set it to e.g. 100MB?
100MiB blocks will take 16secs for an attester to download with the recommended bandwidth; which is longer than a 12sec slot

**bridge-bot** 16:05
<ben_a_adams> re: **@adietrichs**
> also - can someone explain again why this size limit is so hard to remove from clients? like, why is it hard to set it to e.g. 100MB?
Also can get up to 2.5Ggas blocks with 10MB blocks on ERC20 transfers; so what are we enabling by rasing the byte size of blocks?

**bridge-bot** 16:05
<FunnyGiulio> randomly exposing attack vectors to the public on this blessed day

**bridge-bot** 16:06
<notnotstorm_p> re: **@nero_eth**
> fair point yeah. And maybe the market will be less affected as we might think, if we don't go insanely high with the gas limit.
whether or not the fee markets get screwed up by a block cap depends on the frequency of blocks bumping up against the cap

if it happens maybe <1% or <0.1% or 0% of the time it doesn't really matter

need a model that predicts this frequency as a function of gas_limit and cap_size. and that frequency reveals whether UX will be harmed, which is the ultimate thing we're trying to avoid

**bridge-bot** 16:09
<notnotstorm_p> but overall agree with the idea that the cap is already there, it's just implicit for a variety of reasons. good to make it explicit which will avoid some bad edge cases

can also add a fee market later on, but I see this as only necessary if bandwidth becomes the major bottleneck and the gas limit reaches a level where block sizes regularly bump against the max size

**bridge-bot** 16:12
<adietrichs> re: **@ben_a_adams**
> 100MiB blocks will take 16secs for an attester to download with the recommended bandwidth; which is longer than a 12sec slot
I thought the concern this cap is trying to address is not propagation time, but EL <> CL communication?

**bridge-bot** 16:13
<adietrichs> Ofc propagation time is a bottleneck at some point, but so is compute, so is state reads, so is state writes, so is state growth, etc.

Is propagation time the one where we are the closest to hitting the limit? Otherwise that is irrelevant

**bridge-bot** 16:15
<adietrichs> Would be really good if we could start to have a systematic overview of all of this: all the different potential bottlenecks and the average / p95 / worst case current load for them. So we could track how close to the limit we are for each of them

**bridge-bot** 16:15
<ben_a_adams> re: **@adietrichs**
> Ofc propagation time is a bottleneck at some point, but so is compute, so is state reads, so is state writes, so is state growth, etc.

Is propagation time the one where we are the closest to hitting the limit? Otherwise that is irrelevant
We hit the limit in the CL gossip p2p spec and EL devp2p spec at 10MiB; where the rules say disconnect the peers

**bridge-bot** 16:16
<adietrichs> Ah, so that is not EL<>CL uncompressed communication, but network communication of compressed payloads? Sorry about my terrible terminology

**bridge-bot** 16:17
<ben_a_adams> So the >10MB block cannot be propagated (CL) nor synced (EL) by the network protocol specs

**bridge-bot** 16:17
<adietrichs> And it is hard to remove that constant? I understand that that doesn’t magically make bandwidth more plentiful, but my point is that other resources also run into limits, first point is just to remove these "cliffs"

**bridge-bot** 16:17
<FunnyGiulio> reaosn is zip bombs btw

**bridge-bot** 16:18
<FunnyGiulio> you cannot just remove these limits as they need to be reasonable. >10 mib blocks are not reasonable

**bridge-bot** 16:19
<adietrichs> Right, my point is that a gas limit that would allow for >10mib blocks would likely also be unreasonable for other resources?

**bridge-bot** 16:19
<adietrichs> Like, have we done the empirical work yet to conclude that bandwidth is the binding first scaling constraint?

**bridge-bot** 16:20
<FunnyGiulio> yes for json in the engine api for starters

**bridge-bot** 16:20
<ben_a_adams> re: **@adietrichs**
> And it is hard to remove that constant? I understand that that doesn’t magically make bandwidth more plentiful, but my point is that other resources also run into limits, first point is just to remove these "cliffs"
if you can do 2.5GGas of ERC20 transfers in a 10MiB block; why do we want a 100MiB block? (Currently)

**bridge-bot** 16:20
<FunnyGiulio> re: **@adietrichs**
> Right, my point is that a gas limit that would allow for >10mib blocks would likely also be unreasonable for other resources?
also yes - we should strive to look at avg case. @notnotstorm_p showed me a distribution of blocks on mainnet

**bridge-bot** 16:20
<notnotstorm_p> re: **@FunnyGiulio**
> reaosn is zip bombs btw
why are zip bombs an issue in this case when the regular modern internet uses zip everywhere for network transport between adversarial servers? just need better zip bomb detection?

**bridge-bot** 16:21
<adietrichs> re: **@FunnyGiulio**
> yes for json in the engine api for starters
So is the limit we are trying to avoid hitting with the cap in the p2p or the engine api?

**bridge-bot** 16:21
<ben_a_adams> re: **@notnotstorm_p**
> why are zip bombs an issue in this case when the regular modern internet uses zip everywhere for network transport between adversarial servers? just need better zip bomb detection?
modern internet uses decompressed size limits (if stream is compressed) so stops decompressing when it hits the limits

**bridge-bot** 16:22
<ben_a_adams> re: **@adietrichs**
> So is the limit we are trying to avoid hitting with the cap in the p2p or the engine api?
p2p, both CL and EL p2p

**bridge-bot** 16:22
<ben_a_adams> I think the EL<->CL is a tiny bit higher than that level; but you'd hit that too if increased the p2p

**bridge-bot** 16:23
<adietrichs> what's the rough gas limit where we would hit worst case 10mib blocks?

**bridge-bot** 16:23
<ben_a_adams> re: **@adietrichs**
> what's the rough gas limit where we would hit worst case 10mib blocks?
105MGas

**bridge-bot** 16:24
<ben_a_adams> for a block with a single tx of all zeros

**bridge-bot** 16:24
<notnotstorm_p> re: **@FunnyGiulio**
> also yes - we should strive to look at avg case. @notnotstorm_p showed me a distribution of blocks on mainnet
block size distribution

these are from dune's tables, not actually sure which block size metric they are using, but gives a rough ballpark

~99% of blocks < 512KB and ~99.9% < 1MB

**bridge-bot** 16:24
<notnotstorm_p>
[attachment: file_9.jpg]

**bridge-bot** 16:24
<notnotstorm_p>
[attachment: file_10.jpg]

**bridge-bot** 16:24
<notnotstorm_p>
[attachment: file_11.jpg]

**bridge-bot** 16:24
<notnotstorm_p>
[attachment: file_12.jpg]

**bridge-bot** 16:25
<ben_a_adams> re: **@notnotstorm_p**
> block size distribution

these are from dune's tables, not actually sure which block size metric they are using, but gives a rough ballpark

~99% of blocks < 512KB and ~99.9% < 1MB
So x3 gaslimit, 99.9% of blocks should be under 3MiB

**bridge-bot** 16:25
<notnotstorm_p> re: **@ben_a_adams**
> modern internet uses decompressed size limits (if stream is compressed) so stops decompressing when it hits the limits
maybe we should just impose 2 limits, compressed and decompressed. one for network transport usefulness and one for zip bombs

**bridge-bot** 16:26
<ben_a_adams> Might have to start thinking around 10x limit

**bridge-bot** 16:26
<FunnyGiulio> anyway idk - limits on block size are needed because they dampen basic DDOS

**bridge-bot** 16:26
<FunnyGiulio> you dont want huge invalid messages to flood the network

**bridge-bot** 16:27
<adietrichs> so basically without the cap we can go to 100M, with the cap to 300M.

that is assuming we want to keep the 10mib limit (and the slighly higher engine aip one), presumably there would also still be *some* room there (say a 2x)

**bridge-bot** 16:27
<ben_a_adams> re: **@adietrichs**
> so basically without the cap we can go to 100M, with the cap to 300M.

that is assuming we want to keep the 10mib limit (and the slighly higher engine aip one), presumably there would also still be *some* room there (say a 2x)
with the cap can go as far as we like till we hit some other limit

**bridge-bot** 16:27
<FunnyGiulio> re: **@adietrichs**
> so basically without the cap we can go to 100M, with the cap to 300M.

that is assuming we want to keep the 10mib limit (and the slighly higher engine aip one), presumably there would also still be *some* room there (say a 2x)
we can to 90M - consider that there is CL overhead

**bridge-bot** 16:27
<FunnyGiulio> remove 0.5 MB to be safe to account for headers and beacon headers

**bridge-bot** 16:28
<ben_a_adams> people might do more excution based txs

**bridge-bot** 16:28
<adietrichs> re: **@ben_a_adams**
> people might do more excution based txs
(this is also true if we alternatively just make calldata more expensive as we scale, this would be the "normal" way of addressing this)

**bridge-bot** 16:29
<ben_a_adams> re: **@adietrichs**
> (this is also true if we alternatively just make calldata more expensive as we scale, this would be the "normal" way of addressing this)
seems a bit counter intuitive as we gain more blockspace, calldata costs more

**bridge-bot** 16:30
<adietrichs> re: **@adietrichs**
> (this is also true if we alternatively just make calldata more expensive as we scale, this would be the "normal" way of addressing this)
I just worry that the same will be true on many other dimensions, and then we will always have to have special-purpose patches and limits everywhere, instead of just always going through pricing.

although I don't hate the idea of a general cap of "can't spend more than 1/3 of gas in a block on any one resource", or different ratios for different resources

**bridge-bot** 16:30
<ben_a_adams> every tx other than eth transfers (and blobs) have calldata

**bridge-bot** 16:30
<adietrichs> re: **@ben_a_adams**
> seems a bit counter intuitive as we gain more blockspace, calldata costs more
only in gas, not in ETH - obv by scaling, gas price drops

**bridge-bot** 16:30
<ben_a_adams> re: **@adietrichs**
> I just worry that the same will be true on many other dimensions, and then we will always have to have special-purpose patches and limits everywhere, instead of just always going through pricing.



although I don't hate the idea of a general cap of "can't spend more than 1/3 of gas in a block on any one resource", or different ratios for different resources
sure; but can work that out later

**bridge-bot** 16:31
<adietrichs> but yes, on relative terms, the more bottlenecked resources should become more expensive

**bridge-bot** 16:31
<adietrichs> (and the resources where we have more room to grow should become cheaper)

**bridge-bot** 16:32
<adietrichs> re: **@ben_a_adams**
> sure; but can work that out later
well not if calldata wasn't the binding bottleneck to begin with

**bridge-bot** 16:32
<ben_a_adams> cap is a good solution as one line fix; decouples gaslimit from blocksize, can do it right now; fairly easy to test

then can follow up with something better using the markets

**bridge-bot** 16:32
<notnotstorm_p> re: **@adietrichs**
> I just worry that the same will be true on many other dimensions, and then we will always have to have special-purpose patches and limits everywhere, instead of just always going through pricing.

although I don't hate the idea of a general cap of "can't spend more than 1/3 of gas in a block on any one resource", or different ratios for different resources
bandwidth is a pretty special case compared to other hardware resources

**bridge-bot** 16:32
<adietrichs> re: **@adietrichs**
> well not if calldata wasn't the binding bottleneck to begin with
which is why I am so skeptical of the cap - I feel like the cap would be reasonable *after* identifying it's the main bottleneck

**bridge-bot** 16:34
<adietrichs> if we successfully had devnets at 90M gas that demonstrate that everything else is still running smoothly, and only the "worst case block propagation time" metric was starting to be problematic. then the cap would make a lot of sense

**bridge-bot** 16:34
<ben_a_adams> re: **@adietrichs**
> which is why I am so skeptical of the cap - I feel like the cap would be reasonable *after* identifying it's the main bottleneck
you absolutely cannot raise gaslimit beyond 100M even after pectra without something in place without opening up an attack vector to take down the network

**bridge-bot** 16:34
<FunnyGiulio> cap is good because it fixes a protocol inconsistency

**bridge-bot** 16:34
<FunnyGiulio> that is the main argument and fixing this inconsistency allows you to decouple it and also limits worst case to definite number

**bridge-bot** 16:35
<FunnyGiulio> cap is good because it fixes what essentially is a protocol bug. and whether you add it or not, it is still there due to devp2p/libp2p

**bridge-bot** 16:35
<ben_a_adams> re: **@adietrichs**
> if we successfully had devnets at 90M gas that demonstrate that everything else is still running smoothly, and only the "worst case block propagation time" metric was starting to be problematic. then the cap would make a lot of sense
we have a devnet at 4GGas and 4sec blocks 😅

**bridge-bot** 16:36
<ben_a_adams>
[attachment: file_13.jpg]

**bridge-bot** 16:36
<adietrichs> re: **@ben_a_adams**
> we have a devnet at 4GGas and 4sec blocks 😅
and do we know that nothing breaks? e.g. my understanding is that the bottleneck that geth is most worried about is the healing phase of their snap sync for a sustained period of blocks with the max rate of writes to existing locations.

is that something that devnet has empirically validated?

**bridge-bot** 16:36
<notnotstorm_p> cap is also good because validator bandwidth capabilities are inflexible and have a low ceiling. we cannot exceed that ceiling without destabilizing the network. cap is a simple + direct way to avoid that

**bridge-bot** 16:37
<ben_a_adams> re: **@adietrichs**
> and do we know that nothing breaks? e.g. my understanding is that the bottleneck that geth is most worried about is the healing phase of their snap sync for a sustained period of blocks with the max rate of writes to existing locations.

is that something that devnet has empirically validated?
yeah it goes a bit weird in places; is to find out what we need to fix

**bridge-bot** 16:37
<adietrichs> sure. let's ship the cap and revisit the topic in a year, to get it out of the way

**bridge-bot** 16:37
<adietrichs> re: **@adietrichs**
> sure. let's ship the cap and revisit the topic in a year, to get it out of the way
I think we all agree with this (at least short term)

**bridge-bot** 16:37
<adietrichs> we can continue to fight about it in 2026 🙂

**bridge-bot** 16:37
<ben_a_adams> re: **@adietrichs**
> sure. let's ship the cap and revisit the topic in a year, to get it out of the way
research can revisit before then 😉

**bridge-bot** 16:38
<adietrichs> until very recently "EL research" simply didn't exist in Ethereum

**bridge-bot** 16:39
<ben_a_adams> but its a blocker on gaslimit, so let's remove the blocker. Then work on something better without the immediacy of needing it done by Fuska

**bridge-bot** 16:40
<adietrichs> yes yes, let's ship it

**bridge-bot** 16:41
<ben_a_adams> and then we can find where the next higher safe gaslimit is (above 100MGas)

**bridge-bot** 16:41
<notnotstorm_p> re: **@adietrichs**
> yes yes, let's ship it
lfg

**bridge-bot** 16:41
<adietrichs> re: **@ben_a_adams**
> and then we can find where the next higher safe gaslimit is (above 100MGas)
but I do think, separate from the cap, we need to ramp up on sophistication on how we validate what "safe" means asap

**bridge-bot** 16:42
<adietrichs> re: **@adietrichs**
> and do we know that nothing breaks? e.g. my understanding is that the bottleneck that geth is most worried about is the healing phase of their snap sync for a sustained period of blocks with the max rate of writes to existing locations.

is that something that devnet has empirically validated?
this just as an anecdotal example, no idea how real that specific concern is

**bridge-bot** 16:42
<adietrichs> but there are probably like 20 different things we would need to individually test at any new gas limit level, to check all the safety check boxes

**bridge-bot** 16:43
<adietrichs> would be good to start rigorously defining these

**bridge-bot** 16:43
<ben_a_adams> @KamilChNethermind seems to be trying this approach on me
[attachment: file_14.jpg]

**bridge-bot** 16:44
<ben_a_adams> Kamil: "Ben did you know if you.." 
Me: wtf?

**bridge-bot** 16:45
<KamilChNethermind> Was testing when Ben will throw StackOverflowException

**bridge-bot** 16:47
<ben_a_adams> PandaOps have some interesting test cases that show a bunch of stuff at much higher gas; mostly things to optimise in the clients than anything fundamental so far though

So still to early to call the next level above 100M; but we might be surprised how high it is 😉

**bridge-bot** 16:53
<adietrichs> re: **@ben_a_adams**
> PandaOps have some interesting test cases that show a bunch of stuff at much higher gas; mostly things to optimise in the clients than anything fundamental so far though

So still to early to call the next level above 100M; but we might be surprised how high it is 😉
makes one wonder why we chose to glue ourselves to 30M for 3.5 years 🙈

**bridge-bot** 16:54
<ben_a_adams>
[attachment: file_15.jpg]

**bridge-bot** 16:54
<adietrichs> re: **@ben_a_adams**
> 
I take this as an endorsement of multidim fee markets (so that there are many gas limits) haha

**bridge-bot** 16:55
<ben_a_adams> re: **@adietrichs**
> makes one wonder why we chose to glue ourselves to 30M for 3.5 years 🙈
Sequencing? Were some EIP fixes needed, like couldn't have raised calldata without blobs etc

**bridge-bot** 16:56
<ben_a_adams> Well could have added a cap on block size 😅

**bridge-bot** 16:57
<FunnyGiulio> re: **@ben_a_adams**
> Well could have added a cap on block size 😅
try 🙂

**bridge-bot** 16:57
<FunnyGiulio> should be simple enough - I would implement it in Erigon but i am actually in vacation for eastern

**bridge-bot** 16:58
<adietrichs> re: **@ben_a_adams**
> PandaOps have some interesting test cases that show a bunch of stuff at much higher gas; mostly things to optimise in the clients than anything fundamental so far though

So still to early to call the next level above 100M; but we might be surprised how high it is 😉
to be fair, this is still a bit "I believe it when I see it" - my feeling is that it will not be trivial to work through the bottlenecks to even get to 100M

**bridge-bot** 16:58
<FunnyGiulio> have you guys tried spamming modexp yet?

**bridge-bot** 16:58
<adietrichs> re: **@FunnyGiulio**
> should be simple enough - I would implement it in Erigon but i am actually in vacation for eastern
ah, didn't know this entire conversation was you recreationally chatting

**bridge-bot** 16:58
<KamilChNethermind> re: **@FunnyGiulio**
> have you guys tried spamming modexp yet?
Actually working on that rn

**bridge-bot** 16:59
<FunnyGiulio> re: **@adietrichs**
> ah, didn't know this entire conversation was you recreationally chatting
had some time to kill 🙂

**bridge-bot** 17:00
<adietrichs> re: **@FunnyGiulio**
> have you guys tried spamming modexp yet?
but we ship the modexp fix together with the size cap in fusaka, right?

**bridge-bot** 17:00
<ben_a_adams> Could go full solana and say a tx can only be 1232 bytes; meaning 8511 txs in a 10MiB block for 178.7MGas just on the 21k tx fee and no cap needed ;)

**bridge-bot** 17:00
<FunnyGiulio> re: **@adietrichs**
> but we ship the modexp fix together with the size cap in fusaka, right?
ah right - i forgot

**bridge-bot** 17:01
<ben_a_adams> re: **@ben_a_adams**
> Could go full solana and say a tx can only be 1232 bytes; meaning 8511 txs in a 10MiB block for 178.7MGas just on the 21k tx fee and no cap needed ;)
Oh actually is a lot of calldata in 1232 bytes, so would be a lot more gas used

**bridge-bot** 17:04
<ben_a_adams> 190MGas and 8.5k txs if all were 1.2kiB, zeros and did no work; and strangely, just under the 10MiB cap 🤔 At 9.9998MiB

**bridge-bot** 17:05
<FunnyGiulio> I still think that if you need a limit, it is better to add the direct constraint

**bridge-bot** 17:06
<ben_a_adams> Just playing :)

**bridge-bot** 17:07
<ben_a_adams> Would have to do 35 txs with that cap to post a ZK-SNARK; which is a bit silly

**bridge-bot** 17:09
<ben_a_adams> bot posts edits to discord 😅

**bridge-bot** 17:10
<ben_a_adams> No Chatham House Rule here :)

**bridge-bot** 17:11
<timbeiko> re: **@vdWijden**
> Can we make this group private again please <@552133098075193354> ?
I don't think we should. IMO there's a lot of value to be discussing these improvements in an open way, as it is one of the most requested things by the community. 

That said, I realize there are some more sensitive/speculative scenarios we may want to discuss privately. I'd propose having a separate, private, chat for just EL devs to go into these details, but default to have everything that can be public here.

If people are OK with that, I can create a separate chat and change the group names to make it clear which is which 😊

**bridge-bot** 17:12
<ben_a_adams> Moar Gas limit testing 😅

**glt80_79636** 17:40
From an user: I find this discussion really interesting, so keep as public as you can 🙏

**bridge-bot** 17:41
<KamilChNethermind> By mistake made a no finality test :D
[attachment: file_16.jpg]

**bridge-bot** 17:41
<KamilChNethermind> Restarted 70% of valdiators as tx pool had 70k transactions each 2Mgas :D

**bridge-bot** 17:41
<KamilChNethermind> And eventually it is getting back to live

**bridge-bot** 18:20
<nero_eth> Why is the zero-bytes worst case refered here, isn't p2p compressed? I though we were talking about some engine api limit where data is uncompressed

**bridge-bot** 18:22
<ben_a_adams> re: **@nero_eth**
> Why is the zero-bytes worst case refered here, isn't p2p compressed? I though we were talking about some engine api limit where data is uncompressed
uncompressed size is the constraint; can construct zip bombs in compressed sizes that are disproportionally large

**bridge-bot** 18:23
<nero_eth> So it's not a p2p but engine api limit? P2P would deal with the small compressed object.

**bridge-bot** 18:23
<FunnyGiulio> re: **@nero_eth**
> So it's not a p2p but engine api limit? P2P would deal with the small compressed object.
chck is on uncompressed

**bridge-bot** 18:24
<FunnyGiulio> i mean both tbh

**bridge-bot** 18:24
<ben_a_adams> re: **@nero_eth**
> So it's not a p2p but engine api limit? P2P would deal with the small compressed object.
In 42kiB you can create a 4.5 PiB uncompressed payload; which would destroy any node's ram (and disk as is 1000x recommended disk size)

**bridge-bot** 18:25
<ben_a_adams> So you stop decompressing at 10MiB and reject

**bridge-bot** 18:27
<nero_eth> how would that work, using snappy compression?

**bridge-bot** 18:28
<FunnyGiulio> re: **@nero_eth**
> how would that work, using snappy compression?
much better but it does not really matter

**bridge-bot** 18:28
<FunnyGiulio> because a check on uncompressed is still needed

**bridge-bot** 18:30
<nero_eth> yeah snappy is inefficient here. With 36m, we get to 3.43 Mib. 3x gives us the 100m gas..

**bridge-bot** 18:32
<ben_a_adams>
[attachment: file_17.jpg]

**bridge-bot** 18:34
<ben_a_adams> Recommendation, limit amount that can be decompressed

**bridge-bot** 18:36
<ben_a_adams> Looks like snappy is x21 for 0 bytes

**bridge-bot** 18:36
<nero_eth> re: **@ben_a_adams**
> 
yeah, we knew about this big gap between compressed and uncompressed sizes for zeros for over a year. The problem is see with big objects is bandwidth - but this then only applies to compressed sizes. You cannot do zip bombs with also consuming computation because the pricing for non-zeros is significantly higher.

**bridge-bot** 18:37
<ben_a_adams> re: **@nero_eth**
> yeah, we knew about this big gap between compressed and uncompressed sizes for zeros for over a year. The problem is see with big objects is bandwidth - but this then only applies to compressed sizes. You cannot do zip bombs with also consuming computation because the pricing for non-zeros is significantly higher.
So if was 10MiB for compressed, that would be 210MiB uncompressed

**bridge-bot** 18:37
<ben_a_adams> re: **@nero_eth**
> yeah, we knew about this big gap between compressed and uncompressed sizes for zeros for over a year. The problem is see with big objects is bandwidth - but this then only applies to compressed sizes. You cannot do zip bombs with also consuming computation because the pricing for non-zeros is significantly higher.
Doesn't matter; decompression is before running it

**bridge-bot** 18:38
<ben_a_adams> You don't need to pay anything

**bridge-bot** 18:41
<ben_a_adams> Isn't about good actors properly paying for tx; is fast reject for badactors

**bridge-bot** 18:42
<nero_eth> re: **@ben_a_adams**
> So if was 10MiB for compressed, that would be 210MiB uncompressed
With 36m, the max compressed is ~1.3 MiB. 
Downloading and unpacking 0.5 MiB object and get a 10 MiB object isn't a problem since you do it locally. Those 10mib would come with no execution.
Not saying we shouldn't fix the limit but saying "10 MiB compressed" is far from realistic.

**bridge-bot** 18:43
<ben_a_adams> re: **@nero_eth**
> With 36m, the max compressed is ~1.3 MiB. 
Downloading and unpacking 0.5 MiB object and get a 10 MiB object isn't a problem since you do it locally. Those 10mib would come with no execution.
Not saying we shouldn't fix the limit but saying "10 MiB compressed" is far from realistic.
Ignore gas limit; thats only applied on executing block, you have to decompress it before the gaslimit is applied and block may be intentionally invalid

**bridge-bot** 18:47
<ben_a_adams> re: **@ben_a_adams**
> Ignore gas limit; thats only applied on executing block, you have to decompress it before the gaslimit is applied and block may be intentionally invalid
If you want to troll the network and pay Eth for it that's one thing; but you shouldn't be able to do it for free 😉

**sky.cactus** 19:13
Why does being public cause you to be unable to discuss freely?

**glasscipher** 19:17
I believe the issue is that discussing certain bugs in public might motivate malicious actors

**sky.cactus** 19:17
I can't imagine anything other than critical security vulnerabilities in clients that affect mainnet being worthy of keeping private, and it is incredibly worrying to me that people are even considering, much less lobbying for, more private communication.  It feels like that goes strongly against the ethos of Ethereum Core Development.  cc <@552133098075193354>

**sky.cactus** 19:18
Are we talking about bugs that are live on mainnet, exploitable today, and not already disclosed or well known?

**sky.cactus** 19:18
e.g., 0-days

**bridge-bot** 19:18
<ben_a_adams> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: Why does being public cause you to be unable to discuss freely?
Discovered vulnerabilities and we can't be rude to each other and say their clients are weaksauce 😉

**glasscipher** 19:19
Even if we aren't talking about known zero-days, discussions might uncover them.

**sky.cactus** 19:19
In the case of the former, I feel like that should be discussed in a security war room with maybe 5 people, not in a channel discussing gas limit testing with many people.  In the case of the latter, I see no reason why you can't call out clients as weak sauce in public.  😄

**bridge-bot** 19:20
<ben_a_adams> Other Ethereum clients

**sky.cactus** 19:21
I see no problem with calling out any client as weak sauce in public.  😄

**bridge-bot** 19:21
<ben_a_adams> hmm doesn't delete messages; this bridge bot is weaksauce

**glasscipher** 19:21
Neither do I, but that wasn't my point

**sky.cactus** 19:21
I believe this simplifies to the argument that nothing should be open source because people may find and exploit bugs.

**sky.cactus** 19:22
Any discussion about any code or protocol or testing may reveal bugs that are exploitable by people.  I don't think this being a possibility means that we should start engaging in closed source development practices.

**ben_a_adams** 19:23
Basically we are trying to attack and find where and how every EL breaks; to then fix it. Is more likely that it will uncover 0-days than other conversations (or people reading it think of how to extend the issues into a 0-day, that we might not have noticed)

**glasscipher** 19:24
No, having a private discussion doesn't mean closing source.

**sky.cactus** 19:24
It is a closed source development practice, even if you open source the code in the end, the process is happening behind closed doors (contrary to the open source ethos).

**ben_a_adams** 19:25
but is also valuable discussions on consequences and how to resolve by EIPs (if needed) that should probably be public so is a balance

**glasscipher** 19:25
"closed source development practice" -- don't know who writes the rules on that. is private disclosure of 0-days a closed source dev practice?

**sky.cactus** 19:25
I agree that there are risks to open source development.  Obfuscation and closed door practices provide a small amount of protection.  However, the general claim is that the benefits of open development practices and source outweigh the risks save for discussion about found 0-days.

**glasscipher** 19:26
we are kind of veering off topic. maybe this discussion should be had in a different channel

**ben_a_adams** 19:26
Vulnerability testing is normally private even in open source

**ben_a_adams** 19:26
I think that's the main contention

**ben_a_adams** 19:27
Hopefully all the issues are above the current gaslimit though 🙂

**sky.cactus** 19:27
Happy to move it to a different channel.  I do think it is an important conversation to have.  I feel Ethereum has been drifting away from its historic "radically open" ethos lately with all of the secret Telegram Channels and such so I would like to continue this discussion *somewhere*.  This isn't the first channel that has been revealed to be a secret channel that a privileged group has access to and the public doesn't.

**ben_a_adams** 19:31
Isn't a very old channel 😅  And isn't really secret alpha other than where issues are; I imagine it was opened when their started to be more discussion of how to fix things that had protocol implications rather than just bug fixes to be done

**bridge-bot** 19:38
<ben_a_adams> Might set up UI on perfnet; see how unhappy it is

**bridge-bot** 19:55
<ben_a_adams> Spicy

**bridge-bot** 20:02
<notnotstorm_p> > it is incredibly worrying to me that people are even considering, much less lobbying for, more private communication

> engaging in closed source development practices

> I feel Ethereum has been drifting away from its historic "radically open" ethos lately

this is tbh a ridiculous+impractical attitude. you can argue the utility of having this specific channel be open or closed but lets stop with the hyperbolic appeals to idealism without any consideration of specifics. this is cia sabotage field manual style BS that has been harming ethereum core dev processes for years

there are many cases where it is good for communication to be open. there are many cases where it is good for it to be closed

I lean toward closed on this particular channel because it is somewhat security related and also there are other lines of communication that have been recently been growing for diseminating information about ethereum's gas limit

**bridge-bot** 21:10
<ben_a_adams>
[attachment: file_18.jpg]

**bridge-bot** 21:32
<MarekM25> re: **@ben_a_adams**
> 
We've just started, and Ben is already moving to the moon

**bridge-bot** 21:35
<ben_a_adams> Needed a logo for the UI
[attachment: file_19.jpg]

**bridge-bot** 21:36
<sophiagold0> Are we using gigagas.wtf?

**bridge-bot** 21:58
<timbeiko> re: **@sophiagold0**
> Are we using gigagas.wtf?
let me know where I should point it to 🫡

**bridge-bot** 22:01
<KamilChNethermind> I know which exact scenario will make each execution client happy so everyone should theoreically hit giga gas throughput - i can make separate dashboard just to show that :D

**bridge-bot** 22:16
<KamilChNethermind> Just now executing some precompile scenarios on perfnet if anyone wants to look at.
Results are pretty surprising - if you want some details reach me dm.

@vdWijden @FunnyGiulio @gakonst You can take a look at that as some sort of priority.

Those are avg 60Mgas blocks executing one of precompiles in loop (huge thanks @pk910 for help on that one).
[attachment: file_20.jpg]

**bridge-bot** 22:17
<shekhirin> same input for the precompile?

**bridge-bot** 22:18
<KamilChNethermind> nope

**bridge-bot** 22:18
<KamilChNethermind> as PK said "init code is executed once before the loop (and prepares the memory layout for the precompile call)
the loop is really short and just calls the precompile"

**bridge-bot** 22:18
<FunnyGiulio> I actually would have bet Erigon to be the slowest

**bridge-bot** 22:18
<KamilChNethermind> And then is passed along to other call

**bridge-bot** 22:19
<FunnyGiulio> Anyway we got some optimizations going so hopefully it will be fixed soonish

**bridge-bot** 22:19
<pk910> there is a loop that uses the result of each call as input for the next call.  so input differs.
we've just added some initial randomness so even the first tx has random input based on blockhash / origin

**bridge-bot** 22:19
<FunnyGiulio> What precompile is this?

**bridge-bot** 22:19
<shekhirin> no two inputs are identical, all different?

**bridge-bot** 22:20
<pk910> I think the screenshot above had duplicates, as each tx bundle started with the same input, so these were equal.
the updated code should really be random.  curius if the graph changed?

**bridge-bot** 22:21
<KamilChNethermind> Now got second version of that from pk and is running - for sure affected nethermind perf

**bridge-bot** 22:21
<KamilChNethermind> Others feel not affected

**bridge-bot** 22:21
<KamilChNethermind> You can see old vs new
[attachment: file_21.jpg]

**bridge-bot** 22:22
<shekhirin> still a huge diff, very interesting!

**bridge-bot** 22:23
<FunnyGiulio> What precompile are we running?

**bridge-bot** 22:23
<pk910> modexp
with 512B base/modulus  &  133713371337 as exponent

**bridge-bot** 22:24
<KamilChNethermind> cc @lrozmej <@316280621783580673> maybe worth analyzing

**bridge-bot** 22:40
<KamilChNethermind> @FunnyGiulio Noticed in Erigon now when trying another scenario that I'm getting plenty of such Warns and it seems Erigon stuck
[attachment: file_22.jpg]

**bridge-bot** 22:40
<KamilChNethermind> Oh, exactly when I sent it it got scared and moved

**bridge-bot** 22:44
<KamilChNethermind> Happy Weekend everyone! :D We all are giga!
[attachment: file_23.jpg]

**bridge-bot** 22:54
<FunnyGiulio> We are all giga on this blessed day

**bridge-bot** 22:57
<ben_a_adams> re: **@timbeiko**
> let me know where I should point it to 🫡
Can do 172.191.169.70 if you want

Goes here https://teragas.wtf/ 

(looks better on wide+tall screen, rather than mobile)

**bridge-bot** 22:58
<ben_a_adams>
[attachment: file_24.jpg]

**bridge-bot** 23:09
<timbeiko> re: **@ben_a_adams**
> Can do 172.191.169.70 if you want

Goes here https://teragas.wtf/ 

(looks better on wide+tall screen, rather than mobile)
ok I don't know what happened but it seems like I messed up transferring the domain a while back and it's now in cloudflare purgatory 😅

**bridge-bot** 23:10
<ben_a_adams> re: **@timbeiko**
> ok I don't know what happened but it seems like I messed up transferring the domain a while back and it's now in cloudflare purgatory 😅
guess we'll have to work out how to go 1,000,000Mgas blocks then for https://teragas.wtf/

**bridge-bot** 23:12
<ben_a_adams> Why did you x27000 L1 gas? Wasn't the target x10?

Well you see Tim messed up the domain names and it was easier to do that

😉

**bridge-bot** 23:17
<ben_a_adams> gigagas would be better though 😅

gaslimit is 4GGas after all


### 2025-04-26

**killari.** 07:07
how has the research on state rent been progressing? Shouldn't that be deployed before increasing gas limit to make state sustainable?

**bridge-bot** 11:35
<FunnyGiulio> Can we start a "fusakaBump" net with 150M gas and 12 sec slot times?

**bridge-bot** 11:36
<FunnyGiulio> I think gigagas perfnet is cool but we need to focus on the least cool sounding realistic target first and foremost

**bridge-bot** 12:24
<ben_a_adams> re: **@FunnyGiulio**
> Can we start a "fusakaBump" net with 150M gas and 12 sec slot times?
Can do if we have a controlled validator set

**bridge-bot** 12:45
<KamilChNethermind> re: **@FunnyGiulio**
> Can we start a "fusakaBump" net with 150M gas and 12 sec slot times?
What if for the purpose of fusaka we will stick with 4 sec slots and 150mgas limit on perfnet?
Gas limit we can easily adjust - almost sure we will work well here in majority of scenarios - then we are 3x more confident we will work on 12, right? :)

**bridge-bot** 12:58
<FunnyGiulio> I would do 12 seconds still

**bridge-bot** 12:59
<FunnyGiulio> you want to answer the question: can all clients work under the target constraints? I think that if overexaggerating with the extreme cases, we will undertest what actually matters.

Additionally, it paints a clear picture of what to actually prioritize

**bridge-bot** 13:00
<FunnyGiulio> you want to prioritize issues at 150M with 12 seconds, not issues that come out at 4 GGas with 4 seconds. the same issues will come out yes - but there will be more in the latter case which would obfuscate what clients need to work on

**bridge-bot** 13:04
<ben_a_adams> re: **@FunnyGiulio**
> I would do 12 seconds still
Dial down to 150M ok still at 4 secs?

I think we might have to start from genesis to change slot? (as there is no mechanism in protocol to change, so could be messy)

**bridge-bot** 13:05
<ben_a_adams> Then see how it goes; if problems, then change slot time

**bridge-bot** 13:05
<FunnyGiulio> re: **@ben_a_adams**
> Dial down to 150M ok still at 4 secs?

I think we might have to start from genesis to change slot? (as there is no mechanism in protocol to change, so could be messy)
ah ok I was thinking of a separate devnet

**bridge-bot** 13:06
<FunnyGiulio> I think - we need to start with 150M gas and then move to teragas. also need a proper framework for testing it. maybe a per-client checklist to fill to consider a block limit viable?

**bridge-bot** 13:07
<FunnyGiulio> I think testing teragas is kind of a pre-optimization

**bridge-bot** 13:07
<KamilChNethermind> Extrapolation and testing much higher shows some optimizations in clearer way (harder to catch few ms differences between 30 and 36 mgas than 30 vs 300)

**bridge-bot** 13:07
<ben_a_adams> re: **@FunnyGiulio**
> I think testing teragas is kind of a pre-optimization
4GGas, not teragas :D

Allows testing without worrying about gas price skyrocketing

**bridge-bot** 13:09
<FunnyGiulio> it was an hyperbole

**bridge-bot** 13:09
<FunnyGiulio> anyway I just think we need to prioritize the right things first

**bridge-bot** 13:09
<FunnyGiulio> 4 GGas does show something but it also shows too much, i think it is more of an after-thought. I am fine with having 2 separate testnets btw, I think the giga-perfnet is still useful ofc

**bridge-bot** 14:42
<gakonst> Btw I know we opened the chat bc we bridged it but would be good to keep norms super technical and nuanced / not optimizing for us shipping updates to twitter

**bridge-bot** 14:48
<gakonst> (Sorry David love you just taking the opportunity for the broader chat norms)

**bridge-bot** 14:52
<DavidHoffman> I know my place in this group 😂

**killari.** 17:35
whats the worst case scenario for state growth with 150m gas?

**bridge-bot** 17:37
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <killari.> whats the worst case scenario for state growth with 150m gas?
There is no such thing as a worst case state growth. It is not a realistic evaluation when it comes to increase in DB size as it would be a very expensive attack. It should be around 150 GB/yr

**killari.** 17:38
its not really an attack as storing data to chain is a reasonable usecase for blockspace

**killari.** 17:40
storing data to a platform that promises to store it forever, it sounds really cheap with current prices

**bridge-bot** 17:42
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <killari.> storing data to a platform that promises to store it forever, it sounds really cheap with current prices
The worst case is essentially buying every single block for one year and just maximize state growth

**bridge-bot** 17:43
<notnotstorm_p> 30M gas per block was somewhere between 3GB - 6GB per month of state growth. extrapolate from there

**bridge-bot** 17:43
<notnotstorm_p> (30M gas limit, not gas target)

**killari.** 17:45
wouldnt it make sense to add a ceiling for state growth? I feel it makes sense design against worst cases

**killari.** 17:45
"a block can only produce X new slots"

**bridge-bot** 17:46
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <killari.> "a block can only produce X new slots"
This is a bit far and worst case state growth is not really a thing

**bridge-bot** 17:46
<FunnyGiulio> There are some considerations to be made

**killari.** 17:47
How its not a thing?

**killari.** 17:48
it gives a ceiling value on how much storage you need for a node

**bridge-bot** 18:06
<vdWijden> I think some "expiring storage segment" should be worked on more. Similar to TStore, where you can choose to store stuff for a set period of time (expiring in 1 year, renewed on updates, lost when expired) with a big discount to sstore. Pretty sure lots of contracts would take advantage of that. E.g. mev bots don't really care if their slots expire in a year if they target a specific arbitrage. Would basically give us state expiry for cheap without breaking existing contracts

**bridge-bot** 18:24
<notnotstorm_p> expiry could help a bit but Id expect the impact to be small because most contracts are things like tokens that want permanent storage
[attachment: file_25.jpg]

**bridge-bot** 18:25
<FunnyGiulio> state cap is kind of an impossible problem imo

**bridge-bot** 18:25
<FunnyGiulio> state grows as a function of demand and you cannot "cap" demand but i digress

**bridge-bot** 18:26
<shekhirin> re: **@notnotstorm_p**
> expiry could help a bit but Id expect the impact to be small because most contracts are things like tokens that want permanent storage
XEN 🫶

**bridge-bot** 18:29
<notnotstorm_p> it's possible to modify fees or mechanisms or parameters to affect the state growth rate. but it needs to be done with detailed consideration of all the consequences. it's unclear whether expiry or fee markets or price changes are the best way to handle it

**killari.** 18:33
you can cap supply

**bridge-bot** 18:33
<ben_a_adams> re: **@gas_limit_testing_bot**
> <killari.> [reply]: you can cap supply
of what?

**killari.** 18:33
right. I think this should be figured out before increasing gas limit. As gas limit just brings more baggage that ethereum has to store

**killari.** 18:34
of state growth. Eg, make it a consensus rule that a block cannot store more than X new storage slots

**bridge-bot** 18:34
<FunnyGiulio> state cap is probably impossible. if L1 becomes valuable you need more storage slots period

**bridge-bot** 18:34
<FunnyGiulio> i do not think you can figure it out. low gas limit essentially leads to that

**killari.** 18:35
then the value of storage slots increase while the ceiling is hit. Just like gas

**bridge-bot** 18:35
<FunnyGiulio> but then this is just akin to what the gas limit does

**killari.** 18:35
state rent is even better, it also puts cap

**killari.** 18:35
right, state rent and deprication is better

**killari.** 18:36
blobs are kind of that

**bridge-bot** 18:38
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <killari.> [reply]: right, state rent and deprication is better
it's not obvious that these are good solutions

**killari.** 18:39
agree. I think its obvious that infinite state growth is obviously bad solution too

**bridge-bot** 18:39
<FunnyGiulio> It's not obvious that state capping is even possible without hurting ethereum

**bridge-bot** 18:39
<notnotstorm_p> and state growth is not a good reason to delay gas limit increases, until the gas limit becomes very large

**killari.** 18:40
what does it mean "hurting ethereum". Thats very subjective

**killari.** 18:40
why its not?

**killari.** 18:40
ethereum gets all the time harder and harder to run. We have all the time less and less people running nodes on their machines

**bridge-bot** 18:41
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <killari.> [reply]: why its not?
the gas limit has not kept up with the significant advancements to software and hardware over the past 4 years, including RAM and storage

**bridge-bot** 18:42
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <killari.> ethereum gets all the time harder and harder to run. We have all the time less and less people running nodes on their machines
this isn't true. it's cheaper and easier now than it was 4 years ago, thanks to advancements in hardware and software

**killari.** 18:43
any data to back this up?

**killari.** 18:43
I found it easier to run node 4 years ago

**killari.** 18:43
I didnt need as big as disk as I need now

**bridge-bot** 18:43
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <killari.> [reply]: any data to back this up?
node clients have much better UX than they used to

hardware has gotten cheaper across the board

can see some storage projections here https://www.paradigm.xyz/2024/05/how-to-raise-the-gas-limit-2

**killari.** 18:45
the summary of that ethereums storage requirements keep growing?

**killari.** 18:46
consumer laptop doesn't have 500gb to spare to run ethereum node along with other stuff still

**bridge-bot** 18:46
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <killari.> the summary of that ethereums storage requirements keep growing?
they do keep growing, which is expected for any blockchain

but notably they have grown much slower than hardware $/GB cost

**killari.** 18:47
its not really expected for any blockchain. You can cap the growth

**killari.** 18:47
one easy solution would be to set gas limit to minimal and only have blobs for example

**bridge-bot** 18:49
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <killari.> one easy solution would be to set gas limit to minimal and only have blobs for example
lowering the gas limit is an extreme minority opinion with lots of negative consequences

**bridge-bot** 18:50
<notnotstorm_p> the purpose of this chat is figuring out ways to raise the gas limit

**killari.** 18:50
do you have data on this claim?

**killari.** 18:51
how many people running nodes are saying that we shuld just keep increasing the node costs?

**killari.** 18:52
Ethereum loses credible neutrality if its only run in data centers

**bridge-bot** 18:52
<ben_a_adams> re: **@gas_limit_testing_bot**
> <killari.> how many people running nodes are saying that we shuld just keep increasing the node costs?
Used to have to buy a new gpu each year to be competitive Eth mining which was far more expensive

**bridge-bot** 18:54
<ben_a_adams> Is $300 for a 4GB nvme drive; isn't exactly data center only level hardware

**bridge-bot** 18:54
<FunnyGiulio> re: **@ben_a_adams**
> Is $300 for a 4GB nvme drive; isn't exactly data center only level hardware
Damn expensive 4 GB

**bridge-bot** 18:54
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <killari.> Ethereum loses credible neutrality if its only run in data centers
no one is arguing ethereum should be run only in data centers

**killari.** 18:56
me neither. The harder its run locally, the more users run it on data center

**bridge-bot** 18:57
<FunnyGiulio> Hisotry expiry full rollout happening next year will decrease the requirements below 500 GB

**bridge-bot** 18:57
<FunnyGiulio> After that to fill 2 TB of mostly state you need a decade or so

**killari.** 18:57
thats not for laptop I imagine?

**bridge-bot** 18:57
<FunnyGiulio> anyway this is offtopic for this chat

**bridge-bot** 18:57
<timbeiko> I don't think it's the most productive use of this channel to debate node requirements, as it's a pretty big can of worms that's tangential to the topic of actually testing the changes required to raise the gas limit. 

We do have an EIP to define target HW requirements. We should use that discussion thread to debate it: https://eips.ethereum.org/EIPS/eip-7870

**killari.** 18:57
right, lets do that first. You don't know if it will happen and how delayed it is

**bridge-bot** 18:58
<FunnyGiulio> This is a technical chat

**killari.** 18:58
this specs are for dedicated hardware?

**killari.** 19:03
I think those specs are way too much. Those are not really for consumer laptop that also does something else than run ethereum node

**sky.cactus** 19:09
<@552133098075193354> I think the problem is that the participants in this room are ignoring one of the axis of technical limitations (disk size) that need to be considered.  We could similarly ignore all CPUs less than 64 cores and IOPS less than 1M and figure out how much of a gas limit we can handle, but that isn't useful information.  We can trivially crank up the gas limit by just cranking the hardware requirements to server class, or DC clusters.  If we don't bound the discussion to some set of agreed hardware, it is a pointless discussion, even technically, I think.

**sky.cactus** 19:12
Also, things may have changed but 7870 was meant to just be an assertion of current hardware requirements, not meant to imply a target we are shooting for.  <@427491045308235776> can correct me here if I misunderstood or things have changed.  If that understanding is correct, then I don't think that EIP is the right place to discuss what the appropriate hardware target should be.

**ben_a_adams** 19:13
Nor is this chat the right place to debate what the recommended hardware should be

**bridge-bot** 19:14
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: <@552133098075193354> I think the problem is that the participants in this room are ignoring one of the axis of technical limitations (disk size) that need to be considered.  We could similarly ignore all CPUs less than 64 cores and IOPS less than 1M and figure out how much of a gas limit we can handle, but that isn't useful information.  We can trivially crank up the gas limit by just cranking the hardware requirements to server class, or DC clusters.  If we don't bound the discussion to some set of agreed hardware, it is a pointless discussion, even technically, I think.
no one is arguing for hardware spec's only possible in a datacenter and no one is treating these issues trivially. the whole point of this chat is to make gas increases rigorous, unlike all of the gas limit increases of the past

**sky.cactus** 19:14
What is the goal/purpose of gas limit testing if there is no hardware constraints?

**ben_a_adams** 19:15
There are hardware constraints here https://eips.ethereum.org/EIPS/eip-7870

**sky.cactus** 19:15
I support that, but part of the impact of gaslimit increases is disk space usage, so leaving it out of a technical discussion about what is "safe" feels like we are ignoring a big (arguably primary) part of why we have gas limits.

**ben_a_adams** 19:15
The purpose of this chat is to find the issues in the software

**bridge-bot** 19:16
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: I support that, but part of the impact of gasli it increases is disk space usage, so leaving it out of a technical discussion about what is "safe" feels like we are ignoring a big (arguably primary) part of why we have gas limits.
this issue is not being ignored. I wrote a big analysis of disk usage here https://www.paradigm.xyz/2024/05/how-to-raise-the-gas-limit-2

that analysis concluded that we have significant storage runway for state growth, especially once 4444 is fully rolled out

**killari.** 19:17
it reads on that EIP: "benchmarks and decision-making will be made with respect to these recommendations."

**ben_a_adams** 19:18
We aren't making decisions, we are finding issues in the software and fixing them

**sky.cactus** 19:18
150M gas is up to 500GB/year without any indexes or merkle tree Metadata (if my math is right).  I don't see how that is at all sustainable while keeping under 4TB disk requirement currently listed on 7870.

**sky.cactus** 19:19
I still don't understand to what end if we can't increase the gas limit past 30M for disk space reasons.  Why devote the effort to optimize something that cannot increase for unrelated reasons?

**killari.** 19:21
you could pump gas limit and significantly increase gas costs for storage :)

**bridge-bot** 19:22
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: 150M gas is up to 500GB/year without any indexes or merkle tree Metadata (if my math is right).  I don't see how that is at all sustainable while keeping under 4TB disk requirement currently listed on 7870.
150M would be more like 180GB-360GB per year including indexes. which would be sustainable for at least 4+ years on 4TB drives, possibly much longer depending on future advancements in software/protocols

**sky.cactus** 19:22
I suppose that is fair.  Turn storage costs up to 200,000 per slot and then increase the gas limit by 10x.

**killari.** 19:22
after 4 years, we change eip-7870 for new requirements?

**bridge-bot** 19:23
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <killari.> [reply]: after 4 years, we change eip-7870 for new requirements?
seems reasonable

**bridge-bot** 19:23
<ben_a_adams> re: **@gas_limit_testing_bot**
> <killari.> [reply]: after 4 years, we change eip-7870 for new requirements?
depends on how advanced zk is by that time also

**killari.** 19:23
I don't find it reasonable

**bridge-bot** 19:24
<FunnyGiulio> this is a technical chats not meant to host personal opinions on Ethereum's direction

**bridge-bot** 19:25
<KamilChNethermind> Hardware evolves - so in 20 years we should still support mid-end hardware From 2025? We stuck then and will be hated because of not enough scaling

**sky.cactus** 19:25
Hmm, `(150M / 20k) * 32 * 5 * 60 * 24 * 365 / 1024 / 1024 / 1024`?

**ben_a_adams** 19:25
Do you never close or switch off your laptop; because its running a node? Might not really be the best device type to run a node

**killari.** 19:26
I don't run a node on laptop as its not possible

**sky.cactus** 19:26
It used to be.  The problem is that it no longer is and every year hardware requirements go up relative to what people actually have at home.

**killari.** 19:27
I bought a new laptop too, and I don't have 4tb to spare with all those other requirements either

**sky.cactus** 19:27
I also used to run a node on my gaming PC, but I don't anymore because of requirements increasing faster than my hardware.  Then one of my home "servers" that is always on, but that doesn't work anymore either.

**bridge-bot** 19:27
<KamilChNethermind> As mentioned above - this group was Initially created for finding edge cases on real environment not to get suprised when we will go up and notice bottlenecks which we can easily miss when increasing gas slowly - 150mgas is not short term (months meaning for sure) - we should keep that in mind but focus on nearest goal which is 60 and for sure wont make state bloat especially that 4444 is ongoing effort.

**bridge-bot** 19:28
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: Hmm, `(150M / 20k) * 32 * 5 * 60 * 24 * 365 / 1024 / 1024 / 1024`?
napkin math is

30M gas limit --> state growth between 3GB/month and 6GB/month

150M gas limit --> state growth between 15GB/month and 30Gb/month

**sky.cactus** 19:28
By definition 60M will bloat state at 2x the speed compared to 30M.  30M was already causing a decrease in home operated nodes, so 60M will double that rate of attrition.

**sky.cactus** 19:29
Ah, this assumes that when gas costs go down state relative to compute remains stable, but I don't think we can assume that.  If gas cost is 0.1 nanoeth/gas it makes sense to use ethereum for personal storage.

**bridge-bot** 19:29
<KamilChNethermind> State on Snap synced node in neth is now 170gb - allow ing to drop entire history and keep it with portal we are quite far From 4tb for sure - even with 300 GB per year

**killari.** 19:30
does it generate temp files or is 250gb enough for it to fully operate?

**bridge-bot** 19:32
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: By definition 60M will bloat state at 2x the speed compared to 30M.  30M was already causing a decrease in home operated nodes, so 60M will double that rate of attrition.
this is empirically incorrect. ethereum state growth was historically at its highest when tx fees were at their highest

I dont think this is a reasonable concern in any case. ppl are never going to be doing this at any scale that matters

**bridge-bot** 19:32
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: Ah, this assumes that when gas costs go down state relative to compute remains stable, but I don't think we can assume that.  If gas cost is 0.1 nanoeth/gas it makes sense to use ethereum for personal storage.
this is empirically incorrect. ethereum state growth was historically at its highest when tx fees were at their highest

I dont think this is a reasonable concern in any case. ppl are never going to be doing this at any scale that matters

**bridge-bot** 19:33
<KamilChNethermind> Still - what we do here is to find issues other than know risks to have full picture and make wise decisions.

State growth is risk but not risk in short or even mid term assuming how we want to progress.

Lets focus on what is needed for now.

**sky.cactus** 19:33
If you make infinite storage cheap enough, companies will use Ethereum as data backup system.  From this we can assert that there exists a lower bound gas price at which unbounded storage is interested.  It is probably a fairly smooth curve of unknown shape between that and where we are now, but I think it is quite reasonable to assume that the lower gas prices go, the more people will use Ethereum for storage rather than compute.

**sky.cactus** 19:34
I think this is the core disagreement, "how we want to progress" is the discussion Killari and I are trying to have, but others in this room seem to have already decided how Ethereum is going to progress, and there is no place for us to go to actually discuss how Ethereum should progress.

**bridge-bot** 19:35
<ben_a_adams> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: I think this is the core disagreement, "how we want to progress" is the discussion Killari and I are trying to have, but others in this room seem to have already decided how Ethereum is going to progress, and there is no place for us to go to actually discuss how Ethereum should progress.
The room is called "gas limit testing"; this isn't a philosophical research group about ethereum's direction

**sky.cactus** 19:35
This has historically been a problem with ACD, where there is a strong push to keep discussions "purely technical", but many proposals over time have gone through without having the "should we" discussion because by the time the technical discussion is done, it is assumed by all of the core devs that there must be agreement on direction.

**bridge-bot** 19:35
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <sky.cactus> If you make infinite storage cheap enough, companies will use Ethereum as data backup system.  From this we can assert that there exists a lower bound gas price at which unbounded storage is interested.  It is probably a fairly smooth curve of unknown shape between that and where we are now, but I think it is quite reasonable to assume that the lower gas prices go, the more people will use Ethereum for storage rather than compute.
no one is talking about making infinite storage or making it cheap enough for any kind of scale. seriously

**sky.cactus** 19:38
I have been around core dev process long enough to know that there is, pseudo-intentionally, no place to have the "should we" discussion.  It is frustrating for those of us that want to express thoughts/opinions on the "should we" topic because at best we are told to go somewhere no one is listening to shout into the wind.  The reason these "purely technical' channels keep attracting "should we" discussions is because people have learned that is the only way to get heard.  FWIW, I have been on the other side of this discussion in the past (long ago), arguing that we should keep some communication channel purely technical and telling people to "go somewhere else" if they want to voice their philosophical disagreement, so I can appreciate your frustration with people like me showing up with "should we" comments.

**bridge-bot** 19:40
<ben_a_adams> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: I have been around core dev process long enough to know that there is, pseudo-intentionally, no place to have the "should we" discussion.  It is frustrating for those of us that want to express thoughts/opinions on the "should we" topic because at best we are told to go somewhere no one is listening to shout into the wind.  The reason these "purely technical' channels keep attracting "should we" discussions is because people have learned that is the only way to get heard.  FWIW, I have been on the other side of this discussion in the past (long ago), arguing that we should keep some communication channel purely technical and telling people to "go somewhere else" if they want to voice their philosophical disagreement, so I can appreciate your frustration with people like me showing up with "should we" comments.
So you don't think we should test the software to find bugs and fix them; as its potentially against the direction Ethereum should go?

**sky.cactus** 19:42
I don't think you should prematurely optimize.  If we can't/won't raise the gas limit past 40M because of state growth reasons, then any effort to optimize clients to handle processing 100M gas is just wasted effort.

**bridge-bot** 19:42
<FunnyGiulio> uncategorized?

**bridge-bot** 19:42
<FunnyGiulio> issue is that this is a dev channel and I get a notification everytime someone sends a message. I would really prefer not to end up muting it

**sky.cactus** 19:42
This is a dev server, all channels are presumably "dev".

**sky.cactus** 19:43
If there was a place that people could go to actually engage with decision makers (core devs) on whether we *should* raise the gas limit that would be great.  I'm not aware of any.  Going to a channel everyone has muted isn't particularly useful.  The noise goes where the decision makers are listening, and like it or not core devs are the decision makers and core devs sit in channels like this one or private telegram channels, so that is where the dissenters are going to go to speak.

**bridge-bot** 19:44
<FunnyGiulio> well this is "gas limit testing"

**bridge-bot** 19:44
<FunnyGiulio> testing is not "debating"

**bridge-bot** 19:45
<shekhirin> re: **@timbeiko**
> I don't think we should. IMO there's a lot of value to be discussing these improvements in an open way, as it is one of the most requested things by the community. 

That said, I realize there are some more sensitive/speculative scenarios we may want to discuss privately. I'd propose having a separate, private, chat for just EL devs to go into these details, but default to have everything that can be public here.

If people are OK with that, I can create a separate chat and change the group names to make it clear which is which 😊
should we do it?

**bridge-bot** 19:45
<FunnyGiulio> I would actually propose to make the discord read only - i think this chat should be akin for a core-dev only chat because it is strictly about testing

**bridge-bot** 19:48
<KamilChNethermind> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: I don't think you should prematurely optimize.  If we can't/won't raise the gas limit past 40M because of state growth reasons, then any effort to optimize clients to handle processing 100M gas is just wasted effort.
Optimizing only when we decide to increase stops us and makes tech debt actually

**bridge-bot** 19:48
<sophiagold0> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: If there was a place that people could go to actually engage with decision makers (core devs) on whether we *should* raise the gas limit that would be great.  I'm not aware of any.  Going to a channel everyone has muted isn't particularly useful.  The noise goes where the decision makers are listening, and like it or not core devs are the decision makers and core devs sit in channels like this one or private telegram channels, so that is where the dissenters are going to go to speak.
I wrote an EIP proposing to raise the gas limit in Fusaka. Feel free to come on ACDE in two weeks to argue against it, but I ask that you leave this channel for the devs to coordinate about technical work

**sky.cactus** 19:50
I don't think this is true.  Once a decision is made to increase the gas limit, the work can begin to optimize clients to handle that new gas limit.  Doing that in advance does let you move quickly, but that isn't useful if you can't move quickly for other reasons (like disk usage).

**sky.cactus** 19:51
Last I checked your EIP doesn't have a gas limit suggestion in it.  Was this resolved?

**bridge-bot** 19:51
<sophiagold0> No, that’s part of what the people in this channel are working on

**sky.cactus** 19:53
Then it isn't a useful place to have a discussion about what the gas limit should be because I would just be arguing against a straw man and I almost guarantee that if I try to do that I'll be told "don't argue against a straw man".  I hope you can at least understand the frustration of having nowhere to voice these thoughts that is "appropriate".

**bridge-bot** 20:01
<vdWijden> I do agree that we should have a bigger discussion about state growth, especially since the access time grows logarithmic to the dataset size (at least). We have a grantee looking into what state growth does to our db implementation (pebble) and encourage other clients to do something similar

**bridge-bot** 20:02
<vdWijden> (Don't know if this channel, right now is the best place to discuss this)

**bridge-bot** 20:03
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <sky.cactus> Then it isn't a useful place to have a discussion about what the gas limit should be because I would just be arguing against a straw man and I almost guarantee that if I try to do that I'll be told "don't argue against a straw man".  I hope you can at least understand the frustration of having nowhere to voice these thoughts that is "appropriate".
I think we're at an impasse for now. you want the gas limit lowered. we want it raised. this is a working group for gathering evidence to justify a raise

you don't have to agree with every ethereum working group (I certainly don't). your concerns are valid and we've heard you out a couple times now in this channel. but this type of debate is not the mission of this channel, and if it happens often, then it just disrupts+obstructs development efforts which isn't fair or reasonable. there needs to be a channel for devs to tightly coordinate on these efforts to make them more effective

**bridge-bot** 20:05
<sophiagold0> re: **@vdWijden**
> I do agree that we should have a bigger discussion about state growth, especially since the access time grows logarithmic to the dataset size (at least). We have a grantee looking into what state growth does to our db implementation (pebble) and encourage other clients to do something similar
I believe Nethermind is working on a tool to synthetically generate very large state

**bridge-bot** 20:32
<ben_a_adams> https://x.com/ben_a_adams/status/1916228722065109195

**bridge-bot** 21:23
<notnotstorm_p> re: **@vdWijden**
> I do agree that we should have a bigger discussion about state growth, especially since the access time grows logarithmic to the dataset size (at least). We have a grantee looking into what state growth does to our db implementation (pebble) and encourage other clients to do something similar
what kinds of caching does geth use for storage slots? and how big are these caches?

**bridge-bot** 22:34
<timbeiko> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: I don't think this is true.  Once a decision is made to increase the gas limit, the work can begin to optimize clients to handle that new gas limit.  Doing that in advance does let you move quickly, but that isn't useful if you can't move quickly for other reasons (like disk usage).
To be clear, the decision *has* been made. We’ve agreed on the last 2 ACDEs that this is a priority for Fusaka (and before/beyond). 

Of course, we need to balance increasing the gas limit with other constraints, such as node requirements, client optimizations, etc. 

However, we should separate the “how” conversation (this chat) from the “if” one. Next ACDE would be a good place to bring up the “if” concerns.


### 2025-04-27

**bridge-bot** 00:39
<gakonst> re: **@FunnyGiulio**
> this is a technical chats not meant to host personal opinions on Ethereum's direction
+1 on this. Can we please keep the conversation specifically on optimization related topics? Else I suggest mods to adjust the channel rules/participants for the goal of the channel. We are talking about 1) data collection via devnets/benchmarks 2) techniques we can use to make our software faster or identify breaking points.

**bridge-bot** 00:41
<gakonst> Respect the chat goals or leave.

**bridge-bot** 00:42
<gakonst> Keep the chat open, fine with that. But respect the rules and dont undermine the convo.

**bridge-bot** 11:47
<MarekM25> re: **@vdWijden**
> I do agree that we should have a bigger discussion about state growth, especially since the access time grows logarithmic to the dataset size (at least). We have a grantee looking into what state growth does to our db implementation (pebble) and encourage other clients to do something similar
I do agree with Marius here, State growth is not only about disk growth, but also about other aspects (db degradation, snap sync effect). We need better data here

**ben_a_adams** 20:37
Here you go; can discussion on the eth magician's thread for this EIP (x100 gaslimit in 4 years) https://github.com/ethereum/EIPs/pull/9698

**bridge-bot** 21:55
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <ben_a_adams> [reply]: Here you go; can discussion on the eth magician's thread for this EIP (x100 gaslimit in 4 years) https://github.com/ethereum/EIPs/pull/9698
I like the attitude of this EIP but I also expect that waiting 2 years to 10x will end up being overly cautious

the primary objective of this working group should be 1) to inform what kind of gas limit schedule is realistic + safe and 2) to identify the bottlenecks that will appear at each level of the schedule

it would be great if we could work toward some sort of structured public deliverable that outlines every single bottleneck in the system and the amount of gas limit that each of those bottlenecks can support. this deliverable should make it easy to determine 1) what kind of gas limit is currently safe and 2) what improvements are needed to reach a given gas limit

I think Dankrad's new EIP is currently ok. but it would be a lot better if it was loosely based on this type of deliverable


### 2025-04-28

**bridge-bot** 00:09
<vb271828> separate thread:

Could we add short slot times to the perf nets?

**bridge-bot** 00:09
<vb271828> make an EIP to reduce slot length at some slot number, then actually implement it, and see how it affects clients

**bridge-bot** 00:09
<vb271828> also, what is the distribution of nodes on these nets like?

**bridge-bot** 00:10
<vb271828> ie. data center vs home, different continents

**bridge-bot** 00:16
<ben_a_adams> re: **@vb271828**
> separate thread:

Could we add short slot times to the perf nets?
We are running perfnet with 4sec slots currently; though if wanted to change mainnet would need a consensus forking mechanism in CLs. Would also be helpful for the perf net as not sure how to switch back to 12sec without restarting it 😅

/cc @KamilChNethermind @cbermudez97 for network make up; I think is geo-distributed, I'm running one node at home (UK); one node in East US datacenter (which is https://teragas.wtf/, as website is the node, piggybacking on JsonRPC webserver)

**bridge-bot** 00:20
<vb271828> ah ok good

**bridge-bot** 00:20
<vb271828> there is demand for reducing L1 slot times, it would be good to actually write the code path for making the L1 slot time decrease at some slot cutoff

**bridge-bot** 00:20
<vb271828> which is a bit harder than just changing constants

**bridge-bot** 00:21
<vb271828> would be good to get some latam/africa/SEA people running nodes

**bridge-bot** 00:31
<sophiagold0> We should to this, at least as a third priority behind testing higher gas limits and larger state. It can be difficult to simulate, though. Easy for me to draft an EIP to lower the slot time to 6s, but what do we think is a convincing enough testnet for it?

**bridge-bot** 00:37
<vb271828> What would convince me is, a testnet where existing ethstakers types who are based in latam/africa/SEA participate, and they get acceptable block and attestation inclusion rates

**bridge-bot** 00:40
<sophiagold0> Should be doable

**bridge-bot** 00:41
<ben_a_adams> re: **@vb271828**
> What would convince me is, a testnet where existing ethstakers types who are based in latam/africa/SEA participate, and they get acceptable block and attestation inclusion rates
So EIP-7934 is a safety change (limit blocks to < 10MB as per p2p protocol maxes); but we _could_ also use it to directly control bandwidth at a lower setting to match validator recommendations (10MB is about 1.3sec for a single peer at recommended bandwidth + blobs on top) https://github.com/ethereum/EIPs/pull/9658

**bridge-bot** 00:42
<ben_a_adams> Lower the level the more building would favour execution over calldata when approaching limits

**bridge-bot** 06:17
<justindrake> re: **@vb271828**
> make an EIP to reduce slot length at some slot number, then actually implement it, and see how it affects clients
Maybe EIP-7782 (https://eips.ethereum.org/EIPS/eip-7782) (which reduces slot durations to 8sec) could be amended with a slot number for the transition (cc @ben_a_adams).

As a side note, APS may introduce alternating execution and consensus slots so that 1 execution slot would correspond to 2 rounds of attestations (unlike today where it's just 1 round of attestations). This is one reason why I like 7782: 8sec execution slots would be forward-compatible with 4sec attestation slots.

**bridge-bot** 06:18
<vb271828> > As a side note, APS may introduce alternating execution and consensus slots

this would double the user-experienced tx conf time, no?

**bridge-bot** 06:18
<ben_a_adams> re: **@justindrake**
> Maybe EIP-7782 (which reduces slot durations to 8sec) could be amended with a slot number for the transition (cc @ben_a_adams).

As a side note, APS may introduce alternating execution and consensus slots so that 1 execution slot would correspond to 2 rounds of attestations (unlike today where it's just 1 round of attestations). This is one reason why I like 7782: 8sec execution slots would be forward-compatible with 4sec attestation slots.
Oh wow, I forgot about that; what is old is new 😊

Will update with mechanisms

**bridge-bot** 06:19
<ben_a_adams> I got a lot of push back when I presented it at ACDC 😅

But I think vibes have changed

**bridge-bot** 06:20
<barnabasbusa> re: **@ben_a_adams**
> I got a lot of push back when I presented it at ACDC 😅

But I think vibes have changed
you won’t get much pushback here because there aren’t many CL devs in the gas limit channel.

**bridge-bot** 06:22
<ben_a_adams> re: **@barnabasbusa**
> you won’t get much pushback here because there aren’t many CL devs in the gas limit channel.
I think is only 1 CL that doesn't necessarily support a faster block time? After all gnosis runs a full beacon chain with 5sec blocks (would still need to add time changes at particular blocks; which doesn't exist as feature)

**bridge-bot** 06:24
<barnabasbusa> The point isn’t necessarily the capabilities to run lower slot times, the point is to have a change while running a change. Afaik no chain has had a slot time x and then forked to a slot time y.

**bridge-bot** 06:26
<barnabasbusa> nimbus can run 6 seconds slot times no problem, assuming you are running minimal preset. They made some bad assumptions earlier where slot time was handled as a preset value (non configurable) instead of a config value. And now they have some pretty deep technical debt which makes it difficult for them to change it.

**bridge-bot** 06:26
<ben_a_adams> re: **@barnabasbusa**
> The point isn’t necessarily the capabilities to run lower slot times, the point is to have a change while running a change. Afaik no chain has had a slot time x and then forked to a slot time y.
Other than the merge 😉

**bridge-bot** 06:26
<parithoshj> I would definitely present it to the cl devs to check for viability before going down this path. Similar to the attestation change, it’s a small(technical configurable) one but it’s sprinkled all around the codebase and working client != working coptimally.

**bridge-bot** 06:26
<justindrake> re: **@vb271828**
> > As a side note, APS may introduce alternating execution and consensus slots

this would double the user-experienced tx conf time, no?
Correct if you assume no preconfs. (My thesis is 99% users will experience preconfs 99% of the time. So reducing slot durations is more about worst-case UX than average-case UX.)

**bridge-bot** 06:29
<barnabasbusa> I personally feel like this channel should not focus on slot time reduction, but rather focus on gas limit testing (as name suggests). 

Gas limit change should be investigated with a 12s slot time. Then later on if slot time reduction is deemed possible, we can always dial back down the gas limit to have ~ same amount of gas per epoch.

**bridge-bot** 06:30
<barnabasbusa> priority focus should be state growth discussions and EL related issues that arise with higher gas limit, slower block processing times, and possibly difficulties to sync with snap sync due to the higher state size.

**bridge-bot** 06:31
<barnabasbusa> having a too broad focus is just gonna slow everything down. We could in theory have a completely parallel discussion where we have mostly CL devs about a lower slot time change, but I wouldn’t mix that channel with this one.

**bridge-bot** 06:31
<justindrake> re: **@barnabasbusa**
> I personally feel like this channel should not focus on slot time reduction, but rather focus on gas limit testing (as name suggests). 

Gas limit change should be investigated with a 12s slot time. Then later on if slot time reduction is deemed possible, we can always dial back down the gas limit to have ~ same amount of gas per epoch.
Maybe we need a "Slot duration testing" group 😅

**bridge-bot** 06:37
<vb271828> the counterargument is that there's a lot of shared infrastructure, and so we'll end up wanting to have perf nets that go higher on both

**bridge-bot** 06:46
<lrozmej> slot times ARE gas/second though as they allow for larger througput while shifting risks to other parts of the system

**bridge-bot** 06:48
<notnotstorm_p> this feels like the natural place to discuss the performance aspect of slot time. there are other aspects that are out of scope

**bridge-bot** 06:48
<lrozmej> As for state growth vs gas limit, when going really high (>150Mgas/12s), I would consider repricing SSTORE. So we would scale storage up, but not linearly with compute.

**bridge-bot** 06:48
<parithoshj> re: **@notnotstorm_p**
> this feels like the natural place to discuss the performance aspect of slot time. there are other aspects that are out of scope
Then we need to include all cl devs here and just rename it scaling or something

**bridge-bot** 06:49
<parithoshj> What I want to avoid is spending a bunch of cycles on testing a reduced slot time, for cl devs to come by and tell us it’ll take ~1y to make the change. Then we could allocate resources to solve other problems

**bridge-bot** 06:53
<KamilChNethermind> re: **@vb271828**
> would be good to get some latam/africa/SEA people running nodes
Our perfnet have validators set to run in us, Europe i africaso we simulate quite huge spread

**sky.cactus** 06:54
It seems that slot time should be isolated from gas per second.  Currently clients are confdgurud with gas per block, but it seems like it would be beneficial if clients instead had a "gas per second" config variable and the client can convert that into gas per block on behalf of the operator based on current network configuration.

**bridge-bot** 06:54
<parithoshj> re: **@KamilChNethermind**
> Our perfnet have validators set to run in us, Europe i africaso we simulate quite huge spread
Once you swap to the new ansible stack you’ll get the ability to add latency,jitter,packet drop,bw limits to all nodes(or subsets). That should help simulate mainnet conditions too

**bridge-bot** 06:56
<lrozmej> btw I would still love to have 2x testnets, more important one to check real-life scenarios we want to push for, and one bonkers that test the limits of clients and give more obvious optimization scenarios to work on

**sky.cactus** 06:59
This would allow CL devs to tune slot time without needing much input from El devs, and it would allow EL devs to fiddle with gas limits in parallel to any CL slot time changes.

**bridge-bot** 07:04
<notnotstorm_p> re: **@lrozmej**
> btw I would still love to have 2x testnets, more important one to check real-life scenarios we want to push for, and one bonkers that test the limits of clients and give more obvious optimization scenarios to work on
eventually we should aim for performance testnets that are very easy to spin up and spin down. testnets as livestock instead of pets. the less friction to spin up a testnet, the more conditions that will get tested, and the more informed+strategic we can be with gas roadmap

**bridge-bot** 07:07
<justindrake> Is there an EIP to put L1 data in blobs, or otherwise do DAS on L1 blocks?

**bridge-bot** 07:08
<KamilChNethermind> re: **@notnotstorm_p**
> eventually we should aim for performance testnets that are very easy to spin up and spin down. testnets as livestock instead of pets. the less friction to spin up a testnet, the more conditions that will get tested, and the more informed+strategic we can be with gas roadmap
Doable when we will have possibility also to restore somehow state so we can test in close to real mainnet scenario or much heavier

**bridge-bot** 07:08
<lrozmej> re: **@notnotstorm_p**
> eventually we should aim for performance testnets that are very easy to spin up and spin down. testnets as livestock instead of pets. the less friction to spin up a testnet, the more conditions that will get tested, and the more informed+strategic we can be with gas roadmap
the only hard thing to test then will be performance degradation with state size increase

**bridge-bot** 07:09
<KamilChNethermind> I think we should stick to one long term perfnet and several smaller ones until we will solve the state generation issue

**bridge-bot** 07:26
<notnotstorm_p> re: **@KamilChNethermind**
> I think we should stick to one long term perfnet and several smaller ones until we will solve the state generation issue
if generating large state from genesis ends up being too hard, we can still use forks of a big network to spawn lots of new big testnets

in the short/medium term I think everything youve been doing is great and that number of testnets will work well

in the medium/long term ppl are going to keep coming up with good ideas of important new things to test

**sky.cactus** 07:34
Unless the data is somehow shared in a way that certain classes of users won't need all shards, then I think DAS only helps stakers, and it doesn't help at all with the operational and bandwidth cost of user nodes (RPC serving nodes).

**bridge-bot** 07:36
<barnabasbusa> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: Unless the data is somehow shared in a way that certain classes of users won't need all shards, then I think DAS only helps stakers, and it doesn't help at all with the operational and bandwidth cost of user nodes (RPC serving nodes).
non validating rpc nodes won’t need to custody all subnets.

**sky.cactus** 07:40
I believe this is only true if you have a way to shard the data such that a user can know that the data they care about us definitely not in some specific subnet?

**sky.cactus** 07:42
In the L2 world this works because a user can know that they only care about L2-A and not L2-B, therefore they can ignore everything on L2-B.  But on Ethereum mainnet today, there is not clear lines in the sand.  You may want to interact with Uniswap today, compound tomorrow, maybe you have 10 accounts (randomly distributed), etc.  We would need to build a system for data segregation, but at that point we basically are designing sharding or L2s.

**bridge-bot** 09:22
<KamilChNethermind> re: **@shekhirin**
> also, can you import our dashboard to "Public" folder? https://github.com/paradigmxyz/reth/blob/main/etc/grafana/dashboards/overview.json
Forgot about that :( 

Now is added in Public dir

**jwasinger** 15:55
Hey all.  I wanted to address this OOM issue that has been experienced with Geth-lighthouse on devnet 6.  Consensus on the Geth team is:

it is a valid issue that we are working on a solution for.  However, it is costly to pull off in a real-world network:  it requires a significant amount of stake and willingness to burn funds.  a merged fix in Geth shouldn't be a blocker for rolling out gas limit increases on testnets.

**bridge-bot** 16:54
<jacobkaufmann> re: **@parithoshj**
> What I want to avoid is spending a bunch of cycles on testing a reduced slot time, for cl devs to come by and tell us it’ll take ~1y to make the change. Then we could allocate resources to solve other problems
fwiw i'm working on slot reduction to 8s at electra fork in lighthouse (note: not a lighthouse dev)
it took me a few days to get a seemingly working (no missed slots, no error/warning logs) local kurtosis devnet w/ slot time reduction to 8s at electra epoch
the diff is ~600 loc, but there are still tests to fix so I expect it to be closer to ~1-1.5k loc, but afaict it won't blow up to thousands
there are also additional tests that we would likely want to add around the boundary

ofc there are idiosyncrasies to each client but at least we have some evidence that it's not necessarily a super invasive change

**barnabasbusa** 17:09
would appreciate some feedback of different CL devs on possibly pursuing lower slot times. e.g is it imperative to achieve, or are there any obvious blockers?
cc: <@654267572107083777> <@476250636548308992> <@466006586477772831> <@785811170387951616> <@363800010518822915> <@755590043632140352> <@792822129019584562> <@586161934425128960> <@504202741933932544> <@777935002263617576>

**terencechain** 17:12
I need to review the history of these chats but for what it’s worth, I have been running 4s on Kurtosis without any problems. I’m sure there will be a lot more thought and testing going into this

Is there a telegram room invite so it's easier to review the chat?

**potuz** 17:57
I of course strongly oppose shorter slot times until we separate the CL block from the EL Payload

**sauliusgrigaitis** 18:35
For the mainnet?

**barnabasbusa** 18:35
yes

**barnabasbusa** 18:36
the question is, if you can see a way forward for forking mainnet into lets say an 8s slot time anytime soon.

**sauliusgrigaitis** 18:36
Likely possible to shave off some seconds from some ticks

**sauliusgrigaitis** 18:41
However, I would prefer to keep 4s propose tick and instead focuse on pumping blobs/gas until it’s maxed. Then maybe even extend propose tick at the expense of att/agg ticks.

**sauliusgrigaitis** 18:41
I don’t see that much value in shorting the slot just for sake of shorter slot

**g11tech** 18:46
value is more regular processing and less burstable behavior especially bandwidth but more importantly less opportunity for timing games more acceptable tx UX

**g11tech** 18:47
and yes we should target for 4 sec and if its too ambitious for now, defintely 6 sec

**bridge-bot** 18:49
<sophiagold0> re: **@gas_limit_testing_bot**
> <sauliusgrigaitis> I don’t see that much value in shorting the slot just for sake of shorter slot
Reduces LVR for DEX LPs + better for L2 interop. 12s is far behind the industry for a decentralized L1

**g11tech** 18:49
we run some lodestar sim tests at 4 sec  if I remember so defintely possible, don't see any major hurdle from the EL layer

**sauliusgrigaitis** 18:50
Ya, but shorter slots (especially shorter propose tick) do not play nice with more data in blocks/blobs

**sauliusgrigaitis** 18:51
Maybe at least get some mainnet data with larger blocks/blobs and then see what’s possible

**g11tech** 18:53
yea we will eventually be limited by the transmission time of blobs because of the hops they make which could range from 1 sec to 1.5 sec, but hard data would be nice (my estimate is based off on a previous data collection I did for deneb blobs)

**g11tech** 18:54
<@412614104222531604> you guys now collect data from contributing nodes all over the world, so should be easy for you guys to gen this

**g11tech** 18:59
eip-7898? 😆

**nflaig** 19:22
you mean just separate or separate + delayed execution? it makes sense imo to revisit this once we have delayed execution

as per Barnabus question, I don't see any technical blockers, we already use a slot time of 5 seconds on Gnosis chain without any issues

**bridge-bot** 19:46
<KamilChNethermind> Feel free to analyze any data From here which is 4 sec slot time and much higher gas limit.

For now less active but will reasume with fuzzing tomorrow - but already a lot of data to check

http://172.233.96.208:8084/dashboards/f/dehwy0tbvh24gd/public

**bridge-bot** 19:59
<notnotstorm_p> re: **@KamilChNethermind**
> Feel free to analyze any data From here which is 4 sec slot time and much higher gas limit.

For now less active but will reasume with fuzzing tomorrow - but already a lot of data to check

http://172.233.96.208:8084/dashboards/f/dehwy0tbvh24gd/public
can you explain again what types of tx/block workloads are being used in these tests?

**bridge-bot** 20:01
<KamilChNethermind> re: **@notnotstorm_p**
> can you explain again what types of tx/block workloads are being used in these tests?
When i was more stress testing it i was trying to either do isolated scenarios (blocks full od eoa transfer or erc transfer or 7702 transfer or contract deployments or uniswap) or went with mixed scenarios where randomly selexted scenarios on 100 processes

**bridge-bot** 20:02
<KamilChNethermind> Recently also deployment and call ing a contracts full of modexp

**bridge-bot** 20:10
<notnotstorm_p> re: **@KamilChNethermind**
> When i was more stress testing it i was trying to either do isolated scenarios (blocks full od eoa transfer or erc transfer or 7702 transfer or contract deployments or uniswap) or went with mixed scenarios where randomly selexted scenarios on 100 processes
awesome. at some point want the correspondence between each workload type and the resulting performance stats. maybe in the runner logs you could emit timestamps of when each new workload type begins

**bridge-bot** 20:19
<amezianehamlat> re: **@notnotstorm_p**
> awesome. at some point want the correspondence between each workload type and the resulting performance stats. maybe in the runner logs you could emit timestamps of when each new workload type begins
I noticed completely different performances and CPU profiling depending on the blocks and their transactions, ex. 7702 transactions are highly impacted by EcRecover performance

**bridge-bot** 21:14
<KamilChNethermind> re: **@notnotstorm_p**
> awesome. at some point want the correspondence between each workload type and the resulting performance stats. maybe in the runner logs you could emit timestamps of when each new workload type begins
I have few ideas how to tackle that and address few things at once - will work on that and let You know

**potuz** 21:14
By delayed execution I mean 7732 which **actually** gives timing for bandwidth constrains to go away. I would much rather increase exponentially the size of blocks that can be executed and the number of blobs that can be sent per slot without increasing bandwidth limit than to decrease the slot size

**bridge-bot** 21:18
<KamilChNethermind> If 4 sec works somehow now, with ePBS we can go 2 then? :D

**potuz** 21:21
It's the opposite, ePBS contends with slot reduction but I claim (and it's trivial to prove) that the overall gas/s is much higher with ePBS than reducing the slot. I can run ePBS at 4 seconds on devnets. Perhaps ePBS can be squeezed to 8 seconds slots but I doubt much more

**bridge-bot** 21:22
<notnotstorm_p> re: **@KamilChNethermind**
> If 4 sec works somehow now, with ePBS we can go 2 then? :D
it would be great to evaluate the full range of possible slot times programmatically using testnets. relates to the point yesterday about how many testnets do we need

want to know each network health metric as a function of slot time

right now most of the specific opinions about viable slot times are based on anecdotes or theory or vibes instead of rigorous empirical evidence

**potuz** 21:23
This is not true though, we regularly test locally on ever shorter times till it breaks. P2P stack is not yet stressed regarding this however

**nflaig** 21:26
we shouldn't look at slot times in a sense of scaling the L1, if anything, we should consider impacts of this on MEV as lower slot times can help there, also UX might be a good argument but maybe not if we have pre-confs? But agree, we need delayed execution, decoupling alone does not alot

**bridge-bot** 21:26
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <potuz> [reply]: This is not true though, we regularly test locally on ever shorter times till it breaks. P2P stack is not yet stressed regarding this however
testing until breakage is great. has anyone published a writeup of this?

**bridge-bot** 21:26
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <potuz> [reply]: This is not true though, we regularly test locally on ever shorter times till it breaks. P2P stack is not yet stressed regarding this however
obviously want whole stack end to end tests but any initial data would be nice

**potuz** 21:28
I understand the benefits of shorter slot times in the MEV landscape, I claim that shipping many more blobs and much higher Gas/s in average is more important for L1 than the MEV considerations

**potuz** 21:28
Not that I am aware, we do this in-house only to test Prysm, there are some hardcoded timestamps that make certain slot times being very racy

**potuz** 21:29
We need more than delayed execution: we need to decouple the broadcast as well

**potuz** 21:29
the bottleneck is bandwidth, it's not execution

**potuz** 21:30
We need to attack the bottlenecks, and we already have a solution for it

**bridge-bot** 21:35
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <potuz> [reply]: I understand the benefits of shorter slot times in the MEV landscape, I claim that shipping many more blobs and much higher Gas/s in average is more important for L1 than the MEV considerations
to first approximation, gas/s is what matters most for testing. but to to second approximation there will be some overhead+underhead for each block, and this is relevant to changing the slot time. this is why getting good infra+data for slot time decreases remains relevant to this group, even if the gas limit is the short/medium term focus


### 2025-04-29

**tersec** 03:59
Nimbus can already run at 5s for Gnosis and 6s for minimal. I'm not that convinced it's particularly imperative to achieve, but Nimbus is capable of 5s at least.

**somnergy** 07:36
We do run our CI tests with kurtosis suite with 2 sec slot times. We have seen that LH and Teku have been the most stable at this rate (with Erigon only, may vary with other ELs)

**nishant0** 08:54
Do you mean for a devnet/ testing purposes ? Or are you referring to having this actually rolled out on ethereum mainnet

**nishant0** 08:55
The former shouldn't be an issue but the latter would be another story

**barnabasbusa** 08:55
actually rolling on mainnet.

**nishant0** 08:57
Oh that is a very big can of worms to open, there are many issues to resolve for it to be possible for the network

**barnabasbusa** 08:57
Would be good to have a writeup/feasibility study of this before EL devs get too excited

**bridge-bot** 08:57
<ben_a_adams> re: **@gas_limit_testing_bot**
> <tersec> [reply]: Nimbus can already run at 5s for Gnosis and 6s for minimal. I'm not that convinced it's particularly imperative to achieve, but Nimbus is capable of 5s at least.
We do need to factor it in though; as increasing slot times with block increases directly impacts overall bandwidth in combination

So is a correlation (like would we need to decrease blocksize or blobs with an increase in slot time?)

**nishant0** 09:12
A few bottlenecks are 
- Block propagation and validation
- Attestation Aggregation
- Relay communication having smaller deadlines

Currently all clients have a 4 second deadline before attesting to their current head. So blocks (+ blobs) need to be propagated to the whole network within this deadline in order for that block to be considered 'timely' . Given that we want to increase block sizes significantly via the gas limit , this is going to lead to longer propagation times. At just the current deadline this would push up the bandwidth requirements for all validators. By reducing the deadline this pushes it even higher. 

Same story for blobs / columns, we currently need to send all the data within this deadline and making it smaller  would push up bandwidth requirements again. 

On Attestation Aggregation , we might end up having worse aggregates with a shorter deadline so you could have blocks being packed with emptier aggregates. However its possible we will be *fine* , since attestations travel much better than blocks/blobs/columns , so the lower deadline doesn't have much of an effect. Need more benchmarking or data to confirm this at the current mainnet validator registry size. MaxEB makes this better with consolidation so that helps our case.

**nishant0** 09:13
I am not including execution time of both the CL/EL payload here , which probably makes it even harder. But the main worry is timely network propagation here of block/blobs/columns

**bridge-bot** 09:15
<ben_a_adams> re: **@gas_limit_testing_bot**
> <nishant0> [reply]: A few bottlenecks are 
- Block propagation and validation
- Attestation Aggregation
- Relay communication having smaller deadlines

Currently all clients have a 4 second deadline before attesting to their current head. So blocks (+ blobs) need to be propagated to the whole network within this deadline in order for that block to be considered 'timely' . Given that we want to increase block sizes significantly via the gas limit , this is going to lead to longer propagation times. At just the current deadline this would push up the bandwidth requirements for all validators. By reducing the deadline this pushes it even higher. 

Same story for blobs / columns, we currently need to send all the data within this deadline and making it smaller  would push up bandwidth requirements again. 

On Attestation Aggregation , we might end up having worse aggregates with a shorter deadline so you could have blocks being packed with emptier aggregates. However its possible we will be *fine* , since attestations travel much better than blocks/blobs/columns , so the lower deadline doesn't have much of an effect. Need more benchmarking or data to confirm this at the current mainnet validator registry size. MaxEB makes this better with consolidation so that helps our case.
Not sure we necessarily want to increase block sizes (other than side effect); we want to increase block execution

**jgm** 09:24
I would also point out that there is a big difference between having a network with (e.g.) constant 4 second slot times, and changing a network from 12 second slot times to 4 second slot times at some arbitrary point.  The idea that slot time is a constant is implicit across not just the consensus nodes but the ecosystem as a whole, and changing it at some point could cause significant knock-on effects.

If it were down me I would look at increasing the per-block gas limit and tweaking the slot intervals to give more time for block propagation and attesting (e.g. 5s for production, 5s for attesting, 2s for aggregating).  The latter is something that has already been discussed and wouldn't be as big a change as it would "only" require changes to consensus nodes.

If there is a desire for shorter slot times it would seem that putting this into something like beam chain would be a better option, where either a lower constant can be selected from genesis, or the design built with variable slot times in mind.

**nishant0** 09:26
> Not sure we necessarily want to increase block sizes (other than side effect); we want to increase block execution
The average block size at higher gas limits would increase, no ? So a side effect of increased execution would be larger block sizes

**bridge-bot** 09:29
<ben_a_adams> re: **@gas_limit_testing_bot**
> <nishant0> > Not sure we necessarily want to increase block sizes (other than side effect); we want to increase block execution
The average block size at higher gas limits would increase, no ? So a side effect of increased execution would be larger block sizes
Is only loose correlation; you can do 2.5GGas blocks in the current 10MB limit, and also hit the limit with 100MGas, depending on what the transactions are (x25 range)

**bridge-bot** 09:34
<KamilChNethermind> We definitely need some CL devs here to monitor perfnet when we will start some heavier fuzzing.
We focus a lot on EL metrics now and just checking if we miss slots or not but there are many more things to be monitored and potentially fixed.

**sanleo** 14:59
Has anyone researched the trade-off of slot time reduction vs reorg risk in the context of reorgs and preconfs as well as MEV actors? -- Would lower slot times not incentivise fiercer, more unstable, competition between builders?

**bridge-bot** 15:00
<FunnyGiulio> Reduction of slot times brings 3 things:
- Latency is more impactful
- Less time for aggregation/attestations.

I think the first one is more worrying than the second

**bridge-bot** 15:00
<FunnyGiulio> Requirements reccomendation for stakers are quite high and a non-staking full node is fully functional with degraded aggregation/attestations phase.

**bridge-bot** 15:02
<FunnyGiulio> so stakers will be unlikely to suffer from say 8s/6s attestation-wise

**bridge-bot** 15:03
<FunnyGiulio> the bigger problem is that you need to consider around 0.5s margin on latency (very much a worst case, usually this number should be 4x less). so you need 1.5s to process a block under 6s

**bridge-bot** 15:04
<FunnyGiulio> also after maxEB the situation will be much better nonetheless and maybe it will open room for tweaking subnets parameters to decrease bandwidth requirements (I have a few ideas there but want to see the post-maxEB world first)

**bridge-bot** 15:09
<FunnyGiulio> also it is a bit difficult I think to test this on perfnet as you would realistically need 5000 CL+EL pairs to simulate attestation traffic

**terencechain** 20:26
has there been a study on what contracts would break if we change the slot time last time I did some research I found that some optimistic rollup smart contracts would need to change because their withdrawal windows depend on the slot time it might be better to have a slot precompile like https://eips.ethereum.org/EIPS/eip-7843 so apps can get the slot number directly and avoid breaking in the future

**bridge-bot** 20:28
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <terencechain> has there been a study on what contracts would break if we change the slot time last time I did some research I found that some optimistic rollup smart contracts would need to change because their withdrawal windows depend on the slot time it might be better to have a slot precompile like https://eips.ethereum.org/EIPS/eip-7843 so apps can get the slot number directly and avoid breaking in the future
I am sure L2s would be happy about more blobs 🙂


### 2025-04-30

**savid** 01:51
Could I get an interest check on if indexing transaction traces (`debug_traceTransaction`) and making them easily queryable for analysis/debugging is something that would be useful? Would stack/storage/memory need to be stored too?

**bridge-bot** 16:06
<KamilChNethermind> Adjusting fuzzing a little bit so I want to apply constant load on perfnet with some higher numebrs to understand various scenarios better

**bridge-bot** 16:06
<KamilChNethermind> Hoping to target for now avg of 100MGas blocks here

**bridge-bot** 16:06
<KamilChNethermind> EOA transfers (plain and with forced big calldata), deployment and calling empty contracts with loop inside, 7702

**bridge-bot** 16:07
<KamilChNethermind> Will add contracts with precomiples soon - but expect now to have this kind of load 24/7

**sky.cactus** 16:24
1-1.5s for propagation surprises me.  Is this true for blocks as well?  What size payload is this with?  How many hops are assumed?

**funnygiulio** 16:25
this is timing games i think

**funnygiulio** 16:25
i doubt we are sending them across nuclear submarines :p 1.5s is A LOT for propagation

**bridge-bot** 16:28
<notnotstorm_p> re: **@KamilChNethermind**
> Will add contracts with precomiples soon - but expect now to have this kind of load 24/7
since the biggest gap with the perfnet right now is the state being too small, maybe good to use a maximally write-heavy workload until the size reaches mainnet levels? or would that take too long?

**bridge-bot** 16:32
<KamilChNethermind> Blocks now are AVG 1.5MB and higher

**bridge-bot** 16:32
<KamilChNethermind> Don't want to overload whnever I'm off

**bridge-bot** 16:32
<KamilChNethermind> Not to blow it up

**sky.cactus** 16:33
I guess we are probably (once again) thinking about different classes of users.  I'm imagining solo home stakers on LEO satellite (e.g., StarLink) spread out around the planet behind a VPN (for privacy and censorship resistance).

**funnygiulio** 16:33
i mean - 1.5s is too much

**funnygiulio** 16:33
idk if you can see how much that is

**funnygiulio** 16:34
1.5s worth of speed of light is like 50x a normal worst case

**bridge-bot** 16:34
<KamilChNethermind> Will check on scenarios to be sure I'm generating a lot of new wallets

**bridge-bot** 16:35
<KamilChNethermind> as a first step

**funnygiulio** 16:35
maybe there is some other factor tho

**funnygiulio** 16:35
but usually 1s-1.5s blocks and blobs delay is timings games which will naturally adapt

**g11tech** 16:35
not timing games because delay measured with the block arrival time

**g11tech** 16:36
lemme find the data

**sky.cactus** 16:36
How long does it take to process a 1.5MB block right now on low-end staker hardware?

**funnygiulio** 16:37
thats timing games

**funnygiulio** 16:37
the block is sent late on purpose

**sky.cactus** 16:37
Or more precisely, how long does it take to validate a block prior to passing it along to your peers.

**funnygiulio** 16:37
you also cannot measure the actual "latency" in the delay

**g11tech** 16:37
i meant delay messaured from block arrival, so no timing games

**g11tech** 16:37
https://docs.google.com/spreadsheets/d/1F6qHUByZB8WNOG1r02lkVlRIWiXlWPFd/edit?gid=1635266095#gid=1635266095

**g11tech** 16:37
this was anyway devnet latency findings

**g11tech** 16:38
haven't done any real mainnet testing

**funnygiulio** 16:38
ah this is a devnet

**g11tech** 16:38
but devnet was on EF cluster and the delay measured of my node in india

**sky.cactus** 16:38
What do the rows represent?  Just many samples?  This is time to process?

**funnygiulio** 16:38
so you send them and then you measure

**bridge-bot** 16:38
<parithoshj> We have a bunch of timing data from mainnet collected on Xatu and sent by home stakers. We should even have dashboards for this, I can pull it up later.

**sky.cactus** 16:38
Time to process + time to receive?

**g11tech** 16:38
arrival time in sec

**funnygiulio** 16:38
well this can be download speed too tho

**g11tech** 16:39
not process

**g11tech** 16:39
i have 500mbps network so i doubt

**funnygiulio** 16:39
this is not 1.5s tho

**funnygiulio** 16:39
reading the doc

**funnygiulio** 16:40
i see some outliers yes

**sky.cactus** 16:40
IIUC, it doesn't include validation time, so it is `(time to receive + validation time) * number of hops`.

**g11tech** 16:40
yea 95percentile near 1 sec

**funnygiulio** 16:40
ah ok

**funnygiulio** 16:40
then i am proven wrong

**g11tech** 16:40
let me find where i created the graph

**g11tech** 16:41
may be transmission and distribution has improved

**bridge-bot** 16:43
<parithoshj> https://ethresear.ch/t/block-arrivals-home-stakers-bumping-the-blob-count/21096

**bridge-bot** 16:43
<parithoshj> This is mainnet data, including timing games that Toni has great posts on

**g11tech** 16:45
https://x.com/Gajpower/status/1713486134611697929

**g11tech** 16:46
basically this is the data that matters:

https://x.com/Gajpower/status/1713486606210929095

**g11tech** 16:47
so at 95 percentile, the extra latency for 6 blobs to arrive was 0.7 sec compared to the blocks which had no blobs at all

**bridge-bot** 16:50
<notnotstorm_p> re: **@KamilChNethermind**
> Will check on scenarios to be sure I'm generating a lot of new wallets
do you know approx # of addresses or contracts in the current perfnet state?

**bridge-bot** 16:50
<notnotstorm_p> here's a dash that shows # of addresses, contracts, and more for a bunch of networks including mainnet https://dune.com/storm/evm-data-counts

**g11tech** 16:51
I think, we would have lodestar metrics for delay between block arrival and block availability as well, not sure if we have that by blob count

**g11tech** 16:51
lemme see

**g11tech** 16:55
ok so data here isn't that bad, 200-300ms delay from block arrival
[attachment: image.png]

**g11tech** 16:56
but this uses getblobs so there is a boost of resolution from there as well as well as active pull we start as soon as we see the block (and not found in getblobs)

**g11tech** 17:05
this post is also incredible 👍

**g11tech** 17:08
this graph looks clustered so post 2 blobs a hop might be introduced, so looks like 100-150ms for each hop introduced


### 2025-05-01

**bridge-bot** 00:18
<gakonst> What's the game plan for cracking up trie / state size in the perfnets?

**bridge-bot** 00:19
<gakonst> re: **@gakonst**
> What's the game plan for cracking up trie / state size in the perfnets?
@KamilChNethermind what if you guys did a Genesis file with a 0x, 1x, 2x, 5x, 10x state size of mainnet and tested with it? Given I/O matters a lot.

**bridge-bot** 00:21
<FunnyGiulio> re: **@gakonst**
> @KamilChNethermind what if you guys did a Genesis file with a 0x, 1x, 2x, 5x, 10x state size of mainnet and tested with it? Given I/O matters a lot.
Genesis file is hard. Format is not friendly when big. Mainnet is 30% accs 70% storage. So it is important we balance it too. I think you need a new format to import big state tho

**bridge-bot** 00:21
<sophiagold0> I think there was concern some clients can’t handle configs that large so they’re trying to use a single node to generate a chain we can shadow fork from

**bridge-bot** 00:22
<gakonst> re: **@FunnyGiulio**
> Genesis file is hard. Format is not friendly when big. Mainnet is 30% accs 70% storage. So it is important we balance it too. I think you need a new format to import big state tho
Gotcha. That seems like a simple thing to do given importance. Agree on the 30-70 split.

**bridge-bot** 00:22
<FunnyGiulio> re: **@sophiagold0**
> I think there was concern some clients can’t handle configs that large so they’re trying to use a single node to generate a chain we can shadow fork from
Engineering problem. Just make an iterable format or directly inject

**bridge-bot** 00:23
<FunnyGiulio> I think a better format is needed in case of a mainnet outage too anyway

**bridge-bot** 00:23
<gakonst> Yeah id just snapshot a real db and provision from that, or do a binary thing. Don't worry about standardizing

**bridge-bot** 00:24
<FunnyGiulio> Well all clients store data differently afaik. i think it is good if we can get data from at least one tho

**bridge-bot** 00:24
<notnotstorm_p> re: **@gakonst**
> Yeah id just snapshot a real db and provision from that, or do a binary thing. Don't worry about standardizing
want some minimal standardization so that all 5 EL clients can use the same file

**bridge-bot** 00:24
<gakonst> re: **@notnotstorm_p**
> want some minimal standardization so that all 5 EL clients can use the same file
Dont think that matters, do 5 files

**bridge-bot** 00:24
<gakonst> Just ship a realistic bench first and we can make running the bench easier after it's validated

**bridge-bot** 00:24
<gakonst> The existing work is really great to be clear

**bridge-bot** 00:28
<notnotstorm_p> re: **@gakonst**
> Dont think that matters, do 5 files
sure do whatever is path of least resistance. but if this is new functionality that each client has to implement then might as well make them consume the same format

OTOH if it's just snapshotting the underlying db files of each client, then no new functionality needed. but then the initial generation of the state might become more difficult

**bridge-bot** 00:28
<FunnyGiulio> re: **@notnotstorm_p**
> sure do whatever is path of least resistance. but if this is new functionality that each client has to implement then might as well make them consume the same format

OTOH if it's just snapshotting the underlying db files of each client, then no new functionality needed. but then the initial generation of the state might become more difficult
Yeah this is what I am also thinking

**bridge-bot** 00:29
<FunnyGiulio> You can do one client only this way.

**bridge-bot** 00:31
<notnotstorm_p> maybe easiest is just 1) generating a big long list of txs 2) feeding these txs to one client and then 3) that client can feed the long tx history to the 4 other clients via already existing p2p

**bridge-bot** 00:32
<FunnyGiulio> re: **@notnotstorm_p**
> maybe easiest is just 1) generating a big long list of txs 2) feeding these txs to one client and then 3) that client can feed the long tx history to the 4 other clients via already existing p2p
Nah just make rlp_len+(metadata_byte)+rlp_account+storage_slots_count+acc_storage

**bridge-bot** 00:32
<FunnyGiulio> A bit hard to look at

**bridge-bot** 00:33
<FunnyGiulio> Each kv pair for storage can be 64 bytes long so no need to specify length

**bridge-bot** 00:35
<notnotstorm_p> re: **@FunnyGiulio**
> Nah just make rlp_len+(metadata_byte)+rlp_account+storage_slots_count+acc_storage
will it be difficult to get all 5 clients to behave properly if youre starting from this smaller subset of data (e.g. no txs) that gets inserted in an abnormal way? things like data integrity checks maybe get screwed up

**bridge-bot** 00:53
<FunnyGiulio> re: **@notnotstorm_p**
> will it be difficult to get all 5 clients to behave properly if youre starting from this smaller subset of data (e.g. no txs) that gets inserted in an abnormal way? things like data integrity checks maybe get screwed up
You need an initial state

**bridge-bot** 00:54
<FunnyGiulio> Maybe not so hard to just create blocks from genesis and import huge giant chain

**bridge-bot** 03:14
<ben_a_adams> Is size the problem or structure (deep tries); can create worst case structure to test without it needing to be terrabytes; and if just go for raw size might not cover the problem areas (change amplification on roots etc)

**bridge-bot** 03:53
<gakonst> re: **@ben_a_adams**
> Is size the problem or structure (deep tries); can create worst case structure to test without it needing to be terrabytes; and if just go for raw size might not cover the problem areas (change amplification on roots etc)
Deep trie causes IO amplification, which hurts read perf (bc random io) and increases mem required for batch writes when persisting the trie. Size itself not really an issue.

**bridge-bot** 03:54
<gakonst> More impt the read perf

**bridge-bot** 03:57
<ben_a_adams> So could probably do something with a genesis file and it doesn't necessarily have to be huge (though it may be large). Might have advantage on chain resets than snapshots; though not sure.

Also construction rather than having a public runnable sequence of tx on how to ruin a chain 😅

**bridge-bot** 04:10
<ben_a_adams> Or could just copy Xen token' storage , but would be a 20GB+ json file

**bridge-bot** 05:21
<amezianehamlat> How about the initial idea of spamming with storage txs, with 1 gigas blocks and 4 s slot time, we can go ~80 (1000/36 * 3) times faster than current mainnet. In one month, this will generate ~ 6 years mainnet activity, in two months ~12 years which should be sufficient. This is only by having similar block structure than current mainnet, so we can go even faster with blocks with more storage txs.
The other benefit is to stress storage opcodes.

**bridge-bot** 05:33
<gakonst> re: **@amezianehamlat**
> How about the initial idea of spamming with storage txs, with 1 gigas blocks and 4 s slot time, we can go ~80 (1000/36 * 3) times faster than current mainnet. In one month, this will generate ~ 6 years mainnet activity, in two months ~12 years which should be sufficient. This is only by having similar block structure than current mainnet, so we can go even faster with blocks with more storage txs.
The other benefit is to stress storage opcodes.
Idts, if you 10-100x mainnet gas this replay method isn't good. Just generate an iterable dataset and bootstrap node dbs from it.

**bridge-bot** 05:39
<amezianehamlat> Yeah, it is not easy to replay if needed but can be a good first approach while thinking about a better way to do it.

**bridge-bot** 07:43
<KamilChNethermind> 10-100 is great but 2x for now will give us a lot of answers and we can iterate further.

Will do my Best increase the size or will considered shadowforking mainnet and building on top of it

**bridge-bot** 08:40
<parithoshj> Why aren’t we just doing shadow forks instead of injecting state at genesis? The mechanism exists already and works on all clients, the effort for implementing some injection method could be spent elsewhere

**bridge-bot** 08:41
<barnabasbusa> re: **@parithoshj**
> Why aren’t we just doing shadow forks instead of injecting state at genesis? The mechanism exists already and works on all clients, the effort for implementing some injection method could be spent elsewhere
sf state is limited

**bridge-bot** 08:41
<barnabasbusa> the max we can have is latest mainnet state

**bridge-bot** 08:43
<vdWijden> Sf need some ramp up time for increasing the gas limit, but it shouldn't be too bad

**bridge-bot** 08:44
<KamilChNethermind> I think we could use that to slowly go through milestones, stop on for example 45 MGas, do tests, go to 60, do test, 75 etc

**bridge-bot** 08:44
<vdWijden> We can mine some zen on the sf 🤓


### 2025-05-02

**bridge-bot** 13:42
<KamilChNethermind> Short update as was not much recently - while we still work on making perfnet better we decided we will make another one so we will have 2 most likely:
1. Current perfnet for crazy scenarios which will expose much more clearly some issues around processing single tx types or about block building - high gas limit, short slot, current state as is.
2. More mainnet aligned perfnet - with shadowfork from mainnet one to get it's state, 12 sec slot and initially 60MGas. Here we will try to get as much interesting cases as possible to ensure we are fine on 60 - once we will stabilize the set of tests we will let you know about more details and once agreed that current set is "fine" we will start moving higher step by step - 70, 80 etc

We also got few issues on Nethermind's plate based on perfnet findings and will analyze everything once more to give some more details for each team - and happy to get any insight from all of you about what was already spotted by you based on your analysis (I know Geth, Reth and Besu at least connected to perfnet and had some interesting findings already).

**bridge-bot** 14:18
<KamilChNethermind> BTW still playing to know the possibilities of all toolings
Here are some super heavy blocks which reach 10 mb gossip limit
[attachment: file_26.jpg]

**bridge-bot** 14:18
<KamilChNethermind> Only spawning creation of heavy 4 Mgas contracts

**bridge-bot** 14:20
<KamilChNethermind> Nethermind prevents from creating blocks bigger than 10MB so it looks like this
https://perfnet.core.nethermind.dev:8083/slot/384560

While Reth for example does not have this limitation so need to check CL logs now :D 
https://perfnet.core.nethermind.dev:8083/slot/0x6c2dc11272ebe3ac36d6fa2988792a49e1bc9852e3dc546681f6a4406279be6b

**bridge-bot** 14:23
<KamilChNethermind> Probably expected

"2025-05-02 14:17:53" level=error msg="Failed to broadcast attestation" error="could not publish message: unable to find requisite number of peers for topic /eth2/c60b55d0/beacon_attestation_24/ssz_snappy, 0 peers found to publish to: context deadline exceeded" prefix=p2p

**bridge-bot** 14:25
<terencechain> re: **@KamilChNethermind**
> Probably expected

"2025-05-02 14:17:53" level=error msg="Failed to broadcast attestation" error="could not publish message: unable to find requisite number of peers for topic /eth2/c60b55d0/beacon_attestation_24/ssz_snappy, 0 peers found to publish to: context deadline exceeded" prefix=p2p
I think you can ignore that log. It means there's no peer in a beacon attestation subnet, could just be setup related

**bridge-bot** 15:21
<KamilChNethermind> @notnotstorm_p 
Checked the accounts amount for now and it is (checked that actually yesterday but forgot to answer your question)
Total unique addresses: 123434

**bridge-bot** 18:48
<ben_a_adams> re: **@KamilChNethermind**
> Probably expected

"2025-05-02 14:17:53" level=error msg="Failed to broadcast attestation" error="could not publish message: unable to find requisite number of peers for topic /eth2/c60b55d0/beacon_attestation_24/ssz_snappy, 0 peers found to publish to: context deadline exceeded" prefix=p2p
might be disconnected because message too large? > 10MB

**bridge-bot** 21:15
<terencechain> re: **@KamilChNethermind**
> Probably expected

"2025-05-02 14:17:53" level=error msg="Failed to broadcast attestation" error="could not publish message: unable to find requisite number of peers for topic /eth2/c60b55d0/beacon_attestation_24/ssz_snappy, 0 peers found to publish to: context deadline exceeded" prefix=p2p
Can I see more logs?


### 2025-05-04

**bridge-bot** 08:22
<KamilChNethermind> re: **@terencechain**
> Can I see more logs?
http://172.233.96.208:8084/d/service_logs_dashboard/services-logs?orgId=1&from=now-15m&to=now&timezone=browser&var-instance=perfnet-geth-ps-0-val&viewPanel=panel-4

**bridge-bot** 18:05
<gakonst> What is the blocker for 60Mgas?

**bridge-bot** 18:07
<ben_a_adams> re: **@gakonst**
> What is the blocker for 60Mgas?
geth+lighthouse oom (only that combo) on smaller machines; not sure if fixed @vdWijden

**sky.cactus** 18:08
State growth of RPC clients run by end users.

**bridge-bot** 18:08
<FunnyGiulio> re: **@ben_a_adams**
> geth+lighthouse oom on smaller machines; not sure if fixed @vdWijden
But they said it is not a non-blocker afaik

**bridge-bot** 18:08
<FunnyGiulio> I think it is safe to at least do testnets

**bridge-bot** 18:10
<FunnyGiulio> I think we shallowly agreed to do testnets after pectra hits mainnet and it is out of the way

**bridge-bot** 18:15
<vdWijden> re: **@ben_a_adams**
> geth+lighthouse oom (only that combo) on smaller machines; not sure if fixed @vdWijden
Still not fixed, but not really a blocker. Machines with 8gb mit run oom during sync as we request too many blocks

**bridge-bot** 18:20
<KamilChNethermind> re: **@vdWijden**
> Still not fixed, but not really a blocker. Machines with 8gb mit run oom during sync as we request too many blocks
During Initial sync or by following chain?

**bridge-bot** 18:20
<ben_a_adams> re: **@vdWijden**
> Still not fixed, but not really a blocker. Machines with 8gb mit run oom during sync as we request too many blocks
Min recommended memory is now 32GB

**bridge-bot** 18:21
<KamilChNethermind> re: **@gas_limit_testing_bot**
> <sky.cactus> State growth of RPC clients run by end users.
Running archive nodes will always be expensive, right? It is not very chwal ever right now - bumping to 60 wont change that dramatically.

**bridge-bot** 18:21
<vdWijden> During initial sync, we request up to 8k blocks (depending on how big the last ones were), so a bunch of empty followed by a bunch of big blocks will make us keep a lot of big blocks in ram

**sky.cactus** 19:00
I'm not talking about archive nodes, just regular RPC fulfilling nodes which require full state (stateless doesn't help them).  You are correct that we have been ignoring this problem for a very long time with no clear roadmap to fix it and it has been getting progressively worse over time.

**bridge-bot** 19:05
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: I'm not talking about archive nodes, just regular RPC fulfilling nodes which require full state (stateless doesn't help them).  You are correct that we have been ignoring this problem for a very long time with no clear roadmap to fix it and it has been getting progressively worse over time.
I think helius solved this a long time ago. Rely on eth_getProof and rely on a CL lightclient as a source of truth. But anyway, data access cost increases logarithmically so it unlikely it will have a significant performance impact (esp. read-only actions). It should grow similarly to block importing

**sky.cactus** 19:11
It is not solved in the real world. Proofs are too expensive, there is no incentive for running a server, if you send full call you lose privacy, and if you only request state as needed response time is horrible due to many round trips per request (and you still lose some privacy).

**bridge-bot** 21:02
<parithoshj> re: **@FunnyGiulio**
> I think it is safe to at least do testnets
Yup, once pectra is live on mainnet, we can go ahead and bump up gas on sepolia and hoodi

**bridge-bot** 21:29
<gakonst> re: **@vdWijden**
> Still not fixed, but not really a blocker. Machines with 8gb mit run oom during sync as we request too many blocks
Awesome. Do you guys know the root cause for it? Sorry if I missed the convo. Is it golang json pkg related?

**bridge-bot** 21:31
<gakonst> re: **@vdWijden**
> During initial sync, we request up to 8k blocks (depending on how big the last ones were), so a bunch of empty followed by a bunch of big blocks will make us keep a lot of big blocks in ram
@mattsse how do we handle that?

**bridge-bot** 23:29
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: I'm not talking about archive nodes, just regular RPC fulfilling nodes which require full state (stateless doesn't help them).  You are correct that we have been ignoring this problem for a very long time with no clear roadmap to fix it and it has been getting progressively worse over time.
1. the current state size and state growth rate are both small. doubling gas per block won't affect this much
2. EIP-4444 will reduce the storage burden significantly


### 2025-05-05

**bridge-bot** 09:11
<amezianehamlat> I've noticed with recent blocks on the devnet that percentage of transaction parallelization is much higher than before or current mainnet. In the block below, it is more than 98% (32 GiB VM, 8 vCores)
```

Imported #424,176  (7737c.....84d15)|  361 tx ( 98.1% parallel)| 16 ws|  0 blobs|      7 wei bfee| 1,575,842,615 ( 39.4%) gas used| 0.198s exec| 7958.80 Mgas/s| 12 peers```

**bridge-bot** 09:26
<amezianehamlat> What kind of load are you testing currently @KamilChNethermind ? I see much higher throughput than before. Are testing precompiles ?
```

Imported #424,510  (b6bff.....f9c47)|  385 tx ( 77.7% parallel)| 16 ws|  0 blobs|      7 wei bfee| 1,680,607,775 ( 42.0%) gas used| 0.165s exec| 10185.50 Mgas/s| 10 peers```

**bridge-bot** 10:27
<KamilChNethermind> Yeah I was experiemtning on friday looking for some nice possibilities to increase state and also got interesting contarct (4MGas+ using modexp) and it is running very well over whle weekend producing huge blocks but state is not that much affected (it grew 3x but it means from 2.1 to 6.5 GB while entire DB in nethermind is already 75gbs)

**bridge-bot** 10:51
<KamilChNethermind> re: **@amezianehamlat**
> What kind of load are you testing currently @KamilChNethermind ? I see much higher throughput than before. Are testing precompiles ?

Imported #424,510  (b6bff.....f9c47)|  385 tx ( 77.7% parallel)| 16 ws|  0 blobs|      7 wei bfee| 1,680,607,775 ( 42.0%) gas used| 0.165s exec| 10185.50 Mgas/s| 10 peers
Interesting that you were getting different parallelization results - what I was doing was simply deploying SAME contract through last 3 days over and over again - so should be more less on the same level?

**bridge-bot** 12:07
<KamilChNethermind> Seeking for opinion

If we will make exactly same scenario which we can reproduce on 5 different envs:
1. Empty state
2. Hoodi state
3. Holesky state
4. Sepolia state
5. Mainnet state

And make some measurements and compare those 5 and get some conclusions from here do you consider it a valuable insight which we could potentially scale to reflect "moreless" what will happen if mainnet will grow 2x/3x?

Of course it is only some sort of estimate but at least we can make a real comparison and see how does it look like while we are working on state bloat.

By exact same scenario I mean getting EL backup, executing some dummy withdrawals and execute identical scenario on each chain.

This of course checks only EL side.

**bridge-bot** 12:40
<amezianehamlat> re: **@KamilChNethermind**
> Interesting that you were getting different parallelization results - what I was doing was simply deploying SAME contract through last 3 days over and over again - so should be more less on the same level?
That's actually an interesting case, we can see that all the transactions are not conflicting as the account that is deploying the contract is different for each transaction : http://172.233.96.208:8082/block/424176?tab=txs

**bridge-bot** 12:46
<amezianehamlat> re: **@KamilChNethermind**
> Seeking for opinion

If we will make exactly same scenario which we can reproduce on 5 different envs:
1. Empty state
2. Hoodi state
3. Holesky state
4. Sepolia state
5. Mainnet state

And make some measurements and compare those 5 and get some conclusions from here do you consider it a valuable insight which we could potentially scale to reflect "moreless" what will happen if mainnet will grow 2x/3x?

Of course it is only some sort of estimate but at least we can make a real comparison and see how does it look like while we are working on state bloat.

By exact same scenario I mean getting EL backup, executing some dummy withdrawals and execute identical scenario on each chain.

This of course checks only EL side.
Do you mean based on size of each state and then extrapolate from there on what would happen if we would increase mainnet state by 2 or 3x ?

**bridge-bot** 12:47
<KamilChNethermind> Yeah - holesky is like 3-4x smaller than mainnet- sepolia around 2x smaller so we can make some assumptions based on that probably

**bridge-bot** 12:47
<KamilChNethermind> But of course those are "Different" - but artificially built state also will be different - but trying to be close to real one

**bridge-bot** 12:52
<amezianehamlat> re: **@KamilChNethermind**
> Yeah - holesky is like 3-4x smaller than mainnet- sepolia around 2x smaller so we can make some assumptions based on that probably
In this case, we don't even need make any scenario as we already have them running on real world use cases, so we can even compare EL execution performance on Sepolia/Holesky/Hoodi and mainnet and try to find correlations.

**bridge-bot** 12:52
<KamilChNethermind> Yeah but here I wanted to make EXACTLY the same - same account, same scenario, same load

**bridge-bot** 12:53
<KamilChNethermind> So is easier to compare

**bridge-bot** 12:56
<amezianehamlat> I like personnally the idea, but how can we make sure that the produced blocks will have exactly the same number of transactions, or will more focus on mgas/s metric ?

**bridge-bot** 13:06
<KamilChNethermind> Valid point - But if we will capture enough data (assuming constant spam on same hardware for 24h for example) we can get some average

On the other hand we can just "Generate" newPayloads and make it sort of reproducible

If one newpayload (or 100 identical ones which will not be colliding) are giving you 50ms in average on empty state vs 75 on sepolia vs 150 on mainnet you can make some assumptions already.

**bridge-bot** 13:07
<KamilChNethermind> Trying to understand if state increase will affect our implementations more in linear way (2x state means 2x block processing) or more logarithmic where it is either speeding up (2x state 4x time) or slowing down (2x state, 1.5x time) - just to understand how it moves rather than getting very specific numbers and very correct assumptions for now

**bridge-bot** 13:08
<KamilChNethermind> At least if we won't manage to make something better short term - we will have real data based on other chains to know how this behaves

**bridge-bot** 13:13
<CPerezz> re: **@KamilChNethermind**
> Seeking for opinion

If we will make exactly same scenario which we can reproduce on 5 different envs:
1. Empty state
2. Hoodi state
3. Holesky state
4. Sepolia state
5. Mainnet state

And make some measurements and compare those 5 and get some conclusions from here do you consider it a valuable insight which we could potentially scale to reflect "moreless" what will happen if mainnet will grow 2x/3x?

Of course it is only some sort of estimate but at least we can make a real comparison and see how does it look like while we are working on state bloat.

By exact same scenario I mean getting EL backup, executing some dummy withdrawals and execute identical scenario on each chain.

This of course checks only EL side.
I thoought that one thing could be to start post-merge and simply duplicate/triplicate/whatever each tx of each block (with new sender/receiver). Funding new accounts from some faucet to perform such txs "on the go". The throughput of state-growth wouldn't be as much (txs to fund wallets dont' take much space in state). But in return you get a realistic scenario with: the hacks, the forks, bull&bear markets etc..

That should not be crazy complex to do. And would avoid needing to "engineer" all these situations we've had on mainnet.
Because mainnet is almost never worst case

**bridge-bot** 13:13
<amezianehamlat> re: **@KamilChNethermind**
> Valid point - But if we will capture enough data (assuming constant spam on same hardware for 24h for example) we can get some average

On the other hand we can just "Generate" newPayloads and make it sort of reproducible

If one newpayload (or 100 identical ones which will not be colliding) are giving you 50ms in average on empty state vs 75 on sepolia vs 150 on mainnet you can make some assumptions already.
I agree, the statistical approach can be sufficient in this case

**bridge-bot** 13:46
<terencechain> re: **@KamilChNethermind**
> http://172.233.96.208:8084/d/service_logs_dashboard/services-logs?orgId=1&from=now-15m&to=now&timezone=browser&var-instance=perfnet-geth-ps-0-val&viewPanel=panel-4
two quick notes from studying the logs
- the EL is optimistic: `Called new payload with optimistic block`
- the EL returns the following error to the EL at the new payload call: `"received an undefined execution engine error" error="beacon syncer reorging: client error while processing request"`
- will be good to have `--verbosity=debug` for prysm node


### 2025-05-06

**bridge-bot** 17:01
<KamilChNethermind> We work a little bit now on improving our setup and for that I'd like to gather info from all the EL client teams for now on docker images they are willing to run perfnets and all the other gas limit testing tools on which we are working on.

For example Nethermind will be running tests 99% of a time from `nethermindeth/nethermind:master` so whenever it is updated it will be frequently (all almost immediately) updated so we can observe almost live if some fixes from this branch are affecting the performance and if any critical issues are popping out and need to be addressed ASAP.

Can I get the same for rest of the clients (if such ones exist)? @FunnyGiulio @amezianehamlat <@486477492434239488> @vdWijden

**bridge-bot** 17:02
<KamilChNethermind> <@412614104222531604> maybe you are building some images on pandaOps side from "unstable" branches frequently?

**bridge-bot** 17:03
<shekhirin> re: **@KamilChNethermind**
> We work a little bit now on improving our setup and for that I'd like to gather info from all the EL client teams for now on docker images they are willing to run perfnets and all the other gas limit testing tools on which we are working on.

For example Nethermind will be running tests 99% of a time from nethermindeth/nethermind:master so whenever it is updated it will be frequently (all almost immediately) updated so we can observe almost live if some fixes from this branch are affecting the performance and if any critical issues are popping out and need to be addressed ASAP.

Can I get the same for rest of the clients (if such ones exist)? @FunnyGiulio @amezianehamlat <@486477492434239488> @vdWijden
you can use `ghcr.io/paradigmxyz/reth:nightly` for Reth, it's built nightly from main

**potuz** 17:03
cc <@199561711278227457> I just read this, can we use this on the RLNC devnet?

**potuz** 17:03
or can you guys produce these heavy blocks otherwise?

**bridge-bot** 17:06
<notnotstorm_p> re: **@KamilChNethermind**
> We work a little bit now on improving our setup and for that I'd like to gather info from all the EL client teams for now on docker images they are willing to run perfnets and all the other gas limit testing tools on which we are working on.

For example Nethermind will be running tests 99% of a time from nethermindeth/nethermind:master so whenever it is updated it will be frequently (all almost immediately) updated so we can observe almost live if some fixes from this branch are affecting the performance and if any critical issues are popping out and need to be addressed ASAP.

Can I get the same for rest of the clients (if such ones exist)? @FunnyGiulio @amezianehamlat <@486477492434239488> @vdWijden
does docker have much overhead when running cpu-heavy or IO-heavy EVM workloads?

**bridge-bot** 17:09
<KamilChNethermind> re: **@notnotstorm_p**
> does docker have much overhead when running cpu-heavy or IO-heavy EVM workloads?
Not sure if got that - containers for EL and CL are having all the resources available on machine, not restricted in any way.

We use for now 32G machines liek this one:
https://pcr.cloud-mercato.com/providers/linode/flavors/g6-standard-8

**kamil_chodola** 17:10
Not sure what RLNC is but if you want to observe something here I can produce such blocks quite quickly

**potuz** 17:12
we are planning a devnet with 1000 nodes where I need to measure block propagation time, ideally these should be fast blocks to execute but very very large. I care to measure how long network broadcast works

**potuz** 17:13
If this is easy to setup perhaps we can use this <@199561711278227457> <@808969530608451584> (I don't know who's gonna do that in the end lol) and we can move from geth to Nethermind for this test, it's kinda irrelevant which one is the EL anyway, the changes are only on the CL

**pk910** 17:15
yea, doesn't really matter which el to run 🙂
we haven't provisioned these machines yet (or removed it again after my machine died on last deployment attempt 😅 )
but will start the next try if everything goes well with pectra tomorrow 🙂

**parithosh** 17:15
me ser 😂  or someone from the team who's free
on the plate for as soon as pectra is done and dust settled

**bridge-bot** 17:37
<barnabasbusa> re: **@KamilChNethermind**
> <@412614104222531604> maybe you are building some images on pandaOps side from "unstable" branches frequently?
I'm happy to monitor any branch that someone requires

**bridge-bot** 18:16
<amezianehamlat> re: **@KamilChNethermind**
> We work a little bit now on improving our setup and for that I'd like to gather info from all the EL client teams for now on docker images they are willing to run perfnets and all the other gas limit testing tools on which we are working on.

For example Nethermind will be running tests 99% of a time from nethermindeth/nethermind:master so whenever it is updated it will be frequently (all almost immediately) updated so we can observe almost live if some fixes from this branch are affecting the performance and if any critical issues are popping out and need to be addressed ASAP.

Can I get the same for rest of the clients (if such ones exist)? @FunnyGiulio @amezianehamlat <@486477492434239488> @vdWijden
You can use for Besu latest docker image for x86 : hyperledger/besu:develop


### 2025-05-08

**bridge-bot** 00:52
<KamilChNethermind> https://github.com/NethermindEth/nethermind/releases/tag/1.31.10

We have bumped Sepolia and Holesky to 60m to capture any interesting data ASAP.

Let's avoid doing Hoodi for now so we can check those two and then go Hoodi next IMO.

**bridge-bot** 01:16
<jacobkaufmann> is there a running note of findings/bottlenecks identified from the perfnet experiments?

**bridge-bot** 15:56
<notnotstorm_p> almost every concern about raising the gas limit will be cleared up once the performance testnet state size reaches 2x - 3x the size of mainnet

**bridge-bot** 16:47
<CPerezz> re: **@notnotstorm_p**
> almost every concern about raising the gas limit will be cleared up once the performance testnet state size reaches 2x - 3x the size of mainnet
Following up in this soon.

Anyways, its important to highlight that there are some things we dont account for nowadays that when reach much larger state sizes would have impact.

Hence why on ACDE I asked for metrics to collect and state-bloat attack vectors that we can implement in spamoor and bombard the testnet with.

Arrive to that size isn't enough. Its about finding new worst cases there and fix them to clear the road for 7938 for example.


### 2025-05-12

**bridge-bot** 13:00
<shekhirin> @KamilChNethermind gm! Can we bump Reth from the latest image and re-run modexp spamoor run that we had before? We significantly improved its perf so would like to see if it'd be reflected in the perfnet.

**bridge-bot** 13:07
<MarekM25> re: **@shekhirin**
> @KamilChNethermind gm! Can we bump Reth from the latest image and re-run modexp spamoor run that we had before? We significantly improved its perf so would like to see if it'd be reflected in the perfnet.
@shekhirin - Kamil is on short holiday, so tagging @cbermudez97


### 2025-05-15

**bridge-bot** 20:13
<FunnyGiulio> hoodi gas limit increase to 60mn? 😛

**bridge-bot** 20:14
<FunnyGiulio> sepolia seems fine so far


### 2025-05-16

**bridge-bot** 04:58
<rjl493456442> @KamilChNethermind How do you guys generate workload on the perfNet?

We're currently working on a grant where we plan to shadow fork mainnet and generate additional workload to intentionally bloat the state. The goal is to measure client performance under such conditions.

The grantee plans to use tx-fuzz to simulate activity such as token transfers, DEX swaps, and other interactions. I assume you have something similar on your end?

**bridge-bot** 07:03
<barnabasbusa> re: **@rjl493456442**
> @KamilChNethermind How do you guys generate workload on the perfNet?

We're currently working on a grant where we plan to shadow fork mainnet and generate additional workload to intentionally bloat the state. The goal is to measure client performance under such conditions.

The grantee plans to use tx-fuzz to simulate activity such as token transfers, DEX swaps, and other interactions. I assume you have something similar on your end?
I think grantee should look into spamoor tbh!

**bridge-bot** 07:04
<barnabasbusa> tx fuzz isn’t meant for specific spamming, spamoor on the other hand is. And has lots of this functionality already implemented

**bridge-bot** 07:04
<barnabasbusa> https://github.com/ethpandaops/spamoor

**bridge-bot** 07:28
<parithoshj> re: **@rjl493456442**
> @KamilChNethermind How do you guys generate workload on the perfNet?

We're currently working on a grant where we plan to shadow fork mainnet and generate additional workload to intentionally bloat the state. The goal is to measure client performance under such conditions.

The grantee plans to use tx-fuzz to simulate activity such as token transfers, DEX swaps, and other interactions. I assume you have something similar on your end?
I have the entire tool that needs to be built described here: https://github.com/ethpandaops/tooling-wishlist/blob/master/open-ideas/state-growth-spammer.md

also had some discussions with @cbermudez97 on how implementation could look. We also have some EPF fellows who indicated interest, however that might be too late (unless they do some stretch goals).

**bridge-bot** 07:29
<barnabasbusa> Just really feel like the base tool to be iterated onto should be spamoor and not txfuzz

**bridge-bot** 07:31
<amezianehamlat> re: **@parithoshj**
> I have the entire tool that needs to be built described here: https://github.com/ethpandaops/tooling-wishlist/blob/master/open-ideas/state-growth-spammer.md

also had some discussions with @cbermudez97 on how implementation could look. We also have some EPF fellows who indicated interest, however that might be too late (unless they do some stretch goals).
With this configuration 
 ```

defi:
    enabled: true
    weight: 0.4  # 40% of transactions
    protocols:
      - type: "uniswap_v2"
        pairs: 100
        swaps_per_block: 5
      - type: "lending"
        markets: 10
```

Does the spammer deploy the uniswap contract or we need to have a specific config for that ?

**bridge-bot** 07:33
<parithoshj> re: **@amezianehamlat**
> With this configuration 
 
defi:
    enabled: true
    weight: 0.4  # 40% of transactions
    protocols:
      - type: "uniswap_v2"
        pairs: 100
        swaps_per_block: 5
      - type: "lending"
        markets: 10

Does the spammer deploy the uniswap contract or we need to have a specific config for that ?
it doesnt exist yet, but it should deploy everything for you.

we have a uniswap example here: https://github.com/ethpandaops/spamoor/blob/master/scenarios/uniswap-swaps/README.md

**bridge-bot** 07:38
<rjl493456442> Oh! It will be super useful, thanks for the information!

**bridge-bot** 09:32
<CPerezz> re: **@parithoshj**
> I have the entire tool that needs to be built described here: https://github.com/ethpandaops/tooling-wishlist/blob/master/open-ideas/state-growth-spammer.md

also had some discussions with @cbermudez97 on how implementation could look. We also have some EPF fellows who indicated interest, however that might be too late (unless they do some stretch goals).
Im collecting data wrt this exact tool. And also implementing some of the scenarios for bloatnet already

**bridge-bot** 10:35
<rjl493456442> Should we consider a joint effort for the bloatnet? Our current idea is to shadow fork mainnet and apply custom workloads on top. It might also make sense to simply reuse the existing perfNet infrastructure.

**bridge-bot** 10:36
<KamilChNethermind> We need to as it seems like 3 parties are working on similar thing :D but we are in touch already with @CPerezz

**bridge-bot** 10:42
<CPerezz> re: **@KamilChNethermind**
> We need to as it seems like 3 parties are working on similar thing :D but we are in touch already with @CPerezz
We should add @rjl493456442 to our next week's call

**bridge-bot** 10:47
<CPerezz> Let me get back on Bloatnet channel ASAP

**bridge-bot** 10:50
<cskiraly> re: **@CPerezz**
> Let me get back on Bloatnet channel ASAP
Can you add me to that channel? I would like to do some network stress testing (if that's on topic for bloatnet)


### 2025-05-17

**bridge-bot** 06:15
<nero_eth> Looks like Coinbase started signaling 100m and 60m gas:
https://gaslimit.pics/

**bridge-bot** 06:18
<justindrake> re: **@nero_eth**
> Looks like Coinbase started signaling 100m and 60m gas:
https://gaslimit.pics/
This is only a first batch. All Coinbase validators will be signalling for 60M (or more) in a couple weeks.

@Toni: Post MaxEB, do you intend to update the stats to reflect stake (as opposed to validator count)? My guess is that the green 60M bar is underrepresentative of stake.

**bridge-bot** 06:21
<pk910> re: **@nero_eth**
> Looks like Coinbase started signaling 100m and 60m gas:
https://gaslimit.pics/
100m on mainnet is a bad idea right now.
We've just managed to kill a devnet by accidentally getting a block with >10MB (txs with zero bytes)..
60M is probably fine, but everything higher needs more time to prepare and test

**bridge-bot** 06:23
<nero_eth> re: **@pk910**
> 100m on mainnet is a bad idea right now.
We've just managed to kill a devnet by accidentally getting a block with >10MB (txs with zero bytes)..
60M is probably fine, but everything higher needs more time to prepare and test
Yeah I will, so far, the diagrams for validator count vs stake look identical still.

**bridge-bot** 06:23
<nero_eth> re: **@pk910**
> 100m on mainnet is a bad idea right now.
We've just managed to kill a devnet by accidentally getting a block with >10MB (txs with zero bytes)..
60M is probably fine, but everything higher needs more time to prepare and test
10mb with 100m gas should be impossible.

**bridge-bot** 06:23
<nero_eth> 10mb can first be crossed at ~105m gas.

**bridge-bot** 06:23
<barnabasbusa> I think we had a block with 80ish million with over 10MB

**bridge-bot** 06:24
<barnabasbusa> Should be very easy to reproduce in kurtosis

**bridge-bot** 06:24
<nero_eth> 80m gas and 100mib??

**bridge-bot** 06:25
<barnabasbusa> sorry meant to say 10MB lol

**bridge-bot** 06:25
<barnabasbusa> will do some local experimentation next week

**bridge-bot** 06:25
<nero_eth> With a calldata price of 10 gas per zero byte, we cross 10mib calldata at 104.857.600 gas.

**bridge-bot** 06:27
<pk910> re: **@nero_eth**
> 10mb can first be crossed at ~105m gas.
We're getting at least close to 10M with tx only, and haven't even tried to bump the size further with consensus actions..
I'm curious what happens with attester slashings for example. They can get huge too, as they contain lists of attesting indices, which could get large

**bridge-bot** 06:29
<nero_eth> Right, we often ignore the CL part of the block, and I haven't seen numbers on the max size of the CL part of a block. 
I don't think it would be that significant, compared to the calldata, but we might want to have buffer for that.

**bridge-bot** 06:29
<nero_eth> Still, 10mib, even if you include the CL part, should be still far away with 60m or 80m gas.

**bridge-bot** 06:31
<nero_eth> 60m gas gets us to 5.7mib calldata

**bridge-bot** 06:31
<justindrake> What's the plan for >10 MiB blocks? Should the max message size be a function of gas limit (as opposed to being hardcoded)?

**bridge-bot** 06:32
<barnabasbusa> Could we just agree that the network shouldn’t really be seeing blocks over 10MB?

**bridge-bot** 06:34
<nero_eth> re: **@justindrake**
> What's the plan for >10 MiB blocks? Should the max message size be a function of gas limit (as opposed to being hardcoded)?
Not sure if this is the best approach since we could run into library limits then. 
I agree with <@412614104222531604> , and we should just make such tx impossible as there is no use case except DoS.

**bridge-bot** 06:35
<nero_eth> A pragmatic solution would be to just cap the block size at some size, say 10mib meassured in mib (which isn't great for fee markets but practically reasonable)

**bridge-bot** 06:37
<justindrake> re: **@barnabasbusa**
> Could we just agree that the network shouldn’t really be seeing blocks over 10MB?
Not sure what the timeframe for this statement is, but eventually Nielsen's law will kick in.

**bridge-bot** 06:38
<barnabasbusa> re: **@nero_eth**
> A pragmatic solution would be to just cap the block size at some size, say 10mib meassured in mib (which isn't great for fee markets but practically reasonable)
I agree with this, I have a feeling that EL side block verification should be trivial, and add a huge amount of security for a low hanging fruit.

**bridge-bot** 06:38
<barnabasbusa> re: **@justindrake**
> Not sure what the timeframe for this statement is, but eventually Nielsen's law will kick in.
We can readjust it eventually.

**bridge-bot** 06:39
<nero_eth> re: **@justindrake**
> Not sure what the timeframe for this statement is, but eventually Nielsen's law will kick in.
Was thinking of 2 years here. But yeah, it's rather pragmatic than sophisticated

**bridge-bot** 13:56
<justindrake> DM me if anyone here wants to take this :)
[attachment: file_27.jpg]

**bridge-bot** 14:04
<parithoshj> re: **@nero_eth**
> Right, we often ignore the CL part of the block, and I haven't seen numbers on the max size of the CL part of a block. 
I don't think it would be that significant, compared to the calldata, but we might want to have buffer for that.
Imagine a scenario like holesky with attester slashings, i can imagine that bloats the size up quite a lot. We’ll try and get data on this over the week!

**bridge-bot** 14:05
<parithoshj> Also we can spend the next week getting hoodi and holesky to 60m as well. Is there any other testing that needs to be done for 60m?

**bridge-bot** 14:07
<FunnyGiulio> re: **@nero_eth**
> Right, we often ignore the CL part of the block, and I haven't seen numbers on the max size of the CL part of a block. 
I don't think it would be that significant, compared to the calldata, but we might want to have buffer for that.
This is easy to compute though. You assume you have all operations to the max and I reckon it is around 32Kb<

**bridge-bot** 14:21
<terencechain> It's just two of these: `attesting_indices: List[ValidatorIndex, MAX_VALIDATORS_PER_COMMITTEE * MAX_COMMITTEES_PER_SLOT]`
I think the worst case is 2MB per block

**bridge-bot** 14:22
<FunnyGiulio> re: **@terencechain**
> It's just two of these: attesting_indices: List[ValidatorIndex, MAX_VALIDATORS_PER_COMMITTEE * MAX_COMMITTEES_PER_SLOT]
I think the worst case is 2MB per block
ah forgot abt that. But they are capped by the validator set size no?

**bridge-bot** 14:24
<terencechain> At 1m validator, the worst case is about 500KB per block
there's two indexed attestations per attester slashing

**bridge-bot** 14:25
<FunnyGiulio> Ah right sorry


### 2025-05-18

**bridge-bot** 21:33
<pk910> I've created a storage spam scenario for spamoor and did some initial testing with it.
It looks like we can fill ~2580 empty storage slots in a single block with a gas limit of 60M (can probably be optimized to do even more).
Each value consumes 32B, and as it's stored in a key->value map, each key takes 32B too.
So following that math, each of these storage spam blocks consumes 165kB additional storage (`2580*64`)
Consuming 1GB storage takes ~6500 blocks, which is 21.6h only?? 🤔 
That sounds a bit underpriced if we're worried about state growth..

**bridge-bot** 21:34
<FunnyGiulio> well, doing this attack means you need to buy ethereum for 1 day

**bridge-bot** 21:34
<FunnyGiulio> I think it is very expensive actually

**bridge-bot** 21:34
<pk910> right :D  this is worst case ofc,  which needs a lot of eth to burn

**bridge-bot** 21:35
<FunnyGiulio> yeah imo worst case state growth does not really exist

**bridge-bot** 21:35
<FunnyGiulio> unless the attacker has an infinite money glitch ofc


### 2025-05-19

**bridge-bot** 06:18
<ben_a_adams> re: **@justindrake**
> What's the plan for >10 MiB blocks? Should the max message size be a function of gas limit (as opposed to being hardcoded)?
If you want more than 10MiB, speed up slots instead. Making blocks bigger increases latency as you can't do anything until have received full block

**bridge-bot** 06:21
<ben_a_adams> 10MiB => 80Mbits * peer prorogation; 50Mbit upload, > 1 sec

transmitting to 2 peers @ 50Mbit upload > 2 sec etc

**bridge-bot** 06:32
<cskiraly> re: **@justindrake**
> What's the plan for >10 MiB blocks? Should the max message size be a function of gas limit (as opposed to being hardcoded)?
The p2p techniques to diffuse large messages are quite well known. The question is whether this is the direction we want. Anyway, the techniques:

1, eliminate store-and-forward delay. Store and forward delay means first you have to receive the whole message before you can forward it. Techniques to reduce it:
 - a, segment, the message, forward per segment. Here you also need to commit to the segments somehow, e.g. sign them
 - b, cut-through forwarding, which means preprocessing the header and starting forwarding based on that

2, Reduce duplicates when bandwidth constrained. E.g. see my writup on push-pull phase transition.

3, Segment, and erasure code, diffusing ECd segments on multiple path. Here you can use 1D RS, 2D RS as I did in my simuations, or RLC. There are slight differences, but the essence is that you cut the tail of the delay distribution, leading to stricter timings overall.

**bridge-bot** 06:33
<ben_a_adams> re: **@cskiraly**
> The p2p techniques to diffuse large messages are quite well known. The question is whether this is the direction we want. Anyway, the techniques:

1, eliminate store-and-forward delay. Store and forward delay means first you have to receive the whole message before you can forward it. Techniques to reduce it:
 - a, segment, the message, forward per segment. Here you also need to commit to the segments somehow, e.g. sign them
 - b, cut-through forwarding, which means preprocessing the header and starting forwarding based on that

2, Reduce duplicates when bandwidth constrained. E.g. see my writup on push-pull phase transition.

3, Segment, and erasure code, diffusing ECd segments on multiple path. Here you can use 1D RS, 2D RS as I did in my simuations, or RLC. There are slight differences, but the essence is that you cut the tail of the delay distribution, leading to stricter timings overall.
Segmenting also smells a little like smaller faster blocks 😉

**bridge-bot** 06:42
<cskiraly> re: **@ben_a_adams**
> Segmenting also smells a little like smaller faster blocks 😉
Indeed, I'm not saying solve this at the networking layer is the ideal solution. The networking layer has no idea of what's in the message, which leads to inefficiencies. Smaller blocks however means more overhead in other parts of the system, such as attestation traffic, attestation processing, fork choice, etc.

If you want to speed timeframes up for attestations as well, you might have to start pipelining, which interacts with fork choice logic. IMHO long term it's better to have a finer granularity (i.e. smaller blocks and better pipelining). But short term, supporting larger message sizes is easier, and beneficial even well below 10MB. IMHO benefits would start to show on the mainnet well below 1MB.

**bridge-bot** 07:21
<ben_a_adams> Need to go lower? Have 512kB as margin for CL currently https://eips.ethereum.org/EIPS/eip-7934
[attachment: file_28.jpg]

**bridge-bot** 10:58
<FunnyGiulio> I can upgrate it to be around 2.5 MB for the margin

**bridge-bot** 11:21
<nero_eth> With 7.5 mib and 2.5 CL buffer, the max gas limit we can support right now is 78,6m.

**bridge-bot** 11:21
<FunnyGiulio> We are safe for 60M :)

**bridge-bot** 11:22
<ben_a_adams> re: **@nero_eth**
> With 7.5 mib and 2.5 CL buffer, the max gas limit we can support right now is 78,6m.
why's that? I could have a tx that loops and consumes 400MGas

**bridge-bot** 11:22
<nero_eth> re: **@ben_a_adams**
> why's that? I could have a tx that loops and consumes 400MGas
How do you mean?

**bridge-bot** 11:23
<ben_a_adams> re: **@nero_eth**
> How do you mean?
Do you mean that 7.5 MiB blocks limits gaslimit to 78.6M? Not sure how they are related

**bridge-bot** 11:25
<KamilChNethermind> Calldata relation, right?

**bridge-bot** 11:25
<KamilChNethermind> With zeros

**bridge-bot** 11:25
<ben_a_adams> re: **@KamilChNethermind**
> Calldata relation, right?
Calldata is mostly irrelevant if txs are doing work?

**bridge-bot** 11:26
<nero_eth> Yes. 10mb is a hard limit. 2.5 of that is reserved for the CL worst-case. Then, only considering calldata+CL, with 78m gas you could reach that with zeros. So, practically it's probably somewhere between 75-78m.

**bridge-bot** 11:27
<amezianehamlat> re: **@ben_a_adams**
> Calldata is mostly irrelevant if txs are doing work?
You still need to handle the worst case with calldata

**bridge-bot** 11:29
<ben_a_adams> re: **@amezianehamlat**
> You still need to handle the worst case with calldata
Yeah, but previously were allowing 10MiB - 512kB, so don't see how reducing to 7.5MiB would be more of a problem; calldata wise?

**bridge-bot** 11:31
<amezianehamlat> re: **@ben_a_adams**
> Yeah, but previously were allowing 10MiB - 512kB, so don't see how reducing to 7.5MiB would be more of a problem; calldata wise?
I think it is just we didn't do the math as <@792404665068158998> did, I think this https://github.com/Sophia-Gold/EIPs/blob/8c88bf1cfd411345d9dfe31a2ee2149edad9cf47/eip-7935.md also needs to be updated, I see 150 mgas for 10 MiB EL block whereas it is more around ~104 mgas

**bridge-bot** 11:33
<amezianehamlat> re: **@amezianehamlat**
> I think it is just we didn't do the math as <@792404665068158998> did, I think this https://github.com/Sophia-Gold/EIPs/blob/8c88bf1cfd411345d9dfe31a2ee2149edad9cf47/eip-7935.md also needs to be updated, I see 150 mgas for 10 MiB EL block whereas it is more around ~104 mgas
It says less than 150 mgas, which is still accurate though

**bridge-bot** 11:33
<ben_a_adams> I'm still not getting it. the 10MiB block limits calldata to 105MGas; but that doesn't prevent us setting gaslimit to 400MGas, just calldata cannot use more than 105MGas of it; rest has to be execution

**bridge-bot** 11:34
<ben_a_adams> L1 Evm does a lot more than just pass `0` calldata values?

**bridge-bot** 11:36
<amezianehamlat> What if as a builder I build a block of 400 mgas call data ? the block is valid but will not be broadcasted

**bridge-bot** 11:37
<ben_a_adams> re: **@amezianehamlat**
> What if as a builder I build a block of 400 mgas call data ? the block is valid but will not be broadcasted
eip-7934 will kill it as invalid

**bridge-bot** 11:37
<nero_eth> re: **@amezianehamlat**
> I think it is just we didn't do the math as <@792404665068158998> did, I think this https://github.com/Sophia-Gold/EIPs/blob/8c88bf1cfd411345d9dfe31a2ee2149edad9cf47/eip-7935.md also needs to be updated, I see 150 mgas for 10 MiB EL block whereas it is more around ~104 mgas
I'll update the eip and add this table I created a while ago to it:
https://hackmd.io/65OyNvJGQe-EKALa8BwT1A

**bridge-bot** 11:37
<nero_eth>
[attachment: file_29.jpg]

**bridge-bot** 11:38
<ben_a_adams> re: **@amezianehamlat**
> What if as a builder I build a block of 400 mgas call data ? the block is valid but will not be broadcasted
Point of EIP-7934 is that will be an invalid block (if it goes over size limit) so not built https://eips.ethereum.org/EIPS/eip-7934

**bridge-bot** 11:42
<amezianehamlat> re: **@ben_a_adams**
> Point of EIP-7934 is that will be an invalid block (if it goes over size limit) so not built https://eips.ethereum.org/EIPS/eip-7934
So gas schedule is not sufficient in this case to handle that case, so when crafting transactions, users/dapp need to have a way to estimate transaction payload, it is not that complex, but I guess eth_estimateGas is more convenient to use.

**bridge-bot** 11:47
<ben_a_adams> re: **@amezianehamlat**
> So gas schedule is not sufficient in this case to handle that case, so when crafting transactions, users/dapp need to have a way to estimate transaction payload, it is not that complex, but I guess eth_estimateGas is more convenient to use.
Also have tx gaslimit of 36M https://eips.ethereum.org/EIPS/eip-7825

**bridge-bot** 11:47
<ben_a_adams> re: **@amezianehamlat**
> So gas schedule is not sufficient in this case to handle that case, so when crafting transactions, users/dapp need to have a way to estimate transaction payload, it is not that complex, but I guess eth_estimateGas is more convenient to use.
Not sure how is relevant to users?

**bridge-bot** 11:48
<ben_a_adams> Can't get close to the block size limit with a single tx (with both EIPs in)

**bridge-bot** 11:50
<amezianehamlat> re: **@ben_a_adams**
> Not sure how is relevant to users?
I mean, as a sender of a transaction, how can I be sure that my transaction is valid, and not hit the 10 MiB limit, but I agree that with EIP-7825, it is far from the 10 MiB limit. 40 mgas worst case on EL calldata is 3.81 MiB

**bridge-bot** 11:52
<amezianehamlat> So with EIP-7934 and EIP-7825, it is safe to go higher than 104 mgas per block. The block will be limited on call data but we can fill it with much more transactions

**bridge-bot** 11:52
<ben_a_adams> re: **@amezianehamlat**
> I mean, as a sender of a transaction, how can I be sure that my transaction is valid, and not hit the 10 MiB limit, but I agree that with EIP-7825, it is far from the 10 MiB limit. 40 mgas worst case on EL calldata is 3.81 MiB
If both EIP-7825 and EIP-7934 aren't in Fusaka then yes we have a problem with increasing gas; but if they both are then we don't

**bridge-bot** 11:54
<ben_a_adams> Though both are at high values; my question earlier was if 10MiB-512KiB was too high (as CL side may be bigger than 512KiB; also with propagation time at recommended bandwidth levels)

**bridge-bot** 11:54
<FunnyGiulio> + 60M is still okay for pectra

**bridge-bot** 11:55
<FunnyGiulio> It was known we were not going to bump before Fusaka past 60M anyways

**bridge-bot** 11:58
<ben_a_adams> And a 30Mgas tx is a fairly spicy size; so should it be lower? As an example for other ecosystem Solana's max tx size is 3% of a block (so ~1MGas)

**bridge-bot** 11:58
<FunnyGiulio> be careful about contract deploys

**bridge-bot** 11:59
<ben_a_adams> re: **@FunnyGiulio**
> be careful about contract deploys
Can you get to 30M with a contract deploy? (That isn't intentionally burning gas in initcode)

**sky.cactus** 12:00
I don't believe there are any constraints on contract deployment gas used?

**sky.cactus** 12:00
Any code in the constructor is going to cost you, and I don't *think* that is constrained.

**bridge-bot** 12:00
<ben_a_adams> Only in same way that a regular tx is currently unconstrained

**bridge-bot** 12:01
<ben_a_adams> But is that sensible; that a tx consumes the whole block and prevents all other txs?

**sky.cactus** 12:57
One could certainly imagine up some scenarios where it makes sense.  Particularly if you have a huge amount of work you need to do as part of a deployment and you want to make sure the whole set of things is atomic.

**bridge-bot** 12:57
<FunnyGiulio> Idk but 30M makes me reasonably sleep well at night because it has a 0% probability to break *anything*

**bridge-bot** 12:58
<cskiraly> I would simply introduce an explicit size limit for TXes. We already have limits in implementations, just not standardised. Having an explicit limit IMHO would be better. This can go together with a gas limit.

**bridge-bot** 12:58
<FunnyGiulio> re: **@cskiraly**
> I would simply introduce an explicit size limit for TXes. We already have limits in implementations, just not standardised. Having an explicit limit IMHO would be better. This can go together with a gas limit.
I think this is risky

**bridge-bot** 12:59
<cskiraly> re: **@FunnyGiulio**
> I think this is risky
could be, but I curious to hear why

**bridge-bot** 12:59
<FunnyGiulio> imo we empirically know a size where no app breaks due to law of physics (30M), the rest is kind of speculation

**bridge-bot** 12:59
<FunnyGiulio> Law of physics = we never went past 30M

**sky.cactus** 13:00
Ah, your concern is that there may be something that is already deployed that needs 36M gas transactions, but we can be quite confident that nothing deployed depends on 36M gas transactions?

**bridge-bot** 13:00
<cskiraly> Both are resource limits. gas is a CPU limit, message size is a networking limit. Both can be constrained, I still don't see why that would be risky.

**bridge-bot** 13:00
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <sky.cactus> Ah, your concern is that there may be something that is already deployed that needs 36M gas transactions, but we can be quite confident that nothing deployed depends on 36M gas transactions?
Maybe unfounded but why risk it?

**bridge-bot** 13:01
<FunnyGiulio> Like i do not get why you would want to go lower either. + I think gas limit already encapsulate tx size

**bridge-bot** 13:04
<ben_a_adams> re: **@FunnyGiulio**
> Like i do not get why you would want to go lower either. + I think gas limit already encapsulate tx size
Parallelism; can't run a tx that is entire block in parallel, so is worst case from that respect

**bridge-bot** 13:18
<FunnyGiulio> re: **@ben_a_adams**
> Parallelism; can't run a tx that is entire block in parallel, so is worst case from that respect
BAL fixes this but in my head computation is cheap

**bridge-bot** 13:19
<ben_a_adams> re: **@FunnyGiulio**
> BAL fixes this but in my head computation is cheap
Not really because whole block needs to be run sequentially if its 1 tx

**bridge-bot** 13:20
<ben_a_adams> Is nothing to run in parallel

**bridge-bot** 13:20
<FunnyGiulio> mmmh

**bridge-bot** 13:20
<FunnyGiulio> I wonder how big is the biggest tx ever observed in mainnet (and what kind of tx is that)

**bridge-bot** 13:21
<ben_a_adams> I think someone had some charts on tx gas distribution, but can't remember who @notnotstorm_p or <@792404665068158998> maybe?

**sky.cactus** 13:21
Probably a block stuffing transaction.

**bridge-bot** 13:21
<FunnyGiulio> I mean in terms of GL

**sky.cactus** 13:23
Yeah, I suspect it was someone intentionally trying to fill a block for one reason or another.

**bridge-bot** 13:25
<FunnyGiulio> I think we can start with 30M and move it lower later, e.g 10M or 1M

**bridge-bot** 13:26
<ben_a_adams> re: **@FunnyGiulio**
> I think we can start with 30M and move it lower later, e.g 10M or 1M
Harder to nerf than increase?

**bridge-bot** 13:26
<FunnyGiulio> Right right

**bridge-bot** 13:26
<FunnyGiulio> Ok, I need the data to evaluate

**bridge-bot** 13:28
<ben_a_adams> Wait, maybe it was me

**bridge-bot** 13:28
<FunnyGiulio> I'd actually consider only past year txs btw because it shows current popular apps/active projects

**bridge-bot** 13:28
<ben_a_adams> Checking my Dune 😅

**bridge-bot** 13:44
<nero_eth>
[attachment: file_30.jpg]

**bridge-bot** 13:44
<nero_eth> quickly created this one. lmk if that's what you were looking for
[attachment: file_30.jpg]

**bridge-bot** 13:45
<FunnyGiulio> Oof

**bridge-bot** 13:45
<nero_eth> quickly created this one. lmk if that's what you were looking for (last 14 days).
[attachment: file_30.jpg]

**bridge-bot** 13:45
<ben_a_adams> re: **@nero_eth**
> quickly created this one. lmk if that's what you were looking for (last 14 days).
log scale?

**bridge-bot** 13:46
<vdWijden> The zen mining usually use the rest of the block

**bridge-bot** 13:46
<nero_eth> yeah, log scaled, otherwise you would only see the first bar.

**bridge-bot** 13:46
<FunnyGiulio> Ah wait right it is log

**bridge-bot** 13:46
<ben_a_adams> re: **@nero_eth**
> yeah, log scaled, otherwise you would only see the first bar.
So most txs are under 10MGas

**bridge-bot** 13:47
<FunnyGiulio> then ok I think we can reasonably go lower than 30M

**bridge-bot** 13:48
<FunnyGiulio> 1%< txs is less than 5M, maybe we should set the limit at 5M then. Do we know what the big txs are for?

**bridge-bot** 13:49
<ben_a_adams> re: **@FunnyGiulio**
> 1%< txs is less than 5M, maybe we should set the limit at 5M then. Do we know what the big txs are for?
Probably need to check max contract deploy with calldata repricings in Pectra; make sure are clear

**bridge-bot** 13:49
<nero_eth> I expect nothing that couldn't be split into multiple tx, like this one:
https://etherscan.io/tx/0xf3b038e837de3a1a9a001640dc5e0424413c3df06f3fd6a68ae2d33f6bd53004

**bridge-bot** 13:49
<vdWijden> We can not reasonably set a limit without doing a bigger investigation into this, like we do with opcode repricings or selfdestruct

**bridge-bot** 13:50
<FunnyGiulio> re: **@vdWijden**
> We can not reasonably set a limit without doing a bigger investigation into this, like we do with opcode repricings or selfdestruct
Yeah, we should look at what these txs are

**bridge-bot** 13:50
<FunnyGiulio> Luckily they are less than 10k over one year

**bridge-bot** 13:54
<nero_eth> re: **@vdWijden**
> We can not reasonably set a limit without doing a bigger investigation into this, like we do with opcode repricings or selfdestruct
Users could have pre-signed transaction in case they lose their pk. There are services that offer that. Usually they do so with multiple different gas limits just in case of protocol changes like repricings.

**bridge-bot** 13:55
<nero_eth> Those are >500 tx from the last 30 days with a gas used larger than 25m.
[attachment: large_tx.csv]

**bridge-bot** 13:56
<FunnyGiulio> re: **@FunnyGiulio**
> Luckily they are less than 10k over one year
e.g if it is just nft mints/token transfers then I think we can safely just assume it could be split and not worry about them. if it is something more fundamental then we need to re-consider but I suspect they will be all similar txs with similar uses

**bridge-bot** 13:57
<FunnyGiulio> re: **@nero_eth**
> Those are >500 tx from the last 30 days with a gas used larger than 25m.
just picked 10 randomly, all XEN

**bridge-bot** 14:07
<FunnyGiulio> `Total transactions not meant for XEN minting: 56`

**bridge-bot** 14:08
<FunnyGiulio> just made a small python script, seems only 56 txs of those are not XEN

**bridge-bot** 14:12
<FunnyGiulio> https://etherscan.io/tx/0xd1020c5ab23c26ce594d2dba1e016b2ce5c5a4b13de59c1f82a13b79fede889c

seems to be the only one of those that is not a scam token

**bridge-bot** 14:13
<FunnyGiulio> at least at first glance

**bridge-bot** 14:17
<ben_a_adams> re: **@FunnyGiulio**
> https://etherscan.io/tx/0xd1020c5ab23c26ce594d2dba1e016b2ce5c5a4b13de59c1f82a13b79fede889c

seems to be the only one of those that is not a scam token
That's a wild tx

**bridge-bot** 14:18
<FunnyGiulio> Out of all of those txs, there is not any that screams "we need 30M tx limit" tho

**bridge-bot** 14:18
<FunnyGiulio> <@792404665068158998> if you can get me a bigger list with say all txs with gas limit >5M of the past month, maybe we can get a good idea already how feasible it is. If the the same numbers holds it would be mean that 0.01%< of all txs are not XEN and have a GL higher than 5M. After that, we can work out the scam tokens

**bridge-bot** 14:32
<ben_a_adams> re: **@FunnyGiulio**
> https://etherscan.io/tx/0xd1020c5ab23c26ce594d2dba1e016b2ce5c5a4b13de59c1f82a13b79fede889c

seems to be the only one of those that is not a scam token
This was around the time that Curve website was hacked; could be a hack tx from phishing?

**bridge-bot** 14:35
<ben_a_adams> Ah seems xchain; also is broken into multi-txs; so wouldn't be an issue with lower limit

**bridge-bot** 15:08
<ben_a_adams> Need to go lower? Have 512kB as margin for CL currently https://eips.ethereum.org/EIPS/eip-7934
[attachment: file_28.jpg]

**bridge-bot** 15:35
<ben_a_adams> re: **@ben_a_adams**
> If both EIP-7825 and EIP-7934 aren't in Fusaka then yes we have a problem with increasing gas; but if they both are then we don't
Requested both for ACDE agenda  https://github.com/ethereum/pm/issues/1533

**bridge-bot** 17:01
<notnotstorm_p> do anyone know how much gas is needed for fraud proof transactions? do those need to repost entire blobs into the calldata? do these ever actually happen on mainnet?

that's the only tx type that comes to mind as "possibly huge and also mission critical"

**bridge-bot** 17:14
<terencechain> re: **@notnotstorm_p**
> do anyone know how much gas is needed for fraud proof transactions? do those need to repost entire blobs into the calldata? do these ever actually happen on mainnet?

that's the only tx type that comes to mind as "possibly huge and also mission critical"
no need to repost full blobs in call data, optimistic rollups should just use the point evaluation precompile
arbitrum's bisection game moves cost 100-300k gas per tx, but that's implementation indepdent

**bridge-bot** 17:30
<notnotstorm_p> re: **@terencechain**
> no need to repost full blobs in call data, optimistic rollups should just use the point evaluation precompile
arbitrum's bisection game moves cost 100-300k gas per tx, but that's implementation indepdent
awesome ty

**ajsutton** 23:37
There are some cases where very large preimages need to be posted in OP Stack fault proofs (for data which isn't from blobs like L1 receipts). It's a corner case that would only be hit by someone being malicious and we have a system which allows that data to be posted across multiple transactions (albeit it's very expensive).

**ajsutton** 23:38
And actually for posting data, the maximum transaction rlp size is the main limiting factor. It's enforced out of protocol but it's a very effective cap since nearly every node refusing to gossip tx above that size.

**ajsutton** 23:39
The biggest transactions we send are L1 contract upgrades because we can bundle a bunch of chain upgrades into a single tx which simplifies the signing process. And because of the way OP Stack upgrades work that requires very little call data but burns quite a lot of gas.

**ben_a_adams** 23:40
Is about 128kB max tx size by default? though locally configured on node (Mempool accept size)

**ajsutton** 23:42
Yeah something like that. I'm always surprised at how small it is when I bump into it (but makes sense given the impact on gossip).

**ben_a_adams** 23:43
How much gas would need to be spent in tx to use this data? (Not post it)

**ben_a_adams** 23:44
Would it be > 5MGas?

**ajsutton** 23:47
For posting large preimges, I'm not sure of exact numbers but it's explicitly designed to be able to post in small increments. So it wouldn't break if you limited the tx to 5MGas - we'd just have to split it across more transactions.  And my memory is that it hits the tx size limit before gas usage becomes a consideration so it may not make any difference at all.

**ajsutton** 23:49
Contract upgrade tx for large systems (like L2s but potentially big apps as well) would be the case I'd be most worried about. They are very rare so wouldn't show up as people regularly using large tx but life becomes *way* more complex if you can't upgrade the system atomically. I would expect a 5Mgas tx limit to cause problems for upgrading OP Stack chains - even if we only upgraded one chain per tx.

**ajsutton** 23:52
hmm, I may be wrong about that actually. I can't find an example that actually does use a lot of gas, but our upgrades team was worried about hitting block gas limits so something is odd...

**ajsutton** 23:53
Oh here's one - 30 MGas limit and used 27Mil: https://etherscan.io/tx/0x5f3530e593bbac37c61dc5b7755b6a40c06c20c1a3a1b13fca5b7d00cde65c29

**ajsutton** 23:54
Which was executing [this task](https://github.com/ethereum-optimism/superchain-ops/blob/7689d5420142580b396fdc07e88d7efaefd0cbf0/src/improvements/tasks/eth/000-opcm-upgrade-v200/README.md#L3) which included 3 chains.

**ben_a_adams** 23:57
Could it have upgraded 1 at a time? So 27M /3 = 9M

Though that would still suggest maybe 10M would be a better number than 5M

**ben_a_adams** 23:58
And in future will be gas repricing down for regular opcodes to extend that out some more

**ajsutton** 23:59
Yes it could but it would make our security council and upgrades team very sad as put a lot of effort into being able to upgrade multiple chains at once to reduce the operational cost and risk. 🙂
That said, there are a couple of contracts which aren't yet following our best practice to make it easy to upgrade multiple chains at once and so wind up using a bunch more gas to deploy than they should. I'm not sure what gas difference it would actually make though (sorry I'm not a smart contracts expert...).

**ajsutton** 23:59
The other thing is that the amount of gas used in an upgrade depends a lot on what's actually going into that upgrade so they can vary quite a lot.


### 2025-05-20

**bridge-bot** 00:00
<FunnyGiulio> I mean - if we can agree that one block txs are bad then we should discourage them

**bridge-bot** 00:01
<FunnyGiulio> It may cost more but it reflects the cost in lack of parallelism in some sense

**bridge-bot** 00:02
<FunnyGiulio> Meh actually that is kind of messed up

**ajsutton** 00:03
I guess I'm saying we probably shouldn't agree on that.  If we often saw blocks with just a single tx that indicates a problem, but it seems quite reasonable to think that updating systems might use a lot of gas and benefit from being able to do that atomically in a single tx.

If it was just that the gas got more expensive (either in protocol or just needing a larger tip) that would be totally fine. These big upgrades are very rare so they don't need to be cheap.  But if they become impossible to do atomically that creates a ton of complexity and risk and we should understand how widespread that is (ie if it's just OP Stack probably fine, we'll sort something out, if it hits a bunch of apps then it would be a UX problem that would drive people away).

**bridge-bot** 00:04
<ben_a_adams> re: **@FunnyGiulio**
> I mean - if we can agree that one block txs are bad then we should discourage them
Can see some atomicity issues in doing an L2 contracts upgrade 

Unless it was deploy, deploy, deploy, proxy swap. But equally some of the initialization probably can't be done until the contracts are in place, so not sure how much can be subdivided

**bridge-bot** 00:04
<FunnyGiulio> then it seems we cannot go low

**bridge-bot** 00:05
<FunnyGiulio> At least, we answered the question. 30M limit it is ig

**bridge-bot** 00:05
<ben_a_adams> re: **@FunnyGiulio**
> then it seems we cannot go low
can't go too low :)

**bridge-bot** 00:05
<FunnyGiulio> Well that tx is 27M

**bridge-bot** 00:05
<ben_a_adams> Is different than less than 30M

**bridge-bot** 00:05
<FunnyGiulio> You are there more or less

**bridge-bot** 00:05
<notnotstorm_p> I wonder if this will be affected by jacek's opcode repricing. maybe these compute heavy txs will require a lot less gas?

**bridge-bot** 00:05
<ben_a_adams> re: **@FunnyGiulio**
> Well that tx is 27M
Was also 3 upgrades that can be subdivided

**bridge-bot** 00:07
<ben_a_adams> re: **@notnotstorm_p**
> I wonder if this will be affected by jacek's opcode repricing. maybe these compute heavy txs will require a lot less gas?
Also 8 contract deploys; which has its own pricing

**bridge-bot** 00:08
<notnotstorm_p> presumably the deploys could be a separate tx?

**bridge-bot** 00:08
<notnotstorm_p> without breaking atomicity of the upgrade

**bridge-bot** 00:09
<FunnyGiulio> My honest gut feeling is not to mess around with the limit too much

**bridge-bot** 00:09
<FunnyGiulio> I think it is not really worth it if it only is 10M for example

**bridge-bot** 00:10
<ben_a_adams> Could do 15M so larger safety margin; then revisit post opcode repricing

**bridge-bot** 00:10
<FunnyGiulio> Idt it is worth it

**bridge-bot** 00:11
<FunnyGiulio> I think we need to be pragmatic here. If we cannot get it low enough to be worth it, we should set it to smtgh safe

**bridge-bot** 00:12
<ben_a_adams> Depends if you want any guarantees from parallelism; or to have parallelism but still set block gaslimit and block time as if it was a single tx using all the gas?

**ajsutton** 00:13
Most contract impls are predeployed in OP Stack (FaultDisputeGame and PermissionedDisputeGame are the couple of contracts I mentioned that don't yet follow best practice).  But there are often new proxies that do get deployed per chain - these are much lower cost but still not nothing. It's possible to predeploy those proxies but does introduce a fair bit more complexity (and we'd probably spend a bunch of gas validating the proxy is setup correctly for safety).
And more importantly, this is just OP Stack, if we're using large tx for upgrades, there's a very good chance other people are too and we need to do the leg work to find them and understand how they would be impacted. Graphs of percentage of tx using different amounts of gas won't show these as they're very rare but very important.

**bridge-bot** 00:13
<ben_a_adams> 15M would still be double throughput of 30M (in parallel)

**bridge-bot** 00:13
<notnotstorm_p> re: **@ben_a_adams**
> Depends if you want any guarantees from parallelism; or to have parallelism but still set block gaslimit and block time as if it was a single tx using all the gas?
you wouldnt get worst case guarantees in any case because all of the txs could be modifying the same state?

**bridge-bot** 00:13
<FunnyGiulio> Yeah but like

**bridge-bot** 00:13
<FunnyGiulio> 30M is like also 1/10 of 300M

**bridge-bot** 00:14
<FunnyGiulio> rn GL is too low for us to even take this into account imo

**bridge-bot** 00:15
<ben_a_adams> re: **@notnotstorm_p**
> you wouldnt get worst case guarantees in any case because all of the txs could be modifying the same state?
Either same state is in CPU cache (vs unshared from disk/ram); or you have enough data from BLAs to not worry about it

**bridge-bot** 00:16
<ben_a_adams> Still would have a verify step to check what the BLA is telling you about the values is correct; but that could be done in parallel

**bridge-bot** 00:17
<notnotstorm_p> re: **@ben_a_adams**
> Either same state is in CPU cache (vs unshared from disk/ram); or you have enough data from BLAs to not worry about it
if there is serial dependency in computation though that kills a lot of the parallelism. maybe the IO doesn't suffer but the cpu would

**bridge-bot** 00:17
<ben_a_adams> Optimistically run all txs in parallel using BAL data; and start on stateroot, while confirming the BAL in background

**bridge-bot** 00:18
<notnotstorm_p> re: **@ben_a_adams**
> Optimistically run all txs in parallel using BAL data; and start on stateroot, while confirming the BAL in background
yea that wouldnt help speedup serial cpu dependencies tho?

**bridge-bot** 00:18
<ben_a_adams> re: **@notnotstorm_p**
> if there is serial dependency in computation though that kills a lot of the parallelism. maybe the IO doesn't suffer but the cpu would
Only to the builder; one of the BAL options has all the values you need for all txs to run in parallel without worrying about dependencies (e.g. post tx writes)

**bridge-bot** 00:20
<lrozmej> CPU is cheap

**bridge-bot** 00:20
<FunnyGiulio> re: **@lrozmej**
> CPU is cheap
Always has been

**bridge-bot** 00:21
<notnotstorm_p> not for geth
[attachment: file_32.jpg]

**bridge-bot** 00:21
<ben_a_adams> re: **@lrozmej**
> CPU is cheap
With BAL we go GPU? 😉

**bridge-bot** 00:21
<lrozmej> re: **@notnotstorm_p**
> not for geth
well they are not using the power of parallelism

**bridge-bot** 00:21
<FunnyGiulio> CPU is cheap because it gets exponentially better in the years

**bridge-bot** 00:22
<lrozmej> btw with BAL can we make protocol incentives to build parallelizable blocks?

**bridge-bot** 00:22
<notnotstorm_p> re: **@FunnyGiulio**
> CPU is cheap because it gets exponentially better in the years
if you can take advantage of parallelism

**bridge-bot** 00:22
<notnotstorm_p> re: **@ben_a_adams**
> Only to the builder; one of the BAL options has all the values you need for all txs to run in parallel without worrying about dependencies (e.g. post tx writes)
I see. so BAL's will forsure contain each tx's pre and post image of state?

**bridge-bot** 00:23
<ben_a_adams> re: **@FunnyGiulio**
> CPU is cheap because it gets exponentially better in the years
Only if you can go parallel because Dennard scaling is dead 😢 https://en.wikipedia.org/wiki/Dennard_scaling

**bridge-bot** 00:24
<ben_a_adams> re: **@notnotstorm_p**
> I see. so BAL's will forsure contain each tx's pre and post image of state?
pre location; post state (if written)

**bridge-bot** 00:24
<ben_a_adams> So any dependencies will have their changed data as part of the BAL (so no dependencies in effect)

**bridge-bot** 00:25
<notnotstorm_p> re: **@ben_a_adams**
> So any dependencies will have their changed data as part of the BAL (so no dependencies in effect)
makes sense!

**bridge-bot** 00:25
<ben_a_adams> Builder still has issues though as they don't get these advantages; but we assume they have better hardware than average validator

**bridge-bot** 00:26
<lrozmej> my reservations for BAL is that it optimizes validating a lot, but I think it may expose bottleneck in building

**bridge-bot** 00:26
<lrozmej> and actually it slightly complicates building

**bridge-bot** 00:27
<notnotstorm_p> re: **@lrozmej**
> my reservations for BAL is that it optimizes validating a lot, but I think it may expose bottleneck in building
my main concern is bandwidth. if overall system is bottlenecked by bandwidth then adding BAL+parallelism could make things slower, not faster

**bridge-bot** 00:27
<notnotstorm_p> re: **@lrozmej**
> and actually it slightly complicates building
what gets more complicated beyond just bookkeeping of state changes?

**bridge-bot** 00:33
<ben_a_adams> re: **@notnotstorm_p**
> my main concern is bandwidth. if overall system is bottlenecked by bandwidth then adding BAL+parallelism could make things slower, not faster
Will have look back

**bridge-bot** 00:33
<ben_a_adams> nice!

it would be helpful to see the mean+worstcast SSZ encoded block size alongside, to show the % increase
[attachment: file_33.jpg]

**bridge-bot** 00:35
<ben_a_adams> Worst case 1MiB for post-tx execution BAL; avg 48KiB (guessing per 36MGas)?

**bridge-bot** 00:36
<ben_a_adams> Is something that would need to take into account though

**bridge-bot** 00:37
<ben_a_adams> Worst of all cases though is to have the bandwidth increase from BAL; but then not be able to do much with the data because its all 1 tx using full block (still get parallel IO to a degree, but not parallel execution)

**bridge-bot** 00:37
<notnotstorm_p> need numbers for total execution time vs total network transport time

then we can say "transport time expected to increase by X%, execution time expected to decrease by Y%" and see which one is bigger

**bridge-bot** 00:41
<ben_a_adams> re: **@ben_a_adams**
> Worst of all cases though is to have the bandwidth increase from BAL; but then not be able to do much with the data because its all 1 tx using full block (still get parallel IO to a degree, but not parallel execution)
Then that erases any guarantees of gains, so can't say latency is 3 times lower because at least 3 txs will be being processed at once (as example); so then can't use that to lower block times or increase block gaslimit. Due to being bounded by the worst case

**bridge-bot** 00:42
<ben_a_adams> Lower tx cap is one way to reduce that worst case

**bridge-bot** 00:42
<ben_a_adams> Obvs don't want to break anything either (like OP upgrades) by going too low ;)

**bridge-bot** 00:45
<ben_a_adams> And maybe L2s go even lower; for additional parallelism gains vs L1 🤷‍♂️

Still needs to be worth it at L1 though for it to be implemented in the main ELs

**bridge-bot** 01:06
<ben_a_adams> re: **@notnotstorm_p**
> what gets more complicated beyond just bookkeeping of state changes?
I assume because the builder gets none of the benefits from BALs

**bridge-bot** 04:00
<nero_eth> Builders don't get benefits, but they are also incentiviced to not build non-parallelizable blocks, just bc this increases the chances of gettimg reorged out.
BALs would slightly increase the block size by ~20%, this is still way lower than the blocksizes we saw post dencun/pre pectra when some rollups were still using calldata. Also today, tx with starks are about  5x of the BAL size and compared to calldata, the worst-case size for BALs is still below the worst-case size for calldata (and they can't be used together, as in, you can either maximize the BAL size or the calldata, but buildimg a big calldata block would come with an (almost) empty BAL.

**bridge-bot** 04:05
<nero_eth> re: **@notnotstorm_p**
> what gets more complicated beyond just bookkeeping of state changes?
The bookkeeping itself is easy since block builders can just keep track of what they touch and the values written to disk during execution. So, no sophistication needed.

**bridge-bot** 05:15
<notnotstorm_p> re: **@nero_eth**
> Builders don't get benefits, but they are also incentiviced to not build non-parallelizable blocks, just bc this increases the chances of gettimg reorged out.
BALs would slightly increase the block size by ~20%, this is still way lower than the blocksizes we saw post dencun/pre pectra when some rollups were still using calldata. Also today, tx with starks are about  5x of the BAL size and compared to calldata, the worst-case size for BALs is still below the worst-case size for calldata (and they can't be used together, as in, you can either maximize the BAL size or the calldata, but buildimg a big calldata block would come with an (almost) empty BAL.
yea this makes sense. but if the main thrust of BAL's is to increase throughput via parallelization, should make sure that in most average cases the parallelization benefits outweight the bandwidth costs

bandwidth costs are also the main hesitation I have about starks and statelessness

**bridge-bot** 05:16
<notnotstorm_p> this would actually be a great usecase for perfnet infra...

run a testnet that uses BAL's, see how much more (or less!) gas/s each client can process under different workloads

**bridge-bot** 05:28
<nero_eth> re: **@notnotstorm_p**
> yea this makes sense. but if the main thrust of BAL's is to increase throughput via parallelization, should make sure that in most average cases the parallelization benefits outweight the bandwidth costs

bandwidth costs are also the main hesitation I have about starks and statelessness
yeah agree. If BALs turn out to only trade-off bandwidth for parallelization, then it's questionable if we really want it.
I expect that the parallelization will be worth it, especially since the data footprint is very small compared to. 

Furthermore, BALs come with 3 other nice effects: 
1) Can be used for syncing. It's like healing but without the merkle proofs.
2) Without executing any transaction, you can already compute the post state. This is particularly useful for something like FOCIL that comes with post-execution validity checks ("could a omitted tx still be appended?"). Those check can then be done pre-execution. This makes FOCIL compatible with delayed exec (see here (https://hackmd.io/@Nerolation/rkht8vVZxx) for more info on that)
3) For block-level warming, BALs can be used to distribute the warming costs evenly/fairly over all accesses, pre-execution. Today, we'd have to execute the block to see which tx accesses what and all tx must be able to pay for warming themselves. With BALs, this can be figured out upfront and the charged during execution.

**bridge-bot** 07:41
<notnotstorm_p> re: **@nero_eth**
> yeah agree. If BALs turn out to only trade-off bandwidth for parallelization, then it's questionable if we really want it.
I expect that the parallelization will be worth it, especially since the data footprint is very small compared to. 

Furthermore, BALs come with 3 other nice effects: 
1) Can be used for syncing. It's like healing but without the merkle proofs.
2) Without executing any transaction, you can already compute the post state. This is particularly useful for something like FOCIL that comes with post-execution validity checks ("could a omitted tx still be appended?"). Those check can then be done pre-execution. This makes FOCIL compatible with delayed exec (see here for more info on that)
3) For block-level warming, BALs can be used to distribute the warming costs evenly/fairly over all accesses, pre-execution. Today, we'd have to execute the block to see which tx accesses what and all tx must be able to pay for warming themselves. With BALs, this can be figured out upfront and the charged during execution.
seems like there's lots of synergy between FOCIL+warming+delayedexecution+BAL's 🤔

**bridge-bot** 07:43
<notnotstorm_p> another possible benefit is it might make it easier to run a partial state node as vitalik recently wrote about because it would give you better ability to select the portion of statediffs/txs that you care about

**.fjl** 09:45
What you wrote is true, but I feel it is a slippery slope we are on here. A lot of the properties you describe are just the general benefits of all stateless designs. BALs are good for some things, but since they do not contain a proof of the prestate, they are not safe to use as a block witness. So I'd much rather ship Verkle, which also has the same benefits you mentioned, but it comes with proofs of the values.

**bridge-bot** 10:22
<ben_a_adams> re: **@gas_limit_testing_bot**
> <.fjl> What you wrote is true, but I feel it is a slippery slope we are on here. A lot of the properties you describe are just the general benefits of all stateless designs. BALs are good for some things, but since they do not contain a proof of the prestate, they are not safe to use as a block witness. So I'd much rather ship Verkle, which also has the same benefits you mentioned, but it comes with proofs of the values.
Well would run on a full node, so have the values and can confirm the data so don't need the proofs

Would allow for optimistic parallel running (including all IO, all tx, state root etc)

Verkle proofs would add even more to bandwidth is a much larger long task; so far later deliverable and BLAs don't prevent us from doing Verkle but allow some of the benefits earlier

**bridge-bot** 10:25
<fradamt> re: **@notnotstorm_p**
> seems like there's lots of synergy between FOCIL+warming+delayedexecution+BAL's 🤔
One thing to note here, at least for the FOCIL + delayed execution part of the synergy (I haven't given much thought to warming) is that it actually doesn't depend on BALs (in the sense of specifying state accesses), but on state diffs, because all you need is to be able to statically compute the post-state. We have been saying BALs to mean "the particular version of BALs which includes post-tx values", but actually here we only care about the latter. Or even less, we only care about having a block level diff, not tx by tx

**bridge-bot** 10:26
<fradamt> Same for parallel execution. We can have parallel execution only with post-tx values (tx level diffs), without actually having a BAL, we just wouldn't also get parallel IO

**bridge-bot** 10:29
<fradamt> So in terms of bandwidth costs, it would be good to differentiate between what is incurred by including all state accesses versus just tx level or block level diffs. It might be that parallel IO is not worth the bandwidth cost of specifying all reads, but that parallel execution + better sync + ability to run a partially stateful node (eventually, with zkEVM) + easy compatibility of FOCIL and delayed execution is worth having the diffs/specifying writes

**bridge-bot** 10:34
<ben_a_adams> BALs would also give us data to imperially inform us about statelessness, delayed stateroot needs, what we can do with slot times etc; how good parallization is, so then we can make better choices on future features

**bridge-bot** 10:34
<CPerezz> re: **@ben_a_adams**
> Well would run on a full node, so have the values and can confirm the data so don't need the proofs

Would allow for optimistic parallel running (including all IO, all tx, state root etc)

Verkle proofs would add even more to bandwidth is a much larger long task; so far later deliverable and BLAs don't prevent us from doing Verkle but allow some of the benefits earlier
Verkle proofs would have considerably smaller sizes than ZKEVM ones. Or Binary trees.

Ofc, at the cost of non-PQ sec. And no proof of exec wrt. ZKEVM case.

**bridge-bot** 10:37
<CPerezz> re: **@ben_a_adams**
> BALs would also give us data to imperially inform us about statelessness, delayed stateroot needs, what we can do with slot times etc; how good parallization is, so then we can make better choices on future features
BALS don't really give you much statelessness data don't they?

I mean, you need proofs and re-execution when running a stateless node.

BALs help on re-execution (maybe?) But certainly not on data authenticity and verifiability.

Stateless nodes (specially partial ones) will need to keep re-executing and will always need proofs.

**bridge-bot** 10:37
<ben_a_adams> Verkle might be great for statelessness; so you can run on phone or watch; but will need even higher bandwidth which might not be practical for smaller devices

Then would we want some design where you would want to pull a per tx verkle changes so you could just follow your own tx in wallet, watch, phone etc rather than having a full block of verkle

**bridge-bot** 10:38
<ben_a_adams> The behaviour changes we could do with BALs would provide insights that we could then feed into that decisioning, design, research etc

**bridge-bot** 10:39
<ben_a_adams> re: **@CPerezz**
> BALS don't really give you much statelessness data don't they?

I mean, you need proofs and re-execution when running a stateless node.

BALs help on re-execution (maybe?) But certainly not on data authenticity and verifiability.

Stateless nodes (specially partial ones) will need to keep re-executing and will always need proofs.
They inform about the bandwidth increase as full statelessness will need even more data

**bridge-bot** 10:40
<ben_a_adams> So if we can't get a benefit from the additional bandwidth use on BALs; then full statelessness will be questionable (becomes a value judgement on storage space rather than any other benefit)

**bridge-bot** 10:43
<ben_a_adams> BALs would be a powerful checkpoint to give us data on path toward statelessnes; with much lower effort and faster delivery than full statelessness

**bridge-bot** 10:44
<ben_a_adams> e.g. not much has to change for BALs; a huge amount has to change for Verkle

**.fjl** 10:45
I was referring to what <notnotstorm_p> wrote about using BALs for sync, partial nodes, etc.

**.fjl** 10:46
The original idea with BALs is using them as a method of acceleration for block processing when you have the full state

**.fjl** 10:47
But it's very tempting to then go and use them for other stuff, which is kind of unsafe

**.fjl** 10:47
BALs are only safe if you have the state

**bridge-bot** 10:47
<ben_a_adams> I can see sync; as can verify the trie at end of sync; would be very annoying if it was wrong though :)

**bridge-bot** 10:48
<ben_a_adams> Since you have the state and the roots at end of sync

**bridge-bot** 10:48
<ben_a_adams> So can confirm if it was correct

**bridge-bot** 10:49
<fradamt> re: **@gas_limit_testing_bot**
> <.fjl> But it's very tempting to then go and use them for other stuff, which is kind of unsafe
You're definitely right for partially stateful nodes, that's only useful with zkEVM or some other way of ensuring validity. I don't think it's unsafe to use state diffs for sync though. Sync relies on state roots being correct. If you have a valid chain, state diffs are also correct

**bridge-bot** 10:51
<fradamt> There was a discussion on this point in a BAL channel a while ago, starting here: https://t.me/c/2288707855/210

**bridge-bot** 10:57
<lrozmej> re: **@nero_eth**
> yeah agree. If BALs turn out to only trade-off bandwidth for parallelization, then it's questionable if we really want it.
I expect that the parallelization will be worth it, especially since the data footprint is very small compared to. 

Furthermore, BALs come with 3 other nice effects: 
1) Can be used for syncing. It's like healing but without the merkle proofs.
2) Without executing any transaction, you can already compute the post state. This is particularly useful for something like FOCIL that comes with post-execution validity checks ("could a omitted tx still be appended?"). Those check can then be done pre-execution. This makes FOCIL compatible with delayed exec (see here for more info on that)
3) For block-level warming, BALs can be used to distribute the warming costs evenly/fairly over all accesses, pre-execution. Today, we'd have to execute the block to see which tx accesses what and all tx must be able to pay for warming themselves. With BALs, this can be figured out upfront and the charged during execution.
It is not like optimistic parallelization isn't already doable, it is complicated to implement but works and gives decent improvements

**bridge-bot** 10:58
<ben_a_adams> re: **@lrozmej**
> It is not like optimistic parallelization isn't already doable, it is complicated to implement but works and gives decent improvements
Still good for builder ;)

**bridge-bot** 10:58
<fradamt> But it's optimistic. Would anyone feel comfortable significantly raising the gas limit because of that?

**bridge-bot** 10:59
<nero_eth> re: **@lrozmej**
> It is not like optimistic parallelization isn't already doable, it is complicated to implement but works and gives decent improvements
agreed, what I heard from @rjl493456442 was that optimistic parallelization is great and performs well on average blocks. It's more the worst-case blocks (every tx dependent on the prev one) where optimistic parallelization struggles.

**bridge-bot** 11:00
<ben_a_adams> re: **@fradamt**
> But it's optimistic. Would anyone feel comfortable significantly raising the gas limit because of that?
Full parallelization would raise the performance for weaker validators (i.e. worst case improvements)

**bridge-bot** 11:02
<ben_a_adams> So then easier to justify faster blocks and/or higher gaslimit

**bridge-bot** 11:02
<lrozmej> re: **@ben_a_adams**
> Still good for builder ;)
yes builders will need to rely on optimistic parallelization. And as we want to keep local building a thing, kind of most if not all clients would need to implement it?

**bridge-bot** 11:03
<ben_a_adams> re: **@lrozmej**
> yes builders will need to rely on optimistic parallelization. And as we want to keep local building a thing, kind of most if not all clients would need to implement it?
If they want to build good blocks; could still build blocks without, and also how good blocks they could build depends on orderflow

**.fjl** 11:23
I understand that, theoretically, you can verify the full state at the end

**.fjl** 11:23
that's not how we sync though

**.fjl** 11:23
we want to have the guarantee that, at the end of sync, the state we have is fully consistent with the state root, without necessarily verifying it another time

**.fjl** 11:23
this is not really possible with BALs

**.fjl** 11:24
so I would say it's better to go for full statelessness

**.fjl** 11:24
it isn't that much more complex

**bridge-bot** 11:30
<ben_a_adams> re: **@gas_limit_testing_bot**
> <.fjl> this is not really possible with BALs
you have all the writes with BALs and that block hash matches header?

**bridge-bot** 11:31
<ben_a_adams> So BAL data is correct for the block in chain (or would be invalid block and not in chain)

**bridge-bot** 11:34
<ben_a_adams> re: **@gas_limit_testing_bot**
> <.fjl> so I would say it's better to go for full statelessness
full statlessness is huge with merkle; and a very big change to move to verkle? (as well as verkle not being ready as crypto tree is changing to binary tree?)

**bridge-bot** 11:36
<nero_eth> re: **@gas_limit_testing_bot**
> <.fjl> so I would say it's better to go for full statelessness
The required proofs are large. Even with BALs, we're already hesitant due to the extra data (around 20 to 50 KiB) that would need to be included in each block.

**bridge-bot** 11:38
<ben_a_adams> If BAL prevented full statelessness; would be a different conversation; but is more of an earlier deliverable?

**bridge-bot** 13:11
<dankrad> re: **@gas_limit_testing_bot**
> <.fjl> we want to have the guarantee that, at the end of sync, the state we have is fully consistent with the state root, without necessarily verifying it another time
you get that by syncing via state diffs too! you can keep updating all the Merkle paths and you do know that the state you synced is correct with reference to the final state root!

**bridge-bot** 13:17
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <.fjl> it isn't that much more complex
full statelessness is more complex than BAL and it is not even close

**bridge-bot** 13:20
<lrozmej> If there block is finalized or safe then probably enough validators already verified BAL to trust it

**bridge-bot** 13:21
<lrozmej> Those near head are less trustworthy

**bridge-bot** 13:22
<ben_a_adams> re: **@lrozmej**
> If there block is finalized or safe then probably enough validators already verified BAL to trust it
BAL is part of block; if you accept block BAL is good

**bridge-bot** 13:22
<FunnyGiulio> re: **@lrozmej**
> Those near head are less trustworthy
But this is also difficult. You need to still verify CL proposer signature so if this is not a validator client, it is fine

**bridge-bot** 13:22
<dankrad> re: **@lrozmej**
> If there block is finalized or safe then probably enough validators already verified BAL to trust it
it does not matter if you trust the BAL if you verify that the Merkle root after the update is correct.

**bridge-bot** 13:22
<FunnyGiulio> even if you go to a wrong fork for 12 secs nobody is gonna have issues on an RPC client that does not stake

**bridge-bot** 13:29
<ben_a_adams> have the header chain you are trying to follow from CL though?

**bridge-bot** 16:59
<shekhirin> re: **@shekhirin**
> @KamilChNethermind gm! Can we bump Reth from the latest image and re-run modexp spamoor run that we had before? We significantly improved its perf so would like to see if it'd be reflected in the perfnet.
gm, bump on this 😄 cc @cbermudez97

**bridge-bot** 17:36
<KamilChNethermind> Ahh sure, pinging

**bridge-bot** 20:49
<FunnyGiulio> I was wondering if you could actually implement partial statelessness today. clients tracing already support diffMode, which just returns the plain diffs in json. what if you just query them then take them and propagate them to the network by having the proposer/syncCommittee signing it? with enough validators supporting this, you could have partial statelessness without an hardfork today

**.fjl** 21:54
could even reactivate the "wit" protocol to distribute them: https://github.com/ethereum/devp2p/blob/master/caps/wit.md

**.fjl** 21:54
🙂

**.fjl** 21:55
(not entirely serious suggestion)

**bridge-bot** 21:56
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <.fjl> (not entirely serious suggestion)
I was thinking to actually propagate them on the CL's libp2p. gossip network has been mostly de-activated on EL

**bridge-bot** 21:56
<FunnyGiulio> also you need to have these witnesses signed *somehow*

**.fjl** 22:04
yeah I understand

**.fjl** 22:04
I just thought it's funny because we made this protocol 5 years ago

**.fjl** 22:05
it was created by the "Trinity" python client team because the client wanted to implement "beam sync", which was a kind of stateless sync protocol.

**bridge-bot** 22:06
<FunnyGiulio> but how can this protocol work if you cannot authenticate the witnesses?

**bridge-bot** 22:06
<FunnyGiulio> anyway this is offtopic but just my curiosity

**.fjl** 22:08
so at the time, this would've been used by the client to run the block optimistically, until it had fully backfilled the history

**.fjl** 22:08
you can read more here: https://snakecharmers.ethereum.org/beam-sync-in-80-seconds-using-meta-witnesses/

**bridge-bot** 22:09
<cskiraly> re: **@FunnyGiulio**
> I was thinking to actually propagate them on the CL's libp2p. gossip network has been mostly de-activated on EL
What you mean by "gossip network has been mostly de-activated on EL"? Transactions are "gossiped", just not with GossipSub.

**bridge-bot** 22:10
<FunnyGiulio> ah right - forgot about that

**bridge-bot** 22:10
<FunnyGiulio> but anyway you cannot do it through the EL, because you need some auth. i think if you want to do it you need to use either the sync committees or the proposer signature *unless you want to propagate 300MB** proofs

**.fjl** 22:11
yeah the requirement to sign means the CL has to participate

**.fjl** 22:11
it's OK though

**bridge-bot** 22:12
<FunnyGiulio> this is just an idea that might work today in implementing "partial statelessness" that is also not very complex (there is some degree of complexity on the CL though). i am not sure if it is good/useful enough to be seriously considered tho as an immediate solution to statelessness

**bridge-bot** 22:15
<FunnyGiulio> mh, actually, idt it is complex on the CL either. you do not even need aggregation actually, just a forwarding


### 2025-05-21

**bridge-bot** 08:13
<KamilChNethermind> re: **@shekhirin**
> gm, bump on this 😄 cc @cbermudez97
Hi!

Now doing some checks but Reth is on lastest version still performs in similar way as before for this modexp scenario

**bridge-bot** 08:13
<KamilChNethermind> BLocks around 100MGas
[attachment: file_34.jpg]

**bridge-bot** 08:17
<KamilChNethermind> INFO Starting reth version="1.4.3 (fe3653f)"

**bridge-bot** 08:27
<KamilChNethermind> @shekhirin I'll keep spamming with this for longer time so you can analyze Reth dashboard - maybe some suggestions for flags? Maybe something I do not have here?

**bridge-bot** 09:41
<shekhirin> re: **@KamilChNethermind**
> @shekhirin I'll keep spamming with this for longer time so you can analyze Reth dashboard - maybe some suggestions for flags? Maybe something I do not have here?
can you run Reth with `--engine.precompile-cache` argument?

**bridge-bot** 09:56
<KamilChNethermind> Yup, will do shortly

**bridge-bot** 10:07
<draganrakita> Hello, @shekhirin shared with me a benchmark on modexp spaming, why is that there is that big of the difference between reth and besu as they use same modexp library?

**bridge-bot** 10:08
<draganrakita> And how is that test conducted, is it one big tx that loops on modexp, or multiple transactions with randomized input for modexp?

**bridge-bot** 10:08
<draganrakita> Can't see tg history so idk if this was asked before

**bridge-bot** 10:09
<KamilChNethermind> Both kind of - multiple transactions which are looping on modexp to make each tx 2MGas sized)

**bridge-bot** 10:09
<shekhirin> is this in spamoor? couldn't find

**bridge-bot** 10:10
<draganrakita> re: **@KamilChNethermind**
> Both kind of - multiple transactions which are looping on modexp to make each tx 2MGas sized)
Do you know if nethermind is caching precompile results, this could potentially explain it?

**bridge-bot** 10:10
<shekhirin> re: **@draganrakita**
> Do you know if nethermind is caching precompile results, this could potentially explain it?
they are

**bridge-bot** 10:11
<KamilChNethermind> This is spamoor but with some parametrization - give me a sec will send you on DM

**bridge-bot** 10:25
<amezianehamlat> re: **@KamilChNethermind**
> This is spamoor but with some parametrization - give me a sec will send you on DM
Interested as well 🙏

**bridge-bot** 11:01
<lrozmej> @KamilChNethermind are those transactions the same - results can be cached or each modexp call is slightly different and results can't be cached, because I know Marcin were preparing those

**bridge-bot** 11:30
<pk910> re: **@lrozmej**
> @KamilChNethermind are those transactions the same - results can be cached or each modexp call is slightly different and results can't be cached, because I know Marcin were preparing those
Not sure if it's still the same snippet, but if so, then the inputs were pseudo randomized (taking blockhash & origin as initial randomnes, and reusing the output of each modexp call as input for the next round)

**bridge-bot** 11:37
<draganrakita> re: **@pk910**
> Not sure if it's still the same snippet, but if so, then the inputs were pseudo randomized (taking blockhash & origin as initial randomnes, and reusing the output of each modexp call as input for the next round)
Maybe i am missing something here, but `--init-opcodes` does indeed use `ORIGIN` and `BLOCKCHASH` but `--opcodes` does not touch memory and i can't find where reusing the output happens.

**bridge-bot** 11:37
<draganrakita> This is from inputs/cmd that @shekhirin received

**bridge-bot** 11:38
<pk910> it's in the memory.  CALL takes memory offsets and writes the result to memory again

**bridge-bot** 11:38
<draganrakita> re: **@pk910**
> it's in the memory.  CALL takes memory offsets and writes the result to memory again
Oh yeah

**bridge-bot** 16:37
<notnotstorm_p> https://x.com/tkstanczak/status/1925226690017390625

**bridge-bot** 16:37
<notnotstorm_p> you heard the man. lets make it happen!

**bridge-bot** 16:39
<ben_a_adams> re: **@notnotstorm_p**
> you heard the man. lets make it happen!
https://x.com/tkstanczak/status/1925225000128127452

**bridge-bot** 16:39
<FunnyGiulio> 6s is definetely possible. 1s would require breaking the speed of light tho

**bridge-bot** 16:41
<FunnyGiulio> Arb one does 250ms, but really txs confirmations are seen a few secs late anyway. Idt anyone knows how to go below 2s yet

**bridge-bot** 16:44
<notnotstorm_p> might require a lot of changes to the protocol, but Im pretty sure <1s is possible without breaking the laws of physics. just need to identify what the optimal set of changes is

**bridge-bot** 16:44
<ben_a_adams> https://x.com/tkstanczak/status/1925225000128127452
[attachment: file_35.jpg]

**bridge-bot** 16:44
<FunnyGiulio> re: **@notnotstorm_p**
> might require a lot of changes to the protocol, but Im pretty sure <1s is possible without breaking the laws of physics. just need to identify what the optimal set of changes is
Just invent wormholes

**bridge-bot** 16:44
<notnotstorm_p> re: **@FunnyGiulio**
> Just invent wormholes
plenty of global networks can do many hops inside 1s

**bridge-bot** 16:44
<terencechain> re: **@FunnyGiulio**
> Arb one does 250ms, but really txs confirmations are seen a few secs late anyway. Idt anyone knows how to go below 2s yet
Arb one is a very different architecture though, there's no p2p, you just submit tx to the rpc end point 🙂

**bridge-bot** 16:45
<FunnyGiulio> re: **@terencechain**
> Arb one is a very different architecture though, there's no p2p, you just submit tx to the rpc end point 🙂
Yes but like my point is that you are not seeing by then

**bridge-bot** 16:45
<FunnyGiulio> It is completely irrelevant how low your block times is if your users  see it 2s late anyway

**bridge-bot** 16:46
<notnotstorm_p> re: **@FunnyGiulio**
> It is completely irrelevant how low your block times is if your users  see it 2s late anyway
seeing it late is also "just" an engineering problem? no new physics required?

**bridge-bot** 16:46
<FunnyGiulio> I mean block time is just a number

**bridge-bot** 16:47
<terencechain> I think that's where pre confirmation comes in? I have no clue what's the stauts of that on L1 or ppl are using it at all

**bridge-bot** 16:47
<FunnyGiulio> Low block time is good because chain is more lively. But if people see their tx 2s late due to hops then it is kind of irrelevant to have a 1s or 250ms block time

**bridge-bot** 16:48
<FunnyGiulio> You could also just get rid of blocks and have immediate tx inclusion and call it, instant tx but it does not really mean anything

**bridge-bot** 16:48
<ben_a_adams> re: **@FunnyGiulio**
> Low block time is good because chain is more lively. But if people see their tx 2s late due to hops then it is kind of irrelevant to have a 1s or 250ms block time
150ms to cross half the globe?

**bridge-bot** 16:48
<FunnyGiulio> You got hops and other stuff

**bridge-bot** 16:48
<notnotstorm_p> re: **@FunnyGiulio**
> Low block time is good because chain is more lively. But if people see their tx 2s late due to hops then it is kind of irrelevant to have a 1s or 250ms block time
why does it need to be 2s late? what is your argument for why 1s blocktimes break the speed of light?

**bridge-bot** 16:49
<FunnyGiulio> At some point block time is just diminishing returns

**bridge-bot** 16:50
<FunnyGiulio> re: **@notnotstorm_p**
> why does it need to be 2s late? what is your argument for why 1s blocktimes break the speed of light?
Meh that was just a joke but after a certain threshold there are other things that delay the block too other than hops. You could also try submitting a tx to solana and see it takes a few secs to show up as completed

**bridge-bot** 16:50
<FunnyGiulio> Same goes for arb

**bridge-bot** 16:50
<FunnyGiulio> One of these things could be unironically the browser itself or the RPC processing time/caches

**bridge-bot** 16:53
<notnotstorm_p> ah sure. but we're constantly learning lessons and moving up the tech tree for better consensus architectures. 1s seems entirely within the realm of possibility, especially for large upgrades to the protocol that incorporate current and future learnings. we should be open to it

**bridge-bot** 16:53
<FunnyGiulio> Honestly, you could just try making a tx to arb one and see how much time it takes for your wallet to see as confirmed

**bridge-bot** 16:54
<FunnyGiulio> 1s is possible with a LOT of work but it might be potentially unnecessary. The lower you go, the more exponentially difficult decreasing the slot time is and returns get exponentially lower

**bridge-bot** 17:00
<notnotstorm_p> re: **@FunnyGiulio**
> 1s is possible with a LOT of work but it might be potentially unnecessary. The lower you go, the more exponentially difficult decreasing the slot time is and returns get exponentially lower
for human interfaces there are huge diminishing returns once you approach 100-200ms. but before that can make the difference between something feeling interactive or not

for MEV many forms of MEV scale as sqtr(slot_time) so 1s would cut the value extraction by 2.4x compared to 6s

for interop lower slot times will make the L1+L2 feel like one unified chain because L1<-->L2 interop will become lower friction. also any use cases taht use L1 as message bus between L2's

lowering the slot time will definitely be labor intensive but I don't think we're anywhere near diminishing returns and so I don't think anyone can say with certainty where the diminishing returns will start to really kick in

**bridge-bot** 17:02
<FunnyGiulio> I think you should just try it

**bridge-bot** 17:02
<soispoke> https://x.com/VitalikButerin/status/1925235068177465412

this

**bridge-bot** 17:02
<FunnyGiulio> like i could argue it is not possible but i do not have to because arb one and solana exist

**bridge-bot** 17:02
<notnotstorm_p> re: **@FunnyGiulio**
> I think you should just try it
maturing perfnet infra will be the first step!

**bridge-bot** 17:03
<FunnyGiulio> re: **@soispoke**
> https://x.com/VitalikButerin/status/1925235068177465412

this
this is what i am talking about btw. that is much better

**bridge-bot** 17:04
<FunnyGiulio> but under 1-2s it does not make a difference anyway and you can try it today. just use arb one and solana

**bridge-bot** 17:05
<notnotstorm_p> re: **@FunnyGiulio**
> but under 1-2s it does not make a difference anyway and you can try it today. just use arb one and solana
there are other existence proofs. megaeth did an interactive frogger game where every move was an onchain tx

**bridge-bot** 17:08
<FunnyGiulio> but i think it does not wait for confirmation? i think I read it somewhere, they just ignore the delay i am pretty sure

**bridge-bot** 17:08
<notnotstorm_p> re: **@FunnyGiulio**
> this is what i am talking about btw. that is much better
it's a good take from vitalik but he's also not making a detailed argument of why this might be impossible. future advancements in consensus architectures could lower the slot time floor on networks decentralized+CR. maybe not 1s, but I dont think anyone really knows

**bridge-bot** 17:09
<FunnyGiulio> it's not impossible, it is just very unnecessary. i mean you could just use a chain with sub-second block times and observe the confirmation does not come sub-second

**bridge-bot** 17:09
<FunnyGiulio> i mean arb and solana can do it so it is possible

**bridge-bot** 17:13
<notnotstorm_p> I dont disagree that it might be incredibly difficult or even imposible to do subsecond slot time with decentralization+CR (time will tell)

but I strongly disagree that it would be useless. long slot time is one of ethereum's biggest weaknesses compared to other chains, for the UX/MEV/interop advantages I listed above

**bridge-bot** 17:13
<soispoke> For CR I think it’s somewhat difficult not to have a public mempool model, and a set of geographically distributed nodes ensuring transactions broadcast publicly are actually getting included in blocks.

**bridge-bot** 17:14
<FunnyGiulio> re: **@notnotstorm_p**
> I dont disagree that it might be incredibly difficult or even imposible to do subsecond slot time with decentralization+CR (time will tell)

but I strongly disagree that it would be useless. long slot time is one of ethereum's biggest weaknesses compared to other chains, for the UX/MEV/interop advantages I listed above
I agree we should decrease slot time; 12s is too much. I am not convinced sub-2s makes sense

**bridge-bot** 17:15
<FunnyGiulio> also add to this an opportunity cost argument

**bridge-bot** 17:15
<notnotstorm_p> re: **@FunnyGiulio**
> I agree we should decrease slot time; 12s is too much. I am not convinced sub-2s makes sense
ok yea. I'd be perfectly happy to aim for 2s and cross that bridge when we get there

**bridge-bot** 17:16
<gakonst> I would do as low as possible to support good network topology, and then just allow the same slots proposer to do multiple blocks in a row to go faster, similar to Solana

**bridge-bot** 17:16
<gakonst> So it's like a preconfirmation in a way

**bridge-bot** 17:17
<gakonst> (This should ideally be compatible w FOCIL stuff)

**bridge-bot** 17:18
<FunnyGiulio> I think we should worry when time comes. 6s is a fine goal

**bridge-bot** 17:20
<notnotstorm_p> re: **@gakonst**
> I would do as low as possible to support good network topology, and then just allow the same slots proposer to do multiple blocks in a row to go faster, similar to Solana
solana shreds are also an interesting network transport concept...start transmitting subsets of the block prior to the block being fully assembled

allows expanding the effective length of the network transport phase within each slot

**bridge-bot** 17:20
<FunnyGiulio> Solana also does not have a mempool fyi

**bridge-bot** 17:20
<notnotstorm_p> right

**bridge-bot** 17:21
<FunnyGiulio> which is actually onw of their biggest optimizations here

**bridge-bot** 17:21
<notnotstorm_p> ethereum doesnt either half the time

**bridge-bot** 17:21
<FunnyGiulio> They just gossip the leader IP and just send straight to him and this is also why Solana has the same proposer over multiple blocks. This way, they can leverage this quite well

**bridge-bot** 17:22
<notnotstorm_p> there are still lessons to be learned. e.g. from shreds the concept of beginning block transmission prior to the block being fully assembled

**bridge-bot** 17:23
<FunnyGiulio> re: **@FunnyGiulio**
> They just gossip the leader IP and just send straight to him and this is also why Solana has the same proposer over multiple blocks. This way, they can leverage this quite well
Eth can "easily" do this btw but It comes at a cost (which is that validators have no privacy. I dont have an opinion here but worth mentioning)

**bridge-bot** 17:26
<notnotstorm_p> you could do a version of shreds that is still gossiped. and if it's from big proposer relays that don't want to leak their orderflow txs beforehand, could do a commit reveal thing

**bridge-bot** 17:26
<FunnyGiulio> re: **@gakonst**
> I would do as low as possible to support good network topology, and then just allow the same slots proposer to do multiple blocks in a row to go faster, similar to Solana
btw to fully leverage this you need to send straight to leader

**bridge-bot** 17:27
<FunnyGiulio> re: **@notnotstorm_p**
> you could do a version of shreds that is still gossiped. and if it's from big proposer relays that don't want to leak their orderflow txs beforehand, could do a commit reveal thing
I actually need to inform myself about this. No idea what "shreds" are here

**bridge-bot** 17:27
<notnotstorm_p> re: **@FunnyGiulio**
> I actually need to inform myself about this. No idea what "shreds" are here
I learned about them recently. theyre neat

**bridge-bot** 17:40
<ben_a_adams> Not necessarily; just have to be better

14 hops from middle of UK to Australia ; 280ms round trip time
[attachment: file_36.jpg]

**bridge-bot** 17:46
<FunnyGiulio> re: **@ben_a_adams**
> Not necessarily; just have to be better

14 hops from middle of UK to Australia ; 280ms round trip time
Solana optimizes for subsecond slot time. for 6s current ETH is good enough

**bridge-bot** 17:46
<FunnyGiulio> But their rationale to send straight to leader is connected to why one leader is elected once every 20 minutes

**bridge-bot** 17:48
<ben_a_adams> re: **@FunnyGiulio**
> But their rationale to send straight to leader is connected to why one leader is elected once every 20 minutes
And why they have issues with no buffering; and people have to keep spamming txs to get them to land, so tried mempools, which helped except it ruined their users even more with mev

**bridge-bot** 17:51
<raulkr> re: **@FunnyGiulio**
> They just gossip the leader IP and just send straight to him and this is also why Solana has the same proposer over multiple blocks. This way, they can leverage this quite well
Solana can do this because they don't have a mempool (but tx forwarding via Gulf Stream), 80% of their stake is concentrated in 150 validators, participation in Turbine is permissioned, and these beefy validators have extremely optimized underlays to one another

**bridge-bot** 17:52
<FunnyGiulio> re: **@raulkr**
> Solana can do this because they don't have a mempool (but tx forwarding via Gulf Stream), 80% of their stake is concentrated in 150 validators, participation in Turbine is permissioned, and these beefy validators have extremely optimized underlays to one another
I mean - we can do this too. you make the proposer sign their own ip and you gossip it

**bridge-bot** 17:52
<raulkr> that deanonymises validators

**bridge-bot** 17:53
<FunnyGiulio> yeah but i was explaining how they did it

**bridge-bot** 17:53
<FunnyGiulio> i am not making an argument

**bridge-bot** 17:53
<raulkr> of course, and we have ENRs which are also self-certified address records

**bridge-bot** 17:53
<raulkr> it's not a technology problem, it's values/principles disparity

**bridge-bot** 17:53
<raulkr> Ethereum actually values decentralization

**bridge-bot** 17:54
<raulkr> which means we're subject to an entirely different universe of tradeoffs

**bridge-bot** 17:54
<FunnyGiulio> yeah i am just explaining why what they do make sense with proposers

**bridge-bot** 17:54
<FunnyGiulio> i am not making a point

**bridge-bot** 17:55
<FunnyGiulio> it hurts anonymity not decentralisation btw

**bridge-bot** 17:57
<raulkr> re: **@FunnyGiulio**
> it hurts anonymity not decentralisation btw
what does?

**bridge-bot** 17:57
<FunnyGiulio> sending straight to leader

**bridge-bot** 17:58
<raulkr> well, not really, if you deanonymise validators by design, they will get spammed, which means they'll need to invest in extra infra to defend themselves, and now you've increased the barrier to entry by one more notch, hurting decentralization

**bridge-bot** 17:59
<raulkr> beefy infra and tons of edge filtering/protection is literally how this works in Solana

**bridge-bot** 18:00
<FunnyGiulio> yeah i mean - you can do this on any chain really tho

**bridge-bot** 18:01
<FunnyGiulio> it just takes a few extra steps - idt it really hurt any new assumption. triangulating miners/validators is easy in both bitcoin and ethereum

**bridge-bot** 18:05
<raulkr> sure, there are some papers that show that you can deanonymise ~15% of validators. but that's not the same as enshrining forwarding txs to leader _by design_, as that systematically deanonymises validators.

**bridge-bot** 18:06
<FunnyGiulio> i mean sure, i just do not think it really make things worst from a DDOS perspective. 15% is already enough to take down the chain with enough luck

**bridge-bot** 18:07
<FunnyGiulio> i mean it just take a few extra steps

**bridge-bot** 18:10
<raulkr> re: **@FunnyGiulio**
> i mean sure, i just do not think it really make things worst from a DDOS perspective. 15% is already enough to take down the chain with enough luck
hm, that doesn't sound right, not based on the current consensus.

**bridge-bot** 18:14
<notnotstorm_p> re: **@FunnyGiulio**
> But their rationale to send straight to leader is connected to why one leader is elected once every 20 minutes
afaict a solana leader is elected every 4 seconds, not every 20 minutes

**bridge-bot** 18:17
<FunnyGiulio> re: **@notnotstorm_p**
> afaict a solana leader is elected every 4 seconds, not every 20 minutes
Uh?

**bridge-bot** 18:17
<raulkr> slots are 400ms and leaders are elected for N consecutive slots, usually 4 afaik

**bridge-bot** 18:18
<FunnyGiulio> That is the leader schedule

**bridge-bot** 18:18
<FunnyGiulio> Ops

**bridge-bot** 18:18
<FunnyGiulio> Got numbers confused (48 hrs)

**bridge-bot** 19:31
<raulkr> re: **@FunnyGiulio**
> Got numbers confused (48 hrs)
that’s epochs, epochs last 432k slots. and the leader schedule is known for the current and next epochs ahead of time

**bridge-bot** 19:33
<FunnyGiulio> re: **@raulkr**
> that’s epochs, epochs last 432k slots. and the leader schedule is known for the current and next epochs ahead of time
Yes I know. Got confused with ETH finality

**bridge-bot** 19:34
<FunnyGiulio> Too many protocols to keep in my head

**bridge-bot** 19:44
<parithoshj> re: **@raulkr**
> beefy infra and tons of edge filtering/protection is literally how this works in Solana
I tried getting a solana node up last week (definitely encourage others to try that experience out too) and essentially didnt find any peers at all, irrespective of time or what i tried. I spoke to a node operator and they basically said its by design, there’s no mempool and i have no stake, so there’s 0 reason anyone node would peer with me. 

Its interesting design choices, all i wanted to do was sync and query the chain 😅

**bridge-bot** 19:48
<raulkr> re: **@parithoshj**
> I tried getting a solana node up last week (definitely encourage others to try that experience out too) and essentially didnt find any peers at all, irrespective of time or what i tried. I spoke to a node operator and they basically said its by design, there’s no mempool and i have no stake, so there’s 0 reason anyone node would peer with me. 

Its interesting design choices, all i wanted to do was sync and query the chain 😅
yep, that’s because you announced yourself in CRDS with 0 stake and therefore (a) nobody wanted to peer with you, and (b) you weren’t allowed to even receive Turbine traffic

**bridge-bot** 19:51
<raulkr> Alpenglow makes matters worse because (a) they now prioritize broadcasting to peers in descending order of stake, and (b) they expect bandwidth proportional to stake (for their shred relay layer). So it enshrines the concept of an in-circle even further in the protocol. Ah, and they relax consensus security to 5f+1 (only 20% fault tolerance)


### 2025-05-22

**bridge-bot** 07:53
<ben_a_adams> Aside I don't think changing the defaults will have a huge direct impact since all the CLs were slow in updating the defaults; which means most validators have a manual value set (as gaslimit went up before defaults were changed for mevboost)

Will be a signal; but the tardiness on changing defaults means the direct control the devs had (by the defaults being used) is gone to some degree

**bridge-bot** 07:54
<ben_a_adams> Gaslimit is now decentralised 😅

**bridge-bot** 07:58
<ben_a_adams> Is still important for the signal though; to show its supported by metrics rather than vibes


### 2025-05-26

**bridge-bot** 10:17
<KamilChNethermind> Hi all!

While we are working on perfnet2 which was stuck a little bit because of infra provider (but we have it now and kicking it off soon) we have something new to share (but work still in progress but with very valuable insights).

http://172.233.96.208:8084/d/fel9iensrsdtsa/gas-limit-monitoring?orgId=1&from=now-7d&to=now&timezone=browser&var-ClientName=$__all&var-TestTitle=$__all

Here are some of our tests for opcodes analysis (basically stress with blocks full of specific opcodes execution) - we already executed that in past but now we are reworking it + added Grafana + DB to store results and make data analysis on them.

Data still may have some flaws and we are working on making scenarios to avoid client caches but there are some interesting insights already.

7 days ago we used official versions of ELs and now we swapped to develop branches
Client version mapping

Client     -> Old version -> New version
besu    -> 25.4.1->  develop
erigon ->  erigon v3.0.3 -> main
geth -> geth v1.15.11 -> master
nethermind -> 1.31.10  -> master
reth -> reth v1.3.12 -> main

Very interesting insights especially around performance regression:

Nethermind - about 50% drop on *Origin* opcode
Reth - about 45% drop on *SelfBalance* opcode
Reth - around 20% on all *Keccak* tests
Geth and Besu are fluctuating results much more on dev branches than on stable ones

On the other hand we have big improvements:
Nethermind - Gas (129%), Caller (100%), GasPop/GasLimit - 60%
Reth - GasLimit (18%), Identity (15%)
Geth - ECRecovery - 5%

Note:
Erigon for some reason does not work for us yet - working on that
Nethermind have precompiles caching enabled - we need to work on non cachable scenarios (in progress).

PLEASE take a look on that - seems like some regressions are very major but maybe not yet released (Nethermind and Reth mostly).

**bridge-bot** 10:32
<KamilChNethermind> BTW - the infra behind is executing tests, then pull latest development images and then reruns the tests and so on 24/7.

This way <@316280621783580673> already noticed some very interesting improvements, pushed PR, waited for it to be reviewed and merged, hopped into the dashboard and was able to view the improvement "live" - encouraging anyone out there to do the same - no effort needed, just PR and merge to your develop/main/master after proper internal testing.

**bridge-bot** 10:35
<shekhirin> re: **@KamilChNethermind**
> BTW - the infra behind is executing tests, then pull latest development images and then reruns the tests and so on 24/7.

This way <@316280621783580673> already noticed some very interesting improvements, pushed PR, waited for it to be reviewed and merged, hopped into the dashboard and was able to view the improvement "live" - encouraging anyone out there to do the same - no effort needed, just PR and merge to your develop/main/master after proper internal testing.
this is a very good setup, thx. Do you have any alerts set up to help identify regressions quicker?

**bridge-bot** 10:36
<KamilChNethermind> Not yet - but good point and we will add that - still working on proper Dashboard and deciding on infra (for now running on "average local builder machine") - thinking if we shouldn't use a bit weaker one to treat it more from "worst-case" scenario point of view.

**bridge-bot** 10:37
<shekhirin> > basically stress with blocks full of specific opcodes execution

for selfbalance, that would mean that it's always requesting the balance for the same address?

**bridge-bot** 10:37
<shekhirin> also, any plans to make it open source? So that teams can easier see how a certain test is set up, etc.

**bridge-bot** 10:38
<KamilChNethermind> All tests should be here
https://github.com/NethermindEth/gas-benchmarks

**bridge-bot** 10:38
<KamilChNethermind> We have more on side repo which we plan to push there - some of them are already executed

**bridge-bot** 11:03
<lrozmej> re: **@KamilChNethermind**
> Hi all!

While we are working on perfnet2 which was stuck a little bit because of infra provider (but we have it now and kicking it off soon) we have something new to share (but work still in progress but with very valuable insights).

http://172.233.96.208:8084/d/fel9iensrsdtsa/gas-limit-monitoring?orgId=1&from=now-7d&to=now&timezone=browser&var-ClientName=$__all&var-TestTitle=$__all

Here are some of our tests for opcodes analysis (basically stress with blocks full of specific opcodes execution) - we already executed that in past but now we are reworking it + added Grafana + DB to store results and make data analysis on them.

Data still may have some flaws and we are working on making scenarios to avoid client caches but there are some interesting insights already.

7 days ago we used official versions of ELs and now we swapped to develop branches
Client version mapping

Client     -> Old version -> New version
besu    -> 25.4.1->  develop
erigon ->  erigon v3.0.3 -> main
geth -> geth v1.15.11 -> master
nethermind -> 1.31.10  -> master
reth -> reth v1.3.12 -> main

Very interesting insights especially around performance regression:

Nethermind - about 50% drop on Origin opcode
Reth - about 45% drop on SelfBalance opcode
Reth - around 20% on all Keccak tests
Geth and Besu are fluctuating results much more on dev branches than on stable ones

On the other hand we have big improvements:
Nethermind - Gas (129%), Caller (100%), GasPop/GasLimit - 60%
Reth - GasLimit (18%), Identity (15%)
Geth - ECRecovery - 5%

Note:
Erigon for some reason does not work for us yet - working on that
Nethermind have precompiles caching enabled - we need to work on non cachable scenarios (in progress).

PLEASE take a look on that - seems like some regressions are very major but maybe not yet released (Nethermind and Reth mostly).
we can also disable precompiles caching for those tests

**bridge-bot** 11:03
<amezianehamlat> re: **@KamilChNethermind**
> BTW - the infra behind is executing tests, then pull latest development images and then reruns the tests and so on 24/7.

This way <@316280621783580673> already noticed some very interesting improvements, pushed PR, waited for it to be reviewed and merged, hopped into the dashboard and was able to view the improvement "live" - encouraging anyone out there to do the same - no effort needed, just PR and merge to your develop/main/master after proper internal testing.
Interesting setup indeed, how can we check which load is applied when without looking into the transactions ? to check the improvements you need to apply the same load after installing the improvements. How other clients can know that the load before is the same as the load after ? 
It would be nice to see which load is applied when ?
Ex. 
Modexp load testing : from xx/xx to xx/xx
7702 tx load testing : from xx/xx to xx/xx

**bridge-bot** 11:04
<KamilChNethermind> re: **@lrozmej**
> we can also disable precompiles caching for those tests
For sure - but it is quite valuable addon to have for all clients - and have tests which are trying to avoid it at any costs so we can see cachable and noncacheable tests

**bridge-bot** 11:05
<KamilChNethermind> re: **@amezianehamlat**
> Interesting setup indeed, how can we check which load is applied when without looking into the transactions ? to check the improvements you need to apply the same load after installing the improvements. How other clients can know that the load before is the same as the load after ? 
It would be nice to see which load is applied when ?
Ex. 
Modexp load testing : from xx/xx to xx/xx
7702 tx load testing : from xx/xx to xx/xx
Not yet possible - but we are trying to figure it out now + add EL metrics for that as for now only perfnet ones are there but this is like separate thing but reusing same Grafana

**bridge-bot** 11:24
<amezianehamlat> re: **@KamilChNethermind**
> All tests should be here
https://github.com/NethermindEth/gas-benchmarks
Are the tests related to EVM performance from https://github.com/NethermindEth/gas-benchmarks done on the devnet ? I believe the test needs to run its own docker containers multiple times when we configured multiple runs. Have you modified the setup to make the test from gas-benchmarks run on the devnet ?

**bridge-bot** 11:26
<KamilChNethermind> re: **@amezianehamlat**
> Are the tests related to EVM performance from https://github.com/NethermindEth/gas-benchmarks done on the devnet ? I believe the test needs to run its own docker containers multiple times when we configured multiple runs. Have you modified the setup to make the test from gas-benchmarks run on the devnet ?
Also working on that 😆Currently we tried with one which was deploying contracts, now working on spamoor improvement to easily deploy and call such ones (there are some small problems with that but eventually each and every scenario from gas-benchmarks should be executable on live network).

**bridge-bot** 15:31
<justindrake> re: **@justindrake**
> 
Ethrex crossed 1 gigagas/sec this week :)

**bridge-bot** 15:33
<fede_intern> we just could sync with holesky using our levm (we were using revm until recently)

**bridge-bot** 15:33
<fede_intern> performance can be improved quite a bit, we need to solve some issues with state management. our priority was to have a small vertically integrated codebase (less than 60k lines of code for l1, l2, evm and all the dependencies we reimplemented). performance is our top notch priority now that things are working

**bridge-bot** 15:34
<fede_intern> adding our team leads that are focusing on performance

**bridge-bot** 15:36
<KamilChNethermind> That sounds great!

What tools or methods you used to measure that gigagas performance? Was that on some specific kind of load or some reprocessing of blocks?

**bridge-bot** 15:37
<fede_intern> reprocessing of blocks, we still need to do a lot of work

**bridge-bot** 15:37
<fede_intern> don't want to be overly optimistic, we did a few tests. we will be sharing things so that they are easily reproducible. we are still slower than reth by 2 or 3 on long running benchmarks

**bridge-bot** 15:38
<KamilChNethermind> re: **@fede_intern**
> reprocessing of blocks, we still need to do a lot of work
Was it while syncing some archival ones or on tip? Or it was some engineAPI calls?

**bridge-bot** 15:38
<KamilChNethermind> re: **@fede_intern**
> don't want to be overly optimistic, we did a few tests. we will be sharing things so that they are easily reproducible. we are still slower than reth by 2 or 3 on long running benchmarks
Oh this is really useful! We collect here quite a lot of various ideas or tests to put it into single place

**bridge-bot** 15:38
<fede_intern> but we are super happy with the results. security, minimalism are the priorities for us, performance will be next. i am sure others will be able to always be faster than us because of the design principles we chose

**bridge-bot** 15:38
<fede_intern> re: **@KamilChNethermind**
> Was it while syncing some archival ones or on tip? Or it was some engineAPI calls?
let me ask, don't want to lie. i just got the news on friday night and shared with justin hehe. as soon as we have everything done we will share a blog post with all the data

**bridge-bot** 15:39
<fede_intern> https://blog.lambdaclass.com/celebrating-a-year-of-ethrex/

**bridge-bot** 15:39
<justindrake> re: **@fede_intern**
> we just could sync with holesky using our levm (we were using revm until recently)
What is the TLDR of levm?

1) Is it a from-scratch implementation written in Rust?
2) Can it be used as an alternative to revm in the context of zkVMs and EVM snarkification? (The de facto monopoly of revm/reth is a little scary.)
3) Is it faster than revm? Can you share benchmarks?

**bridge-bot** 15:39
<fede_intern> 1) yes, scratch implementation written in rust
2) yes, it can
3) it's slower yet

**bridge-bot** 15:39
<fede_intern> the way we do engineering work in lambda is always the same: for us simplicity is the top notch priority, security next and performance last. we believe you can achieve top notch performance long term by having a small surface to optimize

**bridge-bot** 15:40
<fede_intern> "We are very opinionated about how to write Rust code. While we love the language for its mix of high performance, memory safety guarantees and high level language constructs, we believe it is easy to get carried away with its features and overcomplicate codebases; having a rich and expressive type system does not mean one should take every opportunity to reify every problem into it through a trait. This obfuscates code for newcomers and makes it more complex at very little benefit.
For developers, all this has an impact not only on readability and ease of use, but also on compilation times. Complex code architectures with many traits and macros add to compile times, which hurts developer experience. It is not uncommon to see Rust projects take multiple minutes to compile on modern machines, and code complexity plays a big part in that.
However, simplicity and minimalism is not just about making developer experience easier. The fewer the lines of code, the easier it is to maintain the code, to find bugs or vulnerabilities, and to spot possible performance bottlenecks and improvements. It also reduces the attack surface for security vulnerabilities to be there in the first place."

**bridge-bot** 15:40
<fede_intern> we have been keeping up with all the great work teams are doing in performance, it's pretty impressive

**bridge-bot** 15:41
<fede_intern> we have been checking geth and nethermind codebase mostly, they are great

**bridge-bot** 15:41
<fede_intern> particularly taking into account how old the codebases are

**bridge-bot** 15:41
<fede_intern> super bullish on ethereum

**bridge-bot** 15:45
<notnotstorm_p> re: **@KamilChNethermind**
> Hi all!

While we are working on perfnet2 which was stuck a little bit because of infra provider (but we have it now and kicking it off soon) we have something new to share (but work still in progress but with very valuable insights).

http://172.233.96.208:8084/d/fel9iensrsdtsa/gas-limit-monitoring?orgId=1&from=now-7d&to=now&timezone=browser&var-ClientName=$__all&var-TestTitle=$__all

Here are some of our tests for opcodes analysis (basically stress with blocks full of specific opcodes execution) - we already executed that in past but now we are reworking it + added Grafana + DB to store results and make data analysis on them.

Data still may have some flaws and we are working on making scenarios to avoid client caches but there are some interesting insights already.

7 days ago we used official versions of ELs and now we swapped to develop branches
Client version mapping

Client     -> Old version -> New version
besu    -> 25.4.1->  develop
erigon ->  erigon v3.0.3 -> main
geth -> geth v1.15.11 -> master
nethermind -> 1.31.10  -> master
reth -> reth v1.3.12 -> main

Very interesting insights especially around performance regression:

Nethermind - about 50% drop on Origin opcode
Reth - about 45% drop on SelfBalance opcode
Reth - around 20% on all Keccak tests
Geth and Besu are fluctuating results much more on dev branches than on stable ones

On the other hand we have big improvements:
Nethermind - Gas (129%), Caller (100%), GasPop/GasLimit - 60%
Reth - GasLimit (18%), Identity (15%)
Geth - ECRecovery - 5%

Note:
Erigon for some reason does not work for us yet - working on that
Nethermind have precompiles caching enabled - we need to work on non cachable scenarios (in progress).

PLEASE take a look on that - seems like some regressions are very major but maybe not yet released (Nethermind and Reth mostly).
incredible work and incredible data! this approach basically pro <clipped message>

**bridge-bot** 15:47
<MarekM25> re: **@notnotstorm_p**
> incredible work and incredible data! this approach basically produces the godmode dataset for a lot of end-to-end pricing+optimization challenges
Now, very important goal will be to standardize the format for benchmarks

**bridge-bot** 15:47
<MarekM25> so that many teams can generate vectors

**bridge-bot** 15:49
<notnotstorm_p> absolutely

**bridge-bot** 15:49
<notnotstorm_p> would love to move toward a world where every performance related EIP is accompanied by the relevant empirical performance data


### 2025-05-27

**bridge-bot** 09:23
<KamilChNethermind> And this is how it look when you start improving :D @ben_a_adams cooking
[attachment: file_37.jpg]

**bridge-bot** 09:23
<KamilChNethermind> And this is how it look when you start analyzing data and improving :D @ben_a_adams cooking
[attachment: file_37.jpg]

**bridge-bot** 09:45
<KamilChNethermind> One PR - a lot of good improvements
[attachment: file_38.jpg]

**bridge-bot** 10:32
<KamilChNethermind> One PR - a lot of good improvements
[attachment: file_38.jpg]

**bridge-bot** 15:23
<gakonst> Honestly Nethermind is an inspiration 🙌

**.fjl** 15:52
What's the PR

**bridge-bot** 17:16
<rjected> is it possible to sync a node locally off of perfnet? I'd like to generate some profiles

**bridge-bot** 17:35
<gakonst> yes pls^

**bridge-bot** 17:43
<vdWijden> Yes, the configs are somewhere in the chat, some zip folder sent by Kamil

**bridge-bot** 17:45
<rjected> guessing this one
https://t.me/c/2653114634/582

**bridge-bot** 18:13
<KamilChNethermind> Away now but in case of issues let me know

**bridge-bot** 18:15
<KamilChNethermind> re: **@gas_limit_testing_bot**
> <.fjl> What's the PR
https://github.com/NethermindEth/nethermind/pull/8699

This is most recent one

**bridge-bot** 18:16
<KamilChNethermind> https://github.com/NethermindEth/nethermind/pull/8687
https://github.com/NethermindEth/nethermind/pull/8691
https://github.com/NethermindEth/nethermind/pull/8692

These were earlier and gave huge boost also but somewhat were not that visible because of lack of previous one

**.fjl** 18:47
I'm kind of curious about this, it says your are JITing EVM instructions somehow?

**bridge-bot** 19:04
<KamilChNethermind> Summoning <@316280621783580673> and @lrozmej

**bridge-bot** 19:29
<omerfirmak> re: **@gas_limit_testing_bot**
> <.fjl> I'm kind of curious about this, it says your are JITing EVM instructions somehow?
I suspect it is JITing of the .net bytecode, not the EVM.

**bridge-bot** 19:45
<lrozmej> re: **@gas_limit_testing_bot**
> <.fjl> I'm kind of curious about this, it says your are JITing EVM instructions somehow?
Nah warmup is for .net JIT to use tiered optimization.

We are trying to emit IL (.net bytecode) from EVM instructions. We have a working prototype but found multiple pitholes in that approach without structure of EOF. Still experimenting with some mitigation strategies, static compilation (and distributing dll's), and few other stuff.  The lack of structure in EVM bytecode is very problematic, because you can emit huge functions but if they are huge no compiler will optimize them.

**.fjl** 20:57
There is also the problem that JIT of EVM is attackable. We used to experiment with this back in the day but then found that any JIT optimizer will have to deal with pathological codes that make it run very slow.

**bridge-bot** 21:43
<ben_a_adams> re: **@gas_limit_testing_bot**
> <.fjl> There is also the problem that JIT of EVM is attackable. We used to experiment with this back in the day but then found that any JIT optimizer will have to deal with pathological codes that make it run very slow.
Yeah this is just running the Evm opcodes in advance to PGO them (Profile-guided optimization); and then pick up the second compilation after they've been re-optimized.

Not doing smart contracts (which is different project we are doing; and made harder by contracts being 28kB of unstructured random jumps; something something EOF something)

**bridge-bot** 21:44
<ben_a_adams> Were 4 PRs in total
[attachment: file_39.jpg]

**.fjl** 22:19
Interesting

**.fjl** 22:19
Thanks for the detailed info!


### 2025-05-28

**bridge-bot** 04:38
<ben_a_adams> But I guess the more important point is the client branches are continuously/automatically monitored, so any perf improvements are feedback quickly via the grafana; also any regressions and roughly when they happened so can look for a merge around that time and look how to mitigate the impact it caused (while still keeping the functionality)

**bridge-bot** 06:58
<lrozmej> I really think the future of Ethereum VM is transpilation to multiple native-like backends. We can achieve that in few ways. We can keep domain specific language - EVM, but we need to make that transpilation easier - and EOF comes here big. Or we can also move to something simpler like Risc-V, but that has other set of problems where you are ignoring domain specific problems and thus making optimizing them hard.

**bridge-bot** 06:58
<lrozmej> That was my end reasoning for EOF.

**bridge-bot** 06:59
<lrozmej> There is other question about custom EVM tooling vs more standard RISC-V tooling, both have pros and cons

**bridge-bot** 07:02
<lrozmej> if keeping EVM I would consider doing 64bit extensions: https://ethereum-magicians.org/t/glamsterdam-headliner-proposal-evm64/24311 (and this probably needs more work)

**bridge-bot** 18:38
<justindrake> TIL Sei 2.0 has a new EL client "Sei Giga" based on evmone that runs at 5 Ggas/sec. Whitepaper here (https://github.com/sei-protocol/sei-chain/blob/main/whitepaper/Sei_Giga.pdf).

**bridge-bot** 18:46
<rjected> re: **@justindrake**
> TIL Sei 2.0 has a new EL client "Sei Giga" based on evmone that runs at 5 Ggas/sec. Whitepaper here.
hmm, I wonder how much of that 5 number is from consensus design vs changes in the EL client

**bridge-bot** 18:48
<shemnon> Also pipelining.  If we can keep the VM fed and handle all the other checks in parallel there's a lot of room for growth in all the clients

**bridge-bot** 20:59
<notnotstorm_p> because we were talking about slot time floor the other day. this is neat. an existence proof of 307ms finality in a globally distributed network https://x.com/_patrickogrady/status/1927768103452127497


### 2025-05-29

**bridge-bot** 07:25
<chfast> re: **@lrozmej**
> I really think the future of Ethereum VM is transpilation to multiple native-like backends. We can achieve that in few ways. We can keep domain specific language - EVM, but we need to make that transpilation easier - and EOF comes here big. Or we can also move to something simpler like Risc-V, but that has other set of problems where you are ignoring domain specific problems and thus making optimizing them hard.
RISC-V is JIT-attackable for the same reasons EVM is: no verification and dynamic jumps.

**bridge-bot** 07:31
<chfast> re: **@MarekM25**
> Now, very important goal will be to standardize the format for benchmarks
EEST works great for this. I encourage everyone to try it first, e.g. try to run these worst-case workloads: https://github.com/ethereum/execution-spec-tests/releases/tag/zkevm%40v0.1.0

The testing team (STEEL) is also very responsive to feedback.

**bridge-bot** 07:40
<KamilChNethermind> We are improving our infrastructure and tests preparation (for example we want to add proper warmup as languages like c# and Java need to have few runs over methods to show real performance and this warmup is on place on any running node) and will work on including these

**bridge-bot** 07:44
<lrozmej> re: **@chfast**
> RISC-V is JIT-attackable for the same reasons EVM is: no verification and dynamic jumps.
That is why I would go EOF and try to phase out legacy

But can you link to explanation of the attack?

**bridge-bot** 07:52
<chfast> re: **@lrozmej**
> That is why I would go EOF and try to phase out legacy

But can you link to explanation of the attack?
I don't know any good writeup about it. For JIT you have to reconstruct some form of control-flow graph. It should be higher level than EVM and RISC-V is. So you can make a input program for which this CFG analysis explodes and/or the final jitted code perform worse than the interpreter.

**bridge-bot** 17:56
<KamilChNethermind> Seeking for opinions from people out there especially from EL devs.

Worst-case (opcodes) stress testing seems like super valuable thing but we are having some doubts about results especially comparing various languages used (rust and go vs java and c#). Java and C# seems like require some prewarming of methods to show "Real" data.

Worst-case scenario of course is - no warmup and sudden attack with some very specific opcodes but this affects only new nodes - and actually I'm not even sure if it affects them because user needs still to sync and process quite a big chunk of data so EVM methods should be "warm" before actually node starts following the chain.

Working now on prewarming and have first version of that which proves for sure that neth and besu are doing better - question is if we should run both types so "warm" and "cold" or maybe even spending resources on testing "cold" path doesn't make sense.

**bridge-bot** 17:58
<shemnon> Pre warming is often a proxy for running your node for 2-5 minutes. While cold start should be a consideration most of the network is not in a cold start state.

**bridge-bot** 17:58
<shemnon> By the time a node is back in sync from a restart the jit compilation has done 95% of the needed work.

**bridge-bot** 17:59
<shemnon> Sustained tps and gps are the gold standard here, as there are many moving pieces outside of the EVM that impact the node more,.such as data caching.

**bridge-bot** 17:59
<KamilChNethermind> So to be really affected by that and consider it even "wors-case" sopmething ecven worse should happen before :D

**bridge-bot** 18:00
<KamilChNethermind> To have for example 66% of nodes down and started at the same time

**bridge-bot** 18:00
<shemnon> Something that could kill multiple clients, yes.

**bridge-bot** 18:01
<KamilChNethermind> Yeah but I mean - other issues needs to be on place (maybe not even related to EVM itself) which will make those nodes down - only then we can consider we have most of the network in cold state and the window is pretty short

**bridge-bot** 18:01
<rjected> or crash loop bug, for ex an OOM which would cause frequent restarts

**bridge-bot** 18:01
<KamilChNethermind> And seems like (but not yet fully confirmed) it affects only besu and nethermind with jit compilation

**bridge-bot** 18:01
<KamilChNethermind> reth for sure with prewarming keeps similar performance

**bridge-bot** 18:02
<KamilChNethermind> While for nethermind for example I can see even 100% better results

**bridge-bot** 18:03
<shemnon> Disc cache loading impacts everyone.  With that every client will see a performance curve from cold start.  Just a question of how much.

**bridge-bot** 18:05
<KamilChNethermind> Above tests are on empty state as it should not affect that much those specific scenarios - so probably not by a lot and also is a matter of minutes to be on full throttle, right? And real node after few minutes downtime will reproces already quite a big chunk of data so once will be on a tip will already be quite warm

**bridge-bot** 18:07
<ben_a_adams> re: **@shemnon**
> Pre warming is often a proxy for running your node for 2-5 minutes. While cold start should be a consideration most of the network is not in a cold start state.
how much warming (method iterations) does Java need these days? Is quite high?

**bridge-bot** 18:08
<KamilChNethermind> Is there any way to actually verify what is cold and what is warm? :D It is above my knowledge of that, trying to set proper warmuping but executing tests 10times for one measured one seems like overkill (at least in terms of time of execution which is now 30 minutes and will be 6hours per run)

**bridge-bot** 18:09
<shemnon> It's adaptive complication.  Their first tier is fairly good.  It will adapt to long observed patterns (such as a field always being null) with a kick out to interpreted if the invariant fails.

**bridge-bot** 18:10
<shemnon> @kamil for a 30 minute test just discard the first minute to ten.  For a six hour test the same.  The average over six hours will be close enough.

**bridge-bot** 18:10
<shemnon> Probably closer to one minute than ten.

**bridge-bot** 18:10
<shemnon> Especially with empty state.

**bridge-bot** 18:11
<rjected> In reth we're experimenting with using PGO on some workload before building the binaries that we distribute, are there similar things in other langs?

**bridge-bot** 18:12
<ben_a_adams> re: **@rjected**
> In reth we're experimenting with using PGO on some workload before building the binaries that we distribute, are there similar things in other langs?
.NET and Java do live PGO on the running code; which is why the need for warm up

**bridge-bot** 18:12
<shemnon> For Java there is CRaC (just for cold starts), haven't used it but other Twitter Java people rave about it https://openjdk.org/projects/crac/

**bridge-bot** 18:12
<rjected> Right, wondering more if you could do this ahead of time

**bridge-bot** 18:13
<rjected> to speed up this warm up or remove the "penalty" of being cold

**bridge-bot** 18:13
<shemnon> A little of both.  Mostly cold start.

**bridge-bot** 18:14
<ben_a_adams> Can do ready to run for another 10mins of compilation time to improve cold starts; but it still does runtime PGO to adapt to the specific CPU its running on and turn variables into constants and branch elimination based on things that become constants

**bridge-bot** 18:18
<ben_a_adams> Would make sense for rust (and golang?) though since you don't get to recompile at runtime

**bridge-bot** 18:33
<ben_a_adams> re: **@shemnon**
> It's adaptive complication.  Their first tier is fairly good.  It will adapt to long observed patterns (such as a field always being null) with a kick out to interpreted if the invariant fails.
Can we pass jvm flags to besu? Like

`-Xcomp -XX:-TieredCompilation`

**bridge-bot** 18:40
<ben_a_adams> Maybe JAVA_OPTS

**bridge-bot** 18:52
<ben_a_adams> Or send a ton of blocks; which would get to the more real world state :)


### 2025-06-02

**bridge-bot** 05:16
<amezianehamlat> re: **@KamilChNethermind**
> Seeking for opinions from people out there especially from EL devs.

Worst-case (opcodes) stress testing seems like super valuable thing but we are having some doubts about results especially comparing various languages used (rust and go vs java and c#). Java and C# seems like require some prewarming of methods to show "Real" data.

Worst-case scenario of course is - no warmup and sudden attack with some very specific opcodes but this affects only new nodes - and actually I'm not even sure if it affects them because user needs still to sync and process quite a big chunk of data so EVM methods should be "warm" before actually node starts following the chain.

Working now on prewarming and have first version of that which proves for sure that neth and besu are doing better - question is if we should run both types so "warm" and "cold" or maybe even spending resources on testing "cold" path doesn't make sense.
Maybe it makes sense to have both, knowing that a cold case attack is pretty rare but still possible, as the attacker would need to trigger a restart with OOM error for example than send the load to trigger the cold case attack. For besu, warmup can have a big impact on performance. This is something we noticed with Nethermind gas benchmarks and arewefastyet. These benchmarks use some warmup techniques but they are not sufficient for some of the benchmarked opcodes and precompiles. They’re still very useful though 👍️️️

**bridge-bot** 05:17
<amezianehamlat> Tier 3 (C1 with full profiling) starts at around 2 000 method invocations.
Tier 4 (C2 “server” compilation) then happens at about 15 000 invocations.
[attachment: tg_image_1838170058.png]

**bridge-bot** 05:19
<amezianehamlat> -Xcomp -XX:-TieredCompilation will force the JVM to compile each single method on its first execution directly to fully optimized C2 code, without using profiles. The first impact will be startup time, but the compiled code will be different from the one that would be generated if the JVM has to go through different tiers (levels of compilations), so I don’t think it will reflect besu real performances. I tried it to be sure and the difference is clear.
[attachment: file_41.jpg]

**bridge-bot** 05:20
<amezianehamlat> There is JEP 515: Ahead-of-Time Method Profiling (JDK 25): https://openjdk.org/jeps/515  from project Leyden https://openjdk.org/projects/leyden/ that can help in future, when java 25 will be available in septembre 2025 : https://openjdk.org/projects/jdk/25/. There should be an EA release before that I can test. The idea is to reduce time to peak performance by generating a profile with the first iteration, then use the generated profile in the second iteration, which speeds up JIT compilation and optimizations.  
If there is a way to use opcode/precompile benchmarks directly on devnets, that would resolve the warmup issues. The issue we see with Nethermind benchmarks is the restart of the pods for each run, which can be mitigated by a long running devnet.

**bridge-bot** 06:21
<KamilChNethermind> re: **@amezianehamlat**
> Maybe it makes sense to have both, knowing that a cold case attack is pretty rare but still possible, as the attacker would need to trigger a restart with OOM error for example than send the load to trigger the cold case attack. For besu, warmup can have a big impact on performance. This is something we noticed with Nethermind gas benchmarks and arewefastyet. These benchmarks use some warmup techniques but they are not sufficient for some of the benchmarked opcodes and precompiles. They’re still very useful though 👍️️️
Have a draft PR which improves warming a lot now so should be much better

**bridge-bot** 07:16
<amezianehamlat> Another interesting case we noticed recently when analyzing opcodes that push on top of the stack like Address, coinbase, basefee, ..etc, is the way the stack is sized. In besu, @shemnon did an optimization to use a flexible stack that resizes dynamically. This works pretty well for a real use case like mainnet and improves call opcodes performance, but has an impact on Nethermind benchmarks results, like address benchmark that pushes 1000 times address on top of the stack. We ran the benchmarks with a fixed stack, and we noticed an improvement of ~30% on 50th percentile and up to 50% for maximum throughput, for opcodes like address or basefee. I believe Nethermind uses a fixed stack and geth has a dynamic sizing as current besu.

**bridge-bot** 11:27
<shemnon> Are we optimizing for realistic cases or worse cases?  IMHO a typical test should be (ADDRESS POP) until gas is exhausted as stack limits are rarely reached in normal operation (mostly because of stack too deep issues in solidity).  Worst case scenario need to be considered, however.

**bridge-bot** 11:28
<ben_a_adams> re: **@shemnon**
> Are we optimizing for realistic cases or worse cases?  IMHO a typical test should be (ADDRESS POP) until gas is exhausted as stack limits are rarely reached in normal operation (mostly because of stack too deep issues in solidity).  Worst case scenario need to be considered, however.
Gas limit is set by worst case? So depends how bad it is :)

**bridge-bot** 12:21
<amezianehamlat> re: **@shemnon**
> Are we optimizing for realistic cases or worse cases?  IMHO a typical teat should be (ADDRESS POP) until gas is exhausted as stack limits are rarely reached in normal operation (mostly because of stack too deep issues in solidity).  Worst case scenario need to be considered, however.
Worst cases can be different depending on the clients. For example, the address benchmark example is a worst case scenario for Besu (and maybe Geth) but not for Nethermind. Maybe realistic and non realistic cases is another interesting wording.

**bridge-bot** 12:23
<shemnon> I think we should phrase it as "typical" instead of realistic, because realistically trolls will push all corners of the performance envelope because they can.

**bridge-bot** 16:16
<notnotstorm_p> re: **@amezianehamlat**
> Worst cases can be different depending on the clients. For example, the address benchmark example is a worst case scenario for Besu (and maybe Geth) but not for Nethermind. Maybe realistic and non realistic cases is another interesting wording.
it would be interesting to know the worst case for each client in a very precise way

gas limit will be set by some fuzzy function of these worst cases

and having precise data will help each client team optimize their worst cases over time

**bridge-bot** 16:22
<KamilChNethermind> You mean like this?
[attachment: file_42.jpg]

**bridge-bot** 16:23
<KamilChNethermind> Most important is to find the worst, fix it, then find another, fix it and so on and so on

**bridge-bot** 16:23
<notnotstorm_p> re: **@KamilChNethermind**
> You mean like this?
yes exactly. but nethermind isnt on there 😉

**bridge-bot** 16:23
<notnotstorm_p> re: **@KamilChNethermind**
> Most important is to find the worst, fix it, then find another, fix it and so on and so on
yea 1000%

**bridge-bot** 16:23
<KamilChNethermind> Fixing tests so probably will appear :) 

But we are as slow as the slowest one - so of course we have charts per client

**bridge-bot** 16:24
<KamilChNethermind> But as long as someone is behind - we should urge to fix this rather than focusing on further problems

**bridge-bot** 16:25
<KamilChNethermind> Nethermind for example but we have precompiles cache - and scenarios are still cachable (@marcin_d_s already have idea for that and should land here soon)
[attachment: file_43.jpg]

**bridge-bot** 16:38
<notnotstorm_p> re: **@KamilChNethermind**
> Nethermind for example but we have precompiles cache - and scenarios are still cachable (@marcin_d_s already have idea for that and should land here soon)
this precision is awesome

when you get a chance do you think you could post this chart for each of the 5 clients?

**bridge-bot** 17:51
<KamilChNethermind> re: **@notnotstorm_p**
> this precision is awesome

when you get a chance do you think you could post this chart for each of the 5 clients?
All of them are on grafana - tests executed 24/7 pulling images from development branches of each EL:

http://172.233.96.208:8084/d/fel9iensrsdtsa/gas-limit-monitoring?orgId=1&from=now-2d&to=now&timezone=browser&var-ClientName=$_all&var-TestTitle=$_all

**bridge-bot** 19:29
<notnotstorm_p> awesome

here they all are together for reference
[attachment: file_44.jpg]


### 2025-06-03

**bridge-bot** 10:32
<KamilChNethermind> @notnotstorm_p @FunnyGiulio @amezianehamlat @vdWijden <@316280621783580673> 

For interop I'd need you to create a branch to which you will be pushing any experimental performance fixes for scenarios found during the performance testing.
Having that we can build docker images on commit to this branch and use the in all our environments to give you a fastest possible feedback loop if fixes are actually improving something and do not cause any regressions elsewhere.

If you can do that asap would be amazing so we can set it up with docker builds fast for both perfnet and op-codes benchmarks.

**bridge-bot** 10:43
<shekhirin> re: **@shekhirin**
> can you run Reth with --engine.precompile-cache argument?
to confirm, are you currently running Reth with `--engine.precompile-cache` flag?

**bridge-bot** 10:49
<KamilChNethermind> re: **@shekhirin**
> to confirm, are you currently running Reth with --engine.precompile-cache flag?
Let me verify

**bridge-bot** 10:53
<vdWijden> @KamilChNethermind https://github.com/ethereum/go-ethereum/tree/performance

**bridge-bot** 10:57
<KamilChNethermind> perfnet2 is not - will adjust that and reconfigure (but is mostly empty for now)
op-codes tests are also without this flag - shall I add it?

**bridge-bot** 10:58
<shekhirin> we will create a branch that will have this flag enabled by default

**bridge-bot** 11:02
<shekhirin> https://github.com/paradigmxyz/reth/tree/performance

**bridge-bot** 11:51
<amezianehamlat> re: **@KamilChNethermind**
> @notnotstorm_p @FunnyGiulio @amezianehamlat @vdWijden <@316280621783580673> 

For interop I'd need you to create a branch to which you will be pushing any experimental performance fixes for scenarios found during the performance testing.
Having that we can build docker images on commit to this branch and use the in all our environments to give you a fastest possible feedback loop if fixes are actually improving something and do not cause any regressions elsewhere.

If you can do that asap would be amazing so we can set it up with docker builds fast for both perfnet and op-codes benchmarks.
https://github.com/hyperledger/besu/tree/performance 🙏

**bridge-bot** 12:09
<ben_a_adams> re: **@KamilChNethermind**
> @notnotstorm_p @FunnyGiulio @amezianehamlat @vdWijden <@316280621783580673> 

For interop I'd need you to create a branch to which you will be pushing any experimental performance fixes for scenarios found during the performance testing.
Having that we can build docker images on commit to this branch and use the in all our environments to give you a fastest possible feedback loop if fixes are actually improving something and do not cause any regressions elsewhere.

If you can do that asap would be amazing so we can set it up with docker builds fast for both perfnet and op-codes benchmarks.
https://github.com/NethermindEth/nethermind/tree/performance

**bridge-bot** 13:47
<FunnyGiulio> https://github.com/erigontech/erigon/tree/performance

**bridge-bot** 22:29
<ben_a_adams> https://x.com/CoinbasePltfrm/status/1927423509820481593


### 2025-06-04

**bridge-bot** 15:47
<KamilChNethermind> re: **@FunnyGiulio**
> https://github.com/erigontech/erigon/tree/performance
[EROR] [06-04|15:44:52.223] catch panic                              err="downgrade from main (or release/3.1+) erigon branch to release/3.0 is not maintainable. If you want to do it anyway, do full resync for it. Otherwise use main branch" stack="[main.go:46 panic.go:791 type.go:46 files.go:169 files.go:107 files.go:364 files.go:89 files.go:320 snapshots.go:1012 snapshots.go:1154 snapshots.go:1166 snapshots.go:1148 backend.go:1596 backend.go:400 node.go:145 main.go:98 make_app.go:71 command.go:276 app.go:333 app.go:307 main.go:51 proc.go:272 asm_amd64.s:1700]"

getting this kind of error - perfnet2 is based on shadowfork

**bridge-bot** 15:54
<KamilChNethermind> re: **@KamilChNethermind**
> [EROR] [06-04|15:44:52.223] catch panic                              err="downgrade from main (or release/3.1+) erigon branch to release/3.0 is not maintainable. If you want to do it anyway, do full resync for it. Otherwise use main branch" stack="[main.go:46 panic.go:791 type.go:46 files.go:169 files.go:107 files.go:364 files.go:89 files.go:320 snapshots.go:1012 snapshots.go:1154 snapshots.go:1166 snapshots.go:1148 backend.go:1596 backend.go:400 node.go:145 main.go:98 make_app.go:71 command.go:276 app.go:333 app.go:307 main.go:51 proc.go:272 asm_amd64.s:1700]"

getting this kind of error - perfnet2 is based on shadowfork
Nevermind - was small misunderstanding with version used.

Now this is the actual issue we get:
```
[INFO] [06-04|15:53:38.859] [EngineBlockDownloader] Waiting for headers download to finish 
[WARN] [06-04|15:53:38.864] [downloader] Timeout                     requestId=0 peerID=00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000```

**bridge-bot** 15:56
<FunnyGiulio> re: **@KamilChNethermind**
> [EROR] [06-04|15:44:52.223] catch panic                              err="downgrade from main (or release/3.1+) erigon branch to release/3.0 is not maintainable. If you want to do it anyway, do full resync for it. Otherwise use main branch" stack="[main.go:46 panic.go:791 type.go:46 files.go:169 files.go:107 files.go:364 files.go:89 files.go:320 snapshots.go:1012 snapshots.go:1154 snapshots.go:1166 snapshots.go:1148 backend.go:1596 backend.go:400 node.go:145 main.go:98 make_app.go:71 command.go:276 app.go:333 app.go:307 main.go:51 proc.go:272 asm_amd64.s:1700]"

getting this kind of error - perfnet2 is based on shadowfork
uh i did not know you were going to run it right now 😅️️

**bridge-bot** 15:57
<FunnyGiulio> gimme a sec

**bridge-bot** 15:57
<KamilChNethermind> re: **@FunnyGiulio**
> uh i did not know you were going to run it right now 😅️️
Yeah want to have network ready and already loaded with txs so we can kick off work well on monday :)

**bridge-bot** 15:58
<FunnyGiulio> i think it just have no peers. wait it out

**bridge-bot** 17:09
<KamilChNethermind> OK so seems like it have peers now, it tries to do something but still timeouts
[attachment: file_45.jpg]

**bridge-bot** 17:12
<parithoshj> re: **@KamilChNethermind**
> OK so seems like it have peers now, it tries to do something but still timeouts
yeah it sometimes downloads some headers but it usually fails and times out

**bridge-bot** 17:39
<FunnyGiulio> re: **@KamilChNethermind**
> OK so seems like it have peers now, it tries to do something but still timeouts
<@976542403269910539> help him in dms. This is main branch however, we will need to get this over it eventually

**bridge-bot** 18:17
<mlnfltv> re: **@FunnyGiulio**
> <@976542403269910539> help him in dms. This is main branch however, we will need to get this over it eventually
I can help with this tomorrow

**bridge-bot** 18:28
<shekhirin> we just bumped Reth to 60M https://github.com/paradigmxyz/reth/releases/tag/v1.4.8

**bridge-bot** 19:06
<terencechain> we should probably gauge interest from consensus layer client teams for 60M default since 98% of blocks already go through mev-boost anyway

**bridge-bot** 20:54
<parithoshj> re: **@terencechain**
> we should probably gauge interest from consensus layer client teams for 60M default since 98% of blocks already go through mev-boost anyway
We wanted to spend some time over the next week going through some worst case scenarios for 60M and then publicly signal after the interop event, maybe cl teams can wait for that?

**sky.cactus** 21:26
Color me surprised, the group that is  just "stress testing the system, not making any decisions" ended up being the group that made a decision to raise the gas limit without engaging any of the arguments against it (state growth, home users).  😖  https://discord.com/channels/595666850260713488/1364000461568610415/1365769057407733853

**bridge-bot** 21:26
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: Color me surprised, the group that is  just "stress testing the system, not making any decisions" ended up being the group that made a decision to raise the gas limit without engaging any of the arguments against it (state growth).  😖  https://discord.com/channels/595666850260713488/1364000461568610415/1365769057407733853
I think increase of the gas limit is first and foremost up to clients

**bridge-bot** 21:27
<FunnyGiulio> It is our opinion

**sky.cactus** 21:28
If you are just stating that Ethereum  is a tecmnocracy and what users of the blockchain want or need doesn't matter, then I guess I can't argue with that really.

**bridge-bot** 21:28
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <sky.cactus> If you are just stating that Ethereum  is a tecmnocracy and what users of the blockchain want or need doesn't matter, then I guess I can't argue with that really.
Defaults are just opinions of the client devs

**bridge-bot** 21:28
<vdWijden> re: **@FunnyGiulio**
> It is our opinion
It's not mine. We have not had a thorough discussion about whether it is safe to raise the gas limit yet. The (imo very limited) test cases from Nethermind clearly show that there are a lot of cases where 60m is unsafe for most clients right now in attack scenarios

**ben_a_adams** 21:29
Validators control the gaslimit; move from 30M -> 36M was done without the defaults moving it

**bridge-bot** 21:29
<FunnyGiulio> re: **@vdWijden**
> It's not mine. We have not had a thorough discussion about whether it is safe to raise the gas limit yet. The (imo very limited) test cases from Nethermind clearly show that there are a lot of cases where 60m is unsafe for most clients right now in attack scenarios
Yeah sure, all I was saying is that each client has independent opinions and that constitutes what the default is.

**sky.cactus** 21:29
ACD Testing Call Notes:
>>> Gas Limit Increase to 60M Accepted:
Client teams aligned on raising the gas limit to 60 million. Any increase beyond 60M should be gradual.

**ben_a_adams** 21:30
On Hoodi testnet

**bridge-bot** 21:30
<vdWijden> The one time I join the ACD late :D

**sky.cactus** 21:30
That has resulted in validator increasing their setting.  I don't think anyone knows that is "on hoodi".

**sky.cactus** 21:31
Perhaps just a mistake it call notes, but validator are increasing to 60M on mainnet because of it.

**ben_a_adams** 21:31
Doesn't look like its particularly changed since monday? https://gaslimit.pics/

**bridge-bot** 21:32
<justindrake> re: **@vdWijden**
> It's not mine. We have not had a thorough discussion about whether it is safe to raise the gas limit yet. The (imo very limited) test cases from Nethermind clearly show that there are a lot of cases where 60m is unsafe for most clients right now in attack scenarios
This is news to me! Can you expand? 😅

**sky.cactus** 21:34
Is the distribution really that clean, with only 3 numbers set by people?

**bridge-bot** 21:34
<FunnyGiulio> re: **@notnotstorm_p**
> awesome

here they all are together for reference
If you are reffering to this, the worst it can happen is that a block does not get a lot of attestations

**bridge-bot** 21:34
<FunnyGiulio> But you would still attest the previous head root and the source and the target which is not horrible (not saying it should not be fixed but calling it a deal breaker is a bit extreme)

**bridge-bot** 21:36
<FunnyGiulio> There is also the consideration that mev builder are not incentivized to publish these blocks because they might get reorged anyway

**bridge-bot** 21:36
<rkrasiuk> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: Is the distribution really that clean, with only 3 numbers set by people?
gaslimit pics website depicts ranges

**sky.cactus** 21:39
Orange is 36M < x < 60M?

**sky.cactus** 21:40
It does appear you are correct that statement is Hoodi only, not mainnet.  That aat least gives me something to point people at on Twitter who are talking about turning up the gas limit on Twitter (like Coinbase).

**bridge-bot** 21:40
<nero_eth> re: **@gas_limit_testing_bot**
> <sky.cactus> [reply]: Orange is 36M < x < 60M?
Right yeah, but most of the orange part are signaling 36m. Right now, there aren't many already signaling 60m.

**ben_a_adams** 21:41
Coinbase started a week ago; definitely nothing to do with the ACDT call on Monday https://x.com/CoinbasePltfrm/status/1927423509820481593

**sky.cactus** 21:42
Has anyone reached out to them and politely told them that we have not fully tested whether the network can handle 60M, and there are hints that at least some clients can't.

**ben_a_adams** 21:49
Is a different scenario than pre-Pectra (were was really unsafe)

Post-pectra there are some blocks that will take longer to run and may cause poor attestations for some client+hardware combinations. Depends also on how much safety margin you consider.

If you are taking a 4sec attestation slot at face value, then it shouldn't cause an issue (but we normally want run much faster than that)

**bridge-bot** 21:49
<KamilChNethermind> So to be more precise here - we are planning to have very intensive sessions around only gas limit, security concerns, found issues and we also want to measure simply everything we can on dedicated network (perfnet2). 

In parallel we have research around worst-cases which can happen and what is the worst block which can be produced and how long it will take to process such one and will be working together to make sure we bump worst ones above some threshold (which now is very theoretical 2 second of block processing time on EL side but we need still to get the good number here based on testing as it may be up to 4 and still could be fine).

Also another workstream we have together with @CPerezz and Stateless team is to bloat the state heavily (from current around 200GB to at least 500GB) and test all the things here (syncing, block processing, re-execute worst cases here). Also should happen very soon at least in some first form.

We want to cover everything - preliminary checks shows that we are fine in 99% of current cases (but we should work on more) with some very edge scenarios where we need to spend more time and check them in more realistic world not in "lab" (it may be that it will be economically impossible and will just be felt by everyone as a small hiccup rather than complete disaster and that's why we still verify it).

**ben_a_adams** 21:52
Fusaka devnet-0 is running with fixes (repricing) for that particular scenario though

**bridge-bot** 21:53
<KamilChNethermind> TL;DR: don't rush too much - make decisions based on results.

**sky.cactus** 21:54
I apologize for jumping the gun with my comments above.  I saw the ACDT notes saying clients agreed to 60M, and together with the sentiment I have been seeing on Twitter and forums, I incorrectly assumed those call notes referred to mainnet.  I still remain concerned that no one seems to be thinking about state grown and bandwidth for end-user operated nodes, but I understand people don't want to discuss that it this room so I'll respect that.

**bridge-bot** 21:55
<KamilChNethermind> re: **@gas_limit_testing_bot**
> <sky.cactus> I apologize for jumping the gun with my comments above.  I saw the ACDT notes saying clients agreed to 60M, and together with the sentiment I have been seeing on Twitter and forums, I incorrectly assumed those call notes referred to mainnet.  I still remain concerned that no one seems to be thinking about state grown and bandwidth for end-user operated nodes, but I understand people don't want to discuss that it this room so I'll respect that.
Is state growth really a concern? You are more concern from a disk usage point of view of performance against bigger state point of view?

**ben_a_adams** 21:55
Might want to come to ACDE tomorrow to discuss (Gaslimit is an item) https://github.com/ethereum/pm/issues/1565

**sky.cactus** 22:04
Hap'y to discuss somewhere else.  People have asked in the past not to talk about that in here.  If you are on discord we could do <#739145593762611250> or <#1356669274885718259>.

**sky.cactus** 22:05
Looking at the agenda is how I ended up on the ACDT meeting notes, as I was trying to gauge what gas limit discussion would be about.  Clicking that link said clients agree to 60M at the top, which is what raised my hackles.

**bridge-bot** 22:06
<FunnyGiulio> state-expiry is kind of impossible in Ethereum

**bridge-bot** 22:06
<FunnyGiulio> but won't elaborate because it is complex as a topic and offtopic for this channel

**ben_a_adams** 22:11
These ones?
[attachment: image.png]

**ben_a_adams** 22:13
Devs can't raise mainnet gaslimit 🙂

**sky.cactus** 22:15
<@316280621783580673> are you sure that the reference was only to Hoodi?
> The next topic I had was the gas limit. So we've had gas limit at 60 million on both sepulia as well as Hoodie for about a week. 2 weeks now. [...]
> Over the next couple of days we should slowly start signaling a gas limit, increase officially as well. But we can do that, Async.
If the gas limit on Hoodi was already 60M for 2 weeks, what does it mean to "signal a gas limit officially"?

**ben_a_adams** 22:16
There was in theory a period where devs raising was possible by raising the client defaults; but that power was lost by the client teams taking too long to change the defaults and validators manually making the move to 36M (as most client team defaults were changed after mainnet increased)

**ben_a_adams** 22:18
Come to ACDE tomorrow, discuss there. Gaslimit is first item on adgenda

**sky.cactus** 22:18
I'm reading the ACDT transcript in an attempt to prep for that and understand if I should attend, but I'm confused by what you are saying vs what Paritosh said in the ACDT call.

**sky.cactus** 22:19
The transcript really makes it sound like Paritosh was suggesting clients all signal that 60M is safe for mainnet.

**sky.cactus** 22:22
Same with everyone's comments, it all sounds like people were talking about mainnet, not Hoodi.  Perhaps there was some context that doesn't come through in the transcripts?

**ben_a_adams** 22:24
Was some discussion on whether anyone had any issues with 60M or had seen any problems on the testnets and don't think anyone did or had (of ACDT attendees); and one does kinda imply the other. 

However, again, its on agenda for ACDE; which would be the right place to voice your concerns

**sky.cactus** 22:27
I'm pretty confident this conversation was not about Hoodi.  It was about mainnet, and it doesn't appear anyone on the call said anything to discourage broadcasting to the public that validator should bump their gas limit settings to 60M.  So it sounds like my original concerns are in fact warranted.  😖

**ben_a_adams** 22:29
So come to ACDE 😄

**ben_a_adams** 22:29
Or at least post on the ACDE issue if you can't make it and get your concerns on the record https://github.com/ethereum/pm/issues/1565

**ben_a_adams** 22:30
As it is an agenda item

**sky.cactus** 22:31
If I can make the call tomorrow I will, but the ACDT call already suggested to to core devs to signal to the public to raise gas limit to 60M, without any discussion of the negative effects that will have on end user operated nodes.  This is exactly the concern I tried to raise previously, and tried to raise in ACD call previously.  Everyone is just looking at whether we can maintain finality and ignoring the other risks to Ethereum that gas limit increases bring.

**ben_a_adams** 22:31
Chat is too ephemeral; no one summarises it

**sky.cactus** 22:32
I have also raised the concern in forums, and on ACD.  The only person who has reliably engaged is Dankrad who thinks that we should not care about end users being able to run a node.

**sky.cactus** 22:32
At least he makes his position very explicit and clear, everyone else just seems to avoid discussing it.

**ben_a_adams** 22:38
Is also "State Bloat" research going on as a parallel to gaslimit research to test what happens when state gets big so we can get some empirical data this

**ben_a_adams** 22:47
Samsung 9100 PRO can do 1.8M random IOPS (parallel at queue depth 256) and costs $400 at 4TB

When will state bloat be an issue; what will the hardware landscape and pricing look like at that time etc.

How much load will Block Level Access lists relieve on individual validators etc
[attachment: s5VRBWvNLXBgwRvmJqC2dU.png]

**ben_a_adams** 22:52
Mainnet is about 256GB of state; increasing gaslimit to 60M won't get huge for a considerable time

**sky.cactus** 22:52
https://discord.com/channels/595666850260713488/1356669274885718259/1379953057416351815


### 2025-06-05

**bridge-bot** 14:58
<rjected> re: **@KamilChNethermind**
> All of them are on grafana - tests executed 24/7 pulling images from development branches of each EL:

http://172.233.96.208:8084/d/fel9iensrsdtsa/gas-limit-monitoring?orgId=1&from=now-2d&to=now&timezone=browser&var-ClientName=$all&var-TestTitle=$all
Just me or does this grafana link not work any more?

**bridge-bot** 14:59
<KamilChNethermind> re: **@rjected**
> Just me or does this grafana link not work any more?
Sory for that, we needed to make some changes and now should access via DNS
http://perfnet.core.nethermind.dev:8084/d/fel9iensrsdtsa/gas-limit-monitoring?orgId=1&from=now-1h&to=now&timezone=browser&var-posgreSQL=monitoring_ds_1&var-ClientName=nethermind&var-TestTitle=$__all

**bridge-bot** 14:59
<rjected> awesome ty

**bridge-bot** 15:00
<KamilChNethermind> Same board also exported to EF Devops observability platform

**bridge-bot** 15:03
<parithoshj> Dashboards will show up here over the next days: https://grafana.observability.ethpandaops.io/dashboards/f/cenuglw1iqtxca/?orgId=1

You'll get comprehensive docs for everything by monday

**bridge-bot** 15:03
<parithoshj> Ask: Decide what dashboards are important for your client and DM or share it with Kamil/Me over the next days so we can set it up.

**bridge-bot** 15:09
<rjected> also, are there updated links for dora etc?

**bridge-bot** 15:11
<KamilChNethermind> Will be working with Pari to wrap it up for everything in single doc.

Perfnet for next week is already there and we are making tweaks to it: https://perf-devnet-1.ethpandaops.io/

**bridge-bot** 15:24
<terencechain> Getting 404 on the network spec

**bridge-bot** 15:25
<parithoshj> re: **@terencechain**
> Getting 404 on the network spec
ah the spec is just mainnet :P
its a mainnet shadowfork, running mainnet pectra

**bridge-bot** 15:25
<parithoshj> i can create a page and doc it

**bridge-bot** 16:02
<terencechain> re: **@parithoshj**
> ah the spec is just mainnet :P
its a mainnet shadowfork, running mainnet pectra
thanks, from the CL's perspective, anything i should keep an eye out? 
There's no shorter slot time nor higher blob limit here right?

**bridge-bot** 16:02
<terencechain> Ah it's mainnet. Thanks

**bridge-bot** 16:03
<parithoshj> nah its almost identical to mainnet configs, we only overwrote these values:
https://github.com/ethpandaops/perf-devnets/blob/master/ansible/inventories/devnet-1/group_vars/all/all.yaml#L66

```
export VALIDATOR_BALANCE=3200000000000000000    export MIN_VALIDATOR_WITHDRAWABILITY_DELAY=2
    export SHARD_COMMITTEE_PERIOD=256    export CHURN_LIMIT_QUOTIENT=128```


### 2025-06-06

**bridge-bot** 09:40
<parithoshj> re: **@parithoshj**
> Ask: Decide what dashboards are important for your client and DM or share it with Kamil/Me over the next days so we can set it up.
We've only gotten it for Nethermind and Reth so far, could other EL teams please send links to dashboards they would like to have in prep for next week?

**bridge-bot** 10:00
<vdWijden> You could add the exisiting geth single from the execution clients category ofr us

**bridge-bot** 13:01
<mlnfltv> I'm having some trouble joining perfnet2 with my Erigon node. What seems to be happening on my end is that I'm failing to connect to all 5 EL bootnodes due to handshake errors due to "too many peers" on the bootnode side. That then leads to issues with backward downloading blocks off of the shadow fork. Is anyone else seeing something similar? My theory so far is that because we use "networkid":1 the current 5 bootnodes get filled up with mainnet peers and reject new connections from new joiners of perfnet2.

**bridge-bot** 13:16
<parithoshj> re: **@mlnfltv**
> I'm having some trouble joining perfnet2 with my Erigon node. What seems to be happening on my end is that I'm failing to connect to all 5 EL bootnodes due to handshake errors due to "too many peers" on the bootnode side. That then leads to issues with backward downloading blocks off of the shadow fork. Is anyone else seeing something similar? My theory so far is that because we use "networkid":1 the current 5 bootnodes get filled up with mainnet peers and reject new connections from new joiners of perfnet2.
Hmm i can up the peercount and see if it helps!

**bridge-bot** 13:16
<KamilChNethermind> re: **@parithoshj**
> Hmm i can up the peercount and see if it helps!
Bumped just now

**bridge-bot** 16:23
<mlnfltv> re: **@parithoshj**
> Hmm i can up the peercount and see if it helps!
That helped - luckily 1 out of the 5 bootnodes accepted my handshake. However, this is still a problem because the nodes are all filled up again. You can see it here https://dora.perf-devnet-1.ethpandaops.io/clients/execution - thanks to @cbermudez97 for sending this over

**bridge-bot** 18:24
<KamilChNethermind> You can push changes to performance branch so can be automatically propagated to perfnet

**bridge-bot** 18:24
<KamilChNethermind> And we will workout peers over weekend

**bridge-bot** 20:33
<rjected> For perfnet-1, is there a way I can see at which block specific benchmarks are run? I have a node locally and am trying to get profiles for specific benchmarks where we perform poorly

**bridge-bot** 20:48
<KamilChNethermind> The initial ones was a bit chaotic with that and we plan to improve it with load orchestrator

**bridge-bot** 20:48
<KamilChNethermind> So hard to follow exactly what was executed but feel free to reach out what you want to check and we can generate some load

**bridge-bot** 21:22
<parithoshj> re: **@KamilChNethermind**
> The initial ones was a bit chaotic with that and we plan to improve it with load orchestrator
Lets keep a doc with times on experiments if that’s useful to clients?

**bridge-bot** 21:23
<MarekM25> https://eips.ethereum.org/EIPS/eip-7934 I think the margin should be higher. AFAIK, the consensus layer payload can reach up to 2.5 MiB in the worst case.
cc: @parithoshj <@792404665068158998> @FunnyGiulio <@316280621783580673>

**bridge-bot** 21:24
<parithoshj> re: **@MarekM25**
> https://eips.ethereum.org/EIPS/eip-7934 I think the margin should be higher. AFAIK, the consensus layer payload can reach up to 2.5 MiB in the worst case.
cc: @parithoshj <@792404665068158998> @FunnyGiulio <@316280621783580673>
I’ll share a doc showing the consensus margins over the weekend, it isn’t as bad as 2.5mb

**bridge-bot** 21:25
<rjected> re: **@parithoshj**
> Lets keep a doc with times on experiments if that’s useful to clients?
times + block nums would be the most useful for us at least when running experiments. my plan is to go through slow experiments, and profile replay of those blocks


### 2025-06-09

**bridge-bot** 08:43
<shekhirin> where can we get the test cases for perfnet opcodes benchmarking?

**bridge-bot** 08:54
<gakonst> re: **@shekhirin**
> where can we get the test cases for perfnet opcodes benchmarking?
^Same Q — where is the bench harness that shows what is being benched & how? @MarekM25 @KamilChNethermind

**bridge-bot** 08:55
<shekhirin> here i think https://github.com/NethermindEth/gas-benchmarks/tree/main/tests-vm

**bridge-bot** 08:55
<parithoshj> We’re having a meeting with the steel team to use eest for tests, give us a bit to confirm stuff

**bridge-bot** 08:55
<parithoshj> re: **@shekhirin**
> here i think https://github.com/NethermindEth/gas-benchmarks/tree/main/tests-vm
But this looks right

**bridge-bot** 10:17
<MarekM25> re: **@shekhirin**
> here i think https://github.com/NethermindEth/gas-benchmarks/tree/main/tests-vm
true, btw we will be integrating our tools with EESTs

**bridge-bot** 10:27
<gakonst> Also: can we group the perfnet dashboards by client per opcode?

So that you can see for an opcode how all clients compare to each other

**bridge-bot** 11:16
<parithoshj> re: **@gakonst**
> Also: can we group the perfnet dashboards by client per opcode?

So that you can see for an opcode how all clients compare to each other
cc @KamilChNethermind @marcin_d_s , could you guys have someone work on this panel?

**bridge-bot** 11:26
<gakonst> Also on the benchmarking: we should test different addresses vs looping over the same

**bridge-bot** 13:00
<KamilChNethermind> re: **@gakonst**
> Also: can we group the perfnet dashboards by client per opcode?

So that you can see for an opcode how all clients compare to each other
Do you mean something like this?
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking?orgId=1&from=now-24h&to=now&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto&viewPanel=panel-10

**bridge-bot** 13:19
<parithoshj> added to the overall doc

**bridge-bot** 16:40
<gakonst> re: **@gakonst**
> Also on the benchmarking: we should test different addresses vs looping over the same
Can we prioritize this? Would be awesome to be sure whether perf diffs are because eg of C# JIT doing magic on the same arguments, or if it's for diff arguments

**bridge-bot** 18:06
<KamilChNethermind> re: **@gakonst**
> Can we prioritize this? Would be awesome to be sure whether perf diffs are because eg of C# JIT doing magic on the same arguments, or if it's for diff arguments
Yup we will discuss with Marcin how hard would it be to do that quickly

**bridge-bot** 18:06
<KamilChNethermind> As for now rather prioritizing adding more heavy scenarios but this is actually valid point.


### 2025-06-16

**jochembrouwer** 11:28
I am getting slightly confused with the recent LOG issue. The problem is that we can, if we keep raising the gas limit, produce receipts which are > 10 MiB when encoded for devp2p, right? (To send with a `GetReceipts` response?)

**bridge-bot** 11:29
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <Jochem Brouwer (jochem-brouwer)> I am getting slightly confused with the recent LOG issue. The problem is that we can, if we keep raising the gas limit, produce receipts which are > 10 MiB when encoded for devp2p, right? (To send with a `GetReceipts` response?)
Yes

**bridge-bot** 11:30
<FunnyGiulio> current preference so far is: https://github.com/ethereum/EIPs/pull/9892

**jochembrouwer** 11:33
Ok will take a look. Just left a review on the LOG repricing but saw you closed it already 😅 

General Q: did we also take a look if we can split devp2p messages larger than 10 MiB in multiple smaller ones under 10 MiB? (As a more general approach here. Could obviously also do that only for receipts to break it up in multiple msgs). EDIT: ok this is also suggested on the EIP above already by lightclient 🙂

**bridge-bot** 11:46
<pk910> Can we easily split large receipts into multiple messages?
It could be a single LOG with >10MB data.

**jochembrouwer** 11:51
Yes I'm thinking more about a general approach here, so if we think about the devp2p responses/messages in an abstract way: if we have a message > 10 MiB "just" cut it off somewhere and send the remainder as the "next message"/package (this remainder could also have another remainder). So in that case a large receipt with a large LOG would be split up in multiple devp2p messages/responses.

Note that currently with the quadratic pricing of the memory in terms of gas producing 10 MB of memory is super expensive. 10_000_000 bytes in memory will give you memory expansion cost of ~191.673.589 gas

**jochembrouwer** 11:52
(which LOG opcode has to pay if it tries to do the 10MB log)

**bridge-bot** 11:55
<cskiraly> re: **@gas_limit_testing_bot**
> <Jochem Brouwer (jochem-brouwer)> Yes I'm thinking more about a general approach here, so if we think about the devp2p responses/messages in an abstract way: if we have a message > 10 MiB "just" cut it off somewhere and send the remainder as the "next message"/package (this remainder could also have another remainder). So in that case a large receipt with a large LOG would be split up in multiple devp2p messages/responses.

Note that currently with the quadratic pricing of the memory in terms of gas producing 10 MB of memory is super expensive. 10_000_000 bytes in memory will give you memory expansion cost of ~191.673.589 gas
Split in pull is a useful network primitive. See e.g. HTTP range. I think we can add it.
Split in push only makes sense if we can validate the part.
Validation also makes sense full pull, but range is useful even without.

**jochembrouwer** 11:59
👍  (where do I find the TG channel for this one?)

**bridge-bot** 12:11
<FunnyGiulio> Paginating logs is kinda cursed imo

**bridge-bot** 12:11
<FunnyGiulio> Because you are paginating the inner data field

**bridge-bot** 12:17
<cskiraly> The devp2p spec also has a soft limit, currently set to 2 MiB. I'm not sure what soft limit means here exactly, but we might need to change that as well if bumping other numbers.
https://github.com/ethereum/devp2p/blob/bc76b9809a30e6dc5c8dcda996273f0f9bcf7108/caps/eth.md#L17-L26

**jochembrouwer** 12:28
If we introduce the tx gas limit of 30M then at current gas costs of 8 gas/byte we would produce 30M/8 = 3750000  bytes of data. 
If we would change this rule: (https://github.com/ethereum/devp2p/blob/bc76b9809a30e6dc5c8dcda996273f0f9bcf7108/caps/eth.md#receipts-0x10)

> Each element in the response list corresponds to a block hash of the GetReceipts request, and must contain the complete list of receipts of the block.

We drop the "complete list of receipts of the block" and instead also allow for non-complete list of receipts of the block. If the soft limit is hit when adding receipts, then stop adding receipts. We somehow then have to either change the `Receipts` message (or add a new one) such that we can request receipts from a block starting at a certain index. If we have the block body, we know how much transactions there are, thus we also know how much receipts there are. (This would likely need to be specced as `eth/70` though)

The tx gas limit with current pricing would then directly mean that it is not possible to create > 10 MiB devp2p receipt messages (only based on the 30M limit and 8 gas/byte)

We should nevertheless look if we can raise the 8gas/byte, because this is much lower than the EIP-7623 data cost of 10 gas for zero bytes and 40 gas for nonzero bytes.

**jochembrouwer** 12:30
(so 30M would put a 3.75 MB data size cap on the logs. Other elements of the receipt are negligible compared to log data size so we are ok there. This would thus allow to split up the receipt response per block in multiple responses, and we would then have to use the "pull" method instead of push method)

**bridge-bot** 12:31
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <Jochem Brouwer (jochem-brouwer)> If we introduce the tx gas limit of 30M then at current gas costs of 8 gas/byte we would produce 30M/8 = 3750000  bytes of data. 
If we would change this rule: (https://github.com/ethereum/devp2p/blob/bc76b9809a30e6dc5c8dcda996273f0f9bcf7108/caps/eth.md#receipts-0x10)

> Each element in the response list corresponds to a block hash of the GetReceipts request, and must contain the complete list of receipts of the block.

We drop the "complete list of receipts of the block" and instead also allow for non-complete list of receipts of the block. If the soft limit is hit when adding receipts, then stop adding receipts. We somehow then have to either change the `Receipts` message (or add a new one) such that we can request receipts from a block starting at a certain index. If we have the block body, we know how much transactions there are, thus we also know how much receipts there are. (This would likely need to be specced as `eth/70` though)

The tx gas limit with current pricing would then directly mean that it is not possible to create > 10 MiB devp2p receipt messages (only based on the 30M limit and 8 gas/byte)

We should nevertheless look if we can raise the 8gas/byte, because this is much lower than the EIP-7623 data cost of 10 gas for zero bytes and 40 gas for nonzero bytes.
repricing is probably not on the table

**bridge-bot** 12:31
<FunnyGiulio> there are a few things about receipts: 
1) not part of the critical path and validation is much cheaper than blocks
2) one of the most used functionality of the network

**bridge-bot** 12:32
<FunnyGiulio> I think conceptually, since it is not part of the "hot-path"/aka people can sync state without fetching receipts we can just have an higher limit

**bridge-bot** 12:33
<FunnyGiulio> you can make a single 10MiB receipt though so paging does not work and segmenting the RLP is cursed and probably too much of an hassle for something that is not even critical to the network (relative to blocks at least)

**jochembrouwer** 12:35
How do we make the 10 MiB receipt?

**jochembrouwer** 12:35
(If we also take into account the 30M gas limit cap of the tx)

**bridge-bot** 12:35
<pk910> 10MB receipts should not be possible with a per tx gas cap of 30M,   it's more about the total size of all receipts per block

**jochembrouwer** 12:37
Yes. So if we would then split up the receipts such that it could be that a Receipts response does not contain all receipts of a certain block and a node can request the remainder (or: the starting index to rq receipts from in that block) in a new request, this would work, right?

**bridge-bot** 12:40
<FunnyGiulio> re: **@pk910**
> 10MB receipts should not be possible with a per tx gas cap of 30M,   it's more about the total size of all receipts per block
it is

**bridge-bot** 12:40
<FunnyGiulio> oh wait no

**bridge-bot** 12:40
<FunnyGiulio> uh

**bridge-bot** 12:41
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <Jochem Brouwer (jochem-brouwer)> Yes. So if we would then split up the receipts such that it could be that a Receipts response does not contain all receipts of a certain block and a node can request the remainder (or: the starting index to rq receipts from in that block) in a new request, this would work, right?
I think it should be something like having a `GetReceipt` vs `GetReceipts` where you specify hash and index

**bridge-bot** 16:33
<FunnyGiulio> bit more skeptical this can work as you cannot validate single receipts

**jochembrouwer** 16:55
Let's ship SSZ receipts and the network update 🙂

**bridge-bot** 17:00
<notnotstorm_p> regarding XEN it would be helpful to dig into whether the slowdowns are due to 1) SSTORE's 2) contract deploys 3) SSTORE's specifically on new contracts 4) SSTORE's on many vs few contracts

**.fjl** 17:06
I don't think SSZ receipt will help

**.fjl** 17:07
And the pagination will not help either, since a single receipt with a large size can be created

**.fjl** 17:08
In the spec, the soft limit just means, if the message goes above the limit, the server should stop packing the response

**.fjl** 17:08
It's a recommendation

**.fjl** 17:09
As we discussed during interop, the short term fix would be implementing a separate validation limit per type

**.fjl** 17:09
However, we will all have to ship this before the next fork, and we can only really rely on it post-fork

**.fjl** 17:09
A repricing would be better, but it's hard to do

**jochembrouwer** 17:28
I was thinking about how we can prove the partial receipt trie but maybe I'm thinking too complex since if we would include a merkle proof for the partial receipt trie data that would also work. Only worried that this proof might be too big but that would only be too big if you have to include the actual data of the receipt (so the logs which could be super large here). But I think it might be OK due to the layout of the receipt trie (keys are indexes and values are the receipts). So you would get a branch node (?) which would point to the target hashes of that specific key. Which itself would not be large at all (to include this in a "partial receipt" response where thus not all receipts of a block are included (could thus even be if we only request one blockhash for receipts)). So this extra proof helps to verify the partial response.

> And the pagination will not help either, since a single receipt with a large size can be created

This is currently indeed the case, but if we ship the tx gas limit cap of 30M then for 8 gas/byte for logs we can ""only"" produce 30_000_000/8 = 3_750_000 bytes of log data. So this data plus the other items of the receipt (bloom, status, cumulative gas used) would fit well into the soft limit of 10 MiB. However I might also be missing something here 😅 

I think with the tx gaslimit cap we thus also cap the max log data, and I think we therefore put a hard constraint of the size of one receipt. Thus, if we somehow figure out how to change `eth` protocol such that `GetReceipts` / `Receipts` now support sending not all receipts in the block but only a part of it (and the response should prove that the provided data is correct I think), and also support a way to also retrieve the remainder of the receipts (also with proof I think?), then I think this could work 🙂 But this is obviously rather complex and not very trivial since this would either change encoding/decoding or add new methods 🤔 Food for thought 😄

**.fjl** 17:41
Yes you are right

**.fjl** 17:41
I forgot about tx gas limit cap

**bridge-bot** 17:41
<FunnyGiulio> Yes pagination would work. But how do you check if partial receipts are valid

**jochembrouwer** 17:52
I think if you insert the missing trie nodes (the size of those is I think small unless it is the actual leaf data (so the receipt itself which thus could be the 3_750_000 bytes)) in the response then you can prove that the given data is correct. And thus for the trie nodes to get that data, you need the other receipts

**bridge-bot** 17:53
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <Jochem Brouwer (jochem-brouwer)> I think if you insert the missing trie nodes (the size of those is I think small unless it is the actual leaf data (so the receipt itself which thus could be the 3_750_000 bytes)) in the response then you can prove that the given data is correct. And thus for the trie nodes to get that data, you need the other receipts
Yeah this does not work. You would need an archive node

**bridge-bot** 17:53
<FunnyGiulio> Oh wait no, this wont work mpt witness is big

**.fjl** 18:00
We can figure something out

**.fjl** 18:01
The protocol just needs a special marker to tell that receipts are incomplete

**bridge-bot** 18:01
<FunnyGiulio> Ah thats easy, you can just add a "total" field to the response

**.fjl** 18:02
When syncing, we do not request proofs of receipts, just the receipts themselves. The request is always for the lists of block receipts for multiple blocks

**bridge-bot** 18:03
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <.fjl> When syncing, we do not request proofs of receipts, just the receipts themselves. The request is always for the lists of block receipts for multiple blocks
The proof is the receiptsRoot of the header

**bridge-bot** 18:03
<FunnyGiulio> You can check hash(receipts)

**.fjl** 18:04
So if we add a marker that the last block in the list has incomplete receipts, the client just needs to  request the missing ones with a second request

**bridge-bot** 18:04
<FunnyGiulio> You can add a marker to GetReceipts and add a GetReceipt method

**.fjl** 18:04
To do this, we would add a parameter to the get request that gives the offset into the first requested block hash

**.fjl** 18:05
I think it's doable

**bridge-bot** 18:05
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <.fjl> To do this, we would add a parameter to the get request that gives the offset into the first requested block hash
Yeah you need "startIndex" as an optional field or smthg like that

**bridge-bot** 18:11
<cskiraly> re: **@gas_limit_testing_bot**
> <.fjl> I think it's doable
Yes, I think you can simply index into it. Since it is a request, and not a push, I don't think it can be any worse than what would happen if sent in a single big message over the same TCP connection. Supporting indexing into it (as with http range header) also has the advantage of allowing you to resume very large message download after a disconnect ... although I don't think we have such big messages that this matters too much in practice.

**.fjl** 21:37
EIP for eth/70 with paginated receipt lists: https://github.com/ethereum/EIPs/pull/9906

**.fjl** 21:38
I put Jochem and Giulio as co-authors

**.fjl** 21:38
<@508125616940515329> if you have time tomorrow, please check the EIP and let's improve the numbers a bit

**jochembrouwer** 21:41
Will do 🙂 Thanks for writing this down 😄

**bridge-bot** 22:59
<notnotstorm_p> what is the timeline on the bloatnet efforts?


### 2025-06-17

**bridge-bot** 06:14
<KamilChNethermind> re: **@notnotstorm_p**
> what is the timeline on the bloatnet efforts?
We tried various approaches and now we did a shadowfork of mainnet and bloating it via spammor - @CPerezz knows the current details on spamming

**bridge-bot** 08:41
<CPerezz> re: **@KamilChNethermind**
> We tried various approaches and now we did a shadowfork of mainnet and bloating it via spammor - @CPerezz knows the current details on spamming
Trying to do an "arcaic" spam. Basically spamming keeping an eye on not to diverge too much from state distribution on mainnet. 

Still have to code a lot of scenarios. But at least we can go with syncing already.

I hope by the end of this week, the whole setup is ready to start running syncs at various state sizes (increments of 100GB or so).

Also, wanted to abuse more ocntract storage as healing and syncing will take longer there as the tree is much bigger and accesses to random positions might make it harder for the cache to be useful. But still...

Once the whole thing is setup and running, will give access to another channel like this one

**bridge-bot** 08:42
<CPerezz> re: **@notnotstorm_p**
> what is the timeline on the bloatnet efforts?
BTW, DM'd you some time ago asking for scenarios/attacks adn metrics that you thing would be interesting. 

You have a ton of expertise on data analysis for the chain. And would be really valuable to have your takes on what could we measure and waht are we missing.

**bridge-bot** 13:13
<KamilChNethermind> Wanted to ask Besu, Erigon and Geth teams about their Modexp libraries

Did you recently experimented a bit to use faster ones or did some improvements in code itself to bump the numbers a bit here?

Seems like Nethermind and Geth are doing pretty well here and afaik (not a dev - just testing here) both are using GMP + adjusted libraries used (for example today we played a bit with it and managed to get ~15% extra boost on it).

cc @vdWijden @mlnfltv @amezianehamlat <@341574016160497665>

**bridge-bot** 17:01
<rjected> re: **@KamilChNethermind**
> Wanted to ask Besu, Erigon and Geth teams about their Modexp libraries

Did you recently experimented a bit to use faster ones or did some improvements in code itself to bump the numbers a bit here?

Seems like Nethermind and Geth are doing pretty well here and afaik (not a dev - just testing here) both are using GMP + adjusted libraries used (for example today we played a bit with it and managed to get ~15% extra boost on it).

cc @vdWijden @mlnfltv @amezianehamlat <@341574016160497665>
Do you mind sharing the changes made for the 15% boost?

**bridge-bot** 17:01
<rjected> If applicable to other clients

**bridge-bot** 17:01
<KamilChNethermind> I think this was it:
https://github.com/NethermindEth/nethermind/commit/e2ce0769fa3687bdce2f1ebbd256e37be35e22cc

**bridge-bot** 20:58
<notnotstorm_p> what would need to happen to reach 60M pre fusaka?

**bridge-bot** 21:01
<KamilChNethermind> Modexp client side improvements and XEN (both reproducible test cases to prove it being bad and fixes on top of it).

**bridge-bot** 21:04
<notnotstorm_p> I see
[attachment: file_46.jpg]

**bridge-bot** 21:04
<notnotstorm_p> what is the state of modexp improvements at besu / geth / erigon?

**bridge-bot** 21:05
<FunnyGiulio> Not sure why Erigon is so low. I wonder what neth/reth is doing

**bridge-bot** 21:05
<notnotstorm_p> re: **@KamilChNethermind**
> Modexp client side improvements and XEN (both reproducible test cases to prove it being bad and fixes on top of it).
for XEN, did anyone validate that the slow blocks were actually slow on a modern machine instead of a random machine with unknown hardware?

**bridge-bot** 21:05
<shekhirin> re: **@FunnyGiulio**
> Not sure why Erigon is so low. I wonder what neth/reth is doing
gmp

**bridge-bot** 21:06
<rjected> these bindings are decent for go https://github.com/ncw/gmp

**bridge-bot** 21:07
<rjected> if you're ok with using gmp etc

**bridge-bot** 21:07
<FunnyGiulio> re: **@rjected**
> these bindings are decent for go https://github.com/ncw/gmp
Cc <@976542403269910539>

**bridge-bot** 21:07
<rjected> although not updated in a while

**bridge-bot** 21:07
<FunnyGiulio> then I guess we try them and we may attempt 60M? Is there anything else? I recall there is

**bridge-bot** 21:08
<FunnyGiulio> Uh

**bridge-bot** 21:08
<FunnyGiulio> Wait actually this GMP bindings might be problematic. Lots of stale issues

**bridge-bot** 21:09
<shekhirin> you can write a minimal wrapper yourself only for the functions you need

**bridge-bot** 21:09
<FunnyGiulio> re: **@shekhirin**
> you can write a minimal wrapper yourself only for the functions you need
Ye exactly

**bridge-bot** 21:10
<rjected> probably just need mpz_import, powm, export, a few other fns for the precompile

**bridge-bot** 21:10
<FunnyGiulio> I think we will need to reprice this regardless because 20 mgas is still bad relatively speaking

**bridge-bot** 21:11
<adietrichs> re: **@KamilChNethermind**
> Modexp client side improvements and XEN (both reproducible test cases to prove it being bad and fixes on top of it).
My understanding is that XEN is not actually reproducible (at least at levels dangerous for 60M), and that the performance degradation observed came from other sources, like on the geth side a synchronous database flush triggered by a full cache (obv XEN txs cause large state diffs, so fill cache fast).

**bridge-bot** 21:11
<adietrichs> Might still need to decide whether to wait for client release making that flush async, and to check that the situation in other clients is similarly benign

**bridge-bot** 21:11
<adietrichs> re: **@adietrichs**
> My understanding is that XEN is not actually reproducible (at least at levels dangerous for 60M), and that the performance degradation observed came from other sources, like on the geth side a synchronous database flush triggered by a full cache (obv XEN txs cause large state diffs, so fill cache fast).
Or is this understanding incorrect?

**bridge-bot** 21:11
<notnotstorm_p> re: **@FunnyGiulio**
> I think we will need to reprice this regardless because 20 mgas is still bad relatively speaking
20 mgas = 60M blocks. so good enough for pre fusaka

**bridge-bot** 21:11
<lrozmej> re: **@FunnyGiulio**
> I think we will need to reprice this regardless because 20 mgas is still bad relatively speaking
MODEXP repricing already included in Fusaka

**bridge-bot** 21:12
<FunnyGiulio> Nah too much on the verge i think. But probably not an issue

**bridge-bot** 21:12
<FunnyGiulio> I am not against going to 60M  btw just because of this. I think even if some blocks get less attestations the network will be fine regardless

**bridge-bot** 21:12
<lrozmej> I have Nethermind stopped on the XEN block on my machine, will profile it tomorrow

**bridge-bot** 21:12
<somnergy> re: **@FunnyGiulio**
> Wait actually this GMP bindings might be problematic. Lots of stale issues
GMP has problems, we could re-implement a ton of things, but there are things like security to consider, i am not sure what those gains are going to be. The graph before for erigon seems to be a recent regression ( i am not aware)

**bridge-bot** 21:12
<shekhirin> re: **@adietrichs**
> My understanding is that XEN is not actually reproducible (at least at levels dangerous for 60M), and that the performance degradation observed came from other sources, like on the geth side a synchronous database flush triggered by a full cache (obv XEN txs cause large state diffs, so fill cache fast).
it's coming from XEN, we observed it in Reth on Base many times before

**bridge-bot** 21:13
<FunnyGiulio> re: **@somnergy**
> GMP has problems, we could re-implement a ton of things, but there are things like security to consider, i am not sure what those gains are going to be. The graph before for erigon seems to be a recent regression ( i am not aware)
This is not reimplementation tho

**bridge-bot** 21:13
<shekhirin> re: **@adietrichs**
> My understanding is that XEN is not actually reproducible (at least at levels dangerous for 60M), and that the performance degradation observed came from other sources, like on the geth side a synchronous database flush triggered by a full cache (obv XEN txs cause large state diffs, so fill cache fast).
yeah, it's an implementation detail that can be fixed, but the root cause are XEN transactions and what it does to the state / trie

**bridge-bot** 21:13
<FunnyGiulio> Just do the bindings but yeah. It needs prioritization

**bridge-bot** 21:13
<notnotstorm_p> @KamilChNethermind it would be nice to have a XEN-like block regularly benchmarked on the perfnet

**bridge-bot** 21:14
<notnotstorm_p> re: **@notnotstorm_p**
> @KamilChNethermind it would be nice to have a XEN-like block regularly benchmarked on the perfnet
+ in the dash for min gas/s

**bridge-bot** 21:14
<rjected> re: **@somnergy**
> GMP has problems, we could re-implement a ton of things, but there are things like security to consider, i am not sure what those gains are going to be. The graph before for erigon seems to be a recent regression ( i am not aware)
if there are real / concrete security concerns they should be brought up now because gmp is already in use for this precompile

**bridge-bot** 21:14
<KamilChNethermind> re: **@notnotstorm_p**
> @KamilChNethermind it would be nice to have a XEN-like block regularly benchmarked on the perfnet
Jochem working on that for perfnet now

**bridge-bot** 21:14
<pk910> what was the tx hash of that xen call on mainnet?

**bridge-bot** 21:14
<KamilChNethermind> For opcodes benchmarking it requires some changes as we need to run them on top of mainnet state (now we only have compute opcodes and empty state is sufficient)

**bridge-bot** 21:15
<ben_a_adams> re: **@pk910**
> what was the tx hash of that xen call on mainnet?
https://etherscan.io/tx/0x79510fa288a2d4d1bbe3794e3a079d2bcff0eb4550bc67e1ab6915b263979877

**bridge-bot** 21:15
<KamilChNethermind> But is something we want to explore more in coming days

**bridge-bot** 21:15
<adietrichs> re: **@lrozmej**
> I have Nethermind stopped on the XEN block on my machine, will profile it tomorrow
Would be ideal if we could confirm pre acde Thursday whether any client has an actual reproducible XEN tx at under 33 mgas (so blocker for 100M)

**bridge-bot** 21:16
<somnergy> re: **@rjected**
> if there are real / concrete security concerns they should be brought up now because gmp is already in use for this precompile
Idk, <@583892532644151312> tried it and it had a lot of dependency issues - not security concerns per se. Who's using Gmp tho?

**bridge-bot** 21:17
<FunnyGiulio> re: **@somnergy**
> Idk, <@583892532644151312> tried it and it had a lot of dependency issues - not security concerns per se. Who's using Gmp tho?
Reth and Neth

**bridge-bot** 21:17
<KamilChNethermind> re: **@adietrichs**
> Would be ideal if we could confirm pre acde Thursday whether any client has an actual reproducible XEN tx at under 33 mgas (so blocker for 100M)
Yeah seems like Jochem has something which is slow but not as slow as it was on the other transaction but maybe that is the actual speed (worst is Nethermind with 900ms on 100mgas block)

**bridge-bot** 21:18
<adietrichs> re: **@KamilChNethermind**
> Yeah seems like Jochem has something which is slow but not as slow as it was on the other transaction but maybe that is the actual speed (worst is Nethermind with 900ms on 100mgas block)
That roughly matches geth numbers

**bridge-bot** 21:19
<notnotstorm_p> re: **@adietrichs**
> Would be ideal if we could confirm pre acde Thursday whether any client has an actual reproducible XEN tx at under 33 mgas (so blocker for 100M)
it's very important to be able to support 100M blocks post fusaka without needing further repricings because those require hardforks. (it's easier if it just requires further client optimizations)

**bridge-bot** 21:20
<adietrichs> Discussed with @vdWijden and @parithoshj today. If XEN turns out not to be a blocker for 100M, and the bn precompiles also have a path to 33 mgas without repricing, that would mean we might have a path to 100M post Fusaka without any last minute EIP additions, so we could freeze scope on Thursday.

One remaining concern is worst case block size (not for 10MB limit, just for propagation time > 4s), but that might be addressable with builder logic adjustments (which are not possible for precompiles because of tx dos)

**bridge-bot** 21:22
<adietrichs> I would really love to freeze Fusaka Thu (and on the call that I am filling in for Tim haha), just would hate to freeze something if we know it can’t possibly get us to 100M. But as of right now it looks to me like no definite 100M blockers

**bridge-bot** 21:23
<FunnyGiulio> We do need eth/70 but it is off-protocol but still we need to agree on it. So I think it might be a bit wishful to freeze tommorow

**bridge-bot** 21:23
<ben_a_adams> re: **@adietrichs**
> I would really love to freeze Fusaka Thu (and on the call that I am filling in for Tim haha), just would hate to freeze something if we know it can’t possibly get us to 100M. But as of right now it looks to me like no definite 100M blockers
You mean 120M pretending to be 100M? https://eips.ethereum.org/EIPS/eip-7778

**bridge-bot** 21:26
<adietrichs> re: **@ben_a_adams**
> You mean 120M pretending to be 100M? https://eips.ethereum.org/EIPS/eip-7778
Yes that is super annoying, nothing we can do there pre Glamsterdam. But we really need to ship 7778 in Glamsterdam

**bridge-bot** 21:27
<adietrichs> And if that’s the reason we peak out at 90M or so before then, so be it. Still hopeful we can get to 100M even with that extra refund gas

**bridge-bot** 21:30
<ben_a_adams> I think it should be fine; we'll just need to make some tests to confirm

**bridge-bot** 21:35
<adietrichs> re: **@adietrichs**
> And if that’s the reason we peak out at 90M or so before then, so be it. Still hopeful we can get to 100M even with that extra refund gas
Looking at the cost, an SSTORE that sets a non-zero cold slot back to zero:
- costs 2900+2100 gas
- creates a 4800 gas refund

So net cost of 200 for a cold read and write.

So I guess with the 20% refund cap a worst case tx would use 20% of gas on clearing storage slots, and then 80% on whatever the current bottleneck precompile is. Does that sound right?

**bridge-bot** 21:36
<adietrichs> At least the refund is less than the cost, so it still on net consumes gas to do that - would be worse if it would actively free up additional gas

**bridge-bot** 21:41
<ben_a_adams> re: **@adietrichs**
> Looking at the cost, an SSTORE that sets a non-zero cold slot back to zero:
- costs 2900+2100 gas
- creates a 4800 gas refund

So net cost of 200 for a cold read and write.

So I guess with the 20% refund cap a worst case tx would use 20% of gas on clearing storage slots, and then 80% on whatever the current bottleneck precompile is. Does that sound right?
Pop it in an access list also for warm access to bring down that net cost

**bridge-bot** 21:44
<adietrichs> Good point (plus slightly slower propagation bc larger block).

Shouldn’t make a big difference. But we definitely need to somehow benchmark this

**bridge-bot** 21:48
<ben_a_adams> Also in light of https://x.com/bertcmiller/status/1934657926272307332

**bridge-bot** 21:48
<ben_a_adams> Is 30M tx limit too high?

**bridge-bot** 21:50
<vdWijden> re: **@ben_a_adams**
> Is 30M tx limit too high?
Yes, but its a limit we can quickly ship without having to do a bunch of onchain analysis

**bridge-bot** 21:52
<ben_a_adams> re: **@vdWijden**
> Yes, but its a limit we can quickly ship without having to do a bunch of onchain analysis
Did do it previously for last 3months and all but one tx over 5M were XEN 😅

Think there was also an OP 3x chain upgrade over longer period at 9M? (Though my memory fuzzy)

**bridge-bot** 21:53
<notnotstorm_p> re: **@vdWijden**
> Yes, but its a limit we can quickly ship without having to do a bunch of onchain analysis
can you give a detailed list of all the analysis you would like to see for this?

**bridge-bot** 22:01
<adietrichs> re: **@ben_a_adams**
> Is 30M tx limit too high?
How would a lower limit help here?

**bridge-bot** 22:03
<FunnyGiulio> re: **@ben_a_adams**
> Is 30M tx limit too high?
wait too high for what?

**bridge-bot** 22:03
<FunnyGiulio> you think there will less MEV with a lower limit? I think it might be the case but for veeery low limits like 5/10M

**bridge-bot** 22:03
<ben_a_adams> re: **@adietrichs**
> How would a lower limit help here?
Is back to parallization/prewarming; both XEN and on-chain searching are massive state access, so if they dominate with single txs then they take the slow path

Multiple txs and pre-execute picks up slack

**bridge-bot** 22:05
<ben_a_adams> re: **@FunnyGiulio**
> you think there will less MEV with a lower limit? I think it might be the case but for veeery low limits like 5/10M
don't really care what people do; I care more that it is efficient to execute 😅

Could see ochain searching as good as it has lower state growth than most txs 🤣

**bridge-bot** 22:06
<FunnyGiulio> ah yes but we cannot do that because it breaks OP HFs

**bridge-bot** 22:06
<notnotstorm_p> re: **@ben_a_adams**
> Is back to parallization/prewarming; both XEN and on-chain searching are massive state access, so if they dominate with single txs then they take the slow path

Multiple txs and pre-execute picks up slack
can’t enjoy the parallelization benefits in the worst case until BALs come along. but I like the idea of limiting tx size now so that ppl don’t grow dependent on it in the future

**bridge-bot** 22:06
<FunnyGiulio> I think there is lot of appetite for a lower limit. e.g see ZkEVM

**bridge-bot** 22:06
<shekhirin> I wonder how Geth or Nethermind do on such txs https://basescan.org/tx/0xbd43b24a14246842fae4f0ae093de6e86f07b429c779dc2ffb727c4247b2ab2b

**bridge-bot** 22:07
<notnotstorm_p> re: **@FunnyGiulio**
> ah yes but we cannot do that because it breaks OP HFs
cannot might be too strong a word. Op would have to rework some things but might still be possible

**bridge-bot** 22:07
<ben_a_adams> re: **@FunnyGiulio**
> I think there is lot of appetite for a lower limit. e.g see ZkEVM
Yeah is also tx memory size before unwind; larger txs more things held in memory for tx

**bridge-bot** 22:08
<ben_a_adams> Same issue
[attachment: file_47.jpg]

**bridge-bot** 22:08
<adietrichs> re: **@FunnyGiulio**
> I think there is lot of appetite for a lower limit. e.g see ZkEVM
Same rule to me though, let’s just finalize Fusaka, sort this out for Glamsterdam.

Not sure we could agree on a harder cap by Thursday.

**bridge-bot** 22:09
<adietrichs> Long term I expect this to come down to something more like 10M

**bridge-bot** 22:10
<FunnyGiulio> I dont think we can

**bridge-bot** 22:10
<FunnyGiulio> My opinion is to go for 30M first then ask OP/others if they really need 30M

**bridge-bot** 22:12
<adietrichs> re: **@adietrichs**
> Same rule to me though, let’s just finalize Fusaka, sort this out for Glamsterdam.

Not sure we could agree on a harder cap by Thursday.
E.g. have we talked to L2s? They might hate low caps for their own chains because it breaks their 4337 bundle based compression or something, and would also hate to have a custom cap different from mainnet (just an idea, not sure if this is the case).

**bridge-bot** 22:12
<FunnyGiulio> L2s can do whatever they want

**bridge-bot** 22:12
<FunnyGiulio> They can just set cap to infinity

**bridge-bot** 22:12
<adietrichs> They happen to be madly in love with EVM equivalence

**bridge-bot** 22:12
<ben_a_adams> Note: example from other ecosystems 60M block; 1.4M tx cap https://www.helius.dev/blog/agave-v22-update--all-you-need-to-know
[attachment: file_48.jpg]

**bridge-bot** 22:14
<FunnyGiulio> re: **@adietrichs**
> They happen to be madly in love with EVM equivalence
You are equivalent. You just use different params :)

**bridge-bot** 22:14
<FunnyGiulio> Anyway, idk. I think the cap is needed regardless. Receipts worst case cap is based on top the tx cap

**bridge-bot** 22:15
<adietrichs> re: **@FunnyGiulio**
> You are equivalent. You just use different params :)
For the cap that could be fine, no idea. But e.g. the zk ones stick to our keccak pricing even though it causes massive headaches for them

**bridge-bot** 22:15
<notnotstorm_p> what is the likelihood of getting sufficient mod exp improvements from geth besu erigon to hit 60M pre fusaka?

**bridge-bot** 22:15
<FunnyGiulio> re: **@notnotstorm_p**
> what is the likelihood of getting sufficient mod exp improvements from geth besu erigon to hit 60M pre fusaka?
I think we can figure it out

**bridge-bot** 22:16
<KamilChNethermind> re: **@shekhirin**
> I wonder how Geth or Nethermind do on such txs https://basescan.org/tx/0xbd43b24a14246842fae4f0ae093de6e86f07b429c779dc2ffb727c4247b2ab2b
I think we could sync base mainnet and observe as we do not have any running instance for now

**bridge-bot** 22:18
<notnotstorm_p> re: **@FunnyGiulio**
> I think we can figure it out
is there enough compatibility between erigon and geth codebases for geth to reuse your implementation?

**bridge-bot** 22:19
<FunnyGiulio> re: **@notnotstorm_p**
> is there enough compatibility between erigon and geth codebases for geth to reuse your implementation?
yeah. i think they can even use our update secp bindings

**bridge-bot** 22:19
<ben_a_adams> re: **@FunnyGiulio**
> I dont think we can
15M phishing tx https://etherscan.io/tx/0x2f5342fd7e4cf450f756eaea990c08bdd29ebd2116760a3a47e5fd351c736493

**bridge-bot** 22:19
<FunnyGiulio> yeah most txs >25M are scam tokens mints

**bridge-bot** 22:20
<ben_a_adams> re: **@FunnyGiulio**
> yeah most txs >25M are scam tokens mints
This one is thousands of 0 transfers for good tokens; to show in scan logs and cause address copypasta mistakes

**bridge-bot** 22:20
<KamilChNethermind> I believe generally the plan is to confirm how bad are we really on XEN txs.

@lrozmej have a backup ready to be check on Nethermind side + Jochem having very promising scenarios and I'd sync similar spec machine as we used before for 1.6 sec block to confirm we reproduced it.

Tbh imo - if we aim aim at 100 RIGHT AFTER Fusaka we need to think how to get to 60-80 before not to make too big of a jump.

**bridge-bot** 22:20
<FunnyGiulio> honestly idk, lets ship 30M. it seems good etiquette and probably Solana does because there is a good reason behind it

**bridge-bot** 22:21
<FunnyGiulio> also L2s still need proper scaling infra. they probably should have such a cap themselves. bandwidth and computation is not cheap

**bridge-bot** 22:22
<ben_a_adams> re: **@FunnyGiulio**
> honestly idk, lets ship 30M. it seems good etiquette and probably Solana does because there is a good reason behind it
they like to parallelize things; but also only do it at tx level :)

**bridge-bot** 22:22
<notnotstorm_p> re: **@FunnyGiulio**
> yeah. i think they can even use our update secp bindings
this would be awesome

that just leaves besu then. is anyone from besu present that could elaborate on possible modexp plans?

**bridge-bot** 22:22
<KamilChNethermind> About tx cap my 2 cents - do it 30, do a research and in glamsterdam reduce to 20 if nothing blocks us

**bridge-bot** 22:22
<FunnyGiulio> re: **@KamilChNethermind**
> About tx cap my 2 cents - do it 30, do a research and in glamsterdam reduce to 20 if nothing blocks us
* Reduce it as much as possible

**bridge-bot** 22:23
<FunnyGiulio> * which i suspect we cannot reduce at all

**bridge-bot** 22:23
<KamilChNethermind> re: **@FunnyGiulio**
> * Reduce it as much as possible
Yeah but leave a space for future interesting scenarios - I'd say highest seen between fusaka and scope lock for glamsterdam + 20%

**bridge-bot** 22:26
<KamilChNethermind> re: **@notnotstorm_p**
> this would be awesome

that just leaves besu then. is anyone from besu present that could elaborate on possible modexp plans?
We discussed it briefly - besu results are better when warmed so I think we can safely assume 20-30% better results for them - but of course will do my best to prove with data

**bridge-bot** 22:26
<KamilChNethermind> But @amezianehamlat <@341574016160497665> and rest of team will look at modexp and EC more

**bridge-bot** 22:26
<FunnyGiulio> btw since berlininterop devnet is good afaik. will we add 7934 and CLZ?

**bridge-bot** 22:27
<FunnyGiulio> i think we need 7934 *at least*

**bridge-bot** 22:27
<ben_a_adams> re: **@FunnyGiulio**
> i think we need 7934 *at least*
thought that was in?

**bridge-bot** 22:28
<FunnyGiulio> it is CFId

**bridge-bot** 22:28
<FunnyGiulio> and in berlininterop

**bridge-bot** 22:28
<FunnyGiulio> but I think both should be in because they have been part of a devnet

**bridge-bot** 22:28
<ben_a_adams> re: **@FunnyGiulio**
> but I think both should be in because they have been part of a devnet
CLZ is for ACDE; not here

**bridge-bot** 22:29
<FunnyGiulio> however, 7907 wont make it  if we freeze scope this week 🙁

**bridge-bot** 22:29
<FunnyGiulio> re: **@ben_a_adams**
> CLZ is for ACDE; not here
yeah sorry

**bridge-bot** 22:34
<KamilChNethermind> BTW- can client teams prepare a "dummy hardfork" so some versions which will force enable repricing of modexp?

@marcin_d_s did one for Nethermind and going to give it a shot to see if repricing will "work" but we could completely theoretically check if that was done well for other clients before we will do a proper fusaka opcodes testing


### 2025-06-18

**bridge-bot** 01:01
<pk910> I've created a `xentoken` scenario for spamoor that mimics the pattern that we've seen on that mainnet tx.
It's actually not a regular feature of the xen token. This is a sybil attack against xen, creating claims from as many minimal proxy contracts as possible.

For local devnets the scenario deploys the xen token contract in behind,  for shadowforks (like perfnet) we can hook it up to the existing xen token contract, so it writes to that giant xen state.
I have a instance of it running on the perfnet-1 spamoor. But doesn't look too bad on the graphs.

**bridge-bot** 05:02
<ben_a_adams> here's the other type of Xen mining tx https://etherscan.io/tx/0xc38b1433d1e79d151fcb618c7abd70f1cb01719083c5c208185f286a1f9b6bbd

**bridge-bot** 08:18
<lrozmej> ok profiled XEN, takes 1,1s on my machine - Zen 3 + https://shop.sandisk.com/products/ssd/internal-ssd/sandisk-ultra-3d-sata-iii-ssd?sku=SDSSDH3-4T00-G26

So ok hardware but not cutting edge.
Bottleneck is state reads, and I think we are mostly paying here for not having a snapshot-like flat datastructure.

**bridge-bot** 08:19
<lrozmej> I think 30mln gas cap on tx makes it mostly fine as we can parallelize other reads

**bridge-bot** 08:20
<lrozmej> but maybe one can craft a block where that would be a problem.... dynamicly load based on previous transaction in an unpredictable way

**bridge-bot** 08:20
<shekhirin> re: **@lrozmej**
> I think 30mln gas cap on tx makes it mostly fine as we can parallelize other reads
it's possible to craft a series of txs that depend on each other via one storage slot, and each reads a lot of storages, right?

**bridge-bot** 08:21
<notnotstorm_p> yes. the parallelization benefits dont come until we also have BAL's

**bridge-bot** 08:21
<lrozmej> yeah might be, you would have to do it dynamically

**bridge-bot** 08:21
<shekhirin> re: **@lrozmej**
> ok profiled XEN, takes 1,1s on my machine - Zen 3 + https://shop.sandisk.com/products/ssd/internal-ssd/sandisk-ultra-3d-sata-iii-ssd?sku=SDSSDH3-4T00-G26

So ok hardware but not cutting edge.
Bottleneck is state reads, and I think we are mostly paying here for not having a snapshot-like flat datastructure.
is this a problem specifically with storage tries of multiple contracts?

**bridge-bot** 08:21
<lrozmej> that would be 100% attack though, I can't imagine use case for it

**bridge-bot** 08:30
<ben_a_adams> re: **@lrozmej**
> that would be 100% attack though, I can't imagine use case for it
An attack with a token to monetise it :)

**sky.cactus** 08:38
Historically we have designed the protocol under attack scenarios, especially after Shanghai attacks.  The system needs to be robust in the face of an active attacker spending money to try to break things, not only when people do normal looking things.

**bridge-bot** 09:30
<KamilChNethermind> re: **@pk910**
> I've created a xentoken scenario for spamoor that mimics the pattern that we've seen on that mainnet tx.
It's actually not a regular feature of the xen token. This is a sybil attack against xen, creating claims from as many minimal proxy contracts as possible.

For local devnets the scenario deploys the xen token contract in behind,  for shadowforks (like perfnet) we can hook it up to the existing xen token contract, so it writes to that giant xen state.
I have a instance of it running on the perfnet-1 spamoor. But doesn't look too bad on the graphs.
We need to figure out today why is it fast, why Jochem one is much slower but why still much faster than 30M tx from mainnet as Łukasz mentioned it is for him 1.1 sec

**bridge-bot** 11:49
<FunnyGiulio> update 7934 with 2MiB margin

https://github.com/ethereum/EIPs/pull/9907

**bridge-bot** 12:01
<pk910> re: **@lrozmej**
> ok profiled XEN, takes 1,1s on my machine - Zen 3 + https://shop.sandisk.com/products/ssd/internal-ssd/sandisk-ultra-3d-sata-iii-ssd?sku=SDSSDH3-4T00-G26

So ok hardware but not cutting edge.
Bottleneck is state reads, and I think we are mostly paying here for not having a snapshot-like flat datastructure.
That's interesting.  Is it actually state read that slows it down?

I've noticed that this xen attack tx did 20 random reads to check the status of previously deployed proxies before deploying new ones.
In my case, I don't know of any address that already exists before the attack,  so I'm just doing 20 random reads to non existing slots.
I'll try to replicate the read part too :)

**bridge-bot** 12:02
<FunnyGiulio> Xen is not an attack

**bridge-bot** 12:02
<FunnyGiulio> Why are we calling it an attack? It is a legitimate use of the chain i would even say

**bridge-bot** 12:02
<pk910> that tx pattern is kinda a attack against xen,   to game their address based sybil protection

**bridge-bot** 12:03
<FunnyGiulio> Ah ok but it is not an attack against Ethereum

**bridge-bot** 12:03
<pk910> it's not a usual xen feature ;)
yea 👍

**bridge-bot** 12:04
<FunnyGiulio> Anyway I think BAL/7825 fixes this so no need to worry

**bridge-bot** 12:07
<CPerezz> re: **@FunnyGiulio**
> Anyway I think BAL/7825 fixes this so no need to worry
BAL will fix this yes. The question is how much cache warming capacity you have when we start increasing Gas limit and filling it with random reads. 

I don't think 60M will be any issue. But Unsure what will happen with 300M or stuff like that.

**bridge-bot** 12:08
<FunnyGiulio> re: **@CPerezz**
> BAL will fix this yes. The question is how much cache warming capacity you have when we start increasing Gas limit and filling it with random reads. 

I don't think 60M will be any issue. But Unsure what will happen with 300M or stuff like that.
Ok i'd say to not worry too much about XEN then

**bridge-bot** 12:09
<amezianehamlat> re: **@lrozmej**
> ok profiled XEN, takes 1,1s on my machine - Zen 3 + https://shop.sandisk.com/products/ssd/internal-ssd/sandisk-ultra-3d-sata-iii-ssd?sku=SDSSDH3-4T00-G26

So ok hardware but not cutting edge.
Bottleneck is state reads, and I think we are mostly paying here for not having a snapshot-like flat datastructure.
Are those reads related to gas calculation for sstore ?

**bridge-bot** 12:22
<lrozmej> re: **@amezianehamlat**
> Are those reads related to gas calculation for sstore ?
over 50% of them yes

**bridge-bot** 12:23
<adietrichs> re: **@FunnyGiulio**
> however, 7907 wont make it  if we freeze scope this week 🙁
quick question on this - who here are the main people opposed to shipping 7907 / 7954 (contract code size increase) in Fusaka? Can you react with an angry emoji or something so I can reach out? want to be prepared for hosting acd tomorrow

**bridge-bot** 12:24
<adietrichs> maybe better to ask in acd chat

**bridge-bot** 12:25
<lrozmej> re: **@adietrichs**
> quick question on this - who here are the main people opposed to shipping 7907 / 7954 (contract code size increase) in Fusaka? Can you react with an angry emoji or something so I can reach out? want to be prepared for hosting acd tomorrow
I'm opposed in a sense that no benchmark numbers were provided, not in principal

**bridge-bot** 12:28
<lrozmej> over 50% of them yes
30% normal SLOADS
10% loading accounts on CREATE
[attachment: file_49.jpg]

**bridge-bot** 12:35
<adietrichs> main concern is loading a bunch of code from disk, could become a bottleneck if the code is large now?

**bridge-bot** 12:35
<FunnyGiulio> re: **@adietrichs**
> quick question on this - who here are the main people opposed to shipping 7907 / 7954 (contract code size increase) in Fusaka? Can you react with an angry emoji or something so I can reach out? want to be prepared for hosting acd tomorrow
afaik 7907 is still grossly underdeveloped in every client. 7954 is okayish because it is just a 2x and the considerations are easy. this is mostly the gist of it in berlininterop

**bridge-bot** 12:36
<vdWijden> Are they though?

**bridge-bot** 12:36
<FunnyGiulio> 2x ram, 2x seqs reads?

**bridge-bot** 12:36
<FunnyGiulio> neither are significant

**bridge-bot** 12:36
<vdWijden> It feels like no one has seriously worked on benchmarks what that would mean

**bridge-bot** 12:36
<FunnyGiulio> ok sure or neither

**bridge-bot** 12:37
<vdWijden> Sure we can be handwavy about this, but I don't think this is the way we should develop ethereum.

**bridge-bot** 12:37
<lrozmej> 10,5x ram 10,5x seq reads (probably least problem), 10,5x jumpdest (potentially covered by gas cost)

**bridge-bot** 12:37
<FunnyGiulio> re: **@vdWijden**
> Sure we can be handwavy about this, but I don't think this is the way we should develop ethereum.
the disk reads is measured

**bridge-bot** 12:37
<FunnyGiulio> the ram is up to clients but 2x on the code cache is very small for Erigon

**bridge-bot** 12:38
<adietrichs> re: **@FunnyGiulio**
> afaik 7907 is still grossly underdeveloped in every client. 7954 is okayish because it is just a 2x and the considerations are easy. this is mostly the gist of it in berlininterop
looking at 7954, looks like it doesn't only move to a more moderate max size increase, but it also eliminates the pricing changes? that seems problematic, no? because that would effectively make big contracts cheaper now

**bridge-bot** 12:38
<FunnyGiulio> ye it would but probably not too much

**bridge-bot** 12:39
<FunnyGiulio> seqs read are already properly measured and it is not an issue

**bridge-bot** 12:39
<FunnyGiulio> the only issue is ram

**bridge-bot** 12:39
<FunnyGiulio> but 2x ram is nothing. 10x is. anyway i do not have strong opinions here

**bridge-bot** 12:39
<adietrichs> and I guess the deployment cost still scales with code size, right? (as it already does today)

It's just the read that would now keep the same static cost

**bridge-bot** 12:39
<FunnyGiulio> my impression is just that 7907 requires an extra index and no client have it

**bridge-bot** 12:40
<FunnyGiulio> re: **@adietrichs**
> and I guess the deployment cost still scales with code size, right? (as it already does today)

It's just the read that would now keep the same static cost
yes but reads is not significantly higher in terms of overhead

**bridge-bot** 12:41
<FunnyGiulio> basically there are 2 phases in reading code. a random lookup + many sequential reads. with higher code size, you just increase the latter which is 100x faster than the former

**bridge-bot** 12:41
<ben_a_adams> re: **@adietrichs**
> looking at 7954, looks like it doesn't only move to a more moderate max size increase, but it also eliminates the pricing changes? that seems problematic, no? because that would effectively make big contracts cheaper now
idea is it addresses some devx pain; without being too problematic an increase that it needs the pricing changes (devs won't immediately be demanding 48kB+ contracts?)

**bridge-bot** 12:42
<FunnyGiulio> if it was just for read speed. i would even say no repricing is needed period. i recall that the difference beetwen the 256kb read and 24kb is basically non-existent even on large states. the issue is that you need to put it in a cache, so then you need to price ram

**bridge-bot** 12:42
<ben_a_adams> re: **@FunnyGiulio**
> if it was just for read speed. i would even say no repricing is needed period. i recall that the difference beetwen the 256kb read and 24kb is basically non-existent even on large states. the issue is that you need to put it in a cache, so then you need to price ram
Is because how many reads can you do per block

**bridge-bot** 12:43
<FunnyGiulio> i think there is nothing handwavy here. if anything RAM requirements need to be voiced by each team. 2x is fine for everyone. 10x maybe not.

**bridge-bot** 12:43
<FunnyGiulio> re: **@ben_a_adams**
> Is because how many reads can you do per block
mostly OS/Disk/Hardware is optimized for that

**bridge-bot** 12:43
<FunnyGiulio> the kernel will pre-cache for you sequentially

**bridge-bot** 12:44
<adietrichs> and how realistic is it for people to be comfortable moving either of 7907 or 7954 to SFI tomorrow and include it into devnet-2?

**bridge-bot** 12:45
<adietrichs> I don't think we can hold of from freezing scope for just this one extra feature, but on the other hand it does seem like it would be very disappointing for the community to have it dropped from the fork

**bridge-bot** 12:45
<adietrichs> do people generally agree that 7954 would be a much more limited surface for testing vs 7907?

**bridge-bot** 12:49
<FunnyGiulio> re: **@adietrichs**
> do people generally agree that 7954 would be a much more limited surface for testing vs 7907?
Mario and Jochem said that 7954 is easier to test because it is simpler. Personally, I am neutral. I just think 7907 might not be ready for Fusaka.

**bridge-bot** 12:52
<ben_a_adams> re: **@FunnyGiulio**
> mostly OS/Disk/Hardware is optimized for that
If you need to read more than >500MB in a block; then that starts to become an issue with disk speeds

**bridge-bot** 12:52
<FunnyGiulio> 500MB is a bit far :d

**bridge-bot** 12:52
<FunnyGiulio> Maybe in the future

**bridge-bot** 12:52
<ben_a_adams> re: **@lrozmej**
> ok profiled XEN, takes 1,1s on my machine - Zen 3 + https://shop.sandisk.com/products/ssd/internal-ssd/sandisk-ultra-3d-sata-iii-ssd?sku=SDSSDH3-4T00-G26

So ok hardware but not cutting edge.
Bottleneck is state reads, and I think we are mostly paying here for not having a snapshot-like flat datastructure.
@lrozmej's disk here can only do 560MB/s; so would take more than a second just to read the contracts

**bridge-bot** 12:53
<FunnyGiulio> re: **@ben_a_adams**
> @lrozmej's disk here can only do 560MB/s; so would take more than a second just to read the contracts
Wait what? 500MB/s on 48KB?

**bridge-bot** 12:54
<FunnyGiulio> <@543900561460822016> please weigh in. you have a strong opinion on 7907

**bridge-bot** 12:54
<ben_a_adams> re: **@FunnyGiulio**
> 500MB is a bit far :d
account access+call/extcodesize = 2600gas

**bridge-bot** 12:54
<ben_a_adams> re: **@FunnyGiulio**
> Wait what? 500MB/s on 48KB?
Oh not on this :)

**bridge-bot** 12:55
<adietrichs> re: **@ben_a_adams**
> account access+call/extcodesize = 2600gas
so at 100M gas that's ~40k contract loads in a block

at 24KB that's ~1GB, at 48KB that's ~2GB

**bridge-bot** 12:56
<ben_a_adams> re: **@adietrichs**
> so at 100M gas that's ~40k contract loads in a block

at 24KB that's ~1GB, at 48KB that's ~2GB
So 4 secs; is bumping around where we are looking for other things

**bridge-bot** 12:56
<ben_a_adams> However would need metering as per 7907 to start going higher than that

**bridge-bot** 12:56
<adietrichs> right, but obv we have high uncertainty around these numbers, I am generally uncomfortable changing anything in a way that could create a new worst case

**bridge-bot** 12:57
<ben_a_adams> re: **@adietrichs**
> right, but obv we have high uncertainty around these numbers, I am generally uncomfortable changing anything in a way that could create a new worst case
would mean 100% of block is doing this

**bridge-bot** 12:57
<FunnyGiulio> We already tested the read speed, isn't it the same as 24KB code?

**bridge-bot** 12:57
<adietrichs> re: **@ben_a_adams**
> So 4 secs; is bumping around where we are looking for other things
so if we think that 7954 would get us to 4s, that would be a reason not to include it into Fusaka last minute

**bridge-bot** 12:58
<adietrichs> re: **@ben_a_adams**
> would mean 100% of block is doing this
right, all of this is protection against maliciously crafted blocks

**bridge-bot** 12:58
<ben_a_adams> re: **@adietrichs**
> so if we think that 7954 would get us to 4s, that would be a reason not to include it into Fusaka last minute
On very weak validators

**bridge-bot** 12:58
<adietrichs> and we can't just add a simple gas price change to 7954? double cost (warm or cold) if it's above 24KB?

**bridge-bot** 12:59
<FunnyGiulio> what about 7907 up to 48KB instead

**bridge-bot** 12:59
<FunnyGiulio> and we call it a day

**bridge-bot** 12:59
<FunnyGiulio> you dont even need to optimize anything this way anyway because it is very low. people can figure out the extra index later

**bridge-bot** 13:00
<adietrichs> well 7907 still has this more complicated `largeContractCost = ceil32(excess_contract_size) * GAS_INIT_CODE_WORD_COST // 32`

**bridge-bot** 13:01
<ben_a_adams> re: **@adietrichs**
> well 7907 still has this more complicated largeContractCost = ceil32(excess_contract_size) * GAS_INIT_CODE_WORD_COST // 32
also new warm, cold types + tracking

**bridge-bot** 13:03
<vb271828> re: **@adietrichs**
> and we can't just add a simple gas price change to 7954? double cost (warm or cold) if it's above 24KB?
this is slightly more complicated than it seems

you have to charge the max cost and then immediately refund

because otherwise you could call a max size contract with 2601 gas and it would reject but it would need to load 5200 gas worth of data to show that it rejects

**bridge-bot** 13:05
<adietrichs> hm interesting.

so before you wrote that, what I was thinking:
make it even simpler, we keep warm static in 7954 and only have the two cases for cold. so basically:

```

if is_warm_read:
    return 100
else:
    if contract_size <= SMALL_LIMIT:
        return 2600
    else:
        return 5200```

**bridge-bot** 13:05
<vb271828> yeah the problem is that the contract_size variable implicitly assumes the read was already done

**bridge-bot** 13:05
<adietrichs> re: **@vb271828**
> this is slightly more complicated than it seems

you have to charge the max cost and then immediately refund

because otherwise you could call a max size contract with 2601 gas and it would reject but it would need to load 5200 gas worth of data to show that it rejects
but yes, agreed, we'd have to make cold read always 5200, and then refund 2600

**bridge-bot** 13:05
<ben_a_adams> re: **@ben_a_adams**
> On very weak validators
My point on this; is if attack block only effects weakest validators then it ceases to be a liveness attack and just becomes a very expensive spend, so attack would become less likely?

**bridge-bot** 13:06
<adietrichs> re: **@adietrichs**
> but yes, agreed, we'd have to make cold read always 5200, and then refund 2600
or to not mess with refunds, we could just make the opcode fail if there is less than 5200 gas remaining

**bridge-bot** 13:06
<FunnyGiulio> re: **@vb271828**
> yeah the problem is that the contract_size variable implicitly assumes the read was already done
well but then you have the 21k tx overhead so it is not exactly an issue

**bridge-bot** 13:07
<ben_a_adams> re: **@adietrichs**
> or to not mess with refunds, we could just make the opcode fail if there is less than 5200 gas remaining
problem with estimate gas, unless it overestimates by a chunk?

**bridge-bot** 13:07
<adietrichs> re: **@FunnyGiulio**
> well but then you have the 21k tx overhead so it is not exactly an issue
no you can just have subcalls with just enough gas for a small read

**bridge-bot** 13:07
<FunnyGiulio> re: **@ben_a_adams**
> problem with estimate gas, unless it overestimates by a chunk?
i think overestimate is the good approach

**bridge-bot** 13:08
<adietrichs> re: **@ben_a_adams**
> problem with estimate gas, unless it overestimates by a chunk?
my understanding is the estimation just does a binary search anyway, for gas values that make the tx not fail? so shouldn't be an issue

**bridge-bot** 13:08
<ben_a_adams> re: **@adietrichs**
> no you can just have subcalls with just enough gas for a small read
Full EOF fixes this..

.. too soon?

**bridge-bot** 13:12
<adietrichs> re: **@adietrichs**
> or to not mess with refunds, we could just make the opcode fail if there is less than 5200 gas remaining
any risk that any existing contracts with hard coded stipends or something break with this?

**bridge-bot** 13:13
<vdWijden> There's always these risks with repricings. We have no data which protocols will run into issues with this

**bridge-bot** 13:14
<adietrichs> as I see it

- full 7907 is too untested to be added tomorrow
- 7954 without changes has performance concerns
- 7954 with pricing changes is too late to be sufficiently evaluated pre inclusion decision

**bridge-bot** 13:14
<adietrichs> not sure that leaves us with any paths for having a code size increase in Fusaka, if we want to freeze scope tomorrow

**bridge-bot** 13:15
<ben_a_adams> re: **@adietrichs**
> as I see it

- full 7907 is too untested to be added tomorrow
- 7954 without changes has performance concerns
- 7954 with pricing changes is too late to be sufficiently evaluated pre inclusion decision
7954 on other respects (like jumpdest) is same as current initcode; and initcode only gains 24kB (rather than doubling)

**bridge-bot** 13:17
<ben_a_adams> to go bigger, you need the second index so you can check size on everything and check gas available before loading code (aka 7907); but it is significantly more complicated; and may immediately need to be repriced (don't have any benchmarks on it)

**bridge-bot** 13:18
<FunnyGiulio> I dont think 7954 will be too problematic tbf. The only concern is a slight increase in RAM

**bridge-bot** 13:18
<adietrichs> and dumb question, telling the db to only read up to X bytes is not possible?

**bridge-bot** 13:19
<adietrichs> wait never mind, that would only help with this refund issue

**bridge-bot** 13:19
<adietrichs> re: **@FunnyGiulio**
> I dont think 7954 will be too problematic tbf. The only concern is a slight increase in RAM
main concern is the 2GB of state load as a 100M gas worst case

**bridge-bot** 13:19
<ben_a_adams> re: **@adietrichs**
> and dumb question, telling the db to only read up to X bytes is not possible?
No :(

Most of the dbs we use treat as complete atomic blobs (also don't have a length query 🤷‍♂️)

**bridge-bot** 13:19
<adietrichs> re: **@adietrichs**
> main concern is the 2GB of state load as a 100M gas worst case
but also the fact that this only came up today, meaning that we overall just don't have the metrics on this yet that would allow an informed decision

**bridge-bot** 13:21
<FunnyGiulio> re: **@adietrichs**
> main concern is the 2GB of state load as a 100M gas worst case
2G is just a number. It is not that slow imo. We already measured that 24KB of seq reads vs 256 is not too much more time

**bridge-bot** 13:21
<vdWijden> re: **@FunnyGiulio**
> 2G is just a number. It is not that slow imo. We already measured that 24KB of seq reads vs 256 is not too much more time
Do you have a link to that

**bridge-bot** 13:22
<FunnyGiulio> Yes it was the 7907 debate

**bridge-bot** 13:22
<FunnyGiulio> https://ethereum-magicians.org/t/eip-7907-meter-contract-code-size-and-increase-limit/23156/31

**bridge-bot** 13:23
<FunnyGiulio> Random lookups is 99% of the overhead

**bridge-bot** 13:23
<FunnyGiulio> The extra bytes read do not stress the disk as much (not even close)

**bridge-bot** 13:24
<ben_a_adams> re: **@FunnyGiulio**
> https://ethereum-magicians.org/t/eip-7907-meter-contract-code-size-and-increase-limit/23156/31
This is repeated runs though so would be OS cached code? So not touch disk

**bridge-bot** 13:24
<vdWijden> This is a flawed benchmark

**bridge-bot** 13:25
<FunnyGiulio> re: **@ben_a_adams**
> This is repeated runs though so would be OS cached code? So not touch disk
Uh right okay nvm then

**bridge-bot** 13:25
<FunnyGiulio> Ig no contract size increase for Fusaka.

**bridge-bot** 13:27
<FunnyGiulio> I still suspect it should be fine tho but I dont think we should push anything this handwavy probably

**bridge-bot** 13:27
<ben_a_adams> re: **@adietrichs**
> as I see it

- full 7907 is too untested to be added tomorrow
- 7954 without changes has performance concerns
- 7954 with pricing changes is too late to be sufficiently evaluated pre inclusion decision
If concerned 7954 doubling is too close to edge; go with +50%? Or 32kB

Ease some devx pain in Fusaka (as 24kB is a common hit)

**bridge-bot** 13:28
<FunnyGiulio> 32KB is a power of 2 too so it willd efinetely make some people happy

**bridge-bot** 13:28
<gakonst> re: **@adietrichs**
> as I see it

- full 7907 is too untested to be added tomorrow
- 7954 without changes has performance concerns
- 7954 with pricing changes is too late to be sufficiently evaluated pre inclusion decision
Respectfully this is really disappointing

**bridge-bot** 13:28
<gakonst> re: **@ben_a_adams**
> If concerned 7954 doubling is too close to edge; go with +50%? Or 32kB

Ease some devx pain
Yes at a minimum

**bridge-bot** 13:28
<adietrichs> re: **@gakonst**
> Respectfully this is really disappointing
I agree, this is why I was pushing to explore the options today, instead of waiting to see what happens on acd tomorrow

**bridge-bot** 13:29
<gakonst> re: **@adietrichs**
> I agree, this is why I was pushing to explore the options today, instead of waiting to see what happens on acd tomorrow
I guess it's just disappointing that this is happening today and not the same week the EIP was added to devnets.

**bridge-bot** 13:29
<gakonst> Not to be a downer :/

**bridge-bot** 13:29
<adietrichs> my understanding is no code size increase was ever in any devnet?

**bridge-bot** 13:30
<gakonst> devnet-2 scope on Monday at interop had it

**bridge-bot** 13:30
<adietrichs> it's the one CFI EIP that didn't make it into berlinterop-devnet-2

**bridge-bot** 13:30
<vdWijden> re: **@gakonst**
> Respectfully this is really disappointing
It is, the problem I see is that these EIPs were pushed without sufficient analysis into their performance. I hope that we will be better in the future at derisking these EIPs before they are CFI/SFI'd

**bridge-bot** 13:31
<adietrichs> re: **@gakonst**
> devnet-2 scope on Monday at interop had it
right, agreed, we should have made more progress on this last week.

I was focused on scaling items instead, only looked into this now because I am filling in for Tim on acde tomorrow

**bridge-bot** 13:31
<ben_a_adams> re: **@adietrichs**
> it's the one CFI EIP that didn't make it into berlinterop-devnet-2
Think was because decided to try for 7907 rather than do 7954 as compromise; as wasn't enough time to get 7907 in during berlin so neither happened

**bridge-bot** 13:32
<FunnyGiulio> re: **@adietrichs**
> hm interesting.

so before you wrote that, what I was thinking:
make it even simpler, we keep warm static in 7954 and only have the two cases for cold. so basically:


if is_warm_read:
    return 100
else:
    if contract_size <= SMALL_LIMIT:
        return 2600
    else:
        return 5200
We could just do this

**bridge-bot** 13:34
<adietrichs> re: **@FunnyGiulio**
> We could just do this
Vitalik is right though, doesn't help unless you enforce code access only with the full 5200 gas left. which could break contracts

**bridge-bot** 13:34
<ben_a_adams> re: **@ben_a_adams**
> Think was because decided to try for 7907 rather than do 7954 as compromise; as wasn't enough time to get 7907 in during berlin so neither happened
Depends how comfortable everyone is with haggling with the exact pricing is during the devnets/testnets as we empirically discover what they are rather than having them up front

**bridge-bot** 13:35
<FunnyGiulio> re: **@adietrichs**
> Vitalik is right though, doesn't help unless you enforce code access only with the full 5200 gas left. which could break contracts
what is the risk? we run out of gas and they need to spend 21k to continue the attack?

**bridge-bot** 13:35
<FunnyGiulio> 21k is much higher than 5k

**bridge-bot** 13:35
<ben_a_adams> re: **@FunnyGiulio**
> what is the risk? we run out of gas and they need to spend 21k to continue the attack?
call {gaslimit: 100}

Under gaslimit subcalls; force evm to do expensive loads that aren't paid for

**bridge-bot** 13:35
<FunnyGiulio> why cant we price after?

**bridge-bot** 13:35
<FunnyGiulio> whats the risk?

**bridge-bot** 13:35
<adietrichs> re: **@ben_a_adams**
> If concerned 7954 doubling is too close to edge; go with +50%? Or 32kB

Ease some devx pain in Fusaka (as 24kB is a common hit)
I could be convinced to just go for an even more modest 7954 though.

more just to make sure devs can extend their existing contracts with a few more lines, to bridge until the proper size increase in glamsterdam.

and we just don't change read pricing, and accept that this might bite us as we try to scale to 100M later this year

**bridge-bot** 13:37
<FunnyGiulio> I think 32KB is better than nothing. still of the opinion it is fine either way but i think we are in this situation because the idea was pushed last minute (7907) if anything

**bridge-bot** 13:42
<ben_a_adams> I think not increasing codesize in some way would be disappointing; even if its just a small bump to take edge off; then go hard in glamsterdam (with everyone making sure implementations of 7907 are ready very early and we can workout pricing with gastest/perfnet)

**bridge-bot** 13:44
<ben_a_adams> i.e. again be in situation where we have a number of features for Glamasterdam ready before Fusaka ships; then they are easy ins for the fork

**bridge-bot** 13:45
<ben_a_adams> Or, could again use gastest/perfnet for pricing and try for Fusaka (depends on peoples unknown comfort)

**bridge-bot** 13:46
<vdWijden> Not if we want to finalize Fusaka tomorrow

**bridge-bot** 13:47
<ben_a_adams> re: **@vdWijden**
> Not if we want to finalize Fusaka tomorrow
Depends if that means the EIPs have to be finalised; or which EIPs is being finalized

**bridge-bot** 13:49
<FunnyGiulio> I think the only thing that can go into Fusaka is 7954 with 32/48KB because it is easy to test

**bridge-bot** 13:50
<FunnyGiulio> if we find out it is bad, we can remove it

**bridge-bot** 13:50
<FunnyGiulio> 7907 is much harder to test. i suspect 7907 will also push back the fusaka timeline

**bridge-bot** 13:50
<ben_a_adams> If the EIPs have to be (best effort) finalized, then we don't have the right pricing numbers for 7907 (are based on Shapella numbers which wasn't as empirical as we are doing now; which didn't matter too much then as was a lot of wiggle room in the low gaslimit vs 100M or 300M)

**bridge-bot** 13:51
<FunnyGiulio> I think state tests for 7954 are also kind of trivial and it is not on the edge anymore even on weak hardware (if we do the 32KB version)

**bridge-bot** 13:52
<FunnyGiulio> I think the question is:

- no size increase in Fusaka
- try 7954 and drop later

**bridge-bot** 13:53
<adietrichs> re: **@FunnyGiulio**
> I think the only thing that can go into Fusaka is 7954 with 32/48KB because it is easy to test
I agree - I think you should change 7954 to these numbers. I would be in favor of officially replacing 7907 with it tomorrow and moving it to SFI for devnet-2

**bridge-bot** 13:54
<vdWijden> re: **@FunnyGiulio**
> I think state tests for 7954 are also kind of trivial and it is not on the edge anymore even on weak hardware (if we do the 32KB version)
But statetests are not a way of testing this. Clients use in-memory databases

**bridge-bot** 13:54
<FunnyGiulio> what I would do is put 7954, test and drop it later like we do almost in any hard fork

**bridge-bot** 13:54
<FunnyGiulio> re: **@vdWijden**
> But statetests are not a way of testing this. Clients use in-memory databases
well, you can test it in other ways tbh

**bridge-bot** 13:54
<vdWijden> re: **@FunnyGiulio**
> what I would do is put 7954, test and drop it later like we do almost in any hard fork
But this is something we should not do.

**bridge-bot** 13:54
<FunnyGiulio> in your case, you would fill pebbleDB with random data, then query a random 48KB val

**bridge-bot** 13:55
<FunnyGiulio> re: **@vdWijden**
> But this is something we should not do.
I am just weighing our options. would you prefer doing nothing? (the answer can very well be yes, it would be totally understandable)

**bridge-bot** 13:55
<FunnyGiulio> I think it is clear 7907 won't make it. even if reduced

**bridge-bot** 13:56
<ben_a_adams> Is a while till fork; do we need the exact pricings now? (for 7907)

**bridge-bot** 13:56
<FunnyGiulio> re: **@ben_a_adams**
> Is a while till fork; do we need the exact pricings now?
for what?

**bridge-bot** 13:57
<FunnyGiulio> re: **@ben_a_adams**
> Is a while till fork; do we need the exact pricings now? (for 7907)
Probably yes if we want to freeze it

**bridge-bot** 14:06
<adietrichs> re: **@vdWijden**
> But this is something we should not do.
I mean with conservative numbers (32KB) it seems okay to do in this case

**bridge-bot** 14:06
<adietrichs> as a compromise

**bridge-bot** 14:07
<adietrichs> given that we are very optimistic that we would be able to ship it in that form, even though we are making the decision lacking proper data support

**bridge-bot** 14:07
<lightclient> Sorry I haven’t worked that much on 7907, i honestly have had some other projects I have been working on that have taken my attention.

I’ve been pushing for 7907 because it’s something I think is really important for developers. I’m honestly surprised there is so much push back. I was hoping people would be excited about a sound solution to this problem which has plagued ethereum for many years. Yeah bumping to 48k is easier in some ways but we still need to make sure it’s safe and that work has yet to be done. 

We can hypothesize about the effects all day, but we will eventually need to benchmark and test these things. I understand everyone is busy and it’s not so easy to drop everything and do it. I wish I had more time right now to work on it, but honestly people seem pretty against the idea regardless of the results of some benchmarks and I honestly don’t want to pull a bunch of late nights to try and get this through when the odds seems quite low.

As I’ve said before, glamsterdam is going to be very full of features and this is a good opportunity to do the work for 7907. Yeah it’s not as ready as some of the EIPs, but that’s why (I thought) we decided to put it into devnet-2. It solves a problem that is very important and sometimes we just need to put it in the spec and make it a goal for us to solve the problems. I feel like instead we trying to find the quickest wins everywhere. This strategy is fine in some instances, but for 7907 I think dynamically pricing code loads is the right thing to do and it is neither unsolvable nor particularly difficult to achieve. We just need to commit to doing it

**bridge-bot** 14:08
<FunnyGiulio> re: **@adietrichs**
> I mean with conservative numbers (32KB) it seems okay to do in this case
I will update my EIP then and we can discuss it tmrw (32KB)

**sky.cactus** 14:33
This channel is currently bridged to Discord as gas-limit-testing, but conversations lately seem to be branching out into more broad ACD type discussions.  Is this just an accident, or should the Discord channel be renamed?

**bridge-bot** 14:34
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <sky.cactus> This channel is currently bridged to Discord as gas-limit-testing, but conversations lately seem to be branching out into more broad ACD type discussions.  Is this just an accident, or should the Discord channel be renamed?
Accident. I just made the mistake to name 7907 and conversation ensued

**bridge-bot** 15:20
<gakonst> On my end: I don’t really mind which proposal goes in. But something must go in. We’ll do whatever, and make sure it gets done excellently and on time. Just align on getting something in; eth/acc is nothing w/o being able to lift up the bytecode size limit.

**bridge-bot** 15:28
<FunnyGiulio> If we reduce tx gas limit to 10M, we also can do 48ish kb code size anyways

**bridge-bot** 15:29
<gakonst> 32KB is better than 24KB. 48KB is better, but it’s worse if it can’t get in for any reason. So I’ll happily take anything over nothing.

**bridge-bot** 18:30
<FunnyGiulio> Is it fair to say that Fulu's headliner is PeerDas and Osaka is "unblocking the L1"?

**bridge-bot** 18:31
<FunnyGiulio> (Maybe better asked in ACD chat)

**bridge-bot** 18:52
<notnotstorm_p> probably yes and probably yes


### 2025-06-19

**bridge-bot** 07:41
<yperbasis> What happened to the perfnet dashboard? Recently (yesterday) performance of most clients (except for "nethermind-modexp") went through the roof. E.g. `EcAddMarius1` for erigon went from about 60 MGas/s to about 1000 MGas/s.

**bridge-bot** 07:43
<KamilChNethermind> Trying to fix it now - tbh not sure what happened - maybe we didn't noticed we are lightning fast already? :D

**bridge-bot** 07:44
<KamilChNethermind> We fixed 2 issues yesterday which were causing from time to time that new changes weren't pulled properly and I guess one of the commits broken something but it is not clear yet which one so going through logs but are very verbose

**bridge-bot** 09:05
<KamilChNethermind> OK think I got it - was my small mistake while adding nethermind with repriced modexp which caused a domino effect. next iteration should work fine so please do not look at results from last ~20h.

**bridge-bot** 09:07
<vdWijden> @KamilChNethermind do you think we could have a dashboard for post-fusaka? To see the difference that the repricing makes? (Or just run the tests, I would like to double check that the repricing gets us safely to 100m for the modexp)

**bridge-bot** 09:09
<KamilChNethermind> re: **@vdWijden**
> @KamilChNethermind do you think we could have a dashboard for post-fusaka? To see the difference that the repricing makes? (Or just run the tests, I would like to double check that the repricing gets us safely to 100m for the modexp)
We can do it two ways:
1. Prepare a "proper" fusaka-performance branches - a bit more work here as we have some smaller issues which we need to tackle anyways but won't be super fast
2. Hacky way as @marcin_d_s did - custom branch which applies repricing now so we can check the outcome.

TBH the sooner we will make it the better as yesterday Marcin mentioned that there is some chance that it may still not cover all the paths properly but it may be then more about client improvements rather EIP repricing further.

**bridge-bot** 09:30
<amezianehamlat> 2. with a hacky way to apply new repricing seems reasonable to me, with pawel's update : https://github.com/ethereum/EIPs/pull/9855/files

**bridge-bot** 09:46
<KamilChNethermind> @FunnyGiulio <@583892532644151312> 

When trying to start erigon perf image getting

fatal error: concurrent map writes

goroutine 61 [running]:
github.com/docker/compose/v2/pkg/compose.(*composeService).pullRequiredImages.func1.1()
        github.com/docker/compose/v2/pkg/compose/pull.go:328 +0x236
golang.org/x/sync/errgroup.(*Group).Go.func1()
        golang.org/x/sync@v0.13.0/errgroup/errgroup.go:79 +0x50
created by golang.org/x/sync/errgroup.(*Group).Go in goroutine 60
        golang.org/x/sync@v0.13.0/errgroup/errgroup.go:76 +0x96

**bridge-bot** 09:48
<KamilChNethermind> Full stacktrace
[attachment: erigon.txt]

**bridge-bot** 09:55
<FunnyGiulio> This is a docker bug

**bridge-bot** 09:55
<FunnyGiulio> Try pulling again

**bridge-bot** 09:56
<FunnyGiulio> There is a race in docker afais


### 2025-06-20

**bridge-bot** 08:25
<KamilChNethermind> We had another issue in our scripts and now is solved so data should appear on dashboard soon.

**bridge-bot** 18:04
<KamilChNethermind> Need to verify once more some data but this is roughly how repricing affect performance of current modexp scenarios - quite significant difference :)

This is only for nethermind - if any other client wants to do that need to make a "dummy enable" of repricing EIP for Dencun hardfork and provide branch so we can try it out
[attachment: file_51.jpg]

**bridge-bot** 18:06
<KamilChNethermind> Slowest at around 92 for now for Nethermind

**bridge-bot** 18:29
<notnotstorm_p> re: **@KamilChNethermind**
> Need to verify once more some data but this is roughly how repricing affect performance of current modexp scenarios - quite significant difference :)

This is only for nethermind - if any other client wants to do that need to make a "dummy enable" of repricing EIP for Dencun hardfork and provide branch so we can try it out
can you explain how to interpret the columns of this table

**bridge-bot** 18:30
<KamilChNethermind> This is comparison of "slowest vs fastest" and filtered out default "nethermind" vs adjusted "nethermind-modexp"
Whatever is on a left side of table is "slower" and on right side is "faster" and last column shows ratio

**bridge-bot** 18:30
<KamilChNethermind> So for example slowest Modexp for nethermind was on 23 (before recent improvements which bumps it to around 30) vs 92 after improvement so around 3x better

**bridge-bot** 18:32
<KamilChNethermind> And there are scenarios (like very first row) which improves over 27 times (but this doesn't take into account some other improvements made by nethermind that's why i need to fix nethermind data a bit better).

General goal was to check what is the slowest scenario now for nethermind after repricing - and seems like for now is 92 mgas/s

**bridge-bot** 18:32
<notnotstorm_p> so the column labeled "Max value" is just the benchmarks under the new pricing model, it's not taking the max across multiple conditions?

**bridge-bot** 18:32
<KamilChNethermind> Yes - sory, this is misleading :)

**bridge-bot** 18:33
<KamilChNethermind> Will rename

**bridge-bot** 18:33
<notnotstorm_p> ok awesome. looks really impressive

**bridge-bot** 18:33
<KamilChNethermind> So you can treat it as "slowest on nethermind default vs slowest on nethermind repriced"

**bridge-bot** 18:34
<KamilChNethermind> We have also way too much modexp scenarios :D Next week with Marcin we will go through them and will reduce amount to speed up testing as quite a few of them are doing likely similar things with just slightly different params.


### 2025-06-23

**bridge-bot** 09:31
<yperbasis> re: **@KamilChNethermind**
> Need to verify once more some data but this is roughly how repricing affect performance of current modexp scenarios - quite significant difference :)

This is only for nethermind - if any other client wants to do that need to make a "dummy enable" of repricing EIP for Dencun hardfork and provide branch so we can try it out
Do you want the expmod repricing to be enabled from Dencun or from Pectra? Which does the perfnet use?

**bridge-bot** 10:00
<KamilChNethermind> re: **@yperbasis**
> Do you want the expmod repricing to be enabled from Dencun or from Pectra? Which does the perfnet use?
Perfnet is on pectra.
opCodes is a Dencun spec As is a bit old and we are working to adjust it - so for benchmarks on Dencun

**bridge-bot** 10:26
<yperbasis> OK, I've enabled EIP-7823 & EIP-7883 for Dencun & Pectra in branch `performance-modexp` of Erigon. cc <@976542403269910539> @mlnfltv

**bridge-bot** 10:39
<KamilChNethermind> <@583892532644151312> can you build docker image out of that?

**bridge-bot** 10:39
<KamilChNethermind> And push to your docker repository?

**bridge-bot** 10:45
<somnergy> re: **@KamilChNethermind**
> And push to your docker repository?
Build initiated, would be available in 15 minutes

**bridge-bot** 11:29
<somnergy> re: **@somnergy**
> Build initiated, would be available in 15 minutes
https://hub.docker.com/layers/erigontech/erigon/performance-modexp/images/sha256-419079a454e54d33749e72764790abef476c1991a25bfc6e6bf0d8ecd1891775

**bridge-bot** 14:52
<lrozmej> Should we also benchmark on ARM and not only on x86?

**bridge-bot** 15:07
<notnotstorm_p> re: **@lrozmej**
> Should we also benchmark on ARM and not only on x86?
sounds nice. is there reason to believe it could be a lot different?

**bridge-bot** 15:11
<lrozmej> Different instruction set and architecture


### 2025-06-24

**bridge-bot** 07:27
<vdWijden> How do y'all feel about adding a unified metric to the engine API (like we have for getBlobsV2 now) that measures the execution time for NewPL and FCU.
I would propose
`engine/newpayload/process` and `engine/forkchoiceupdated/process` for the time it takes these methods to process a block (excluding JSON marshaling, block reconstruction) cc @lightclient @lrozmej

**bridge-bot** 07:44
<lrozmej> re: **@vdWijden**
> How do y'all feel about adding a unified metric to the engine API (like we have for getBlobsV2 now) that measures the execution time for NewPL and FCU.
I would propose
engine/newpayload/process and engine/forkchoiceupdated/process for the time it takes these methods to process a block (excluding JSON marshaling, block reconstruction) cc @lightclient @lrozmej
well easy to say but:
- How this metric should behave on bulk new payloads (which do happen)
- Why exclude JSON marshaling and block reconstruction? JSON and RLP deserialization are a part of block processing to some extent.

**bridge-bot** 07:44
<lrozmej> This is why the extenral in-between proxy tool was created to measure this reliably

**bridge-bot** 07:45
<lrozmej> as it is easy to compare apples to oranges

**bridge-bot** 07:46
<parithoshj> We have this tool that we wanted to add more capabilities to, one could be metrics

https://github.com/ethpandaops/rpc-snooper

**bridge-bot** 09:13
<KamilChNethermind> This is the one made by Dmytro for rpc proxy with metrics - so either we can expand that or move some logic to share in both
https://github.com/NethermindEth/jrpc-interceptor

**bridge-bot** 09:13
<KamilChNethermind> Both written in GO as I can see

**bridge-bot** 09:29
<parithoshj> re: **@KamilChNethermind**
> Both written in GO as I can see
Time for a merge :D

**bridge-bot** 11:00
<ben_a_adams> Note: example from other ecosystems 60M block; 1.4M tx cap https://www.helius.dev/blog/agave-v22-update--all-you-need-to-know
[attachment: file_52.jpg]

**bridge-bot** 11:04
<fede_intern> hi, i'm pretty new to the chat, is there any other similar repo like this one https://github.com/NethermindEth/gas-benchmarks/?

**bridge-bot** 11:07
<fede_intern> we are merging most of our performance related PRs and we started yesterday working on a new database and we want to have a standard suite of performance benchmarks. is there any other similar repo to the one created by nethermind?

**bridge-bot** 11:17
<KamilChNethermind> Above one is most heavily used right now but there is also EEST zkevm benchmarks.

Short/mid term we agreed on standardizing everything in a EEST format so all the tests from gas-benchmarks repo will be moved to EEST with all our dashboards etc.

Feel free if you want to push a PR to gas-benchmarks to add Ethrex support so then it will be automatically propagated to our infra and and tested well.
We have all EL clients here and example of how Nimbus did great job pushing support for it very swiftly and worked after first commit: https://github.com/NethermindEth/gas-benchmarks/pull/27

**bridge-bot** 12:03
<amezianehamlat> @KamilChNethermind How do we plan to test new princing on ModExp as it should be triggered for Fusaka ? I mean, is it triggered by the test or we need to make it available for current fork, like change the code to make it available for current fork ?

**bridge-bot** 12:06
<KamilChNethermind> What we did in nethermind and Erigon already preapred also is we enaled Modexp EIP On Dencun on custom branch - will add Erigon today to verify if it works fine but this is thet fastest way for now to check it performance wise

**bridge-bot** 12:07
<KamilChNethermind> Functional tests to ensure same pricing will be covered in EEST

**bridge-bot** 13:34
<amezianehamlat> re: **@KamilChNethermind**
> What we did in nethermind and Erigon already preapred also is we enaled Modexp EIP On Dencun on custom branch - will add Erigon today to verify if it works fine but this is thet fastest way for now to check it performance wise
I just pushed the new modexp pricing for cancun (that is scheduled for Fusaka) to besu performance branch as well, if you can integrate it in the next run

**bridge-bot** 14:47
<KamilChNethermind> Spent some time reviving warmup as wasn't good enough last time I approached it but now made a proper experiment with nethermind besu and reth as representatives. Very dummy results but showing how much does it affect performance of clients when I isolated only one scenario (Origin).

When running multiple tests at once results are not as clear but when only executing one we were veery surprised.

This kind of result still makes me a bit unsure but results are very accurate with expectations - just way above expectations in terms of poor perf without warming for Nethermind.
[attachment: file_53.jpg]

**bridge-bot** 14:52
<KamilChNethermind> Doing another one now on all clients on Coinbase to see if results will be similar

**bridge-bot** 15:43
<fede_intern> re: **@KamilChNethermind**
> Spent some time reviving warmup as wasn't good enough last time I approached it but now made a proper experiment with nethermind besu and reth as representatives. Very dummy results but showing how much does it affect performance of clients when I isolated only one scenario (Origin).

When running multiple tests at once results are not as clear but when only executing one we were veery surprised.

This kind of result still makes me a bit unsure but results are very accurate with expectations - just way above expectations in terms of poor perf without warming for Nethermind.
do you have the code to replicate this? thanks!

**bridge-bot** 15:43
<KamilChNethermind> re: **@fede_intern**
> do you have the code to replicate this? thanks!
This expeirment is in gas-benchmarks on branch "feat/add-scenarios-warmup-single-file-mode" where I added filtering of scenarios + warmingu up configurable

**bridge-bot** 15:44
<fede_intern> thanks!

**bridge-bot** 15:44
<fede_intern> great work by the way, the repo is very cool

**bridge-bot** 15:48
<KamilChNethermind> Similar test now without vs Single Warmup on CoinBase
[attachment: file_54.jpg]

**bridge-bot** 15:52
<KamilChNethermind> BTW - wanted to learn about readiness of each EL for 45Mgas limit.

in nethermind we fight with some regressions now but probably release will be ready by the end of this week with 45MGas default. What about the others?
@amezianehamlat @FunnyGiulio @vdWijden @shekhirin

**bridge-bot** 16:00
<vdWijden> We will have out a release this week with 45M

**bridge-bot** 16:01
<amezianehamlat> re: **@KamilChNethermind**
> BTW - wanted to learn about readiness of each EL for 45Mgas limit.

in nethermind we fight with some regressions now but probably release will be ready by the end of this week with 45MGas default. What about the others?
@amezianehamlat @FunnyGiulio @vdWijden @shekhirin
Already merged into main on besu side just after Interop

**bridge-bot** 16:01
<KamilChNethermind> re: **@amezianehamlat**
> Already merged into main on besu side just after Interop
What about release with it? :)

**bridge-bot** 16:02
<KamilChNethermind> Hopefully - with all of the recent great performance fixes

**bridge-bot** 17:11
<amezianehamlat> re: **@KamilChNethermind**
> What about release with it? :)
Not released yet, it should be in the next few days, I will update here.


### 2025-06-25

**bridge-bot** 05:39
<KamilChNethermind> @amezianehamlat 
Besu definitely better after repricing :)

Can you make separate branch with repricing? Like performance-modexp?

So we will prepare two dashboards - one running Pectra Spec, one running Fusaka spec.
[attachment: file_55.jpg]

**bridge-bot** 05:41
<KamilChNethermind> But what worries me that even after repricing there is scenario which performs at 32 MGas/s. And it is not the one we expected to be the slowest (Pawel4 which theoretically makes worst case after repricing).

**bridge-bot** 05:42
<KamilChNethermind> Today will merge warming PR so we will see warm results so may affect Besu

**bridge-bot** 07:24
<amezianehamlat> re: **@KamilChNethermind**
> @amezianehamlat 
Besu definitely better after repricing :)

Can you make separate branch with repricing? Like performance-modexp?

So we will prepare two dashboards - one running Pectra Spec, one running Fusaka spec.
Will do this morning, thanks for the update

**bridge-bot** 07:46
<amezianehamlat> So, now we have the performance branch without the new pricing on modexp and performance-modexp branch with new pricing on modexp forced for Cancun

**bridge-bot** 07:48
<KamilChNethermind> Great! Thank you!

@vdWijden @gakonst @shekhirin Can you do the same as above?

**bridge-bot** 08:09
<vdWijden> Our master branch has fusaka repricing in already

**bridge-bot** 08:18
<KamilChNethermind> re: **@vdWijden**
> Our master branch has fusaka repricing in already
For the sake of gas-benchmarks testing and verification we need it to be enabled on Dencun so we can test it in isolation on separate machine

**bridge-bot** 08:25
<vdWijden> On cancun or on prague?

**bridge-bot** 08:26
<vdWijden> https://github.com/ethereum/go-ethereum/tree/performance-modexp

**bridge-bot** 08:26
<vdWijden> (enabled it on both)

**bridge-bot** 08:26
<KamilChNethermind> Cancun - we have some things to be worked out still in our test and stuck on cancun for now - but not affecting anything as there was no major repricing in prague

**bridge-bot** 08:27
<KamilChNethermind> Thank you!

**bridge-bot** 09:06
<KamilChNethermind> So for now I have:
Nethermind: performance-repriced
Geth: performance-modexp
Besu: performance-modexp
Erigon: performance-modexp
Reth: missing for now

Will create a separate Dashboard on Performance directory which will use above ones and only trigger modexp scenarios - so we can observe and in case of any EIP adjustments make sure to push your changes also in there.

mid-term will transition it into "Fusaka-enabled" mode but we need probably to first figure it out with EEST integration as will be two things at once rather than doing that custom way on our end

**bridge-bot** 09:12
<KamilChNethermind> @shekhirin If you can stick to the naming used by geth/besu/erigon it will be automatically done for you as I presumed you will use same one ;D If not will make adjustments

**bridge-bot** 09:26
<KamilChNethermind> Hi @chiragparmarme Can you create a NimbusEL version of branch called "performance-modexp" which will have modexp repricing enabled on Cancun fork?

**bridge-bot** 10:14
<amezianehamlat> @vdWijden related to the Ec Add use case you shared, could you confirm that it is related to the EC Points below ?
```

Point 1 (1581d9d4d7eb0e3cdc75739f7098479097d579573f23e70b07cbd40a5d97bbc1, 18da69b1d2cb7b89fdb3bba2524bf135453ce828faea190d8f4d48d572cbe3fe)
Point 2 (2034b5942fbdd612f2553a9fd9fa5eb4c3e5ce6a34ed100f62de0e380f4e67f8, 016027893e1f5082bdc48651667776e2b1e32a85edd33ff430eef15e8e68b3d4)
```

When I added logs in Nethermind benchmark that was running this use case, I saw different values for the EccAdd precmpile inputs, but maybe I'm missing something

**bridge-bot** 10:15
<vdWijden> The test continuously overwrites the first point with the result, thus the input of the precompile is different every call.
e.g. add(1,2), add(3,2), add(5,2) etc

**bridge-bot** 10:20
<amezianehamlat> re: **@vdWijden**
> The test continuously overwrites the first point with the result, thus the input of the precompile is different every call.
e.g. add(1,2), add(3,2), add(5,2) etc
I need to double check but from the inputs I gathered the second point was the same for few calls. Below is the input of the 3 EccAdd calls, the second point didn't change
```

1f69350cfea1bdf51ecec3a0bdf57732411418502904eb86c10901af310b9ca0291547261fc8bbcf961534f3f3d282d4ab3bfa0b9f3b5ecb3e575d42fd13e25c
2034b5942fbdd612f2553a9fd9fa5eb4c3e5ce6a34ed100f62de0e380f4e67f8016027893e1f5082bdc48651667776e2b1e32a85edd33ff430eef15e8e68b3d4

03adc0948243eac87e40fd1d4a3b5693c651abd30a88b93f3dbe3f571791c4120e9f7fa4c9ae503399c7a4f0ee0e91961b759d94e49c8ea0d04b448dbc6f3d16
2034b5942fbdd612f2553a9fd9fa5eb4c3e5ce6a34ed100f62de0e380f4e67f8016027893e1f5082bdc48651667776e2b1e32a85edd33ff430eef15e8e68b3d4

012b7638324563dc328b870d414807ed27426354bc83f22c42690f717ae7137e19dffc74cd0183d631cb39f5f58d2846744119913519373ebb95f2654a989390
2034b5942fbdd612f2553a9fd9fa5eb4c3e5ce6a34ed100f62de0e380f4e67f8016027893e1f5082bdc48651667776e2b1e32a85edd33ff430eef15e8e68b3d4```

**bridge-bot** 10:21
<vdWijden> Yep, 03a is the result of the first addition, 012 is the result of the second addition

**bridge-bot** 10:21
<KamilChNethermind> I think @marcin_d_s did some improvement to that case to make it 5% worse by making more performant loop in C# code when egenrating scenario

**bridge-bot** 10:21
<vdWijden> The second parameter stays the same

**bridge-bot** 10:21
<KamilChNethermind> It is called ECAddMarius1Flat or sth

**bridge-bot** 10:22
<amezianehamlat> re: **@vdWijden**
> The second parameter stays the same
I just noticed that we're saying the same 👍

**bridge-bot** 10:50
<marcin_d_s> EcAddMarius1Flat is doing the same calcs as EcAddMarius1, it just saves on JUMPs (doing 1000 iterations as a flat code and then jump instead of jumping in every iteration)

**bridge-bot** 10:51
<marcin_d_s> jump costs 8 and EcAdd costs 150 so it is saving ~5%

**bridge-bot** 10:58
<vdWijden> If you unroll the loop, you could set the out offset for every other call to 64, so you overwrite the second parameter. This will stop any cpu/branch prediction of the unmarshaling of the second argument

**bridge-bot** 12:12
<marcin_d_s> We have first results from branches with repricing

**bridge-bot** 12:12
<marcin_d_s> Geth - worst case at 23.8
[attachment: file_56.jpg]

**bridge-bot** 12:13
<marcin_d_s> Erigon - 26.3
[attachment: file_57.jpg]

**bridge-bot** 12:13
<vdWijden> Uff

**bridge-bot** 12:13
<marcin_d_s> Besu - 47.3
[attachment: file_58.jpg]

**bridge-bot** 12:14
<marcin_d_s> Neth - 81.8
[attachment: file_59.jpg]

**bridge-bot** 12:14
<vdWijden> What are the worst cases doing?

**bridge-bot** 12:15
<marcin_d_s> Pawel4 is a scenario with base equal 32bytes and exponent 96bit, cost is slightly above 500 (new minimal value)

**bridge-bot** 12:15
<marcin_d_s> 677 (it's old price, before repricing) is base/modulo 32bytes and exp 128bit

**bridge-bot** 12:17
<marcin_d_s> hmm but actually the price will be the same, as this scenario is not repriced (base 32bytes so no price increase, exp below 32bytes so no increase as well, overall cost >500 so not triggered by new minimum)

**bridge-bot** 12:18
<marcin_d_s> 1360 is base/modulo 32bytes and exp 256bit

**bridge-bot** 12:19
<marcin_d_s> exp 256bit (32bytes) is the max value which is not repriced. Above 256bit there is 2x increase for exp

**bridge-bot** 12:24
<amezianehamlat> re: **@marcin_d_s**
> Besu - 47.3
Are these results with the new warmup that Kamil talked about or not ?

**bridge-bot** 12:25
<marcin_d_s> Summarizing, we already covered test case scenarios (base/modulo below 32bytes is priced as 32byte, min price is increased from 200 to 500 which is covering cheap underperforming scenarios, there is also a cost increase for base/modulo/exp above 32bytes which are not commonly used).
New worst cases (including 1360 scenario which is a common case) are performing similar. Now the question is - if Geth and Erigon are able (or at least wants to try) improve modexp libraries? If so, would be great to make an attempt. Otherwise, we need to increase the prices even more. As edge-cases are already covered, it would require general cost increase, without aiming any specific scenarios

**bridge-bot** 12:28
<marcin_d_s> I think it already has new warmup. Machine with standard branches has for sure, this one has it too, right @KamilChNethermind ?

**bridge-bot** 12:28
<KamilChNethermind> re: **@marcin_d_s**
> I think it already has new warmup. Machine with standard branches has for sure, this one has it too, right @KamilChNethermind ?
Yes

**bridge-bot** 12:29
<notnotstorm_p> re: **@marcin_d_s**
> Summarizing, we already covered test case scenarios (base/modulo below 32bytes is priced as 32byte, min price is increased from 200 to 500 which is covering cheap underperforming scenarios, there is also a cost increase for base/modulo/exp above 32bytes which are not commonly used).
New worst cases (including 1360 scenario which is a common case) are performing similar. Now the question is - if Geth and Erigon are able (or at least wants to try) improve modexp libraries? If so, would be great to make an attempt. Otherwise, we need to increase the prices even more. As edge-cases are already covered, it would require general cost increase, without aiming any specific scenarios
even for neth + besu it seems like some of the modexp cases remain underpriced in fusaka

**bridge-bot** 12:29
<notnotstorm_p> re: **@marcin_d_s**
> Summarizing, we already covered test case scenarios (base/modulo below 32bytes is priced as 32byte, min price is increased from 200 to 500 which is covering cheap underperforming scenarios, there is also a cost increase for base/modulo/exp above 32bytes which are not commonly used).
New worst cases (including 1360 scenario which is a common case) are performing similar. Now the question is - if Geth and Erigon are able (or at least wants to try) improve modexp libraries? If so, would be great to make an attempt. Otherwise, we need to increase the prices even more. As edge-cases are already covered, it would require general cost increase, without aiming any specific scenarios
(awesome data btw)

**bridge-bot** 12:32
<KamilChNethermind> re: **@notnotstorm_p**
> even for neth + besu it seems like some of the modexp cases remain underpriced in fusaka
IMO at least 60Mgas/s should be there after Fusaka - but seems like we can tackle that not only from a pricing perspective but also from pure engineering side to see if there are some better ways handling that in ELs.

But also kind of agree that we could affect it a bit more from pricing standpoint - eventually with constant gas limit increases we have in plans it will become our bottleneck in a year or so again - so maybe better to revise it once more a bit and see if we can make it at least 100MGas/s+ not to be bothered with that as a threat anytime soon.

**bridge-bot** 12:33
<KamilChNethermind> But first things first - would love to hear from Geth/Erigon/Besu if there are any chances they can see on their end to bump the numbers a bit from some code optimization perspective + maybe lib changes to make it better.

Extra outcome from that - maybe we will make 60MGas limit prior fusaka safe enough

**bridge-bot** 12:35
<parithoshj> I think post fusaka we need to be sure we can get to 100M, so yeah we'd need to hear from the teams by end of the week if we need to reprice or if we can get by with optimisations. Lets say ACDT monday is the deadline for the decision? that way changes can still make it to the devnet-3 scope

**bridge-bot** 12:36
<FunnyGiulio> i dont think you can ever set an hard deadline if you want it by Fusaka unless you are fine not getting to 100M

**bridge-bot** 12:36
<marcin_d_s> re: **@notnotstorm_p**
> even for neth + besu it seems like some of the modexp cases remain underpriced in fusaka
All edge-cases are already covered, now we can only change the general pricing, for all cases, including common ones. In the modexp pricing formula, at the very end result is divided by 3. We can easily achieve +50% in prices by changing the variable from 3 to 2, or potentially 200% increase by changing it to 1

**bridge-bot** 12:37
<parithoshj> re: **@FunnyGiulio**
> i dont think you can ever set an hard deadline if you want it by Fusaka unless you are fine not getting to 100M
ah i mean the evaluation, not the result - i.e if it looks like there are possible optimisation paths to take or if its clear there's no safe way forward

**bridge-bot** 12:39
<vdWijden> re: **@KamilChNethermind**
> But first things first - would love to hear from Geth/Erigon/Besu if there are any chances they can see on their end to bump the numbers a bit from some code optimization perspective + maybe lib changes to make it better.

Extra outcome from that - maybe we will make 60MGas limit prior fusaka safe enough
We're using go's standard library, so we would need to ship updates to go std lib in order to change the algorithm to something closer to gmp

**bridge-bot** 12:40
<marcin_d_s> From strategic point of view, we have modexp heavily underpriced, then ecadd/ecmul/ecpairing/ecrecover with potential of 50-60Mgas/s and then we ale close to 80-100 with other opcodes/precompiles.
So IMO we should aim in having modexp after repricing at least at the performance level of reth and nethermind. If other clients are not able to achieve at least 80-90, we shouldn't go with 30, 40 or even 60 as it will require another repricing soon

**bridge-bot** 12:42
<KamilChNethermind> re: **@marcin_d_s**
> From strategic point of view, we have modexp heavily underpriced, then ecadd/ecmul/ecpairing/ecrecover with potential of 50-60Mgas/s and then we ale close to 80-100 with other opcodes/precompiles.
So IMO we should aim in having modexp after repricing at least at the performance level of reth and nethermind. If other clients are not able to achieve at least 80-90, we shouldn't go with 30, 40 or even 60 as it will require another repricing soon
Marcin I recall that current repricing affects mostly edge cases and in total it was around 1,4% of all modexp usages.
Changing the formula to not be divided by 3 but by 2 will affect basically each modexp use case, right?

**bridge-bot** 12:42
<notnotstorm_p> re: **@marcin_d_s**
> All edge-cases are already covered, now we can only change the general pricing, for all cases, including common ones. In the modexp pricing formula, at the very end result is divided by 3. We can easily achieve +50% in prices by changing the variable from 3 to 2, or potentially 200% increase by changing it to 1
it's also possible to modify the pricing formula itself rather than just the parameters in the formula

the slow modexp edge cases...what do they all share in common?

**bridge-bot** 12:43
<marcin_d_s> Kamil this small % was about cases with base/modulo/exp above 32bytes. Cases with cost 200 are common and it will be affected by increasing to 500

**bridge-bot** 12:48
<KamilChNethermind> re: **@notnotstorm_p**
> it's also possible to modify the pricing formula itself rather than just the parameters in the formula

the slow modexp edge cases...what do they all share in common?
Question is if we really feel like formula is bad or we are too conservative with repricings.

**bridge-bot** 12:49
<KamilChNethermind> But also if there is a 3-4x difference between clients it should be tackled at first place

**bridge-bot** 12:51
<marcin_d_s> re: **@notnotstorm_p**
> it's also possible to modify the pricing formula itself rather than just the parameters in the formula

the slow modexp edge cases...what do they all share in common?
Modexp pricing formula has 2 main parts - base/modulo and exp. Edge cases are the ones with one part cheap and the other expensive. With current pricing it is possible to craft a scenario with base 8bytes and exponent 648bit which costs only 215 gas, or base 8bytes and exp 896bit with cost 298 gas.
All of it is a theoretical edge-case, as commonly are used only cases with 32byte base/modulo and exp lower than 256bit (with cost 200 or about 1360).
What we did, is:
1) increased min price from 200 to 500 as common cases with cost 200 were underperforming
2) if base/modulo is smaller than 32bytes, we are calculating it as it will be 32bytes. We are eliminating underpriced cases with minimal base and superlarge exp
3) increasing cost significantly if base/modulo/exp is bigger than 32bytes (which is not commonly used)

**bridge-bot** 12:53
<marcin_d_s> What I see as one more potential small change with big impact is this:
> In the modexp pricing formula, at the very end result is divided by 3. We can easily achieve +50% in prices by changing the variable from 3 to 2, or potentially 200% increase by changing it to 1 (not dividing at all)

**bridge-bot** 12:56
<marcin_d_s> There are 2 groups of common cases:
1) with base/modulo/exp equal 32bytes, but actually small exp - cost 200. Will be affected by repricing to 500
2) with base/modulo/exp equal 32bytes - cost about 1360 (depending on exact bit length of exp). Not affected by repricing.

The second group is performing above 90 in neth/reth and below 45 in geth/erigon.

**bridge-bot** 13:07
<marcin_d_s> After 7883 in current version worst performing are cases with base/modulo equal 32bytes and exponent between 96 and 256 bit (lower costs below 500 so are covered by min price, higher are covered by cost increase for size above 32bytes)

**bridge-bot** 13:11
<rkrasiuk> re: **@KamilChNethermind**
> So for now I have:
Nethermind: performance-repriced
Geth: performance-modexp
Besu: performance-modexp
Erigon: performance-modexp
Reth: missing for now

Will create a separate Dashboard on Performance directory which will use above ones and only trigger modexp scenarios - so we can observe and in case of any EIP adjustments make sure to push your changes also in there.

mid-term will transition it into "Fusaka-enabled" mode but we need probably to first figure it out with EEST integration as will be two things at once rather than doing that custom way on our end
done, branch `performance-modexp`

**bridge-bot** 13:19
<marcin_d_s> re: **@marcin_d_s**
> What I see as one more potential small change with big impact is this:
> In the modexp pricing formula, at the very end result is divided by 3. We can easily achieve +50% in prices by changing the variable from 3 to 2, or potentially 200% increase by changing it to 1 (not dividing at all)
With current libraries changing variable from 3 to 2 will not be enough, as worst cases will perform at about 42 instead of 28. So fine for going to 100M, but not higher than 120-130M. If we skip dividing at all, then we are about 80 MGas/s.
The disadvantage is that it will mean for common cases to cost 3x (4080 instead of 1360).
But we will be able to forget about modexp for years :D

**bridge-bot** 13:21
<chiragparmarme> re: **@KamilChNethermind**
> Hi @chiragparmarme Can you create a NimbusEL version of branch called "performance-modexp" which will have modexp repricing enabled on Cancun fork?
Yessir

**bridge-bot** 13:41
<marcin_d_s> It is performance of Geth excluding Modexp. As you can see, if we reprice Modexp in Fusaka and ecadd/ecpairing/ecmul/ecrecover in future (Glamsterdam?), we will be at 75MGas/s.
So IMO we need to improve libraries/increase pricing/both to have modexp above 75 in Geth.
In other clients it looks similar (with individual blockers - Blake2 for Reth, Address and Caller for Erigon, Keccak and a few more for Besu)
[attachment: file_60.jpg]

**bridge-bot** 13:45
<notnotstorm_p> re: **@vdWijden**
> We're using go's standard library, so we would need to ship updates to go std lib in order to change the algorithm to something closer to gmp
@FunnyGiulio mentioned exploring a GMP adapter that erigon and geth could share

what do you think about that?

**bridge-bot** 13:45
<notnotstorm_p> merging significant upstream changes to go's std seams unlikely before fusaka

**bridge-bot** 13:47
<CPerezz> re: **@vdWijden**
> We're using go's standard library, so we would need to ship updates to go std lib in order to change the algorithm to something closer to gmp
Check our discord. I already told Felix I optimized your worst cases 2.5x and the solution could even avoid forking go stdlib

**bridge-bot** 13:48
<marcin_d_s> Potential next steps - after modexp/ecrecover/bn254, reprice Blake2 and Keccak and we are flying at 120 MGas/s and hitting 300M as expected in Berlinterop opening ;)
[attachment: file_61.jpg]

**bridge-bot** 13:48
<CPerezz> re: **@CPerezz**
> Check our discord. I already told Felix I optimized your worst cases 2.5x and the solution could even avoid forking go stdlib
LMK if there's interest. The fork is just to showcase it: https://github.com/CPerezz/go/commit/dba388691d6bca664a5d365f6c0bdbb1955af5a6

**.fjl** 14:32
Hey <@703742742135570499> we will check out your implementation soon!

**bridge-bot** 14:36
<CPerezz> re: **@gas_limit_testing_bot**
> <.fjl> Hey @cperezz.eth we will check out your implementation soon!
No rush at all. Was just for Marius to be aware there's a fix 🙂

**bridge-bot** 15:52
<amezianehamlat> re: **@vdWijden**
> The test continuously overwrites the first point with the result, thus the input of the precompile is different every call.
e.g. add(1,2), add(3,2), add(5,2) etc
@vdWijden What makes this case a worst case scenario ?

**bridge-bot** 15:55
<vdWijden> re: **@amezianehamlat**
> @vdWijden What makes this case a worst case scenario ?
You can't cache it. The input points itself are purely random, not any sophisticated math behind it to optimize the runtime. You might be able to make it a bit worse

**bridge-bot** 15:56
<amezianehamlat> re: **@vdWijden**
> You can't cache it. The input points itself are purely random, not any sophisticated math behind it to optimize the runtime. You might be able to make it a bit worse
So it can be even worse with a flat format if we have both points random, right ? I think you said it before but would like to double check

**bridge-bot** 15:56
<vdWijden> Yes it might be a bit worse

**bridge-bot** 17:47
<KamilChNethermind> @marcin_d_s do you think then we can further adjust this Flat ECAdd?

**bridge-bot** 17:56
<marcin_d_s> yes I can try to make it worse tomorrow


### 2025-06-26

**bridge-bot** 07:31
<chiragparmarme> re: **@chiragparmarme**
> Yessir
This is done 👍

**bridge-bot** 07:41
<vdWijden> @marcin_d_s Do you have a statetest that implements the modexp tests? I have a local change that I want to test out, but I can't ship it over to your platform

**bridge-bot** 09:31
<marcin_d_s> @vdWijden we don't have our cases as state tests - transforming it to EEST format is the endgame, but we are not there yet. I can prepare test case if you describe the logic or paste inputs, or (even better) the bytecode which we can deploy and use in our gas-benchmarks

**bridge-bot** 09:36
<marcin_d_s> Actually the most interesting test cases we have also here (+some common cases from mainnet)
[attachment: modexp_eip7883_kopia.json]

**bridge-bot** 10:46
<KamilChNethermind> @shekhirin

**bridge-bot** 10:46
<KamilChNethermind> @shekhirin @rkrasiuk 
performance-modexp-1533cd0 - can youi check if on this commit everything for modexp is properly enabled in Dencun?

**bridge-bot** 10:47
<KamilChNethermind> Suprisingly tehre is a scenario which performs 2,5 worse than on standard performance branch

**bridge-bot** 10:55
<marcin_d_s> I added 2 more tests - EcAddMarius1Flat2 is overwritting 2nd argument instead of 1st and EcAddMarius1Flat3 is overwritting once 1st argument, once 2nd

**bridge-bot** 11:10
<draganrakita> re: **@KamilChNethermind**
> Suprisingly tehre is a scenario which performs 2,5 worse than on standard performance branch
What is the scenario, and does other modexp-a tests work as expected?

**bridge-bot** 11:15
<marcin_d_s> on performance-modexp-1533cd0
[attachment: file_63.jpg]

**bridge-bot** 11:15
<marcin_d_s> on performance-9c70216
[attachment: file_64.jpg]

**bridge-bot** 11:16
<marcin_d_s> these scenarios are not affected by repricing so speed should be the same

**bridge-bot** 11:19
<marcin_d_s> Also `Modexp208GasBalancedUNCACHABLE2` is on 74 on repriced and on 93 on standard - and should be faster after repricing.
Other scenarios are hard to compare, because of repricing, but generally looks fast and fine

**bridge-bot** 11:23
<marcin_d_s> Ah and `Modexp5461base1024UNCACHABLE2` is 75 on performance branch and only 21 on repriced - but should be significantly faster after repricing

**bridge-bot** 11:24
<draganrakita> re: **@marcin_d_s**
> Ah and Modexp5461base1024UNCACHABLE2 is 75 on performance branch and only 21 on repriced - but should be significantly faster after repricing
I see, thanks for checking it

**bridge-bot** 11:29
<draganrakita> It is maybe that last lib was better for this input, now we use gmp.

**bridge-bot** 16:02
<lrozmej> We use GMP and have a lot higher

**bridge-bot** 16:12
<rjected> we forgot to enable the gmp version of the precompile on that branch, have to fix


### 2025-06-27

**bridge-bot** 07:01
<KamilChNethermind> Seems like EcAddMarius1Flat2 and ECAddMarius1Flat3 are generally performing worse than the previous versions so we are pushing it down tiny bit again

**bridge-bot** 07:12
<amezianehamlat> re: **@KamilChNethermind**
> Seems like EcAddMarius1Flat2 and ECAddMarius1Flat3 are generally performing worse than the previous versions so we are pushing it down tiny bit again
I understand that EcAddMarius1Flat2 is overwriting the first and the second argument, which makes both points variable. What is ECAddMarius1Flat3 ?

**bridge-bot** 07:18
<KamilChNethermind> Have only this from Marcin:
I added 2 more tests - EcAddMarius1Flat2 is overwritting 2nd argument instead of 1st and EcAddMarius1Flat3 is overwritting once 1st argument, once 2nd

**bridge-bot** 08:34
<parithoshj> Geths latest release includes all the perf fixes for 45M, afaik reth/nethermind/erigon already shipped updated defaults. Is there’s some info from besu? If so, we can start pushing for the increase more coherently.

**bridge-bot** 08:40
<KamilChNethermind> Fighting the release for Nethermind - maybe will make a Friday release and I'm offline Monday, Tuesday - let's see what will happen :D

**bridge-bot** 08:40
<amezianehamlat> re: **@parithoshj**
> Geths latest release includes all the perf fixes for 45M, afaik reth/nethermind/erigon already shipped updated defaults. Is there’s some info from besu? If so, we can start pushing for the increase more coherently.
We don't have a release yet with 45 gas limit and last performance improvements. We can have one next week

**bridge-bot** 08:41
<parithoshj> Thank you! Lets set the aim for mid next week then? Ideally before acde

**bridge-bot** 09:52
<amezianehamlat> re: **@parithoshj**
> Thank you! Lets set the aim for mid next week then? Ideally before acde
Yes, will try to be ready for ACDE

**bridge-bot** 11:51
<draganrakita> for blake2 i see that nethermind has and would assume use avx2: https://github.com/NethermindEth/nethermind/blob/cc953a1e1375d1d8133b92655211597336709412/src/Nethermind/Nethermind.Crypto/Blake2/Blake2Avx2.cs#L48-L697
Should we consider only general instruction set for worst case

**bridge-bot** 11:53
<ben_a_adams>
[attachment: file_65.jpg]

**bridge-bot** 11:53
<ben_a_adams> Arm would be more interesting than not using Avx2

**bridge-bot** 11:55
<ben_a_adams> Avx2 did come out in 2013

**bridge-bot** 12:48
<KamilChNethermind> https://github.com/NethermindEth/nethermind/releases/tag/1.32.0

Just in time for a weekend -release with 45MGas bump :)

**bridge-bot** 14:36
<lrozmej> re: **@draganrakita**
> for blake2 i see that nethermind has and would assume use avx2: https://github.com/NethermindEth/nethermind/blob/cc953a1e1375d1d8133b92655211597336709412/src/Nethermind/Nethermind.Crypto/Blake2/Blake2Avx2.cs#L48-L697
Should we consider only general instruction set for worst case
AVX2 is from 2013, but not on ARM

**bridge-bot** 14:36
<lrozmej> we should ignore avx512 though

**bridge-bot** 15:20
<notnotstorm_p> what remaining things are needed to reach 60M pre fusaka? is it just modexp in erigon+geth or other stuff too?

**bridge-bot** 16:37
<lrozmej> ecadd?

**bridge-bot** 16:37
<lrozmej> potentially worst case state access in Nethermind+Erigon? (will be less of a problem in Fusaka with 30mln transaction limit when you parallelise it)

**bridge-bot** 16:42
<FunnyGiulio> BAL will fix that anyways alongside XEN

**bridge-bot** 16:43
<notnotstorm_p> re: **@FunnyGiulio**
> BAL will fix that anyways alongside XEN
BAL isn’t happening anytime soon tho

**bridge-bot** 16:59
<gakonst> re: **@notnotstorm_p**
> BAL isn’t happening anytime soon tho
Wait why not? We should make BAL happen in Glamsterdam?

**bridge-bot** 17:18
<notnotstorm_p> re: **@gakonst**
> Wait why not? We should make BAL happen in Glamsterdam?
I’m talking about getting to 60M pre fusaka

BAL in glamsterdam sounds good

**bridge-bot** 19:43
<pk910> FYI: We're replacing the engine rpc snooper on perf-devnet-1 with our snooper implementation again as we want to roll out some feature that depends on our rpc-snooper.
I've added the same metrics that were exported from `jrpc-interceptor`, please let me know if the metrics are somehow broken :)

**bridge-bot** 19:44
<FunnyGiulio> re: **@notnotstorm_p**
> I’m talking about getting to 60M pre fusaka

BAL in glamsterdam sounds good
i dont think we can hit 45M before fusaka regardless

**bridge-bot** 19:45
<FunnyGiulio> signalling 45M is already taking ages

**bridge-bot** 19:45
<FunnyGiulio> or well since some clients have increased default to 60m e.g reth

**bridge-bot** 19:45
<parithoshj> geth just changed the default in their release yesterday

**bridge-bot** 19:45
<lrozmej> re: **@gakonst**
> Wait why not? We should make BAL happen in Glamsterdam?
better question is, what we will not get into Glamsterdam: https://x.com/URozmej/status/1938374658006438217

**bridge-bot** 19:47
<FunnyGiulio> I think that in anycase, there is real friction so when you signal X you need at least a few months for it to get it in mainnet. so if you want to move 36m -> 45m -> 60m it will take what? 4 months?

**bridge-bot** 19:55
<lrozmej> btw if you want to move to 45M, you need CL config changes, not EL

**bridge-bot** 20:00
<rjected> always has been, even for 36m, default EL settings are more of a signal from devs

**bridge-bot** 20:01
<ben_a_adams> re: **@rjected**
> always has been, even for 36m, default EL settings are more of a signal from devs
validators moved to 36m before most of the ELs or CLs signaled with defaults in a releaase

**bridge-bot** 20:04
<rjected> yes, so asking validators to move to 45 should be prioritized now

**bridge-bot** 20:16
<draganrakita> re: **@notnotstorm_p**
> I’m talking about getting to 60M pre fusaka

BAL in glamsterdam sounds good
BAL in glamsterdam does sounds good

**bridge-bot** 20:19
<terencechain> re: **@lrozmej**
> btw if you want to move to 45M, you need CL config changes, not EL
Is this something we could signal today?

**bridge-bot** 20:20
<ben_a_adams> re: **@terencechain**
> Is this something we could signal today?
Yes was agreed at interop

**bridge-bot** 20:21
<parithoshj> re: **@terencechain**
> Is this something we could signal today?
Well we should atleast wait until all the el released with their fixes are out

**bridge-bot** 20:22
<terencechain> Ack. Could you plz let us know when fixes and releases are out? I can open the PR for prysm and we can urge rest of the CL teams to do the same

**bridge-bot** 20:23
<ben_a_adams> re: **@parithoshj**
> Well we should atleast wait until all the el released with their fixes are out
Worried that it will suddenly go up? :)

**bridge-bot** 20:23
<ben_a_adams> re: **@terencechain**
> Ack. Could you plz let us know when fixes and releases are out? I can open the PR for prysm and we can urge rest of the CL teams to do the same
Think Nethermind, Reth and Geth are out

**bridge-bot** 21:12
<pk910> Dora shows the block execution times on perfnet1 now:
https://dora.perf-devnet-1.ethpandaops.io/slots

The information comes from the engine rpc snooper, which tracks the execution time of the `engine_newPayloadV4` request.

**bridge-bot** 22:29
<lrozmej> re: **@pk910**
> Dora shows the block execution times on perfnet1 now:
https://dora.perf-devnet-1.ethpandaops.io/slots

The information comes from the engine rpc snooper, which tracks the execution time of the engine_newPayloadV4 request.
I think you need to discount block builder from that metering, if you build the block your caches are probably warm

**bridge-bot** 22:34
<pk910> re: **@lrozmej**
> I think you need to discount block builder from that metering, if you build the block your caches are probably warm
Uhm, yea, I can actually see that in the data. The proposer node always reports a very short time < 10ms.


### 2025-06-28

**bridge-bot** 19:43
<pk910> The execution times from block proposers are now excluded :)
(checking if there was a `engine_getPayloadV*` call before with the same hash in the response)


### 2025-06-29

**bridge-bot** 08:36
<fede_intern> re: **@lrozmej**
> AVX2 is from 2013, but not on ARM
you can use neon but not as powerful. didn’t see any blake implementation using it but might be interesting to do so

**bridge-bot** 22:13
<terencechain> re: **@terencechain**
> Ack. Could you plz let us know when fixes and releases are out? I can open the PR for prysm and we can urge rest of the CL teams to do the same
https://github.com/OffchainLabs/prysm/pull/15455


### 2025-06-30

**bridge-bot** 06:10
<cskiraly> re: **@fede_intern**
> you can use neon but not as powerful. didn’t see any blake implementation using it but might be interesting to do so
For enabling Neon support, I've found this to be quite useful:
https://developer.arm.com/documentation/102581/0200/Port-with-SSE2Neon-and-SIMDe

Used it here (in a different context, for SSE2 in RS): https://github.com/catid/leopard/pull/19

**bridge-bot** 12:31
<chfast> Can I get access to the dashboard?

**bridge-bot** 12:34
<parithoshj> re: **@chfast**
> Can I get access to the dashboard?
dm-ing

**bridge-bot** 12:45
<chfast> Catching with the recent date, even after modexp repricing there are still cases running at ~30mgps in Go. I've checked the FastExp in Erigon, but this is the same strategy as Go has been doing since 1.20. Any ideas how to solve this for Erigon/Geth?

**.fjl** 13:41
What kind of inputs are these?

**.fjl** 13:41
We have investigated this a bit last week, and the main issue is the following:

**.fjl** 13:41
Go stdlib has two paths for exp: a naive path which is squaring and dividing, and an optimized path with montgomery multiplication.

**.fjl** 13:43
The montgomery based path is taken for exponent > 64bit, and it's actually kind of OK performance wise

**.fjl** 13:44
So we tried to lower the threshold for entering the montgomery based path down to size of 8 bits and it seems like it still performs a bit better

**bridge-bot** 13:46
<chfast>
[attachment: file_66.jpg]

**chfast** 13:48
The modexp repricing EIP makes all values at least 32-byte long, so the small numbers are not a concern any more.

**.fjl** 13:48
So the top ones are the slowest?

**.fjl** 13:48
Can we get them as statetests?

**.fjl** 13:49
I don't know where to find these inputs, we need them as standalone statetest in order to work with them.

**chfast** 13:51
For modexp imputs we could be synced with EEST at https://github.com/ethereum/execution-spec-tests/blob/main/tests/zkevm/test_worst_compute.py#L804, but this is not in my direct control.

**.fjl** 14:00
could be synced?

**.fjl** 14:01
do you know which cases there correspond to your 'ModexPawel4' case?

**.fjl** 14:01
ahh, nvm, I found it

**bridge-bot** 14:04
<marcin_d_s> these are the most interesting cases (ignore Expected):

  {
    "Input": "0000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000000c0000000000000000000000000000000000000000000000000000000000000020ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff",
    "Expected": "00",
    "Name": "pawel-4-exp-heavy",
    "Gas": 506,
    "NoBenchmark": false
  },
  {
    "Input": "000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000000000000000000050000000000000000000000000000000000000000000000000000000000000020ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff",
    "Expected": "00",
    "Name": "pawel-5-mod-even-32b-exp-40",
    "Gas": 208,
    "NoBenchmark": false
  },
  {
    "Input": "000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000000000000000000200000000000000000000000000000000000000000000000000000000000000020ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff",
    "Expected": "00",
    "Name": "pawel-6-mod-even-32b-exp-256",
    "Gas": 1360,
    "NoBenchmark": false
  }

**chfast** 14:14
These should be already included in https://github.com/ethereum/execution-spec-tests/releases/tag/benchmark%40v0.0.2


### 2025-07-01

**parithosh** 16:32
<@194432762315407360> , <@687974325072035882> and <@519796549279023105> , does it look like there are client optimisations that would get the ModExp performance better (post repricing?)

The graph here is the benchmark after the ModExp repricing and performance: https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40e/opcodes-benchmarking-modexp-repricing?orgId=1&from=now-3h&to=now&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto&viewPanel=panel-3

So if there are no client optimisations that could get the number higher, then we should reprice ModExp and come up with a number by Thursday so we can freeze the Fusaka scope for the topic.

**bridge-bot** 16:35
<fede_intern> re: **@chfast**
> Can I get access to the dashboard?
me too, could i get access?

**bridge-bot** 16:42
<notnotstorm_p> dashboard is just this one chart
[attachment: file_67.jpg]

**parithosh** 16:44
all the perf related dashboards are here: https://grafana.observability.ethpandaops.io/dashboards/f/cenuglw1iqtxca/?orgId=1

**bridge-bot** 16:45
<notnotstorm_p> re: **@notnotstorm_p**
> dashboard is just this one chart
reth's modexp optimizations are not enabled in this dash

**parithosh** 16:45
ah, could the changes be pushed to the performance branch?

**bridge-bot** 16:45
<notnotstorm_p> @vdWijden wdyt about geth + erigon sharing an adapter to the GMP library for modexp?

**bridge-bot** 16:46
<rjected> yeah we only have the modexp improvements on the performance branch right now, not on other branches, we'll get them there

**bridge-bot** 16:46
<vdWijden> re: **@notnotstorm_p**
> @vdWijden wdyt about geth + erigon sharing an adapter to the GMP library for modexp?
We will not use gmp if possible. We did have it in the past and apparently it was a huge hassle for users. We might be trying to port some of the improvements from gmp to go

**bridge-bot** 16:47
<parithoshj> re: **@rjected**
> yeah we only have the modexp improvements on the performance branch right now, not on other branches, we'll get them there
I'm confused then, the benchmarks run against the performance branch. So the posted dashboard has the performance after perf improvement + repricing right?

**bridge-bot** 16:48
<vdWijden> Yes, there's a performance and a performance modexp branch

**bridge-bot** 16:49
<rjected> we do not have the changes on the performance modexp branch yet

**bridge-bot** 16:50
<parithoshj> Would it be possible to do so soon? we want to make a decision on modexp as soon as possible

**bridge-bot** 16:50
<rjected> yeah I can prio

**bridge-bot** 16:54
<notnotstorm_p> re: **@vdWijden**
> We will not use gmp if possible. We did have it in the past and apparently it was a huge hassle for users. We might be trying to port some of the improvements from gmp to go
interesting

1. do you remember what issues users were running into?

2. do you know of any other path toward significant modexp performance improvements?

**bridge-bot** 16:55
<vdWijden> It was long before my time, but afaik it required users to have a certain version of gmp installed and if not, geth wouldn't start up. Again not sure

**bridge-bot** 16:56
<vdWijden> I don't really see any other paths toward modexp improvements. We are accepting a pretty crazy range of inputs, so optimizing without creating new edge cases is very hard imo

**bridge-bot** 17:00
<ben_a_adams> re: **@vdWijden**
> It was long before my time, but afaik it required users to have a certain version of gmp installed and if not, geth wouldn't start up. Again not sure
We had issue with latest release of not compiling for wide enough range of cpus (insert what year is it gif); fixed in 1.32.2. Could probably provide assistance here if needed

**bridge-bot** 17:04
<notnotstorm_p> re: **@vdWijden**
> I don't really see any other paths toward modexp improvements. We are accepting a pretty crazy range of inputs, so optimizing without creating new edge cases is very hard imo
yea that's unfortunate. maybe worth re-exploring the GMP path to see if usability has improved over the years

reth had to jump through some annoying hoops to integrate GMP but it eventually landed somewhere solid

**bridge-bot** 18:25
<rjected> re: **@parithoshj**
> Would it be possible to do so soon? we want to make a decision on modexp as soon as possible
just pushed to https://github.com/paradigmxyz/reth/commits/performance-modexp/ with gmp enabled

**bridge-bot** 19:48
<chfast> re: **@vdWijden**
> It was long before my time, but afaik it required users to have a certain version of gmp installed and if not, geth wouldn't start up. Again not sure
You can use pre-built binaries and link statically (if the license permits). But still users will have issues with building from source (common for golang).

**.fjl** 19:52
We are still evaluating the changes. However, I do think it's important not to specialize the gas costs of MODEXP to a single implementation. It would be unfair also to future implementers of the protocol.

MODEXP is a very general operation with a large parameter space, and every implementation will have different performance characteristics. There are several possible optimized algorithms and thresholds.

MODEXP is also rare enough that I think it's OK to have it slightly overpriced.

**bridge-bot** 20:14
<notnotstorm_p> re: **@gas_limit_testing_bot**
> <.fjl> [reply]: We are still evaluating the changes. However, I do think it's important not to specialize the gas costs of MODEXP to a single implementation. It would be unfair also to future implementers of the protocol.

MODEXP is a very general operation with a large parameter space, and every implementation will have different performance characteristics. There are several possible optimized algorithms and thresholds.

MODEXP is also rare enough that I think it's OK to have it slightly overpriced.
erring on the side of overpricing modexp sounds good. it's important that 100M becomes very comfortable post-fusaka

in the future the modexp price can come back down if clients find more optimizations

**bridge-bot** 22:00
<KamilChNethermind> We should avoid by all costs using same libraries in all clients tbh to not introduce new type of security threats.

Optimize what we can with currently used ones and if there is a space for change (when there is good diversity) - try that.

**siladu** 22:14
What happened to the separate "warmed" dashboard?

What's the warmup situation for the modexp repricing dash?

**bridge-bot** 22:39
<KamilChNethermind> Main one is "warm" now - warming was merged and by default for each scenario we execute 2x 150mgas transaction with same opcode as tested

**bridge-bot** 22:39
<KamilChNethermind> So quite a lot of warming before actual execution

**bridge-bot** 22:39
<KamilChNethermind> Same for modexp branches

**siladu** 22:40
Nice! Can you point me to the warming code please?

**.meyer9** 23:06
<@808969530608451584> <@199561711278227457> Can you accept my friend invite so I can DM? I have a question about the scaling blog post that might be considered semi-sensitive.

**.meyer9** 23:10
nvm, was able to send a message to parithosh about my question!


### 2025-07-02

**bridge-bot** 12:34
<chfast> What is the decision about the modexp pricing then?

**bridge-bot** 12:41
<vdWijden> I think our default solution would be to 2x the proposed cost. It would be nice to have a better repricing, but we need someone to step up to lead this effort

**bridge-bot** 12:44
<chfast> There were two teams working on this. Do we still need "more" people?

**bridge-bot** 12:56
<somnergy> re: **@KamilChNethermind**
> We should avoid by all costs using same libraries in all clients tbh to not introduce new type of security threats.

Optimize what we can with currently used ones and if there is a space for change (when there is good diversity) - try that.
Isn't it more likely that one person in one team re-writing a library/impl for performance gains would introduce more bugs than many teams looking at and fixing a single library?

**.fjl** 13:00
it's not about the bugs

**bridge-bot** 13:08
<FunnyGiulio> re: **@gas_limit_testing_bot**
> <.fjl> it's not about the bugs
it's about the journey ;)

**sky.cactus** 13:26
Writing the same code multiple times increases the total number of bugs (as a raw count), but *greatly* reduces the chance that bugs will slip through testing, and if such a bug does slip through testing it is very unlikely the whole network will be affected (assuming client diversity in deployment).

**sky.cactus** 13:27
Having lots of bugs during development isn't really a big deal.  Having *any* bugs in production is a very big deal.

**bridge-bot** 13:45
<somnergy> Philosophy aside, the amount of resources spent to reach quality with that diversity might outweigh the benefits at this stage, even if it sounds good on paper

**.fjl** 14:12
I think it's important to make sure MODEXP can be implemented without relying on a specific library. Yes, in practice many clients will use GMP. But the gas cost should not be modeled on GMP exactly, because doing so won't leave room for future implementations to do it a different way.

**bridge-bot** 14:23
<somnergy> I agree. For now we can take the worst case(25 Mgas or so) and we will see how/what different clients do in the future on this

**sky.cactus** 14:29
Performance is always a cost for building robust, resilient, censorship resistant, privacy preserving software.  If we are willing to compromise on those things, we can trivially improve performance by orders of magnitude, but we would no longer be building the same thing.


### 2025-07-03

**bridge-bot** 08:26
<amezianehamlat> re: **@amezianehamlat**
> Yes, will try to be ready for ACDE
Besu release with 45 Mgas gas limit as a default is out : https://github.com/hyperledger/besu/releases/tag/25.7.0

**bridge-bot** 08:27
<vdWijden> Does it contain the history expiry stuff as well?

**siladu** 10:47
It does

**bridge-bot** 11:38
<fede_intern> re: **@somnergy**
> Isn't it more likely that one person in one team re-writing a library/impl for performance gains would introduce more bugs than many teams looking at and fixing a single library?
you are lowering the probability of a bug appearing but increasing the payout function if it does appear

**bridge-bot** 21:53
<pintolu> also watch out for third party libs. I remember the incident with ssh depending on commonly used compression lib: https://www.ssh.com/blog/a-recap-of-the-openssh-and-xz-liblzma-incident last year of centralized trust going wrong. It almost turned on remote shells everywhere. We do not know who manages these libs or who the maintainers are. We should hold Ethereum to gold standards

**bridge-bot** 22:11
<FunnyGiulio> re: **@pintolu**
> also watch out for third party libs. I remember the incident with ssh depending on commonly used compression lib: https://www.ssh.com/blog/a-recap-of-the-openssh-and-xz-liblzma-incident last year of centralized trust going wrong. It almost turned on remote shells everywhere. We do not know who manages these libs or who the maintainers are. We should hold Ethereum to gold standards
Writing your own lib is worse from this perspective

**bridge-bot** 22:12
<FunnyGiulio> That example is especially bad because it is a compression library out of all things. Never write your crypto/compression libraries

**bridge-bot** 22:16
<pintolu> no one's saying to write your own, but spread usage across commonly used (and audited) ones without picking one for everyone just because it's most performant by a tiny margin

**bridge-bot** 22:40
<notnotstorm_p> re: **@pintolu**
> no one's saying to write your own, but spread usage across commonly used (and audited) ones without picking one for everyone just because it's most performant by a tiny margin
it's not really a tiny margin. that's what's difficult about this situation...all of these conventional rules of thumb make sense 99% of the time. but with large performance differences, and the fact that it's a cryptography lib, and the fact that it's very hairy low level code, all make the decision more complicated than just following conventional programming heuristics

but luckily we have a simple solution: just jack up the price of modexp until it's no longer the bottleneck for any client

**bridge-bot** 22:54
<FunnyGiulio> re: **@pintolu**
> no one's saying to write your own, but spread usage across commonly used (and audited) ones without picking one for everyone just because it's most performant by a tiny margin
sounded that way. apologies for my misundersanding

**bridge-bot** 22:55
<FunnyGiulio> re: **@notnotstorm_p**
> it's not really a tiny margin. that's what's difficult about this situation...all of these conventional rules of thumb make sense 99% of the time. but with large performance differences, and the fact that it's a cryptography lib, and the fact that it's very hairy low level code, all make the decision more complicated than just following conventional programming heuristics

but luckily we have a simple solution: just jack up the price of modexp until it's no longer the bottleneck for any client
I know Vitalik wanted to evmify it. maybe if we do that with every precompile we fix the mispriced precompile problem and make it a "mispriced opcode" issue instead 🙂

**bridge-bot** 22:56
<ben_a_adams> re: **@FunnyGiulio**
> I know Vitalik wanted to evmify it. maybe if we do that with every precompile we fix the mispriced precompile problem and make it a "mispriced opcode" issue instead 🙂
EVMMAX via EOF; think that's dead now

**bridge-bot** 23:00
<ben_a_adams> Worked with container type that stayed in Montgomery modular form; but since we don't have containers anymore, would just be very expensive in gas as now to manually evm it vs precompile

**bridge-bot** 23:01
<notnotstorm_p> in case anyone missed it, @marcin_d_s had an awesome presentation on client performance bottlenecks in the EVM repricing group https://docs.google.com/presentation/d/1mpW32f8xEWoxQBtatPdx06AFJCbOJRXC4-f26Zlk_s8/edit?usp=sharing

good summary of what needs to happen with repricing to reach different gas limits


### 2025-07-07

**bridge-bot** 14:02
<CPerezz> @marcin_d_s @KamilChNethermind we will start sync tests as well as attack-vector tests agains Bloatnet at 1.5x state size.  I was mainly wondering if there are any worst-cases from Perfnet (aside from XEN) which would be interesting to test with higher state-size. 

All the ones I could think of are either developed or almost-developed (will try to make EELS tests for them so that we can integrate with your platform easier(?).  LMK if there's anything you think makes sense to test there too!

**parithosh** 14:51
Please push this change to your performance branches, we'd like to benchmark the change and observe modexp performance: https://github.com/ethereum/EIPs/pull/9969

**bridge-bot** 14:57
<marcin_d_s> to performance-modexp please 🙂

**bridge-bot** 14:58
<vdWijden> Done

**bridge-bot** 15:01
<marcin_d_s> Also done for nethermind

**taratorio** 15:09
pushed to performance-modexp for Erigon too

**bridge-bot** 15:35
<amezianehamlat> Also done on Besu

**bridge-bot** 17:39
<vdWijden> When do you think can we move the performance-modexp branch to fusaka spec? Iirc there's something in the framework that needs to change @marcin_d_s @KamilChNethermind ?

**bridge-bot** 17:40
<KamilChNethermind> re: **@vdWijden**
> When do you think can we move the performance-modexp branch to fusaka spec? Iirc there's something in the framework that needs to change @marcin_d_s @KamilChNethermind ?
Discussed that with Marcin today and we will do our best to make it quickly but no ETA for now.
Afaik Marcin had some branch on which majority of things already worked but there are some small tweaks needed but were surprising enough that is hard to guess.

**bridge-bot** 18:51
<marcin_d_s> Yeah in current generator we have hardcoded dencun genesis and all is based on nethermind code from about a year ago. After merging all the updates from master, there were massive amount of conflicts. I solved everything (and made forced refactors) and generally made it working (which makes generating tests on top of any other genesis possible), but last payload is always empty and I didn't found the reason yet. Might be an hour of debugging or a few days 😂

**bridge-bot** 18:52
<marcin_d_s> Last results of modexp (with 3x pricing):
[attachment: file_68.jpg]

**bridge-bot** 18:52
<marcin_d_s> we have a worst case at 31.4 MGas/s which isn't optimal for sure, but should be okayish with going to 100M

**bridge-bot** 18:53
<gakonst> Sorry I missed this: Why aren’t Erigon/Geth using GMP or other libs that go faster?

**bridge-bot** 18:54
<marcin_d_s> And potential for future optimizations is huge
[attachment: file_69.jpg]

**bridge-bot** 18:57
<marcin_d_s> <@486477492434239488> to keep diversification

**bridge-bot** 19:01
<gakonst> re: **@marcin_d_s**
> <@486477492434239488> to keep diversification
What’s the thing you guys worry about? Bug in GMP math?

**bridge-bot** 19:01
<somnergy> re: **@gakonst**
> Sorry I missed this: Why aren’t Erigon/Geth using GMP or other libs that go faster?
GMP doesn't play well with golang (- yet, i haven't looked too much into it)

**bridge-bot** 19:02
<gakonst> re: **@somnergy**
> GMP doesn't play well with golang (- yet, i haven't looked too much into it)
Respect but diversification @marcin_d_s is very unconvincing

@somnergy do you want any help on it? what doesn’t work well in go?

**bridge-bot** 19:04
<gakonst> I understand it’s a C lib that you need to call from Go, https://github.com/ncw/gmp is this package not workable?

Have we checked w/ any of the Gnark-related lib maintainers and they don’t have a good modexp impl?

**bridge-bot** 19:05
<somnergy> re: **@gakonst**
> Respect but diversification @marcin_d_s is very unconvincing

@somnergy do you want any help on it? what doesn’t work well in go?
I think some work is already being done by both teams, we didn't see it as a priority. What help tho? Do you have an efficient wrapper?
- It's hard to build using golang's builder, unless you include the binaries already included in the platform (read linux)
- The cgo overhead makes it so that there aren't any significant gains over the native bigInt package

**bridge-bot** 19:07
<somnergy> Well now that i look at the graph from Nethermind tho, we may have to prioritize modexp too

**bridge-bot** 19:09
<gakonst> Yep

**bridge-bot** 19:14
<kevaundray> re: **@somnergy**
> I think some work is already being done by both teams, we didn't see it as a priority. What help tho? Do you have an efficient wrapper?
- It's hard to build using golang's builder, unless you include the binaries already included in the platform (read linux)
- The cgo overhead makes it so that there aren't any significant gains over the native bigInt package
This is a bit suprising, what was the overhead of calling cgo vs computing the modexp operation for various different modexp bitsizes?

For very small bitsizes, I could see this being plausible

**bridge-bot** 19:15
<somnergy> re: **@kevaundray**
> This is a bit suprising, what was the overhead of calling cgo vs computing the modexp operation for various different modexp bitsizes?

For very small bitsizes, I could see this being plausible
Idk, i just seen it be slower, when imported by others (not tagging)

**bridge-bot** 19:20
<ben_a_adams> re: **@kevaundray**
> This is a bit suprising, what was the overhead of calling cgo vs computing the modexp operation for various different modexp bitsizes?

For very small bitsizes, I could see this being plausible
has to pause execution, move execution to fixed thread to call C, then after resume back on go thread; as go doesn't use threads the way C expects. It means there is additional overhead in calling C libs compared to other runtimes (and why most stuff is re-written in golang instead)

Also most of the data types have to have their data copied to the other environment (can't be directly passed)

**bridge-bot** 19:27
<kevaundray> re: **@ben_a_adams**
> has to pause execution, move execution to fixed thread to call C, then after resume back on go thread; as go doesn't use threads the way C expects. It means there is additional overhead in calling C libs compared to other runtimes (and why most stuff is re-written in golang instead)

Also most of the data types have to have their data copied to the other environment (can't be directly passed)
Yep this makes sense -- though it would be suprising if the overhead meant that there aren't any significant gains to be had over native big.Int

**bridge-bot** 19:28
<kevaundray> I'd expect this is somewhere on the order of high nanoseconds to a few microseconds (?)

**bridge-bot** 19:29
<gakonst> Ya my rec would be to benchmark it, compare and decide then if it’s worth it or not

**bridge-bot** 19:30
<ben_a_adams> re: **@kevaundray**
> I'd expect this is somewhere on the order of high nanoseconds to a few microseconds (?)
idk 🤷‍♂️ think it messes up the golang GC and scheduler also; as the runtime can't make the C threads yield to it

**bridge-bot** 19:32
<ben_a_adams> Is a reason why most things are rewritten in golang; and you can output assembly directly from go compiler (to avoid calling C) 😅

**bridge-bot** 20:39
<somnergy> It can be worth it if it's included with go binary, and callable truly natively. That'll also eliminate any other platform dependent friction. Ball is with go makers (and perhaps Google) on that. Presumably, otherwise, it will never reach performance more than half of like a rust wrapper's. But we may be able to optimize it a lot, a big 'maybe'


### 2025-07-08

**bridge-bot** 01:29
<rjected> re: **@gas_limit_testing_bot**
> <parithosh> Please push this change to your performance branches, we'd like to benchmark the change and observe modexp performance: https://github.com/ethereum/EIPs/pull/9969
should be pushed to reth performance-modexp now

**bridge-bot** 10:19
<parithoshj> Crossposting for visibility:
Bloatne is now up!
https://dora.perf-devnet-2.ethpandaops.io/ (https://dora.perf-devnet-2.ethpandaops.io/)

The geth DB is 1.3TB, so ~1.5x mainnet (1.3T ./geth (tg://bot_command?command=geth)). I'm starting to sync up all other clients now, so that we have a 
baseline at 1.5x mainnet. Once that's done, we can start state bloating again and observe access pattern degradations as well as sync related degradations.

And just to explain the naming scheme and purpose:
- perf-devnet-1: Compute related bottlenecks with existing state size
- perf-devnet-2: State bloat research and bottlenecks

**bridge-bot** 10:25
<CPerezz> Forwarding this also for Geth, Erigon, Besu and Reth as we would love to have this metrics taken for the first sync test run 🙏

**bridge-bot** 10:25
<CPerezz> Forwarded from CPerezz: Hey everyone. We will start the first round of sync tests within the next few days (likely tomorrow or even today). For that, I wanted to make sure that all clients have some way to record the following data points for a follow-up study:
- Healing phase duration (if snapsync is supported)
- Overall sync duration
- Start-End DB size
- R/W performance for all ops.

@KamilChNethermind @mlnfltv @s1nam <@486477492434239488> @kt2am  can you confirm if you have ways to collect this kind of data and if so, do we need to enable anything special?  (Sina I know for geth @delweng had a ton of markers in his grafana panel. so we should just need to reuse it probably).

**bridge-bot** 11:48
<pk910> Heya,
We might have found a bug in besu with the following kurtosis config:
```
participants_matrix:
  el:
    - el_type: geth
      el_image: ethpandaops/geth:performance
    - el_type: reth
      el_image: ethpandaops/reth:performance
    - el_type: besu
      el_image: ethpandaops/besu:performance
  cl:
    - cl_type: lighthouse
network_params:
  electra_fork_epoch: 0
  preset: mainnet
  gas_limit: 100000000
  genesis_gaslimit: 100000000
snooper_enabled: true
additional_services:
  - spamoor
  - dora
spamoor_params:
  image: ethpandaops/spamoor:master
  spammers:
  - scenario: gasburnertx
    config:
      throughput: 1
      max_pending: 2
      opcodes: "PUSH1 0x60\nPUSH1 0x00\nPUSH1 0x60\nPUSH1 0x00\nPUSH1 0x00\nPUSH1 0x05\nPUSH2 0x4E20\nCALL\nPOP"```


besu reliably splits out after the first few slots. the transaction simply calls the modexp precompile without valid calldata (all 0)

**bridge-bot** 12:00
<pk910> (it does not break with the latest release,  so probably a bug on the performance branch)

**bridge-bot** 12:44
<KamilChNethermind> @marcin_d_s 👆- seems like a scenario to be added to gas-benchmarks as a new category? As for now we test "valid scenarios" but probably we should think about invalid scenarios as well so how nodes will handle calls with invalid data and if it will not make nodes to get into some weird loop of being unresponsive or responding to engine calls for very long time.

more as an idea to think about rather than straight away implementing it

**bridge-bot** 15:19
<gakonst> Has anyone started working on finding multi opcode sequences which argmax cpu time/gas?

https://arxiv.org/abs/1909.07220

This is the really important type of attack to take care of, beyond the precompiles in a loop.

**bridge-bot** 15:21
<amezianehamlat> re: **@pk910**
> (it does not break with the latest release,  so probably a bug on the performance branch)
Thanks @pk910, we will look into this. Do you have logs to share ?

**bridge-bot** 15:30
<pk910> re: **@amezianehamlat**
> Thanks @pk910, we will look into this. Do you have logs to share ?
```
2025-07-08 15:25:05.060+00:00 | vert.x-worker-thread-0 | INFO  | AbstractEngineNewPayload | Imported #3  (bb2df.....bb49a)|    1 tx|  0 ws|  0 blobs| 670.75 mwei bfee|      63,101 (  0.1%) gas used| 0.003s exec|  21.03 Mgas/s|  2 peers
2025-07-08 15:25:05.067+00:00 | vert.x-worker-thread-0 | INFO  | AbstractEngineForkchoiceUpdated | FCU(VALID) | head: bb2df.....bb49a | safe: 00000.....00000 | finalized: 00000.....00000
2025-07-08 15:25:17.121+00:00 | vert.x-worker-thread-0 | ERROR | AbstractBlockProcessor | failed persisting block due to stateroot mismatch; expected 0xbd5d0013bc0983877f81badd73916edadd162ea63dd32780ebfef8c62eed9c7b, actual 0x980dbf58e67763224d77ab7170e23177c2052c470869cfbe0dc1ec247ebf446e
2025-07-08 15:25:17.122+00:00 | vert.x-worker-thread-0 | INFO  | MainnetParallelBlockProcessor | Parallel transaction processing failure. Falling back to non-parallel processing for block #4 (0x867da228bb8fd03d954fe36570e57e1297708815341addf08eaebff79ec5e7aa)
2025-07-08 15:25:17.167+00:00 | vert.x-worker-thread-0 | ERROR | AbstractBlockProcessor | failed persisting block due to stateroot mismatch; expected 0xbd5d0013bc0983877f81badd73916edadd162ea63dd32780ebfef8c62eed9c7b, actual 0x980dbf58e67763224d77ab7170e23177c2052c470869cfbe0dc1ec247ebf446e
2025-07-08 15:25:17.168+00:00 | vert.x-worker-thread-0 | INFO  | MainnetBlockValidator | Invalid block 4 (0x867da228bb8fd03d954fe36570e57e1297708815341addf08eaebff79ec5e7aa): Optional[World State Root does not match expected value, header 0xbd5d0013bc0983877f81badd73916edadd162ea63dd32780ebfef8c62eed9c7b calculated 0x980dbf58e67763224d77ab7170e23177c2052c470869cfbe0dc1ec247ebf446e]
2025-07-08 15:25:17.169+00:00 | vert.x-worker-thread-0 | WARN  | AbstractEngineNewPayload | Invalid new payload: number: 4, hash: 0x867da228bb8fd03d954fe36570e57e1297708815341addf08ea <clipped message>

**bridge-bot** 15:33
<shemnon> The broken meter paper is a classic, and is what drove the sstore access list gas EIPs (EIP-2929 and EIP-2930) exposed not the opcode sequences but the underlying i/o of the operations.  That's what the performance work since pre-covid has all been working on.

4 years ago I looked at opcode pairs and briefly triples (too many combination) executed in loops.  That's what besu used to help tune it's EVM. Apart from one besu-specific construct (addresses wrapped bytes) there were no real stinkers on the level of what precompiles can break. I expect similar findings for other chains.

**bridge-bot** 15:33
<shemnon> https://github.com/shemnon/cartevm

**bridge-bot** 20:48
<amezianehamlat> re: **@pk910**
> 2025-07-08 15:25:05.060+00:00 | vert.x-worker-thread-0 | INFO  | AbstractEngineNewPayload | Imported #3  (bb2df.....bb49a)|    1 tx|  0 ws|  0 blobs| 670.75 mwei bfee|      63,101 (  0.1%) gas used| 0.003s exec|  21.03 Mgas/s|  2 peers
2025-07-08 15:25:05.067+00:00 | vert.x-worker-thread-0 | INFO  | AbstractEngineForkchoiceUpdated | FCU(VALID) | head: bb2df.....bb49a | safe: 00000.....00000 | finalized: 00000.....00000
2025-07-08 15:25:17.121+00:00 | vert.x-worker-thread-0 | ERROR | AbstractBlockProcessor | failed persisting block due to stateroot mismatch; expected 0xbd5d0013bc0983877f81badd73916edadd162ea63dd32780ebfef8c62eed9c7b, actual 0x980dbf58e67763224d77ab7170e23177c2052c470869cfbe0dc1ec247ebf446e
2025-07-08 15:25:17.122+00:00 | vert.x-worker-thread-0 | INFO  | MainnetParallelBlockProcessor | Parallel transaction processing failure. Falling back to non-parallel processing for block #4 (0x867da228bb8fd03d954fe36570e57e1297708815341addf08eaebff79ec5e7aa)
2025-07-08 15:25:17.167+00:00 | vert.x-worker-thread-0 | ERROR | AbstractBlockProcessor | failed persisting block due to stateroot mismatch; expected 0xbd5d0013bc0983877f81badd73916edadd162ea63dd32780ebfef8c62eed9c7b, actual 0x980dbf58e67763224d77ab7170e23177c2052c470869cfbe0dc1ec247ebf446e
2025-07-08 15:25:17.168+00:00 | vert.x-worker-thread-0 | INFO  | MainnetBlockValidator | Invalid block 4 (0x867da228bb8fd03d954fe36570e57e1297708815341addf08eaebff79ec5e7aa): Optional[World State Root does not match expected value, header 0xbd5d0013bc0983877f81badd73916edadd162ea63dd32780ebfef8c62eed9c7b calculated 0x980dbf58e67763224d77ab7170e23177c2052c470869cfbe0dc1ec247ebf446e]
2025-07-08 15:25:17.169+00:00 | vert.x-worker-thread-0 | WARN  | AbstractEngineNewPayload | Invalid new payload: number: 4, hash: 0x867da228bb8fd03d954fe36570e57e1297708815341addf08eaebff79ec5e7aa, parentHash: 0xbb2df7f0d8aa98c75f899aa4f13705de1a222455e59a0db4614 <clipped message>


### 2025-07-09

**bridge-bot** 07:35
<amezianehamlat> This docker image ethpandaops/besu:performance is based on this commit https://github.com/hyperledger/besu/commit/ebc8b77f0fc352931730738b7ce74af0a70c4881 which is in performance-modexp branch not from performance branch. You need to build a docker image from the performance branch with this commit https://github.com/hyperledger/besu/commit/d7701525c3583e250273eb2296adeffb1fb2c318

**bridge-bot** 13:11
<amezianehamlat> re: **@amezianehamlat**
> This docker image ethpandaops/besu:performance is based on this commit https://github.com/hyperledger/besu/commit/ebc8b77f0fc352931730738b7ce74af0a70c4881 which is in performance-modexp branch not from performance branch. You need to build a docker image from the performance branch with this commit https://github.com/hyperledger/besu/commit/d7701525c3583e250273eb2296adeffb1fb2c318
<@808969530608451584> could you please confirm that you don't see the issue anymore with performance branch ?

**bridge-bot** 15:47
<gakonst> Hey guys — did Geth/Erigon try out the GMP integration or make the modexp faster in some way? Think pretty important right?

**bridge-bot** 15:48
<KamilChNethermind> AFAIK <@425274498732916736> is working a bit on something or am I wrong?

**bridge-bot** 15:49
<KamilChNethermind> Also @mlnfltv and @somnergy were in the loop here about some improvements so work is ongoing, right guys?

**bridge-bot** 15:50
<mlnfltv> re: **@KamilChNethermind**
> Also @mlnfltv and @somnergy were in the loop here about some improvements so work is ongoing, right guys?
yes, <@425274498732916736> is working on it but is away this week.

**bridge-bot** 23:53
<kevaundray> re: **@gakonst**
> Hey guys — did Geth/Erigon try out the GMP integration or make the modexp faster in some way? Think pretty important right?
I was playing around with this yesterday in geth, this might be a good starting point: https://github.com/ethereum/go-ethereum/pull/32174

Essentially tried out a few different methods:

- ModExp using GMP where object allocations are done on the C side and a go struct stores pointers
- Same as above, but using a sync.Pool to re-use GMP allocations
- A modexp method written in C that uses GMP, so there is only one cgo call

TLDR; There was at most a 2x speedup on the benchmarks with GMP vs big.Int and GMP was expectedly slower on small bit sizes

**bridge-bot** 23:55
<kevaundray> re: **@marcin_d_s**
> And potential for future optimizations is huge
On this 31.4 number -- I'm not sure what is being benchmarked, but if its small integers then I don't think GMP would help here. Can try it out with the branch linked to confirm though


### 2025-07-10

**bridge-bot** 07:41
<CPerezz> re: **@kevaundray**
> I was playing around with this yesterday in geth, this might be a good starting point: https://github.com/ethereum/go-ethereum/pull/32174

Essentially tried out a few different methods:

- ModExp using GMP where object allocations are done on the C side and a go struct stores pointers
- Same as above, but using a sync.Pool to re-use GMP allocations
- A modexp method written in C that uses GMP, so there is only one cgo call

TLDR; There was at most a 2x speedup on the benchmarks with GMP vs big.Int and GMP was expectedly slower on small bit sizes
I helped the Geth team 2 weeks ago with Gotti on this. Without GMP you can get 2x speedup for the worst cases already. This shows how: https://github.com/CPerezz/go/commit/afa45bdab2ca13897a628d1500f69e3080ebaa2d

**bridge-bot** 07:41
<CPerezz> More than 2x for only certain particular cases.

**bridge-bot** 07:57
<KamilChNethermind> If you want to test out Geth perf using gas-benchmarks through CI let me know - can give you necessary access and instructions on how to run that quickly and verify modexp withotu waiting for each cycle

**bridge-bot** 08:01
<CPerezz> From our side (gotti and I) we tested with worst cases from EELS. I think either <@425274498732916736> or @ignaciohagopian implemented this one.
We ran it like: 
```

❯ ./../go/bin/go  build ./cmd/evm
time ./evm statetest --bench --run "tests/zkevm/test_worst_compute.py::test_worst_modexp\\[fork_Prague-state_test-mod_even_32b_exp_40\\]" worst_modexp.json
{"stateRoot": "0xabc2930065fbcb1073de83f0e41807aa84f474ece57c6e63a91bc6315932dc5f"}
[
  {
    "name": "tests/zkevm/test_worst_compute.py::test_worst_modexp[fork_Prague-state_test-mod_even_32b_exp_40]",
    "pass": true,
    "stateRoot": "0xabc2930065fbcb1073de83f0e41807aa84f474ece57c6e63a91bc6315932dc5f",
    "fork": "Prague",
    "benchStats": {
      "time": 1870418042,
      "allocs": 8358996,
      "bytesAllocated": 473115920,
      "gasUsed": 100000000
    }
  }
]
./evm statetest --bench --run  worst_modexp.json  5.79s user 0.14s system 86% cpu 6.832 total```

**bridge-bot** 08:01
<KamilChNethermind> If you can give me any docker image I can make another round of testing for you if you want

**bridge-bot** 08:04
<CPerezz> re: **@KamilChNethermind**
> If you can give me any docker image I can make another round of testing for you if you want
I don't have any docker image. Just this go fork which I use to build Geth and run this. The command is on the top (integration will be more complex ofc).

Unsure if worth the effort. As I am waiting to hear from Felix on whether they want to move with pure Go or GMP.

If GMP, then @kevaundray 's work is def the way to go. Will be much faster for a lot more cases I would expect

**bridge-bot** 08:06
<KamilChNethermind> As you wish! Just we can drive it based on data from same machine on multiple modexp test cases :) So just waiting for your call and I can help - just need to know the docker image or how to build it as I see this is not geth direct change but go implementation improvement so I need to have a hand here with preparing the env.

**bridge-bot** 08:06
<KamilChNethermind> And - would be amazing to see Geth and Erigon improvement as it unstucks 60MGas ;)

**bridge-bot** 08:17
<CPerezz> re: **@KamilChNethermind**
> And - would be amazing to see Geth and Erigon improvement as it unstucks 60MGas ;)
I'm happy to help! We can jump into it as soon as Geth team decides their prefered path.

**bridge-bot** 08:18
<CPerezz> Both implementations will fix the worst case AFAIS. It's just about the team's preferred solution 🙂

**bridge-bot** 08:18
<CPerezz> SO that we don't duplicate work

**bridge-bot** 08:19
<KamilChNethermind> Yeah - what I mena here is we can check both performance wise to give extra input :)

**bridge-bot** 08:20
<CPerezz> re: **@KamilChNethermind**
> Yeah - what I mena here is we can check both performance wise to give extra input :)
Will DM to help you set it up if you want. As you need a custom version of go to compile Geth for now

**bridge-bot** 12:16
<kevaundray> re: **@marcin_d_s**
> And potential for future optimizations is huge
@KamilChNethermind In the screenshot it says "ModModExp32Exp44UNCACHABLE" -- Is this implying that the modulus is 32 bytes and the exponent is 44 bytes?

**bridge-bot** 12:19
<KamilChNethermind> re: **@kevaundray**
> @KamilChNethermind In the screenshot it says "ModModExp32Exp44UNCACHABLE" -- Is this implying that the modulus is 32 bytes and the exponent is 44 bytes?
Very likely yes - these are sceanrios recently created by marcin but he made this convention to keep it in name

**bridge-bot** 12:19
<KamilChNethermind> So 99% sure you are correct here

**bridge-bot** 12:20
<KamilChNethermind> But need Marcin to confirm 100% - he is off today/tomorrow

**bridge-bot** 12:20
<kevaundray> Do you also know if the benchmarks including the time it takes to compute the gas required or just calling the precompile?

**bridge-bot** 12:21
<kevaundray> geth uses big.Int to do this for example, while revm uses U256

**bridge-bot** 12:22
<kevaundray> re: **@KamilChNethermind**
> Very likely yes - these are sceanrios recently created by marcin but he made this convention to keep it in name
@CPerezz If this is the case, then the hypothesis that geth is slow because of short exponents wouldn't be correct right? where short is < 64 bits

**bridge-bot** 12:23
<KamilChNethermind> re: **@kevaundray**
> Do you also know if the benchmarks including the time it takes to compute the gas required or just calling the precompile?
Benchmarks basically include the time from receiving engine_newPayload full of specific OpCodes/Precompiles to the response from it

**bridge-bot** 12:23
<KamilChNethermind> We pregenerate newPayloads and send them to clients - what happens in client is a  blackbox - we record the timing for specific scenarios

**bridge-bot** 12:23
<CPerezz> re: **@kevaundray**
> @CPerezz If this is the case, then the hypothesis that geth is slow because of short exponents wouldn't be correct right? where short is < 64 bits
With exponent 44 bytes we definitely are over u64 which is what I optimized in the go fork. 

This is using the "optimized" montgomery implementation within Go which I did not touch at all

**bridge-bot** 12:24
<KamilChNethermind> re: **@kevaundray**
> @CPerezz If this is the case, then the hypothesis that geth is slow because of short exponents wouldn't be correct right? where short is < 64 bits
This matches with recent finding from Marcin - Worst case for Geth is at exponent of size 64 - 65 is already 50% faster

**bridge-bot** 12:24
<CPerezz> To be clear, there could be more ModExp cases that are bad. We focused on:
- `test-mod_even_32b_exp_40`

**bridge-bot** 12:25
<CPerezz> re: **@KamilChNethermind**
> This matches with recent finding from Marcin - Worst case for Geth is at exponent of size 64 - 65 is already 50% faster
This is consistent with the findings from Gotti and Felix

**bridge-bot** 12:26
<KamilChNethermind> We have such scenarios so as I mentioned before - we can quickly check that on VM
[attachment: file_70.jpg]

**bridge-bot** 12:28
<kevaundray> re: **@KamilChNethermind**
> This matches with recent finding from Marcin - Worst case for Geth is at exponent of size 64 - 65 is already 50% faster
exponent of size 65 bytes is 50% faster than exponent of size 64 bytes for the same base and modulus?

**bridge-bot** 12:28
<KamilChNethermind>
[attachment: file_71.jpg]

**bridge-bot** 12:29
<KamilChNethermind> Quite clearly viisble here

**bridge-bot** 12:29
<KamilChNethermind> From Marcin: "exp 64 is the slowest, with additional bit (65) it is getting 50% faster"

**bridge-bot** 12:29
<KamilChNethermind> So the difference between cases is just one bit added to exponent

**bridge-bot** 12:30
<kevaundray> re: **@KamilChNethermind**
> So the difference between cases is just one bit added to exponent
one byte?

**bridge-bot** 12:33
<KamilChNethermind> Sory - bits.

Modulus is in bytes and Exponent in bits if i get it right in this convention

**bridge-bot** 12:33
<KamilChNethermind> So simply modulus to the full (32 bytes), exponent 64/65 bits in these cases

**bridge-bot** 12:34
<CPerezz> re: **@kevaundray**
> one byte?
https://github.com/golang/go/blob/8131635e5a9c7ae2fd2c083bed9e841d27226500/src/math/big/nat.go#L678

This is exactly where if the exponent is > 64bits, we don't go to the optimized paths and use fallback.

**bridge-bot** 12:35
<CPerezz> This is exactly what I tried to optimize in my fork

**bridge-bot** 12:59
<KamilChNethermind> re: **@CPerezz**
> https://github.com/golang/go/blob/8131635e5a9c7ae2fd2c083bed9e841d27226500/src/math/big/nat.go#L678

This is exactly where if the exponent is > 64bits, we don't go to the optimized paths and use fallback.
Soooo... Fallback is faster than optimized? :D

**bridge-bot** 13:00
<CPerezz> No, fallback is the slowest. That's why when we go over 64bits, it's faster. Because anything <64bits flows through the fallback as the lenght of the exponent in words is 1.

**bridge-bot** 13:16
<KamilChNethermind> Ahh sory ok, misread it


### 2025-07-11

**bridge-bot** 10:14
<KamilChNethermind>
[attachment: file_72.jpg]

**bridge-bot** 10:14
<KamilChNethermind>
[attachment: file_73.jpg]

**bridge-bot** 10:14
<KamilChNethermind>
[attachment: file_74.jpg]

**bridge-bot** 10:14
<KamilChNethermind>
[attachment: file_75.jpg]

**bridge-bot** 10:14
<KamilChNethermind> @kevaundray Did two Geth branches:
1. With GO Implementation improvements
2. With 1 + Switch Lib to GMP

Seems like 1 (GO) help quite a bit with One Cacheable scenario from Guido and generally feels like giving about 5% improvement to some worse cases (which are below 65 bits in exponent). Some results on table one - biggest improvement at 56%. No regression here, only better results.

GMP switch (2) seems like give HUGE boost in general (seems like from 70 up to 400% better results for all our modexp scenarios).
Current worst case with it is at 23.3 MGas/s (NOTE - it is different, weaker hardware than used on main dashboard so numbers may be even better).

One thing is that there seems to be some sort of regression for Cachable guido scenario (From 547 to 23.7 Mgas/s - need to be checked) and scenario called "Modexp5461base1024UNCACHABLE2" - from 111 to 67.3 MGas/s.
Do not know these scenarios so need to spend some time analyzing those, can give bytecodes for it and maybe need to wait for Marcin to give some insights.

*TL;DR:*
GO tweak improves Geth perf just a little bit.
GMP gives huge up to 5x improvement and bumping worst case scenario on Pectra spec from *13.5 to 23.5 MGas/s* but comes with some regression which needs to be analyzed.

**bridge-bot** 10:16
<KamilChNethermind> Data collected here
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-07-11T09:41:32.537Z&to=2025-07-11T09:52:04.160Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto

Is running on GH agents so are weaker than commonly used machines.

@vdWijden @kevaundray If you will decide to give it a shot in Geth more official way, amke sure to tackle that regression on GMP first and then push the changes to "performance" and "performance-modexp" branches.

**bridge-bot** 10:24
<kevaundray> re: **@KamilChNethermind**
> Data collected here
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-07-11T09:41:32.537Z&to=2025-07-11T09:52:04.160Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto

Is running on GH agents so are weaker than commonly used machines.

@vdWijden @kevaundray If you will decide to give it a shot in Geth more official way, amke sure to tackle that regression on GMP first and then push the changes to "performance" and "performance-modexp" branches.
For reference, the regression didn't happen on the (1) just (2) ?

**bridge-bot** 10:24
<KamilChNethermind> re: **@kevaundray**
> For reference, the regression didn't happen on the (1) just (2) ?
Yes exactly - only on the branch which had GMP

**bridge-bot** 10:25
<KamilChNethermind> Note one of these is marked as CACHABLE - and we use master branch from geth which may have precomiples caching enabled so maybe have some sort of collision with it?

**bridge-bot** 10:25
<vdWijden> No we have no precompile caching

**bridge-bot** 10:26
<KamilChNethermind> re: **@vdWijden**
> No we have no precompile caching
Oh - i thought you had it but maybe it was that you said you were experimenting with it - sory for mistake then

**bridge-bot** 10:27
<KamilChNethermind> @mlnfltv @FunnyGiulio @somnergy 

If you want I can make exactly same tests for Erigon if you want to try out some modexp otpimizations.

Just give me erigon branches, now I can take care of all rest (docker images and testing)

**bridge-bot** 10:37
<KamilChNethermind> And one more update from Nethermind team

@rubenbu did a swap of library in Nethermind from eth_pairings to mcl 
Seems like EC mul/add/pairing scenarios are nicely improved (at least 10% but there are scenarios improved by 40 up to 250%)

Now our worst case for EC operations is up from 32.3 (ECMul) to 47.6 (ECPairing). 🔥
[attachment: file_76.jpg]

**bridge-bot** 15:29
<KamilChNethermind> re: **@KamilChNethermind**
> @kevaundray Did two Geth branches:
1. With GO Implementation improvements
2. With 1 + Switch Lib to GMP

Seems like 1 (GO) help quite a bit with One Cacheable scenario from Guido and generally feels like giving about 5% improvement to some worse cases (which are below 65 bits in exponent). Some results on table one - biggest improvement at 56%. No regression here, only better results.

GMP switch (2) seems like give HUGE boost in general (seems like from 70 up to 400% better results for all our modexp scenarios).
Current worst case with it is at 23.3 MGas/s (NOTE - it is different, weaker hardware than used on main dashboard so numbers may be even better).

One thing is that there seems to be some sort of regression for Cachable guido scenario (From 547 to 23.7 Mgas/s - need to be checked) and scenario called "Modexp5461base1024UNCACHABLE2" - from 111 to 67.3 MGas/s.
Do not know these scenarios so need to spend some time analyzing those, can give bytecodes for it and maybe need to wait for Marcin to give some insights.

TL;DR:
GO tweak improves Geth perf just a little bit.
GMP gives huge up to 5x improvement and bumping worst case scenario on Pectra spec from 13.5 to 23.5 MGas/s but comes with some regression which needs to be analyzed.
New version from Kev fixed the biggest regression.
The second scenario seems like is actually some bottleneck in GMP - without performs around 110Mgas, after around 70 and seems like nethermind/reth also have around 70 for this scenario. So we need to dig a little bit into that direction as may be unexplored ground for modexp.

This precompile just keeps on giving...


### 2025-07-14

**bridge-bot** 07:23
<chfast> re: **@KamilChNethermind**
> @kevaundray Did two Geth branches:
1. With GO Implementation improvements
2. With 1 + Switch Lib to GMP

Seems like 1 (GO) help quite a bit with One Cacheable scenario from Guido and generally feels like giving about 5% improvement to some worse cases (which are below 65 bits in exponent). Some results on table one - biggest improvement at 56%. No regression here, only better results.

GMP switch (2) seems like give HUGE boost in general (seems like from 70 up to 400% better results for all our modexp scenarios).
Current worst case with it is at 23.3 MGas/s (NOTE - it is different, weaker hardware than used on main dashboard so numbers may be even better).

One thing is that there seems to be some sort of regression for Cachable guido scenario (From 547 to 23.7 Mgas/s - need to be checked) and scenario called "Modexp5461base1024UNCACHABLE2" - from 111 to 67.3 MGas/s.
Do not know these scenarios so need to spend some time analyzing those, can give bytecodes for it and maybe need to wait for Marcin to give some insights.

TL;DR:
GO tweak improves Geth perf just a little bit.
GMP gives huge up to 5x improvement and bumping worst case scenario on Pectra spec from 13.5 to 23.5 MGas/s but comes with some regression which needs to be analyzed.
Where are these branches?

**bridge-bot** 07:24
<CPerezz> re: **@KamilChNethermind**
> New version from Kev fixed the biggest regression.
The second scenario seems like is actually some bottleneck in GMP - without performs around 110Mgas, after around 70 and seems like nethermind/reth also have around 70 for this scenario. So we need to dig a little bit into that direction as may be unexplored ground for modexp.

This precompile just keeps on giving...
@kevaundray what is your Go PR doing? Is it any similar to the one in the thread with Gotti? Or are you doing idfferent stuff?

**bridge-bot** 08:57
<KamilChNethermind> re: **@chfast**
> Where are these branches?
https://github.com/ethereum/go-ethereum/pull/32184
https://github.com/ethereum/go-ethereum/pull/32187

**bridge-bot** 09:33
<chfast> re: **@KamilChNethermind**
> https://github.com/ethereum/go-ethereum/pull/32184
https://github.com/ethereum/go-ethereum/pull/32187
@kevaundray The "GO improvements" only optimize gas calculation?

**bridge-bot** 09:37
<kevaundray> re: **@CPerezz**
> @kevaundray what is your Go PR doing? Is it any similar to the one in the thread with Gotti? Or are you doing idfferent stuff?
It was just doing basic optimizations to early exit on edge cases and truncate padding.

Kamil was benchmarking the latter to see if it made any difference IIRC

**bridge-bot** 09:39
<kevaundray> re: **@chfast**
> @kevaundray The "GO improvements" only optimize gas calculation?
Yeah,

(1) optimizes gas calculation because it was doing a lot of big.Int allocations 

(2) bases off of 1 and Adds GMP plus edge cases handling that was present in the big.Int code plus truncating of input

**bridge-bot** 09:41
<kevaundray> The GMP branch is now 2x faster on the edge case that initially regressed because it doesn’t need to allocate big.Ints in order to compute the result

See: https://github.com/ethereum/go-ethereum/blob/bdb4f47532e7362ca66f666189ea32b20fd2a4b5/crypto/modexp/gmp/gmp.go#L60

**bridge-bot** 16:00
<FunnyGiulio> re: **@kevaundray**
> The GMP branch is now 2x faster on the edge case that initially regressed because it doesn’t need to allocate big.Ints in order to compute the result

See: https://github.com/ethereum/go-ethereum/blob/bdb4f47532e7362ca66f666189ea32b20fd2a4b5/crypto/modexp/gmp/gmp.go#L60
Great work


### 2025-07-15

**bridge-bot** 16:18
<terencechain> https://x.com/ChodoKamil/status/1945154735058657357 nice work @KamilChNethermind !


### 2025-07-16

**bridge-bot** 09:27
<marcin_d_s> We found an edge case which is dramatically slow in Erigon, only 0,6MGas/s. It has base/modulo equal 264 bytes and exponent 2 bits.
To add more context, base 256 is way faster and increasing the value above 264 is resulting in drastic performance degradation
[attachment: file_77.jpg]

**bridge-bot** 09:28
<parithoshj> re: **@marcin_d_s**
> We found an edge case which is dramatically slow in Erigon, only 0,6MGas/s. It has base/modulo equal 264 bytes and exponent 2 bits.
To add more context, base 256 is way faster and increasing the value above 264 is resulting in drastic performance degradation
is this pre or post repricing?

**bridge-bot** 09:29
<marcin_d_s> It is pre repricing

**bridge-bot** 09:29
<marcin_d_s> Comparison with case 256 and other clients
[attachment: file_78.jpg]

**bridge-bot** 09:30
<chfast> re: **@marcin_d_s**
> We found an edge case which is dramatically slow in Erigon, only 0,6MGas/s. It has base/modulo equal 264 bytes and exponent 2 bits.
To add more context, base 256 is way faster and increasing the value above 264 is resulting in drastic performance degradation
This is likely because I'm experimenting with evmone's implementation of modexp which I tuned for small values.

**bridge-bot** 09:30
<chfast> I can revert the change and work on this in a side branch.

**bridge-bot** 09:32
<marcin_d_s> It is on the repriced branch and actually it is super fast for all clients
[attachment: file_79.jpg]

**bridge-bot** 09:32
<marcin_d_s> So false alarm probably and indeed it is caused by your work in progress

**chfast** 10:44
Can someone trigger the erigon docker build for me or add me to the erigon group on discord?

**bridge-bot** 10:50
<KamilChNethermind> for perf branch?

**bridge-bot** 19:05
<chfast> re: **@kevaundray**
> Yeah,

(1) optimizes gas calculation because it was doing a lot of big.Int allocations 

(2) bases off of 1 and Adds GMP plus edge cases handling that was present in the big.Int code plus truncating of input
I'm not sure what's your status on not using `big.Int` in modexp gas calculation. But I've ported evmone's code which uses `uint32`/`uint64` to Erigon. A quick check locally shows 0–14% mgps improvement.


### 2025-07-17

**bridge-bot** 09:10
<parithoshj> We're getting alerts that there are no blobs in perf-devnet-1, can i start the spammer? it was paused for some reason

**bridge-bot** 09:18
<KamilChNethermind> Yup we can no issues


### 2025-07-18

**bridge-bot** 10:32
<KamilChNethermind> @shekhirin @rkrasiuk 

Do you have any thoughts on PointPrecomiple benchmarks? For some reason it is slow on Reth but only on one specific test case (60MGas) - but is faster for all the others including bigger numbers. This is not a case for any other client - can we somehow trace it together?

**bridge-bot** 10:34
<parithoshj> ^ This is one of the blockers for 60M on mainnet

**bridge-bot** 10:36
<chfast> PointEvaluation is "fixed" time and the worst case is the positive evaluation.

**bridge-bot** 10:36
<chfast> But in generally, 4844 has priced it very aggressively and this will now likely backfire.

**bridge-bot** 10:40
<chfast> I see the performance being very consistent:
[attachment: file_80.jpg]

**bridge-bot** 10:44
<KamilChNethermind> Wasn't a case yesterday tho :D Not sure what happened
[attachment: file_81.jpg]

**bridge-bot** 10:45
<KamilChNethermind> Need to check then - is really weird

**bridge-bot** 10:46
<KamilChNethermind> It was very consistent previously

**bridge-bot** 10:52
<KamilChNethermind> OK I think I know why it improved - I regenerated warmup files and somehow it helped Reth a lot here...

**bridge-bot** 10:53
<KamilChNethermind> But really not sure why only one case was slow for Reth and how out of a sudden warming up which did not proved any improvement for Reth before now fixes that

**bridge-bot** 11:32
<parithoshj> Nimbus-besu is down on perf-devnet-1, is this already being looked into?

**bridge-bot** 11:32
<amezianehamlat> re: **@parithoshj**
> Nimbus-besu is down on perf-devnet-1, is this already being looked into?
No, but I'm going to take a look, thanks

**bridge-bot** 11:35
<KamilChNethermind> I was looking into that and seems like is Nimbus - need to kick another resync

**bridge-bot** 11:37
<amezianehamlat> re: **@KamilChNethermind**
> I was looking into that and seems like is Nimbus - need to kick another resync
yes, Nimbus is sync'ing and besu waiting for it
Besu logs
```

2025-07-18 10:48:23.717+00:00 | vert.x-eventloop-thread-1 | WARN  | EngineQosTimer | Execution engine not called in 120 seconds, consensus client may not be connected```

**bridge-bot** 11:37
<amezianehamlat> Nimbus logs
```
INF 2025-07-18 11:35:11.996+00:00 Beacon node not in sync; skipping validator duties for now topics="beacval" slot=353271 headSlot=296323```

**bridge-bot** 11:41
<KamilChNethermind> Shall be better now

**bridge-bot** 11:41
<KamilChNethermind> Ahhh - checkpoint sync still

**bridge-bot** 11:41
<KamilChNethermind> Nimbus have it differently

**bridge-bot** 12:40
<rkrasiuk> re: **@KamilChNethermind**
> @shekhirin @rkrasiuk 

Do you have any thoughts on PointPrecomiple benchmarks? For some reason it is slow on Reth but only on one specific test case (60MGas) - but is faster for all the others including bigger numbers. This is not a case for any other client - can we somehow trace it together?
cc <@122421399213047814> @draganrakita

**bridge-bot** 14:29
<amezianehamlat> re: **@KamilChNethermind**
> Ahhh - checkpoint sync still
It is still not sync'ed. Is it checkoint sync or full sync ? It looks like it is doing a full sync.

**bridge-bot** 14:29
<KamilChNethermind> Yeah got distracted and forgot again about this... But doing full sync and I see should be ready soon - so maybe will leave it for now and will be ready in soon

**bridge-bot** 14:30
<KamilChNethermind> Around 66% already

**bridge-bot** 14:30
<KamilChNethermind> I guess I may need to resync Besu maybe also

**bridge-bot** 14:30
<KamilChNethermind> As it will be far behind

**bridge-bot** 14:36
<amezianehamlat> re: **@KamilChNethermind**
> I guess I may need to resync Besu maybe also
It should catch up automatically, once Nimbus starts to send again newPayload calls.


### 2025-07-20

**bridge-bot** 18:21
<justindrake> If you're interested in QMDB (the new ultra-fast Ethereum trie DB from LayerZero) please DM me :)

**bridge-bot** 18:50
<KamilChNethermind> re: **@justindrake**
> If you're interested in QMDB (the new ultra-fast Ethereum trie DB from LayerZero) please DM me :)
@ben_a_adams did Damian made already any experient with it?


### 2025-07-21

**bridge-bot** 09:38
<kevaundray> re: **@chfast**
> I'm not sure what's your status on not using big.Int in modexp gas calculation. But I've ported evmone's code which uses uint32`/`uint64 to Erigon. A quick check locally shows 0–14% mgps improvement.
Kamil had the exact numbers on how much it improved geth -- 0-14% sounds like a reasonable speedup where the higher numbers are likely on smaller modexp operations, since the ratio of gas calculation to modexp calculation would be smaller

**bridge-bot** 10:05
<KamilChNethermind> What do EL and CL client team devs think about some sort of Log Info/Warns about gaslimit "under configured"? 

We are just behind the corner to hit 45 but it required quite huge effort from Pari (thanks for that!) - and still seems like a lot of homestakers and others are even at 30M.

We could align at the message and keep on repeating it every few minutes to make it visible but not too annoying - could give us few more k of validators moving without need to ask too much.
[attachment: file_82.jpg]

**bridge-bot** 10:05
<KamilChNethermind> BTW just now first block with 40MGas landed :)

**bridge-bot** 10:05
<parithoshj> ^ not all CLs have made their 45M update release yet. So part of the data could just be that

**bridge-bot** 10:07
<KamilChNethermind> re: **@parithoshj**
> ^ not all CLs have made their 45M update release yet. So part of the data could just be that
That is also something we should all coordinate a bit better if there is common agreement on gas limit bump - to make effort smaller moving forward (especially that we are not that far from thinking about next bump in next months)

**bridge-bot** 11:07
<ben_a_adams> re: **@KamilChNethermind**
> @ben_a_adams did Damian made already any experient with it?
Alas the trie isn't MPT; so not directly a drop in for L1

**bridge-bot** 11:12
<fede_intern> re: **@KamilChNethermind**
> @ben_a_adams did Damian made already any experient with it?
we did it in ethrex

**bridge-bot** 11:13
<fede_intern> https://github.com/lambdaclass/ethrex/pull/1716

**bridge-bot** 11:13
<fede_intern> you can use it in L2 but L1 as Ben said it's not compatbile. we are working on something similar that uses MPT

**bridge-bot** 11:33
<FunnyGiulio> Afaik qmdb's trick is that the sort order is insertion timestamp and not hashed keys. So idk how you can even optimize around it

**bridge-bot** 13:06
<fede_intern> re: **@FunnyGiulio**
> Afaik qmdb's trick is that the sort order is insertion timestamp and not hashed keys. So idk how you can even optimize around it
the biggest improvement they have is that they don't store a tree on top of another tree

**bridge-bot** 13:12
<FunnyGiulio> re: **@fede_intern**
> the biggest improvement they have is that they don't store a tree on top of another tree
Uh alright. I thought that the data locality would play a bigger factor

**bridge-bot** 23:07
<notnotstorm_p> re: **@fede_intern**
> you can use it in L2 but L1 as Ben said it's not compatbile. we are working on something similar that uses MPT
what is possible for the MPT?


### 2025-07-22

**bridge-bot** 08:50
<ben_a_adams> Network instantly soaked up the +25% increase
[attachment: file_83.jpg]

**bridge-bot** 08:51
<ben_a_adams> Though I guess gas price being > 1 gwei and fairly stable, also says that

**sky.cactus** 09:20
The gas pricing system is designed to ensure that blocks are always half full.  No matter what you set the gas price to, they will be half full.

**sky.cactus** 09:21
If it gets cheap enough, people will start using Ethereum to backup their porn collection.  Unless 7 attoeth becomes a "meaningful" amount of money, we should *never* expect blocks to (on average) be less than half full.

**bridge-bot** 09:23
<ben_a_adams> speed of induced demand without a significant drop in gas price is the interesting thing; though maybe too early to tell

**bridge-bot** 09:33
<ben_a_adams> The network yearns for more gas :)

**bridge-bot** 09:36
<KamilChNethermind> @amezianehamlat Can you check at Besu logs on perfnet-1? Seems like it os kind of progressing but doing it super slowly

**bridge-bot** 09:38
<KamilChNethermind> Actually it does not progressing at all doing some "Starting a new backward sync session"

**bridge-bot** 09:39
<CPerezz> re: **@KamilChNethermind**
> Actually it does not progressing at all doing some "Starting a new backward sync session"
Same in bloatnet I think no?

**bridge-bot** 09:39
<KamilChNethermind> Is a bit different kind of issue ehere it seems

**bridge-bot** 09:50
<KamilChNethermind> Will hit resync on it

**bridge-bot** 13:18
<amezianehamlat> re: **@KamilChNethermind**
> @amezianehamlat Can you check at Besu logs on perfnet-1? Seems like it os kind of progressing but doing it super slowly
it is the same issue as bloat, the node is struggling to have good peers. Could you try adding this flag to besu node : --sync-min-peers=1 ?

**bridge-bot** 13:18
<KamilChNethermind> re: **@amezianehamlat**
> it is the same issue as bloat, the node is struggling to have good peers. Could you try adding this flag to besu node : --sync-min-peers=1 ?
Yes

**bridge-bot** 13:22
<KamilChNethermind> @amezianehamlat Can you check in few minutes if this is looking better now?

**bridge-bot** 13:22
<KamilChNethermind> Already restarted

**bridge-bot** 13:28
<amezianehamlat> re: **@KamilChNethermind**
> @amezianehamlat Can you check in few minutes if this is looking better now?
Yes I was looking into it. Is this happening only on besu ? are other clients able to sync without issues ?

**bridge-bot** 13:28
<KamilChNethermind> Seems like they are - can resync some node later on but a bit afraid to do so now as we will lose finality

**bridge-bot** 13:31
<amezianehamlat> re: **@KamilChNethermind**
> Seems like they are - can resync some node later on but a bit afraid to do so now as we will lose finality
Let me join the network with another node to investigate on our side

**bridge-bot** 13:33
<amezianehamlat> Are these enodes still relevant : https://github.com/ethpandaops/perf-devnets/blob/master/network-configs/devnet-1/metadata/enodes.txt

**bridge-bot** 13:34
<KamilChNethermind> Should be yeah

**bridge-bot** 13:34
<ben_a_adams> Network instantly soaked up the +25% increase
[attachment: file_83.jpg]

**bridge-bot** 13:36
<amezianehamlat> re: **@KamilChNethermind**
> Should be yeah
I would like to add them as static nodes to force besu to connect to them, do you know if they support snap sync as a server ?

**bridge-bot** 13:37
<KamilChNethermind> These are all the validators so for sure includes Nethermind and Geth so should serve snap

**bridge-bot** 13:39
<amezianehamlat> Thanks, could you add this flag --static-nodes-file=/data/besu/static-nodes.json, the file is attached
[attachment: static-nodes.json]

**bridge-bot** 13:42
<KamilChNethermind> Hmmm with file may be tricky

**bridge-bot** 13:43
<KamilChNethermind> But didn;t bootnodes do the same?
[attachment: file_85.jpg]

**bridge-bot** 13:43
<KamilChNethermind> Can staticnode be defined inline? not via file?

**bridge-bot** 13:45
<amezianehamlat> re: **@KamilChNethermind**
> But didn;t bootnodes do the same?
Bootnodes are used to find other peers, static nodes are used as actual peers. Pari asked the same question but then figured out how do it on perf-devnet-2

**bridge-bot** 13:45
<KamilChNethermind> ok cool will look at it then

**bridge-bot** 13:46
<KamilChNethermind> does static-nodes have a flag to be specified in same way as bootnodes?

**bridge-bot** 13:47
<amezianehamlat> re: **@KamilChNethermind**
> does static-nodes have a flag to be specified in same way as bootnodes?
unfortunately no 🙈

**bridge-bot** 13:50
<parithoshj> re: **@KamilChNethermind**
> But didn;t bootnodes do the same?
should i take care of it? :D
i already did on devnet-2, i manually added the file and flag

**bridge-bot** 13:51
<KamilChNethermind> Valuable lesson - give me few mins if won;t figure that out will handover :D

**bridge-bot** 14:03
<KamilChNethermind> Think I have it - restarting

**bridge-bot** 14:05
<KamilChNethermind> Didn't noticed at first glance the volume mapping to network-configs... 🤦‍♂️

**bridge-bot** 14:08
<KamilChNethermind> @amezianehamlat 

ImportBlocksStep | Block import progress: 45 of 22916758 (0%), Peer count: 7

**bridge-bot** 14:08
<KamilChNethermind> But still see some "Best peer has wrong pivot block (#22916758)"

**bridge-bot** 14:11
<amezianehamlat> re: **@KamilChNethermind**
> But still see some "Best peer has wrong pivot block (#22916758)"
it seems progressing right now


### 2025-07-24

**bridge-bot** 10:32
<CPerezz> Seems today Reth hit an almost 4s execution block in mainnet. Time is 7:23am CET. 

I think is block https://etherscan.io/block/22986607 but not 100% sure.

**bridge-bot** 10:36
<CPerezz> There was also another one where it hit 3.6s exec duration at 3:33am CET

**bridge-bot** 10:56
<CPerezz> Another one with 4.5s execution time 27 min ago: https://etherscan.io/block/22988417

Unsure if normal/expected. But reporting JIC

**bridge-bot** 11:06
<rkrasiuk> thanks for reporting

**bridge-bot** 11:07
<rkrasiuk> @CPerezz which version and are there any additional CLI flags passed?

**bridge-bot** 11:08
<CPerezz> re: **@rkrasiuk**
> @CPerezz which version and are there any additional CLI flags passed?
This is ethpandaops node IIUC. See: https://grafana.observability.ethpandaops.io/d/2k8BXz24x-claude1/reth-overview?orgId=1&from=now-12h&to=now&timezone=browser&var-consensus_client=$__all&var-execution_client=reth&var-network=mainnet&refresh=5s&viewPanel=panel-240

**bridge-bot** 11:08
<CPerezz> I might be missing something 😕 As is weird

**bridge-bot** 11:14
<rkrasiuk> will take it up with pandaops

**bridge-bot** 11:15
<CPerezz> re: **@rkrasiuk**
> will take it up with pandaops
@parithoshj suggested it might be RPC spikes. Haven't digged more TBH

**bridge-bot** 11:15
<rkrasiuk> it does look weird because only one of the two is spiking

**bridge-bot** 12:36
<vdWijden> We saw something similar on nodes that didn't have our recent fix

**bridge-bot** 12:37
<vdWijden> With fix
[attachment: file_86.jpg]

**bridge-bot** 12:45
<ben_a_adams> re: **@vdWijden**
> We saw something similar on nodes that didn't have our recent fix
what was that fix?

**bridge-bot** 12:55
<vdWijden> Flushing the trie node cache async instead of synchronously with block processing https://github.com/ethereum/go-ethereum/commit/21920207e45225a004f899d475aa996f621973c5

**bridge-bot** 12:59
<amezianehamlat> re: **@CPerezz**
> This is ethpandaops node IIUC. See: https://grafana.observability.ethpandaops.io/d/2k8BXz24x-claude1/reth-overview?orgId=1&from=now-12h&to=now&timezone=browser&var-consensus_client=$__all&var-execution_client=reth&var-network=mainnet&refresh=5s&viewPanel=panel-240
I see some spikes today on besu as well, and the one I checked is related to Xen crypto with this transaction : https://dashboard.tenderly.co/tx/0xe9c43a38eb5daf9a0ba6b5d0b1d0c3b5682d611737fb091e5dea123d06b6e240, block https://etherscan.io/block/22987153

**bridge-bot** 13:22
<KamilChNethermind> Can you guys give exact block numbers so I can check nethermind more?

**bridge-bot** 13:22
<KamilChNethermind> I see one from @amezianehamlat now

**bridge-bot** 13:24
<amezianehamlat> re: **@KamilChNethermind**
> I see one from @amezianehamlat now
I see these block numbers on besu for today
```

22,987,153 
22,987,164 
22,987,166 
22,988,480 
22,988,488 
22,988,526```

**bridge-bot** 13:24
<KamilChNethermind> Yeah it was quite slow (22987153)

Best machine around 550ms, worst (archive node on SSD) almost 5 seconds
[attachment: file_87.jpg]

**bridge-bot** 13:26
<KamilChNethermind> 22,987,153 
22,987,164 
22,987,166 
22,988,480 

These were worse for Nethermind were a few of the nodes went above 1 sec mark
Last two all below 1 sec with only shitty archive being slow as always ;D

**bridge-bot** 13:26
<amezianehamlat> re: **@KamilChNethermind**
> 22,987,153 
22,987,164 
22,987,166 
22,988,480 

These were worse for Nethermind were a few of the nodes went above 1 sec mark
Last two all below 1 sec with only shitty archive being slow as always ;D
All these are between 1 and 1.7 seconds on besu, on AWS VM (m8g.2xlarge), which is a Graviton one, so ARM

**bridge-bot** 14:10
<CPerezz> re: **@amezianehamlat**
> I see some spikes today on besu as well, and the one I checked is related to Xen crypto with this transaction : https://dashboard.tenderly.co/tx/0xe9c43a38eb5daf9a0ba6b5d0b1d0c3b5682d611737fb091e5dea123d06b6e240, block https://etherscan.io/block/22987153
Reminder for <@808969530608451584> to ensure we can have this as scenario in spamoor

I know we have XEN. Unsure if this is within the scenario

**bridge-bot** 14:13
<CPerezz> re: **@vdWijden**
> With fix
Exec looks an order of magnitude better than in reth. Is this correct? Seems insane

**bridge-bot** 14:15
<rjl493456442> INFO [07-24|04:24:25.495] Imported new potential chain segment     number=22,986,607 hash=34fba1..67d1f7 blocks=1          txs=325         mgas=42.996  elapsed=86.274ms     mgasps=498.360 triediffs=257.93MiB triedirty=30.58MiB
INFO [07-24|10:28:25.508] Imported new potential chain segment     number=22,988,417 hash=0e1ad0..053ba8 blocks=1          txs=385         mgas=41.907  elapsed=174.268ms    mgasps=240.473 triediffs=293.11MiB triedirty=126.97MiB

**bridge-bot** 14:16
<rjl493456442> from one of our benchmark machines, i guess there is something wrong with reth

**bridge-bot** 14:21
<CPerezz> re: **@CPerezz**
> Another one with 4.5s execution time 27 min ago: https://etherscan.io/block/22988417

Unsure if normal/expected. But reporting JIC
Yes, this is the worst I saw

**bridge-bot** 14:21
<CPerezz> re: **@rjl493456442**
> from one of our benchmark machines, i guess there is something wrong with reth
What did you get for the other 2??

**bridge-bot** 14:22
<KamilChNethermind> Must be something bad temporarily with a node?

**bridge-bot** 14:22
<KamilChNethermind> For Nethermind is quite fast this one - 45-115ms

**bridge-bot** 14:23
<rjl493456442> INFO [07-24|10:41:13.453] Imported new potential chain segment     number=22,988,480 hash=51fb9a..1725cb blocks=1    txs=253     mgas=44.798   elapsed=333.861ms      mgasps=134.181  triediffs=291.52MiB  triedirty=197.63MiB
INFO [07-24|10:42:49.364] Imported new potential chain segment     number=22,988,488 hash=040e4c..dc768e blocks=1    txs=291     mgas=40.407   elapsed=290.148ms      mgasps=139.264  triediffs=291.77MiB  triedirty=201.09MiB

**bridge-bot** 14:23
<rjl493456442> these two are slow

**bridge-bot** 14:28
<amezianehamlat> re: **@rjl493456442**
> INFO [07-24|10:41:13.453] Imported new potential chain segment     number=22,988,480 hash=51fb9a..1725cb blocks=1    txs=253     mgas=44.798   elapsed=333.861ms      mgasps=134.181  triediffs=291.52MiB  triedirty=197.63MiB
INFO [07-24|10:42:49.364] Imported new potential chain segment     number=22,988,488 hash=040e4c..dc768e blocks=1    txs=291     mgas=40.407   elapsed=290.148ms      mgasps=139.264  triediffs=291.77MiB  triedirty=201.09MiB
How about 22,987,153 ? what are the hardware spcecs of that machine ?

**bridge-bot** 14:29
<rjl493456442> re: **@amezianehamlat**
> How about 22,987,153 ? what are the hardware spcecs of that machine ?
this one does show up in the log, we are actively running the snap sync on these machines

**bridge-bot** 14:31
<rjl493456442> Architecture:                    x86_64
CPU op-mode(s):                  32-bit, 64-bit
Byte Order:                      Little Endian
Address sizes:                   43 bits physical, 48 bits virtual
CPU(s):                          16
On-line CPU(s) list:             0-15
Thread(s) per core:              2
Core(s) per socket:              8
Socket(s):                       1
NUMA node(s):                    1
Vendor ID:                       AuthenticAMD
CPU family:                      23
Model:                           113
Model name:                      AMD Ryzen 7 3800X 8-Core Processor
Stepping:                        0
Frequency boost:                 enabled
CPU MHz:                         2199.178
CPU max MHz:                     5381.5420
CPU min MHz:                     2200.0000

**bridge-bot** 14:31
<rjl493456442> the cpu is not very powerful


### 2025-07-25

**bridge-bot** 12:59
<chfast> Do you know how should modular multiplication be implemented for modexp of uint64?

**bridge-bot** 14:54
<chfast>
[attachment: file_88.jpg]

**bridge-bot** 14:54
<chfast>
[attachment: file_89.jpg]

**bridge-bot** 18:37
<fede_intern> we just sent a PR to add ethrex: https://github.com/NethermindEth/gas-benchmarks/pull/50

**bridge-bot** 18:39
<fede_intern> we need to merge a PR to fix the block building before adding it to the performance network


### 2025-07-28

**bridge-bot** 20:05
<notnotstorm_p> what is current network state size used for the gas limit benchmarks?

**bridge-bot** 20:07
<parithoshj> re: **@notnotstorm_p**
> what is current network state size used for the gas limit benchmarks?
Mainnet state size. We have another effort called bloatnet (perf-devnet-2), that's tracked in a different group and uses 2x mainnet state. We're yet to redo all the benchmarks on there.


### 2025-08-05

**robocopsgonemad** 14:46
can I get in on that group?

**bridge-bot** 15:05
<KamilChNethermind> Hi there!

Just managed to execute likely all EEST benchmarks including migrated gas-benchmarks on our infra.
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-05T14:21:30.022Z&to=2025-08-05T14:24:50.297Z&timezone=utc&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto

Seems like from new Findings:
1. Reth crashes (3 times over a whole test cycle) - sent some details on our TG group already.
2. Besu is very slow at "Mod", "ModArith", "binopsimple" test cases (below 15MGas/s)
3. Nethermind does not work at all for now (genesis hash mismatch for some reason)
4. Geth and Erigon looking pretty good and nothing new found - Geth slowest on modexp (slowest 15MGas/s), Erigon on point evaluation precompile and then modexp (above 35 Mgas/s)

**bridge-bot** 15:07
<KamilChNethermind> Not yet full set of tests migrated but we have it automated now and soon will replace data source for the standard machines

**bridge-bot** 23:51
<siladu> re: **@KamilChNethermind**
> Hi there!

Just managed to execute likely all EEST benchmarks including migrated gas-benchmarks on our infra.
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-05T14:21:30.022Z&to=2025-08-05T14:24:50.297Z&timezone=utc&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto

Seems like from new Findings:
1. Reth crashes (3 times over a whole test cycle) - sent some details on our TG group already.
2. Besu is very slow at "Mod", "ModArith", "binopsimple" test cases (below 15MGas/s)
3. Nethermind does not work at all for now (genesis hash mismatch for some reason)
4. Geth and Erigon looking pretty good and nothing new found - Geth slowest on modexp (slowest 15MGas/s), Erigon on point evaluation precompile and then modexp (above 35 Mgas/s)
IIUC eest benchmarks don't have warming yet, but does this go through the gas-benchmarks warming code?


### 2025-08-06

**bridge-bot** 05:23
<KamilChNethermind> re: **@siladu**
> IIUC eest benchmarks don't have warming yet, but does this go through the gas-benchmarks warming code?
Not yet - is a last thing which I have missing but will have it ready today.

**bridge-bot** 07:10
<CPerezz> Awesome work Kamil!

**bridge-bot** 07:10
<CPerezz> Any way to filter out modexp tests to see the rest better? Want to compare against the run on Bloatnet

**bridge-bot** 07:12
<KamilChNethermind> re: **@CPerezz**
> Any way to filter out modexp tests to see the rest better? Want to compare against the run on Bloatnet
These you should not compare with bloatnet - as this runs on almost empty state.

**bridge-bot** 07:13
<CPerezz> re: **@KamilChNethermind**
> These you should not compare with bloatnet - as this runs on almost empty state.
I want to get these as baseline. Then have mainnet and bloatnet and try to see how state-related opcodes scale


### 2025-08-07

**bridge-bot** 10:42
<KamilChNethermind> @fede_intern 

Hi there! Saw your teams PR to gas-benchmarks - that is great!

I added it, not yet pushed onto machine but now during my other tests i triggered ethrex and see it fails pretty fast for EEST test suite with Invalid Sync status for newPayload:
https://github.com/NethermindEth/gas-benchmarks/actions/runs/16802148694/job/47585829416

I see it receives paylaods properly but does not do any processing?

**bridge-bot** 12:26
<lferrigno> re: **@KamilChNethermind**
> @fede_intern 

Hi there! Saw your teams PR to gas-benchmarks - that is great!

I added it, not yet pushed onto machine but now during my other tests i triggered ethrex and see it fails pretty fast for EEST test suite with Invalid Sync status for newPayload:
https://github.com/NethermindEth/gas-benchmarks/actions/runs/16802148694/job/47585829416

I see it receives paylaods properly but does not do any processing?
Lean from Lambda here. Let me check this with the team

**bridge-bot** 13:02
<KamilChNethermind> @chiragparmarme 

Nimbus with EEST scenarios also does not work, getting:
WRN 2025-08-07 12:59:13.629+00:00 Error importing block                      topics="beacon engine" number=1 hash=dfe78406b6ad parent=7f46af26b60a error="header extra data should be marked DAO"

https://github.com/NethermindEth/gas-benchmarks/actions/runs/16805137123/job/47595526819

**bridge-bot** 13:09
<KamilChNethermind> @amezianehamlat @siladu 
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-07T13:03:23.224Z&to=2025-08-07T13:06:39.863Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=besu&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_ADDMOD-mod_bits_63%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_ADDMOD-mod_bits_127%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_ADDMOD-mod_bits_191%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_ADDMOD-mod_bits_255%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_MULMOD-mod_bits_63%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_MULMOD-mod_bits_127%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_MULMOD-mod_bits_191%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_MULMOD-mod_bits_255%5D-gas-value&refresh=auto

I made a warming up for EEST working very likely (will test a few times just in case)
Still values at warm besu are far from optimal.

Above is ModArith scenarios from EEST.

**bridge-bot** 13:10
<KamilChNethermind> And tbh - when scenarios are filtered out it affects badly only first new Paylaod - son only one of these all modarith scenarios is getting affected likely. Also improved the ordering of scenarios so it should be much more consistent now (all from same test  are executed in order rather than randomly spread so there is no randomness factor in here)

**bridge-bot** 13:14
<KamilChNethermind> Logs for besu can be found here just in case
https://github.com/NethermindEth/gas-benchmarks/actions/runs/16805141636/job/47595544257

**bridge-bot** 13:33
<chfast> re: **@KamilChNethermind**
> @amezianehamlat @siladu 
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-07T13:03:23.224Z&to=2025-08-07T13:06:39.863Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=besu&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_ADDMOD-mod_bits_63%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_ADDMOD-mod_bits_127%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_ADDMOD-mod_bits_191%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_ADDMOD-mod_bits_255%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_MULMOD-mod_bits_63%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_MULMOD-mod_bits_127%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_MULMOD-mod_bits_191%5D-gas-value&var-TestTitle=tests_benchmark_test_worst_compute.py__test_worst_modarith%5Bfork_Prague-benchmark-blockchain_test_engine_x_from_state_test-op_MULMOD-mod_bits_255%5D-gas-value&refresh=auto

I made a warming up for EEST working very likely (will test a few times just in case)
Still values at warm besu are far from optimal.

Above is ModArith scenarios from EEST.
ModArith 💪

**bridge-bot** 13:53
<KamilChNethermind> re: **@chfast**
> ModArith 💪
It is also for Mod and binop_simple

**bridge-bot** 13:54
<KamilChNethermind> Seems like very slow only for Besu

**bridge-bot** 18:14
<KamilChNethermind> @amezianehamlat @siladu 
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-07T17:53:07.626Z&to=2025-08-07T18:09:08.203Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto

Now made sure warming works for all scenarios as it should, also did better ordering and ensure no missing warming scenarios are there - please check on those and see if you can tackle these slowest scenarios well as a priority as will be a new blocker.

**bridge-bot** 18:56
<siladu> re: **@KamilChNethermind**
> @amezianehamlat @siladu 
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-07T17:53:07.626Z&to=2025-08-07T18:09:08.203Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto

Now made sure warming works for all scenarios as it should, also did better ordering and ensure no missing warming scenarios are there - please check on those and see if you can tackle these slowest scenarios well as a priority as will be a new blocker.
Thanks! We'll look into it


### 2025-08-08

**bridge-bot** 09:06
<KamilChNethermind> Added new interesting panel if you want to see aggregated view of all scenarios where "BenchmarkClient" is slower and who is the fastest
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-07T17:28:23.605Z&to=2025-08-07T18:37:37.451Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto&var-query0=&var-BenchmarkClient=nethermind&editIndex=3&showCategory=Panel%20options&viewPanel=panel-25

So for example on which scenarios Nethermind is not the fastest and who is and by how much. 

Trying to nerd snipe <@316280621783580673> a bit to improve Neth more :D But maybe will be found useful for others :) For now only on GH triggered tests, soon will add it for other panels as well

**bridge-bot** 10:15
<ben_a_adams> re: **@KamilChNethermind**
> Added new interesting panel if you want to see aggregated view of all scenarios where "BenchmarkClient" is slower and who is the fastest
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-07T17:28:23.605Z&to=2025-08-07T18:37:37.451Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto&var-query0=&var-BenchmarkClient=nethermind&editIndex=3&showCategory=Panel%20options&viewPanel=panel-25

So for example on which scenarios Nethermind is not the fastest and who is and by how much. 

Trying to nerd snipe <@316280621783580673> a bit to improve Neth more :D But maybe will be found useful for others :) For now only on GH triggered tests, soon will add it for other panels as well
So far

**bridge-bot** 15:09
<Arkenan> re: **@KamilChNethermind**
> @fede_intern 

Hi there! Saw your teams PR to gas-benchmarks - that is great!

I added it, not yet pushed onto machine but now during my other tests i triggered ethrex and see it fails pretty fast for EEST test suite with Invalid Sync status for newPayload:
https://github.com/NethermindEth/gas-benchmarks/actions/runs/16802148694/job/47585829416

I see it receives paylaods properly but does not do any processing?
Hi Kamil, thanks a bunch for including ethrex in the tests. We hadn't run the EEST test suite in this context, we'll fix this ASAP.

**bridge-bot** 20:30
<siladu> Looks like perf-devnet-1 is spamming txs with empty bytes, is that expected?
```

2025-08-08 20:27:48.055+00:00 | vert.x-worker-thread-10 | ERROR | BaseJsonRpcProcessor | Error processing method: eth_sendRawTransaction ["0x"]
java.lang.IndexOutOfBoundsException: index is out of bounds```


### 2025-08-12

**bridge-bot** 16:56
<ben_a_adams> Added block opcode counts to our logs in latest if that's interesting
[attachment: file_90.jpg]

**bridge-bot** 17:39
<Arkenan> re: **@KamilChNethermind**
> @fede_intern 

Hi there! Saw your teams PR to gas-benchmarks - that is great!

I added it, not yet pushed onto machine but now during my other tests i triggered ethrex and see it fails pretty fast for EEST test suite with Invalid Sync status for newPayload:
https://github.com/NethermindEth/gas-benchmarks/actions/runs/16802148694/job/47585829416

I see it receives paylaods properly but does not do any processing?
Hi Kamil! Here's a fix for this: https://github.com/NethermindEth/gas-benchmarks/pull/53 It was a very small benchmark script bug on our side. I tested locally and eest tests seem to be running correctly now. Thanks for taking the time to look at it!

**bridge-bot** 19:52
<KamilChNethermind> Ahhhh good catch - didn't noticed that during merge...

**bridge-bot** 20:33
<ben_a_adams> Added block opcode counts to our logs in latest if that's interesting
[attachment: file_90.jpg]


### 2025-08-13

**bridge-bot** 07:24
<KamilChNethermind> @Arkenan @fede_intern 
Ethrex now working well with EEST :) 
Some results can be found here 
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-12T20:40:33.032Z&to=2025-08-12T21:18:37.647Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=ethrex&var-TestTitle=$__all&var-BenchmarkClient=besu&refresh=auto

Today will be updating eest branch and start merging it to main and readjusting all the pipelines to use it as a default.

**bridge-bot** 07:25
<KamilChNethermind> @Arkenan @lferrigno 
Definitely you need to take a look at modexp perf

**bridge-bot** 12:05
<Arkenan> re: **@KamilChNethermind**
> @Arkenan @fede_intern 
Ethrex now working well with EEST :) 
Some results can be found here 
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40h/opcodes-benchmarking-github-action?orgId=1&from=2025-08-12T20:40:33.032Z&to=2025-08-12T21:18:37.647Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=ethrex&var-TestTitle=$__all&var-BenchmarkClient=besu&refresh=auto

Today will be updating eest branch and start merging it to main and readjusting all the pipelines to use it as a default.
Great to hear it's working! Will take a look at that as soon as I can!

**bridge-bot** 13:00
<Arkenan> Ah, just saw the comparison, we definitely need to review modexp perf. Thanks for the heads up!


### 2025-08-14

**bridge-bot** 16:24
<Arkenan> Hi kamil! We reviewed the modexp perf and we seem to have fixed the issue for the time being. Thanks a bunch for the benchmark analysis! I added this PR to your branch so that the benchmark executes the latest code on our main branch https://github.com/NethermindEth/gas-benchmarks/pull/54

We will likely get our modexp fix merged by today, so if you get our docker image from the `unstable` tag we should be able to see the improvement in the benchmarks too.

**bridge-bot** 17:57
<FunnyGiulio> what are the current blockers for 60mn gas limit?

**bridge-bot** 17:58
<FunnyGiulio> now Geth and Erigon both have good modexp times. sorry if redundant, the convo is hard to follow. lots of things being discussed here

**bridge-bot** 18:59
<KamilChNethermind> re: **@FunnyGiulio**
> now Geth and Erigon both have good modexp times. sorry if redundant, the convo is hard to follow. lots of things being discussed here
Geth has but introduced regressions so this one is not valid - for some reason tests didn't picked up old version back

**bridge-bot** 18:59
<FunnyGiulio> oh so geth is missing to the party

**bridge-bot** 19:00
<FunnyGiulio> once they fix it, is there anything else or can we bring it up to ACDT then?

**bridge-bot** 19:03
<FunnyGiulio> I think we should aim to do 60mn before Fusaka because it seems like there are plans for a devnet-5 now which *could* delay the timeline further

**bridge-bot** 19:05
<KamilChNethermind> I think we discussed that and yeah 60 would be great prior Fusaka - other thing is XEN and stateful tests on which we do our best to progress with.

Other thing which is needed before 60m is Besu fixes about mod/modarith/binop_simple scenarios from EEST benchmarking which are at 10-15MGas/s now


### 2025-08-16

**bridge-bot** 12:32
<ben_a_adams> re: **@FunnyGiulio**
> what are the current blockers for 60mn gas limit?
Ready when we are ready https://github.com/NethermindEth/nethermind/pull/9132


### 2025-08-17

**bridge-bot** 19:01
<chfast> Go 1.25 improves performance of ModExp, but not in the slowest cases :)


### 2025-08-19

**bridge-bot** 19:23
<chfast> @KamilChNethermind Can we actually switch performance-modexp to fusaka instead of maintaining this separate config?


### 2025-08-20

**bridge-bot** 03:13
<KamilChNethermind> re: **@chfast**
> @KamilChNethermind Can we actually switch performance-modexp to fusaka instead of maintaining this separate config?
Not yet at the moment - but will be working on that. Will talk with EEST team to allow Benchmarks to be written with Fusaka fork

**bridge-bot** 04:58
<siladu> Just catching up on ACDT. Not sure where the EcRecover issue that was mentioned is coming from so I'll follow up on that.
Using opcode benchmarking dashboard, our production release has EcRecover at ~45MGps so should support 135MGas blocks within 3 second window...furthermore we have an improvement on the performance branch (pushed to on August 11th) that brings EcRecover to ~52MGps so 156MGas blocks. Can see before and after here:
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking?orgId=1&from=now-30d&to=now&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=besu&var-TestTitle=EcRecover%20precompile&var-TestTitle=EcRecoverCACHABLE&var-TestTitle=EcRecoverUNCACHABLE&var-TestTitle=EcRecoverUNCACHABLE2&viewPanel=panel-23

Besu team is currently looking at the newly discovered EEST opcode benchmark issues to unblock 60M.

Before those came up I think we were good for 60M and were looking at unblocking 60MGas+ by improving EcAdd, for which we have some improvements that need productionising, but is now less urgent than the opcodes.

We are also looking at general improvements that should impact opcodes/evm performance overall.

cc @vdWijden @KamilChNethermind

**siladu** 05:00
cc <@827653956955406406> - couldn't find you in TG

**bridge-bot** 05:45
<KamilChNethermind> re: **@siladu**
> Just catching up on ACDT. Not sure where the EcRecover issue that was mentioned is coming from so I'll follow up on that.
Using opcode benchmarking dashboard, our production release has EcRecover at ~45MGps so should support 135MGas blocks within 3 second window...furthermore we have an improvement on the performance branch (pushed to on August 11th) that brings EcRecover to ~52MGps so 156MGas blocks. Can see before and after here:
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking?orgId=1&from=now-30d&to=now&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=besu&var-TestTitle=EcRecover%20precompile&var-TestTitle=EcRecoverCACHABLE&var-TestTitle=EcRecoverUNCACHABLE&var-TestTitle=EcRecoverUNCACHABLE2&viewPanel=panel-23

Besu team is currently looking at the newly discovered EEST opcode benchmark issues to unblock 60M.

Before those came up I think we were good for 60M and were looking at unblocking 60MGas+ by improving EcAdd, for which we have some improvements that need productionising, but is now less urgent than the opcodes.

We are also looking at general improvements that should impact opcodes/evm performance overall.

cc @vdWijden @KamilChNethermind
https://github.com/NethermindEth/eth-perf-research/blob/main/README.md#-current-resultsfindings

**bridge-bot** 05:46
<KamilChNethermind> Aligns then with this :) 

If anyone have any other found blockers for any gas limit up till 150 please feel free to push some PR here 👆


### 2025-08-25

**bridge-bot** 18:35
<chfast> re: **@KamilChNethermind**
> Not yet at the moment - but will be working on that. Will talk with EEST team to allow Benchmarks to be written with Fusaka fork
Any timeline?


### 2025-08-26

**bridge-bot** 07:30
<KamilChNethermind> This week - figuring out few extra things

**bridge-bot** 10:30
<lferrigno> Hey guys, can someone review this very small pr https://github.com/NethermindEth/gas-benchmarks/pull/55 so the right tag dor ethrex  gets used?


### 2025-09-01

**bridge-bot** 08:18
<amezianehamlat> @KamilChNethermind I have been trying to reproduce eest tests results with kch/eest branch but couldn't make them work with besu, neither with nethermind. Other tests are working fine on both clients. Am I missing something ? sorry if that was shared elsewhere, I'm still catching up as I just came back from vacation.

**bridge-bot** 08:18
<KamilChNethermind> Hi! You were trying locally with that?

**bridge-bot** 08:18
<KamilChNethermind> What was the reason for failure?

**bridge-bot** 08:19
<KamilChNethermind> Genesis file for EEST tests is pretty big and is in git lfs - so you need to ensure to pull it

**bridge-bot** 09:11
<amezianehamlat> re: **@KamilChNethermind**
> Hi! You were trying locally with that?
Yes, trying locally with no specific genesis file. Where can I find that genesis file ?
Besu and Nethermind were returning syncing on newPayload requests, but wasn’t using the good genesis file

**bridge-bot** 09:12
<KamilChNethermind> on the kch/eest branch these should be located in "scripts/genesisfiles" path

**bridge-bot** 09:51
<amezianehamlat> With current scripts on the branch, it is using besu.json as genesis file which is 44 KiB, do I need to change it and specify zkevm one which is 177 MiB ?

**bridge-bot** 09:52
<KamilChNethermind> Yes please - specify this one, defaults on branch are not yet adjsuted

**bridge-bot** 09:52
<KamilChNethermind> There is genesis file flag for that

**bridge-bot** 12:31
<Arkenan> hey @KamilChNethermind can we merge this PR? https://github.com/NethermindEth/gas-benchmarks/pull/55

It's a 1-liner to use the "performance" tag instead of the "latest" tag for ethrex benchmarks. The "performance" tag should be more frequently updated.

**bridge-bot** 12:41
<KamilChNethermind> Yup, done!

**bridge-bot** 12:44
<Arkenan> That's great, thanks!


### 2025-09-04

**bridge-bot** 02:02
<ben_a_adams> New EIP: https://github.com/ethereum/EIPs/pull/10275

**sky.cactus** 04:35
This seems to ignore network costs associated with every transaction.  There is a substantial amount of per-transaction network cost to propagate any transaction, that I think should be covered by intrinsic cost. This is both for public mempool, and propagating the block (in the case of private mempools).

**bridge-bot** 06:49
<KamilChNethermind> Something have stalled yesterday with benchmark gathering so will spend some time and will take an opportunity to switch to a new benchmarking suite from EEST :)

**bridge-bot** 08:56
<marcin_d_s> We found one transaction which is failing after modexp gas cost increase. Increasing tx gas limit is not helping here.

Transaction: 0x6bc7ca58ebb41fccbf864c6a61df64a5e2d52123192831c643d43d3debc9ba0b

From our analysis, it is internally calling the contract: https://etherscan.io/address/0x4a5d61aba7d845bc71d4e2f2dd7c35d9c5fb55b8

Which is doing loops on modexp and then DELEGATECALL at the end. After EIP-7883 this is failing with "out of gas". Increasing transaction gas limit to 10x and 1000x is not helping. Seems like hardcoded gas values, but we still investigate it.

I'm enclosing tx traces for pectra and fusaka (actually only modexp EIPs) with 10x and 1000x initial tx gas limit.
Is here anyone knowing this contract or having some insights?

**bridge-bot** 09:10
<MarekM25> re: **@marcin_d_s**
> We found one transaction which is failing after modexp gas cost increase. Increasing tx gas limit is not helping here.

Transaction: 0x6bc7ca58ebb41fccbf864c6a61df64a5e2d52123192831c643d43d3debc9ba0b

From our analysis, it is internally calling the contract: https://etherscan.io/address/0x4a5d61aba7d845bc71d4e2f2dd7c35d9c5fb55b8

Which is doing loops on modexp and then DELEGATECALL at the end. After EIP-7883 this is failing with "out of gas". Increasing transaction gas limit to 10x and 1000x is not helping. Seems like hardcoded gas values, but we still investigate it.

I'm enclosing tx traces for pectra and fusaka (actually only modexp EIPs) with 10x and 1000x initial tx gas limit.
Is here anyone knowing this contract or having some insights?
FYI <@792404665068158998> @parithoshj

**bridge-bot** 09:29
<parithoshj> I’m ooo, but perhaps <@808969530608451584>  and or @vdWijden can have a look?

**bridge-bot** 09:39
<vdWijden> might be this? https://alignedlayer.com/

**bridge-bot** 09:55
<marcin_d_s> Some insights form AI (gemini deep research):
The sequence of operations is as follows:
1. The address of the implementation contract is pushed onto the stack.
2. Memory pointers for calldata and return data are configured.
3. *Crucially, a constant value is pushed onto the stack using a PUSH opcode (e.g., PUSH32 0x...). This constant represents the amount of gas to be forwarded to the DELEGATECALL context.*
4. The DELEGATECALL opcode is executed, consuming these values from the stack.

The presence of a PUSH opcode to specify the gas stipend, rather than the GAS opcode (0x5A), is definitive proof of a hardcoded gas limit. The contract is not dynamically calculating how much gas is available to forward; instead, it is attempting to forward a fixed, predetermined amount.
This finding provides the direct explanation for why increasing the parent transaction's gas limit is futile. The total gas available to the transaction is irrelevant if the contract itself is hardwired to only ever forward a specific, fixed amount to its sub-call. The failure is not a lack of gas in the transaction, but the contract's inability to provide the static amount of gas it has promised to the delegated call.

**bridge-bot** 10:14
<marcin_d_s> More info: contract is working fine after reverting the last-minute modexp 3x pricing.

**bridge-bot** 10:16
<MarekM25> re: **@vdWijden**
> might be this? https://alignedlayer.com/
FYI @fede_intern

**bridge-bot** 10:36
<lferrigno> I added @MauroT from Aligned. Not sure if he can see previous messages

**bridge-bot** 10:39
<lferrigno> I sent him the info

**bridge-bot** 13:54
<MauroT> re: **@marcin_d_s**
> We found one transaction which is failing after modexp gas cost increase. Increasing tx gas limit is not helping here.

Transaction: 0x6bc7ca58ebb41fccbf864c6a61df64a5e2d52123192831c643d43d3debc9ba0b

From our analysis, it is internally calling the contract: https://etherscan.io/address/0x4a5d61aba7d845bc71d4e2f2dd7c35d9c5fb55b8

Which is doing loops on modexp and then DELEGATECALL at the end. After EIP-7883 this is failing with "out of gas". Increasing transaction gas limit to 10x and 1000x is not helping. Seems like hardcoded gas values, but we still investigate it.

I'm enclosing tx traces for pectra and fusaka (actually only modexp EIPs) with 10x and 1000x initial tx gas limit.
Is here anyone knowing this contract or having some insights?
Yes, this a tx from Aligned

**bridge-bot** 13:55
<MauroT> If we can help do tell

**bridge-bot** 13:56
<vdWijden> What is it and can you change the contracts to properly forward the gas?

**bridge-bot** 13:56
<marcin_d_s> Are you able to somehow fix this contract or workflow? In current shape it will be constantly failing after Fusaka hard fork

**bridge-bot** 13:58
<MauroT> Uhm. I’m not sure. It’s mostly calling EigenLayer contracts, did any other service using eigenlayer failed ?

**bridge-bot** 13:58
<MauroT> What is the problem ?

**bridge-bot** 14:01
<marcin_d_s> In our sample only this 1 tx is failing, but we tested only 800 blocks

**bridge-bot** 14:04
<marcin_d_s> The problem is that in Fusaka there is an EIP-7883 which is increasing the proce of modexp precompile. Other failing transactions (out of gas) are fine when transaction gas limit is increased, so we don't consider it as an issue. This transaction is failing even after increasing gas limit 10x and 1000x, because it has some hardcoded gas limits (not dynamic) so increasing general gas limit of transaction is not able to fix this. This contract will be failing after Fusaka hardfork

**bridge-bot** 14:05
<MauroT> Ohhhh. I see. Yes we hardcoded the gas limit since estimation was being kinda clunky. We can set it higher to test. Do you know how much is needed ?

**bridge-bot** 14:06
<MauroT> If this is a problem it’s simple to address

**bridge-bot** 14:06
<MauroT> We can double it as a test and check later, I assume it should be enough

**bridge-bot** 14:06
<MauroT> (It was already over estimating)

**bridge-bot** 14:07
<KamilChNethermind> Modexp will be at least 3x higher? SO likely need more?

**bridge-bot** 14:07
<marcin_d_s> Most likely every modexp call will be 3x more expensive

**bridge-bot** 14:07
<marcin_d_s> we tested it without 3x (which was last-minute change) and it is passing

**bridge-bot** 14:07
<marcin_d_s> so giving it 3x more gas will solve the issue

**bridge-bot** 14:08
<vdWijden> Please just make it automatic, we plan to significantly change a bunch of gas costs for operations and these things might break in the future. If there's an issue with gas estimation, that should be addressed by node implementations, not smart contracts

**bridge-bot** 14:10
<MauroT> Let me check the code. It’s actually not being hardcoded there

**bridge-bot** 14:10
<MauroT> It’s simulating the txs*

**bridge-bot** 14:11
<MauroT> So it should be fine

**bridge-bot** 14:11
<MauroT> If the nodes gives the right gas limit it should work

**bridge-bot** 14:11
<MauroT> Do you still need us to make any change to help testing ? I can 3x it for you to test if needed

**bridge-bot** 14:12
<vdWijden> Could you share a link to the code?

**bridge-bot** 14:12
<MauroT> Sure

**bridge-bot** 14:13
<MauroT> https://github.com/yetanotherco/aligned_layer/blob/testnet/core/chainio/avs_writer.go#L79-L207

**bridge-bot** 14:15
<vdWijden> Ah I mean the call in the smart contract that calls the modexp precompile

**bridge-bot** 14:16
<MauroT> So this our respondToTask

https://github.com/yetanotherco/aligned_layer/blob/testnet/contracts/src/core/AlignedLayerServiceManager.sol#L155-L232

**bridge-bot** 14:17
<MauroT> Let me dig a bit on the Eigen calls to find the modexp

**bridge-bot** 14:36
<MauroT> https://github.com/Layr-Labs/eigenlayer-contracts/blob/2c908539863578e3fdf1bd004705c802877f0350/src/contracts/libraries/BN254.sol#L360

**bridge-bot** 14:40
<MauroT> I think it’s only called 1 or 2 times, I’m surprised it’s a problem. Most of the gas cost should be in other operations

**bridge-bot** 14:42
<MauroT> Maybe people from Eigen could confirm, but it’s mostly verifying an aggregated bls signature

**bridge-bot** 14:50
<MauroT> There is some comment of //use invalid to make gas estimation work, maybe that’s a hacky solution for something and its breaking stuff ? 

Sorry for the clunky initial response. I lacked some context of what was going on. If there is any other way for us to help do tell


### 2025-09-05

**bridge-bot** 05:48
<KamilChNethermind> Hi!

Our Performance Tests are now running on EEST!
First results are already on Modexp-repricing tests:
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40e/opcodes-benchmarking-modexp-repricing?orgId=1&from=now-6h&to=now&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=erigon&var-ClientName=geth&var-ClientName=nethermind&var-ClientName=reth&var-ClientName=besu&var-TestTitle=$__all&refresh=auto&editIndex=2

Worst scenarios after repricing which will be interesting for 100MGas+ increases are:
*besu* - tests_benchmark_test_worst_compute.py__test_worst_modexp[fork_Prague-benchmark-blockchain_test_engine_x_from_state_test-mod_vul_guido_3_even] - *27.1 MGas/s*
*geth* - tests_benchmark_test_worst_compute.py__test_worst_modexp[fork_Prague-benchmark-blockchain_test_engine_x_from_state_test-mod_even_32b_exp_40] - *29.5 MGas/s*
*geth* - tests_benchmark_test_worst_compute.py__test_worst_modexp[fork_Prague-benchmark-blockchain_test_engine_x_from_state_test-mod_exp_208_gas_balanced] - *33.1 MGas/s*
*geth* - tests_benchmark_test_worst_compute.py__test_worst_modexp[fork_Prague-benchmark-blockchain_test_engine_x_from_state_test-mod_vul_common_200n3] - *38.1 MGas/s*
*geth* - tests_benchmark_test_worst_compute.py__test_worst_modexp[fork_Prague-benchmark-blockchain_test_engine_x_from_state_test-mod_vul_common_200n2] - *38.8 MGas/s*

In case you want to check something custom or refresh the image base - these are running on your *performance-modexp* branches.

cc @vdWijden @amezianehamlat

**bridge-bot** 05:54
<KamilChNethermind> Main dashboard (with ALL EEST tests from 0.0.4 benchmark release) are running - close to an end now and obviously as EEST combined with gas-benchmark covers much more - is a bit slower - but will work on that.

Will appear soon here:
https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking?orgId=1&from=now-6h&to=now&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto&editIndex=2

**bridge-bot** 05:56
<chfast> Nice. Can we now enable full Fusaka for performance-modexp instead of testing a custom config?

**bridge-bot** 06:00
<KamilChNethermind> re: **@chfast**
> Nice. Can we now enable full Fusaka for performance-modexp instead of testing a custom config?
Will discuss with STEEL - there were some issues still with that on benchmarks-x suites. But yeah ideally I want to make performance-modexp dashboard to run fusaka branches (or whatever client teams uses) and keep monitoring on that.

**bridge-bot** 06:24
<ben_a_adams> re: **@ben_a_adams**
> New EIP: https://github.com/ethereum/EIPs/pull/10275
Updated EIP-2780 instead and proposed for Glamsterdam https://eips.ethereum.org/EIPS/eip-2780

**bridge-bot** 07:28
<ben_a_adams> Or to contextualise https://x.com/ben_a_adams/status/1963858315068244040
[attachment: file_95.jpg]


### 2025-09-09

**bridge-bot** 04:53
<siladu> Is it expected that perf-devnet-1 hasn't finalized since August 31? 
Last finalized epoch: https://dora.perf-devnet-1.ethpandaops.io/epoch/20928 (81%)
First non-finalized epoch: https://dora.perf-devnet-1.ethpandaops.io/epoch/20929 (77%)
and currently down to < 50%

I couldn't find any reference to an ongoing non-finality test on perf-devnet-1

**bridge-bot** 09:14
<parithoshj> re: **@siladu**
> Is it expected that perf-devnet-1 hasn't finalized since August 31? 
Last finalized epoch: https://dora.perf-devnet-1.ethpandaops.io/epoch/20928 (81%)
First non-finalized epoch: https://dora.perf-devnet-1.ethpandaops.io/epoch/20929 (77%)
and currently down to < 50%

I couldn't find any reference to an ongoing non-finality test on perf-devnet-1
I've been ooo since then😅
looking into it now

**bridge-bot** 09:55
<parithoshj> TLDR:
- Prysm had some RPC timeout issues and wasn't producing blocks, restarting + updating should fix this. This accounts for ~33%-ish. 
- Lighthouse-nethermind lost all peers after non finality and led to the remaining drop
- investigating teku-erigon

Fixing lighthouse-nethermind first, will fix prysm after and we should be fine again. It doesnt seem EL related for now.

**bridge-bot** 10:52
<siladu> re: **@parithoshj**
> I've been ooo since then😅
looking into it now
Me too 😁 thanks for sorting!


### 2025-09-10

**bridge-bot** 17:58
<parithoshj> re: **@siladu**
> Me too 😁 thanks for sorting!
fixed!


### 2025-09-17

**bridge-bot** 13:28
<vdWijden> Could we get a gauge with the versions here: https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking?orgId=1&from=now-3h&to=now&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto
So that we could see when a new version was used. I recently updated ours and I'm not sure if it was picked up correctly. The performance-modexp was picked up and it showed a significant improvement, but I don't see any change on the normal benchmarks

**bridge-bot** 13:34
<parithoshj> re: **@vdWijden**
> Could we get a gauge with the versions here: https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking?orgId=1&from=now-3h&to=now&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto
So that we could see when a new version was used. I recently updated ours and I'm not sure if it was picked up correctly. The performance-modexp was picked up and it showed a significant improvement, but I don't see any change on the normal benchmarks
do you want to test gotti's changes or something else? 

because gotti's changes needs a fork (felix's) to be built and run. Since it was a one-off change to the dockerfile and not the final release approach, i ad-hoc built and pushed it to the `performance` tag on dockerhub so that the benchmarker picks it up. Any future pushes to that branch basically overrides this one time test.

**bridge-bot** 13:34
<parithoshj> i can modify the builder to point to a new source, but i need to know what that source is

**bridge-bot** 13:35
<vdWijden> Gottis changes are in master now

**bridge-bot** 13:35
<vdWijden> Seems like they have been picked up after ~4 days

**bridge-bot** 13:36
<vdWijden>
[attachment: Screenshot_2025-09-17_15-30-51.png]

**bridge-bot** 13:40
<parithoshj> re: **@vdWijden**
> Gottis changes are in master now
aren't gotti's changes to the go modexp stuff?

```
# Get Go fork and build it.
RUN git clone --branch modexpfix https://github.com/GottfriedHerold/go-modexp /go-modexp```


i.e, this dockerfile: https://github.com/fjl/go-ethereum/blob/modexp-docker/Dockerfile.modexp

I dont see this change on geth master

**bridge-bot** 13:41
<vdWijden> https://github.com/ethereum/go-ethereum/pull/32576

**bridge-bot** 13:41
<vdWijden> No need for that anymore

**bridge-bot** 13:47
<parithoshj> oh nice! could you backport the required changes to these two branches? then it'll autopick up as expected:
[attachment: file_97.jpg]

**bridge-bot** 13:47
<vdWijden> I did

**bridge-bot** 13:48
<vdWijden> Thats what I'm saying. I backported on Friday and it wasn't picked up until today

**bridge-bot** 13:48
<vdWijden> (Well perf-modexp was picked up almost immediately)

**bridge-bot** 13:57
<parithoshj> There's a table at the bottom that should be the info you need. I dont see any immediate fails in the builder that would explain a delay, but let me know if it happens again and i can look into it!
[attachment: file_98.jpg]

**bridge-bot** 13:57
<parithoshj>
[attachment: file_99.jpg]


### 2025-09-22

**bridge-bot** 15:16
<ben_a_adams> ogs at 8 gas per block are a problem around 80MGas

However if you also factor in memory expansion (which you'd have to do for logging); would that take it much higher to 290M Gas?
[attachment: file_100.jpg]

**bridge-bot** 15:16
<ben_a_adams> Logs at 8 gas per byte are a problem around 80MGas

However if you also factor in memory expansion (which you'd have to do for logging); would that take it much higher to 290M Gas?
[attachment: file_100.jpg]

**bridge-bot** 15:19
<ben_a_adams> nvm; just keep reusing same memory for multiple logs


### 2025-10-03

**bridge-bot** 13:58
<KamilChNethermind> *Gathering some opinions here about Stateful benchmarking.*

In "compute" ones it is quite fine that we pre-run tests with crafted "invalid state root" blocks to warmup EVM and it does not affect anything.
In stateful warming is a bit tricky because except of "warming the code" clients likely also fetch the data from Database and put it into cache so subsequent runs are significantly faster.

Also issue with stateful scenarios on top of existing databases is that we cannot "generate" genesis which will have all setup steps - we need to execute a few (if not hundreds) of blocks which may still touch same contracts/storage slots/addresses etc - which is causing the actual test to be faster than on "cold storage" state.

Few solutions - you can either tell me which you feel (from execution client devs perspective) is the best one or suggest better:
1 - simply restart the client right before the attack - but it will make cold node, EVM and storage (which may make a bit random results). *Easiest option*
2 - restart before testing, have a warmup which will warm up and SLOAD/SSTORE using some contract which will never be tested (something we are not interested in testing yet will be effective enough to prepare the node for actual test). *More complex option.*
3 - ???? Suggestions? 

Maybe you have some options (configuration wise) which can ensure that we do not keep anything in memory and always force pick from database (which is something we need to test in this scenario)?

**bridge-bot** 14:02
<CPerezz> re: **@KamilChNethermind**
> Gathering some opinions here about Stateful benchmarking.

In "compute" ones it is quite fine that we pre-run tests with crafted "invalid state root" blocks to warmup EVM and it does not affect anything.
In stateful warming is a bit tricky because except of "warming the code" clients likely also fetch the data from Database and put it into cache so subsequent runs are significantly faster.

Also issue with stateful scenarios on top of existing databases is that we cannot "generate" genesis which will have all setup steps - we need to execute a few (if not hundreds) of blocks which may still touch same contracts/storage slots/addresses etc - which is causing the actual test to be faster than on "cold storage" state.

Few solutions - you can either tell me which you feel (from execution client devs perspective) is the best one or suggest better:
1 - simply restart the client right before the attack - but it will make cold node, EVM and storage (which may make a bit random results). Easiest option
2 - restart before testing, have a warmup which will warm up and SLOAD/SSTORE using some contract which will never be tested (something we are not interested in testing yet will be effective enough to prepare the node for actual test). More complex option.
3 - ???? Suggestions? 

Maybe you have some options (configuration wise) which can ensure that we do not keep anything in memory and always force pick from database (which is something we need to test in this scenario)?
Maybe this should be forwarded to State Bloat Research channel too?

**bridge-bot** 14:03
<KamilChNethermind> I expect that this channel have almost everyone that is on State Bloat one but yeah I can forward there as well.


### 2025-10-09

**bridge-bot** 15:55
<Arkenan> Hey @KamilChNethermind , quick PR so that benchmarks can run correctly for ethrex after snap sync is enabled by default: https://github.com/NethermindEth/gas-benchmarks/pull/63


### 2025-10-14

**mathisgd** 18:15
Hello all, Mathis from Morpho.

We know it's late in the process, but we are concerned about how breaking 7825 could be (as shared [here](https://ethereum-magicians.org/t/eip-7825-transaction-gas-limit-cap/21848/19?u=mathisgd)). The EIP isn't saying much about how breaking could it be to cap to this specific value. Also we came across [this doc](https://eips.ethereum.org/assets/eip-7825/analysis) which states that 100k transaction went above the proposed limit. This sounds like a lot, and it's very difficult to make sure that preventing them wouldn't irreversibly break stuff. Would appreciate any clarification, thanks in advance!

cc <@687974325072035882> <@792404665068158998> 

PS: sorry if it's not the right channel.

**nero_eth** 18:24
Hey, please check out this thread that covers the (quite lengthy) discussion:
https://ethereum-magicians.org/t/eip-7987-transaction-gas-limit-cap-at-2-24/24746/21

It's a trade-off between supporting a few large transaction at the expense of scaling vs. enforcing a minimum level of parallelism for smaller txs. 
Large txs are not parallelizable. Blocks with such txs are the worst-case blocks, even if we can parallelize execution (after glamsterdam and eip 7928).


### 2025-10-16

**mathisgd** 12:27
thanks for sharing, that's helpful context.


### 2025-10-21

**bridge-bot** 09:26
<KamilChNethermind> <@792404665068158998> 
https://gaslimit.pics/

Some updates maybe needed to monitor now 60M? :)

**bridge-bot** 12:42
<nero_eth> re: **@KamilChNethermind**
> <@792404665068158998> 
https://gaslimit.pics/

Some updates maybe needed to monitor now 60M? :)
it should be ready to track that already. What would you change? :)

**bridge-bot** 13:40
<KamilChNethermind> Switch that to 60 for example? :) So first chart is already 60M based only?
[attachment: file_101.jpg]

**bridge-bot** 13:40
<KamilChNethermind> Switch that to 60 for example? :) So first chart is 60M based only?
[attachment: file_101.jpg]

**bridge-bot** 13:40
<nero_eth> Yeah good point!

**bridge-bot** 13:41
<KamilChNethermind> And likely we can start some small push to see that increase anytime soon? I guess we can all agree that in current shape 60M is not a risk before Fusaka - and it will still take at least a month (unless @parithoshj made such a network of contacts to increase across multiple big stakers that it will be a matter of days :D )

**bridge-bot** 14:02
<parithoshj> re: **@KamilChNethermind**
> And likely we can start some small push to see that increase anytime soon? I guess we can all agree that in current shape 60M is not a risk before Fusaka - and it will still take at least a month (unless @parithoshj made such a network of contacts to increase across multiple big stakers that it will be a matter of days :D )
I think shortest timeline is still ~1.5-2w if we push tbh


### 2025-10-23

**bridge-bot** 12:39
<KamilChNethermind> Did Reth or Besu over a course of last 2 days pushed some significant changes to modexp performance? talking here about performance-modexp branches?

**bridge-bot** 12:52
<amezianehamlat> re: **@KamilChNethermind**
> Did Reth or Besu over a course of last 2 days pushed some significant changes to modexp performance? talking here about performance-modexp branches?
The last commit to our performance branch was 2 weeks ago, so nothing related to modexp in the last 2 days

**bridge-bot** 12:52
<KamilChNethermind> Seems then that modexp grafana chart had something cached... need to verify

**bridge-bot** 15:48
<amezianehamlat> <@968526635735326741> I don't see in the agenda the meeting that you talked about during ACDE for next wednesday on EIP repricing. Is it created with Ethereum Protocol Calls ?


### 2025-10-24

**misilva73** 07:49
Not yet, it will be created today or early next week.


### 2025-10-30

**bridge-bot** 10:15
<KamilChNethermind> FYI to every EL client who looks at Benchmarking dashboard.

We made a decision to change the approach slightly.

For now we will not be running multiple gas limits (10,30,45,60,100,150) but we will focus only on upcoming target (100).

Dashboard will be from now on answering the question "Are we ready for 100MGas Gas Limit?" with an assumption that everything which is above 4sec execution time (so basically any scenario which performs worse than 25MGas/s) is current blocker for 100MGas.

Letting you know as you may see quite a big fluctuation of results (10MGas (so very low) was making results worse in general giving bad understanding of current performance - this is because of some extra addon for requests processing/networking etc)

**bridge-bot** 10:40
<siladu> re: **@KamilChNethermind**
> FYI to every EL client who looks at Benchmarking dashboard.

We made a decision to change the approach slightly.

For now we will not be running multiple gas limits (10,30,45,60,100,150) but we will focus only on upcoming target (100).

Dashboard will be from now on answering the question "Are we ready for 100MGas Gas Limit?" with an assumption that everything which is above 4sec execution time (so basically any scenario which performs worse than 25MGas/s) is current blocker for 100MGas.

Letting you know as you may see quite a big fluctuation of results (10MGas (so very low) was making results worse in general giving bad understanding of current performance - this is because of some extra addon for requests processing/networking etc)
Why not 3 second window as we did with 60M blocks i.e. 33MGas/s for 100M?

**bridge-bot** 10:42
<KamilChNethermind> re: **@siladu**
> Why not 3 second window as we did with 60M blocks i.e. 33MGas/s for 100M?
Good question.

4 is an actual worst case barrier we should never be above.
3 is recommended - but if we are all below 4 sec barrier we can start thinking of a bump.

Machine is below hardware requirements so being below 4 is already good (where I also would prefer everyone to be below 4).

**bridge-bot** 12:47
<amezianehamlat> re: **@KamilChNethermind**
> FYI to every EL client who looks at Benchmarking dashboard.

We made a decision to change the approach slightly.

For now we will not be running multiple gas limits (10,30,45,60,100,150) but we will focus only on upcoming target (100).

Dashboard will be from now on answering the question "Are we ready for 100MGas Gas Limit?" with an assumption that everything which is above 4sec execution time (so basically any scenario which performs worse than 25MGas/s) is current blocker for 100MGas.

Letting you know as you may see quite a big fluctuation of results (10MGas (so very low) was making results worse in general giving bad understanding of current performance - this is because of some extra addon for requests processing/networking etc)
I like the new approach because it makes more focus on the real worst case. I mean even if a client has a low mgas/s for 10 mgas blocks, in practice is not an a worst case as the execution time of the block will remain under 3 or 4 seconds.

**bridge-bot** 12:47
<KamilChNethermind> re: **@amezianehamlat**
> I like the new approach because it makes more focus on the real worst case. I mean even if a client has a low mgas/s for 10 mgas blocks, in practice is not an a worst case as the execution time of the block will remain under 3 or 4 seconds.
Yup - and positive side effect is that tests are much faster :)


### 2025-11-27

**bridge-bot** 14:02
<parithoshj> any objection to be deleting perf-devnet-1? we can continue to use perf-devnet-2 for testing

**bridge-bot** 14:18
<ben_a_adams>
[attachment: file_102.jpg]


### 2025-12-03

**bridge-bot** 16:47
<KamilChNethermind> https://x.com/Cointelegraph/status/1996240641504809393
https://x.com/SharpLink/status/1995919429612519861

Seems like we all missed 150 increase :D


### 2025-12-12

**bridge-bot** 12:18
<KamilChNethermind> @shekhirin 

Seeing this errors on Reth when running some new scenarios from EEST - and it stopped processing blocks afterwards
[attachment: file_103.jpg]

**bridge-bot** 12:19
<KamilChNethermind> Or at least it feels like it stopped processing - but maybe I just get less logs for some reason right after that and I don't see Mgas/s data

**bridge-bot** 17:14
<mediocregopher> In a recent commit we modified reth to not use parallel state root on low-core machines, that WARN is a side-effect of that, could probably be presented in a clearer way. Is the machine 4 cores or less?


### 2025-12-15

**bridge-bot** 10:16
<KamilChNethermind> re: **@mediocregopher**
> In a recent commit we modified reth to not use parallel state root on low-core machines, that WARN is a side-effect of that, could probably be presented in a clearer way. Is the machine 4 cores or less?
yeah this one was quite weak like 2 CPUs

**bridge-bot** 10:17
<KamilChNethermind> Hi all!

Due to naming changes in the EELS tests and some adjustments in test generation pipeline we would need likely to reset board once more to keep full clarity of results.

We have already one backup DB with historical results (gas-limit-benchmarks-backup) and we will create another one shortly.

Sorry for that.

**bridge-bot** 13:16
<louistsai> re: **@KamilChNethermind**
> Hi all!

Due to naming changes in the EELS tests and some adjustments in test generation pipeline we would need likely to reset board once more to keep full clarity of results.

We have already one backup DB with historical results (gas-limit-benchmarks-backup) and we will create another one shortly.

Sorry for that.
Nice! please let me know when it is ready, i will check if there is any reference test needs re-labeled


### 2025-12-17

**bridge-bot** 01:17
<KamilChNethermind> One more announcement.

Can each team ensure that "performance" branches will be rebased to your most recent main branches?

Want to run one set of tests needed for Repricings of Opcodes and would be nice to have it alligned on this perf branch

**bridge-bot** 02:19
<KamilChNethermind> @FunnyGiulio 

Incorrect Usage: flag provided but not defined: -experimental.always-generate-changesets

Was that flag removed? I recall I needed it for benchmarking

**bridge-bot** 02:19
<KamilChNethermind> or is it maybe only on performance branch?

**bridge-bot** 03:31
<ben_a_adams> https://x.com/ben_a_adams/status/2001133003645321520

**bridge-bot** 03:43
<gakonst> re: **@ben_a_adams**
> https://x.com/ben_a_adams/status/2001133003645321520
Gud EIP - will push for it too

**bridge-bot** 13:27
<siladu> re: **@KamilChNethermind**
> One more announcement.

Can each team ensure that "performance" branches will be rebased to your most recent main branches?

Want to run one set of tests needed for Repricings of Opcodes and would be nice to have it alligned on this perf branch
Besu is up to date with main now.
Includes significant perf improvement for EcAdd (min 61MGas/s).
Also improvements for EcMul, AND, OR, XOR and NOT opcodes


### 2025-12-19

**bridge-bot** 08:35
<parithoshj> From Matty:
individual payload observations are now exposed on The Lab](https://lab.ethpandaops.io/ethereum/execution/payloads (https://lab.ethpandaops.io/ethereum/execution/payloads). Direct linking to the corresponding blocks. Reach out if you've got questions or want help digging into the data.

There's a filter for reference nodes, so we can use this as a way to figure out which exact blocks are bad on reference machines on mainnet and then convert those into new benchmarks and eventually stateful tests.

**bridge-bot** 08:53
<KamilChNethermind> re: **@parithoshj**
> From Matty:
individual payload observations are now exposed on The Lab](https://lab.ethpandaops.io/ethereum/execution/payloads. Direct linking to the corresponding blocks. Reach out if you've got questions or want help digging into the data.

There's a filter for reference nodes, so we can use this as a way to figure out which exact blocks are bad on reference machines on mainnet and then convert those into new benchmarks and eventually stateful tests.
AWESOME

**bridge-bot** 08:54
<KamilChNethermind> @parithoshj BTW - maybe for snapshotter or some other tool would be worth to record whole newPayload/FCU history?

So you record them exactly as they happened including reorgs etc so there are easier ways reproducing some issues which are happening on chains.

**bridge-bot** 08:54
<KamilChNethermind> So you can download snapshot and whole NP/FCU history so you can reach tip of chain without CL which may be somewhat useful

**bridge-bot** 08:55
<KamilChNethermind> Also can we know hardware for these?

**bridge-bot** 08:56
<KamilChNethermind> or "reference" means recommended hardware nodes to comapre?

**bridge-bot** 08:56
<KamilChNethermind> I'd answer myself - yes :D
[attachment: file_104.jpg]

**bridge-bot** 09:17
<MarekM25> re: **@parithoshj**
> From Matty:
individual payload observations are now exposed on The Lab](https://lab.ethpandaops.io/ethereum/execution/payloads. Direct linking to the corresponding blocks. Reach out if you've got questions or want help digging into the data.

There's a filter for reference nodes, so we can use this as a way to figure out which exact blocks are bad on reference machines on mainnet and then convert those into new benchmarks and eventually stateful tests.
woooooooow super cool

**bridge-bot** 09:17
<shekhirin> re: **@parithoshj**
> From Matty:
individual payload observations are now exposed on The Lab](https://lab.ethpandaops.io/ethereum/execution/payloads. Direct linking to the corresponding blocks. Reach out if you've got questions or want help digging into the data.

There's a filter for reference nodes, so we can use this as a way to figure out which exact blocks are bad on reference machines on mainnet and then convert those into new benchmarks and eventually stateful tests.
that's amazing, looks great!

can we see anywhere on GitHub what Docker image and with what arguments are you running?

**bridge-bot** 09:19
<MarekM25> @vdWijden 🔥
[attachment: file_105.jpg]

**bridge-bot** 09:22
<sam_cm> re: **@shekhirin**
> that's amazing, looks great!

can we see anywhere on GitHub what Docker image and with what arguments are you running?
not atm, but we can figure out a way to do this 😄

**bridge-bot** 12:28
<gakonst> The lab is an epic website, congrats guys.

**bridge-bot** 12:43
<gakonst> What's the most promising EIP to "fix" XEN atm?

**bridge-bot** 12:48
<CPerezz> re: **@gakonst**
> What's the most promising EIP to "fix" XEN atm?
Still pending measurements and tests we are working on atm based on deep branching storage retrieval.

For now 8032 is the best bet. But we still need to confirm some intuitions that otherwise would require refactoring 8032.


Ideal solution would look like: Tree-traversion-based costs.
The problem is that this would mean we have to open the trie and price after which means some stuff in block computation would require heavy refactoring.

**bridge-bot** 12:49
<CPerezz> re: **@CPerezz**
> Still pending measurements and tests we are working on atm based on deep branching storage retrieval.

For now 8032 is the best bet. But we still need to confirm some intuitions that otherwise would require refactoring 8032.


Ideal solution would look like: Tree-traversion-based costs.
The problem is that this would mean we have to open the trie and price after which means some stuff in block computation would require heavy refactoring.
Will get back once we have more data but the state-ScaleL1 effort is now quite focused on that specifically

**bridge-bot** 12:49
<ben_a_adams> re: **@gakonst**
> What's the most promising EIP to "fix" XEN atm?
BALs :)

**bridge-bot** 12:50
<CPerezz> re: **@ben_a_adams**
> BALs :)
Don't agree. But not gonna hurt neither

**bridge-bot** 12:50
<ben_a_adams> re: **@CPerezz**
> Don't agree. But not gonna hurt neither
Depends what "fix" means

**bridge-bot** 12:54
<CPerezz> re: **@ben_a_adams**
> Depends what "fix" means
I think Fusaka gas limit helps more even. You can't do state root recomputation until the last tx of XEN runs. And in a block with all-XEN txs, you will struggle no matter what.

Anyways, I don't dissagree it helps. Just don't agree on it fixes it as it doesm't tackle it at it's root

**bridge-bot** 13:51
<gakonst> One awesome feature for this page https://lab.ethpandaops.io/ethereum/execution/payloads?page=0&elClient=Reth%2CNethermind&referenceNodes=true&orderBy=block_number+desc&pageSize=100&gasUsedMin=50000000&txCountMin=300 would be a plot, x axis block number, y axis ms, 1 line per client

**bridge-bot** 13:51
<shekhirin> re: **@gakonst**
> One awesome feature for this page https://lab.ethpandaops.io/ethereum/execution/payloads?page=0&elClient=Reth%2CNethermind&referenceNodes=true&orderBy=block_number+desc&pageSize=100&gasUsedMin=50000000&txCountMin=300 would be a plot, x axis block number, y axis ms, 1 line per client
it's here https://lab.ethpandaops.io/ethereum/execution/timings

or wdym

**bridge-bot** 13:53
<gakonst> Ah great! Nitpick would color Reth orange, NM blue etc.

**bridge-bot** 21:52
<mattyevans> re: **@gakonst**
> Ah great! Nitpick would color Reth orange, NM blue etc.
Good shout, thanks. Updated!

**bridge-bot** 22:54
<shekhirin> do you guys pull latest images for each client automatically? We plan a new release early next week that should improve tail latencies (XEN) a lot

**bridge-bot** 22:57
<mattyevans> re: **@shekhirin**
> do you guys pull latest images for each client automatically? We plan a new release early next week that should improve tail latencies (XEN) a lot
We can update to 1.10 when ready. I just pushed `reth:nightly` out to our 7870 reference nodes for you.


### 2025-12-20

**bridge-bot** 00:07
<gakonst> 24048617 is interesting 
https://lab.ethpandaops.io/ethereum/execution/payloads?page=0&blockNumber=24048617&referenceNodes=true, everybody sucked on it

**bridge-bot** 04:34
<fede_intern> re: **@parithoshj**
> From Matty:
individual payload observations are now exposed on The Lab](https://lab.ethpandaops.io/ethereum/execution/payloads. Direct linking to the corresponding blocks. Reach out if you've got questions or want help digging into the data.

There's a filter for reference nodes, so we can use this as a way to figure out which exact blocks are bad on reference machines on mainnet and then convert those into new benchmarks and eventually stateful tests.
this is great. we will try to see whats needed ti integrate ethrex asap

**bridge-bot** 08:03
<parithoshj> re: **@gakonst**
> 24048617 is interesting 
https://lab.ethpandaops.io/ethereum/execution/payloads?page=0&blockNumber=24048617&referenceNodes=true, everybody sucked on it
Yup, we’re gonna have a list of blocks to investigate routinely

**bridge-bot** 09:54
<KamilChNethermind> I cannot see any timing for that bloc on the lab

**bridge-bot** 10:01
<parithoshj> re: **@KamilChNethermind**
> I cannot see any timing for that bloc on the lab
Oh i think they deployed an update to add trace links. Maybe that broke something?

@mattyevans or @sam_cm ?

**bridge-bot** 10:02
<mattyevans> Ah yeah, im about to ship a change which will allow deep-linking of older blocks, and also include a link out to tracoor. ~10min.

**bridge-bot** 10:03
<gakonst> We have been using Pyroscope in our Grafana instance. It seems like there's a lot of potential to get really deep w spans and traces to deeply understand bottlenecks, FYI in case anyone finds it interesting: https://github.com/grafana/pyroscope

Also Dani put together a perf <> tracing bridge for samply, for annotating flamegraphs, also FYI for ppl making things fast over the break 🙌 https://github.com/DaniPopes/tracing-samply

**bridge-bot** 10:05
<gakonst> re: **@gakonst**
> We have been using Pyroscope in our Grafana instance. It seems like there's a lot of potential to get really deep w spans and traces to deeply understand bottlenecks, FYI in case anyone finds it interesting: https://github.com/grafana/pyroscope

Also Dani put together a perf <> tracing bridge for samply, for annotating flamegraphs, also FYI for ppl making things fast over the break 🙌 https://github.com/DaniPopes/tracing-samply
I still feel we need a good tool for generating "worse case bytecode sequences" automated - which maximize the bytecode sequence for "cpu time over gas" https://arxiv.org/abs/1909.07220

**bridge-bot** 10:05
<gakonst> (ideas for your guys bench generation)

**bridge-bot** 10:17
<mattyevans> re: **@KamilChNethermind**
> I cannot see any timing for that bloc on the lab
All sorted now Kamil. 🙏️️️️️

**bridge-bot** 10:21
<parithoshj> re: **@gakonst**
> We have been using Pyroscope in our Grafana instance. It seems like there's a lot of potential to get really deep w spans and traces to deeply understand bottlenecks, FYI in case anyone finds it interesting: https://github.com/grafana/pyroscope

Also Dani put together a perf <> tracing bridge for samply, for annotating flamegraphs, also FYI for ppl making things fast over the break 🙌 https://github.com/DaniPopes/tracing-samply
Yeah we’ve got tracing infrastructure up too but yet to find a nice way to get it from all clients, likely defining some tracing guide lines and pushing for client implementations next year. On the 2026 roadmap 😄

**bridge-bot** 11:28
<KamilChNethermind> Carlos from our team i pushing PRs to clients who are not utilizing Pyroscope SDK so this is some first step towards better tracability of perf

**bridge-bot** 11:31
<KamilChNethermind> https://github.com/ethereum/go-ethereum/pull/33261

**bridge-bot** 11:37
<shekhirin> additionally, we use Grafana Tempo to view OTLP traces pushed from Reth -- very useful to debug slow blocks in a more structured way

**bridge-bot** 11:44
<parithoshj> re: **@shekhirin**
> additionally, we use Grafana Tempo to view OTLP traces pushed from Reth -- very useful to debug slow blocks in a more structured way
Yup same path we’re on😄


### 2025-12-22

**bridge-bot** 13:28
<shekhirin> gm guys, where the versions are coming from here? web3_clientVersion?
[attachment: file_106.jpg]

**bridge-bot** 13:57
<sam_cm> re: **@shekhirin**
> gm guys, where the versions are coming from here? web3_clientVersion?
I believe so

**bridge-bot** 13:59
<shekhirin> hmm

```

projects/oss/reth on  main [$] is 📦 v1.9.3 via 🦀 v1.92.0
❯ docker run -d -p 8545:8545 ghcr.io/paradigmxyz/reth:nightly node --http --http.api all --http.addr 0.0.0.0
0e35646e2c20c9098bd5300be28cce5c0f0e86cf51bf72de81806a48f1587845

projects/oss/reth on  main [$] is 📦 v1.9.3 via 🦀 v1.92.0
❯ cast rpc -r http://localhost:8545 web3_clientVersion
"reth/v1.9.3-62abfda/aarch64-unknown-linux-gnu"
```


are you using our nightly or building your own img?

**bridge-bot** 14:05
<sam_cm> I think we’re still running your nightly from a few days ago (those instances don’t update automatically when a new image is pushed). Can double check when I’m online 🙏

**bridge-bot** 14:05
<shekhirin> I see, then it should display the version with commit hash included in it...

**bridge-bot** 14:07
<sam_cm> Ahhh yup I see. I can investigate that, likely something on our end

**bridge-bot** 17:58
<shekhirin> I see that we have two Reth nodes rn, are they running different versions? I would assume one running release, and the other nightly? Results differ a lot 😅

https://lab.ethpandaops.io/ethereum/slots/13300064?tab=execution
[attachment: file_107.jpg]

**bridge-bot** 18:02
<lferrigno> Hey @sam_cm how can we had ethrex there?

**bridge-bot** 18:10
<fede_intern> re: **@parithoshj**
> From Matty:
individual payload observations are now exposed on The Lab](https://lab.ethpandaops.io/ethereum/execution/payloads. Direct linking to the corresponding blocks. Reach out if you've got questions or want help digging into the data.

There's a filter for reference nodes, so we can use this as a way to figure out which exact blocks are bad on reference machines on mainnet and then convert those into new benchmarks and eventually stateful tests.
@parithoshj how can we integrate ethrex here?

**bridge-bot** 18:12
<parithoshj> re: **@fede_intern**
> @parithoshj how can we integrate ethrex here?
We’re missing a nuc for running ethrex😅
The infra is in Sydney, we’re discussing what we have to reorg to get a 6th one in. Will probably take post holidays to get that reference machine in.

I’m not sure what needs doing for contributoor stats though

**bridge-bot** 20:53
<shekhirin> I see that we have two Reth nodes rn, are they running different versions? I would assume one running release, and the other nightly? Results differ a lot 😅

https://lab.ethpandaops.io/ethereum/slots/13300064?tab=execution
[attachment: file_107.jpg]

**bridge-bot** 22:40
<savidtech> re: **@parithoshj**
> We’re missing a nuc for running ethrex😅
The infra is in Sydney, we’re discussing what we have to reorg to get a 6th one in. Will probably take post holidays to get that reference machine in.

I’m not sure what needs doing for contributoor stats though
we have a PR to geth extending ethstats client (https://github.com/ethereum/go-ethereum/pull/33395) to emit a new timing event around engine_newPayload.

the end goal is for ethpandaops to run a ethstats server to collect block times from contributoors (opt in) and anyone else who wants to send us el timing data. 

i haven't looked into other client implementations yet, feed back from other client teams much appreciated

**bridge-bot** 23:55
<mattsse> re: **@savidtech**
> we have a PR to geth extending ethstats client (https://github.com/ethereum/go-ethereum/pull/33395) to emit a new timing event around engine_newPayload.

the end goal is for ethpandaops to run a ethstats server to collect block times from contributoors (opt in) and anyone else who wants to send us el timing data. 

i haven't looked into other client implementations yet, feed back from other client teams much appreciated
will try to add this as well


### 2025-12-23

**bridge-bot** 00:09
<mattsse> re: **@savidtech**
> we have a PR to geth extending ethstats client (https://github.com/ethereum/go-ethereum/pull/33395) to emit a new timing event around engine_newPayload.

the end goal is for ethpandaops to run a ethstats server to collect block times from contributoors (opt in) and anyone else who wants to send us el timing data. 

i haven't looked into other client implementations yet, feed back from other client teams much appreciated
this makes sense
tracking for reth here https://github.com/paradigmxyz/reth/issues/20578

**bridge-bot** 03:54
<sam_cm> re: **@shekhirin**
> I see that we have two Reth nodes rn, are they running different versions? I would assume one running release, and the other nightly? Results differ a lot 😅

https://lab.ethpandaops.io/ethereum/slots/13300064?tab=execution
Yeah they would've been due to different `docker pull` times - sorry. I've pinned both of them to the latest nightly release for now (https://github.com/paradigmxyz/reth/pkgs/container/reth/620615936?tag=nightly). We can automate the deployment of `nightly` images next year if it'd be useful

**bridge-bot** 05:43
<sam_cm> re: **@shekhirin**
> I see, then it should display the version with commit hash included in it...
This one is fixed going forward from here 🙏

**bridge-bot** 05:57
<sam_cm> https://grafana.observability.ethpandaops.io/public-dashboards/7fe5e822973440368a20408c4b40f1ec

We've also got this dash for these nodes to see performance over time. We'll bring these views in to Lab in the new year  🤝️️️️️

**bridge-bot** 06:58
<gakonst> BTW slowest outlier blocks seem to basically always be XEN / some N-leg symbolic arb with hundreds of state accesses OR modexp relating to Aztec/ZKSync/ZkPass txs - so we seem in a good spot across the board

**bridge-bot** 10:14
<marcin_d_s> According to current benchmarks (https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking) with fixed number of instructions (and without precompiles), these are operations performing below 100MGas/s. 

I excluded cases where Besu was the only underperforming client, it was just too often and we likely need to improve the process.

Keccak in underperforming in all clients so I propose 2x repricing, in all other cases there is at least one client performing above 100MGas/s, so it is theoretically possible to improve without repricing.

Just FYI, there is already an EIP for tripling price of Point Evaluation precompile (https://github.com/ethereum/EIPs/pull/10864) and likely we will need to reprice also EcRecover, but we need to wait for accurate benchmark data for that.
[attachment: file_108.jpg]

**bridge-bot** 10:21
<gakonst> re: **@marcin_d_s**
> According to current benchmarks (https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking) with fixed number of instructions (and without precompiles), these are operations performing below 100MGas/s. 

I excluded cases where Besu was the only underperforming client, it was just too often and we likely need to improve the process.

Keccak in underperforming in all clients so I propose 2x repricing, in all other cases there is at least one client performing above 100MGas/s, so it is theoretically possible to improve without repricing.

Just FYI, there is already an EIP for tripling price of Point Evaluation precompile (https://github.com/ethereum/EIPs/pull/10864) and likely we will need to reprice also EcRecover, but we need to wait for accurate benchmark data for that.
@marcin_d_s what is the balance bench? odd to see that gap, we'll fix cc @draganrakita @DaniPopes

**bridge-bot** 10:25
<draganrakita> re: **@gakonst**
> @marcin_d_s what is the balance bench? odd to see that gap, we'll fix cc @draganrakita @DaniPopes
We are touching State (HashMap) for SELFBALANCE (Have same path for BALANCE opcode) to fetch account and its balance, we could memorize internally so it is faster.

**bridge-bot** 10:30
<marcin_d_s> @gakonst it is this test case

@louistsai will know more about the structure of this case
[attachment: file_109.jpg]

**bridge-bot** 10:43
<marcin_d_s> It is actually selfbalance opcode, sorry for confusion.
Test source: https://github.com/ethereum/execution-specs/blob/forks/amsterdam/tests/benchmark/compute/instruction/test_account_query.py#L44-L56

**bridge-bot** 10:45
<gakonst> re: **@marcin_d_s**
> According to current benchmarks (https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking) with fixed number of instructions (and without precompiles), these are operations performing below 100MGas/s. 

I excluded cases where Besu was the only underperforming client, it was just too often and we likely need to improve the process.

Keccak in underperforming in all clients so I propose 2x repricing, in all other cases there is at least one client performing above 100MGas/s, so it is theoretically possible to improve without repricing.

Just FYI, there is already an EIP for tripling price of Point Evaluation precompile (https://github.com/ethereum/EIPs/pull/10864) and likely we will need to reprice also EcRecover, but we need to wait for accurate benchmark data for that.
ok so here it’s SELFBALANCE not BALANCE in the sheet?

**bridge-bot** 10:46
<yperbasis> re: **@marcin_d_s**
> According to current benchmarks (https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking) with fixed number of instructions (and without precompiles), these are operations performing below 100MGas/s. 

I excluded cases where Besu was the only underperforming client, it was just too often and we likely need to improve the process.

Keccak in underperforming in all clients so I propose 2x repricing, in all other cases there is at least one client performing above 100MGas/s, so it is theoretically possible to improve without repricing.

Just FYI, there is already an EIP for tripling price of Point Evaluation precompile (https://github.com/ethereum/EIPs/pull/10864) and likely we will need to reprice also EcRecover, but we need to wait for accurate benchmark data for that.
Could you include erigon please

**bridge-bot** 10:47
<marcin_d_s> re: **@gakonst**
> ok so here it’s SELFBALANCE not BALANCE in the sheet?
Yes

**bridge-bot** 10:51
<marcin_d_s> re: **@yperbasis**
> Could you include erigon please
Kamil was trying to run also Erigon, but faced some serious issues and wasn't able to finalize it. He is already at Christmas break and will retry when back (January 5th)

**bridge-bot** 10:55
<marcin_d_s> BALANCE looks fine for everyone. In the sheet should be SELFBALANCE. Again, sorry for confusion.
[attachment: file_110.jpg]

**bridge-bot** 11:09
<marcin_d_s> Fixed sheet
[attachment: file_111.jpg]

**bridge-bot** 14:28
<louistsai> re: **@marcin_d_s**
> @gakonst it is this test case

@louistsai will know more about the structure of this case
The test name might be a bit confusing now. Its structure is:

`<folder_name>_<test_name>[test_ids]`

More on the structure of `test_name`, it is `test_<opcode>_<modifier>` for most of the cases.
We are adding a target opcode label for most of the benchmark tests for clarity now.

**bridge-bot** 15:25
<fede_intern> re: **@marcin_d_s**
> According to current benchmarks (https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking) with fixed number of instructions (and without precompiles), these are operations performing below 100MGas/s. 

I excluded cases where Besu was the only underperforming client, it was just too often and we likely need to improve the process.

Keccak in underperforming in all clients so I propose 2x repricing, in all other cases there is at least one client performing above 100MGas/s, so it is theoretically possible to improve without repricing.

Just FYI, there is already an EIP for tripling price of Point Evaluation precompile (https://github.com/ethereum/EIPs/pull/10864) and likely we will need to reprice also EcRecover, but we need to wait for accurate benchmark data for that.
any way we can add ethrex to this too? we can send a PR wherever its needed to add it. we’re running ourselves already many benchmarks: https://benchmarks.ethrex.xyz/gas-benchmark-eest/

**bridge-bot** 16:04
<marcin_d_s> Fixed sheet
[attachment: file_111.jpg]

**bridge-bot** 16:32
<amezianehamlat> re: **@marcin_d_s**
> According to current benchmarks (https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking) with fixed number of instructions (and without precompiles), these are operations performing below 100MGas/s. 

I excluded cases where Besu was the only underperforming client, it was just too often and we likely need to improve the process.

Keccak in underperforming in all clients so I propose 2x repricing, in all other cases there is at least one client performing above 100MGas/s, so it is theoretically possible to improve without repricing.

Just FYI, there is already an EIP for tripling price of Point Evaluation precompile (https://github.com/ethereum/EIPs/pull/10864) and likely we will need to reprice also EcRecover, but we need to wait for accurate benchmark data for that.
Thanks @marcin_d_s, which version of Besu is used ? SDiv and SMod are almost the same algorithm/code, but show different performances. Cc @pintolu

**bridge-bot** 16:33
<marcin_d_s> re: **@amezianehamlat**
> Thanks @marcin_d_s, which version of Besu is used ? SDiv and SMod are almost the same algorithm/code, but show different performances. Cc @pintolu
performance-d1c964c

**bridge-bot** 16:34
<marcin_d_s> re: **@fede_intern**
> any way we can add ethrex to this too? we can send a PR wherever its needed to add it. we’re running ourselves already many benchmarks: https://benchmarks.ethrex.xyz/gas-benchmark-eest/
Yes, we want to have all EL clients

**bridge-bot** 16:35
<marcin_d_s> And plan to add Ethrex and Erigon early 2026

**bridge-bot** 17:10
<pintolu> re: **@amezianehamlat**
> Thanks @marcin_d_s, which version of Besu is used ? SDiv and SMod are almost the same algorithm/code, but show different performances. Cc @pintolu
We haven't merged that PR yet AFAIK

**bridge-bot** 17:10
<amezianehamlat> re: **@amezianehamlat**
> Thanks @marcin_d_s, which version of Besu is used ? SDiv and SMod are almost the same algorithm/code, but show different performances. Cc @pintolu
Just checked, the PR is not merged yet so the results make sens and SDIV and DIV should be much better when the code is aligned with SMOD


### 2025-12-24

**bridge-bot** 19:20
<parithoshj> Will from erigon managed to get their node working on perf-devnet-2! :D


### 2025-12-25

**bridge-bot** 23:37
<KamilChNethermind> @sam_cm @mattyevans looking at dash for the tip of chain processing Nethermind uses some pretty old 1.35.2 - can we also ask for a bump to use master branch so it is a bit better?

Also wondering how we can use this monitoring capability for upcoming changes - not necessarily backwards compatible like DB schema changes - any chance to add one more machine then for Nethermind running in such mode?


### 2025-12-26

**bridge-bot** 10:03
<parithoshj> re: **@KamilChNethermind**
> @sam_cm @mattyevans looking at dash for the tip of chain processing Nethermind uses some pretty old 1.35.2 - can we also ask for a bump to use master branch so it is a bit better?

Also wondering how we can use this monitoring capability for upcoming changes - not necessarily backwards compatible like DB schema changes - any chance to add one more machine then for Nethermind running in such mode?
maybe worth it for us to look into a "bring your own machine" sorta approach, so that each client team can run it however they like and just push data our way + we keep our reference machines as a comparison point for how the defaults work.

**bridge-bot** 20:04
<KamilChNethermind> Questiosn to EL client teams:

1. Do you have a way to drop all the history of blocks and receipts without need to resync? 
2. Do you support a possibility to not sync history till specific block (or specify not to sync it at all)?
3. If i will have a static peer without history at all, ocf . will your clients be able to sync from this one?
4. Do you expect any performance gain on tip of chain processing if there is no history on the node?

**bridge-bot** 20:17
<vdWijden> 1. No (we can only drop pre-merge history)
2. No
3. No
4. No


### 2025-12-29

**bridge-bot** 19:28
<parithoshj> perf-devnet-2 snapshots were successful!! :D
https://ethpandaops.io/data/snapshots/?snapshot-network=more&more-snapshot-network=perf-devnet-2

So we can continue with sync tests + bloating. @CPerezz has also deployed contracts in there which can be used by future tests. This would give us a really large state to run our local tests on for the future.

**bridge-bot** 20:06
<KamilChNethermind> Nice so we can now revive stateful tests also


### 2025-12-30

**bridge-bot** 08:15
<CPerezz> re: **@KamilChNethermind**
> Nice so we can now revive stateful tests also
Yesss!!!

**bridge-bot** 17:18
<parithoshj> validator key reorging is done now @CPerezz ! feel free to bloat or conduct tests again!

There are no validators on nimbus-besu for now on request. Nethermind still has validators though.


### 2025-12-31

**bridge-bot** 10:49
<CPerezz> re: **@parithoshj**
> validator key reorging is done now @CPerezz ! feel free to bloat or conduct tests again!

There are no validators on nimbus-besu for now on request. Nethermind still has validators though.
Thanks for the awesome work on that! I appreciate it a lot


### 2026-01-05

**bridge-bot** 04:27
<mattyevans> re: **@sam_cm**
> Yeah they would've been due to different docker pull times - sorry. I've pinned both of them to the latest nightly release for now (https://github.com/paradigmxyz/reth/pkgs/container/reth/620615936?tag=nightly). We can automate the deployment of nightly images next year if it'd be useful
👋 We've automated `nightly` builds for reth and `master` for nethermind on the 7870 reference nodes backing the The Lab. If any other clients would rather we use something closer to nightly, let us know we are happy to tweak.

**bridge-bot** 17:56
<KamilChNethermind> re: **@mattyevans**
> 👋 We've automated nightly builds for reth and master for nethermind on the 7870 reference nodes backing the The Lab. If any other clients would rather we use something closer to nightly, let us know we are happy to tweak.
which ones we should look at? I see nodes with prefix "utility" and "sigma"

**bridge-bot** 17:56
<KamilChNethermind> Results are often quite different


### 2026-01-06

**bridge-bot** 01:51
<mattyevans> re: **@KamilChNethermind**
> which ones we should look at? I see nodes with prefix "utility" and "sigma"
We've made some further UI tweaks to more clearly distinguish reference vs non-reference nodes, and to surface more detailed hardware specs for both clusters.

The util cluster had history expiry enabled across all clients, while sigma did not. These are now aligned with it disabled on both.

We've also started pushing OTLP traces for reth today. I can do the same for Nethermind if support is there(?) and you think it'd be useful.

**bridge-bot** 02:21
<siladu> re: **@mattyevans**
> We've made some further UI tweaks to more clearly distinguish reference vs non-reference nodes, and to surface more detailed hardware specs for both clusters.

The util cluster had history expiry enabled across all clients, while sigma did not. These are now aligned with it disabled on both.

We've also started pushing OTLP traces for reth today. I can do the same for Nethermind if support is there(?) and you think it'd be useful.
"history expiry enabled" is a bit slippery. This should be the default for all clients using snap sync I believe. At least for Besu, "enabling" it is only really relevant if you have an existing node to prune. I think the cleanest thing is to use freshly snap synced nodes.

**bridge-bot** 10:38
<pintolu> re: **@marcin_d_s**
> According to current benchmarks (https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking) with fixed number of instructions (and without precompiles), these are operations performing below 100MGas/s. 

I excluded cases where Besu was the only underperforming client, it was just too often and we likely need to improve the process.

Keccak in underperforming in all clients so I propose 2x repricing, in all other cases there is at least one client performing above 100MGas/s, so it is theoretically possible to improve without repricing.

Just FYI, there is already an EIP for tripling price of Point Evaluation precompile (https://github.com/ethereum/EIPs/pull/10864) and likely we will need to reprice also EcRecover, but we need to wait for accurate benchmark data for that.
only getting around to discuss this internally within the team. MOD and SMOD share most of the code on our side, though MOD is much slower. SMOD additional work has to do with sign inversion at the start and end so it should actually be the slowest and not the fastest (on the worst case). This looks fishy to me. I wonder what inputs are you using for MOD and SMOD or question what's actually going on there.

**bridge-bot** 17:16
<chfast> re: **@pintolu**
> only getting around to discuss this internally within the team. MOD and SMOD share most of the code on our side, though MOD is much slower. SMOD additional work has to do with sign inversion at the start and end so it should actually be the slowest and not the fastest (on the worst case). This looks fishy to me. I wonder what inputs are you using for MOD and SMOD or question what's actually going on there.
You need to prepare a special chain of values for MOD to keep the results within a specific range as long as possible (every MOD operation reduces the value). Maybe this approach doesn't resonate with your SMOD implementation.


### 2026-01-08

**bridge-bot** 10:04
<amezianehamlat> re: **@marcin_d_s**
> According to current benchmarks (https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking) with fixed number of instructions (and without precompiles), these are operations performing below 100MGas/s. 

I excluded cases where Besu was the only underperforming client, it was just too often and we likely need to improve the process.

Keccak in underperforming in all clients so I propose 2x repricing, in all other cases there is at least one client performing above 100MGas/s, so it is theoretically possible to improve without repricing.

Just FYI, there is already an EIP for tripling price of Point Evaluation precompile (https://github.com/ethereum/EIPs/pull/10864) and likely we will need to reprice also EcRecover, but we need to wait for accurate benchmark data for that.
Hi @marcin_d_s 👋,
We would like to reproduce the numbers, what are the fixtures or inputs you were using to get the numbers ? is fixtures release benchmark v0.0.6 ?
Could you share the fixtures version you used when sharing opcode performance numbers ?

**bridge-bot** 10:52
<KamilChNethermind> re: **@KamilChNethermind**
> @FunnyGiulio 

Incorrect Usage: flag provided but not defined: -experimental.always-generate-changesets

Was that flag removed? I recall I needed it for benchmarking
@FunnyGiulio @mlnfltv any info on that? Is the name for flag changes or sth?

**bridge-bot** 11:48
<shekhirin> gm guys, where can we see when new images were deployed? Looks like around 2am Reth got updated and it improved p50, want to know what was the version before and  after :)
[attachment: file_112.jpg]

**bridge-bot** 11:48
<shekhirin> gm guys, where can we see what new images were deployed? Looks like around 2am Reth got updated and it improved p50, want to know what was the version before and  after :)
[attachment: file_112.jpg]

**bridge-bot** 12:10
<FunnyGiulio> re: **@KamilChNethermind**
> @FunnyGiulio @mlnfltv any info on that? Is the name for flag changes or sth?
Seems like that branch was erronously either reverted or never mergex

**bridge-bot** 12:11
<KamilChNethermind> Will try completly without this flag but as I recall it was needed for gas benchmarks

**bridge-bot** 12:11
<KamilChNethermind> Need that for 7904 purpose

**bridge-bot** 12:11
<FunnyGiulio> Yes it was

**bridge-bot** 12:11
<KamilChNethermind> Will update later

**bridge-bot** 12:11
<FunnyGiulio> And it provably still is

**bridge-bot** 12:11
<KamilChNethermind> 7904 is generated a bit differently

**bridge-bot** 12:11
<KamilChNethermind> So maybe not but will let you know

**bridge-bot** 12:11
<KamilChNethermind> As there are no huge reorgs

**bridge-bot** 12:11
<FunnyGiulio> But right now our maon branch is generally a bit regressed so we need to figure out some stuff

**bridge-bot** 13:00
<KamilChNethermind> re: **@shekhirin**
> gm guys, where can we see what new images were deployed? Looks like around 2am Reth got updated and it improved p50, want to know what was the version before and  after :)
Actually would be nice to have such info on Grafana or sth - so we can corellate such charts with versions

**bridge-bot** 13:00
<KamilChNethermind> As we have on gas benchmarks as I recall

**bridge-bot** 13:01
<KamilChNethermind> @shekhirin can you link this chart?

**bridge-bot** 13:01
<shekhirin> https://lab.ethpandaops.io/ethereum/execution/timings -> last 7d -> scroll to the bottom

**bridge-bot** 13:02
<KamilChNethermind> nice, thanks!

**bridge-bot** 13:04
<KamilChNethermind> We also merged one thing recently but it was like 3-4% so may not be that visible

**bridge-bot** 13:09
<marcin_d_s> re: **@amezianehamlat**
> Hi @marcin_d_s 👋,
We would like to reproduce the numbers, what are the fixtures or inputs you were using to get the numbers ? is fixtures release benchmark v0.0.6 ?
Could you share the fixtures version you used when sharing opcode performance numbers ?
Hi @amezianehamlat ! I used a data from https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking
Under the hood it uses test cases with fixed opcode counts. There will be a new iteration of these, most likely tomorrow.
@louistsai is an expert in fixed opcode test cases


### 2026-01-09

**bridge-bot** 05:48
<mlnfltv> re: **@KamilChNethermind**
> @FunnyGiulio @mlnfltv any info on that? Is the name for flag changes or sth?
That flag was only added to the `performance` branch. I've now ported it to `main` branch too so you should be good to go

**bridge-bot** 05:58
<sam_cm> re: **@shekhirin**
> gm guys, where can we see what new images were deployed? Looks like around 2am Reth got updated and it improved p50, want to know what was the version before and  after :)
We'll add it to Lab, but for now I've added annotations to this dash: https://grafana.observability.ethpandaops.io/goto/qKXJpa4vR?orgId=1 (same data)

Should be able to view all clients up the top, and then per-client annotations in the client deep dives

**bridge-bot** 08:36
<amezianehamlat> re: **@marcin_d_s**
> Hi @amezianehamlat ! I used a data from https://grafana.observability.ethpandaops.io/d/feo4ronhsqv40d/opcodes-benchmarking
Under the hood it uses test cases with fixed opcode counts. There will be a new iteration of these, most likely tomorrow.
@louistsai is an expert in fixed opcode test cases
@louistsai where can I find fixed opcode test cases ?

**bridge-bot** 08:37
<louistsai> re: **@amezianehamlat**
> @louistsai where can I find fixed opcode test cases ?
All of them are under this folder, please match the test name there, thanks
https://github.com/ethereum/execution-specs/tree/forks/amsterdam/tests/benchmark/compute

**bridge-bot** 08:56
<shekhirin> re: **@sam_cm**
> We'll add it to Lab, but for now I've added annotations to this dash: https://grafana.observability.ethpandaops.io/goto/qKXJpa4vR?orgId=1 (same data)

Should be able to view all clients up the top, and then per-client annotations in the client deep dives
says `Access denied to this dashboard` for me, user `reth-shekhirin`

**bridge-bot** 23:39
<KamilChNethermind> @sam_cm 

Where I can find startup params for Nethermind?


### 2026-01-10

**bridge-bot** 01:40
<KamilChNethermind> re: **@mlnfltv**
> That flag was only added to the performance branch. I've now ported it to main branch too so you should be good to go
New tests are started now so hope it will pick up erigon properly


### 2026-01-12

**bridge-bot** 07:15
<sam_cm> re: **@KamilChNethermind**
> @sam_cm 

Where I can find startup params for Nethermind?
https://notes.ethereum.org/@samcm/7870-execution-args-12-jan These will take a little while to add to lab/grafana, so i've done a one-time snapshot of the args we're using for all clients. LMK if anyone would like these params changed 🙏

**bridge-bot** 08:02
<mattyevans> re: **@fede_intern**
> @parithoshj how can we integrate ethrex here?
ethrex is now included here. only from our util cluster, still working through obtaining space in sigma/sydney cluster.


### 2026-01-14

**bridge-bot** 11:21
<marcin_d_s> Analyzing of gas-benchmarks (the ones with fixed 100M gas blocks).

Plenty of data is missing, unfortunately, but there are many actions which can be done based on available data.

A few scenarios performing extremely badly (below 10MGas/s), to be checked by devs from Besu, Geth, Erigon and Ethrex.

For increasing block gas limit to 75M, we need all scenarios to perform at least 18.75 MGas/s (for 4s blocks; and would be good to have it at 25 MGas/s for 3s blocks). All scenarios performing under this requirement are marked red.

For the future we want all scenarios to perform at least 60 MGas/s. Slower ones are marked yellow.

On protocol level, based on this data, only Point Evaluation precompile is performing below 60 MGas/s. In all other scenarios there is at least one client performing above this threshold, so it is theoretically possible to optimize clients to process everything above 60 MGas/s (except point eval).
[attachment: file_113.jpg]

**bridge-bot** 11:31
<marcin_d_s> Link to doc for better visibility: https://docs.google.com/spreadsheets/d/137wrHKGXG4Hb4a3G1zICGl1U34AiNT3W9iEimrzxpXQ/edit?usp=sharing

**bridge-bot** 14:27
<marcin_d_s> Analyzing of gas-benchmarks (the ones with fixed 100M gas blocks).

Plenty of data is missing, unfortunately, but there are many actions which can be done based on available data.

A few scenarios performing extremely badly (below 10MGas/s), to be checked by devs from Besu, Geth, Erigon and Ethrex.

For increasing block gas limit to 75M, we need all scenarios to perform at least 18.75 MGas/s (for 4s blocks; and would be good to have it at 25 MGas/s for 3s blocks). All scenarios performing under this requirement are marked red.

For the future we want all scenarios to perform at least 60 MGas/s. Slower ones are marked yellow.

On protocol level, based on this data, only Point Evaluation precompile is performing below 60 MGas/s. In all other scenarios there is at least one client performing above this threshold, so it is theoretically possible to optimize clients to process everything above 60 MGas/s (except point eval).
[attachment: file_113.jpg]

**bridge-bot** 15:21
<amezianehamlat> re: **@marcin_d_s**
> Analyzing of gas-benchmarks (the ones with fixed 100M gas blocks).

Plenty of data is missing, unfortunately, but there are many actions which can be done based on available data.

A few scenarios performing extremely badly (below 10MGas/s), to be checked by devs from Besu, Geth, Erigon and Ethrex.

For increasing block gas limit to 75M, we need all scenarios to perform at least 18.75 MGas/s (for 4s blocks; and would be good to have it at 25 MGas/s for 3s blocks). All scenarios performing under this requirement are marked red.

For the future we want all scenarios to perform at least 60 MGas/s. Slower ones are marked yellow.

On protocol level, based on this data, only Point Evaluation precompile is performing below 60 MGas/s. In all other scenarios there is at least one client performing above this threshold, so it is theoretically possible to optimize clients to process everything above 60 MGas/s (except point eval).
Hey @marcin_d_s,
Related to empty cells on besu, is that related to this scenario 
```

~/fixtures/blockchain_tests/benchmark/compute/instruction/account_query/extcode_ops.json
```

I see that there is a first block that is really big, around ~180 GigaGas and then a second block with 100 mgas used to gather the metrics. The issue I see is that over http with newPayload, it could cause issues. Using blockchain tests I see that even with 2 Ggas/s, it is still taking 85 seconds to execute.
```

ethereum/evmtool/build/install/evmtool/bin/evmtool  block-test ~/fixtures/blockchain_tests/benchmark/compute/instruction/account_query/extcode_ops.json
Considering tests/benchmark/compute/instruction/test_account_query.py::test_extcode_ops[fork_Prague-benchmark-gas-value_100M-blockchain_test-opcode_EXTCODECOPY]
Block 1 (0x89b7d332bc3c0f8c7a8d11e1b54ef90545ba8f60ec1ed5e1dddf57491a35ffff) Imported in 85132.72 ms (2170.79 MGas/s)
Block 2 (0x39ee3dc039b6f7d11605564d703f640f522ffc <clipped message>

**bridge-bot** 16:05
<amezianehamlat> And which besu version you used for the test, I guess performance but would like to double check.


### 2026-01-15

**bridge-bot** 08:29
<amezianehamlat> To give more data from our tests, this is the throughput I get from blockchain tests with the same inputs for the red and empty cells
[attachment: file_114.jpg]

**bridge-bot** 08:29
<marcin_d_s> @amezianehamlat This big block is a part of preparation phase, not actual test. It would be really helpful to increase timeout in Besu

**bridge-bot** 08:29
<marcin_d_s> At least on performance branch

**bridge-bot** 08:31
<amezianehamlat> It seems to be already configured, at least on gas-benchmarks main branch, which branch are you using for gas-benchmarks : https://github.com/NethermindEth/gas-benchmarks/blob/main/scripts/besu/docker-compose.yaml#L42

**bridge-bot** 19:21
<gakonst> @sam_cm  @parithoshj do you mind bumping nightly reth on panda lab

**bridge-bot** 19:58
<mattyevans> re: **@gakonst**
> @sam_cm  @parithoshj do you mind bumping nightly reth on panda lab
This should auto bump itself within ~60min. I can take a look shortly when at my computer and push it through if it hasn't.

Update: Looks to have been picked-up.


### 2026-01-23

**bridge-bot** 19:25
<shekhirin> new Reth image finished building, can you bump please 🙏

**bridge-bot** 19:34
<mattyevans> re: **@shekhirin**
> new Reth image finished building, can you bump please 🙏
That's done. I've also shortened the polling interval for The Lab auto image updates for you, from 60min -> 15min.

**bridge-bot** 21:34
<gakonst> @mattyevans is this also on the infra running here? https://grafana.observability.ethpandaops.io/public-dashboards/7fe5e822973440368a20408c4b40f1ec — think would be great to surface that better, or to make the public dashes clickable, cuz the “Client Versions” panel is pretty hard to work w atm

**bridge-bot** 22:43
<mattyevans> re: **@gakonst**
> @mattyevans is this also on the infra running here? https://grafana.observability.ethpandaops.io/public-dashboards/7fe5e822973440368a20408c4b40f1ec — think would be great to surface that better, or to make the public dashes clickable, cuz the “Client Versions” panel is pretty hard to work w atm
Yeah same infra. Had a quick look into it - we do have version annotations, however they're not showing on the public dashboard, it seems we'll need to upgrade graf to fix. Client versions panel UX agreed could be better. Will take a look at both next week and get some changes sorted.

**bridge-bot** 23:54
<gakonst> re: **@mattyevans**
> That's done. I've also shortened the polling interval for The Lab auto image updates for you, from 60min -> 15min.
could u pull nightly once more — not sure this auto pull works


### 2026-01-24

**bridge-bot** 00:25
<mattyevans> re: **@gakonst**
> could u pull nightly once more — not sure this auto pull works
Showing 1.10.2-VERGEN_I now, but I’ve given it a kick for good measure.


### 2026-01-26

**bridge-bot** 18:54
<fede_intern> thanks for updating ethrex, ethereum will win!
[attachment: file_115.jpg]

**bridge-bot** 20:13
<jrchatruc> hey, just a heads up, we are adopting the reth's p50 and p99 metrics using the metrics-exporter-prometheus library, which doesn't really show live data for every block but rather some processed moving average (you can see in the graph those latency peaks on nethermind, we have similar peaks as well, but they are "hidden" by the metric)
[attachment: file_116.jpg]


### 2026-01-27

**bridge-bot** 00:05
<mattyevans> re: **@gakonst**
> @mattyevans is this also on the infra running here? https://grafana.observability.ethpandaops.io/public-dashboards/7fe5e822973440368a20408c4b40f1ec — think would be great to surface that better, or to make the public dashes clickable, cuz the “Client Versions” panel is pretty hard to work w atm
You should be able to access this dashboard with annotations by authenticating against our Observability Grafana instance. If you need creds (or a reset), let me know. Unfortunately, annotations on public dashboards seem pretty buggy. https://grafana.observability.ethpandaops.io/goto/lAnJGkNvg?orgId=1

**bridge-bot** 00:06
<KamilChNethermind> On the Lab we need some branch which is likely less frequently pushed as it makes Nethermind appear so many times in 7d :D

**bridge-bot** 00:06
<KamilChNethermind> hard to tell the imporvement or not :D

**bridge-bot** 00:07
<KamilChNethermind> @mattyevans can you maybe use "performance" tag? Would be maybe slightly better

**bridge-bot** 00:08
<KamilChNethermind> We only push here once in a time to rebase to master and pushing some perf related changes before they reach master - but will be for sure less frequent (unless <@316280621783580673> goes crazy)

**bridge-bot** 00:09
<KamilChNethermind> it can be either performance from nethermindeth/nethermind or from ethpandaops/nethermind

**bridge-bot** 00:09
<KamilChNethermind> ethpandaops one is autoupdating so maybe better

**bridge-bot** 00:17
<mattyevans> re: **@KamilChNethermind**
> ethpandaops one is autoupdating so maybe better
No worries, thats rolling out now, using `ethpandaops/nethermind:performance`.

**bridge-bot** 00:19
<KamilChNethermind> I see some battle here on The Lab stats... Will need to unveil a secret weapon in Neth soon to remain on top and let everyone still have some fun catching up... :D

**bridge-bot** 02:15
<gakonst> re: **@KamilChNethermind**
> I see some battle here on The Lab stats... Will need to unveil a secret weapon in Neth soon to remain on top and let everyone still have some fun catching up... :D
it’s been a strong week for all teams last 7 days or so

**bridge-bot** 02:16
<gakonst> starting to look more in our p50 next

**bridge-bot** 02:16
<gakonst> gg gl everyone

**bridge-bot** 10:56
<KamilChNethermind> Game Over
[attachment: file_117.jpg]

**bridge-bot** 11:41
<KamilChNethermind> Game Over
[attachment: file_117.jpg]


### 2026-02-04

**bridge-bot** 10:20
<shekhirin> gm! Can we check what happened to Reth on the dashboard?
[attachment: file_118.jpg]

**bridge-bot** 10:20
<shekhirin> we updated our Dockerfile yesterday to enable AVX2 by default, maybe this broke something

**bridge-bot** 10:21
<sam_cm> Pinged in discord @shekhirin but it looks like the `nightly` image is broken? It doesn't have a `linux/amd64` image in the manifest 🙏

**bridge-bot** 16:32
<shekhirin> ^ fixed

**bridge-bot** 16:32
<shekhirin> do you have metrics in Grafana for Reth node that you display on lab dashboard? couldn't find among all data sources

**bridge-bot** 16:34
<fede_intern> re: **@KamilChNethermind**
> Game Over
great work! we got some new PRs coming. this initiative has been great for teams to engage in a healthy competition and do their best to make ethereum better

**bridge-bot** 16:35
<fede_intern> ethproof and this initiative are one of the best ethereum did in the last few years


### 2026-02-05

**bridge-bot** 01:17
<gakonst> @KamilChNethermind we fucked up a release last ngith w/ some newer asm instructions on docker but should be gud now


### 2026-02-06

**bridge-bot** 17:26
<gakonst> Hello folks! What is latest here?


### 2026-02-09

**bridge-bot** 15:27
<fede_intern> https://github.com/paradigmxyz/reth/pull/21884

**bridge-bot** 15:27
<fede_intern> let's all do the same and pump the numbers

**bridge-bot** 15:27
<fede_intern> we are in the pentium 4 era

**bridge-bot** 15:29
<gakonst> this is for cperez’s work it’s totally unrelated to the pandas stuff / newPayload latencies what are you talking about lol 😆 maybe you hooked on the wrong thing on your infra & you got confused!

**bridge-bot** 15:31
<fede_intern> sure, i'm not gonna explain it here, i will write a blogpost. it's all a joke

**bridge-bot** 15:33
<CPerezz> re: **@gakonst**
> this is for cperez’s work it’s totally unrelated to the pandas stuff / newPayload latencies what are you talking about lol 😆 maybe you hooked on the wrong thing on your infra & you got confused!
Some context for the ones that aren't aware:
- https://ethresear.ch/t/a-small-step-towards-data-driven-protocol-decisions-unified-slowblock-metrics-across-clients/23907
- https://github.com/paradigmxyz/reth/pull/21433

**bridge-bot** 15:34
<fede_intern> let's all send everything to the background and measure what we prefer to get bigger numbers. we're all gonna end in the same thing

**bridge-bot** 15:39
<CPerezz> re: **@fede_intern**
> let's all send everything to the background and measure what we prefer to get bigger numbers. we're all gonna end in the same thing
You should check the post and look at the PR. Unsure what you mean with this. But this metrics were created checking with all clients.

So unsure there's any criticism to do here 😕

**bridge-bot** 15:41
<fede_intern> my criticism is not in the change of the metric

**bridge-bot** 15:42
<fede_intern> the funny thing to me is that all these games are useless in the staking or blockbuilding world. anyways, i will write a blogpost explaining things. you can read it if you are interested

**bridge-bot** 15:47
<gakonst> Yeah - you’re wrong, stay on topic as you’re distracting us with your Reth beef from the substance of this chat. Interested parties can read the blog. Thx for taking the time.

**bridge-bot** 16:52
<FunnyGiulio> re: **@fede_intern**
> the funny thing to me is that all these games are useless in the staking or blockbuilding world. anyways, i will write a blogpost explaining things. you can read it if you are interested
I don't understand, are you saying that optimizing clients is not a worthwhile endeavour because we have not reached that bottleneck? if so, our client are also used by L2s so optimizing does help us

**bridge-bot** 16:55
<timbeiko> @fede_intern your last few messages are stretching the definition of "friendly" competition 😄

It's one thing for you to disagree with the approaches taken, and you're welcome to propose better ones, but IMO we should avoid trivializing others' work or calling it useless. You said yourself we should do our best to make Ethereum better and keeping this channel high signal and fun for people to engage in is one of the simple but very impactful ways to do this!


### 2026-02-19

**taulepton_** 20:05
This effort looks really interesting. I’m wondering whether the instrumentation approach here could be extended or repurposed to evaluate performance in a zkVM context. Obviously, not all metrics would translate directly, and the units might need to shift (e.g. wall-clock time → cycle count/constraint cost), but at a high level, this feels like a potentially useful direction. cc: <@774033563732541451> <@427491045308235776> 

Ref: https://hackmd.io/@jsign/eth-zisk-air-cost-reth-ethrex

**kevaundray** 20:06
Thats the current plan 🙂 

We currently re-use the same benchmarking test cases too

**taulepton_** 20:07
nice!


### 2026-06-30

**minage_17933** 23:53
[attachment: image.jpeg]
[attachment: image.jpeg]


### 2026-08-24

**misilva73** 08:14
<@412614104222531604> and <@577788234810130432> , the benchmarking folks were discussing that it would be good to either update bloatnet to glamsterdam spec or to launch a stateful devnet where we could further test if 200M is safe. The idea would be to have a more realistic network than the benhcmarking we are doing (a CL running together with EL, mainnet style loads, syncing, BD compaction, etc.)

Do you have an opinion of what the right way to do this would be? If we were already planning on launching such a devnet, would it make sense to do it earlier so we can uncover issues in time for the testnets?

**barnabasbusa** 08:19
we will do a large a network in the coming week or next. Cc <@199561711278227457>

**misilva73** 08:26
will you use mainnet state?

**misilva73** 08:26
cc <@508125616940515329> , <@703742742135570499>

**qu0b** 08:34
I assume we are going to have a shadowfork off mainnet, is that something you are looking to test with this?

**qu0b** 08:36
How would you look if 200M is safe on a testnet vs benchmarking tooling that we have now?

**parithosh** 08:54
So we'd do a sepolia shadowfork before the sepolia network goes live anyway. is that enough of a network for you guys or would you prefer having a mainnet one on top? the benefit of the sepolia sf is that its a part of the regular fork testing schedule and we'd have way more nodes (like 20-30) vs the mainnet shadowfork we'd do purely for gas limit testing that can likely have like 5-10 nodes (more expensive + unexpected network)

**jochembrouwer** 09:01
Let me figure out if sepolia has some prestate we can use to run some state-heavy benchs on

**parithosh** 09:20
if not we can ofc still do the mainnet shadowfork

**misilva73** 10:50
What is the state size on sepolia? It is not as much about having the actual mainnet state, but rather having an equivalently sized state

**misilva73** 10:55
If I recall correctly,  we can get three main things that we currently don't have: 
1. A more realistic environment where we also account for CL processing load
3. Long-living load tests (i.e., we spam the network for many consecutive blocks instead of running a single block at client start)
2. Syncing benchmarks

Am I missing something, <@508125616940515329> ?

**jochembrouwer** 11:05
If we compare to benchmarkoor then yes those points listed are correct. The main point is that in benchmarkoor we have a mock-CL and here we have an actual CL. Also note that in benchmarkoor we *re-execute blocks*. On the live network, we also test the block builder (somewhat), which is not part of benchmarkoor. (That is EL-only block *re-execution* what we bench)
On the live network, especially the propagation times are interesting. If we hit a slow block, we can see how this spreads over the network (or not), and if this has any adverse effects.
The interesting part here, which is what we should test, is how the mix of clients performs in the benchmark situations. If 1 client is slow in a particular situation then another client could be fast in this situation. So they balance each other out 🤔 
What I think what we should do is to hook up the benchmark generator on top of this live network. Via that, we can run the benchmarks via the block builder, and now test this over the network.
I'll prep using buildoor for this 👍  

For the syncing benchmarks, this is also a good point, clients can choose to re-execute blocks in Glamsterdam if they have the state for a specific Glamsterdam block, but they can also choose to directly apply the BAL state diff on top of the previous block to land at the correct state. This speeds up the sync time 😄

**qu0b** 11:09
> On the live network, especially the propagation times are interesting. If we hit a slow block, we can see how this spreads over the network (or not), and if this has any adverse effects.

What does a real CL give you that a mock - CL and fuzzing engine API calls does not?

**qu0b** 11:10
> Long-living load tests (i.e., we spam the network for many consecutive blocks instead of running a single block at client start)

Our current devnet has 200M gas limit, are you looking to spam with greater than 200m gas limit? How is a 200M gas limit an enabler from Long-living load tests?

**misilva73** 11:13
My assumption is that the mock CL is not spending a lot of processing and IO time on the CL things and a real network would. For example, the real network would have the process attestations while the mock CL does not. Is this not correct?

**qu0b** 11:14
> The interesting part here, which is what we should test, is how the mix of clients performs in the benchmark situations. If 1 client is slow in a particular situation then another client could be fast in this situation. So they balance each other out 🤔 
> 
how will we obtain a good view of this data <@131476523050860545> on the devnet we don't have the same metrics collection as in the benchmarkoor environment, is this something we could add to our devnet stack?

**misilva73** 11:14
The idea is to still test 200M. The main difference is having a single block and then killing the clients vs. having a full day of blocks and seeing how the clients behave

**qu0b** 11:17
its correct, but I don't understand how this would matter, it would only make a difference if both the CL and EL are on the same machine, which does not need to be the case. Having both EL and CL on different machines is basically the same as having a Mock CL and fuzzing the engine API calls to the EL in a somewhat representative distribution as it is happening on mainnet. We have a <http://github.com/ethpandaops/rpc-snooper> snooper that captures and engine api calls on devnets so you could use that as a sample for the mock CL as well.

**qu0b** 11:18
like this? https://discord.com/channels/595666850260713488/892088344438255616/1532347581101768745

**qu0b** 11:19
ah the report is ded <https://panda-uploads-production.devops-539.workers.dev/panda/uploads/20bd08/glamsterdam-devnet-7-self-built-blocks.html> the previous one still around

**qu0b** 11:19
https://discord.com/channels/595666850260713488/892088344438255616/1529440070908510308

**qu0b** 11:21
Can we create a report like this against devnet-8 (to test)?

**qu0b** 11:21
for what you're interested in

**misilva73** 14:39
These reports look great! But the network does not have state, right?

**barnabasbusa** 15:20
yeah devnet 8 has very small state


### 2026-08-25

**skylenet** 07:19
We do have a bunch of data about the nodes (hardware), CL, EL ... and also the JSON RPC snooper on the engine API for duration metrics on engine_newPayload (which is mainly the same that benchmarkoor does to calc MGas/s). I guess that's enough? 

So basically https://lab.ethpandaops.io/ethereum/execution/timings + https://lab.ethpandaops.io/ethereum/execution/payloads (payload size) you can get the MGas/s for each client if we have that data on the devnets. CC <@84562395988508672>

**misilva73** 11:42
I am not sure what this means. Are you saying validators usually run the EL and CL on different machines?

**qu0b** 11:45
yeah, its relatively common for staking providers to run these on different machines

**misilva73** 11:52
But I would expect this to be the larger validators, not home stakers. so, we cannot really count on it, right? I mean if a given gas limit is not safe when we need to run the CL and EL on the same machine, would we say it is safe?

**barnabasbusa** 11:59
yeah we should optimize for them being on the same machine imo

**barnabasbusa** 11:59
Not optimize for large node operators setups

