# #zinken

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-09-16

**p_bitfly** 08:52
https://spadina.beaconcha.in/ is now live to follow the launch and monitor the network!

**rinku6993** 15:22
Will spadina able to reduce pending transaction of Ethereum network fir 3 days?

**protolambda** 15:28
no, spadina is an eth2 testnet, and has no effect on transactions on the current mainnet ethereum


### 2020-09-17

**donschoe** 11:57
I bumped the spec to 0.12.3 and changed the genesis fork version to 0x2. it's best to subscribe to the PR and double check the implementations once it's merged https://github.com/goerli/medalla/pull/46

**donschoe** 11:58
also feel free to submit pre genesis bootnodes

**donschoe** 13:06
Merged. https://github.com/goerli/medalla/tree/master/spadina

**.paulharris** 23:02
https://github.com/goerli/medalla/pull/47


### 2020-09-18

**jgm** 08:21
`ethereal` now supports spadina.  There is also a subgraph for the spadina deposit contract at https://thegraph.com/explorer/subgraph/attestantio/eth2deposits-spadina


### 2020-09-21

**butta** 15:34
https://spadina.beaconcha.in/validators/eth1leaderboard

**butta** 15:34
a few invalid deposits have happened

**butta** 15:34
also, when do clients teams decide to deposit?

**protolambda** 15:36
afaik the current 256 valid deposits address is from Teku. I funded them (or really, Greg funded them, goerli  🐳 )


### 2020-09-22

**butta** 08:33
Now that the spadina launchpad has been released, do the deposit-cli binary files work for spadina yet?

**ppf.** 08:47
800 ETH deposits with failed bls-sig https://spadina.beaconcha.in/validators/eth1deposits?q=61de01e5b904d3744bddfa20f95a396c24d1de91

**carlbeek** 17:18
> Now that the spadina launchpad has been released, do the deposit-cli binary files work for spadina yet?
<@97774605351010304> 

Yes they do, I cut new releases earlier today


### 2020-09-23

**.paulharris** 20:58
any eta on more bootnodes for spadina? I'm only aware of the teku one so far (looking at the bootnodes.txt file)

**protolambda** 20:59
I will spin up a discv5 one. Been successfully running a medalla discv5 bootnode with 0 restarts since launch 🙂

**.paulharris** 21:00
that's decent 🙂

**protolambda** 21:00
https://github.com/protolambda/eth2-bootnode/
If anyone wants to run the same. Just participates in the discv5 network, but not as full eth2 client. Pretty light weight

**protolambda** 21:26
```
enr:-Ku4QFW1SLbtzJ_ghQQC8-8xezvZ1Mx95J-zer9IPmDE2BKeD_SM7j4vH6xmroUFVuyK-54n2Ey2ueB-Lf-fkbcLwAQBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpDEqCQNAAAAAv__________gmlkgnY0gmlwhGQZkSyJc2VjcDI1NmsxoQJMcbZhTCEKYSH5-qPQPgYfSHHUMLGBAKU-f-96yYKFMIN1ZHCCIyg
```
New bootnode started. Tried to bootstrap mine with yours <@!680234424037670912> , but no luck. Will try to restart

**.paulharris** 21:27
I haven't looked at mine for a few days, hopefully it's in a happy state, i'll try to start a spadina node here and see if it connects...

**nishant0** 23:30
On the topic of having spadina specific bootnodes, is there any point to adding them in ? it will just be a matter of time before its dht is taken over by medalla nodes, the net effect ends up being the same if we use a medalla bootnode to connect to other peers for spadina


### 2020-09-24

**.paulharris** 00:29
the advise i was given was its a rehersal for mainnet launch, so do whatever we are planning on doing for mainnet...

**.paulharris** 00:37
is that not everyones plan? should i adjust our teams expectations of bootnodes?

**nishant0** 00:57
Ah no, we will also probably set it up. Just from past experience with the previous dev nets, the specific bootnode for a devnet eventually ends up being taken over by nodes from any 'larger' running network

**.paulharris** 00:58
it sounded like we'd shut down the netowrk / bootnodes a few days in, but i have second hand info

**nishant0** 00:59
If it needs to 'simulate' a real launch as much as possible then its fine to also add a few new ones

**nishant0** 00:59
> it sounded like we'd shut down the netowrk / bootnodes a few days in, but i have second hand info
Yeap thats my understanding too

**.paulharris** 01:00
ok cool

**nishant0** 08:35
Alright Prysm's bootnode for spadina is up
```
enr:-Ku4QGQJf2bcDAwVGvbvtq3AB4KKwAvStTenY-i_QnW2ABNRRBncIU_5qR_e_um-9t3s9g-Y5ZfFATj1nhtzq6lvgc4Bh2F0dG5ldHOIAAAAAAAAAACEZXRoMpDEqCQNAAAAAv__________gmlkgnY0gmlwhBLf22SJc2VjcDI1NmsxoQNoed9JnQh7ltcAacHEGOjwocL1BhMQbYTgaPX0kFuXtIN1ZHCCE4g
```

**nishant0** 08:37
https://github.com/goerli/medalla/pull/49

**djrtwo** 20:51
I concur with <@680234424037670912>, its probably best to run through as many of the motions as possible


### 2020-09-25

**deme1744** 08:20
Wouldn't the DHTs remain separate anyhow due to the incompatiblities in wire protocol (discv5 vs discv5.1)? Unless there is a client that supports both protocols with the same routing table.

**nishant0** 09:03
I dont think any client is running v5.1 for spadina at least as far as I know

**deme1744** 09:57
Not yet I guess, but I understood that was the plan eventually. I must be misinformed.

**nishant0** 10:03
Afaik Spadina is only planned to be run for a few days, which might be too short a time
to test out v5.1 .

**deme1744** 10:59
OK, fair enough. Just wanted it to be clear 🙂


### 2020-09-27

**torfbolt** 16:29
Can someone confirm that the spadina genesis block root is 72bdcfa7ee71aa3f323f5cfcbab1f83394aef85afd88f37d2d47e29abbccfb03 ?

**zahary.** 16:59
Nimbus detected the same genesis -  blockRoot=72bdcfa7, stateRoot=cee4c831

**torfbolt** 18:19
<@!553610810652622860> can confirm, same genesis block root for nimbus here

**torfbolt** 18:19
But Teku is reporting a different one

**butta** 18:31
<https://spadina.beaconcha.in/block/0> 

State root
0xcee4c8312fa3b5570a24a21c948c10a5f892929eff02a308836c8f5c89971073

**donschoe** 18:57
🎉

**benjaminion** 19:06
Fixing a little bug in Teku right now... new version soon!

**cem_ozer** 21:33
Teku 0.12.8 is now out (having fixed a minor validator activation issue), and includes the genesis state for Spadina so an ETH1 endpoint is no longer required when connecting to Spadina.


### 2020-09-28

**torfbolt** 08:01
<@!487955143460126760> <@!573787335796326400> Can confirm genesis state is correct now with the latest teku master (after wiping the db)

**donschoe** 08:32
yeah works for me too

**donschoe** 08:33
also added genesis state to the repository

**torfbolt** 09:43
FYI, both my lighthouse and nimbus didn't find any peers with the stock spadina config, I had to manually specify bootnodes

**nishant0** 09:44
afaik there are only 2 spadina bootnodes, might not be in their respective configs yet
https://github.com/goerli/medalla/blob/master/spadina/bootnodes.txt

**torfbolt** 09:48
I used those listed in https://github.com/PegaSysEng/teku/blob/e2fa70d3bb36ad32cd84ade29b928bb897107b7a/util/src/main/java/tech/pegasys/teku/util/config/NetworkDefinition.java#L99

**agemanning** 22:22
I've added a Lighthouse bootnode to Spadina: https://github.com/eth2-clients/eth2-testnets/pull/25


### 2020-09-29

**mratsim** 12:36
Orphaned?
[attachment: unknown.png]

**ppf.** 12:46
https://kb.beaconcha.in/glossary#block-status

**protolambda** 12:58
I think he's asking why it was orphaned, not what it means, but thanks.

**andrew051894** 13:38
well, why was it orphaned?

**jgm** 14:26
Probably because its parent root was 20 slots previous, and the chain had moved on since then.

**stefantalpalaru** 17:20
"62 validators missing"

**butta** 19:54
we did it!

**butta** 21:13
[attachment: firefox_2020-09-29_23-13-16.png]

**butta** 21:13
nimbus having issues atm?


### 2020-09-30

**mariusvanderwijden** 06:19
Quick question, I missed the launch yesterday and deposited ~1 hour after. My deposit is still pending: https://spadina.beaconcha.in/validator/0x8141fa47ed6cffe06861a6929ba15516f0e8b157671b8762806614c7d55e7ad89d2feadc276536a5152b3399484366fe#deposits
Is this expected? Are we not processing deposits anymore once the beacon chain is launched?

**butta** 07:20
<@360491619402776577> deposits are processed in a queue, 4 validators per 6.4minutes

**butta** 07:22
the queue is quite long  (5k+) 
- <https://spadina.beaconcha.in/validators/eth1deposits>

**mariusvanderwijden** 07:37
Ah I see, maybe the explorer could be updated to say "It takes around queueLen/4/6.4 minutes for a deposit to be processed by the beacon chain." or something

**butta** 08:18
<@!360491619402776577>  it will, AFAIK because of the issues we had at the beginning of the network the "deposited state" is delayed a bit

**butta** 08:19
<https://spadina.beaconcha.in/validator/0x913900efd084e4a630e65cec81f31c001521524a8b2ad07b3d12261abf8f937ed8e5a32368d898c507551807087b5c07> <- will look like this one

**butta** 08:19
[attachment: assets2F-LzgOmg9DuHnjts9Drln2F-MBETYxGWJ2wwDjwQhyE2F-MBEUCxZn4vvVn2fSZXg2Fimage.png]

**butta** 08:19
[attachment: firefox_2020-09-30_10-19-37.png]

**nishant0** 08:41
<@!360491619402776577> your deposit should be included very soon

**nishant0** 08:41
we just voted in a new eth1 block

**butta** 13:03
<@291925846556540928> zinken channel please

**donschoe** 13:38
just rename this :p

**ppf.** 14:42
there are already some deposits! https://zinken.beaconcha.in/validators/eth1deposits

**jgm** 14:43
I like validator index 0 🙂

**jgm** 14:47
(it generally happens because I'm updating `ethereal` with the new network info, so run a deposit as a test.)

**mysticryuujin** 17:48
I'm in at deposit #6

**djrtwo** 17:49
note, the date in the config was one week off when it was merged this morning. It is updated here -- https://github.com/goerli/medalla/pull/55


### 2020-10-01

**hatter_hats_finance** 15:34
genesis delay should be 7 days?

**djrtwo** 15:34
4 days on this testnet

**djrtwo** 15:34
will be 7 on mainnet

**djrtwo** 15:34
there's a slew of time dependencies on this testnet so didn't want to go with the 7 this time

**djrtwo** 15:34
hopefully 4 will give us a good feel for the longer stretch

**hatter_hats_finance** 15:35
can we incentivise with poap only if chain finalize in first few epochs ?

**arnetheduck** 16:12
give a poap to the producers of the blocks up to slot `genesis_validator_count`


### 2020-10-02

**ryg9705** 15:02
Slash all validators that miss their first proposal. 👹


### 2020-10-08

**protolambda** 03:40
https://zinken.eth2.wtf

Started an eth2stats for Zinken. Will be adding my nodes soon 🙂

**superphiz** 12:36
Thank you so much <@203220829473996800> !

**mysticryuujin** 16:35
The eth2stats server above, is it normal for there to be no nodes? Or will they only show up after genesis?

**djrtwo** 16:35
they should show up whenever someone adds them. Anyone added one yet?

**mysticryuujin** 16:35
I added one now

**mysticryuujin** 16:36
```
time="2020-10-08T16:26:10Z" level=info msg="[core] got beacon client version" version="Prysm/v1.0.0-alpha.27/70f3fcdbd9e861dab869c7a2062f989b5ceca222. Built at: 2020-10-02 21:44:35+00:00"
time="2020-10-08T16:26:10Z" level=info msg="[core] getting beacon client genesis time"
time="2020-10-08T16:26:10Z" level=info msg="[core] beacon client genesis time" genesisTime=0
time="2020-10-08T16:26:10Z" level=info msg="[core] awaiting connection to eth2stats server"
```

**mysticryuujin** 16:36
hmmm that version number is wrong...

**djrtwo** 16:36
cc <@!203220829473996800>

**mysticryuujin** 16:42
Ok I just checked, version issue unrelated

**protolambda** 16:51
<@!372731338031366165> Use `--eth2stats.addr="grpc.zinken.eth2.wtf" --eth2stats.tls=false`, I'm still working to enable TLS on the GRPC connection to the server

**mysticryuujin** 16:51
ah, ok, I had true, that's what the instructions say 🙂

**mysticryuujin** 16:51
let me try

**protolambda** 16:52
Yea, need to check how to get the nginx proxy to handle GRPC

**protolambda** 16:52
So now it's just a direct connection without TLS, sorry about that

**mysticryuujin** 16:52
no biggie

**mysticryuujin** 16:52
let's see if it shows up

**protolambda** 16:52
I'll check the logs to confirm the server is seeing something

**mysticryuujin** 16:53
no luck

**protolambda** 16:56
Ah, think I may have messed up the DNS, checking now

**protolambda** 16:59
Check, domain name was misconfigured, my bad. `api.zinken.eth2.wtf` may work now, or wait for the new `grpc.zinken.eth2.wtf` to propagate on DNS

**mysticryuujin** 17:00
`3.82.157.126`?

**protolambda** 17:00
check

**mysticryuujin** 17:02
hmmm could be docker dns caching, let me try api

**mysticryuujin** 17:03
still nada

**protolambda** 17:03
I'll try on me end too. Spun up a bunch of infra things, but didn't start my nodes yet. Will be running all 4 clients soon 🙂

**mysticryuujin** 17:03
alright, lemme know if I can test something

**mysticryuujin** 17:04
currently running docker-compose with:
```
entrypoint: /eth2stats-client
    command: 'run --eth2stats.node-name=MysticRyuujin-Prysm --data.folder=/data --eth2stats.addr="api.zinken.eth2.wtf" --eth2stats.tls=false --beacon.type=prysm --beacon.addr="prysm-beacon:4000" --beacon.metrics-addr=http://prysm-beacon:8080/metrics'
```

**protolambda** 17:08
Works fine with my lighthouse node (reusing it from another smaller devnet, ignore the stats)

**protolambda** 17:09
Oh I see, wrong port: ` --eth2stats.addr="grpc.zinken.eth2.wtf:8080" `

**protolambda** 17:09
I really need to set up that TLS proxy...

**protolambda** 17:12
Dashboard is updating now to show the right details

**mysticryuujin** 17:49
Ok I'll update and try again with 8080 as soon as I get back to my pc

**mysticryuujin** 19:02
Works


### 2020-10-09

**protolambda** 15:43
Lighthouse v0.3 is now supported with the new eth2stats-client version v0.0.14
Run with arguments like:
```
run  --eth2stats.node-name="test123"   --eth2stats.addr="grpc.zinken.eth2.wtf:8080" --eth2stats.tls=false      --beacon.type="v1" --beacon.addr="http://127.0.0.1:5052"  --beacon.metrics-addr="http://127.0.0.1:5054/metrics"
```

**protolambda** 15:45
Note that lighthouse peer count does not work yet, it's one of the few not yet unimplemented API endpoints.


### 2020-10-12

**mysticryuujin** 13:27
I'm invincible
[attachment: unknown.png]


### 2020-10-13

**mysticryuujin** 18:34
Finally got slashed

**mysticryuujin** 18:41
So what happens to a validator once it get's slashed? Does it get to keep participating? The beaconcha.in page says "Exit on: Epoch 257" so it's done?

**ryg9705** 18:42
<@372731338031366165> Once you are slashed you are removed from the active validator pool.

**butta** 18:43
you will slowly lose balance until you can withdraw

**butta** 18:43
i think like 30days(?)

**mysticryuujin** 18:43
Says: `in 1 mth (Epoch 8444)`

**mysticryuujin** 18:44
So I was slashed, lost 1 ETH, now I'll loose more ETH over the next month?

**butta** 18:44
yep

**mysticryuujin** 18:45
huh, I would think that by having exited, that would stop the loss, but I haven't payed that close attention to the details.

**mysticryuujin** 18:45
Good to know...what happens after a month? Assuming I *COULD* withdraw?

**butta** 18:45
yes , https://www.attestant.io/posts/understanding-the-validator-lifecycle/

**mysticryuujin** 18:47
So once I hit the withdrawable state, the bleeding stops? Even if I don't withdraw?

**butta** 18:47
correct

**mysticryuujin** 18:47
Thanks for the lesson 🙂

**butta** 18:48
its like voluntarily exiting + losing money and longer waiting times

**butta** 18:48
makes attacks less predictable

**jgm** 18:51
Withdrawable is safe.  Anything before that you can still be fined.

**originalruraljuror** 19:10
I think it's meant to hurt if you get slashed

**originalruraljuror** 19:10
A slow, painful death 🔪 ☠️


### 2020-10-14

**protolambda** 01:03
For the lighthouse users on v0.0.3: a new eth2stats-client release was just published (v0.0.15), which disables the attestation pool queries. These queries resulted in big performance/memory problems, and so we disabled it until we have a better approach. New docker image will be available soon.


### 2020-10-16

**alex.g.t** 13:58
now that medalla is almost dead... will zinken be available for longer?

**alex.g.t** 14:00
(finality dead until the inactive validators are leaked out)

**djrtwo** 14:00
Both can run as long as people choose. 
I don't think there is much appetite to "save" medalla right now with client teams working deeply on mainnet preparations. That said, Medalla continuing forward in a stressful state is actually probably a good thing at this point

Maybe I'll make some deposits into zinken to strengthen its numbers...

**alex.g.t** 14:01
ok, i ll do the same over the weekend or next week, thanks danny


### 2020-10-21

**butta** 15:29
<@431156976500867083> is our new team member 🙏🏻 could you please give him a role? 🥳 <@291925846556540928>

**protolambda** 15:29
Done, and welcome!


### 2020-10-22

**butta** 12:12
With the most recent prysm update we are now able to export data during long non finality periods. 

Zinken explorer is already in sync!
Medalla explorer is catching up ~12h left 🙂 
 
cc <@!514429265001971732>  👏


### 2020-11-02

**nolan.ross** 19:24
Are we still trying to keep zinken alive?

**ajsutton** 19:49
No.


### 2020-11-06

**protolambda** 15:34
Terminated last few of my zinken nodes, and the eth2stats, etc. We are right around the corner of a v1.0.0 devnet, then larger public but dev-controlled ones follow after.

For now I would recommend helping find clients issues on medalla, and then later test your setup when we open up a longer devnet. We plan to maintain more nodes there, so it can withstand the inevitable higher validator online/offline fluctuations of mainnet launch prep.

**djrtwo** 22:24
moving zinken to the graveyard. Speak now or forever hold your peace

**protolambda** 23:12
https://m.interglot.com/nl/en/zinken
Zinken held up surprisingly well, the name was the opposite to me. Bye zinken

