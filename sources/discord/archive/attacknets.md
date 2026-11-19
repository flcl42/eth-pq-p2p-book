# #attacknets

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-07-20

**djrtwo** 14:46
https://github.com/ethresearch/public-attacknets

**protolambda** 14:50
This is the beta version launch of the first attack-nets. Small, and more easy to attack, but with bounties! If you are new to all this, no problem, we are glad to help you with tooling and further explanation, to get you started attacking the testnet!

**jgm** 15:22
Worth adding ENR info or multiaddrs for the participating nodes?

**protolambda** 15:24
There's bootnode info to get started. We could add all nodes, or maybe just expect users to peer after running dv5 anyway. What do you think <@!291925846556540928> ?

**jgm** 15:26
Ah okay, would be nice to have it in the README (or at least referred to in the README)

**jonny.derp** 15:56
Isn't part of the exercise having to determine what nodes are validating nodes?

**djrtwo** 15:57
yes, it should be in the readme. my bad

**djrtwo** 15:57
I think just the bootnode(s)

**djrtwo** 15:58
I didn't add this to the readme yet, but we'll track past attacknets and _who_ accomplished the goals/attacks. Should be fun 🙂

**djrtwo** 16:01
bootnodes added to readme

**protolambda** 16:26
https://notes.ethereum.org/@protolambda/rumor-tutorial
How to use rumor, for anyone who likes to use it for messing with the attack-net

**protolambda** 16:26
<@!144468805697929216> Thanks for the quick PR, if you find anything else, lmk. Hope the above doc helps you 🙂

**djrtwo** 17:28
having some trouble with the `lighthouse-attack-0` bootnodes. network is still up and stable but discovery seems to be interrupted. 
I won't be able to debug until later today

**jonny.derp** 17:31
are the validating nodes statically peered?

**djrtwo** 17:31
nope, discovery

**jonny.derp** 17:31
cool thanks

**djrtwo** 17:32
net was put up yesterday so something could have gotten messed up with dv5 between then and now

**djrtwo** 17:32
but not sure atm

**jonny.derp** 17:37
fyi, i can join and participate in gossip using the lighthouse enrs i already know about...i just cant find new ones

**djrtwo** 17:38
thanks, good to know

**protolambda** 17:40
I wonder if it improves once it cross pollinates with other testnets. Small tables can be problematic

**jonny.derp** 18:50
> I wonder if it improves once it cross pollinates with other testnets. Small tables can be problematic
<@!203220829473996800> 

idk, i found all the validating nodes on the prysm attacknet in one query

**benjaminion** 21:35
> net was put up yesterday so something could have gotten messed up with dv5 between then and now

Who gets the reward when the network breaks itself?

**jgm** 21:36
> Who gets the reward when the network breaks itself?
<@!573787335796326400> It is burned, obviously.

**djrtwo** 21:37
🤣

I said client teams cant get the reward for nets that their client is participating in but I didnt disqualify myself...

**djrtwo** 23:49
Looks like <@!604062686623432740> managed to crash discovery in lighthouse (without crashing the beacon node process/finality on the network)

Jonny will be getting an honorable mention for `lighthouse-attack-0` :)
Age is working on a fix. I'll ping here when discovery is back up for that net


### 2020-07-21

**jonny.derp** 04:23
i "polluted" the prysm-attacknet dht with altona and onyx nodes just to see what happens.  unfortunately, (or maybe not) finding the validating nodes on the prysm-attacknet is going to be a little more challenging.  the good news is that i am accepting bribes if you need the IPs. 😛

**jonny.derp** 07:22
> i "polluted" the prysm-attacknet dht with altona and onyx nodes just to see what happens.  unfortunately, (or maybe not) finding the validating nodes on the prysm-attacknet is going to be a little more challenging.  the good news is that i am accepting bribes if you need the IPs. 😛
<@604062686623432740> 


https://github.com/ethereum/eth2.0-specs/issues/1770

**djrtwo** 13:32
`lighthouse-attack-0` discovery is back up. Thank you <@!604062686623432740> for finding a critical issue and thank you <@!498009160982724610> for quickly fixing it 🙂

**butta** 14:16
happy hacking on the prysm attacknet! 
https://prysm-attack-0.beaconcha.in/

**djrtwo** 14:16
you the best <@!97774605351010304> !!!

**akikazu__** 17:58
Hi, here for the eth2.0 attacknet

**djrtwo** 17:59
welcome!

**akikazu__** 17:59
there is some information ?

**akikazu__** 18:08
want to try something

**butta** 18:16
<@109264127926505472> https://twitter.com/dannyryan/status/1285225497966731265?s=21

**djrtwo** 18:53
All the info is contained here -- https://github.com/ethresearch/public-attacknets

**djrtwo** 18:53
check out the sub-directories for the two attack nets taht are currently up

**djrtwo** 18:54
rumor might be useful to attack https://github.com/protolambda/rumor
you also should try running a node to connect directly into the network

**djrtwo** 18:54
and there is now a block explorer for the prysm attacknet 
https://prysm-attack-0.beaconcha.in/

**djrtwo** 18:56
<@!399309815517544451> was saying you can DM him for some attack ideas 🙂

**ryg9705** 18:57
What about attacks that are possible because you can get a bunch of Goerli ETH? The Prysmatic Labs Faucet doesn't seem to have any CAPTCHA so I could script this and get a bunch of ETH add a few thousand validators and then go offline.

**ryg9705** 18:59
This should keep the chain from finalizing until all of the validators are ejected.

**djrtwo** 18:59
Yup! But I'm using a special contract that only lets whitelisted users make deposits 😋

**ryg9705** 19:00
Damn it....

**prestonvanloon** 19:00
yep! DM me for tips on potential attack surfaces

**ryg9705** 20:45
Any particular reason why there is no Teku attacknet?

**djrtwo** 20:56
I had to start somewhere. I have my auto testnet framework building and deploying teku nodes. I expect to push up a teku net by sometime tmw


### 2020-07-22

**djrtwo** 00:46
I just added a "getting started" section to the attacknets repo README. It specifies how you can run prysm and lighthouse with the configuration files/value provided for each network. Also links to Rumor which should be an invaluable tool in constructing attacks

https://github.com/ethresearch/public-attacknets#getting-started


### 2020-07-23

**djrtwo** 00:51
`teku-attack-0` launched!
https://github.com/ethereum/public-attacknets/tree/master/attacknets/teku-attack-0

**djrtwo** 00:51
same structure as the lighthouse and prysm attacknets. Small -- 4 node and 128 vals -- takedown finality for 16 continuous epochs for a $5k bounty


### 2020-07-24

**r.o.o.k.** 15:59
^ <@!291925846556540928>  What are the IP addresses of the nodes in this network?

**djrtwo** 16:04
This is the teku boonode ENR
`enr:-LK4QFqcQToZriXkTP-_oP1sVIXoynwTWG5yBrTUw2v04kDqcWEISm5pKrX7q2gVj3fetOENcJ-nFOIKxIKFYa78R2kQh2F0dG5ldHOIerk4dAIt-SeEZXRoMpAVfTA0AAAAAP__________gmlkgnY0gmlwhA1yJbCJc2VjcDI1NmsxoQOirrUOnSvlsumnw9K-ZZElP5fmBph8j2uA0HuqU9lHuIN0Y3CCIyiDdWRwgiMo`

If you open `rumor shell` and then run `enr view --kv enr:-LK4QFqcQToZriXkTP-_oP1sVIXoynwTWG5yBrTUw2v04kDqcWEISm5pKrX7q2gVj3fetOENcJ-nFOIKxIKFYa78R2kQh2F0dG5ldHOIerk4dAIt-SeEZXRoMpAVfTA0AAAAAP__________gmlkgnY0gmlwhA1yJbCJc2VjcDI1NmsxoQOirrUOnSvlsumnw9K-ZZElP5fmBph8j2uA0HuqU9lHuIN0Y3CCIyiDdWRwgiMo`

You get

**djrtwo** 16:04
```
[s1_3][DEFAULT_ACTOR_ID][INFO][10:03:48] Raw ENR key-value pairs                       raw_enr_kv=map[attnets:887ab93874022df927 eth2:90157d303400000000ffffffffffffffff id:827634 ip:840d7225b0 secp256k1:a103a2aeb50e9d2be5b2e9a7c3d2be6591253f97e606987c8f6b80d07baa53d947b8 tcp:822328 udp:822328]
[s1_3][DEFAULT_ACTOR_ID][INFO][10:03:48] Decoded ENR key-value pairs                   enr_kv=map[attnets:7ab93874022df927 eth2:digest: 0x157d3034, next fork version: 0x00000000, next fork epoch: 18446744073709551615 id:v4 ip:13.114.37.176 secp256k1:a2aeb50e9d2be5b2e9a7c3d2be6591253f97e606987c8f6b80d07baa53d947b86be78d0ed50eb0b76a8e7ad8495323d4dba3ca5f3f8501c435d2a9687e77042f tcp:9000 udp:9000]
[s1_3][DEFAULT_ACTOR_ID][INFO][10:03:48] ENR parsed successfully                       enode=enode://a2aeb50e9d2be5b2e9a7c3d2be6591253f97e606987c8f6b80d07baa53d947b86be78d0ed50eb0b76a8e7ad8495323d4dba3ca5f3f8501c435d2a9687e77042f@13.114.37.176:9000 enr=enr:-LK4QFqcQToZriXkTP-_oP1sVIXoynwTWG5yBrTUw2v04kDqcWEISm5pKrX7q2gVj3fetOENcJ-nFOIKxIKFYa78R2kQh2F0dG5ldHOIerk4dAIt-SeEZXRoMpAVfTA0AAAAAP__________gmlkgnY0gmlwhA1yJbCJc2VjcDI1NmsxoQOirrUOnSvlsumnw9K-ZZElP5fmBph8j2uA0HuqU9lHuIN0Y3CCIyiDdWRwgiMo multi=/ip4/13.114.37.176/tcp/9000/p2p/16Uiu2HAmPc2uiJe6tSyRteHk39z1NweWWG2aUvdWtv83AJeKScT1 node_id=76ae492e4ab5f369480598c3398bb315e8afa254f5360408642e50fa066b4609 peer_id=16Uiu2HAmPc2uiJe6tSyRteHk39z1NweWWG2aUvdWtv83AJeKScT1 seq=16 xy=73583362469840704299800628080937313249931871665043541912964024224029750151096 48806590016485022509453883731747421356716779686282181336084714924182087337007
```

**djrtwo** 16:04
so looks like the IP of the bootnode is `13.114.37.176`

**r.o.o.k.** 16:05
as someone who is a leet hacker with 14 years of exploit dev -but has only used this network yesterday - how do i get the ip addresses of the network i'm attacking?

**r.o.o.k.** 16:06
The scope of this assessment is 6 nodes?  how does one walk this network to get the full scope?

**r.o.o.k.** 16:06
Is this custom code that needs to be written from scratch?

**r.o.o.k.** 16:06
Or have other hackers been able to enumerate this network attack surface?

**r.o.o.k.** 16:07
ok, i'll nmap 13.114.37.176

**r.o.o.k.** 16:09
^ <@!291925846556540928> I have confirmed that you have not answered the question.  Do i need to write custom code to do this?

**protolambda** 16:09
There are specs for everything, to help you understand the protocol

**protolambda** 16:09
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md

**r.o.o.k.** 16:09
Cool, so what are the 6 ip addresses?

**djrtwo** 16:09
<@!604062686623432740> has the IP addrs of all nodes and a crawler

**djrtwo** 16:09
he can share

**r.o.o.k.** 16:10
cool

**djrtwo** 16:10
4 nodes!

**r.o.o.k.** 16:10
ok, great

**protolambda** 16:10
"discovery" is the section you would want to look at. It's a UDP based protocol to find other nodes in a DHT

**r.o.o.k.** 16:11
Does an off-the-shelf kademlia crawler work here?

**jonny.derp** 16:11
> <@!604062686623432740> has the IP addrs of all nodes and a crawler
<@!291925846556540928> should i just share them here, or DM?

**djrtwo** 16:11
up to you!

**protolambda** 16:11
You could use rumor, or any of the clients, to join this DHT to find addresses. Jonny can help, he's already done it

**djrtwo** 16:11
not my business how attackers collude

**jonny.derp** 16:11
> up to you!
<@!291925846556540928> i'll post them here...let the chaos begin

**protolambda** 16:12
Don't skip the fun, learn something new, DHTs are cool :)

**r.o.o.k.** 16:12
I think they should be shared here, we want people to particpiate and the IP address should not be a secret - you are just shooting your self in the foot by slowing down the team.

**r.o.o.k.** 16:12
update the github page and blog to have the scope of the assessment.

**r.o.o.k.** 16:12
Or don't - i mean i don't want competition.

**r.o.o.k.** 16:13
I can see definitely the merrtis in making this more difficult for people to participate.

**protolambda** 16:13
Also, if you can break the DHT, that counts towards some bounty too. It's part of eth2.

**r.o.o.k.** 16:13
I love DHTs

**r.o.o.k.** 16:13
very cool tech

**r.o.o.k.** 16:14
Freenet is over powered and under rated

**jonny.derp** 16:23
> You could use rumor, or any of the clients, to join this DHT to find addresses. Jonny can help, he's already done it
<@!203220829473996800> 

Prysm
```
18.183.12.240:9000
34.237.53.47:9000
18.228.206.102:9000
3.127.134.103:9000
```

Lighthouse
```
3.236.241.28:9000
18.195.95.255:9000
18.228.46.167:9000
```

Teku
```
18.228.46.183:9000
13.114.37.176:9000
35.175.180.94:9000
18.159.62.14:9000
```

**jonny.derp** 16:24
> Or don't - i mean i don't want competition.
<@!488906727329366016> 

otoh, i would prefer more people dig in.  i have some time to poke around, but less than i would like and we need a lot of eyes.

**djrtwo** 16:25
https://prysm-attack-0.beaconcha.in/ is down. this an attack? cc <@!97774605351010304>

**butta** 16:26
ah, we just left the office, devs will be back on monday 😦

**djrtwo** 16:26
ha, all good

**djrtwo** 16:26
my nodes are still finalizing

**r.o.o.k.** 17:04
Ok, so if the four prysm machines cannot communicate over TCP -- then that would effectively bring down the network?  Or do you expect some other mechanism to fill this gap?

**jonny.derp** 17:06
> Ok, so if the four prysm machines cannot communicate over TCP -- then that would effectively bring down the network?  Or do you expect some other mechanism to fill this gap?
<@!488906727329366016> 

Even keeping 2/4 from communicating over tcp would be enough to stop finality

**r.o.o.k.** 17:06
Oh wow, because they cannot form consensus at that point?

**jonny.derp** 17:07
> Oh wow, because they cannot form consensus at that point?
<@!488906727329366016>

correct...eventually they would, but not in 19 epochs

**r.o.o.k.** 17:07
Word

**r.o.o.k.** 17:07
Well, that is very intersting, lets see what we can do

**jonny.derp** 17:08
> Well, that is very intersting, lets see what we can do
<@!488906727329366016> 

awesome..i'm very interested to see what you do.  hope to learn new tricks

**r.o.o.k.** 17:08
Oh, so it needs to be down for 26 epochs?

**r.o.o.k.** 17:09
Absolutely, I'll share my exploit even it if fails - because its interesting stuff none the less.

**jonny.derp** 17:10
> Oh, so it needs to be down for 26 epochs?
<@!488906727329366016> 

for some reason i thought it was 19 epochs.  maybe i dreamed it... <@!291925846556540928> can you answer this?

**djrtwo** 17:11
16 epochs as it should say in the readme for each attacknet

**r.o.o.k.** 17:11
ah, my mistake

**r.o.o.k.** 17:11
ok this is all very reasonable.

**jonny.derp** 17:11
> 16 epochs as it should say in the readme for each attacknet
<@!291925846556540928> 

oh right...i was looking at the main readme.  thanks

**r.o.o.k.** 17:13
geth has some great DoS mitigation built in, it was well made, and battle hardened by the looks of it.

**r.o.o.k.** 17:14
Strong timeouts, and strict buffer controls.  The last DoS condition with discover sessions was neat

**djrtwo** 23:38
Heads up!
Jonny achieved the goal on `teku-attack-0`
At least for the time being, `teku-attack-0` is out of the running for a bounty

We'll circle back after the weekend, relaunch a teku net, and likely disqualify jonny's attack vector for that net


### 2020-07-25

**protolambda** 00:13
Congrats again <@!604062686623432740> 👏 🏅

**jonny.derp** 00:15
Thanks y'all 🤠

**protolambda** 00:49
[attachment: stake3_000.png]

**protolambda** 00:57
[attachment: stake5.png]

**protolambda** 00:58
first picture: total unslashed target stake accounted for of previous epoch, visualized per slot, as late attestations come in. Gap between lines = slower attestation inclusion

**protolambda** 01:02
second picture: the previous epoch source/target/head scoring, accounted for at each slot (instead of at epoch end, like normal rewards and justification processing do). Similarly for current epoch (of which the attestations roll over into previous epoch). Gap between lines = head attesters seeing different and/or delayed head blocks. I.e. network slowness and/or forking.

**terence0083** 01:04
Congrats <@!604062686623432740>! Will there be a lesson learned/write up from this? Curious to learn more

**phil.eth** 02:09
i suppose best means to monitor the health of the network is running a node by yourself, right? Or is there a status page?

**ajsutton** 04:10
We'll try and reproduce and understand what's causing this on Monday.  Will make sure we share what we learn.

**lagake.** 11:38
Without being able to actually run a Prysm node, without delving too much into code - it seems like I never get enough suitable peers to start up my node with the Prysm client. How can I test the results of my attack script on the network? Rumor seems to indicate the network is up but that’s different than successful finality. Especially since the beaconChain link is down?

**djrtwo** 11:58
Why can't you run a node?
You should be able to run any of the three nodes on any of the nets using the config files and commands suggested in the readme

**djrtwo** 12:00
A node will be the best way to view the effects of the network. Im also happy to look at logs when you attack

Agreed an explorer would be very useful here but we cant address that next werk

**djrtwo** 12:00
What commands are you running? Did you set the bootnode via cli?

**djrtwo** 12:02
Ah, <@604062686623432740>  poluted the dht and the net is small so it might be difficult to find more than one peer for a bit. Even so, just one should be sufficient to sync

Do you get one peer? Does your node appear to sync?

**nishant0** 12:03
do you have the multiaddresses of those peers ? <@!291925846556540928> 
<@!353602292567638020> you can run with `--min-sync-peers=1`

**nishant0** 12:03
so you only need 1 node to sync with the network

**djrtwo** 12:05
I'll be afk for a few hours. I'll share another enr for each net later today 

Jonny can drop some here too if he's feeling generous

**djrtwo** 12:05
Nice flag! Whats the default usually?

**nishant0** 12:05
the default is 3 usually

**nishant0** 12:05
but for small nets 1 should be fine

**nishant0** 12:06
> I'll be afk for a few hours. I'll share another enr for each net later today 
no prob, sounds good 👍

**djrtwo** 12:07
And I'll also add a ref to that flag in the readme. Think many people might hit that wall for these small nets

**lagake.** 12:55
Even using this command below (waiting for 1 peer) it just constantly waits for 1 peer to be available: "./prysm.sh beacon-chain --chain-config-file prysm_config.yaml --custom-genesis-delay 1000 --min-sync-peers=1 --deposit-contract 0x0d9d6d3aa0791d3b3f4f489b46dcd2586c1011c4" <-- also I got the deposit contract from the goether.etherscan from past success-full transactions because copy and pasting the link from the attackNet readme doesn't work (maybe its case sensitive, or copying over the html tags that make it a link, etc...). I set the bootnode when using Rumor using cli but when I use prysm with the above command it successfully outputs in the terminal the correct bootnode so not sure how to answer that question dannyryan.

**nishant0** 12:56
I think you might need to use the bootnode

**nishant0** 12:56
can you try with this flag

**nishant0** 12:56
```
--bootstrap-node=enr:-LK4QLQJ7VaRRbrW3jE9fRR-gfKKduK74xSvMQAke_KcEKMOGLtJYy6y97fAtCd9Ou1KxRcl68BsM_LemY8f1Bh80XABh2F0dG5ldHOIAAAAAAAAAACEZXRoMpDDVKVKAAAAAP__________gmlkgnY0gmlwhBK3DPCJc2VjcDI1NmsxoQMLKPinmDnROP9TPUG0R-LdCpv-X9hxRS8G4rCrJ7hQuoN0Y3CCIyiDdWRwgiMo
```

**nishant0** 12:56
you should get 1 peer or more from this

**lagake.** 13:54
^ It doesn't work with or without your advised flag and reading the cmd options that is the default bootnode address being passed to the Prysm beacon-chain client anyways... Ill keep playing around with it and let you know what ends up working.

**nishant0** 14:25
hmm that is odd

**nishant0** 14:26
I just tried it and got 4 peers straight away

**nishant0** 14:26
could you run with a fresh db ?

**jonny.derp** 15:27
Here are the lighthouse and prysm ENRs and IPs:

https://gist.github.com/jrhea/5928f44a401ac0afe3e37157c0c33ce4

> For some reason, I have only been able to discover 3 of 4 Lighthouse nodes the past 2 days. 🤷

**jonny.derp** 15:29
> ^ It doesn't work with or without your advised flag and reading the cmd options that is the default bootnode address being passed to the Prysm beacon-chain client anyways... Ill keep playing around with it and let you know what ends up working.
<@!353602292567638020> 

You will have to fix the relative path, but this command works for me to run Prysm to join the attacknet.

```
./../../clients/prysm/prysm.sh beacon-chain --verbosity trace --min-sync-peers 1 \
--datadir ../../public-attacknets/attacknets/prysm-attack-0/lighthouse-tesnet \
--contract-deployment-block 3076295 \
--deposit-contract "0x0d9d6d3aa0791d3b3f4f489b46dcd2586c1011c4" \
--chain-config-file ../../public-attacknets/attacknets/prysm-attack-0/prysm_config.yaml \
--bootstrap-node enr:-LK4QCL3slk-CztmDMtKhCiu2XsuNgdUVknxI765rjNE50E2cWLApLYcyv32nyQU53FBMigIDWHV7Ls8KEbRjhqHCnECh2F0dG5ldHOIwBlip0TBbHKEZXRoMpDDVKVKAAAAAP__________gmlkgnY0gmlwhAN_hmeJc2VjcDI1NmsxoQMef-fQtsXp-Hs6BdBgL15k9GxSO8zqQsTeDNxAgTUHmYN0Y3CCIyiDdWRwgiMo \
--bootstrap-node enr:-LK4QP5zUSinQtDAsbza-AsYhPvZAfrTVCN0JsKE1ZDHZRZ1WDMn_wp3TL5beku4oyxueszQ8kBg4AeU95Rg4uQLYYcDh2F0dG5ldHOIkPA6pNAcLc2EZXRoMpDDVKVKAAAAAP__________gmlkgnY0gmlwhBLkzmaJc2VjcDI1NmsxoQIz9T_YmQTREJUHEGWzRuuvKtDkB90i1yge6_ciNPo0CIN0Y3CCIyiDdWRwgiMo \
--bootstrap-node enr:-LK4QNKA3SPtfWNjrhy4ZIISEuTtjCdHimqWKFoGAnEQbtOKDhVnvSGWqievaB3351aMgOelPvhq9FhlkjP20xAagGYCh2F0dG5ldHOI5SQvROWDABKEZXRoMpDDVKVKAAAAAP__________gmlkgnY0gmlwhCLtNS-Jc2VjcDI1NmsxoQMc-b0BGgmgBV4BVviYqOoQ2biftbMQ_9IWYSDFN-sr0oN0Y3CCIyiDdWRwgiMo \
--bootstrap-node enr:-LK4QIz2ts8vBmFvl4qagzyPIGwInrs-1YbdQPpVKCXDEcB3HExjuNx3E-nk63dEW30ZQycr39QkO2zXAZPUvjWbkLoCh2F0dG5ldHOIBs6QbYE7WKGEZXRoMpDDVKVKAAAAAP__________gmlkgnY0gmlwhBK3DPCJc2VjcDI1NmsxoQMLKPinmDnROP9TPUG0R-LdCpv-X9hxRS8G4rCrJ7hQuoN0Y3CCIyiDdWRwgiMo
```


### 2020-07-26

**lagake.** 09:16
<@!476250636548308992> as per your suggestion running it with the "--clear-db" flag got me syncing, so thank you!

**lagake.** 12:15
I delayed epoch 1462 on the Pyrsm chain for 12 minutes, if it helps anyone I find using "--verbosity info" to be the best for relative output for attacking the network with different ideas.

**nishant0** 12:51
ah k, could you clarify this ? 
> I delayed epoch 1462 on the Pyrsm chain for 12 minutes

I checked the validator participation rate and it was still 100% from epoch 1462 onwards for the chain

**lagake.** 13:35
I probably interpreted disconnecting nodes as disconnecting from the network rather than only disconnecting to my IP. Would the best way to verify this be checking the beaconChain.db file? Or perhaps setting up another node separate from the one used for attacking for better live test data...?

**djrtwo** 13:52
I suggest looking at prysms http api. You can monitor things like vote participation and peer count

**nishant0** 13:56
> I probably interpreted disconnecting nodes as disconnecting from the network rather than only disconnecting to my IP.
ah , that would only be from your node/ip.

**nishant0** 13:57
you can look at our http api to monitor the node 
https://api.prylabs.net/

**nishant0** 13:58
if you want to find the participation at that epoch 
```
curl -X GET "http://localhost:3500/eth/v1alpha1/validators/participation?epoch=1462" -H "accept: application/json" 
```

**nishant0** 13:59
or 
```
 curl -X GET "http://localhost:3500/eth/v1alpha1/node/peers" -H "accept: application/json" 
```
to find all the connected peers in the network

**adiasg** 18:06
Whodunit? 
`lighthouse-attack-0` last finalized epoch 1447, current epoch 1498

**adiasg** 18:06
No blocks being produced

**adiasg** 18:08
Either that, or something broke the way I'm checking chain health :P
I'm seeing last finalized root as `930b11..e906`

**protolambda** 18:19
I'll check the logs

**protolambda** 18:20
> slot: 48037, root: 0xa312…2b6a, finalized_epoch: 1499, finalized_root: 0xaa8f…a819, justified_epoch: 1500, justified_root: 0x0623…d984
Seems fine

**protolambda** 18:21
I'll try and check what it was at your epoch range

**protolambda** 18:25
<@!544848504078598144> what is your method of checking chain health? I can try it on one of the attacknet nodes. Or was that just from logs?

**adiasg** 18:28
Checking terminal output & REST API of a Teku instance running on this net

**adiasg** 18:28
😛

**protolambda** 18:29
Oh cool. Maybe you misconfigured the teku node? Does it have peers?
I'll get some data from one of the lighthouse nodes now, and make a stake graph like with teku earlier

**adiasg** 18:31
It has just 1 peer: the bootnode
It synced correctly till epoch 1447, then something must’ve broken
I’ll check the config stuff again

**protolambda** 18:34
It's indexing 47000-48000 slot range now, let's see if there's anything odd

**protolambda** 18:41
```
Jul 26 12:59:17.198 DEBG Head beacon block                       slot: 46433, root: 0x8281…c28c, finalized_epoch: 1449, finalized_root: 0xc9bc…5e07, justified_epoch: 1450, justified_root: 0x96b3…73a1, service: beacon
```
Searched the logs and it finalized just fine there

**protolambda** 18:44
Most boring chart ever lol. Lighthouse attacknet is healthy
[attachment: stake_lit.png]

**protolambda** 18:44
<@!544848504078598144> You may be on a different chain or forkversion? That would also explain why you don't have more peers than your bootnode

**adiasg** 18:48
Thanks <@!203220829473996800>

**protolambda** 18:48
https://enr-viewer.com/ says `0x80e1769b00000000ffffffffffffffff` for eth2 data. (digest, fork version, fork epoch)

**protolambda** 18:49
Can you check your own ENR? See if that matches?

**adiasg** 18:50
Some info for debug:

Command: `./teku --network=teku_config.yaml --rest-api-enabled --eth1-endpoint=https://goerli.infura.io/v3/<endpoint> --eth1-deposit-contract-address=0xdbb44f3e33640A820eECc0b893ED5aEC17150dbf --p2p-discovery-bootnodes=-LK4QHAlBrRpcx9d6JTRA5kVnTNSPwVs-v_QIwBE8wfZxIqPWqqMDGGKpZDXI2lhbbnO66cmGK3eEzot3D_P_MGbcUAhh2F0dG5ldHOIgRebSXZucWmEZXRoMpCA4XabAAAAAP__________gmlkgnY0gmlwhBLDX_-Jc2VjcDI1NmsxoQOnyC60XGPSxv86ncxxezh0khFdgu7E3Cqr4imui_h_6oN0Y3CCIyiDdWRwgiMo`

I think after the initial sync, the Teku instance stopped getting new blocks. This may be an interop issue(?). `1446` was the last finalized epoch from the end of the initial sync.
```
2020-07-26 12:46:29.154+00:00 | TimeTickChannel-0 | INFO  | teku-event-log | Sync Event  *** Current slot: 46369, Head slot: 45728, Connected peers: 1
2020-07-26 12:46:41.155+00:00 | TimeTickChannel-0 | INFO  | teku-event-log | Sync Event  *** Current slot: 46370, Head slot: 45970, Connected peers: 1
2020-07-26 12:46:53.180+00:00 | TimeTickChannel-0 | INFO  | teku-event-log | Sync Event  *** Current slot: 46371, Head slot: 46214, Connected peers: 1
2020-07-26 12:47:09.141+00:00 | TimeTickChannel-0 | INFO  | teku-event-log | Slot Event  *** Slot: 46372, Block:    ... empty, Epoch: 1449, Finalized checkpoint: 1446, Finalized root: 930b11..e906, Peers: 1
2020-07-26 12:47:21.139+00:00 | TimeTickChannel-0 | INFO  | teku-event-log | Slot Event  *** Slot: 46373, Block:    ... empty, Epoch: 1449, Finalized checkpoint: 1446, Finalized root: 930b11..e906, Peers: 1
2020-07-26 12:47:33.139+00:00 | TimeTickChannel-0 | INFO  | teku-event-log | Slot Event  *** Slot: 46374, Block:    ... empty, Epoch: 1449, Finalized checkpoint: 1446, Finalized root: 930b11..e906, Peers: 1
```

**protolambda** 18:50
I think you need to specify a config file if you join with teku

**adiasg** 18:51
Yes, the `--network=teku_config.yaml` is using https://github.com/ethereum/public-attacknets/blob/master/attacknets/lighthouse-attack-0/teku_config.yaml

**protolambda** 18:51
Ah yes, I read too quick. Hmm

**protolambda** 18:54
Connected to the node you're connected to, and it looks fine:
```
 curl http://localhost:4000/consensus/global_votes?epoch=1451
{"current_epoch_active_gwei":4096000000000,"previous_epoch_active_gwei":4096000000000,"current_epoch_attesting_gwei":3968000000000,"current_epoch_target_attesting_gwei":3968000000000,"previous_epoch_attesting_gwei":4096000000000,"previous_epoch_target_attesting_gwei":4096000000000,"previous_epoch_head_attesting_gwei":4096000000000}
```

**adiasg** 18:55
> Can you check your own ENR? See if that matches?
Yes, matches with `0x80e1769b00000000ffffffffffffffff`

**adiasg** 18:58
> I think after the initial sync, the Teku instance stopped getting new blocks.
Are there any known issues for Teku syncing with Lighthouse?

**protolambda** 18:58
Nothing recent that I know of. A few weeks ago there was an issue with metadata RPC exchange, maybe you're hitting that

**protolambda** 18:59
Just checked the peerstore of the node you're using. It says your peer has 0 reputation

**protolambda** 18:59
And your ENR is filled with a non-public IP

**protolambda** 19:00
```
  {
    "peer_id": "16Uiu2HAkxFHgTjQW1Kn5jJfsdDfk2AipvN94jR8nqqYarvQsVHEn",
    "peer_info": {
      "_status": "Healthy",
      "score": {
        "score": 0
      },
      "client": {
        "kind": "Teku",
        "version": "v0.12.2-dev-e64557e5",
        "os_version": "linux-x86_64",
        "protocol_version": "ipfs/0.1.0",
        "agent_string": "teku/teku/v0.12.2-dev-e64557e5/linux-x86_64/-debian-openjdk64bitservervm-java-11"
      },
      "connection_status": {
        "Connected": {
          "in": 0,
          "out": 1
        }
      },
      "listening_addresses": [
        "/ip4/10.128.0.4/tcp/9000/p2p/16Uiu2HAkxFHgTjQW1Kn5jJfsdDfk2AipvN94jR8nqqYarvQsVHEn"
      ],
      "sync_status": "Unknown",
      "meta_data": {
        "seq_number": 0,
        "attnets": "0x0000000000000000"
      }
    }
  },
```

**protolambda** 19:00
I assume that's your teku node?

**adiasg** 19:01
Update: Confirmed that only initial sync happens fine. Gossip is failing. Restarting the client downloads all the blocks up till current head, then it doesn't see any new blocks

**protolambda** 19:02
One problem with restarting teku is that it doesn't persit the p2p priv key or ENR data

**adiasg** 19:02
> I assume that's your teku node?
Yes, that's me

**protolambda** 19:02
`16Uiu2HAkvyJa1Evpm22iAt3MuMw53NJmh3ABkTwZLXPHBzLqcheR` and peer ID just changed to this one?

**adiasg** 19:05
Yep!

**protolambda** 19:05
I'll move to DM for more logs, hope I don't spam here too much

**ajsutton** 21:04
<@!544848504078598144> My guess is Lighthouse is using snappy compression for gossip but your command line hasn't enabled it for Teku.  Try adding `--p2p-snappy-enabled`

**adiasg** 21:24
<@!340345049063882753> Nice catch! That fixed it! 🙂


### 2020-07-27

**somer112** 04:08
Note: This link gives a 404 - https://prysm-attack-0.beaconcha.in/

**terence0083** 04:14
cc <@!97774605351010304> <@471975503859810316>

**phil.eth** 04:36
am i the only one that cant connect to the prysm attacknet?

**prestonvanloon** 04:37
Hi <@!311126836371259402> how are you connecting to the attacknet?

**prestonvanloon** 04:37
and what issue do you have

**phil.eth** 04:37
<@!399309815517544451> ```bazel run //beacon-chain -- --datadir=$HOME/.eth2 --chain-config-file ~/public-attacknets/attacknets/prysm-attack-0/prysm_config.yaml --no-discovery --min-sync-peers=1 --bootstrap-node=enr:-LK4QLQJ7VaRRbrW3jE9fRR-gfKKduK74xSvMQAke_KcEKMOGLtJYy6y97fAtCd9Ou1KxRcl68BsM_LemY8f1Bh80XABh2F0dG5ldHOIAAAAAAAAAACEZXRoMpDDVKVKAAAAAP__________gmlkgnY0gmlwhBK3DPCJc2VjcDI1NmsxoQMLKPinmDnROP9TPUG0R-LdCpv-X9hxRS8G4rCrJ7hQuoN0Y3CCIyiDdWRwgiMo --clear-db --contract-deployment-block 3076295 --deposit-contract "0x0d9d6d3aa0791d3b3f4f489b46dcd2586c1011c4"```

**phil.eth** 04:45
cant sync: `initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0`

**prestonvanloon** 04:45
anything interesting at the debug level?

**nishant0** 04:46
you have `--no-discovery` as a flag 🙂

**prestonvanloon** 04:46
oh that will do it lol

**nishant0** 04:46
You wont be able to find any peers with that flag

**phil.eth** 04:50
okay, then it probably does something different than the lighthouse flag...

**phil.eth** 04:50
how to connect to exactly 1 node?

**prestonvanloon** 04:50
`--no-discovery` disables all discovery, it would only peer with peers that you specify specifically

**prestonvanloon** 04:50
use `--peer` flag

**prestonvanloon** 04:50
to define 1 node

**nishant0** 04:50
yeah ^

**prestonvanloon** 04:51
`--no-discovery --peer=<peer address>`

<@!476250636548308992> is it multiaddress or ENR?

**nishant0** 04:51
both is fine

**prestonvanloon** 04:51
ok cool so put the ENR there or the libp2p multiaddr if you have it

**phil.eth** 04:51
thanks 🙂

**phil.eth** 04:52
works now

**prestonvanloon** 04:52
great!

**p_bitfly** 06:58
<@!363800010518822915> sorry, it is back online now https://prysm-attack-0.beaconcha.in/


### 2020-07-28

**jonny.derp** 06:29
I took down the prysm-attacknet, but the BeaconChain Explorer choked literally one slot away from completing the attack 😅

**jonny.derp** 06:29
https://prysm-attack-0.beaconcha.in/

**jonny.derp** 06:30
Here is my proof it got past the last slot without finalizing:
[attachment: unknown.png]

**somer112** 06:32
Oh shoot... I thought I brought it down! I was messing around with it too

**ajsutton** 06:33
I guess that explains why it was responding so slow when I was testing this afternoon.

**ajsutton** 06:33
Maybe we all contributed.

**jonny.derp** 06:33
Don't try to steal on me now

**jonny.derp** 06:33
😂

**ajsutton** 06:34
It’s ok I’m only claiming 10% of the prize. 😛

**somer112** 06:34
lol, here's where my trouble started:

**somer112** 06:34
[attachment: unknown.png]

**ajsutton** 06:34
Seriously though I only hit one server fairly briefly and not very hard (and it seemed to cope ok except it was slow before I got there)

**jonny.derp** 06:35
yep...i started the attack exactly there

**jonny.derp** 06:35
i notified proto and danny as it was starting

**m.kalinin** 06:35
Jonny opens a new achievement: Serial Network Killer

**jonny.derp** 06:36
i just stopped.....let's see if it recovers.  that'll be interesting

**somer112** 06:40
Looks like it's dead. That's unfortunate I really thought I had that. I made a modification to my beacon client.

**jonny.derp** 06:43
i had this exploit for about a day and a half.  i wasn't going to use it until <@!399309815517544451> taunted me earlier and i showed him a sneak preview. 😂

**jonny.derp** 06:45
i screenshotted a little bump i gave the network earlier today.  <@!203220829473996800> and <@!291925846556540928> saw it.
[attachment: unknown.png]

**jonny.derp** 06:47
<@!703737301100134542> you should try again when they restart

**somer112** 06:48
Yes, I suppose I can do that. I'll know for sure then, one way or another.

**somer112** 06:58
FWIW here's where my client ended up:
[attachment: unknown.png]

**prestonvanloon** 06:59
Nice job <@604062686623432740>

**prestonvanloon** 06:59
<@&595683609080365088> ^

**jonny.derp** 06:59
> FWIW here's where my client ended up:
<@!703737301100134542> 

is it not syncing anymore?  Try restarting it.

**prestonvanloon** 07:00
Anything we can improve?

**jonny.derp** 07:00
> Nice job <@!604062686623432740>
<@!399309815517544451> 

 i specifically wrote the exploit in Python to make you happy 😂

**prestonvanloon** 07:00
Oh boy

**jonny.derp** 07:01
> Oh boy
<@!399309815517544451> 

lol..fwiw, im not much of a python person either. i just thought it would be funny

**jonny.derp** 07:01
> Anything we can improve?
<@!399309815517544451> 

i just break things...you know this

**nishant0** 07:02
oh awesome !

**prestonvanloon** 07:02
Funny indeed lol

**nishant0** 07:02
great job <@!604062686623432740>

**jonny.derp** 07:02
kidding... of course.  ill write it up.

**nishant0** 07:02
what was the exploit ?

**jonny.derp** 07:02
DoS

**prestonvanloon** 07:02
He put some python where it shouldn’t be

**jonny.derp** 07:02
lol

**nishant0** 07:02
lol

**jonny.derp** 07:03
> He put some python where it shouldn’t be
<@!399309815517544451> 

screenshotting this to use against you lol

**prestonvanloon** 07:03
Yes pls do, I deserve it for complaining

**jonny.derp** 07:03
The network recovered

**jonny.derp** 07:03
btw

**jonny.derp** 07:04
i just noticed

**jonny.derp** 07:04
wow

**nishant0** 07:04
<@!703737301100134542> that error is interesting, curious on how you are getting a state root error

**nishant0** 07:04
i just checked my prysm node and it seemed fine, other than the lack of finality

**jonny.derp** 07:04
[attachment: unknown.png]

**jonny.derp** 07:05
impressive

**prestonvanloon** 07:05
💪💪💪💪

**somer112** 07:05
<@!476250636548308992> I messed around with my client trying some things.

**nishant0** 07:05
ah k

**nishant0** 07:05
that might explain it

**butta** 09:41
congratz <@!604062686623432740>

**terence0083** 13:42
<@!604062686623432740> was the attack succesfull? hard to tell from this chat

**terence0083** 13:44
it was, I just saw twitter. Gonna dm you for detail


### 2020-07-29

**butta** 10:48
https://prysm-attack-0.beaconcha.in/blocks

**butta** 10:48
finality issues

**butta** 10:48
who's attacking?

**m.kalinin** 10:59
Here it is https://github.com/ethereum/public-attacknets/issues/9

**ajsutton** 22:59
For those interested in progress on the Teku attack I've posted an update: https://github.com/ethereum/public-attacknets/issues/7#issuecomment-665966067 Sorry for the delay in public updates.

**jonny.derp** 23:31
> For those interested in progress on the Teku attack I've posted an update  Sorry for the delay in public updates.
<@340345049063882753> 

Well done... thanks for the explanation


### 2020-07-31

**chefdomi** 05:26
hey guys. im new here. how to join the testnet

**philcares** 06:23
> hey guys. im new here. how to join the testnet
<@!711155996944498710> Best is to check out https://invite.gg/ethstaker for help. They gladly answer such questions.

**chefdomi** 06:24
ok thks bro


### 2020-08-10

**protolambda** 12:39
Heads up: planning to do updates of each client on the attack network today. There might be some instability because of it, since the network is still relatively small. If there are any unforeseen problems I will let you all know.


### 2020-08-14

**protolambda** 20:28
Update: prysm had a problem with roughtime server usage, and got out of sync with the attacknet. We will be updating it soon, and in the meantime the net is stable, but with prysm validators offline. This means that the goal of attacking finality cannot be pursued currently, as it is already broken. Medalla is already getting better, so we hope to have the attacknet ready again soon as well.


### 2020-08-20

**adiasg** 04:04
The attacknet is operational again! Have at it everyone 🙂


### 2020-09-01

**protolambda** 18:04
Moving some validator keys around on the multi-client attacknet, and re-syncing lighthouse nodes for the new update. You may see some temporary instability.

**protolambda** 19:18
Update:
- Expect longer instabity for a while. Planned move of keystores to prysm while updating lighthouse was not effective; prysm peers had problems restarting into a chain without finalizing peers.
- Teku is temporarily down as well. Took the keys out for a full redeploy of keys, but having problems with restarting nodes, investigating the issue there.
- Resyncing lighthouse (they changed db schema), which should then help the chain get back online.

**protolambda** 21:07
Update: net is restored to some extent. Teku maintaining the chain, lighthouse syncing. Will soon add back prysm, and then everything is up to date.


### 2020-09-04

**protolambda** 12:58
Update: mc attacknet is stable for a few days now, so I'm redistributing keys back evenly between different client types


### 2020-09-20

**protolambda** 17:37
Updating some nodes, slowly. Some security fixes will be introduced, but you're welcome to help find more bugs/vulns, we're not done yet! Rewards were increased a while ago too, don't miss out.


### 2020-09-21

**dmitriishmatko** 10:53
Teku nodes look far behind in Attacknet with a lot of memory consumed.
Are you going to restart them?

**protolambda** 11:56
Update with Teku was troublesome, 3 packed behind at first, but got them synced. Looks like they have problems again

**protolambda** 11:57
Will investigate

**protolambda** 11:58
Teku nodes don't run the full 1/3 of keys now, so net should stay relatively stable.

**protolambda** 12:22
It was hitting memory limits due to JVM being too eager. Tuning JVM memory limit, removing keystore lockfiles (prevented the automated restarts, eth2stats client entries are live but not updating due to restart fails), and restarting. Hope to have Teku back soon 🙂

**protolambda** 12:33
It may be stopping because of another reason, memory limit changes didn't help. Investigating...

**protolambda** 13:04
Teku is back in the game. Fun configuration issue on our end: allocated a lot to the JVM heap, but (afaik) should have left more buffer for non-java buffers (network, rocksdb, etc.).


### 2020-09-25

**dmitriishmatko** 11:57
Hi
I  have some discovery bug. Teku affected, Prysm affected, Lighthouse is not affected by my code review and tests.
I've tried attack with it and it was not successful, discovery is using only one thread in Teku, something similar in Prysm and memory usage is not increasing. But it's still a bug.
Where should I report, directly to Teku and Prysm, or I could create issue in Attacknet github?

**dmitriishmatko** 12:11
random packet ->
<- whoareyou
malformed authheadermessage packet ->
malformed authheadermessage packet (same) ->
malformed authheadermessage packet (same) ->
malformed authheadermessage packet (same) ->
correct authheadermessage packet ->
will pass for Teku/Prysm
they are not dropping session from first malformed authheader
and authheader has ec curve verify, which is expensive
even for bad packet

**dmitriishmatko** 12:11
and 5.1 adds only aes above
which is way cheaper than ec curve

**nishant0** 12:13
oh interesting

**nishant0** 12:14
I think an issue in our repo is fine for this, would make it easier to tracl

**nishant0** 12:14
*track

**agemanning** 12:14
You're sending the malformed authheader and making the server check the secp256k1 Sig?

**dmitriishmatko** 12:14
yeah

**dmitriishmatko** 12:15
i modify idNonce

**dmitriishmatko** 12:15
its check is last both in Teku and Prysm

**nishant0** 12:15
this sounds like a bug to me

**dmitriishmatko** 12:15
yeah its definitely a bug

**dmitriishmatko** 12:16
I will create issues both in Teku and Prysm githubs so

**dmitriishmatko** 12:16
I have test for go

**agemanning** 12:16
Right. So yeah, if we get a bad packet we drop a session the send a whoareyou so you have to repeat?

**nishant0** 12:16
perfect, thanks a lot 👍

**dmitriishmatko** 12:17
<@!498009160982724610> yeah, I think it will be correct. Lighthouse doing it this way already

**dmitriishmatko** 12:29
https://github.com/prysmaticlabs/prysm/issues/7346

**nishant0** 12:35
Thanks !

**protolambda** 12:43
<@!539495253418180618> and I were hitting similar discv5 problems, thought it was a user error on our side, interesting

**dmitriishmatko** 12:48
Teku
https://github.com/PegaSysEng/teku/issues/2846

**deme1744** 13:38
<@!425907307621122049> in Nimbus the session isn't dropped either in discv5, but I actually  realized this when implementing discv5.1 and adjusted it in the new implementation. I'll do the same fix in the older discv5.0 code too considering it will be used a while still.

**deme1744** 13:45
The idNonce check however did always happen before the signature check.

**deme1744** 13:46
But in discv5.1 that is something that is not being passed anymore in the handshake.

**dmitriishmatko** 14:43
anyway you could change which part of AuthHeaderMessagePacket to break, it's not limited to idNonce, so dropping the session is the best


### 2020-10-05

**protolambda** 01:53
Teku nodes temporarily went offline due to a memory issue and wouldn't get back on due to keystore lockfiles. Resolved now


### 2020-11-06

**protolambda** 15:28
Attacknet was already deprecated a while ago, with the shift to bounty program. Terminated the nodes today. We are spinning up new infra for devnets, and if you need a v1.0.0 network to test and bug hunt, you are more than welcome to join those.
We are starting off next week with a devnet with a single week lifespan, then moving to a bigger longer net. Just contact me if you want to jump in early. Later larger net will be public, dev-controlled, and a good target for bug hunting.


### 2020-12-10

**djrtwo** 14:51
attacknets were deprecated in favor of the more general bug bounty program and private, responsible disclosure of issues
going to the channel graveyard

