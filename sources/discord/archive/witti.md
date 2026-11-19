# #witti

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-05-05

**protolambda** 14:13
A new channel to focus on schlesi specific communication <a:interop:657594910794317865>

**protolambda** 14:13
<@!557201004060213248> can you link the most important docs? I'll pin it for others

**donschoe** 14:14
🤓 🗒️  Documentation: https://github.com/goerli/schlesi

**chfast** 15:03
What's the difference to topaz?

**raulj** 15:04
It is a roughly 50/50% multiclient testnet between lighthouse and prysm

**raulj** 15:04
Topaz is 100% prysm

**djrtwo** 15:19
schlesi is also much much smaller (both node and validator counts)
you can check it out here! https://schlesi.beaconcha.in/

**donschoe** 16:09
Added a section to the F.A.Q. https://github.com/goerli/schlesi#faq


### 2020-05-06

**donschoe** 09:06
https://eth2stats.io/schlesi-testnet

**protolambda** 09:26
Only works in incognito tab for me, think local caches make it appear as missing

**donschoe** 09:27
I'm always incognito 🦌

**notmcd** 11:11
I would love to run a validator on avado, any ELI5 tips?

**donschoe** 12:36
What I do is compile lighthouse or prysm binaries on my workstation and then distribute them to less powerfull boxes. This avoids taking up lots of processing time and disk space for toolchains on the validator nodes.

**donschoe** 12:36
Have you read the Schlesi docs yet?

**protolambda** 14:53
I tried building static binaries of prysm and lighthouse, but no luck on either. Bazel is not liking static Go flags, and has dependencies that are shared libs etc. And lighthouse requires openssl, which I can't seem to get statically linked in.

**protolambda** 14:54
But docker should still work to have a reasonably lightweight but portable build

**donschoe** 15:11
ok interesting

**donschoe** 15:11
I just run bazel build

**donschoe** 15:12
and take the stripped binaries

**donschoe** 15:12
but I'm using Archlinux on all of my boxes, so I didn't even have thr chance to notice they are not statically linked

**donschoe** 15:13
<3 Arch

**protolambda** 15:18
Running arch too. And the whole lighthouse team too. Lol

**protolambda** 15:19
But yes, not statically linked. Probably also need glibc and whatnot

**protolambda** 15:19
At least Rumor and zrnt can be compiled statically, and have dockerfiles for a liblinux image of just a few MB 🙂

**mbaxter5749** 17:16
We just merged in snappy compression for gossip, so teku can now sync to the schlesi chainhead: https://github.com/PegaSysEng/teku/pull/1722

**donschoe** 17:17
Nice!!! 🥳 👏👏👏

**djrtwo** 20:27
schlesi seems down. or at least https://schlesi.beaconcha.in/ isn't showing activity

**djrtwo** 20:27
<@!680421298249531451> did you break it? 😅

**torfbolt** 20:47
Hmm, I'm currently trying to sync up a Teku node and it reports current slot as 68035, much higher than the one displayed on beaconcha.in

**djrtwo** 20:48
might be the block explorer

**djrtwo** 20:48
maybe their (i'm assuming) prysm node fell out of sync or went offline

**ajsutton** 20:49
I'm still going to add to our marketing materials that we can sync to *and beyond* schlesi head.

**protolambda** 21:31
<@!645357884300853258> <@!340345049063882753> eth2stats schlesi tab reports 68255 now: https://eth2stats.io/schlesi-testnet

**protolambda** 21:31
So beaconchain explorer is out of sync

**protolambda** 21:31
Last reported block on the explorer is 3 hours old, confirmed

**torfbolt** 22:24
Nice, Teku synced up to head on the first try, no problems so far

**djrtwo** 22:25
excellent!

**torfbolt** 22:25
But with only 3 peers... is that normal?

**protolambda** 22:25
yes, schlesi is super small, and peers are hard to find due to mixup with topaz

**protolambda** 22:25
I'm putting more nodes online now

**ajsutton** 22:57
<@!645357884300853258> That's very exciting. I haven't even had a chance to do that yet - the gossip fixes only merged in overnight my time.

**protolambda** 23:15
See prysm interop channel

**protolambda** 23:16
I hit a sync bug where it's skipping a slot, and then complaining the next block has a parent that doesn't match


### 2020-05-07

**donschoe** 08:34
My schlesi nodes are fine, must be the explorer <@!97774605351010304> <@!471975503859810316>

**donschoe** 08:35
You can always check the bootnodes at https://eth2stats.io/schlesi-testnet <@!291925846556540928>

**p_bitfly** 08:41
our schlesi node crashed and went out of sync

**p_bitfly** 08:59
should be all good now

**donschoe** 08:59
looking good!

**roninkaizen** 09:02
<@!471975503859810316> 
are you ops of handelaar ?

**donschoe** 09:51
https://asciinema.org/a/327530

**donschoe** 09:51
Now I got to add Nimbus

**torfbolt** 10:02
Are any of the schlesi-compatible clients available for arm64 yet? I'd like to test on my nanopc. So far I had no success cross-compiling prysm for arm64

**paulhauner** 10:05
Last time I checked Lighthouse compiled on my Pi4

**paulhauner** 10:06
And if it fails we’ll fix it

**paulhauner** 10:06
It’s just not part of our CI at the moment so I can’t guarantee it

**torfbolt** 10:33
Not compiling, lots of "error[E0308]: mismatched types" in leveldb

**paulhauner** 10:45
Oh I thought we fixed that

**paulhauner** 10:45
Let me have a look

**paulhauner** 10:45
Perhaps something changed upstream

**paulhauner** 10:46
We’ve already patched this specific issue

**nishant0** 10:46
<@!645357884300853258> hey how are you cross-compiling prysm ?

**nishant0** 10:46
it should still work

**nishant0** 10:48
```
bazel build  --config=linux_arm64 //beacon-chain
```

**torfbolt** 11:07
<@476250636548308992> yep, tried that, failed with "ERROR: /home/dk/.cache/bazel/_bazel_dk/cf7cb8fd813e3a741af795c8757374ea/external/com_google_protobuf/BUILD:378:1: C++ compilation of rule '@com_google_protobuf//:protoc_lib' failed (Exit 1) clang failed: error executing command /usr/bin/clang '--target=x86_64-unknown-linux-gnu' -nostdinc -U_FORTIFY_SOURCE -fstack-protector -fno-omit-frame-pointer -fcolor-diagnostics -Wall -Wthread-safety -Wself-assign -idirafter ... (remaining 59 argument(s) skipped)"
I guess my local cross-build env is not properly configured

**torfbolt** 11:18
<@361447803194441738> That one? https://github.com/sigp/lighthouse/issues/880
Looks like the patch didn't make it into a leveldb release yet.

**paulhauner** 11:38
Yep that’s the one. I thought we had patched to use our version, but seemingly not

**paulhauner** 11:39
I’m not at my PC, otherwise I’d make you a branch

**paulhauner** 11:39
All the needs to happen is beacon_node/beacon_chain/store/Cargo.toml gets redirected to that

**jonny.derp** 12:50
I did a quick crawl yesterday and found 11 nodes on schlesi.  Does that sound about right?

**nishant0** 12:54
https://eth2stats.io/schlesi-testnet

**nishant0** 12:54
I am guessing about 24 peers

**nishant0** 12:54
if the bootnodes are accurate

**jonny.derp** 12:55
Ah ok...I didn't realize it was on eth2stats.  Thanks!

**protolambda** 14:42
https://eth2stats.io/schlesi-testnet/map
Running 4x lighthouse and 4x prysm. Now onwards to adding 4x teku 🙂

**nishant0** 14:42
nice

**nishant0** 14:42
whats the setup to manage all the nodes like ?

**protolambda** 14:43
Ansible to provision machines to different regions (and different cloud providers in the future, just aws now), and then "parties": groups of nodes, tagged with a testnet also

**protolambda** 14:44
Each remote runs docker, and ansible script takes my party configs and manages the docker containers for various things (validator, beacon, eth2stats, etc)

**protolambda** 14:45
I had dokku previously as well, to git-push these apps running on the remote, but it caused more devops problems than it was good for.

**nishant0** 15:05
nice, seems like provisioning multiple nodes isn't an issue. Although setting up nodes in different regions and spreading them out equally seems complicated

**protolambda** 15:15
That's the easiest part honestly. Cloud providers with ansible api are easy. Although with a kubernetes approach it would probably be a nightmare to have them under multiple regions yes.

**donschoe** 15:45
is there a way to add teku to eth2stats?

**djrtwo** 15:45
think <@!203220829473996800> is looking into adding support

**donschoe** 15:46
cool

**donschoe** 15:46
I also synced my first nimbus node

**donschoe** 15:46
so we would need that too 😋

**djrtwo** 15:46
🔥

**protolambda** 15:47
Can add that too in my PR if someone can link me the nimbus API docs

**protolambda** 15:47
And preferably instructions to run a testnode. Running teku now, and testing with that

**donschoe** 15:47
I only managed a partial sync with nimbus yet

**donschoe** 15:48
I started a document for nimbus in the Schlesi repo

**protolambda** 15:48
great, will have a look once I get through teku things fully, just deployed my node, need to monitor first logs 🙂

**donschoe** 15:48
https://github.com/goerli/schlesi/tree/master/nimbus

**donschoe** 15:49
I'm stuck here though

https://github.com/status-im/nim-beacon-chain/issues/989

**protolambda** 15:50
```
2020-05-07 15:48:31,511 main INFO Logging file location: /root/.local/share/teku/logs/teku.log
2020-05-07 15:48:31,511 main INFO Logging includes events: true
2020-05-07 15:48:31,513 main INFO Logging includes color: true
15:48:31.608 INFO  - Using data path: /data
15:48:31.647 INFO  - Initializing storage
15:48:34.652 INFO  - Storage initialization complete
15:48:35.020 INFO  - Loading genesis from https://github.com/goerli/schlesi/raw/master/teku/genesis.ssz
15:48:38.284 INFO  - Listening for connections on: /ip4/18.156.135.247/tcp/9000/p2p/16Uiu2HAmL9yqMHg2HAeoMCyhrdLQmpaJRnskD7Er4TCNBShTDGBC
15:48:38.559 INFO  - Local ENR: enr:-KG4QElgdmJsx60_bbeHFe9nIUDJook9ieBNy0SQ6WL9UCVNeEtUHlrmpApSbFKNgXDzLoAgQWJGhwI6a2rZMUtIjR4ChGV0aDKQmSXv1gAAAAD__________4JpZIJ2NIJpcIQSnIf3iXNlY3AyNTZrMaEDb28RexwzqK6AZM6UGfpCHvFHPlHvFaJQADNkqzIRHiuDdGNwgiMog3VkcIIjKA
15:48:42.816 INFO  - Slot Event *** Slot: 73743, Block:  x ... empty, Epoch: 2304, Finalized Epoch: 0, Finalized Root: 0xc9cb..db82, Peers: 2
15:48:44.057 INFO  - New AggregateAndProof with block root:  0x157989f8674de0e9fbd7946e754a72bdc92cfb1e69f190169bf4bb5ef6a99177 detected.
15:48:44.081 INFO  - New AggregateAndProof with block root:  0x157989f8674de0e9fbd7946e754a72bdc92cfb1e69f190169bf4bb5ef6a99177 detected.
15:48:48.165 INFO  - Sync Event *** Current slot: 73744, Head block: 96, Connected peers: 2
```
Yay, teku is running

**protolambda** 18:35
Look who is listed now <a:parrot:393575966565335040>
[attachment: teku_000.png]

**protolambda** 18:35
<@!557201004060213248> Teku officially joined the game  now. Thank you for your help with Schlesi 🙂

**protolambda** 18:36
And congrats to the whole <@&595683059651706974> team!

**rabbleon** 18:54
<@!203220829473996800> How are you running `eth2stats` with Teku?  Same as lighthouse effectively?

**rabbleon** 18:55
Oh I see your PR in the repo now

**protolambda** 18:58
<@!536021795892101151> Instructions in the new README in the PR. And docker image here: https://hub.docker.com/repository/docker/protolambda/eth2stats-client

**torfbolt** 20:58
Has anyone tried running Teku with an ipv6 address? It crashed for me...

**ajsutton** 21:10
<@!645357884300853258> If it provided an exception when it crashed logging a bug with that detail (or the whole log file if available) would be very useful.

**torfbolt** 21:35
<@340345049063882753> https://github.com/PegaSysEng/teku/issues/1736
The good news: once IPv6 is disabled, it seems to run fine on my ARM machine 🙂

**ajsutton** 21:54
That's excellent thanks, I can see where things are going wrong from just that summary though not yet sure how to fix it.  Is that 64bit ARM?  And did you have to do anything special to get rocksdb to work?

**torfbolt** 22:02
Yep, ARM64. I copied over the install/teku folder and it worked out of the box (after switching off ipv6)

**ajsutton** 22:03
Nice, I'd tried it on a raspberry pi on the weekend for fun but had installed Raspbian which I later realised was only 32bit.  Will have to try again with ubuntu.  I can now see why ipv6 isn't working, hopefully will have a fix up for review soon.


### 2020-05-08

**torfbolt** 09:21
<@203220829473996800> I'm in there too now, thanks for the teku patch :)
One comment: I had to use --beacon.addr="http://localhost:5051", while the docu says --beacon.addr="localhost:5051"

**protolambda** 09:36
Oh right, it's without http protocol prefix for grpc Prysm, but with for lighthouse and teku

**donschoe** 10:52
the default teku metrics port is 8008 not 8080

**donschoe** 10:52
I added two teku bootnodes

**donschoe** 10:52
https://github.com/goerli/schlesi/commit/2e157f1bedcdd0109212f2c6d7031d944f9c5cd4

**donschoe** 10:53
but the ENR is shorter than the others

**donschoe** 10:53
do I need to worry?

**nishant0** 10:54
I think their bootnodes might not have the `attnets` and `eth2` key in their enrs

**nishant0** 10:55
for the purposes of a bootnode it isn't necessary to have those 2 keys in the ENR, so 
it should be fine

**donschoe** 10:56
ok

**protolambda** 11:10
<@557201004060213248> I thought I listed 8008 correctly in the eth2stats client readme. Did I miss something? Where should it be 8008?

**torfbolt** 11:30
<@340345049063882753> Bug is fixed, it runs on my machine now with ipv6 enabled. Although I don't think I actually have ipv6 traffic on the node.

**torfbolt** 11:32
Does it make sense to test this? Do we have (boot-)nodes with public ipv6 addresses on the network?

**nishant0** 12:05
all the bootnodes from <@!557201004060213248> are ipv4

**djrtwo** 20:34
Lodestar syncing 4th epoch of schlesi! Great work  <@545555441518772225> <@203220829473996800> and the rest of the lodestar team!

**jonny.derp** 23:44
Can someone identify this node_id on schlesi?

`d1dfa11bafb7520082eca901eb4d72dd50bef67608259ddaa2cb5a0de063b433`

As of a few minutes ago it's ip seemed to switch from a valid global IP to a 192.168 IP.  I have seen this happen other times and I am curious what client it is

**jonny.derp** 23:45
Also..we should be better about filtering these IP addresses

**nishant0** 23:46
when you say ip, you mean its enr gets updated again ?

**jonny.derp** 23:48
ya it went from an 87.18..xxxxx ip address with an seq_no of 309 to this 192.168 with a seq_no of 394

**jonny.derp** 23:48
i've seen a similar issue on topaz

**nishant0** 23:52
Afaik, once a public ip is assigned it doesn't go back to a private ip for prysm

**agemanning** 23:55
This can happen with lighthouse if it is connected to more local ip nodes than external IP nodes

**jonny.derp** 23:55
fyi, it's using Prysm default ports of 12000 and 13000. I can gather more evidence, but when the node is using a valid public ip, the udp port is 1024

**agemanning** 23:56
Doesn't sound like lighthouse then

**jonny.derp** 23:56
> This can happen with lighthouse if it is connected to more local ip nodes than external IP nodes
<@!498009160982724610> 

ya, i was aware it could happen in lighthouse...i've just never seen it happen in practice

**jonny.derp** 23:58
<@!476250636548308992> i could provide a csv from what i am seeing on topaz if it's valuable.  i see several examples of it rn.  Gunna go eat dinner...i will investigate more later

**nishant0** 23:59
ok thanks, it might be a bug with our endpoint predictor in discv5

**nishant0** 23:59
by right it should only be using external addresses

**protolambda** 23:59
<@!604062686623432740> just checked the ips of all my nodes, 87.18.xxx doesn't match mine, can rule out half of eth2stats now 😉


### 2020-05-09

**nishant0** 00:02
although this part is wierd:
> fyi, it's using Prysm default ports of 12000 and 13000. I can gather more evidence, but when the node is using a valid public ip, the udp port is 1024
thinking it might be a bug with our endpoint predictor

**nishant0** 00:05
Probably as an easy solution to this I can disable the endpoint prediction for node's which have specified a public ip

**ajsutton** 00:16
<@!203220829473996800> If you pull the latest teku docker image and specify `--metrics-host-whitelist=*` you'll be able to access metrics from any host rather than being blocked by the dns spoofing protection.  If the port isn't hidden inside a docker network and you care if the metrics are kept secret or not you may want to whitelist specific domains (it takes a list). `TEKU_METRICS_HOST_WHITELIST=*` is the equivalent env var because docker folk seem to love their env vars. 🙂

**protolambda** 00:18
I'm using aws security groups to manage incoming connections to ports like metrics, but cool that teku also offers that functionality! Decentralization of security features!

**ajsutton** 00:19
It was one of the few things the initial Pantheon (now besu) security audit pinged us for.  We're using the metrics server from besu so inherited the fix.

**protolambda** 00:20
Nice 👍

**adiasg** 00:21
Syncing Schlesi using the pyspec, on RPi4
[attachment: Screenshot_from_2020-05-08_17-11-09.png]

**adiasg** 00:21
[attachment: photo_2020-05-08_17-19-08.jpg]

**adiasg** 00:22
~ 36 slots/sec, with BLS disabled

**adiasg** 00:23
(Proto has been down this path before with fastspec, getting much better sync speeds 🙏)

**protolambda** 00:24
It may be slow, but very cool to see it run on rpi4 though Aditya! 👏

**jonny.derp** 00:42
> although this part is wierd:
> thinking it might be a bug with our endpoint predictor
<@476250636548308992> 

Just finished up dinner.  Do u need that csv?

**jonny.derp** 00:43
Another interesting thing (assuming I am remembering correctly) most if not all are validating nodes

**nishant0** 00:44
yeah that would be great 🙂

**nishant0** 00:47
https://github.com/prysmaticlabs/prysm/pull/5788

**nishant0** 00:47
also opened this up, so it should stop the issue you saw from happening in prysm for now

**jonny.derp** 00:51
Should be sorted by node_id & seq_no if I remember correctly.  These are the node-ids in topaz (as of like an hour ago) that are associated with enrs with bad ips
[attachment: foo.csv]

**jonny.derp** 00:52
> also opened this up, so it should stop the issue you saw from happening in prysm for now
<@!476250636548308992> wow....you are fast

**nishant0** 00:54
awesome, thanks for collecting all this data. 
haha its morning here, so figured it wouldn't be a bad thing to start the day on.

**jonny.derp** 00:54
oh should i add it to the PR instead of here?

**nishant0** 00:54
that would be fine too 👍

**jonny.derp** 00:54
> awesome, thanks for collecting all this data. 
> haha its morning here, so figured it wouldn't be a bad thing to start the day on.
<@!476250636548308992> 

happy to help 🙂

**jonny.derp** 00:54
ok will do

**nishant0** 00:54
how do you collect all this data ?

**jonny.derp** 00:56
Using a little network crawler I wrote.  It's still in development, but it's starting to be more useful.  A lot of the code is based on <@!498009160982724610>'s stuff

**jonny.derp** 00:56
https://github.com/prrkl/imp

**nishant0** 00:58
awesome

**djrtwo** 01:08
Nice <@544848504078598144>! Glad we have a canonical pi keeping an eye on things...
Pyspec: the way, the truth

**jonny.derp** 01:11
Here's a snapshot of the distribution of persistent committee subscriptions on schlesi. Looks good at a glance
[attachment: 2020-05-08_20.10.41.jpg]

**nishant0** 01:11
nice

**nishant0** 01:13
how many peers is that accounting for?

**jonny.derp** 01:15
i ran it a couple of hours ago....i believe it was 49 peers

**nishant0** 01:16
nice, seems like schlesi is growing now

**donschoe** 10:02
> ya it went from an 87.18..xxxxx ip address with an seq_no of 309 to this 192.168 with a seq_no of 394
<@604062686623432740> that's probably one of my nodes according to the IP. I'm running Prysm, Lighthouse, Teku, and Nimbus. I can check once I get back home.

**donschoe** 10:04
Also, there are use cases where you want the local IP

**donschoe** 10:04
In my case, I run around 16 nodes in a local network

**donschoe** 10:05
where as the public ip is not really accessible and changes daily

**jonny.derp** 15:10
> Also, there are use cases where you want the local IP
<@557201004060213248> 

It doesn't seem like the best idea to have your local IP in the ENR.  Your 16 nodes can talk, but it seems like it will just cause problems for everyone else.  It seems like there should be a better way to configure this.  I think you can just feed these nodes the multiaddresses with the local IP to get them talking and let them use discovery to find external nodes.... I'm pretty sure I've done this with prysm, teku (although it's been awhile) and lighthouse.

**jonny.derp** 15:11
> where as the public ip is not really accessible and changes daily
<@557201004060213248> 

That's kind of a bummer, but the good news is that it is a great test

**donschoe** 15:17
> It doesn't seem like the best idea to have your local IP in the ENR.

Why don't we put both in the ENR and let the node check public, private, and local IP for the best way to reach the node and stick to the one that works?

**donschoe** 15:18
I'm a big fan of multi-address but keep getting told that it's bad to use and won't help with discovery.

**jonny.derp** 15:31
> I'm a big fan of multi-address but keep getting told that it's bad to use and won't help with discovery.
<@557201004060213248> 

I don't know the context of the convo, but I would argue that there will be people that want to statically peer like this and seems appropriate in your case.  That being said, if several supernodes decide to statically peer like this and don't accept any other peers....this could lead to a network partition ....maybe that's what they meant by "bad"?

**protolambda** 15:37
Felix is probably the best person to explain it to you, but TLDR is that multi-addrs are not signed like the ENR is, and discovery would be a mess if anyone can combine any peer id with any address. Multi addresses are great, but simply for a different more static use case

**jonny.derp** 15:39
> Felix is probably the best person to explain it to you, but TLDR is that multi-addrs are not signed like the ENR is, and discovery would be a mess if anyone can combine any peer id with any address. Multi addresses are great, but simply for a different more static use case
<@203220829473996800> 

If it's my node I don't need to worry about  it though, right?  Or is there another reason?

**protolambda** 15:41
Also, another problem is that the peer id in the multi address is not the same thing as a raw pubkey, or a node Id as used in discovery.

**protolambda** 15:41
Yes, for your own nodes, when you statically peer, it doesn't matter. All you need is the libp2p peer id and address

**protolambda** 15:45
Regarding public and private ip in the same ENR; interesting idea, but there can be more layers of ips. Example; container localhost>docker ip>localhost>typical lan>external IP. And with cloud providers and virtual networks it gets even worse

**protolambda** 15:47
Using just the most external IP should work, and best practice in a public setting. Should also resolve fine, although with a little extra step, when connecting nodes in the same network

**somer112** 16:46
Took a bit of messing around but I'm finally live! ^^ (Prysm)
https://schlesi.beaconcha.in/validator/99cbb03047c8e8a3b885e53f11d8bfb031557cff7513518092798fda08d77b6f0d17391da7916888e72abd79498ca14d


### 2020-05-10

**lsankar** 01:11
<@!557201004060213248>  which nimbus branch has the schlesi target mentioned here: https://github.com/goerli/schlesi/tree/master/nimbus ? couldn't find a devel branch

**torfbolt** 08:19
<@345680403052625930> Devel branch of the client: https://github.com/status-im/nim-beacon-chain/tree/devel

**donschoe** 10:54
yeah sorry that documentation is still work in progress

**protolambda** 11:04
I'm going to give nimbus schlesi a shot, let's see how far I get

**protolambda** 11:38
Reading through your nimbus issue 989 <@!557201004060213248> , I will try to debug sync against Rumor once I get nimbus running again

**donschoe** 11:41
thanks

**donschoe** 11:41
I'll review this tomorrow

**protolambda** 12:05
Ok, it synced for a little bit, then hit the same thing as you

**protolambda** 16:28
I documented more nimbus interop things in their discord, if you are interested <@557201004060213248>

**donschoe** 16:41
I am!

**roninkaizen** 16:42
hello,
i am roninkaizen and would like to participate 😉

**roninkaizen** 16:51
hey <@!345680403052625930> 
your request for 32 GöEth has been fulfilled,
as you like to exchange about setting up the validator, feel free to pm 🙂

**protolambda** 17:04
<@626146507485085737> please clarify yourself about that request, I can't find it here in this discord. Your message reads a lot like common crypto spam, sorry.

**roninkaizen** 17:23
sorry to hear about that,
i am really willing and interested, also due to the fact, that i was elected as goerli-validator a while ago 😉

**roninkaizen** 17:23
<@!203220829473996800>

**roninkaizen** 17:25
although it is not very common to cross reference:
https://gitter.im/goerli/testnet
i just noticed a corresponding name and wanted to get in contact to exchange about experiences and
"go through the single steps" since i was not able to join yet, unfortunately

**protolambda** 17:26
Ah that clears things up, thanks. And sorry about that. Just got a lot of crypto scam messages lately

**roninkaizen** 17:27
i am aware of that,
therefor my (hopeful) kind and declarative description about my intentions

**protolambda** 17:29
Great. Let me know if you have any questions. You want to participate as schlesi validator?

**roninkaizen** 17:29
jep

**protolambda** 17:29
Have you tried other testnets before? Like the ones by Prysm?

**roninkaizen** 17:30
dothereum

**protolambda** 17:30
Other Eth2 testnets is what I meant, sorry

**roninkaizen** 17:31
not yet, spent most of my energies to
goerli and dothereum yet, no eth2.experiences

**protolambda** 17:32
Ah ok, no problem, it's not too difficult to get started.

**protolambda** 17:33
To begin, you can run just the beacon node, which is a requirement to run a validator later.

**roninkaizen** 17:33
ah

**roninkaizen** 17:33
ok

**protolambda** 17:34
Prysm and Lighthouse are good choices to run, and then later run a validator with

**roninkaizen** 17:34
q9f introduced me a week ago

**roninkaizen** 17:35
and reading into, rust --lighthouse as choice is more interesting to me

**protolambda** 17:35
Are you in their discord yet? They are helpful if you want to dig deeper into lighthouse

**roninkaizen** 17:36
do you have a link?

**protolambda** 17:37
https://discord.gg/uC7TuaH

**roninkaizen** 17:37
thank you!

**protolambda** 17:39
And <@557201004060213248> has put together the essentials on how to get a lighthouse node, and validator, running here: https://github.com/goerli/schlesi/blob/master/light/README.md

**roninkaizen** 17:46
so i started my first beacon node

**roninkaizen** 17:46
[attachment: unknown.png]

**protolambda** 17:47
Nice, have you portforwarded your node, so other nodes can reach it?

**roninkaizen** 17:47
hm, how would you do it?

**roninkaizen** 17:49
or better how to add at least two external peers with cli

**protolambda** 17:49
You're running the node on a home network I assume? Search "port forward" on Google, it's similar to a lot of other applications. You want TCP and UDP 9000 to be open for lighthouse

**protolambda** 17:51
Then the discovery v5 can be effective; via the bootnodes your ip is discovered by other schlesi nodes, and they can connect to you. Right now you're only making outbound connections, and only just started, so your peer count is low

**protolambda** 17:53
Also, the schlesi config is baked in for the latest lighthouse, so I think you can omit the testnet dir option. Your node then defaults to learning about other peers through the default bootnodes

**roninkaizen** 17:53
well then i set up the port forward TCP/UDP 9000 in/out

**roninkaizen** 17:54
and start another 2 other nodes on two other systems somewhere else

**protolambda** 17:55
Sounds good. And once the nodes are running well, you can start validators for them, and participate in the consensus of the network :)

**roninkaizen** 18:05
so first i start geth, then the beacon node, and then as i good connected fine,
i start my valdiator?

**roninkaizen** 18:06
and how to start the validator itself,
simply starting it with the command ./lighthouse vn --testnet-dir ~/.lighthouse/schlesi ?

**protolambda** 18:07
Yes, the validator client runs as separate process. And it looks in the testnet dir for any validator keys to run with

**protolambda** 18:08
To get a validator key, you need to go through the account creation and deposit process.

**protolambda** 18:09
That's explained in that markdown doc I linked. If you need more information, lighthouse has a nice documentation site

**protolambda** 18:09
https://lighthouse-book.sigmaprime.io/

**roninkaizen** 18:16
hmm, i have read about it, not exactly but
https://dev.to/q9/how-to-run-your-own-beacon-chain-e70
is the lcli command provided there the correct one
or better asked, is it those you used for your nodes, 
wheras i can see also lighthouse nodes being operated by you 😉

**protolambda** 18:19
I've been kind of lazy with schlesi. I run a lot of Topaz validators, and previously some for lighthouse, but currently just more involved in interop testing between beacon nodes, than running validators.

**protolambda** 18:20
That said, the account command listed in the goerli schlesi lighthouse markdown doc should work, and then you're good to go

**roninkaizen** 18:20
nice to read

**roninkaizen** 18:41
./lcli eth1-genesis --testnet-dir ~/.lighthouse/schlesi --eth1-endpoint http://127.0.0.1:8545 
is the command i typed in next to see

**roninkaizen** 18:44
btw.
as i see also nethermind in here,
i notice i common interest into the topic of eth-2-testnets


### 2020-05-11

**adiasg** 09:55
Why are some DepositMessages in blocks failing the BLS verification step from process_deposit()?

Example from block at slot 7776:

DepositMessage SSZ:
8e62ced1f9723cebf4135f47a7bf268ebde98ba87ba14337f10e47317292eb90709dfbc769f3fb9be49ba719969f37550070c635ecab899b4c868eef3a6f34ba15429b543f02dd9c925dc128509008490020bcbe00000000

signing_root:
0x05392a477c6edbf97f5a13d93b30daa6a8fde9e9ecf59f40bd29ea0dc0e15c08

**protolambda** 09:57
Are you mixing in fork version/domain wrong? Deposits are a special case because they will need to pass BLS verification regardless of fork

**protolambda** 09:57
Also, `.hex()` is helpful for pretty debug outputs

**adiasg** 09:58
I'm executing the unchanged pyspec, so should be using the correct fork version & domain info

**protolambda** 09:59
Schlesi may have a different genesis fork version? Not sure there.

**paulhauner** 10:00
It’s permitted that deposits fail BLS verification. The smart contract doesn’t verify sigs so the sigs are basically random internet data.

**adiasg** 10:01
Right! This is definitely NOT a client bug

**protolambda** 10:01
True, some user may have messed up

**paulhauner** 10:01
Yeah I’ve seen people writing their own tools and getting it wrong

**protolambda** 10:02
Expensive mistake, good that it's test eth

**adiasg** 10:05
Why would anyone use an untested tool, even if it's just test ETH? 🧐

**paulhauner** 10:05
Goerli is a testnet

**paulhauner** 10:06
Also if you run an older version of the spec you’ll get invalid sigs

**protolambda** 10:07
Never underestimate recklessness of testnet users

**benjaminion** 10:08
Haha, guilty 😂 We messed up the genesis fork version and a few of our deposits are duff. Now fixed and fingers crossed for becoming active soon...  Yay for testnets!!!

**protolambda** 10:10
Mystery solved

**adiasg** 10:10
Ah ok! That's better than having some outside shady dev writing bogus deposit tools to scam people 😁

**benjaminion** 10:11
They're not all ours 🙂 Only a couple over the weekend.

**protolambda** 10:13
More and more tempted to expand my deposit tracking code. Both for <@340345049063882753> and <@573787335796326400> . Good to have some insight in who is making deposits, if they are invalid, and how long activation takes

**ajsutton** 10:27
I don’t care how well tested the real deposit tool is - I don’t think I could survive this much suspense with real eth. 🙂

**arnetheduck** 11:19
Nimbus failed schlesi sync on this - https://github.com/status-im/nim-beacon-chain/issues/989 - turns out we were a little too strict on deposits

**ajsutton** 11:32
Glad I could cause trouble for someone other than myself. 🙂


### 2020-05-12

**arnetheduck** 08:58
glad you caused the trouble now 😉 keep it coming

**arnetheduck** 08:59
speaking of hex - since we're all used to it and printing it everywhere, maybe that's what should be in the yaml after all

**ajsutton** 09:06
Interestingly beaconcha.in says I've lost nearly 32 ETH - I wonder if it thinks I started with 64ETH because this validator had to make two deposits (one of which was invalid): https://schlesi.beaconcha.in/validator/846af35f93ee70c5a9136a1bcbebcf52afaf931028562466f09f1689632fbbf60f809fd791d0c5dc44b45f1474988683

**ajsutton** 09:06
I mean, it's technically accurate since I did burn 32 ETH but seems somewhat misleading. 🙂

**protolambda** 13:08
If anyone is interested, these are the bad deposit signatures on  schlesi: https://gist.github.com/protolambda/c146b66fb79a836d027ac8f93403ef5f
Just 82. On Topaz, there's almost 2k of them. Testnets are for experimentation though, kind of expected, but wouldn't be opposed to more safety measures for deposits.

**benjaminion** 13:25
68 through 170 are bad! Looks like someone did a GregTheGreek.

**benjaminion** 13:25
Oh, there are a few gaps, but still...

**jgm** 13:44
Not desparately surprising, given the moving nature of BLS.  Once we pick one and stick to it things should be a lot easier (plus if the next eth1 hardfork goes in we could do on-chain verification)


### 2020-05-13

**donschoe** 09:11
that on-eth1-chain verification would be nice

**donschoe** 09:11
doesn't an invalid deposit mean users actually loose money?

**nishant0** 09:11
yeap all the 32 eth

**donschoe** 09:22
> If anyone is interested, these are the bad deposit signatures on  schlesi: https://gist.github.com/protolambda/c146b66fb79a836d027ac8f93403ef5f
> Just 82. On Topaz, there's almost 2k of them. Testnets are for experimentation though, kind of expected, but wouldn't be opposed to more safety measures for deposits.
<@!203220829473996800> I believe the deposits 68 through 128 are mine. shall I checked what software I used?

**protolambda** 09:26
<@557201004060213248> if you believe it was not simply a fork version configuration error or something else, yes that would help.

**protolambda** 09:27
Also, I'm working on an eth1 data and deposit tracker, to see these things live as they happen, so we can respond to them earlier

**nishant0** 09:34
Tried syncing a fresh prysm node, however I am getting a lot of duplicated blocks. Sometimes my set of peers return the same block 3-4 times. Will try and dig some more to see which client its from

**protolambda** 09:36
The identify libp2p component helps to narrow it down to which libp2p language stack is being used, at which point it's pretty obvious which client type. <@476250636548308992> 
Maybe we want to disable it some time in the future, something to discuss later

**nishant0** 09:38
nice, thanks for the tip, will try it out with this

**nishant0** 13:27
<@!498009160982724610> I am getting duplicated blocks in some responses from lighthouse
[attachment: message.txt]

**nishant0** 13:30
not really a big issue, just something that came up when syncing in schlesi

**djrtwo** 13:31
> Maybe we want to disable it some time in the future, something to discuss later
yeah, I think we'll want to do that.

**agemanning** 13:59
<@476250636548308992> thanks, I'll look into it tomorrow

**torfbolt** 19:58
Who would be the right person to ask for some GöETH? The prylabs faucet doesn't seem to like me 🙂

**kiwi.eth** 20:18
I gotchu <@!645357884300853258>

**kiwi.eth** 20:19
sorry lol got busy and lost your DM

**roninkaizen** 20:26
<@!645357884300853258> 
i could provide 100, dm the adress

**torfbolt** 21:09
<@626146507485085737> Thanks, I'm already set 🙂


### 2020-05-14

**butta** 08:08
> Interestingly beaconcha.in says I've lost nearly 32 ETH - I wonder if it thinks I started with 64ETH because this validator had to make two deposits (one of which was invalid): https://schlesi.beaconcha.in/validator/846af35f93ee70c5a9136a1bcbebcf52afaf931028562466f09f1689632fbbf60f809fd791d0c5dc44b45f1474988683
<@!340345049063882753>  just saw this ..."income" is not working properly atm, please ignore 😦

**0x0078e** 08:57
noobie q:  before starting beacon node and validator node, I believe I need to start geth client base.  My q is:  do i start my geth pointed to goerli or to mainnet eth chain/instance?  thx!

**benjaminion** 09:07
For Schlesi, be sure to use Goerli as your Eth1 network!

**0x0078e** 09:15
gotcha, thx

**alex.g.t** 10:41
could anyone spare 10-50k göETH? wanna try and start some more validators on schlesi

**protolambda** 11:05
Fair warning: the validator count is currently rather low, and so there will be a low churn rate, deposits are slow, and you'll be the majority validator of a devnet.

**alex.g.t** 11:26
😛 you mean i can break it all by myself?

**alex.g.t** 11:26
i am good at that

**alex.g.t** 11:27
ok, i ll work my way to 50 validators or thereabouts, not in any rush, but need to experiment a bit, and low validator schlesi seems appropriate

**donschoe** 11:30
post your address

**donschoe** 11:31
more validators are certainly welcome but try not to run more than ~30% maybe to keep it balanced, what do you think?

**protolambda** 12:03
IMHO we should plan towards a restart with larger validator count from the start

**protolambda** 12:03
The devnet right now is great though, I'm syncing 4 different clients 🙂

**protolambda** 12:03
5, if you count occasional lodestar experiments

**protolambda** 12:04
They are catching up, sync is looking better every day 🎉

**protolambda** 13:04
[attachment: unknown.png]

**protolambda** 13:04
Synced Nimbus almost to the head of the schlesi chain!

**protolambda** 13:05
And made experimental Eth2stats support (after adding some API endpoints to the already experimental nimbus API)

**donschoe** 13:17
I didn't have success yet

**donschoe** 13:17
What magic did you use? 🙂

**protolambda** 13:20
I went through so many hoops and weird issues to get here, it's not even funny. But everything has been merged upstream into nimbus devel and eth2stats client, so you should be able to pull this off

**protolambda** 13:21
One issue I had though is the low peer count. It seemed to like two of my schlesi nodes better, so I changed the bootnodes

**protolambda** 13:21
And there are strange ways you can induce crashes through API calls and the weird UDP spam from earlier, but it seems good now.

**protolambda** 13:24
```
  --data-dir="/data"
  --web3-url=wss:// some address here
  --bootstrap-file="/data/custom_bootnodes.txt"
  --udp-port=9000
  --tcp-port=9000
  --listen-address=0.0.0.0
  --nat="extip:{{public_ip_address}}"
  --log-level="DEBUG"
  --deposit-contract=0xA15554BF93a052669B511ae29EA21f3581677ac5
  --state-snapshot="/root/genesis.ssz"
  --rpc --rpc-port=4000 --rpc-address=127.0.0.1
```
Is what I use to run nimbus currently. And in a docker image I built, adapted from the thing in the repo, but on my own branch with api fixes (before it was merged) and pulling in build data to not redo the complete build.

**zahary.** 13:28
<@!203220829473996800>, is the `nat` parameter above being replaced by a template engine of some sort? If you are behind a router, the `extip:...` option should indicate the IP address of the router

**protolambda** 13:28
It's a template yes

**protolambda** 13:28
I use ansible

**zahary.** 13:28
ok, I see

**protolambda** 13:29
I've extensive configuration setup for auto-assign validators, docker deployments, automated provisioning etc. all managed through ansible. I may publish some of it, but with all the experimentation it's hard to keep it consistent at times, so it may need some polishing.

**protolambda** 13:30
Shared for 4 different clients, and soon with Lodestar as well 🙂

**protolambda** 13:31
The nat feature and auto-discover stuff of nimbus is cool, but I'm setting the ip manually since I've had problems in the past. Docker containers break things, with Prysm it didn't work.

**zahary.** 13:32
Is your Dockerfile much different from ours?

**protolambda** 13:33
Not too different. I just `ADD` in my local nimbus install, instead of cloning it. And then add some schlesi data such as genesis file for convenience, and tag it my way to push it up to dockerhub and deploy where I like

**protolambda** 13:35
One problem is that I've set up automated validator assignments for that key standard mentioned earlier here. But only enabled it for Prysm. The other clients all have their own format one way or another, and I don't have tooling yet to convert validator key formats.

**protolambda** 13:36
If a client can support the key format, I'll start running validators with them 🙂

**zahary.** 13:53
I guess you are referring to this spec:
https://github.com/ethereum/EIPs/pull/2335

**protolambda** 13:55
Yep, lost the eip number for a bit, that one yes

**benjaminion** 13:55
I'm pretty sure we fully support this in Teku.

**protolambda** 13:57
Great, send me some links and I'll look into running validators on Teku. After Lodestar integration though, I want to see 5 clients on one net

**alex.g.t** 17:15
> more validators are certainly welcome but try not to run more than ~30% maybe to keep it balanced, what do you think?
<@557201004060213248>  noted, will keep an eye on validator counts to not overrun the testnet. thank you 0x70B70196696a04E5DbE49883425A0adEa8d2fa84

**donschoe** 18:15
<@!386151184869752834> sent

**alex.g.t** 18:23
> <@!386151184869752834> sent
<@!557201004060213248> you are amazing, thank you. promise not to spend it all in one place 😄

**donschoe** 18:37
I have a hard time syncing Teku 😢

**donschoe** 18:38
```
20:34:12.280 INFO  - Sync Event *** Current slot: 124971, Head slot: 116968, Connected peers: 5
20:34:24.253 INFO  - Sync Event *** Current slot: 124972, Head slot: 117000, Connected peers: 7
20:34:36.252 INFO  - Sync Event *** Current slot: 124973, Head slot: 117000, Connected peers: 7
20:34:48.254 INFO  - Sync Event *** Current slot: 124974, Head slot: 117000, Connected peers: 5
20:35:00.251 INFO  - Sync Event *** Current slot: 124975, Head slot: 117000, Connected peers: 5
20:35:12.252 INFO  - Sync Event *** Current slot: 124976, Head slot: 117000, Connected peers: 5
20:35:24.251 INFO  - Sync Event *** Current slot: 124977, Head slot: 117003, Connected peers: 7
20:35:36.386 INFO  - Sync Event *** Current slot: 124978, Head slot: 117006, Connected peers: 6
20:35:48.251 INFO  - Sync Event *** Current slot: 124979, Head slot: 117006, Connected peers: 11
20:36:00.251 INFO  - Sync Event *** Current slot: 124980, Head slot: 117012, Connected peers: 6
20:36:12.253 INFO  - Sync Event *** Current slot: 124981, Head slot: 117012, Connected peers: 6
20:36:24.250 INFO  - Sync Event *** Current slot: 124982, Head slot: 117012, Connected peers: 6
20:36:36.250 INFO  - Sync Event *** Current slot: 124983, Head slot: 117012, Connected peers: 6
20:36:48.251 INFO  - Sync Event *** Current slot: 124984, Head slot: 117012, Connected peers: 6
20:37:00.253 INFO  - Sync Event *** Current slot: 124985, Head slot: 117012, Connected peers: 6
20:37:12.250 INFO  - Sync Event *** Current slot: 124986, Head slot: 117012, Connected peers: 6
20:37:24.253 INFO  - Sync Event *** Current slot: 124987, Head slot: 117012, Connected peers: 6
```

**donschoe** 18:38
12 slots in 3 minutes

**donschoe** 18:38
Anyone else seeing this?

**protolambda** 18:43
<@!557201004060213248> Can you fetch a list of peers? Would be interesting which clients are serving you

**mbaxter5749** 19:15
<@!557201004060213248> - I think I found an issue with our thread management, might be worth pulling the latest master and seeing if that runs any better for you.

**ralexstokes** 19:41
`schlesi` is currently at `v0.11.2` of the spec, correct?

**ralexstokes** 19:43
and upgrading would correspond to a new genesis or will we allow different spec versions as long as they are mutually compatible?

**djrtwo** 19:43
anything in a semi-major version is now supposed to be backwards compatible

**djrtwo** 19:43
but moving to v0.12 will be a new net

**ralexstokes** 19:44
great thanks

**paulhauner** 20:21
> If a client can support the key format, I'll start running validators with them 🙂
<@203220829473996800>  we’ll support this by early next week.

**protolambda** 20:25
<@!361447803194441738> awesome!

**benjaminion** 20:51
I've written up my getting-Teku-onto-Schlesi journey. This is the full song-and-dance for reference - in many cases you can skip bits (if you have an Eth1 node handy, have your own deposit tools, or are happy using the binaries rather than building). <@!203220829473996800> this shows how to use the encrypted keystores. `--help` shows how to do multiple at once. E&OE https://docs.google.com/document/d/1BP6B5muGjLGXVD1EOtorvlSBVzb5XR4OsYwBSTjiiDU/edit?usp=sharing

**djrtwo** 23:55
_running teku tonight_


### 2020-05-15

**paulhauner** 04:43
happy epoch 4000

**raulj** 04:44
and with great chain liveness!

**terence0083** 04:48
cheers to another 4000!

**0x0078e** 07:29
noobie:  I installed schelsi prysm 0.12 on Linux as per instructions at  https://github.com/goerli/schlesi/tree/master/prysm    When I attempt to start beacon chain, I get the following peer issue.  Help?  Advice?         [2020-05-15 17:25:08]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0
[2020-05-15 17:25:13]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0
[2020-05-15 17:25:15]  INFO powchain: Connected to eth1 proof-of-work chain endpoint=wss://goerli.prylabs.net/websocket
[2020-05-15 17:25:18]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0
[2020-05-15 17:25:23]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0
[2020-05-15 17:25:25] ERROR powchain: Unable to retrieve data from deposit contract could not retrieve deposit root: Post "https://goerli.prylabs.net": dial tcp: lookup goerli.prylabs.net: no such host
[2020-05-15 17:25:28]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0
[2020-05-15 17:25:33]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0
[2020-05-15 17:25:38]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0
[2020-05-15 17:25:43]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0
[2020-05-15 17:25:48]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0
[2020-05-15 17:25:53]  INFO initial-sync: Waiting for enough suitable peers before syncing required=1 suitable=0

**ralexstokes** 07:50
<@!703050754717515826> can you just try `curl -v https://goerli.prylabs.net/`?

**ralexstokes** 07:50
as a sanity check to make sure you can connect from that host?

**ralexstokes** 07:51
you should get an empty http 200 back

**0x0078e** 07:52
I'm embarrassed:  you may have hit it straight up:       
$: curl -v https://goerli.prylabs.net/
* Could not resolve host: goerli.prylabs.net
* Closing connection 0
curl: (6) Could not resolve host: goerli.prylabs.net

**djrtwo** 12:28
<@573787335796326400> thanks for the instructions! Got teku running with no problems

**donschoe** 13:32
I'm going to convert some of your docs to markdown if you don't mind <@!573787335796326400>

**donschoe** 14:02
That's a weird thing, I cannot confirm the teku deposits

**donschoe** 14:02
```
You are about to submit 64 transactions of 32.000000000 Eth. This is irreversible, please make sure you understand the consequences. Are you sure you want to continue? [y/n]^M^M^M^M^M^M^M^M^M^M^M^M^C
```

Pressing `[ENTER]` sends `^M` instead of return

**donschoe** 14:03
I mean `^M` is the carriage return, but why does Teku not accept it as one?

**donschoe** 14:04
`Are you sure you want to continue? [y/n]yes^My^Myyy^M^M^M^C`

**donschoe** 14:06
Nevemind, that was an issue with `zsh`

**benjaminion** 14:10
> I'm going to convert some of your docs to markdown if you don't mind <@!573787335796326400>
<@557201004060213248> Sure, but note that they're also being worked on to go up on our official Teku docs pages in the next day or two, so don't feel you need to. My notes are highly unofficial, lol 😂

**donschoe** 14:17
ok

**donschoe** 14:52
added 64 teku validators to rebalance the network a bit 🙂

**djrtwo** 23:15
might be a bug in eth1data on one of the clients

https://schlesi.beaconcha.in/block/133567
https://schlesi.beaconcha.in/block/133568

back to back blocks with same deposit count vote but different block hash
and the block hash from 133567 doesn't exist in goerli

**djrtwo** 23:16
same deposit root too

**djrtwo** 23:16
seems that prysm might have a bug here

**djrtwo** 23:16
cc: <@!363800010518822915>

**paulhauner** 23:16
We don't have a custom graffitti flag, so probably not us unless someone's changed the source.

**paulhauner** 23:17
proposer 42, deposit count 421.. shame we missed out on a 42 & 420 combo

**djrtwo** 23:17
yeah, the sigp graffitis point to the correct block on goerli
seems the ones with prysm graffiti I found point to a non-existent block on goerli

**djrtwo** 23:18
last validator activation was in the 200s and 16 hours ago

**djrtwo** 23:18
don't tihnk new deposits are getting in riht now

**djrtwo** 23:18
def a shame.

**paulhauner** 23:18
I created a new validator about an hour ago, will keep an eye on it

**djrtwo** 23:19
no deposits are coming in blocks. don't think new eth1data is getting in
I have two teku vals waiting to join the party

**prestonvanloon** 23:24
It’s not necessarily a bug. Prysm will generate a random vote if it’s not connected to eth1

**prestonvanloon** 23:25
I would check with the operator to see what flags they are using, if there is a good connection with eth1

**djrtwo** 23:25
they have the correct deposit count and deposit root but incorrect block

**djrtwo** 23:25
so it seems they are connected to eth1

**nishant0** 23:26
it might be a re-org in goerli

**nishant0** 23:26
actually nvm

**prestonvanloon** 23:26
Or they were connected to eth1 but no longer

**nishant0** 23:26
that wont come up if its a re-org

**djrtwo** 23:26
and are giving a consistent eth1 block root (across multiple votes/nodes) just not an existent one

**djrtwo** 23:27
but you're right, I don't have much more info than that to go off of

**prestonvanloon** 23:27
Can you give an example? The ones you linked just a moment ago point to eth1 blocks

**djrtwo** 23:28
follow the eth1 block root from this one https://schlesi.beaconcha.in/block/133567

**prestonvanloon** 23:28
Ok

**djrtwo** 23:28
here's one tagged as prysm -- https://schlesi.beaconcha.in/block/133566

**djrtwo** 23:28
with same block root

**djrtwo** 23:28
the votes between prysm and lighthouse are getting same deposit root and deposit count so something small seems off

**djrtwo** 23:29
i know <@!557201004060213248> runs some of the nodes. not sure who the other operators are

**djrtwo** 23:32
funny thing to try to debug. We can't spin up prysm validators to try to reproduce on the network because we won't get processed in!
(seems like prysm and lighthouse are near 50/50 split on the network so if yuo account for randomly missed blocks, the network is having trouble coming to consensus on new eth1data)

**prestonvanloon** 23:33
This is the first time hearing about this type of issue . Topaz works fine https://beacon.etherscan.io/slot/201457

**prestonvanloon** 23:33
Need more information to assess it

**prestonvanloon** 23:34
If there was a Goerli fork, this kind of thing might resolve itself in the next voting round

**nishant0** 23:34
did some digging this first came up here

**nishant0** 23:34
https://schlesi.beaconcha.in/block/133120

**nishant0** 23:34
before that lighthouse + prysm had the same eth1data

**djrtwo** 23:34
yeah, hard to say from here
likelihood of a goerli fork at 1000 blocks deep is almost non-existent due to the clique signing alg

**djrtwo** 23:35
teku agreeing on the 0xce block https://schlesi.beaconcha.in/block/133578

**djrtwo** 23:35
I suspect most prysm nodes are querying the prysm eth1 endpoint. could check that that is providing good data

**nishant0** 23:35
That might be the case

**nishant0** 23:38
although its hard to know, it might be an issue with our eth1 block cache

**nishant0** 23:38
if thats the case restarting prysm nodes should fix it

**nishant0** 23:39
<@!557201004060213248> can give that a try when he is up

**terence0083** 23:41
I'm back. Looking at this now. One thing that's on top of my mind, is we haven't updated proposer's eth1 voting scheme since v0.9.0 of the spec. Not sure if this issue could be attributed due to difference in terms of how proposer votes for eth1 data

**nishant0** 23:41
I dont think so

**nishant0** 23:41
that block hash doesn't exist at all

**nishant0** 23:42
even if our proposer voting scheme is slightly different, we should not be voting for a non-existent block

**terence0083** 23:43
Right. It does sound like what Preston has described. Our proposer votes for a random block if it's not correctly conencted with eth1

**prestonvanloon** 23:43
it's probably bad eth1 info from the eth1 node

**prestonvanloon** 23:44
we'll turn down our public eth1 endpoint for the official MC net

**prestonvanloon** 23:45
this isn't cache related

**prestonvanloon** 23:47
actually yeah it could be cache related

**prestonvanloon** 23:47
https://github.com/prysmaticlabs/prysm/blob/cb045dd0e360192fb9e46314b3954f3bf58f4871/beacon-chain/powchain/block_reader.go#L101

**djrtwo** 23:48
the weird part is the correctness of the other two fields

**prestonvanloon** 23:52
ok so i think Prysm has a bug where it is eagerly caching all of these eth1 blocks. When it saw this block, it immediately cached it in memory. There could he been a reorg of distance 1 and the cache might not have been updated. This cache needs to be reworked or disable for mainnet

**djrtwo** 23:52
ahhh

**djrtwo** 23:52
that's interesting

**prestonvanloon** 23:52
that is my immediate thinking anyway, i don't have supporting evidence yet

**nishant0** 23:52
if this is correct, a restart will fix this

**nishant0** 23:52
so that would unblock us for now to include new deposits

**prestonvanloon** 23:53
yep or waiting 1024 slots will fix it

**prestonvanloon** 23:53
whenever the round changes

**djrtwo** 23:53
solid theory nonetheless and something to investigate regardless

**djrtwo** 23:53
breaking for some dinner. have a nice weekend everyone!

**prestonvanloon** 23:54
yes, as Terence said, we haven't looked at this routine seriously since 0.9 or even earlier


### 2020-05-16

**djrtwo** 01:47
New period, same problem, different bad root

Seems likely it wasnt the specific reorg cache problem. Oh well. Not pressing tonight

**nishant0** 02:48
opened a PR for this 
https://github.com/prysmaticlabs/prysm/pull/5876

This should fix it for our nodes

**paulhauner** 08:19
My validator is activated 🙂

**donschoe** 09:44
> <@!557201004060213248> can give that a try when he is up
<@476250636548308992> I'm using my own eth1 endpoint

**donschoe** 09:45
goerli has a lot of depth-1 reorgs

**nishant0** 09:45
It looks like it was an issue with our eth1 block cache

**nishant0** 09:46
which seems resolved for now in schlesi

**protolambda** 11:36
It was not a caching issue so much, the cache worked. But it was getting filled way too eagerly. Keeping not a single block distance from the eth1 head <@476250636548308992>

**nishant0** 11:41
it becomes a caching issue once the block no longer exists in the canonical eth1 chain 🙂 
I think we will do away with a global eth1 block cache in the near future, there are a lot of potential 
pitfalls to it.

**torfbolt** 15:49
so what's the recommended prysm branch for schlesi at the moment? master, v0.12 or schlesi?

**terence0083** 17:08
V0.12

**roninkaizen** 19:42
does anyone knows what to do with "waiting for authorization"?

**protolambda** 20:13
You probably mean "waiting for activation"

**protolambda** 20:14
I answered it in the lighthouse discord, duplicate question 👍

**roninkaizen** 21:54
thank you, awaiting is still to see but i am synced

**roninkaizen** 21:59
which kind of delay within this certain process is assumeable?

**protolambda** 22:15
There are different stages, in the following order:
1. You deposit. Minimum 1 ETH, but need 32 ETH deposited before you can really start to participate.
2. An "Eth1Data" that references your deposit is mature enough to get voted for by proposers. This takes 1024 eth1 blocks. As a safety precaution to avoid eth1 forks.
3. Half of the proposers in a voting period vote for the same data, a root that allows the beacon chain to trust your deposit. This takes 512 to 1024 beacon chain slots. Or worse, if eth1 voters disagree during a full voting period (1024 slots).
4. A churn in deposit processing is applied, to not have crazy large blocks when there are lots of deposits. Only 16 deposits at a time are processed per block. Normally not an issue, but if you make mass-deposits, or if there are lots of people, then it may slow things down a little.
5. Your first deposit creates a validator slot (if it's valid). Once you accumulate 32 ETH worth of deposits, you become "eligible". This accumulation may happen in multiple deposits, but generally you deposit 32 ETH in one go.
6. Eligibility generally means that you get to be activated once the starting epoch of your eligibility is finalized. If many validators are eligible, they will be activated in a FIFO queue (first come, first serve). A churn-rate is applied to not activate too many at a time (consensus security measure). This generally means that queued validators are activated in groups of 4 (the minimum churn limit). Once there are `(2**16)*5=327680` or more active validators, more may be activated at a time (testnets are too small for this)
7. Once dequeued, you are activated, and can participate after 1+4 = 5 more epochs of waiting.

**protolambda** 22:16
TLDR: Yes, it takes a while, but worthwhile for security of Eth 2. 😅

**paulhauner** 22:18
There's a bit of a write up about that here, too:

https://lighthouse-book.sigmaprime.io/faq.html#why-does-it-take-so-long-for-a-validator-to-be-activated

**protolambda** 22:19
Ah, thanks. Small error in mine, it's `65,536*5`, not `65,536*4` validators for the churn limit to effectively change.


### 2020-05-17

**ajsutton** 06:34
Schlesi hasn't finalized for 50 epochs and if schlesi.beaconcha.in is correct, has probably forked.  Lighthouse blocks are being reported as orphaned after a teku block with 27 attestations (https://schlesi.beaconcha.in/block/8f288d29456e0cad006df54489ce2254c0e2fadf8b807eb6c6c3cfd985a07543).  The suspicious thing is I know there's a bug in Teku's block production where it's not including attestations from other validators in it's blocks - so usually it only has one attestation in the block.  27 attestations suggests something quite unusual has happened.

**paulhauner** 06:36
Oh interesting, my node also says ~50 epochs since finality

**paulhauner** 06:36
So Teku is rejecting Lighthouse blocks?

**nishant0** 06:36
interesting

**ajsutton** 06:36
My guess is that unusual thing (whatever it turns out to be) has found a consensus bug in either Lighthouse or Prsym causing a network split (that or there's enough Teku validators now to cause a split?).

**ajsutton** 06:37
I'm not really sure what Teku is accepting right now.  The node I'm running locally is struggling for memory but has blocks from close to head, still digging in to see what's going on.

**nishant0** 06:38
I think there are 64 teku validators now ? <@!557201004060213248>  spun up a large amount a few days ago I think

**ajsutton** 06:38
Teku is definitely rejecting blocks - would have really helped if we'd included the actual block hash in the error message though...

**nishant0** 06:38
for prysm I am getting this right now 
```
[2020-05-17 06:37:48]  INFO blockchain: Synced new block block=0x79e22324... epoch=4468 finalizedEpoch=4410 finalizedRoot=0xb0a6cdf0... slot=142989
```

**paulhauner** 06:39
I can see this in my logs:

```
17 15:43:48.575 WARN Invalid gossip beacon block             block slot: 142719, block root: 0xaa21…5c48, outcome: InvalidSignature
```

**ajsutton** 06:39
Latest valid block my Teku found was:

**ajsutton** 06:39
```teku_1           | 06:19:19.213 INFO  - Slot Event *** Slot: 142896, Block: 0x6c4b..7704, Epoch: 4465, Finalized checkpoint: 4410, Finalized root: 0xb0a6..3e26, Peers: 8```

**paulhauner** 06:40
This is the last valid for lighthouse: `143002`

**paulhauner** 06:40
it just got one for ...004

**ajsutton** 06:41
The node in AWS which isn't struggling as much with memory issues has `"head_slot": "141587",
  "head_epoch": "4424",
  "head_block_root": "0xcd86b6ca271fd09044b7543da1778dd2e09899f61058aa7eea357b9b9f5158ca",`

**paulhauner** 06:42
looks like beaconcha.in isn't following head

**paulhauner** 06:42
latest block 5hrs ago

**nishant0** 06:43
it says they are re-indexing

**paulhauner** 06:44
looks like lighthouse is importing prysm blocks

**paulhauner** 06:44
i have a block with this graffitti `prysm/v0.12 - handelaar         `

**nishant0** 06:44
there are multiple forked branches right now in the blocktree 
<@!361447803194441738> one of prysm's branches does have 143002

**nishant0** 06:45
143012 now

**paulhauner** 06:45
that's in my canonical chain too

**nishant0** 06:46
there is also a completely separate branch with 
```
142665
```
as the head

**paulhauner** 06:46
> 143012 now
<@!476250636548308992> I also have this, graffitti is `Happy Schlesi Launch Everyone\! `

**nishant0** 06:46
seems like we agree on the current head then

**paulhauner** 06:46
yeah

**nishant0** 06:47
<@!340345049063882753> do you know what is your current head right now ?

**jgm** 06:48
I'm running a teku node on schlesi and it just reported:
```
Epoch Event *** Epoch: 4470, Justified checkpoint: 4411, Finalized checkpoint: 4410, Finalized root: 0xb0a6..3e26
```

**ajsutton** 06:49
I'm seeeing 141587 as the latest block on Teku.

**paulhauner** 06:50
My (potentially wrong) guess is that Prysm and Lighthouse agree and Teku disagrees

**nishant0** 06:50
ah that is part of the forked branch

**nishant0** 06:50
might explain our finality issues

**ajsutton** 06:50
I'm not surprised Teku has disagreed, I'm just surprised we have enough validators to prevent finality.

**ajsutton** 06:51
But maybe we got popular thanks to Ben linking to his instructions from eth2.news....

**ajsutton** 06:52
But why does beaconcha.in currently report every teku block I can find as "proposed" and not "orphaned"?

**ajsutton** 06:53
ah no some are orphaned, some are proposed.

**paulhauner** 06:53
that last ~50 blocks on there have 0 attestations

**paulhauner** 06:54
take that, finality!

**paulhauner** 06:54
oh no

**paulhauner** 06:54
sorry i'm horribly wrong

**ajsutton** 06:55
ah, someone may be running the same keys on multiple validators (or beaconcha.in is just confused):
[attachment: unknown.png]

**nishant0** 06:55
oof

**paulhauner** 06:56
I saw a duplicate proposal warning on lighthouse before too

**nishant0** 06:56
that guy needs to be slashed

**ajsutton** 06:56
Do we have any slashing detection running on schlesi?  Because that may be the key to getting some finality.

**nishant0** 06:57
afaik we do not have users running a slasher in schlesi

**nishant0** 06:57
although I can start running one

**ajsutton** 06:57
validators 164 and 240 are both create duplicate blocks as well.

**ajsutton** 06:57
I think there's a lot of money to be made running a slasher at the moment.

**paulhauner** 06:58
Are the "Happy Schlesi Launch..." graffiti's <@!557201004060213248>?

**kiwi.eth** 06:58
I was gonna look into it <@476250636548308992>

**kiwi.eth** 06:58
Been thinking about getting one running lol

**nishant0** 06:58
yeah a slasher would be very useful here

**nishant0** 07:04
alright running a slasher now

**alex.g.t** 07:39
damn it... just as i sent my deposits in :))

**ajsutton** 07:48
It’s a testnet we’re supposed to test this stuff.

**ajsutton** 07:49
I think what should happen from here is that one of the forks should wind up long enough that inactivity penalties kick out enough validators who reject that fork for it to start finalising. That may happen on multiple forks (ie chain split) but at least we should get a clear picture of which clients are on which side of the split.

**nishant0** 07:49
That will actually take very long to mainfest

**nishant0** 07:49
if we are using mainnet params

**kiwi.eth** 07:50
Yeah ^ isn't that what the weak subjectively period is for?

**paulhauner** 07:50
Another option is to pump up the validator count with clients that agree

**kiwi.eth** 07:51
Ah but validators can't get accepted no?

**kiwi.eth** 07:51
Due to a lack of finality

**paulhauner** 07:51
depends, we only need 50% for eth1 blocks

**kiwi.eth** 07:51
Maybe we could swap the Teku validators somewhere else

**paulhauner** 07:52
but that's a good point

**kiwi.eth** 07:53
Even if eth1 data updates, validator set won't add new validators until finality is reached

**paulhauner** 07:53
Oh yeah right.. haven't poked around in that code for ages. Might be a bit rusty.

**kiwi.eth** 07:53
Whos got the most Teku validators? Lol

**paulhauner** 07:54
It would be cool if we could find the first block that the LH/Prysm chain agrees upon but Teku doesn't

**paulhauner** 07:55
It's not immedately clear how to do that.. but I suspect we'd need to use the Teku DB

**nishant0** 07:55
I think we can, give me a sec.

**kiwi.eth** 07:55
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/beacon-chain.md#is_eligible_for_activation

**ajsutton** 07:55
Yeah I have a teku db I can dig into more tomorrow.  I'm also thinking I'll sync a lighthouse and prysm then try syncing teku off of only them (no discovery) and see where it stops.

**paulhauner** 07:56
Oh that's a good idea too!

**paulhauner** 07:56
Perhaps not a 6pm Sunday evening job lol

**paulhauner** 07:56
We've done enough pretending that testnet problems deserve a mainnet response for this week 😛

**ajsutton** 07:57
Yeah on a Sunday evening I like running the drill where I've been hit by a bus and everyone else has to work it out. 🙂

**ajsutton** 07:57
But I have a little time now so am just starting to sync a local lighthouse.

**ajsutton** 07:57
Is master the right branch to use?

**paulhauner** 07:57
Yep

**paulhauner** 07:58
Get in now before I drop our massive refactor in an hour or so 😛

**paulhauner** 07:58
We had to re-write our concurrency stuff to suit Rust's new async/await language feature

**nishant0** 08:04
[attachment: fork.png]

**nishant0** 08:04
This is from prysm's block tree, this is where the initial fork happens

**nishant0** 08:05
prysm/lighthouse are on the bottom most branch , while teku is in the branch above

**nishant0** 08:06
seems like 
```
slot: 141185
votes: 232
weight: 7684
graffiti: 4861707079205363
```
was a problematic block, although I dont have its root

**ajsutton** 08:07
https://gist.github.com/ajsutton/35b7447bd1d7ebafa728efaf471e9150 is what I have for the block at slot 141185.

**ajsutton** 08:07
From teku

**nishant0** 08:08
what about 141218 ?

**ajsutton** 08:09
No block at that slot.

**ajsutton** 08:09
141214 was the closest we accepted.

**nishant0** 08:09
ah k , interesting

**nishant0** 08:12
hmm

**nishant0** 08:12
this is confusing

**nishant0** 08:12
https://schlesi.beaconcha.in/block/141218

**nishant0** 08:12
seems like teku proposed the block...

**ajsutton** 08:12
I have no idea how it's possible, but I have been trying to work out why my metrics suggest that the teku validator published a block and yet it's chain head hasn't progressed.

**ajsutton** 08:13
The validators in the same process, so we import the block without any extra validation..

**nishant0** 08:13
probably what complicates this is that prysm and teku are running a common set of validators

**ajsutton** 08:14
Yeah so the gossip network probably split as well since you don't rebroadcast a block for a slot you've already seen.

**nishant0** 08:14
the votes for each block are all messed up, because you have double proposals and attestations

**nishant0** 08:15
> Yeah so the gossip network probably split as well since you don't rebroadcast a block for a slot you've already seen.
wonder if its a good idea now

**nishant0** 08:15
we have two different set of committee assingments

**nishant0** 08:15
so its very likely a slot can have two different blocks now

**alex.g.t** 08:18
> I think what should happen from here is that one of the forks should wind up long enough that inactivity penalties kick out enough validators who reject that fork for it to start finalising. That may happen on multiple forks (ie chain split) but at least we should get a clear picture of which clients are on which side of the split.
<@340345049063882753>  would love to see that in action

**ajsutton** 08:18
I'm not sure we're going to be that patient.  I hadn't thought about how long it can take.

**benjaminion** 08:20
It's about 20 days for a 50/50 split iirc. For the inactivity leak to start kicking off validators.

**benjaminion** 08:23
30 days on current params, by my calcs. Split proportion is irrelevant of course.

**ajsutton** 08:23
My lighthouse sync has stopped making progress

**ajsutton** 08:23
```
May 17 18:18:18.032 INFO Syncing                                 est_time: 1 hrs 26 mins, speed: 9.33 slots/sec, distance: 48068 slots (7 days 16 hrs), peers: 16, service: slot_notifier
May 17 18:18:30.036 INFO Syncing                                 est_time: --, speed: 0.00 slots/sec, distance: 48069 slots (7 days 16 hrs), peers: 16, service: slot_notifier
```

**ajsutton** 08:24
It's been repeating that last line since.

**paulhauner** 08:24
haha yeah schlesi is a wild place at the moment

**paulhauner** 08:24
generally it resumes

**paulhauner** 08:24
you can try restarting it

**paulhauner** 08:24
or you can try the `stable-futures` branch which has all the latest patches

**ajsutton** 08:24
I'm happy to just restart.

**ajsutton** 08:25
Yep it's off again.

**jc6763** 08:25
Hmm please keep and start a new testnet instead so we can see inactivity leak actually tested?

**jc6763** 08:26
My lighthouse is still ok. Slot 143531

**ajsutton** 08:26
We will get to running those tests, but in a more deliberate way.  Fixing the chain split is top priority and bringing fixed nodes onto schlesi and seeing them rejoin is the best test of that.

**jc6763** 08:28
> ```
> May 17 18:18:18.032 INFO Syncing                                 est_time: 1 hrs 26 mins, speed: 9.33 slots/sec, distance: 48068 slots (7 days 16 hrs), peers: 16, service: slot_notifier
> May 17 18:18:30.036 INFO Syncing                                 est_time: --, speed: 0.00 slots/sec, distance: 48069 slots (7 days 16 hrs), peers: 16, service: slot_notifier
> ```
<@340345049063882753>  anyone else seeing this? My lighthouse still seems ok

**ajsutton** 08:29
<@527027407228502037> this is for a new peer doing its initial sync.  It's going again so not a big deal (especially since it sounds like there's more fixes already on another branch)

**jc6763** 08:41
> <@527027407228502037> this is for a new peer doing its initial sync.  It's going again so not a big deal (especially since it sounds like there's more fixes already on another branch)
<@340345049063882753>  thank you got it. Since i missed that, it’s why i thought by “restart” you meant restarting the whole testnet

**ajsutton** 08:42
Restarting the whole testnet definitely solves a bunch of sync problems but is maybe a bit excessive. 🙂

**donschoe** 09:17
do we know why?

**donschoe** 09:22
> My guess is that unusual thing (whatever it turns out to be) has found a consensus bug in either Lighthouse or Prsym causing a network split (that or there's enough Teku validators now to cause a split?).
<@!340345049063882753> my 64 teku validators activated tonight

**donschoe** 09:22
> Are the "Happy Schlesi Launch..." graffiti's <@!557201004060213248>?
<@!361447803194441738> yes

**nishant0** 09:23
I think a few of them share the same keys as the prysm validators

**donschoe** 09:28
> ah, someone may be running the same keys on multiple validators (or beaconcha.in is just confused):
<@!340345049063882753> this must be an issue with the beacon chain explorer. validator 42 is mine and there is no way I'm sharing keys between teku and prysm, these nodes don't even run on the same machine.

**alex.g.t** 09:33
i had 5 teku validators jn the queue as well, but they did not reach activation

**donschoe** 09:33
even with the 64 teku validators, we should still have more than 70% on the other chain, I'm surprised we lost finality

**donschoe** 09:34
I can swap over my teku validators to lighthouse to restore finality.

**donschoe** 09:34
there is not much missing to get finality back

**donschoe** 09:34
how many votes do we see on the latest blocks?

**donschoe** 09:34
let me check if all my validators are in good shape

**donschoe** 09:36
my prysm logs are a blood bath
[attachment: Screenshot_at_2020-05-17_11-36-08.png]

**donschoe** 09:36
do we know what causes that? It's really noisy

**nishant0** 09:37
those are mostly cosmetic, I will get them fixed in a new PR

**donschoe** 09:47
I will move the validators tomorrow if you don't mind 🙂

**donschoe** 09:48
let's enjoy the sunday

**nishant0** 09:48
no worries, enjoy your sunday 🙂

**protolambda** 10:31
Could the many attestations and failed signature check be related to the empty-aggregation bits chain split possibility I described a while back?

**protolambda** 10:33
Also, 100% now that I'll rush to get that eth2 data vote tracking + deposit tracking website online. Seems important to see what is happening here

**protolambda** 10:35
Also, if I can get my hands on the duplicate block headers, I could get some slashings on schlesi gossip

**protolambda** 10:45
Also, you can hover your mouse on eth2stats on the head slot, to see what the head block root is. And all the teku nodes are basically on their own branch. Including mine.

**ajsutton** 11:05
Sounds like the block explorer was just confused and there aren’t likely to be slashable blocks around. Will be very interesting to eventually hear from their side what happened - especially as it appeared to pick the teku branch as canonical and I’m pretty sure they’re not running teku.

**protolambda** 11:26
Found 15 double proposals in the explorer. Will figure out some way to extract the header data, then verify signatures, and slash if they are valid

**nishant0** 11:27
I dont think they are accurate

**nishant0** 11:27
It basically showed the same proposer proposing for the same slot with 2 different validator clients

**nishant0** 11:28
it might be indexing the blocks incorrectly

**nishant0** 11:29
`We are currently re-indexing our database. Displayed data might be inaccurate and outdated.`

**protolambda** 11:29
will verify one manually as sanity check

**nishant0** 11:29
sounds good thanks 👍 , I tried running the slasher but it found no double proposals

**nishant0** 11:30
only instances of double votes

**protolambda** 11:30
Hmm, explorer doesn't show body-roots. Will try fetch it from my schlesi nodes

**protolambda** 11:37
Ok, fetched the latest duplicate block (according to explorer) from one of my lighthouse nodes, and it actually has two different proposers. Can confirm that the explorer data is wrong.

**protolambda** 11:55
Interestingly, the `141185` slot is just after an epoch transition.

**paulhauner** 11:55
$10 on balances 😛

**protolambda** 11:56
And I've debug logging on my teku node, and yet it didn't log anything special, it just continued on like nothing happened there

**protolambda** 11:58
Here is the log surrounding that block: https://gist.github.com/protolambda/c12f14c14119e96a96d8df6c2e3ecaa8

**nishant0** 11:58
maybe we can give tcli the prestate + block at 141185

**nishant0** 11:58
it should give some sort of error from it

**nishant0** 11:59
oh just saw the logs

**nishant0** 11:59
so it was valid ?

**nishant0** 11:59
hmm

**protolambda** 11:59
It didn't log any errors, it just kept on going

**protolambda** 11:59
yes, will extract some states and blocks

**protolambda** 11:59
I'll check my lighthouse and prysm logs now

**nishant0** 12:00
sounds good , interested to know the root cause of this.

**nishant0** 12:01
seems like that block was valid to teku nodes from the logs, wonder why 
it ended up forking

**protolambda** 12:02
Also have my lighthouse node in debug verbosity. And when I search the log I see some node is requesting blocks-by-range sync from specifically 141184

**paulhauner** 12:08
I just started getting some invalid SSZ on my Schlesi node:

```
May 17 22:03:42.434 WARN RPC Error                               Error: SSZDecodeError(OffsetOutOfBounds(1970365778)), request_id: 18446744073709551615, Peer: PeerId("QmatuVHteVNhjQxAyKukhLpVCWFgALenyLN2CsjYSAgcNK"), service: router
```

**paulhauner** 12:10
Came from Nimbus it seems

**paulhauner** 12:11
<@!498009160982724610>'s `lighthouse/connected_peers` endpoint is handy:

```
{
        "peer_id": "QmaS97bSZmR63eYADD283q9DKGnJqWFCQ7hcZijfv8bv9G",
        "peer_info": {
            "_status": "Healthy",
            "reputation": 35,
            "client": {
                "kind": "Lighthouse",
                "version": "v0.2.0-unstable",
                "os_version": "x86_64-linux",
                "protocol_version": "lighthouse/libp2p",
                "agent_string": "Lighthouse/v0.2.0-unstable/x86_64-linux"
            },
            "connection_status": {
                "Connected": {
                    "in": 0,
                    "out": 1
                }
            },
            "listening_addresses": [
                "/ip4/54.164.192.55/tcp/13000",
                "/ip4/127.0.0.1/tcp/13000",
                "/ip4/10.3.3.115/tcp/13000"
            ],
            "sync_status": {
                "Synced": {
                    "info": {
                        "status_head_slot": 144625,
                        "status_head_root": "0x19c00e4fa5f4d754c189309ad7f8147827b177d8f985dac639f384890bd3aa7b",
                        "status_finalized_epoch": 4410,
                        "status_finalized_root": "0xb0a6cdf0af8cdbd28defefebfdf9a005476254e6025775186f4397e113003e26"
                    }
                }
            },
            "meta_data": {
                "seq_number": 1,
                "attnets": "0x0000000000000000"
            }
        }
    }
```

**protolambda** 12:14
<@!361447803194441738> Thanks, will check my nimbus logs

**protolambda** 12:17
From lighthouse:
```
May 17 00:37:00.677 DEBG Successfully processed gossip block     root: 0x95f578cd1a3a5bfdeb8aa43322c7ca7ea87f1aa1a43b384c7a2e2a96165679e5, slot: 141185, graffiti: Happy Schlesi Launch Everyone\!
```
So at least lighthouse could see that "Happy schlesi" (`4861707079207363686c657369`) branch that completely forked off in the screenshot of Nishant.

**protolambda** 12:18
Right after it was even the head of the lighthouse node.

**protolambda** 12:22
```
May 17 00:37:12.469 DEBG Successfully processed gossip block     root: 0xde8e865a1bb4257cb45664d5ffd0bbb82753cecf7ff416b4c1fa697d9af4efaf, slot: 141186, graffiti: prysm/v0.12 - handelaar
May 17 00:37:12.481 DEBG Head beacon block                       slot: 141186, root: 0xde8e…efaf, finalized_epoch: 4410, finalized_root: 0xb0a6…3e26, justified_epoch: 4411, justified_root: 0xc8f9…51ce, service: beacon
```

**protolambda** 12:23
```
May 17 00:43:46.002 DEBG Successfully processed gossip block     root: 0x1039b2996ce46f882ef3bbcf564399215a4ffede9d43458b2e9062ab4d5c7b60, slot: 141217, graffiti: teku/v0.11.2-dev-fb7cc253
May 17 00:43:46.319 DEBG Successfully processed gossip block     root: 0x458f7ed1425108b450d6eb9a16a6fceecda13eda17e992853552e3020b0c71fa, slot: 141218, graffiti: teku/v0.11.2-dev-fb7cc253
```

**protolambda** 12:28
And right after that, it doesn't change its head to the smaller chain, and stays on 141214:
```
May 17 00:43:48.557 DEBG Sending Status Request                  head_slot: 141214, head_root: 0x1b31…4a1d, finalized_epoch: Epoch(4410), finalized_root: 0xb0a6cdf0af8cdbd28defefebfdf9a005476254e6025775186f4397e113003e26, fork_digest: [153, 37, 239, 214], peer: PeerId("16Uiu2HAmSUvW1q4yH4QzZGpWHrLvpCzPdufSFex5odbhNj6zDEjQ"), service: network
```

**protolambda** 12:31
Meanwhile, my teku logs show 141218 as empty slot

**protolambda** 12:36
Prysm:
```
time="2020-05-17 00:43:45" level=info msg="Synced new block" block=0x458f7ed1... epoch=4413 finalizedEpoch=4410 finalizedRoot=0xb0a6cdf0... prefix=blockchain slot=141218
time="2020-05-17 00:43:45" level=info msg="Finished applying state transition" attestations=0 attesterSlashings=0 deposits=0 prefix=blockchain proposerSlashings=0 voluntaryExits=0
```

**nishant0** 12:37
wierdest part is that block was produced by a teku validator

**protolambda** 12:37
```
time="2020-05-17 00:44:32" level=error msg="Failed to handle p2p pubsub" error="attestation is not aggregated" prefix=sync topic="/eth2/9925efd6/beacon_aggregate_and_proof/ssz_snappy"
time="2020-05-17 00:44:36" level=debug msg="Executing state transition on block" prefix=blockchain root=0x5dadfd03... slot=141223
```

**protolambda** 12:37
That is prysm

**protolambda** 12:39
Also, I'm getting sick of the long `"Fork ENR mismatches between peer and local node"` (lots of unformatted data afterwards) debug lines. We should fix the topaz <> schlesi collision in discovery

**protolambda** 12:41
And another one:
```
time="2020-05-17 00:42:56" level=error msg="Failed to handle p2p pubsub" error="attestation is not aggregated" prefix=sync topic="/eth2/9925efd6/beacon_aggregate_and_proof/ssz_snappy"
```

**paulhauner** 12:42
What does it mean if an attestation is not aggregated?

**nishant0** 12:43
you can ignore that error for now

**nishant0** 12:43
https://github.com/prysmaticlabs/prysm/issues/5649

**protolambda** 12:43
And eventually Prysm ends up with:
```
time="2020-05-17 07:22:38" level=error msg="Failed to handle p2p pubsub" error="could not process block: could not execute state transition: could not process block in slot 143213: could not process block header: proposer index: 316 is different than calculated: 289" prefix=sync topic="/eth2/9925efd6/beacon_block/ssz_snappy"
```
Just being completely out of sync with whatever the block is from

**protolambda** 12:45
Grepped 2850 of those "failed to handle p2p pubsub" messages, in the last 70000 debug log lines.

**protolambda** 12:46
First prysm failing state transition:
```
time="2020-05-17 00:51:25" level=error msg="Failed to handle p2p pubsub" error="could not process block: could not execute state transition: could not process block in slot 141257: could not process block header: proposer index: 317 is different than calculated: 150" prefix=sync topic="/eth2/9925efd6/beacon_block/ssz_snappy"
```

**paulhauner** 12:47
oh no, shuffling! i just lost $10

**protolambda** 12:47
This proposer difference actually matches the double proposer error in the explorer

**protolambda** 12:48
https://schlesi.beaconcha.in/block/69e7939e68fb95bc95387badcdabe37c52a6522f5d648e089379ed5293c666d8
https://schlesi.beaconcha.in/block/01fccd4e1c6a8abcfc27d12256ea275758291f817bf81df38e91e66bb7dabe65

**protolambda** 12:49
Both marked as 150, while one of them should be 317

**nishant0** 12:49
137 ?

**protolambda** 12:49
whoops, 317

**nishant0** 12:49
ah k

**protolambda** 12:52
317: https://gist.github.com/protolambda/f318745349e852022a93869292b39f72

**protolambda** 12:52
retrieved from lighthouse

**protolambda** 12:54
150: https://gist.github.com/protolambda/bdbc43705771fe943c7394c0dfc194b1
also retrieved from lighthouse

**nishant0** 12:55
2 blocks at the same slot from different side of the fork

**nishant0** 12:55
did lighthouse process both these blocks fine ?

**protolambda** 12:55
exactly, but a deep fork. And lighthouse processed them fine

**protolambda** 12:56
So prysm likely has a proposer index computation or caching bug

**nishant0** 12:57
seems like it...

**protolambda** 12:57
However, that doens't have to be the cause of the fork which induced this. Still investigating

**nishant0** 12:57
yeah but nevertheless a good find 🙂

**protolambda** 12:59
> oh no, shuffling! i just lost $10
Not quite yet, the fork could be caused by something else. This is "just" a bug afterwards that makes the fork worse.

**protolambda** 13:19
> May 17 22:03:42.434 WARN RPC Error                               Error: SSZDecodeError(OffsetOutOfBounds(1970365778)), request_id: 18446744073709551615, Peer: PeerId("QmatuVHteVNhjQxAyKukhLpVCWFgALenyLN2CsjYSAgcNK"), service: router
<@!361447803194441738> That is not my nimbus node. My nimbus node is `16Uiu2HAmTJRxgKBMLKNdXJjGh4b2ZwTcNpXbyQMh8hdZGti2nuoL`

**protolambda** 13:20
Maybe it's from Lodestar? They have been syncing the chain, to epoch 3k or so I heard

**paulhauner** 13:20
Lighthouse identifies the peer as Nimbus

**paulhauner** 13:20
But perhaps it's wrong?

**protolambda** 13:21
That is the peerID I got from cat'ing the beacon address enr in the nimbus storage

**protolambda** 13:21
I'll try look for the id in the logs

**protolambda** 13:22
`docker logs beacon --tail 100000 2>&1 | grep QmatuVHteVNhjQxAyKukhLpVCWFgALenyLN2CsjYSAgcNK` doesn't show up anything in my nimbus node

**protolambda** 13:24
Nor do lighthouse, teku or prysm node I'm debugging with show that peer ID in the logs

**protolambda** 13:26
What is your peer ID? I can search for that. <@!361447803194441738>

**protolambda** 13:27
```
DBG 2020-05-17 13:26:41+00:00 Error processing request                   topics="networking" tid=1 file=eth2_network.nim:331 errMsg="Request full data not sent in time" peer=16Uiu2HAkuzooRZN7zXzbWZzayZ4sz6oDGror5t36dxCkNpipfNxw responseCode=InvalidRequest
```
I'm seeing this in the nimbus logs now, you are not alone <@!361447803194441738>

**protolambda** 13:35
<@!361447803194441738> That `1970365778` is `52657175` in hex. Or `Requ` in ascii 😂  It looks like someone made a bad mistake with debug data or input formatting

**protolambda** 13:36
Some "Request" is interpreted wrong. Or some client has a really messy RPC input

**protolambda** 13:49
~~Oh wow, I checked the finalized-block via API for my lighthouse, teku and prysm node. And they all match~~ Should have looked at head root

**protolambda** 13:54
Hmm, block roots for slot 145133 still match

**nishant0** 13:55
is it possible its a forkchoice bug ?

**nishant0** 13:55
if prysm + lighthouse are on one fork but teku isn't converging to it

**protolambda** 13:55
No, otherwise it wouldn't return the same block for that slot

**protolambda** 13:55
Let me post the outputs, I wonder if it just resolved

**protolambda** 13:58
https://gist.github.com/protolambda/3bde7e31d813e67f692c2ff73228a33a
Prysm, Lighthouse, Teku returning the same block for a recent-ish slot

**protolambda** 14:00
And can also confirm that the chain-head endpoints for the node now return the same roots

**protolambda** 14:03
I wonder what's up with eth2stats, there teku still seems to be on a different chain

**nishant0** 14:05
can you check what is the current head of your teku node ?

**protolambda** 14:05
Hmm, now they differ.

**nishant0** 14:06
i dont think it is on prysm/lighthouse's fork branch. It does seem to be able to process the blocks from the other side of the fork, but it can't resolve for some reason

**protolambda** 14:07
Looks like my Teku node is reporting both heads, switching between them continuously!

**protolambda** 14:07
```
$ curl localhost:4000/beacon/head
{"slot":"145233","block_root":"0x52ec509875237eba13c369c229a9bb919e717d1795fae5deb5db42d6c07cb857","state_root":"0x8dee7935c9dd3b54f4fcf80030fd83bcfdc9c3c7a17df779c42b196a7292241a"}ubuntu@ip-172-31-33-150:~$ 
$ curl localhost:4000/beacon/head
{"slot":"145235","block_root":"0x823af69714480988ab125b2db3dcea39509d8d16d58fba5a4a9c63242dcf2abb","state_root":"0xb3cf6613d49c24ae9f087ff4096b59b8d75b257560af73520ce2951686f25da0"}ubuntu@ip-172-31-33-150:~$ 
ubuntu@ip-172-31-33-150:~$ 
```

**protolambda** 14:08
```
curl localhost:4000/beacon/head
{"slot":145235,"block_root":"0x823af69714480988ab125b2db3dcea39509d8d16d58fba5a4a9c63242dcf2abb","state_root":"
```
And this is lighthouse

**nishant0** 14:08
interesting

**nishant0** 14:08
looks like a forkchoice bug then

**protolambda** 14:10
I feel like I'm going crazy, it may be a difference in Teku API endpoints:
```
$ curl localhost:4000/beacon/chainhead
{"head_slot":"145246","head_epoch":"4538","head_block_root":"0x51c71c464ac8b8fd71d431d7e73976c8f3c4093c076c0c572a854e7d3f36acea","finalized_slot":"141120","finalized_epoch":"4410","finalized_block_root":"0xb0a6cdf0af8cdbd28defefebfdf9a005476254e6025775186f4397e113003e26","justified_slot":"141152","justified_epoch":"4411","justified_block_root":"0xc8f907af703e377692020b8b8a4931c41cdec40d92636a09f8b4fa45211b51ce","previous_justified_slot":"141152","previous_justified_epoch":"4411","previous_justified_block_root":"0xc8f907af703e377692020b8b8a4931c41cdec40d92636a09f8b4fa45211b51ce"}
$ curl localhost:4000/beacon/head
{"slot":"145246","block_root":"0x8148262150697fd745c678e9395934e825b48868ab878cbf345d3e04019f899f","state_root":"0x85528db1ff7a8424bf9457f49d3c47b9957a13662eb5060e2ad082b50f763b94"}
```

**protolambda** 14:11
<@!340345049063882753> The teku API head endpoints contradict eachother

**djrtwo** 14:14
Well that is strange.

**protolambda** 14:17
So I think two things happened (if not more):
- forkchoice bug in Teku, getting something out of sync internally, while still being able to follow the correct head, just not in all teku parts?
- prysm bug in deep chain fork, failing to calculate proposers correctly

**djrtwo** 14:18
Thinking about how we can test deep reorgs with consensus tests. Might be able to induce it with alex's new fork choice tests

**ajsutton** 20:50
Looks like there was a bug in the parallel BLS verification in Teku which caused block 139813 to fail to import. We then got stuck there and so when Teku instances eventually had a turn to propose a block it created a fork.

**djrtwo** 21:14
Do you use parallel verification for the consensus tests?

**djrtwo** 21:14
If so, might be an interesting case to try to reproduce for test vectors

**ajsutton** 21:14
I'm not sure - I worry that we don't.

**handelaar2** 21:14
> afaik we do not have users running a slasher in schlesi
<@476250636548308992>  I’m running one since last week.

**ajsutton** 21:15
Funnily enough this problem is distracting me from an overhaul of how we run the reference tests...

**djrtwo** 21:21
Keep me updated. Want to make sure we capture this in the tests if needbe

**djrtwo** 21:21
Ha

**kiwi.eth** 21:25
<@219523277163331586>  in schesi? Awesome lol

**kiwi.eth** 21:25
Did you catch anything?

**ajsutton** 21:27
When I said "parallel" I should have said "batch". Sorry.

**djrtwo** 21:28
Figured

**djrtwo** 21:28
Was it a bad deposit sig?

**ajsutton** 21:28
Also interestingly, my local teku which is setup to only connect to my local lighthouse has, after a bit of encouragement and generous helpings of RAM, reached chain head.

**ajsutton** 21:28
No not a bad deposit - `NullPointerException` so something internal about the logic but I haven't chased it down yet.

**protolambda** 21:28
And does it report it correctly on both head and chainhead endpoints?

**protolambda** 21:29
Still weirded out by that difference

**ajsutton** 21:29
Yes, but it's only ever seen one fork - the one that my lighthouse thinks is canoncial.

**ajsutton** 21:30
Haven't had a chance to look into that difference yet either - other than to see that for some reason they are going through two separate code paths.

**handelaar2** 21:31
> Did you catch anything?
<@!118185622543269890>  This is from the metrics of the slasher: 

`# HELP double_proposals_detected_total The # of double propose slashable events detected
# TYPE double_proposals_detected_total counter
double_proposals_detected_total 0
# HELP double_votes_detected_total The # of double vote slashable events detected
# TYPE double_votes_detected_total counter
double_votes_detected_total 142`

**ajsutton** 21:33
<@!203220829473996800> Actually that one's easy to explain - it's a bug in the chainhead implementation:

**ajsutton** 21:33
```    this.head_block_root = latestBlockHeader.body_root;``` . Not what it should be getting....

**protolambda** 21:36
should be;
```
header = latestBlockHeader.copy()
header.state_root = htr(state)
head_block_root = htr(header)
```
Or something like that, I don't know where that latest-block-header is coming from, or if it's from the correct state. But if sourced from a state, it should have a correct state root first.

**ajsutton** 21:37
It can just get the best block root directly - it's just gotten a little mixed up and tried to do something clever.

**protolambda** 21:38
Yes, if you've the block and it's trusted, that would be better

**ajsutton** 21:50
So the interesting thing is that the error I hit is a) on a block much earlier than the fork b) definitely did not happen on at least one of the Teku nodes I'm running that wound up on the fork and c) I now have an unmodified Teku which has completely synced the chain lighthouse views as canonical (hence we consider all those blocks valid).  Which suggests this is a fork choice bug.

**terence0083** 21:56
Does teku use these tests? https://github.com/ethereum/eth2.0-spec-tests/issues/17#issuecomment-612116022

**terence0083** 21:56
Prysm and LH have similar set of fork choice tests. I adopted our proto array fork choice tests from LH when we implemented proto array. With that said, I'm very interested to integrate Alex's tests into Prysm

**ajsutton** 21:57
I don't think we've fully integrated them yet, but I believe we did get Alex to do a run of them over teku.  I'm not too familiar with that area and where it's at to be honest.

**terence0083** 21:58
No worries! I wonder what it will take to merge these fork choice tests into the official  spec tests repo


### 2020-05-18

**ajsutton** 00:59
I'm struggling to find a reason why this fork started.  Teku considers every bock on the chain lighthouse views as canonical as valid and seems to be consistently converging on it.  Now that there is a very long period of non-finalization some known limitations are causing lots of trouble (mostly that Teku requires a lot of memory and a few other smaller things).

**ajsutton** 01:01
If it was a fork choice bug, then Teku should have had both sets of blocks but be selecting the wrong one but the teku instances don't appear to have any blocks from the other fork at all.

**ajsutton** 02:43
ok, found one of my nodes that does have both sides of the fork and Sunday night was picking the wrong one.  Today though, without connecting to any other peers, it's picking the right one.  So that brings us back to a fork choice bug - just not going to be particularly easy to find it...

**ajsutton** 04:14
So I'm going back through the logs to see when things first went wrong, and the odd thing is that even at slot 141298, my Teku node is agreeing on the same block as Lighthouse (this is as the slots actually happen, it may have reorg'd later).  That's in epoch 4415 but we still have only finalized epoch 4410 - it should have finalized up to 4413 by now.  In fact even in epoch 4420 we're still agreeing.  The first suspicious thing I can see is that Teku rejects an attestation as invalid around slot 141457 by which time we've got 8 epochs that have failed to finalize.

**ajsutton** 04:16
Given Teku was following the chain correctly up until that point and lighthouse and prysm seem to agree, why didn't it finalize?

**ajsutton** 04:18
Even after that rejection, in real time Teku reported an empty slot at 141457 when it should have had a block. It caught up again though because it's in sync at 141495.

**ajsutton** 04:29
What eventually takes Teku out is that it currently has to hold all hot blocks & states in memory so runs out of memory and GC consumes most of the CPU so things fall behind with lots of empty slots.

**ajsutton** 04:31
But all of that is because the chain wasn't finalizing, and at least this teku node didn't cause the lack of finalization so I'm still very unclear what originally triggered the issue.

**ajsutton** 04:46
If anyone has Teku logs between May 17 1100->1300 I'd love to get a copy please.

**kiwi.eth** 06:18
How is Schlesi doing? Still no finality?

**agemanning** 06:47
<@!476250636548308992> - On the schlesi testnet I've noticed that we request blocks in some ranges.. then may skip to a future range, and in a block of 50 or so, prysm sends blocks back that are not in order/linear. Any ideas on this?

**nishant0** 06:48
hmm it should be sorted, afaik. are all the blocks your received unsorted, or is it only a portion of the batch ?

**ajsutton** 07:05
<@!118185622543269890> Still no finality.  I still don't know why finality stopped either (potentially just had that many validators go offline?).  Getting the Teku validators back online now will need a lot of ram (I've got one tracking head again but threw 20Gb at it - it's using 6-8 Gb of that but it definitely needs more than a 4Gb VM).

**ajsutton** 07:06
That memory usage is a known limitation - we hold all non-finalised states in memory so when finalization is delayed memory usage goes up.  Always planned to change it, now it's higher priority. 🙂

**kiwi.eth** 07:08
Ahh yeah finality delays really stress test a lot

**donschoe** 07:18
Good morning.

**donschoe** 07:18
I can move the teku validators to lighthouse to fix finality.

**donschoe** 07:19
Did you identify the consensus issue?

**alex.g.t** 07:23
<@!340345049063882753> here are all the logs that i have, they seem to include that interval but are normal logs. which log mode should i be running?
[attachment: teku-logs.txt]

**agemanning** 07:50
> hmm it should be sorted, afaik. are all the blocks your received unsorted, or is it only a portion of the batch ?
<@!476250636548308992> assume its just a portion of a batch. I can investigate if you need. We throw the batch out if its not sequential and kick the peer.

**agemanning** 07:50
Might be old nodes on the network?

**nishant0** 07:51
interesting

**nishant0** 07:51
how often do you see it ?

**nishant0** 07:52
is it for every prysm peer

**agemanning** 07:52
pretty often on schlesi... not for every peer

**agemanning** 07:52
i'm not really following which peers, some I can't identify.. but it happens occasionally, I'd expect it to happen more often if it were every prysm peer

**agemanning** 07:53
But its only prysm nodes doing it

**nishant0** 07:53
ah k interesting thanks for reporting it

**mpetrunic** 07:53
<@!498009160982724610> how do you identify peer?

**agemanning** 07:53
Currently, just using the `Identify` protocol that prysm, nimbus and teku are supporting atm

**mpetrunic** 07:55
https://github.com/libp2p/specs/tree/master/identify ?

**nishant0** 07:56
yeap that is the one

**ajsutton** 08:05
<@!557201004060213248> Yes I'd recommend moving the Teku nodes to something else for now.  If you happen to have logs for your Teku validator node that would be very useful too.

**ajsutton** 08:06
From the logs I have, Teku didn't have a consensus split but something cause finality to be delayed long enough that Teku instances started running out of memory and either dropping out or running very slowly which often caused blocks to fail to import (and would have also been similar to the clock running out of sync).

**ajsutton** 08:07
<@!386151184869752834> Thanks for the logs. Info level logs are very useful - I can check if it had the right blocks at different slots from that.

**donschoe** 08:15
ok, I can confirm the memory issue

**donschoe** 08:15
My nodes are consitently getting killed

**protolambda** 09:48
I'll try to dig up my debug logs of Teku. Restarted since, but should have them still around

**donschoe** 10:44
We had around 61-66% votes on the correct chain before the explorer popped

**donschoe** 10:44
So there is not much missing to regain finality.

**donschoe** 10:45
I'll check that all my validators are operational

**nishant0** 11:32
<@!498009160982724610> 
https://github.com/prysmaticlabs/prysm/pull/5894
We now enforce the check more strictly, so you should only be seeing sorted blocks from prysm

**agemanning** 12:02
awesome. Thanks!

**donschoe** 12:17
did everyone shut down their validators?

**donschoe** 12:17
I barely see blocks on schlesi

**paulhauner** 12:18
I'm still running two validators

**paulhauner** 12:18
But I'm seeing a lot of invalid signatures

**nishant0** 12:19
seeing a lot of invalid blocks right now

**nishant0** 12:19
with state root errors

**donschoe** 12:21
What do we want to do? Keep this around to investigate these issues or create a new testnet?

**nishant0** 12:22
Are all of teku's validators running on lighthouse ?

**donschoe** 12:38
No, but I don't see many valid blocks

**donschoe** 12:38
So moving the teku validators seems pointless

**donschoe** 12:38
It appears we've broken the network beyond the possibility of repair

**donschoe** 12:39
I'm not sure why though. The clients should be resistant to competing forks and low finality.

**donschoe** 12:41
Lighthouse seems to be doing fine, both beacon node and validator are running. Prysm might be doing fine, but my logs are red all over the place, so it's hard to follow what's going on. Teku keeps crashing due to memory issues, I might just need better hardware for that.

**paulhauner** 12:41
It seems like I'm only seeing blocks from Lighthouse

**paulhauner** 12:41
Not certain, but it looks like it.

**paulhauner** 12:41
If <@!476250636548308992> is seeing state root mismatches then we might have a consensus split between Prysm and Lighthouse

**donschoe** 12:42
ok.

**donschoe** 12:42
that explains why I'm seeing so many empty slots

**paulhauner** 12:43
I was seeing some invalid signatures, which would indicate an issue with shuffling

**handelaar2** 12:43
> It seems like I'm only seeing blocks from Lighthouse
<@!361447803194441738> 152001 was just created by my prysm node

**donschoe** 12:44
```
                        
May 18 14:40:06.002 INFO Synced                                  slot: 152000, block:    …  empty, epoch: 4750, finalized_epoch: 4410, finalized_root: 0xb0a6…3e26, peers: 20, service: slot_notifier                            
May 18 14:40:18.002 INFO Synced                                  slot: 152001, block:    …  empty, epoch: 4750, finalized_epoch: 4410, finalized_root: 0xb0a6…3e26, peers: 20, service: slot_notifier                            
May 18 14:40:30.002 INFO Synced                                  slot: 152002, block:    …  empty, epoch: 4750, finalized_epoch: 4410, finalized_root: 0xb0a6…3e26, peers: 20, service: slot_notifier  
```

**paulhauner** 12:44
> <@!361447803194441738> 152001 was just created by my prysm node
<@!219523277163331586> Can't see this in my chain

**donschoe** 12:44
lighthouse does not see a block

**donschoe** 12:44
yeah same

**paulhauner** 12:44
It's not there in the API either

**nishant0** 12:45
what is the current head in lighthouse ?

**donschoe** 12:45
slot: 152023, block: 0x90d2…6780,slot: 152023, block: 0x90d2…6780

**paulhauner** 12:45
```json
{
    "slot": 152023,
    "block_root": "0x90d2be627f5c3a76f01ad95a6b9fb959e3e2f9e674c8e9a2fbb533692f366780",
    "state_root": "0xeb89d60faca694fbc30ce2e627b3283301b9588c66afb49b5583e513ad94ffdd",
    "finalized_slot": 141120,
    "finalized_block_root": "0xb0a6cdf0af8cdbd28defefebfdf9a005476254e6025775186f4397e113003e26",
    "justified_slot": 141152,
    "justified_block_root": "0xc8f907af703e377692020b8b8a4931c41cdec40d92636a09f8b4fa45211b51ce",
    "previous_justified_slot": 141152,
    "previous_justified_block_root": "0xc8f907af703e377692020b8b8a4931c41cdec40d92636a09f8b4fa45211b51ce"
}
```

**paulhauner** 12:46
It has sigp graffiti

**handelaar2** 12:47
This is what I see
[attachment: 2020-05-18_14-46-06.png]

**nishant0** 12:48
I am not sure the invalid blocks we see are from lighthouse or teku

**nishant0** 12:48
<@!361447803194441738> doesn't lighthouse log anything if it gets a block ?

**nishant0** 12:48
it should be seeing at least prysm blocks from gossip

**paulhauner** 12:49
we do log if we get a block

**nishant0** 12:49
hmm

**paulhauner** 12:49
not who from though

**paulhauner** 12:49
i think there might be a PR to add that.. not sure

**nishant0** 12:49
that is very odd, you should be still seeing our blocks

**nishant0** 12:49
even if we are forked

**handelaar2** 12:51
> It has sigp graffiti
<@!361447803194441738> I see this for slot 152023
[attachment: 2020-05-18_14-49-20.png]

**paulhauner** 12:51
oh so is that a prysm block in lighthouse?

**handelaar2** 12:54
Not sure  where proposer 218 comes from. <@!557201004060213248> ?

**paulhauner** 12:54
That "Happy..." this is Prysm, I'm pretty sure

**paulhauner** 12:54
We don't expose the flag to change the grafitti

**nishant0** 12:55
https://schlesi.beaconcha.in/validator/218

**nishant0** 12:55
hmm teku ?

**nishant0** 12:55
i think maybe the block explorer is wrong

**nishant0** 12:55
this seems like a prysm validator

**paulhauner** 12:56
I'm about to roll into my 17th hour now, so might call it a night

**nishant0** 12:57
lets just restart

**nishant0** 12:57
i dont think much can be done now

**paulhauner** 12:57
it would be a shame to wipe it before <@!203220829473996800> can get all up in it

**nishant0** 12:58
sure, that sounds good. Although I think proto already has it all saved up

**handelaar2** 12:58
side by side
[attachment: 2020-05-18_14-49-20.png]

**paulhauner** 12:58
Did you manage to find out who was giving you the bad state root?

**paulhauner** 12:58
If you can give me a peer ID i might have them in my table

**donschoe** 12:59
can you get the block root <@!219523277163331586>

**donschoe** 12:59
that is my prysm node, but you are also using pryms, right?

**nishant0** 12:59
give me a sec, its going to be difficult in the middle of all the logs. But i can search through it

**paulhauner** 12:59
no pressure 🙂

**handelaar2** 12:59
> that is my prysm node, but you are also using pryms, right?
<@!557201004060213248> yes, I only have prysm nodes running..

**benjaminion** 12:59
Pretty sure the earliest Teku validator is no. 248

**donschoe** 13:02
I will prepare a new testnet with 3 clients at genesis but keep the old testnet bootnodes and validators running

**nishant0** 13:02
<@!361447803194441738> can you check if you have this block in your chain ? 
```
[2020-05-18 12:33:05] ERROR sync: Could not process block from slot 150496: could not process block: could not execute state transition: validate state root failed, wanted: 0xe4b796ac0ab03575da6be008eb3d0e4f857758024fd4b78e9cfbcc4ac40cb88d, received: 0xd8ec43fc96abbfd6824475fb32e47ef959bb317a3ae273a7ee8af153fa762d61
```

**nishant0** 13:02
this has been giving my node trouble

**paulhauner** 13:03
Yep we have that one

**nishant0** 13:03
ah

**paulhauner** 13:03
`0xd8ec43fc96abbfd6824475fb32e47ef959bb317a3ae273a7ee8af153fa762d61` thats our root

**nishant0** 13:03
ok so thats where the chain split for us

**nishant0** 13:03
we cant seem to process it

**nishant0** 13:09
i will look into this tomorrow, will try and compare prysm's and lighthouse post state

**donschoe** 13:11
do we know where the chains diverged?

**nishant0** 13:11
yeap at the block i posted above ^

**paulhauner** 13:30
zcli seems to agree with lighthouse

**terence0083** 13:30
The west coast folks are getting up now ☀️  We'll help with looking into that invalid state transition. Will ping you on the side <@!476250636548308992> for more info

**paulhauner** 13:30
i'll send through a zip

**terence0083** 13:31
Sweet. Thanks

**paulhauner** 13:33
actually not certain about that

**paulhauner** 13:36
from what i can tell LH, zcli and prysm disagree

**paulhauner** 13:39
[attachment: schlesi-split.tar.gz]

**nishant0** 13:40
Awesome, just finished dinner. Looking at this now

**paulhauner** 13:43
actually ignore the `zcli_post.ssz` in there

**paulhauner** 13:43
delete it and generate your own

**paulhauner** 13:43
that ones using lighthouse to do skips, so not accurate

**paulhauner** 13:43
state roots:

- lighthouse `0xd8ec43fc96abbfd6824475fb32e47ef959bb317a3ae273a7ee8af153fa762d61`
- prysm `0xe4b796ac0ab03575da6be008eb3d0e4f857758024fd4b78e9cfbcc4ac40cb88d`
- zcli `0x7e8bce7bfa8f58159f1e9de6308d921c56a883c15bc851b08adc8d8ceacb4293`

**nishant0** 13:46
ok interesting

**nishant0** 13:46
```
[2020-05-18 21:46:07] ERROR Derived state differs from provided post state: modified: .Balances[17] = 0x7e8d2cabf
```

**protolambda** 13:46
https://gist.github.com/protolambda/e038a2b85d125d53e69d71370b2cada6
Diff between zcli and lighthouse. I'll check pyspec right now

**nishant0** 13:46
the difference is in validator index 17

**nishant0** 13:46
at least for lighthouse and prysm

**nishant0** 13:47
will try zcli now

**terence0083** 13:48
validator index 17 is a LH validator

**nishant0** 13:48
ok seems like validator 17 is the offending one again, let me log the balances for all the clients out now

**protolambda** 13:50
Pyspec post root: `d2e0f469565e14d2eaa331d6d359062ce9162ffbb93d551c2428ef8489092f9b`
Will double check, but weird

**paulhauner** 13:51
lol wow

**paulhauner** 13:51
rng state

**nishant0** 13:51
damn

**terence0083** 13:52
which one is the correct one 😅

**nishant0** 13:52
```
prysm balance:       33970899647
lighthouse balance:  33970880118
```

**paulhauner** 13:52
pyspec starts with `d2`, lighthouse `d8`

**nishant0** 13:52
I just saw your message on zcli, will generate my own

**paulhauner** 13:52
close enough

**terence0083** 13:53
glad to see prysm is being generous

**protolambda** 13:53
```
 zcli diff state schlesi-split/pyspec_post.ssz schlesi-split/lh-post.ssz
BeaconState objects A and B are different:
modified: .RegistryState.BalancesState.Balances[258], from = 0x74b5856f6; to = 0x74b5c9305

```
Very small difference between pyspec and lighthouse

**nishant0** 13:53
prysm and lighthouse differ for index 17

**nishant0** 13:54
but pyspec differs in 258 🤔

**terence0083** 13:54
what about zcli?

**nishant0** 13:54
trying it now

**protolambda** 13:56
zcli has a lot of difference with lighthouse here for some reason. I think we sum balances differently somewhere, resulting in a different base reward

**nishant0** 13:56
ah interesting

**nishant0** 13:56
can you paste the zcli post state too ? <@!203220829473996800>

**nishant0** 13:57
i just realised my version is out of date

**protolambda** 13:58
`zcli version`

**protolambda** 13:58
Run that, and you can check what you are running

**protolambda** 13:58
pyspec
[attachment: pyspec_post.ssz]

**protolambda** 13:58
zcli
[attachment: proto-post.ssz]

**nishant0** 13:59
great, thanks

**paulhauner** 13:59
I’m going to head to bed, becoming useless

**paulhauner** 13:59
Will pick this up tomorrow, thanks guys

**nishant0** 14:00
As expected zcli also largely differs with prysm

**protolambda** 14:00
And pyspec?

**nishant0** 14:01
```
[2020-05-18 22:01:33] ERROR Derived state differs from provided post state: modified: .Balances[17] = 0x7e8d2cabf
modified: .Balances[258] = 0x74b5c9305
```

**nishant0** 14:01
differs in 17 and 258

**nishant0** 14:03
so  for 17 pyspec matches lighthouse, whereas for 258 both prysm and lighthouse match

**protolambda** 14:03
Interesting, looks like you match lighthouse for 258 yes. That's super weird

**nishant0** 14:03
pretty bizzare honestly

**nishant0** 14:04
4 clients have completely different state roots

**protolambda** 14:04
258 in pyspec gets: 136703 increase, 1371185 decrease

**nishant0** 14:09
[attachment: prysm_post.ssz]

**nishant0** 14:10
prysm's post state ,

**protolambda** 14:10
```
total balance used in att rewards: 10739000000000
base reward of val 258: 156238
258 is:
- penalized for source, target and head
- 624952 inactivity penalty
- 277519 finality penalty
```

**protolambda** 14:17
and gets a bunch of proposer rewards

**terence0083** 14:18
perhaps some where in the inactivity calculations?

**nishant0** 14:19
prysm
```
Increase balance from 33970585440 to 33971524599

For attestation rewards + proposal rewards

Decrease balance from  33971524599 to 33970899647

For attestation penalties
```

**protolambda** 14:22
Pyspec in more detail:
```
258 gets base penalty: 156238
258 gets base penalty: 156238
258 gets base penalty: 156238
proposer reward for 258: from attester 118, reward: 19529
proposer reward for 258: from attester 125, reward: 19529
proposer reward for 258: from attester 153, reward: 19529
proposer reward for 258: from attester 173, reward: 19529
proposer reward for 258: from attester 175, reward: 19529
proposer reward for 258: from attester 188, reward: 19529
proposer reward for 258: from attester 218, reward: 19529
258 gets inactivity penalty: 68354
258 gets finality penalty: 277519
```

**nishant0** 14:23
```
validator index 17:
Attestation Reward: 431405 
Proposer reward: 507754 
Attestation Penalty: 624952
PreBalance: 33970585440
PostBalance: 33970899647
```

**nishant0** 14:23
this is for validator 17 in prysm ^

**nishant0** 14:24
could you do the same for 17 in pyspec ? <@!203220829473996800>

**protolambda** 14:24
yes, will do

**nishant0** 14:24
ty

**protolambda** 14:32
https://gist.github.com/protolambda/26624c4731b15bdab4d6d820d4135814
Here's a more complete output

**nishant0** 14:33
great, thanks

**protolambda** 14:33
Note that 258 was slashed

**nishant0** 14:33
interesting

**protolambda** 14:41
<@!361447803194441738> I found the exact difference between lighthouse and pyspec: lighthouse does not apply the finality penalty to 258. Difference between pyspec and lighthouse: `0x74b5856f6 - 0x74b5c9305 = -277519`, equals the finality penalty of 258 in pyspec I posted earlier.

**agemanning** 14:43
Oh damn

**protolambda** 14:43
`156238*3 = 468714 != 431405` <@!476250636548308992> So prysm has a wrong attestation reward here.

**protolambda** 14:44
Or wait, you posted for index 17. Maybe not

**protolambda** 14:46
Ok, exact lighthouse bug: https://github.com/sigp/lighthouse/blob/4331834003a6206283c692fe0d6bfbc3c6cfc868/consensus/state_processing/src/per_epoch_processing/apply_rewards.rs#L228
It should check if the validator was slashed, in which case it will also get a finality penalty.

**nishant0** 14:46
Ah , so thats the bug ?

**nishant0** 14:46
For lightouse with pyspec

**protolambda** 14:47
Between lighthouse and pyspec, yes, that's all.

**nishant0** 14:47
Ok we have the same bug too then

**protolambda** 14:47
But for zrnt and prysm, there's still a lot more to debug

**protolambda** 14:47
since they differed in more ways

**nishant0** 14:47
For 258, us and lighthouse get the same result

**protolambda** 14:48
Yep, so you've that bug too there.

**protolambda** 14:48
But 17 is still a riddle

**terence0083** 14:57
https://github.com/prysmaticlabs/prysm/blob/master/beacon-chain/core/epoch/precompute/reward_penalty.go#L119 the same here, we need to check if the validator was slashed

**protolambda** 14:59
One thing ZRNT at least got right. But base reward in znrt is wrong I think, that didn't work as expected

**nishant0** 15:02
So just to confirm, pyspec is the correct and canonical result, right ?

**protolambda** 15:02
yes, and lighthouse was very close, just missed that edge case

**djrtwo** 15:02
wrt to the bug found in lighthouse yes

**protolambda** 15:02
Zrnt matches pyspec there, but failed in a different way. still debugging that

**nishant0** 15:03
Ok thanks, will use that when writing the regression for this

**protolambda** 15:21
Ok, found the bug in zrnt, it is ignoring 17 validators in total-balance used in deltas, for some reason.

**protolambda** 15:23
Edit, sorry, the reverse, zrnt includes more validators. Probably not filtering something right

**roninkaizen** 15:24
reading in the last 171 messages,
my simple question: restart of schlesi2 or fixing ?

**roninkaizen** 15:24
99% of the observations of q9f match with mine

**roninkaizen** 15:24
therefor my question

**protolambda** 15:28
On zrnt: it was summing the whole registry for total balance. The other branch I've been using for the past ~2 months, has the correct calculation. ("tree3" branch)

**donschoe** 15:29
> reading in the last 171 messages,
> my simple question: restart of schlesi2 or fixing ?
<@!626146507485085737> probably a restart

**protolambda** 15:30
<@!626146507485085737> a little early to say. It started as dev-net, and this is probably the most useful bug/fork in a long time, to improve clients. We debug that first, and only then we could do a restart.

**protolambda** 15:36
Confirmed that fixing the total-stake thing in zrnt fixed the bug. And "tree3" version is unaffected by the fork. Will merge that upstream along with v0.12 update. Will make a hotfix release for zrnt v0.11

**protolambda** 15:43
<@!476250636548308992> Did you figure out what validator 17 was up to?

**nishant0** 15:43
Yeah basically 2 things

**roninkaizen** 15:44
<@!557201004060213248> thanks for the outlook
<@!203220829473996800> thanks for the detailled description, concerning the useful bug/fork i agree,
worth to improve because such questions we work on does not "unface" themselfes too often

**nishant0** 15:45
Still trying to find out where exactly it goes wrong, but we are getting an extra proposer reward from a validator and penalising 17 much more heavily. I havent been able to pin down where, but should be done in the next 10 mins

**nishant0** 16:20
ok finally got it <@!203220829473996800>

**nishant0** 16:20
```
validator with index 258 is givex proposer reward of 19529 to 17
```

**nishant0** 16:21
so this causes the difference between pyspec/lighthouse and prysm for validator 17

**nishant0** 16:22
258 is still allowed to pass on the proposer reward to 17

**nishant0** 16:22
also 
```
    matching_target_attestations = get_matching_target_attestations(state, get_previous_epoch(state))
        matching_target_attesting_indices = get_unslashed_attesting_indices(state, matching_target_attestations)
```
we dont filter for unslashed validators

**nishant0** 16:23
so it causes us to have a much higher finality delay penalty

**nishant0** 16:23
basically one validator being slashed there exposed these differences

**nishant0** 16:24
in this case 258

**protolambda** 16:24
Oh man, can't wait for those v0.12 reward/penalties test vectors. So much stuff we could have catched with the right approach to splitting and testing penalties/rewards.

**nishant0** 16:25
yeah I think the lack of finality really exposed all this stuff

**nishant0** 16:25
this usually never comes up in the normal course of operation for a node

**protolambda** 16:27
Also, in other news: new zrnt and zcli releases are out, with the bugfix for zrnt.

**benjaminion** 16:57
Looks like <@!361447803194441738> wins his $10 after all. AUD or USD? 😂

**roninkaizen** 16:58
does that impact the lighthouse release, i downloaded today?
<@!203220829473996800>

**roninkaizen** 17:13
allmost self-answered myself:
paulhauner released this 11 hours ago

**donschoe** 17:27
do we have tickets for the exposed bugs yet?

**protolambda** 17:35
<@!557201004060213248> They were all client bugs, and v012 tests should cover them (will try to verify by replicating the bugs in zrnt and running the new vectors)

**terence0083** 17:43
From prysm end, they are tracked under issues 5901 and 5897

**cem_ozer** 17:50
Just ran the problematic block at slot 150496 using the transition command on Teku. We reject the block, and reach state root `0xd2e0f469565e14d2eaa331d6d359062ce9162ffbb93d551c2428ef8489092f9b`, which seems to match pyspec 😛

**djrtwo** 17:54
nice <@!487955143460126760> !

**jc6763** 20:48
> <@!626146507485085737> a little early to say. It started as dev-net, and this is probably the most useful bug/fork in a long time, to improve clients. We debug that first, and only then we could do a restart.
Totally agree with <@!203220829473996800>   And for the group, instead of a restart, can we consider a 2nd multiclient testnet without abandoning Schlesi?  So for Schlesi, as the bugs are fixed, it should be resumable.  While we hope nothing of this magnitude would happen on mainnet (that's why all the testing), we could use this chance now to practice decision-making (aka governance).  How would Schlesi resume?

It seems so far there is consensus/agreement between the people and teams here that pyspec is the king?  If so, would clients (after getting fixed) have to resume from 150496 (state root 0xd2e0f469565e14d2eaa331d6d359062ce9162ffbb93d551c2428ef8489092f9b) ?  Is that possible?  In the search for solutions, let's pretend this was reality, meaning that a restart might not be possible.  (If it is, we should try to write and enumerate now, the scenarios when a restart of non-testnet is ok.)

Resolving/resuming Schlesi does not prevent further multiclient testnets.  But helps us prepare, handle, practice with some unknown unknowns.

**jgm** 20:53
Given it isn't real money I suspect the decisions would be different.  If you add to that the fact that there are no transactions on the testnet, the obvious answer would be "roll back to last known good block" (haven't thought through if this would cause issues with eth1data, which may require some tweaking or alternatives).

I think that we could learn some technical tricks here, but probably not governance ones.

**jc6763** 20:53
yes technical tricks first

**protolambda** 20:54
Starting from any given state is not too difficult, that's essentially what happens on start up and on genesis for some clients. However, I disagree we should do this for schlesi. The original intention was to have a fast rolling, potentially restarting, multi-client testnet. Very good progress was made (nearly 5 clients), and we should just restart this every 1-2 weeks or so, but with more validators, IMHO, until clients are solid for "THE testnet". And then once we reach that, we can do stress/attacking/crush-and-continue like you propose.

**jc6763** 20:55
we also need to test "resuming" though

**jc6763** 20:55
can we have Schlesi, plus another testnet that does get restarted every 1-2 weeks ?

**jc6763** 20:58
and when the chain is resumed, that means that stakers need to be given some time to get their clients/setups fixed?  otherwise some validators will start getting penalties and the ones who are most ready will gain

**protolambda** 21:00
Developer bandwidth, or focus really, is important too. This could be discussed on the implementers call, but I would prioritize dev iteration over the engineering overhead of an artificial continuation of the schlesi testnet.

**jc6763** 21:01
agree with all that and (many?) more devs needed.  you're too few and being too heroic...

**jc6763** 21:05
some of the Schlesi scenarios we are likely going to forget, unless we practice it to resumption IMHO.  and whenever we have a good idea of how in theory things might turn out, there's nothing like actually going through it

**djrtwo** 21:09
we'll purposefully break testnets and keep them moving as practice. This iteration of Schlesi was born to die, especially with the v0.12 release being imminent 
It will need to die in the next week anyway so I don't see much value in trying to keep it up and maintaining anything that is v0.11

**roninkaizen** 21:12
<@!527027407228502037> thx for explaining, i was aware of the possibility of a restart

**roninkaizen** 21:23
and as certain modules or algos have been improved or 
are not "touched" by actual problem,
it is also smart from my point of view and "worthy" to clear such questions in this context
because also any eth2 structure should be multiclient-capable

**ajsutton** 22:44
<@!386151184869752834> Thanks for the teku logs. I've confirmed that your Teku instance also followed the correct chain and then ultimately wound up with a stream of empty slots which is almost certainly the point where it was under so much memory pressure that it couldn't read and import blocks from the network anymore.  That gives me a lot of confidence that there wasn't a fork choice bug in Teku - the lack of finalization started "correctly" (just not enough online validators). That triggered the known issue that Teku still uses a lot of memory during periods of non-finalization and then Teku nodes lost sync with the network and it all went downhill fast.

**ajsutton** 22:45
I suspect Teku didn't help with the finalization issues though as we aren't including attestations in blocks very effectively at the moment.  We're looking to improve that in the next few days as well.

**ajsutton** 22:45
So I think we caused a heap of chaos but did it all in compliance with the spec (although directly against the crypto-economic incentives)  🙂


### 2020-05-19

**sproul** 03:07
Lighthouse fix for the penalty bug can be found in this PR: https://github.com/sigp/lighthouse/pull/1166

Thanks all (and particularly <@!203220829473996800> ) for the invaluable debugging info. I'm keen to get into testing all this more thoroughly!

**donschoe** 06:10
Cool.

**donschoe** 06:10
I'll keep the six schlesi bootnodes (lh, prysm, teku) around for another week.

**donschoe** 06:11
But will propose a new testnet https://github.com/goerli/schlesi/commit/5a6d32458f3d76001161ac2d3b0a2f41924e1085

**ajsutton** 06:12
Yay! I can pronounce this one. 🙂

**torfbolt** 07:13
Nice, which subway station is that? 😉

**donschoe** 09:31
https://en.wikipedia.org/wiki/Wittenbergplatz_(Berlin_U-Bahn) 😉

**tobiwo** 09:58
> https://en.wikipedia.org/wiki/Wittenbergplatz_(Berlin_U-Bahn) 😉
<@!557201004060213248> Wittenberg is actually a nice city 😃

**roninkaizen** 11:28
Wittenbergi?

**roninkaizen** 11:29
ah Witti, cool name

**roninkaizen** 11:31
agree, and Wittenberg is also historical, subsuming that Martin Luther lived and worked there

**roninkaizen** 11:54
ah and he left a paper with 99 thesis at some church door

**donschoe** 12:28
ok witti genesis is in 3 hours and comes with 32 validators each for lighthouse, prysm, and teku

**donschoe** 12:29
if this succeeds, I'll setup bootnodes tomorrow

**nishant0** 12:29
sounds good 👍

**roninkaizen** 13:43
thanks <@!557201004060213248>

**roninkaizen** 13:44
which version of lighthouse to take/use ?

**roninkaizen** 13:44
the yesterdays released or some more actual tree i am not aware of?

**roninkaizen** 13:48
looking at
https://github.com/sigp/lighthouse/branches/active

**donschoe** 14:23
I'm always working off master

**roninkaizen** 14:39
nice 2 know

**gregthegreek** 20:25
did it succeed?

**roninkaizen** 20:56
i guess so, specs are out

**roninkaizen** 20:57
genesis has gone through but only for witti-testnet

**gregthegreek** 21:02
ou

**ajsutton** 21:04
I'm only seeing 66 of 94 validators required for witti genesis at the moment.

**ajsutton** 21:05
oooo, I may have just found why...

**ajsutton** 21:24
Looks like there are enough deposits but some were invalid.

**donschoe** 21:59
which were?

**donschoe** 21:59
the first 32 are lh, the next 32 are pryms, and the last 32 are teku

**ajsutton** 22:04
https://gist.github.com/ajsutton/8e03db5aea6e094d16333a7a0a0e5e39 is the list of invalid deposits I get.

**ajsutton** 22:04
32-63 mostly. Plus 96.

**donschoe** 22:05
32 - 63 is prysm.

**donschoe** 22:05
96 is not my deposit

**ajsutton** 22:07
My local lighthouse doesn't appear to have reached genesis either but I don't know if it's waiting for min genesis time or more validators (it says it's reached the minimum deposit count but that's not the same as minimum number of validators).

**donschoe** 22:07
I moved min genesis time to tomorrow morning (EU time) so I can observe it at the office

**ajsutton** 22:09
Just double checking we generate the right genesis for schlesi but I don't think anything has changed in our deposit validation lately and it definitely used to work.

**donschoe** 22:09
what exactly is invalid?

**ajsutton** 22:09
The signature is really the only thing that can be invalid.

**ajsutton** 22:10
Yeah, that's exactly what we're failing on.

**donschoe** 22:11
there is a small chance I used an outdated prysm binary to generate these deposits

**donschoe** 22:11
bazel is a mess

**donschoe** 22:12
I can check once I'm back at the office

**ajsutton** 22:12
I'm still digging in to verify that teku isn't rejecting them incorrectly.  The ref tests pass but maybe there's something about this configuration we're not picking up.

**protolambda** 22:12
Or too new, v012 is scheduled to change BLS. You may want to double check with <@!399309815517544451> what you're running.

**prestonvanloon** 22:13
BLS hasn't been updated yet for any branch in prysm

**prestonvanloon** 22:13
so the v0.12 branch still has draft 05

**donschoe** 22:13
was there any recent change that could cause invalid signatures?

**prestonvanloon** 22:14
not that i know of, did the fork version change?

**donschoe** 22:15
yes

**prestonvanloon** 22:15
that is probably the issue then, i believe the fork version is hard coded in the tool

**donschoe** 22:15
I used this

https://github.com/prysmaticlabs/prysm/pull/5905/files#diff-e719a14f6331f256fc33f4d7f9356379R243

**prestonvanloon** 22:15
unless maybe you're overriding it somehow

**prestonvanloon** 22:16
oh ok i see, should be fine then

**donschoe** 22:16
but maybe I messed this up

**donschoe** 22:16
ok, I'm pretty sure I did

**donschoe** 22:17
I'll check that first thing in the morning

**ajsutton** 22:58
Confirmed that Teku is still accepting the Schlesi deposits and generating the right genesis.  If I use the Schlesi config with the Witti deposit contract Teku rejects the lighthouse deposits and accepts the Prysm ones which supports the theory that the Prysm deposits are using a genesis fork of 0, not the witti config.


### 2020-05-20

**donschoe** 08:23
Ok, I found the issue

**donschoe** 08:23
Prysm validator accounts do not accept the chain config flag

**donschoe** 08:24
So, there is no way to generate valid deposit signatures without hacking prysm deep to the core

**donschoe** 08:25
```
[2020-05-20 10:24:48] ERROR main: flag provided but not defined: -chain-config-file
```

**donschoe** 08:25
Am I correct that  `0x00000113` is `[0, 0, 1, 19]` ?

**donschoe** 08:36
https://github.com/prysmaticlabs/prysm/issues/5922

**donschoe** 08:36
I will hack the mainnet config to get valid deposits

**donschoe** 08:36
And hopefully we can address this in Prysm

**donschoe** 09:21
My teku node won't start. 😢

**donschoe** 09:21
https://github.com/PegaSysEng/teku/issues/1813

**donschoe** 09:21
Witti is already off to a difficult start 😜

**mpetrunic** 09:22
> ^C^C^C^C^C^C^C^C^C^C^C^C^C^C
> ^C

It seems like you had trouble stopping it 😛

**donschoe** 09:22
😄

**donschoe** 09:23
Do invalid deposits count towards min validator count?

**donschoe** 09:23
It looks like my Prysm node is already working towards a genesis whereas Lighthouse still waits for deposits.

**mpetrunic** 09:25
> Do invalid deposits count towards min validator count?
<@!557201004060213248> according to spec they aren't (only active validators)

**donschoe** 09:36
Ok, lighthouse seems to count the deposits regardless of validity. https://github.com/sigp/lighthouse/issues/1178

**donschoe** 09:37
Prysm already announced a genesis event in 20 minutes, so I suspect they might accept invalid accounts. Will know more at 10am UTC

**nishant0** 09:41
So the deposit is part of the total deposit count whethere they are valid or not

**nishant0** 09:41
it is still part of the deposit tree

**donschoe** 09:43
yes but the minimum deposit count should only contain valid deposits right? because you cannot launch a chain with invalid deposits

**nishant0** 09:43
correct , the min genesis validator count needs valid deposits

**nishant0** 09:44
I guess we can also start logging the 'active count' to give a better idea of the current genesis validator count

**nishant0** 09:45
that is probably more useful than the total deposit count

**paulhauner** 09:52
AFAIK we won’t trigger genesis with invalid validators

**paulhauner** 09:52
The count we show usually is the gross deposit count

**paulhauner** 09:53
It’s not cheap to calculate the valid deposit count

**paulhauner** 09:54
“minimum deposit count met” doesn’t mean we count the invalid deposits towards genesis. It just means that we transition to the stage where we start checking validity.

**paulhauner** 09:55
There’s another log (potentially debug) that shows the active validator count, which takes into account validity

**donschoe** 10:01
Yes, the ticket above is just of cosmetic nature

**donschoe** 10:01
So, Prysm started the chain but Lighthouse didn't

**nishant0** 10:02
Different genesis times ?

**donschoe** 10:02
<@!476250636548308992> it looks like you do indeed count invalid deposits

**donschoe** 10:02
because I don't know why it would launch already

**nishant0** 10:03
What is the minGenesisCount ?

**nishant0** 10:03
and how many deposits did you send

**donschoe** 10:03
96

**donschoe** 10:03
128

**donschoe** 10:03
96 is min genesis count

**nishant0** 10:03
how many of the 128 are invalid ?

**donschoe** 10:03
32

**donschoe** 10:04
but I just did the last deposits a couple of minutes ago, it shouldn't be visible in prysm

**nishant0** 10:04
Am i missing something ? shouldn't it start then

**donschoe** 10:04
there is a min follow distance of 1024 right?

**donschoe** 10:04
the valid deposits should not be visible

**nishant0** 10:04
thats not in the spec yet afaik

**nishant0** 10:04
its supposed to come in v0.12

**paulhauner** 10:05
Has Prysm actually started, or does it just know the genesis time?

**donschoe** 10:05
it started proposing blocks yes

**donschoe** 10:05
and lighthouse didn't even see the deposits yet

**donschoe** 10:06
<@!476250636548308992> https://github.com/ethereum/eth2.0-specs/blob/v0.11.3/configs/mainnet.yaml#L41

**paulhauner** 10:07
So AFAIK the spec isn’t clear as to wether we follow genesis deposits at the follow distance or not (not at PC, can’t verify)

**paulhauner** 10:07
The spec has the genesis delay set such that it doesn’t matter

**nishant0** 10:08
the spec doesn't define the follow distance for genesis deposits

**paulhauner** 10:08
But if the genesis delay is less than the follow distance then there’s an issue

**donschoe** 10:08
ok so which client is correct then?

**paulhauner** 10:08
IMO we should follow at the distance. It’s there to protect against reorgs, why shouldn’t that count at genesis too?

**paulhauner** 10:09
If we don’t follow genesis at the same follow distance as voting then we get this odd jump in time too, potentially invalidating some deposits

**nishant0** 10:11
the spec defines it only using the genesis delay, not the follow distance 
```py
        genesis_time=eth1_timestamp - eth1_timestamp % MIN_GENESIS_DELAY + 2 * MIN_GENESIS_DELAY,
```
if we follow the spec to the word the genesis time doesn't take into account for the follow distance

**paulhauner** 10:11
Does the spec define where you’re getting the eth1 blocks from? I’d say that it’s undefined and unclear either way

**nishant0** 10:12
this should be specified on how we determine 
```
eth1_timestamp
```

**nishant0** 10:12
yeap agreed

**nishant0** 10:12
that should be clarified

**paulhauner** 10:12
Agreed

**donschoe** 10:12
I can create a discussion if you like

**paulhauner** 10:13
I had assumed that this was the case, I should have flagged it at the time. I didn’t actually notice my assumption.

**nishant0** 10:13
```
eth1_timestamp is the Unix timestamp corresponding to eth1_block_hash
```

**nishant0** 10:13
this should probably be changed

**paulhauner** 10:14
Given that we should follow deposits at follow distance, I think a configuration that sets the delay to be less than the follow distance is bound to result in skipped slots. Would need to do some more thinking to come up with a concrete statement about this, though.

**donschoe** 10:15
https://github.com/ethereum/eth2.0-specs/issues/1832

**paulhauner** 10:16
You can probably keep the chain running as is for now, we’ll just rock up a bit late

**paulhauner** 10:16
Fashionably late 😛

**donschoe** 10:17
No, I rather pull the launch

**paulhauner** 10:17
Don’t drink all the beers before we get there, Prysm!

**donschoe** 10:17
Teku is stuck and Prysm requires a couple of hacks

**donschoe** 10:17
We still have to do some work

**nishant0** 10:18
I think we need to set `genesis delay >= follow_distance` for now

**nishant0** 10:18
sounds good

**donschoe** 10:19
> I think we need to set `genesis delay >= follow_distance` for now
<@!476250636548308992> I want to be able to create testnets without waiting a day. So I would rather be in favor of defining the eth1 timestamp to honor the delay

**donschoe** 10:19
Also, if you could take a look at https://github.com/prysmaticlabs/prysm/issues/5922 please? 🙏

**nishant0** 10:19
That makes sense , ok will look at this today

**arnetheduck** 11:54
fwiw, nimbus synced to the broken schlesi block and rejected whatever it got from the peer it was connecting to:
```
NOT 2020-05-20 12:39:02+02:00 Block: root verification failed            tid=705819 file=state_transition.nim:92 block_state_root=d8ec43fc state_root=d2e0f469
NOT 2020-05-20 12:39:02+02:00 Invalid block                              topics="clearblk" tid=705819 file=clearance.nim:179 blck="(slot: 150496, proposer_index: 24, parent_root: \"ecbcbfa7\", state_root: \"d8ec43fc\", proposer_slashings_len: 0, attester_slashings_len: 0, attestations_len: 2, deposits_len: 0, voluntary_exits_len: 0)" blockRoot=813d4fd9 cat=filtering pcs=block_addition
```

**nishant0** 12:01
It looks like you guys have the correct state root :) ,afaik that is the same state root as the pyspec

**arnetheduck** 12:36
maybe lots of clients isn't a bad idea after all 😉

**donschoe** 12:40
😄

**djrtwo** 12:49
It's certainly unsafe to make decisions on eth1 blocks before the follow distance. Due to that, the genesis delay should probably just always be greater than the follow distance for safety.
There are a number of unwritten relationship between some of the configs and this is certainly one of them. 

I'll write it that this relationship should hold, otherwise, genesis is likely to be missed at the start.

**mpetrunic** 12:54
> fwiw, nimbus synced to the broken schlesi block and rejected whatever it got from the peer it was connecting to:
> 
<@!449019668296892420> Can you share me some multiaddreses I can sync from? 🙂

**nishant0** 13:32
<@!557201004060213248> to have quick chainstarts you probably can set the eth1 follow distance as a much smaller amount. Ex:
```
16
```
as long as the 
```
genesis_delay > eth1_follow_distance * time_per_eth1_block
```

**donschoe** 15:15
I wouldn't wave this away that easily, we see different behavior in different clients and even though I can adjust the variables it should still be addressed

**djrtwo** 15:52
yes, agreed. Will make clear the correct behaviour in the spec right now


### 2020-05-21

**wschwab** 10:14
Hey all! I totally get that Witti isn't functional yet, but I wanted to know how volatile the instructions for each client are.

**wschwab** 10:15
I'm writing a guide for someone, and I'd like to include Witti instructions for Prysm with it.

**wschwab** 10:16
So I'm specifically asking about the instructions on https://github.com/goerli/schlesi/tree/master/prysm


### 2020-05-22

**donschoe** 08:17
<@!601063305070772244> better refer to the official documentation. the linked document are merely my pre-launch notes rather than documentation

**wschwab** 10:46
I hadn't realized that there is official documentation: where should I be looking?

**donschoe** 10:59
What do you want to do? I'm sorry, maybe I misunderstood your question

**donschoe** 11:53
Who is sending deposits to the Witti contract?

**donschoe** 11:53
ffs

**donschoe** 11:55
Seriously, I deployed the contract like 2h ago and there was no genesis yet. It's not making it easier.

**jgm** 11:56
You foolishly published the contract address before setting up genesis yourself.  Won't make that mistake again 😆

**jgm** 11:57
(Wasn't me, by the way, I'm waiting for an official go-ahead)

**donschoe** 11:58
I didn't think people are so desperate that they `F5` the schlesi repositry all day

**donschoe** 11:59
And yeah, it was my mistake.

**torfbolt** 12:04
<@557201004060213248> So the plan is to do genesis only with your clients and then expand with other validators after genesis?

**donschoe** 12:11
yes because there is a non-zero chance this fails

**donschoe** 12:11
once the clients are more stable, we can do coordinated launches

**donschoe** 12:12
this time I have three different clients in genesis, so I suspect it will be a more difficult launch than schlesi

**torfbolt** 12:15
Maybe you should write in your warning that it makes debugging more difficult, I think people might respect that more than warnings about losing their test ETH

**donschoe** 15:30
None of the clients agree on a genesis time

**donschoe** 15:32
Teku says

```
16:16:32.326 INFO  - Minimum genesis time reached
```

Which is not correct as the min genesis time is 14:00:00 and all deposits happened before that, so it should come up with 15:00:00 (3600s delay)

**donschoe** 15:33
Lighthouse says

```
May 22 17:18:07.212 INFO Minimum genesis deposit count met       block_number: 2740838, deposit_count: 6, service: beacon            
May 22 17:18:21.275 INFO Imported deposit log(s)                 new: 2, total: 6, latest_block: 2740838, service: beacon            
May 22 17:18:21.297 INFO Inspected new eth1 block                block_number: 2740838, msg: did not trigger genesis, service: beacon
```

Which is not entirely clear why id does not see a genesis yet.

**donschoe** 15:34
Prysm says

```
[2020-05-22 17:22:05]  INFO powchain: Minimum number of validators reached for beacon-chain to start ChainStartTime=2020-05-22 15:00:00 +0200 CEST            
```

Which is correct apparently, but it does not start counting slots. It's just hanging in there.

**donschoe** 15:35
I'll try again with another genesis time

**donschoe** 15:35
But I believe this should be addressed

**nishant0** 15:36
what is the min genesis delay ?

**nishant0** 15:37
ah i see, 3600s

**nishant0** 15:37
only 1 hour

**nishant0** 15:37
` if MIN_GENESIS_DELAY < SECONDS_PER_ETH1_BLOCK * ETH1_FOLLOW_DISTANCE`
we will miss genesis

**nishant0** 15:38
which looks like that is what happened

**donschoe** 15:38
yeah, I will just use a higher genesis delay

**donschoe** 15:38
5 h

**nishant0** 15:39
or alternatively lower the follow distance

**donschoe** 15:39
no, I want the mainnet value

**nishant0** 15:39
in that case, adjusting the delay would be the best

**donschoe** 15:45
done that

**donschoe** 15:45
next try 🔄

**donschoe** 19:13
Ok, Prysm started Witti but Teku fell a sleep and Lighthouse refuses to join ....

**donschoe** 19:13
I managed to wake Teku but Lighthouse does not recognize genesis

**donschoe** 19:13
So, I have a Teku-Prysm network running but not enough to reach finality.

**jonny.derp** 19:16
> Ok, Prysm started Witti but Teku fell a sleep and Lighthouse refuses to join ....
<@557201004060213248> 

This was so close to being a Haiku... fortunately I'm here:


Ok, Pry started 
Witti but Teku asleep
Lighthouse will not join

**djrtwo** 22:30
You can probably start lighthouse from a local ssz state if you want to get them on soon

**donschoe** 22:32
I want to make sure that all clients can compute a genesis.

**djrtwo** 22:33
Yeah, understand
Just letting you know there's probably an escape hatch

**djrtwo** 22:33
An emergency one worth knowing about if this happened on mainnet

**paulhauner** 22:54
Is genesis supposed to be about 4hrs ago?

**protolambda** 22:59
The 6 genesis deposits happened about 9.40 hours ago: https://goerli.etherscan.io/address/0x9eED6A5741e3D071d70817beD551D0078e9a2706
And the genesis delay is set to 5 hours: https://github.com/goerli/witti/blob/3c685cc239564be92be45caa4e36121d7a3e36e9/lighthouse/config.yaml#L40
So that sounds about right

**paulhauner** 22:59
`MIN_GENESIS_TIME` is set to about 4hrs ago

**paulhauner** 23:02
yeah looks like something on our end

**protolambda** 23:02
`MIN_GENESIS_TIME-now = (1590188506-1590174000)=14506`

**paulhauner** 23:02
it's saturday here and i have things to do

**paulhauner** 23:02
so will get to it at some point over the weekend

**paulhauner** 23:02
sorry to hold things up

**paulhauner** 23:05
friday evening testnet starts aren't great for the ol' work life balance 😅

**protolambda** 23:07
Yes, no worries, we'll figure it out eventually 🙂


### 2020-05-23

**ajsutton** 00:13
> Teku says
> 
> ```
> 16:16:32.326 INFO  - Minimum genesis time reached
> ```
> 
> Which is not correct as the min genesis time is 14:00:00 and all deposits happened before that, so it should come up with 15:00:00 (3600s delay)
<@!557201004060213248> This is a misleading message - it means an ETH1 block has been reached that has a timestamp that when the delay is added meets the minimum genesis time criteria (ie block time is no longer a restriction for generating the genesis state).  It's going to take me some more thinking to come up with a succinct way of saying that...

**ajsutton** 00:16
> Ok, Prysm started Witti but Teku fell a sleep and Lighthouse refuses to join ....
<@!557201004060213248> with Teku falling asleep did it not start generating slot events or did the validators just not perform their duties?


### 2020-05-25

**paulhauner** 02:21
Hey does anyone happen to have the Witti genesis state floating around?

**paulhauner** 02:29
*genesis state root (don't need the whole state)

**paulhauner** 06:00
Looking at https://github.com/goerli/witti, it seems the boot ENR decodes to this:

```
ENR Read
Sequence No: 2
Node ID: 0x5b8c..0cf7
IP: 0.0.0.0
TCP Port: 30000
UDP Port: 30000
```

**donschoe** 08:29
there are no bootnodes up yet

**donschoe** 08:29
I'm waiting for a genesis from lighthouse 😜

**paulhauner** 08:31
The “faster-genesis” branch will generate one but I’m not sure it’s the same as anyone else’s haha

**donschoe** 08:32
What's your genesis root?

**donschoe** 08:32
And time?

**paulhauner** 08:32
I’ve stepped away from the computer, I don’t have it on me at the moment

**donschoe** 08:33
Ah damn, I should move further east 😄

**paulhauner** 08:34
I’ll grab it, one sec

**paulhauner** 08:35
```
May 25 18:35:08.036 INFO Genesis ceremony complete               genesis_time: 1590174000, genesis_validators: 6, service: beacon
```

**paulhauner** 08:36
```
curl "localhost:5052/beacon/state_root?slot=0"
"0xd41cc44a345826d44c3efc18bfaf661f2a840e4c37489946dcd1a1ad4deee6d5"
```

**donschoe** 08:37
The time is correct

**donschoe** 08:37
Can't recall the state root

**donschoe** 08:37
I forgot to push the genesis root to github 🤦

**donschoe** 08:38
I'll reset the testnet with the faster-genesis branch, this looks promising

**paulhauner** 08:40
Cool! I'll holding off on merging that branch until I can see someone agrees with me.

**handelaar2** 10:07
<@!361447803194441738> This it what my witti prysm beacon says. So your state root matches with that.
[attachment: 2020-05-25_12-04-32.png]

**paulhauner** 10:08
Thanks <@219523277163331586>, much appreciated!

**donschoe** 11:53
New Genesis Time: May 26, 2020, 9am UTC

**donschoe** 11:53
I pushed a new config

**donschoe** 11:53
Unfortunately, I cannot supply bootnodes prior to genesis

**donschoe** 11:53
But maybe you want to just test genesis locally

**roninkaizen** 14:06
hm, but the warning on the witti repo disappeared,
how to understand that

**roninkaizen** 14:08
from my understanding 
sending deposits to the contract from the new config (containing its genesis) only bring "results" after genesis "point-in-time" (=block#xyz) has happened

so after tomorrow after 9 am UTC the contract takes effekt and validators can be "registered" ?

**donschoe** 15:07
yes, better wait till tomorrow

**donschoe** 15:07
but I managed to set up bootnodes already

**roninkaizen** 15:13
very nice to hear, i am also ready and prepared, i hope that it works

**roninkaizen** 15:13
<@!557201004060213248>

**donschoe** 15:34
make sure you are on the correct branch

**donschoe** 15:34
I updated the docs today

**donschoe** 15:50
> New Genesis Time: May 26, 2020, 9am UTC
plus 1 day min genesis delay

**donschoe** 15:50
so it's more like 5pm UTC

**donschoe** 17:06
```
May 25 18:55:20.758 INFO Genesis ceremony complete               genesis_time: 1590537600, genesis_validators: 6, service: beacon
May 25 18:55:20.770 INFO Beacon chain initialized                head_slot: 0, head_block: 0x19aa…ba12, head_state: 0x773c…5b17, service: beacon
```

**donschoe** 17:06
Lighthouse confirms 5pm UTC tomorrow

**protolambda** 17:09
<@!557201004060213248> Awesome. How do you want to transition from schlesi? Shall I stop my schlesi nodes, and start new ones for witti?

**donschoe** 17:10
My Schlesi bootnodes still have 13 peers. I'll leave them running another week but potentially shut them down soon

**donschoe** 17:13
Teku agrees with Lighthouse <@!361447803194441738> - so you can merge #1103
```
19:11:46.281 INFO  - Genesis Event *** Initial state root: 0x773c694b47504d789dc768d2356f691866b47833d0d85e02511d7cd339925b17, Genesis block root: 0x19aa2deaa02cac9774eb8948a8ead1ebe851ba9590878a10cd5767092e16ba12
```

**roninkaizen** 18:09
<@!557201004060213248> which is the correct branch--reading the docs myself

**roninkaizen** 18:12
git checkout faster-genesisgit checkout faster-genesis

**roninkaizen** 18:23
well, looks fine atm

**roninkaizen** 18:23
[attachment: unknown.png]

**roninkaizen** 18:28
done- and prepared
[attachment: unknown.png]

**roninkaizen** 18:36
and showing correct values during start

**roninkaizen** 18:36
[attachment: unknown.png]

**torfbolt** 18:44
Has anyone already connected to the bootnodes with prysm? It doesn't look like I'm connecting...

**donschoe** 19:23
genesis is in 22 hours

**alex.g.t** 20:16
but, if genesis time is 1590537600 isn t that 05/27/2020 @ 12:00am ?

**alex.g.t** 20:16
that timestamp comes from the snippet posted by <@557201004060213248> above

**alex.g.t** 21:42
activated <https://eth2stats.io/witti-testnet> , will update genesis time tomorrow if wrong

**donschoe** 22:33
that's 12 am indeed

**donschoe** 22:33
why is it so late

**donschoe** 22:34
that's 2am in europe xD

**ajsutton** 22:35
My favourite thing about the mainnet spec is it always kicks off at midnight UTC. I think it's the only event ever in Ethereum to happen at a convenient time.  Eth2 truly is the dawn of Australian Ethereum dominance. 😛

**paulhauner** 23:16
> Unfortunately, I cannot supply bootnodes prior to genesis
<@!557201004060213248> It is possible to distrubute bootnodes prior to genesis, if you wish.


### 2020-05-26

**butta** 07:31
https://witti.beaconcha.in/

**butta** 07:31
we are ready 🙂

**wschwab** 09:28
Do I need to have installed Prysm with Bazel to be able to join? I used the sh script, and I'm getting an error that the `--witti-testnet` flag isn't recognized.

**nishant0** 09:28
you can either use bazel or docker

**nishant0** 09:28
we dont have tagged binaries for witti

**wschwab** 09:28
Gotcha.

**nishant0** 09:28
so the script wont work

**wschwab** 09:28
Thanks.

**torfbolt** 09:32
<@340345049063882753> Does Teku support eth2 wallets created with ethdo?

**benjaminion** 09:44
<@!645357884300853258> - Teku supports EIP-2335 format at the moment. I'm not clear on what format  `ethdo` uses for wallets, but if it's EIP-2335 we should be good.

**donschoe** 09:55
how can I find out the fork digest for witti?

**torfbolt** 10:25
<@573787335796326400> in principle it looks like it should work, but it doesn't like the additional "name" field:
Caused by: com.fasterxml.jackson.databind.exc.UnrecognizedPropertyException: Unrecognized field "name" (class tech.pegasys.signers.bls.keystore.model.KeyStoreData), not marked as ignorable (5 known properties: "version", "crypto", "pubkey", "uuid", "path"])

**paulhauner** 10:26
> <@573787335796326400> in principle it looks like it should work, but it doesn't like the additional "name" field:
> Caused by: com.fasterxml.jackson.databind.exc.UnrecognizedPropertyException: Unrecognized field "name" (class tech.pegasys.signers.bls.keystore.model.KeyStoreData), not marked as ignorable (5 known properties: "version", "crypto", "pubkey", "uuid", "path"])
<@645357884300853258>  are you opening an ethdo “wallet” or a “keystore”?

**paulhauner** 10:26
Wallets are EIP-2386 (draft) and keystores are EIP-2335. From memory, 2335 doesn’t have a “name” field.

**handelaar2** 10:41
<@!144468805697929216> ^

**torfbolt** 10:45
Yes, looks like I have an EIP-2386 wallet then.

**jgm** 11:05
Thought that 2335 included it, we had a conversation about it and it was going to go in but obviously didn't.

**jgm** 11:06
Will raise a PR to add name to it

**paulhauner** 11:09
Hey could someone please shoot me a `state.genesis_validators_root` from a non-Lighthouse node?

**jgm** 11:15
Added a PR https://github.com/ethereum/EIPs/pull/2671 for adding name to 2335.  Given that we don't have checksums or addresses, we need something that isn't a hex string to identify accounts (and it's proven its worth within ethdo)

**paulhauner** 11:35
I found this log on Witti:

```
May 26 21:27:45.526 WARN Found peer during discovery not on correct fork, tcp_socket: 92.200.29.16:13000, our_enr: Ok(EnrForkId { fork_digest: [246, 119, 93, 7], next_fork_version: [0, 0, 1, 19], next_fork_epoch: Epoch(18446744073709551615) }), their_enr: Ok(EnrForkId { fork_digest: [246, 119, 93, 7], next_fork_version: [0, 0, 0, 0], next_fork_epoch: Epoch(18446744073709551615) }), peer_id: QmQ8SRg3XmzLvEDvaLgDYKPbmqEDtTGF5Bkd7QCkhBVsbB, service: libp2p
```

What this says is there's someone who is declaring the same `fork_digest` as us, but not declaring the same `next_fork_version`. This means that we agree on `current_fork_version` and `genesis_validators_root`, but not on `next_fork_version`. The simplest answer I can think for this is that some client (whoever uses 13000) is setting their `next_fork_version` to "default" (all zeros) instead of equal to `current_fork_version`, like the spec says.

**paulhauner** 11:37
I just checked, it seems Prysm uses 13000. <@!476250636548308992> do you have thoughts on this?

**donschoe** 11:42
This is my node.

**donschoe** 11:43
My IP and the port indicates it's a PRysm node.

**paulhauner** 11:43
Yeah it seems like it has a Lighthouse node on it too

**donschoe** 11:43
yes, I have 6 nodes on this IP on two machines

**donschoe** 11:44
Let me check the code, I believe I just missed the next fork version

**donschoe** 11:46
yes, it hardcodes the     `NextForkVersion:     []byte{0, 0, 0, 0}, // Set to GenesisForkVersion unless there is a scheduled fork`

**donschoe** 11:46
So we would have to explicitly override it. Let me submit a PR

**donschoe** 11:46
This is only a minor issue right, we didn't schedule any forks?

**paulhauner** 11:47
We're presently rejecting nodes with an incorrect `next_fork_version`

**paulhauner** 11:47
The spec says we "MAY" connect to them if that value is wrong

**donschoe** 11:47
ok. So let me submit a PR and restart my nodes

**donschoe** 11:49
https://github.com/prysmaticlabs/prysm/pull/5996

**agemanning** 11:51
Could you keep a few. Making a PR to allow different `next_fork_versions` so we should connect to those also

**nishant0** 11:52
was this behaviour newly added in lighthouse ?

**agemanning** 11:52
No

**nishant0** 11:53
I guess it never came up before because genesis fork version was `[0,0,0,0]` in schlesi

**donschoe** 11:55
Yeah

**handelaar2** 12:00
> Could you keep a few. Making a PR to allow different `next_fork_versions` so we should connect to those also
<@!498009160982724610> `16Uiu2HAmCVbB3Mp2H4sAao5mNRggPiQAPjyLqyzmovLBeA6K8x2C` + `16Uiu2HAkvEnEqFsUWvU6izYb4BehnMmKBAR7cK5B7ZFkm4oR2B32` will continue to be with the "wrong" nextfork.

**agemanning** 12:01
Awesome. Thanks

**agemanning** 12:01
Let me give her a whirl

**donschoe** 12:01
Ok, I will also keep one with the wrong alive

**nishant0** 12:02
I am creating a PR now to fix this, this needs to be fixed in master though

**nishant0** 12:02
we shouldnt need to hardcode next fork version in witti for our config

**agemanning** 12:04
also, we seem to have the DHT of every testnet under the sun in the witti bootnodes :p

**nishant0** 12:04
discovery is going to be fun...

**agemanning** 12:05
Yeah, don't tell felix, but for our bootnodes i'll only add nodes to the routing table that match the `eth2` field. I think it might at least help the bootstrap

**donschoe** 12:07
🙈

**handelaar2** 12:08
I commented out my bootstrap-node parameters completely for witti. Still have 10 and 13 peers. Is that relevant info?

**nishant0** 12:09
interesting

**donschoe** 12:09
It's good to see pre-genesis networking happening

**donschoe** 12:09
I run at least 10 nodes, so the numbers are not unrealistic

**nishant0** 12:09
didn't know it would find them so easily

**handelaar2** 12:20
[attachment: 2020-05-26_14-13-01.png]

**ryg9705** 12:52
Is there a way to turn an ENR into multiaddr format? I tried the enr-cli package available through cargo and decode the bootnode enrs from witti github to IPs and Ports, but I don't get a PeerID. I want to set up a lodestar node to join witti.

**protolambda** 13:20
<@134118181710200833> Rumor shell has an "enr view" command you could use. And the rest of the shell may be useful to you for other network debugging. https://github.com/protolambda/rumor

**agemanning** 13:40
> Is there a way to turn an ENR into multiaddr format? I tried the enr-cli package available through cargo and decode the bootnode enrs from witti github to IPs and Ports, but I don't get a PeerID. I want to set up a lodestar node to join witti.
<@!134118181710200833> Yeah, I specifically removed libp2p deps from Enr... I can add it back into enr-cli, i'll do this tomorrow for you

**ryg9705** 13:43
<@!498009160982724610> Thanks so far rumor shell does the trick and directly parses it into a multiaddr

**agemanning** 13:44
Yeah. I did have this, but removed it from Enr, forgot to add it back into enr-cli

**agemanning** 14:01
who has this guy: 16Uiu2HAkw8GVmEg7wqJaJCLUuHUeyqUeYkdgqx3DhfpTp19ngzRR at `/ip4/172.17.0.5/tcp/13000`, `/ip4/81.166.70.210/tcp/13000` its a prysm node

**nishant0** 14:02
seems likely

**agemanning** 14:03
I keep finding it, but get kicked instantly. I thought prysm was sending goodbye responses before kicking these days?

**nishant0** 14:04
we definitely send goodbye messages now

**nishant0** 14:04
before disconnecting

**agemanning** 14:04
oh right, we might have more of an issue between us then

**nishant0** 14:05
could be, with enough frequent disconnects the peer ends up being banned

**nishant0** 14:05
this peer has the same fork digest, correct ?

**agemanning** 14:06
seems after we send status.. we get kicked... potentially we have different fork ids and you disconnect from different chains? I assume you'd send a goodbye in that case as well right?

**agemanning** 14:06
Because we connect, you send metadata.. but then disappear after a status

**nishant0** 14:06
yeah we do send a goodbye in that case too

**nishant0** 14:07
that could be a peer on Topaz who hasnt updated

**nishant0** 14:07
there are a few peers which havent updated since the testnet started

**agemanning** 14:07
interesting... just happens to have a freak matching fork_digest

**nishant0** 14:07
hmm

**nishant0** 14:08
matching fork_digest would indicate a up-to date prysm peer...

**agemanning** 14:10
hmm ok, will look into this tomorrow. Cheers

**nishant0** 14:12
I will see what I can find too for this

**torfbolt** 14:51
I managed to build lighthouse for arm64, but it somehow shows a wrong genesis root:
# curl -s http://localhost:5052/beacon/head | jq -r '.block_root'
0xea3ac86ccd5c56ad695ebd7a62ba49bfda9d527126c1e0c524295f572a7f4560

**protolambda** 15:13
that's the block root

**protolambda** 15:13
I think you want the state root

**torfbolt** 15:17
it's the one that's also displayed in the "head state" tooltip on eth2stats.io. For all the other peers it seems to be 0x19aa...

**protolambda** 15:18
It's 0x19aa on my lighthouse node too, so I think something is not configured correctly on your end

**protolambda** 15:19
Here's my head output:
```
{"slot":0,"block_root":"0x19aa2deaa02cac9774eb8948a8ead1ebe851ba9590878a10cd5767092e16ba12","state_root":"0x773c694b47504d789dc768d2356f691866b47833d0d85e02511d7cd339925b17","finalized_slot":0,"finalized_block_root":"0x0000000000000000000000000000000000000000000000000000000000000000","justified_slot":0,"justified_block_root":"0x0000000000000000000000000000000000000000000000000000000000000000","previous_justified_slot":0,"previous_justified_block_root":"0x0000000000000000000000000000000000000000000000000000000000000000"}
```

**torfbolt** 15:27
Ok, looks like I didn't have the very latest witti master, after git pull & nuking ~/.lighthouse it's correct now

**protolambda** 16:09
PSA, there are 6 deposits with invalid signature on Witti:
```
BAD signature on deposit #11, tx: 0x6bcc545974f126c0dbb131f1d31fc7d278a2ec48e867cd6154ccb833b7fc89d8, pubkey: a9708ebbefd6991971e91ce7ba2d1d82816b47aa69be8388d82f8cf4a8d94e7f68ffbc33aecc9bd0398d42d65bac49e4
BAD signature on deposit #12, tx: 0xf3ca9cf40cb5a913b0a65f6975d72b609f855ea61cfd8c8931e7ff079074a1a4, pubkey: b1e0a23216e1f2d3a367f76e2ae4d20b9f63087ffb0be9422ee01e00ff9fb2c3a246f24c62650060f8ddc1b2a9be5d29
BAD signature on deposit #13, tx: 0xd09ec823856cabb89b2ba18bb4292e557c37a4d245715197716aaa64056c7696, pubkey: 90ca308f31298e1294345be79500fb3c482965de411cc388cf73c493ea6ab4b5e7c7e891d5560b36ea86d677fdccc148
BAD signature on deposit #22, tx: 0xf9d5851755384f5b52482af9ec0bf764e4d7a6626e98125292283870f7e8194e, pubkey: 8ff16943300c54eede1ab559331fb0a2fcf7694a9ef7a2d6663a5b4b51e9815f31f549df46a4f6bca4636ca567962830
BAD signature on deposit #23, tx: 0xe1ecfda10b2c4aac86adc13b8fc6f35fc23e451ab7e14a474ec00a5cbdfc2408, pubkey: 8f8ad127693e9a15326b1bf08cd1ea3d5f2bf3ac49a45d6d5864fcaa05cc1527bd3808b4e586d05823e47daf17b1c677
BAD signature on deposit #24, tx: 0x359fb0159293a6c5504e7837bbea610118d4ff5f9eda2fd4b34c8aa447ec34bc, pubkey: a0ad94b9a3e232d68b5f5cf7ddc4bfb10d39585224710d4ad3fa8ecdcb9bae9707149b64e7823a6dc4a1b1c773e13309
```
If you recognize one of your validators, and you didn't know of the bad deposit, please share what tool you used, so we can fix that.

**donschoe** 16:25
we have 51 deposits already

**protolambda** 16:25
Yes, I just made 10

**protolambda** 16:26
https://gist.github.com/protolambda/af259b56adec549e587139d279299831
<@!361447803194441738> <@!340345049063882753> My lighthouse node is being reached by different teku nodes, but they are all disconnecting. Here are some debug logs. Do you know what this could be?

**donschoe** 16:27
my lighthouse nodes all have 0 peers

**torfbolt** 16:28
<@203220829473996800> thanks, those deposits ar all mine I think. They should all be from the same account.

**protolambda** 16:28
And I'm running the latest "more lenient ENR" fixes of <@!498009160982724610> (this PR: https://github.com/sigp/lighthouse/pull/1201)

**donschoe** 16:30
There is only one LH node with a non-zero peercount on the dashboard https://eth2stats.io/witti-testnet

**protolambda** 16:31
I think that's a node of Paul

**torfbolt** 16:31
I made them with "ethdo validator depositdata --raw", and then pasting the data into a transaction to the deposit contract via mycrypto. Probably not the best workflow... 🙈

**protolambda** 16:31
Hey, my node lighthouse node just got a peer, interesting

**protolambda** 16:33
```
   ~/go/bin/ethereal beacon deposit \
      --address="$contractaddress" \
      --force=true \
      --network=goerli \
      --data=$x \
      --from=$fromaddr \
      --privatekey=$privkey
```
<@!645357884300853258> the ethereal tool (same awesome  family of CLI tools by <@!144468805697929216> ) can handle the deposit data for you

**handelaar2** 16:33
<@!645357884300853258> You should use the latest `ethdo` version

**handelaar2** 16:34
It reads the correct forkversion. If your witti-beacon is not running, you can also use a new flag: `--forkversion=0x00000113`

**torfbolt** 16:35
<@203220829473996800> <@219523277163331586> thanks, will try again later this evening

**roninkaizen** 16:35
i had to become twitch member to watch the "gathering" this night

**butta** 16:39
genesis in 30mins?

**protolambda** 16:39
Added trace log sample, and peerstore json dump, to my debug data. Would be nice if we figure out what causes the low/zero peercount on lighthouse nodes

**butta** 16:41
oh in 7h lol

**donschoe** 16:50
yeah... no sleep tonight

**protolambda** 17:09
My lighthouse node managed to make two successful outgoing connections. To a lighthouse node, and a teku node. But still no incoming connections that persist. Hmm

**protolambda** 17:30
2 IPs from germany are trying to connect to my lighthouse node, but fail due to a connection limit (max connections per peer). Is someone running the same peer identity on two machines? Or is this a client bug? cc <@!557201004060213248>

**protolambda** 17:39
Ok, one of the ips is actually zurich. <@!645357884300853258> is running a node there on eth2stats. But all lighthouse/teku/prysm. Can you check your logs?

**torfbolt** 17:40
I have all three clients running on the same machine

**protolambda** 17:43
```
May 26 17:43:16.953 DEBG Failed incoming connection              error: Connection error: Connection limit: 1/1., from: /ip4/ (snip) /tcp/43286, our_addr: /ip4/172.31.77.86/tcp/9000, service: libp2p
```
is the error I'm getting

**protolambda** 17:44
Lighthouse doesn't allow multiple connections from the same peer

**torfbolt** 17:44
I have some errors in my lightning log:
2020-05-26T17:24:56Z ERROR libp2p_discv5::session_service] Received a WHOAREYOU packet whilst in a WHOAREYOU session state. Source: 119.254.81.66:9000, node: 0x10a8..0ebe

**protolambda** 17:45
My multi addr: `/ip4/18.232.73.77/tcp/9000/p2p/16Uiu2HAmVKjTm3YePQgQLxm3fsfAUVgE58opRHZGDXRNLNsqvzBv` (the last part is the peer id)

**protolambda** 17:45
discv5 node id: `f7093f0ecc128899cc3808469d3e153487113637eed3bf6f492d648e674a5624`

**torfbolt** 17:46
INFO Listening established                   address: /ip4/0.0.0.0/tcp/9000/p2p/16Uiu2HAmDf2iDTmnjsWHcvF1vR5XsgAJCXA8NVUr6k3Q6TqW7F3x, service: network

**protolambda** 17:47
that's a different peer

**torfbolt** 17:51
So which peer ID are you looking for? then I could grep the logs of all the clients

**protolambda** 18:02
Grep for `16Uiu2HAmVKjTm3YePQgQLxm3fsfAUVgE58opRHZGDXRNLNsqvzBv` and for `f709..5624` (shortened node id), thank you so much 🙂

**torfbolt** 18:13
Nothing to see, but I don't have the clients running on debug verbosity (yet)

**protolambda** 18:15
Ok, thanks for checking though. For dev testnets like this debug logs are definitely interesting. But no obligations, thanks for the help again

**torfbolt** 18:20
Guess I'll upgrade my logging, after dinner :)

**torfbolt** 19:23
<@203220829473996800> I did a new deposit with updated ethdo: https://goerli.etherscan.io//tx/0x2240cd2fdb85653ec146f7aa33271f50b119680b3377d999fe601ff7163cc2f4
How did you check for invalid ones, can I make sure that it's ok now?

**protolambda** 19:25
I'll check it again, no problem. I've a script here: https://github.com/protolambda/eth2-deposit-watch/blob/master/construct_validators.py
But you need to configure it for witti etc., and that repo is mostly just prototyping/hacking.
I'm working on a more serious data-indexing/analysis attempt here, and will be working to integrate that data into a website once Witti is running: https://github.com/protolambda/e2db/

**torfbolt** 19:26
And I found your peer id in my teku logs 🙂

**torfbolt** 19:29
2020-05-26 21:14:55.672+02:00 | nioEventLoopGroup-3-4 | DEBUG | LibP2PPeer | Disconnected from peer 16Uiu2HAmVKjTm3YePQgQLxm3fsfAUVgE58opRHZGDXRNLNsqvzBv
2020-05-26 21:14:55.673+02:00 | nioEventLoopGroup-3-4 | DEBUG | PeerManager | Peer disconnected: 16Uiu2HAmVKjTm3YePQgQLxm3fsfAUVgE58opRHZGDXRNLNsqvzBv
2020-05-26 21:14:55.680+02:00 | LibP2PNetwork-2 | DEBUG | RpcResponseCallback | Responding to RPC request with error: Message was truncated
2020-05-26 21:14:55.682+02:00 | LibP2PNetwork-2 | DEBUG | RpcResponseCallback | Unable to send error message (tech.pegasys.teku.networking.eth2.rpc.core.RpcException: [Code 1] Message was truncated) to peer, rpc stream already closed: LibP2PRpcStream{nodeId=16Uiu2HAmVKjTm3YePQgQLxm3fsfAUVgE58opRHZGDXRNLNsqvzBv, channel id=ccbe5466/2/false, writeStreamClosed=true}

**protolambda** 19:30
<@!645357884300853258> still the same 6 bad deposits. And I see the pubkey of the tx you posted as a correct deposit. 👍

**protolambda** 19:31
<@!645357884300853258> I'll try find the matching logs on my end. I've trace level enabled, hopefully that tells us what's wrong with RPC there

**torfbolt** 19:32
Nice, now I just need some new GöETH for the remaining ones 😅

**protolambda** 19:33
Post your address, I can send you some

**protolambda** 19:34
Or I can send to the sender of that tx, 👍

**protolambda** 19:38
Done, should be enough for a while, but let me know if you want to run more nodes/validators. Your help was great so far 🙂

**torfbolt** 19:41
Thanks. peer id of my teku node seems to be 16Uiu2HAm1vCCeMMPxKmp61a3Xk8GDSNgpNkKxrrhAxZM6gFejJEN if that helps

**protolambda** 19:46
Are you logging in local timezone? I.e. logs of half an hour ago?

**protolambda** 19:47
I see some interaction with the node around 19:39 UTC, but that's 15 min too early, hmm.

**torfbolt** 19:53
Yes +02:00 is local time zone, that was half an hour ago. But I have more than one disconnect event with your peer id

**torfbolt** 19:55
That was the first one, there's basically every 30 seconds the same

**protolambda** 19:56
Did your peer id change by any chance? I've only one entry with your peer id in my logs

**protolambda** 20:05
Ok, so grepping for the ip address returns more cases. It's just not logging the peer id in the max-connections error case

**protolambda** 20:06
` Failed incoming connection              error: Connection error: Connection limit: 1/1., from: /ip4/ (snip @torfbolt#1683 teku node ip) /tcp/59540, our_addr: /ip4/172.31.77.86/tcp/9000, service: libp2p` A lot like this

**paulhauner** 21:55
FYI if you add `--beacon.metrics-addr="http://localhost:5052/metrics"` to your ethstats command you can see Lighthouse memory usage

**torfbolt** 22:01
<@361447803194441738> doesn't seem to work for me:
level=warning msg="[metrics-watcher] could not find `process_resident_memory_bytes` in metrics"

**paulhauner** 22:02
oh sorry, i forgot it didn't get merged into master yet 😅

**torfbolt** 22:03
we're on faster-genesis anyway, not on master, right?

**paulhauner** 22:03
that's merged into master now

**protolambda** 22:03
Yes, I'm running it from a branch where I merged a bunch of PRs together. It works well

**paulhauner** 22:04
I just merged master into this (waiting on CI)

https://github.com/sigp/lighthouse/pull/1197

**torfbolt** 22:10
looks like the lighthouse nodes are getting some peers now, but still below average

**torfbolt** 22:13
Still at 0 here. Maybe tomorrow i'll try to feed it the multiaddr of my local prysm node..

**paulhauner** 22:29
I suspect this has something to do with it

https://github.com/prysmaticlabs/prysm/issues/6001

**paulhauner** 22:29
I found this an hour ago

**alex.g.t** 22:46
> FYI if you add `--beacon.metrics-addr="http://localhost:5052/metrics"` to your ethstats command you can see Lighthouse memory usage
<@!361447803194441738> will add it to the add node instructions tomorrow, thank you

**protolambda** 22:49
<@!386151184869752834> Sorry I haven't been updating the readme table I introduced to your eth2stats-client repo, but it would be nice to update lighthouse and nimbus there 🙂

**paulhauner** 23:13
For those watching, we're troubleshooting an issue where Prysm is disconnecting Lighthouse for sending a valid status message.

**paulhauner** 23:14
This is potentially why we're seeing pretty poor levels of peering across the network

**ajsutton** 23:20
Teku is also sending a non-zero finalized root and will likely also disconnect if that doesn't match.  Which may explain why teku and lighthouse were having trouble connecting above as well.

**paulhauner** 23:28
> Teku is also sending a non-zero finalized root and will likely also disconnect if that doesn't match.  Which may explain why teku and lighthouse were having trouble connecting above as well.
<@!340345049063882753> Good to know, thanks!

**ajsutton** 23:33
It's interesting that the genesis state has finalized root set to zeros, but `get_forkchoice_store` uses the block root as the finalized root.  I suspect this inconsistency is what leads to the issue.

**protolambda** 23:45
<@!340345049063882753> Are you sure?
```
May 26 23:34:23.584 DEBG Identified Peer                         protocols: ["/ipfs/ping/1.0.0", "/meshsub/1.0.0"], observed_address: "/ip4/18.232.73.77/tcp/9000", listening_ addresses: ["/ip4/127.0.0.1/tcp/9005/p2p/16Uiu2HAmBPVBKBM
VRvVdXpKPAesjuTuAgDoy5CeV5j2pKQdiTnK6"], agent_version: teku/teku/v<Unknown>/osx-x86_64/adoptopenjdk-java-11, protocol_version: ipfs/0.1.0, peer: 16Uiu2HAmBPVBKBMVRvVdXpKPAesjuTuAgDoy5CeV5j2pKQdiTnK6, service: libp2p
May 26 23:34:23.621 DEBG HTTP API request successful             duration_ms: 0, path: /beacon/head, service: http
May 26 23:34:23.843 DEBG Received Status Request                 head_slot: 0, head_root: 0x19aa…ba12, finalized_epoch: Epoch(0), finalized_root: 0x0000000000000000000000000000000000000000000000000000000000000000, fork_digest: [246, 119, 93, 7], peer: PeerId("16Uiu2HAmBPVBKBMVRvVdXpKPAesjuTuAgDoy5CeV5j2pKQdiTnK6")
```

**ajsutton** 23:46
That's almost certainly me testing the fix I'm just working on.

**protolambda** 23:47
Brilliant

**protolambda** 23:47
it's working in that case 🙂

**ajsutton** 23:48
The tests are very unhappy though.  I've set things up so we don't enforce the finalized root for status messages at genesis so we'll accept both lighthouse and prysm (but prysm will reject us IIUC).

**ajsutton** 23:54
Given the timings involved, it sounds like witti is going to start with Prysm and Teku split from Lighthouse and we'll be pretty lucky if anything finds a way to bridge that gap.  Could be an interesting test of gossip with very badly split networks.

**paulhauner** 23:55
Agreed, 4 mins till genesis

**agemanning** 23:55
We at least we know why lighthouse wasn't connecting to peers

**donschoe** 23:58
streaming live https://www.twitch.tv/q9fmz

**donschoe** 23:58
xD


### 2020-05-27

**donschoe** 00:02
```
May 27 02:01:24.200 WARN Not signing block for unregistered validator, public_key: 0x849d9436e0a432d83800b39b2e99aee6b500028a3832a98072204bd660d71077dd4191d05138a4e524337161e07cacf6, msg: Carefully consider running with --auto-register (see --help)
May 27 02:01:24.200 CRIT Error whilst producing block            message: Unable to sign block, service: block
May 27 02:01:30.001 INFO All validators active                   slot: 7, epoch: 0, total_validators: 2, active_validators: 2, proposers: 2, service: notifier
May 27 02:01:36.188 WARN Not signing block for unregistered validator, public_key: 0xb6eff87559ba6ae368ea156a3c63a0641d0331b47c287e5270325fa7104d0b9a42817890b7ecf0fae9838c94419507f9, msg: Carefully consider running with --auto-register (see --help)
May 27 02:01:36.189 CRIT Error whilst producing block            message: Unable to sign block, service: block
May 27 02:01:42.001 INFO All validators active                   slot: 8, epoch: 0, total_validators: 2, active_validators: 2, proposers: 2, service: notifier
May 27 02:01:54.001 INFO All validators active                   slot: 9, epoch: 0, total_validators: 2, active_validators: 2, proposers: 2, service: notifier
May 27 02:02:04.001 WARN Not signing attestation for unregistered validator, public_key: 0x849d9436e0a432d83800b39b2e99aee6b500028a3832a98072204bd660d71077dd4191d05138a4e524337161e07cacf6, msg: Carefully consider running with --auto-register (see --help)
```

**donschoe** 00:02
Witti Lighthouse Validator ^

**paulhauner** 00:02
use the `--auto-register` flag

**paulhauner** 00:03
there's a warning on the CLI if you don't run with it, was added recently

**ajsutton** 00:03
Ooo, I got a block - took until slot 9. 🙂

**protolambda** 00:04
better include my deposits, then I can join the party after first eth1 vote is in and finalized

**ajsutton** 00:05
Got a second block at 17 but not much chance of finalization at this rate.

**terence0083** 00:05
Same, i got blocks at slots 3, 9 , 13, 17

**terence0083** 00:05
None of these blocks has attestation in it except for one

**butta** 00:07
https://witti.beaconcha.in/

**butta** 00:07
oh

**butta** 00:07
it's coming

**donschoe** 00:07
```
02:06:33.512 INFO  - Epoch Event *** Epoch: 1, Justified checkpoint: 0, Finalized checkpoint: 0, Finalized root: 0x19aa..ba12
02:06:37.518 INFO  - Slot Event *** Slot: 32, Block:    ... empty, Epoch: 1, Finalized checkpoint: 0, Finalized root: 0x19aa..ba12, Peers: 0
02:06:45.537 INFO  - Slot Event *** Slot: 33, Block:    ... empty, Epoch: 1, Finalized checkpoint: 0, Finalized root: 0x19aa..ba12, Peers: 0
02:06:53.542 INFO  - Slot Event *** Slot: 34, Block:    ... empty, Epoch: 1, Finalized checkpoint: 0, Finalized root: 0x19aa..ba12, Peers: 0
02:07:04.289 INFO  - Slot Event *** Slot: 35, Block: 0xe47a..74ed, Epoch: 1, Finalized checkpoint: 0, Finalized root: 0x19aa..ba12, Peers: 0
02:07:05.462 FATAL - PLEASE FIX OR REPORT | Unexpected exception thrown for io.netty.channel.ExtendedClosedChannelException: LibP2PNetwork-3
io.netty.channel.ExtendedClosedChannelException: null
        at io.netty.channel.AbstractChannel$AbstractUnsafe.write(...)(Unknown Source) ~[netty-all-4.1.36.Final.jar:4.1.36.Final]
```

**donschoe** 00:07
Teku validator ^

**butta** 00:08
<https://witti.beaconcha.in/vis>

**ajsutton** 00:08
We recently started printing more errors to the console which will create some additional noise (but let us more easily hunt down places we should have logged at debug or trace and didn't).  I suspect that's one of those - it's in the networking layer so maybe lost a peer but shouldn't affect performing any duties.

**djrtwo** 00:09
validator #2 is killing it

**terence0083** 00:09
Prysm nodes are on their own island since the hand shake fails. Nishant is putting together a hot fix right now
[attachment: Screen_Shot_2020-05-26_at_5.07.58_PM.png]

**nishant0** 00:10
Hey guys, please restart with the new image. I have just pushed the fix up on both bazel/docker

**nishant0** 00:10
this should allow you to peer with lighthouse

**djrtwo** 00:10
cc: <@!557201004060213248>

**donschoe** 00:10
is it on witti branch?

**nishant0** 00:10
yeap

**nishant0** 00:10
just pushed it up

**ajsutton** 00:11
https://github.com/PegaSysEng/teku/pull/1972 will be the fix for Teku.  Still waiting for CI and a review (good chance I missed at least some tests)

**terence0083** 00:12
Can confirm with the latest fix, Prysm can get blocks from everyone else

**paulhauner** 00:13
I have a Prysm peer

**ajsutton** 00:13
Starting to see much more regular blocks reaching even my non-updated Teku node.  Good sign the networks are gossiping across.

**terence0083** 00:13
although we are in some crazy 3 way fork situation now
[attachment: Screen_Shot_2020-05-26_at_5.13.06_PM.png]

**terence0083** 00:14
let's see if that can resolve

**djrtwo** 00:14
good practice for resolving forks

**nishant0** 00:14
let forkchoice do its magic

**djrtwo** 00:14
good stress test*

**djrtwo** 00:14
yeah

**butta** 00:14
<@!363800010518822915>  it's two way here <https://witti.beaconcha.in/vis>

**butta** 00:14
🤔

**nishant0** 00:15
Each node sees it differently <@!97774605351010304>

**butta** 00:15
ah

**nishant0** 00:15
depending on who you are peered with, although it should
converge soon

**djrtwo** 00:15
that just shows missed vs actual in the context of I think prysm

**nishant0** 00:16
the chain seems more stable now, all validators look to be building on the same chain

**djrtwo** 00:17
yay re-orgs succes

**terence0083** 00:17
The chain resolved from my node's point of view, everyone converged on to teku's chain. Go Teku!

**djrtwo** 00:17
haa

**djrtwo** 00:17
nice

**ajsutton** 00:17
Hopefully it finalizes before we start running out of memory.  Still working on the fix for that. 🙂

**djrtwo** 00:18
good work everyone in scrambling to patch it all up today 🙂

**ajsutton** 00:19
Justified. 🙂

**terence0083** 00:25
Finalized. Woohoo

**ajsutton** 00:25
Finalized

**ajsutton** 00:25
🙂

**djrtwo** 00:25
yay

**agemanning** 00:26
wooh!

**donschoe** 00:31
that was fun!

**donschoe** 00:32
I'm going to bed, please don't break it.

**donschoe** 00:32
First thing I'll do in the morning is proposing to move ETH2 to a different timezone

**donschoe** 00:32
😆

**paulhauner** 00:33
Poor Europe, you must do it so hard in terms of timezones 😒

**donschoe** 00:33
Now with 1 day genesis delay it will be always 2am 😢

**donschoe** 00:33
Europe is not used to inconvenience in that regard lol

**paulhauner** 00:34
Eth2 call is either 12am or 1am every two weeks lol

**paulhauner** 00:34
10am genesis time works for me! 😄

**butta** 00:34
channel name ~schlesi~ witti

**donschoe** 00:34
I might just move east ....

**donschoe** 00:35
> channel name ~schlesi~ witti
<@!97774605351010304> right, time for a #witti channel

**protolambda** 00:36
Renamed to witti

**donschoe** 00:45
https://witti.beaconcha.in/epochs it only shows 1 epoch instead of all

**donschoe** 00:45
is it just me?

**djrtwo** 00:47
Saw that too

**butta** 00:56
> https://witti.beaconcha.in/epochs it only shows 1 epoch instead of all
<@557201004060213248>  pretty sure it’s a bug, if the results are < “show entries” , it doesn’t show everything

**butta** 00:56
waiting for epoch 11

**ajsutton** 00:57
Latest teku docker `develop` builds all include the finalized checkpoint in status message fix.  They'll also do a much better job of including attestations in blocks.

**butta** 01:01
<@557201004060213248> “fixed” 😅

**donschoe** 01:14
lighthouse validator lost all peers

**donschoe** 01:15
lh sorry

**donschoe** 01:15
it's late

**djrtwo** 01:17
Is that 2 of 6 vals? It'll regain finality relatively soon if everyone else is getting their attestations in each epoch

**djrtwo** 01:18
Because the lh vals will lose a little bit of stake, making the 4 of 6 a 2/3 majority again

**protolambda** 01:18
If the chain is still finalizing 500 slots from now, and eth1 voting happens properly, you'll get new validators in (from late deposits before genesis), who can help finalize

**djrtwo** 01:18
Chain isnt finalizing but might soon

**djrtwo** 01:19
Oh wait

**djrtwo** 01:19
It is

**djrtwo** 01:19
All good

**donschoe** 01:20
recompiling LH

**donschoe** 01:20
man this is the moment where I hate Rust xD

**donschoe** 01:22
Everything that's between myself and my bed is the Rust compiler now

**djrtwo** 01:30
Any idea why they lost peers? Was something just patched <@498009160982724610> ?

**donschoe** 01:34
yes

**donschoe** 01:34
it's fixed now

**donschoe** 01:35
I have 5 peers now right after restart

**donschoe** 01:35
going to bed

**donschoe** 01:35
😵

**kiwi.eth** 01:36
I'd like to get a slasher running but I don't wanna end up slashing the few validators on the network atm if something goes awry 😆

**kiwi.eth** 01:36
What would happen if all the validator set gets slashed? lol

**djrtwo** 03:36
New validators deposits processed! A bunch of new ones activating in over next few hours

**ajsutton** 03:38
ooo, 45 pending validators.  This is going to get interesting quick...

**ajsutton** 04:17
Finalization is lagging - 4 epochs behind now instead of the usual 2.

**paulhauner** 04:25
previous epoch attesting balance was 72%

**ajsutton** 04:26
At least 6 of the validators that came in since genesis haven't produced a single attestation.

**terence0083** 04:29
I've noticed a pattern, most of the blocks proposed by graffiti: sigp  have 0 attestations in the block

**paulhauner** 04:29
Finality is back

**terence0083** 04:30
at least for the last 5 blocks I checked

**paulhauner** 04:30
yeah i'm not observing any individual attesters, only aggregates

**paulhauner** 04:32
oh wait thats on non-vc nodes, that's as expected

**paulhauner** 04:32
i'll check it out on my end

**paulhauner** 04:33
I'm definitely publishing some blocks with attestations, but also publishing with 0

**paulhauner** 04:33
doesn't sound right, will check it out

**paulhauner** 04:37
I'm not seeing many aggregates.. last epoch I only observed 8 aggregators, the epoch before that only 1 aggregator

**paulhauner** 04:37
I'm not rejecting any either, 100% success rate of processing

**paulhauner** 04:41
hmm this is probably an artifact of a having a low validator count but mainnet-spec `TARGET_AGGREGATORS_PER_COMMITTEE` and `TARGET_COMMITTEE_SIZE`

**paulhauner** 04:42
at the moment we maintain two separate pools:

- naive aggregation pool: only contains unaggregated attestations (i.e., from shard subnets)
- block inclusion pool: only contains aggregated attestations (i.e., from the global subnet)

If we don't get an aggregate then we don't attempt to produce one from naive aggregation pool

**paulhauner** 04:44
We plan to fix this in the future.. for profit maximization, but it's not a priority at the moment.

**paulhauner** 04:48
So, keen to keep an eye on it whilst the validator numbers increase. With the current active validator count of 30 and the spec constants set as they are, we're unlikely to see many aggregators.

**terence0083** 05:02
Sounds good. That makes sense to me

**ajsutton** 08:27
> <@573787335796326400> in principle it looks like it should work, but it doesn't like the additional "name" field
<@645357884300853258>  I believe this should now work on the latest master.

**torfbolt** 08:30
<@340345049063882753> thanks, will test when I get to it. At the moment I'm trying to find out why my teku from latest master is missing all its attestations..

**donschoe** 08:33
ok, I'm in the process of setting up proper bootnodes

**donschoe** 08:34
I have 1 bootnode, 1 prysm, 1 lighthouse, and 1 teku bootnode now all accepting 512 peers with a static ip and open ports

**donschoe** 08:48
I get
 ```
WARN[0360] [metrics-watcher] could not find `process_resident_memory_bytes` in metrics 
```
on the monitoring tool for lighthouse with `-beacon.metrics-addr` enabled

**donschoe** 08:49
How did you manage to get memory footprint for Lighthouse?

**torfbolt** 08:50
<@557201004060213248> use the health-endpoint branch

**paulhauner** 21:16
Looks like I'm getting rate limited by Prysm again

```
May 28 07:14:56.685 WARN RPC Invalid Request                     client: Prysm: version: unknown, os_version: unknown, error: rate limited, request_id: 11, peer_id: 16Uiu2HAm5M1o4ySssfvC7RtvwaeJvwjHgZ7avDRfv4kDQdxwJ8Ji, service: router
```

Seems to happen on my first request. What's the rate limit these days?

**prestonvanloon** 22:00
640 blocks per second

**paulhauner** 22:01
seems pretty high, will see why we're triggering that

**prestonvanloon** 22:01
If it happened on your very first request, then it seems like a bug. You aren’t sharing a peer ID with anyone else are you?

**paulhauner** 22:01
not sharing a peer id

**paulhauner** 22:01
will check it out on our end, thanks

**prestonvanloon** 22:02
No problem, let me know if there is still an issue and we’d be happy to look. It doesn’t sound right to fail on first attempt

**kiwi.eth** 23:29
Slashed myself btw https://witti.beaconcha.in/block/7039
Got tired of waiting for something lol

**mysticryuujin** 23:29
Silly question but is it just a coincidence that no new validators have been added since this reverted TX?
https://goerli.etherscan.io/tx/0x3b8e4d8592af9a47496f1244a887dde036344374ce01d0bc12875d8ea1b0bb33

I noticed that the public key before that TX is visible on https://witti.beaconcha.in/validator/ but the ones after it are not...but given the timing of 9 hours idk maybe it's just a coincidence?

**ajsutton** 23:34
I suspect just a coincidence. A revert from the deposit contract is pretty common and doesn't output a log so won't even be noticed by most clients.

**ajsutton** 23:35
ooo, 350 validators.  That really shot up.  And 80 more pending.

**phil.eth** 23:37
<@!118185622543269890> I slashed you Pog

**kiwi.eth** 23:37
congrats bro

**kiwi.eth** 23:37
pog moment

**phil.eth** 23:38
i have no slasher running, so slashing propagation seems to work

**kiwi.eth** 23:38
good, that means I broadcasted my own slashing

**kiwi.eth** 23:38
lol

**kiwi.eth** 23:39
Are you running Prysm? <@!311126836371259402>

**phil.eth** 23:39
sure

**phil.eth** 23:39
🙂

**kiwi.eth** 23:39
kk lol, I committed the slashing slot 7038 so getting into a block instantly is great


### 2020-05-28

**.paulharris** 04:04
ooh looks like a fork?

**.paulharris** 04:06
ref block 8338, still seems to be going at 8423, at least the visualizer drawing 2 separate lines in a fork like fashion 🙂 https://witti.beaconcha.in/vis

**.paulharris** 04:07
maybe not, they all seem to be missed

**terence0083** 04:08
no fork from my local prysm node's perspective, this graph is constructed using proto array fork choice store as the backend
[attachment: Screen_Recording_2020-05-27_at_9.06.29_PM.mov]

**.paulharris** 04:09
might be just me mis-reading visualizer

**.paulharris** 04:09
all the missed blocks are being drawn in a line that makes it look kind of fork like

**terence0083** 04:10
it does 😅

**nishant0** 04:50
Ah i think the visualizer is misleading, it doesnt really show forks , just blocks that were missed from a single branch 
cc <@97774605351010304>

**terence0083** 05:12
Quite an interesting contrast, the beacon blocks are either packed with 1 att or 33 atts. Something to look into tomorrow
[attachment: Screen_Shot_2020-05-27_at_10.10.44_PM.png]

**.paulharris** 05:13
some of the epochs list almost no attestations (eg. 271 had 37 attestations apparently on the explorer)

**nishant0** 05:14
any reason Teku is packing so many attestations ?

**.paulharris** 05:15
<@!340345049063882753> ^

**butta** 05:16
> Ah i think the visualizer is misleading, it doesnt really show forks , just blocks that were missed from a single branch 
> cc <@97774605351010304>
<@476250636548308992> will get back to you on this.

**nishant0** 05:17
this is interesting:
https://witti.beaconcha.in/block/274966453027109881a10eeaa8cc951eb3a435db8e3a8cb1181c9a55990cc304
it looks like its potentially including already included attestations

**nishant0** 05:17
a lot of them are from previous slots

**.paulharris** 05:24
almost looks like all the attestations of all the slots in the epoch, haven't dug deep, just interesting

**ajsutton** 05:32
Yeah Teku wasn't including gossiped attestations previously, only it's own.  Now it includes as many attestations as it can pack in regardless of whether they've already gone into a block.  It's a step up but we still need to improve it.

**donschoe** 06:21
99% voting participation

**donschoe** 06:21
running too smooth

**torfbolt** 06:25
<@557201004060213248> I could configure my teku to use the same keys as my prysm 🤔

**donschoe** 06:26
double-voting? 🙂

**torfbolt** 06:27
Yep, make those slashers a bit more busy..

**torfbolt** 06:31
done, both prysm & teku should be double signing with all 6 accounts now (#46-51)

**donschoe** 06:33
Someone just suggested a new name for a testnet that I really like

**donschoe** 06:33
So maybe you can hurry up breaking it, so we can launch a new one next week 😜

**donschoe** 06:34
On that note, I will shut down my last Schlesi validators unless someone objects. But I believe we are done with Schlesi.

**kiwi.eth** 06:35
Slasher might need some work on double block detection so I'll look into getting one on Witti tomorrow

**torfbolt** 06:41
<@557201004060213248> do you plan to run the next testnet on spec 0.12?

**donschoe** 06:51
using whatever is available. once all three clients are ready for 0.12, we'll do that

**ryg9705** 09:02
<@!557201004060213248> Will it be kotti?

**donschoe** 09:03
No, that one is taken already.

**ryg9705** 09:03
Plenty of metro stations left in Berlin.

**donschoe** 09:03
Blockchain trivia: Kotti is the testnet that was launched before Goerli to test ETH1 cross-client testnets and is today used by Ethereum Classic.

**tobiwo** 11:31
Is the deposit contract for Witti based on specs 0.12? I'm just asking because I tried to split my deposit transactions to at least 2x16ETH transactions but they got rejected. I did it with Metamask. As soon as I did the full 32ETH transaction it worked.
As <@!361447803194441738> stated here: https://ethereum.stackexchange.com/questions/83762/can-i-split-the-eth-deposit-for-running-a-eth2-0-validator-to-multiple-transacti a transaction need to hold at least 1ETH.

**jgm** 11:33
<@!710132892197453824> they should have worked.  Do you have the transaction IDs for the deposit transactions?

**donschoe** 11:34
The contract didn't change in v0.12 afaik

**tobiwo** 11:36
> <@!710132892197453824> they should have worked.  Do you have the transaction IDs for the deposit transactions?
<@!144468805697929216> Just realized that there is no id. Probably it went wrong due to something else (some metamask error?!). Will try to start another validator and try again.

**.reno007** 12:38
Just started 50 validators. Lets see what happens

**torfbolt** 13:13
<@363800010518822915> yay, I got slashed by you :)
https://witti.beaconcha.in/block/10780

**torfbolt** 13:15
btw, there still seems to be some bug in beaconcha.in that's triggered by looking at a slashed validator:
https://witti.beaconcha.in/validator/48

**torfbolt** 13:18
And the "proposer slashings" tab in the block view seems to be a stub 🙂

**terence0083** 13:25
Would be great to open the issues here: https://github.com/gobitfly/eth2-beaconchain-explorer . They are really responsive

**p_bitfly** 13:52
should all be fixed by now

**p_bitfly** 13:53
https://witti.beaconcha.in/validator/48 & https://witti.beaconcha.in/block/10780#pills-proposer-slashings

**butta** 14:08
<@!645357884300853258>  <https://github.com/gobitfly/eth2-beaconchain-explorer/issues/111> this seems to be fixed now? 🙂

**torfbolt** 14:12
<@!97774605351010304> yep, looks good

**torfbolt** 14:17
But it doesn't show up in the list of slashings: https://witti.beaconcha.in/validators/slashings

**handelaar2** 14:36
<@!97774605351010304> ^

**butta** 14:39
<@!645357884300853258>  some slashings are not visible yet, <@!471975503859810316>  is on it! 🙂

**torfbolt** 14:58
<@363800010518822915> I just noticed I already double-proposed on slot 10019 with validator #49, any idea why this wasn't slashed?

**torfbolt** 15:29
Ah, looks like someone found an even earlier one and is on a killing spree there 🤣 
https://witti.beaconcha.in/dashboard?validators=46,47,48,49,50,51

**kiwi.eth** 15:31
Whoever found these please let me know lol

**kiwi.eth** 15:32
Afaik prysms slasher is the only slasher ATM?

**djrtwo** 15:32
yes, I tihnk that's the case

**kiwi.eth** 15:33
Kk great, running a slasher but I'm having trouble getting peers so I'm not receiving a lot from the network

**handelaar2** 15:41
<@!118185622543269890> my witti slasher found proposer 48 (is the only one it found up to now). It runs with 30 peers
[attachment: 2020-05-28_17-40-40.png]

**kiwi.eth** 15:43
Great, tysm

**torfbolt** 15:44
<@219523277163331586> I wonder why it didn't find 49, which double-proposed even earlier

**handelaar2** 15:45
<@!118185622543269890> good news is that I did not see this sig-verify error. So if you ask me, you can close #5571

**kiwi.eth** 15:46
👍 Great!

**handelaar2** 15:55
> <@!219523277163331586> I wonder why it didn't find 49, which double-proposed even earlier
<@!645357884300853258> a bug? My slasher has been running since the start of witti with max peers (and without any disable flags). Any slashing it finds will be broadcasted by the beacon immediately. Or it was already slashed by somebody else. It is a pity that you cannot see who "filed" the slashing.

**torfbolt** 15:58
It has been slashed some minutes ago, so obviously someone is running a slasher now that detects more than yours

**kiwi.eth** 15:59
Yeah lol reveal yourself

**kiwi.eth** 15:59
Hash slinging slasher

**djrtwo** 16:00
so double messages are actually tough to get widespread propagation on the network due to the dos resistance conditions in the gossipsub validation conditions.
It is feasible that one slasher might see more slashable messages than another in a given time period just because of their position in the network

**p_bitfly** 17:46
https://witti.beaconcha.in/validators/slashings now correctly shows all slashings including the proposer slashings

**djrtwo** 17:48
It would be interesting to get to `EPOCHS_PER_SLASHINGS_VECTOR // 2` epochs from those slashings to hit the final slashing calculation code path on testnets. I'll add it to the list of behaviours we want to see on _the_ mc-testnet

**djrtwo** 17:48
that's 18 days.. don't expect to see it on this net

**handelaar2** 18:28
> https://witti.beaconcha.in/validators/slashings now correctly shows all slashings including the proposer slashings
<@!471975503859810316> I think the validators and "slashed by" columns are swapped when looking at the example from <@!645357884300853258>  (although 47 seems ok). Also the "show"-line looks weird.
[attachment: 2020-05-28_20-23-08.png]

**kiwi.eth** 18:29
Looks like its swapped for proposer slashings

**vires_in_numeris** 20:08
So I'm waiting since 24h for my deposit to be processed... is there such a large queue? 🙂

**kiwi.eth** 20:10
What logs are you seeing?

**kiwi.eth** 20:10
Something could've gone wrong on the deposit if you've been waiting that long

**vires_in_numeris** 20:17
`INFO validator: Deposit for validator received but not processed into the beacon state eth1DepositBlockNumber=2771968 expectedInclusionSlot=8479 pubKey=0x8aaebd437a72 status=DEPOSITED`

**vires_in_numeris** 20:19
I do get regular errors (like every 90secs) on the beacon node: `ERROR sync: Failed to handle p2p pubsub error=attestation is not aggregated`

**kiwi.eth** 20:22
Thats weird, you should've been processed by now I think

**mysticryuujin** 20:22
https://goerli.etherscan.io/tx/0x49a51b838523c08fcc4e9dccca65a8a9d9153e58be4358a3d16bb7c979239df6

**mysticryuujin** 20:23
23 hours ago

**vires_in_numeris** 20:26
followed those instructions: https://github.com/goerli/witti/tree/master/prysm

**torfbolt** 20:29
<@276083622853869570> did you use the geth console to send the deposit? or some other method?

**vires_in_numeris** 20:31
geth console

**vires_in_numeris** 20:32
just noticed that I didn't open port 12000/13000 - could this be an issue?

**vires_in_numeris** 20:32
(my beacon node is synced, so I doubt that this is the problem..)

**torfbolt** 20:33
<@203220829473996800> can you take a look if the deposit is valid? ^

**protolambda** 20:33
Yes, Pawan messaged me, I'm looking into it

**torfbolt** 20:33
it doesn't show up in beaconcha.in

**protolambda** 20:34
`BAD signature on deposit #471, tx: 0x49a51b838523c08fcc4e9dccca65a8a9d9153e58be4358a3d16bb7c979239df6, pubkey: 8aaebd437a72f2d9620dfaca15f801b2f77c806c3816fc39de9e8739ce62703200339bb8dcd134df7093e3fa27f78766`

**vires_in_numeris** 20:35
🤔

**protolambda** 20:35
That's what I get in Pyspec, other deposits worked

**protolambda** 20:35
I'll share the full deposit debug output, 1 sec

**kiwi.eth** 20:36
Did you use `--witti-testnet` on your validator when you made the keys? <@!276083622853869570>

**vires_in_numeris** 20:36
yes

**vires_in_numeris** 20:37
and then used  `eth.sendTransaction` with the respective data

**vires_in_numeris** 20:38
actually wait...

**butta** 20:39
> <@!471975503859810316> I think the validators and "slashed by" columns are swapped when looking at the example from <@!645357884300853258>  (although 47 seems ok). Also the "show"-line looks weird.
<@!219523277163331586> should be fixed now

**vires_in_numeris** 20:39
looking at the command history it looks like i forgot the --witti-testnet when I created the account

**protolambda** 20:39
https://gist.github.com/protolambda/34a44e23720ee6666e551d64e6a1dddc
Here's a detailed debug log of all deposit logs, datas, validators, topups, bad deposits. With witti fork version correctly set, and using Pyspec.

**torfbolt** 20:39
<@!97774605351010304> still "Showing 1 to 5 of 2 entries"

**.paulharris** 20:39
https://witti.beaconcha.in/validators/slashings 'showing 1-5 of 2 entries' if anyone is interested

**butta** 20:40
> <@!97774605351010304> still "Showing 1 to 5 of 2 entries"
<@!645357884300853258> ok but the data itself is correct?

**kiwi.eth** 20:41
<@!276083622853869570> yeah thatll lead to an invalid deposit

**vires_in_numeris** 20:41
Yes, <@!118185622543269890> <@!203220829473996800> <@!645357884300853258>  - I forgot the witti flag when creating the account 🤦‍♂️ sorry bout that

**kiwi.eth** 20:41
No worries, easy to miss

**kiwi.eth** 20:41
You only made one deposit right?

**torfbolt** 20:41
yep, data looks good <@!97774605351010304>

**vires_in_numeris** 20:41
yes - wanted to see if it works before making more 🙂

**kiwi.eth** 20:41
Good good haha

**vires_in_numeris** 20:47
alright, new deposit made - let's see

**handelaar2** 20:48
<@!118185622543269890> would this justify a new status called ‘INVALID’. From the logs everything looked ok and it even mentioned an expected inclusion slot. Even with things being not ok.

**kiwi.eth** 20:50
Hmm

**kiwi.eth** 20:50
Is your validator running with --witti-testnet as well?

**kiwi.eth** 20:50
If the deposit is invalid, it wont even find it

**kiwi.eth** 20:50
You need the flag for account creation and running the validator

**vires_in_numeris** 20:50
validator is/was running with witti flag - that's what I confused it with

**.paulharris** 20:51
<@!97774605351010304> i clicked through to all of the blocks and they're showing those slashings, so i think the data is good, hard to know if there's others not showing i guess

**vires_in_numeris** 20:53
I guess this is kind of a niche situation with the multiple testnets - this wouldn't happen with only one testnet (or mainnet). So it's probably not worth adding a new status for this?

**handelaar2** 20:54
But the signature is wrong and it still shows as deposited. That is not a niche situation.

**kiwi.eth** 20:57
I'll look into this, thanks <@!276083622853869570> <@!219523277163331586>

**butta** 21:03
sounds good, just ping me if something is off

**.paulharris** 22:25
https://witti.beaconcha.in/validators nit: red really draws the eye, i'd probably only show missed proposals if they're non 0...

**jonny.derp** 22:59
<@!203220829473996800> according to eth2stats.io, one of your witti nodes has 84 peers.  I am assuming that the 84 peers are spread across witti and topaz.  Is there a way to verify this assumption?

**protolambda** 22:59
I set the peer limit pretty high, I wonder yes if topaz nodes stay connected

**protolambda** 23:00
I'll fetch the list of connected peers

**jonny.derp** 23:00
cool. thanks!

**jonny.derp** 23:00
fyi, i find ~36 peers on witti

**protolambda** 23:06
I'll drop the files on telegram dm, not sure if I want to dump a huge list of ips here

**jonny.derp** 23:06
ya agreed


### 2020-05-29

**jonny.derp** 00:04
fyi, i took a quick look at the lighthouse_peerstore and it seems like they are all on witti based on the slot numbers.  I will dig a little deeper later if needed.  in the meantime, here are some interesting witti testnet numbers.

https://txrx-research.github.io/prkl/testnet-analysis.html

**jonny.derp** 00:05
> Note: apparently i need to either do a longer crawl to find all 70-80 witti nodes or i need to be smarter about how i crawl

**djrtwo** 00:31
nice <@!604062686623432740> !

**handelaar2** 07:07
> I'll look into this, thanks <@!276083622853869570> <@!219523277163331586>
<@!118185622543269890> I created an issue for it to capture the data: #6036

**kiwi.eth** 07:09
Thanks!

**butta** 07:41
<@!645357884300853258>  visual bug also fixed

**torfbolt** 09:30
I created a short bash script to batch-import existing validator accounts from an EIP-2386 wallet into lighthouse:
https://gist.github.com/torfbolt/f41ed62ee7ba29859c161a9617abafe1

**torfbolt** 09:33
So now I'm triple-signing with the not yet slashed accounts 😁

**handelaar2** 10:03
> So now I'm triple-signing with the not yet slashed accounts 😁
<@!645357884300853258> My slasher will get you! 👮🏼

**torfbolt** 10:04
Not yet obviously, there's already a double-proposed slot 17382 out there 😋

**handelaar2** 10:04
Ivaannnnn!!!! <@!118185622543269890> 🙂

**donschoe** 10:38
Does anyone have an opinion on simplifying the genesis time formula?

https://github.com/ethereum/eth2.0-specs/issues/1849

**jgm** 10:50
I'm broadly of the same opinion as you, although I have a slightly higher preference for option 0 for marketing reasons (gives us more time between genesis being defined and  chainstart to get the word out, gives us a "well-known" time for genesis).

And I'd hope we aren't going to go through too many more testnet restarts (<10?) before we have a long-lived multi-client testnet and don't have to worry about it on a day-to-day basis.

**mpetrunic** 10:56
I'm also in favor of option 2 makes much more sense for setting local dev networks since you can set delay to 0 for network to start whenever you have enough validators

**nishant0** 10:58
Wouldnt that be the same as we have now, if we set the genesis delay to zero ? It would also start immediately

**nishant0** 11:04
I would favour 0 just for the reason that it would be best to avoid any breaking changes except for critical bug fixes now, but 2 is fine too if everyone else wants to go in that direction

**handelaar2** 11:11
> Hash slinging slasher
<@!118185622543269890> I guess it is too late to add graffiti to the slashing messages? It could bring some recognition for the people stupid enough to run a slasher. And it would help with testing. 🤓

**donschoe** 11:21
~~Having a delay of `0` is basically Option 2 🙂~~ Edit, I wasn't thinking.

**donschoe** 11:22
The problem with a delay of `0` is that we don't test with mainnet constants and let me remind you that the first Witti attempt failed due to differently computed genesis times.

**kiwi.eth** 14:20
<@!219523277163331586> the only slashings that could have graffiti are proposal slashings really

**kiwi.eth** 14:20
for attestations, might be a bit more complicated, my first slashing on witti had the beaconblockroot of "oh god oh fuck" lol

**handelaar2** 14:30
> for attestations, might be a bit more complicated, my first slashing on witti had the beaconblockroot of "oh god oh fuck" lol
<@!118185622543269890> ok. I thought it was as 'simple' as doing this. 😉
[attachment: 2020-05-29_16-27-26.png]

**protolambda** 14:31
It is, but all clients would need to adopt it, people need to agree on it, etc.

**kiwi.eth** 14:31
Ahh yeah that would be pretty simple, I misunderstood

**kiwi.eth** 14:32
Thing is, in that example, that graffiti would be set by the person (node? slasher?) creating the slashing

**kiwi.eth** 14:32
Not by the person committing it

**handelaar2** 14:34
> Yeah, --graffiti  parameter in the slasher, like we already have in the  validator.

**kiwi.eth** 14:34
And anyone could just change the graffiti, and face no penalties

**handelaar2** 14:35
understood. But now we have nothing to test this. And it would be an incentive for people running a slasher (to set their mark)

**kiwi.eth** 14:35
Thats a good point

**kiwi.eth** 14:35
Considering theyre just broadcasted

**kiwi.eth** 14:35
And we cant know from who theyre from

**kiwi.eth** 14:36
Theres actually a whistleblower reward as part of the spec

**handelaar2** 14:36
exactly, with that, we can. And if people dont want to populate,. they leave it blank

**kiwi.eth** 14:36
But no one has really implemented it since it can be removed with no penalty, and it takes a share of the slashing reward

**protolambda** 14:37
We could implement it differently: someone creates some API endpoint, and a slasher sends the hash-tree-root (unique unpredictable hash) of the slashable event to the API. The first sender is the original performer who discovered the slashing, and gets a spot on a leaderboard or something.

**handelaar2** 14:38
Some sort of (at least non-monetary) incentive would be good as running a slasher is not easy.

**protolambda** 14:38
And then we simply collect the slashings that get on chain, compare their roots against those collected in the API, and we have a leaderboard of slashers 🙂

**jgm** 14:38
Yeah, some sort of off-chain solution to this would be best.

**protolambda** 14:38
Things like this are a good first step towards incentivised testnets

**kiwi.eth** 14:39
Tagging <@!97774605351010304> for potential brainstorms

**protolambda** 14:39
And off-chain is opt-in and doesn't cause protocol friction for client implementers

**protolambda** 14:39
I might just implement this leaderboard thing this weekend, sounds fun

**kiwi.eth** 14:40
I'm still confused as to why the whistleblower reward is still in the spec, slashings have no indication of who they're from when broadcasted no?

**protolambda** 14:40
And another related thing I'm working on is E2DB, to collect and index testnet events, to build APIs and other stuff like this

**protolambda** 14:40
Whistleblower reward is for later use in phase 1

**protolambda** 14:40
So we can re-use the same functionality

**kiwi.eth** 14:40
Right, just not sure why it wasn't moved to phase 1 spec like most other things

**protolambda** 14:41
In phase0 there is not really a neat trustless way to reward the slashing finder. Only the proposer who mines the event. Unfortunately

**djrtwo** 14:51
a slasher finder can hoard the slashing for their own proposals but then (1) don't help the network as quickly and (2) might very well just get passed up anyway

**liangcc.eth** 15:04
[lighthouse] What's the best lighthouse version for witti? It looks like `faster-genesis` branch in the README.md of the witti repo is no longer available.
I also tried to build with master branch but the deposit did not go through. https://goerli.etherscan.io/tx/0xeb300d65bb797a2c91d26691e01c922e8ce34fdec2b1f945605c77d846cd19cc
https://github.com/goerli/witti/blob/master/lighthouse/README.md#requirements
cc <@!361447803194441738>  <@!498009160982724610>

**protolambda** 15:06
<@!343424945914904577> the deposit may take a while to get acknowledged in eth1 data, processed, and queued. I'll try and check what happened to yours

**protolambda** 15:11
<@!343424945914904577> My deposit processing script says the deposit is invalid, but you end up as validator 620. While currently only 579 validators are processed and known in the state. There's either an Eth1 voting  backlog, or an unprocessed deposit queue

**liangcc.eth** 15:11
Thanks <@!203220829473996800> . I noticed that while some client packed a 4hrs ago eth1 blocks , some are still packing the 8~9 hours ago eth1 blocks.

**liangcc.eth** 15:13
Ah interesting, I'll wait and check. Thank you so much

**protolambda** 15:18
Was planning to do some large deposit rounds myself today, but if there's already a queue I might need to hold off

**protolambda** 15:19
One of the reasons why I prefer a larger genesis, is that the queue and voting is less of a problem, making participation easier

**butta** 15:24
> Tagging <@!97774605351010304> for potential brainstorms
<@!118185622543269890>  i always start shaking when i see a notification. “pls no beaconcha.in bug” 😛

**kiwi.eth** 15:25
lololol

**butta** 15:33
> We could implement it differently: someone creates some API endpoint, and a slasher sends the hash-tree-root (unique unpredictable hash) of the slashable event to the API. The first sender is the original performer who discovered the slashing, and gets a spot on a leaderboard or something.
<@203220829473996800>  this sounds like a testnet only thing imo? there are no incentives for someone to do this on the main net, right?

**jgm** 15:34
Bragging rights?  "I slashed Vitalik's validator" kind of thing 🤣

**protolambda** 15:35
<@!97774605351010304> I'm considering changing it to register claims with an eth1 contract later. But let's  start simple

**protolambda** 15:36
We could have an eth2stats-like client, which calls APIs to get some performance data, learn about slasher findings, etc., and then submits it to the API. And later maybe register some of it through an Eth1 transaction to a smart contract

**protolambda** 15:37
And once the claim can be verified, the first one to claim gets a plus on the leaderboard/token/whatever

**protolambda** 15:37
Mostly I'm just looking to experiment with incentives, and only then organize/grow it bigger.

**hsiaowei** 16:07
<@!203220829473996800> 
> the deposit is invalid, but you end up as validator 620. While currently only 579 validators are processed and known in the state.
How can an invalid deposit registers a new validator? Do you mean `eth1_deposit_index` = 620?

**protolambda** 16:10
the deposit index is likely already higher, given that there may be topups and bad signature deposits. What I got was that the deposit of CC, after processing the earlier deposits, resulted in that validator index. But it will take some time for the eth1 data to be voted in, so that the deposit actually happens, and the actual validator is created in the beacon state.

**handelaar2** 16:56
> Not yet obviously, there's already a double-proposed slot 17382 out there 😋
<@!645357884300853258> gotya: 46 (attester violation)😉

**kiwi.eth** 16:59
nice

**kiwi.eth** 16:59
double blocks are probably the hardest to detect

**torfbolt** 17:00
<@219523277163331586> interesting, so the double proposal I mentioned went unnoticed

**handelaar2** 17:00
That one I leave to the slasher master Ivan!

**kiwi.eth** 17:01
I'd imagine theres more DOS protections against propagated blocks

**kiwi.eth** 17:01
So they probably spread less through the network, and maybe beacon nodes dont save any blocks that it doesnt care about in some cases

**kiwi.eth** 17:02
They also can't be caught on a freshly synced node if you were to check historically, since only canonical blocks are given to them

**torfbolt** 17:02
Well, the block explorer node obviously caught both

**kiwi.eth** 17:03
Why are both marked as proposed?

**kiwi.eth** 17:03
<:hmm:585622645446541322>

**kiwi.eth** 17:04
<@!97774605351010304> sorry it might be a bug this time

**kiwi.eth** 17:04
https://witti.beaconcha.in/block/0bfab65c6e0afe701b364a46cb75a3c745b11ed74d17d756b596cdff418c486d
and 
https://witti.beaconcha.in/block/346dc53869628918f01717fbe3ea60869d2430ac151b42470b135d9dfa510c08

**kiwi.eth** 17:06
How does beaconcha.in save blocks?

**torfbolt** 17:08
I remember that when I first saw the two blocks, one of them was grayed out. Now both are green

**butta** 17:10
<@!118185622543269890>  i see the issue, weird hmm

**kiwi.eth** 17:11
Actually, thanks for having me take a double look, I think I saw something to improve on for block detection in Prysm 👍

**butta** 17:11
[attachment: firefox_2020-05-29_19-10-53.png]

**butta** 17:11
i've seen this before, but not with 2x proposed ones

**butta** 17:11
thanks

**torfbolt** 17:11
Do you need more cannon fodder? 😉

**kiwi.eth** 17:13
lolol not yet I'll let you know 😛

**butta** 17:14
I'd prefer if you guys opened issues in the future (<https://github.com/gobitfly/eth2-beaconchain-explorer/issues>) 
my notebook only has 20 pages and i am running out of paper!

**butta** 17:14
jk but i am usually on mobile during weekends 😛

**kiwi.eth** 17:15
reee screaming at you is more convienient

**kiwi.eth** 17:15
I know how it feels though from goerli whale crap

**kiwi.eth** 17:15
🙏

**butta** 17:16
❤️

**butta** 17:18
https://i.imgur.com/3hK1rqO.png

**butta** 17:18
<@!645357884300853258>  explain this cheat?

**butta** 17:18
is nobody running a slasher?

**butta** 17:20
<@!118185622543269890>  ?

**kiwi.eth** 17:21
Im running mine, double block proposals are a bit hard to catch

**kiwi.eth** 17:21
Working on some fixes for prysm

**torfbolt** 17:37
I'm double-proposing faster than my shadow 😉

**djrtwo** 17:46
is it two different proposers? otherwise, wouldn't be slashable

**djrtwo** 17:46
might be a fork between two clients

**djrtwo** 17:47
oh wait, same proposer

**djrtwo** 17:47
my b

**butta** 17:48
> <https://witti.beaconcha.in/block/0bfab65c6e0afe701b364a46cb75a3c745b11ed74d17d756b596cdff418c486d>
> and 
> <https://witti.beaconcha.in/block/346dc53869628918f01717fbe3ea60869d2430ac151b42470b135d9dfa510c08>
<@!118185622543269890> peter fixed it

**kiwi.eth** 17:49
🙏 🙏 🙏

**torfbolt** 18:41
<@!97774605351010304> sorry, but of the 3 double proposed pairs on https://witti.beaconcha.in/validator/46#pills-blocks only one block is shown as orphaned

**butta** 18:45
true

**protolambda** 22:45
Sneak peek of new tooling, and why it took so long for the first Witti validator deposit to get acknowledged. A 50% vote made it, but there was contention!
[attachment: voting.png]

**terence0083** 22:48
From Prysm side, we haven't looked at proposer's eth1 voting routine seriously since 0.9 or even earlier

**protolambda** 22:50
Also indexing all of the other beacon state components, and working to optimize + keep watching live for data. It's like an explorer, except I can run queries for debugging this kind of stuff.

**protolambda** 22:50
<@!363800010518822915> No problem, see if there's some obvious difference and try to fix, or we may be able to figure it out from a deeper look into the voting data


### 2020-05-30

**prestonvanloon** 22:11
FYI: Goerli is currently stalled

**protolambda** 22:15
Timing is always perfect 🙃

**roninkaizen** 22:15
**alert**

BEST BLOCK
#2,789,501
LAST BLOCK
15 min ago

**roninkaizen** 22:15
goerli is stuck

**roninkaizen** 22:16
ah i see

**roninkaizen** 22:16
that was the last room i wanted to notify

**djrtwo** 22:16
Huh. Where does convo/coordination on georli generally happen?

**roninkaizen** 22:16
gitter

**djrtwo** 22:16
Thanks

**roninkaizen** 22:16
but concerning that both networks hang together

**roninkaizen** 22:17
i notified preston via gitter per mentioning

**djrtwo** 22:17
Wiitti chugging along! Just no new deposits..

Good stress test for eth2's eth1 infra

**prestonvanloon** 22:18
Join the chat in Görli Testnet/validators https://gitter.im/goerli/validators?utm_source=ios&utm_medium=link&utm_campaign=ios-share-link


### 2020-05-31

**donschoe** 15:56
does anyone know why participation rate is so low since yestarday?

**donschoe** 15:59
[attachment: Screenshot_2020-05-31_Ethereum_2_0_Beacon_Chain_Phase_0_Block_Chain_Explorer_-_Charts_-_beaconcha_in.png]

**benjaminion** 16:15
Validators 312 through 439 have been offline for 2 days. Probably all belong to one staker.

**benjaminion** 16:17
The drop in participation seems to correlate with when they all stopped attesting.

**benjaminion** 16:20
They account for 18% of validators.

**donschoe** 16:20
Mh, yeah just checked. It's my teku validator

**benjaminion** 16:22
Oh nose! You might want to update to latest master - it has some useful attestation and proposal fixes.

**donschoe** 16:22
Ok, I will do that. Do you want me to share the log anyways?

**benjaminion** 16:23
There's also a PR which fixes a file-handle leak. That killed Adrian's node yesterday. https://github.com/PegaSysEng/teku/pull/2013 I've been using this today, and it seems good. Not merged yet, though.

**benjaminion** 16:24
Yeah, if you can get the logs to <@!340345049063882753> it's probably worth it. Not much I can do with them 😂

**donschoe** 16:29
Ok happy sunday <@!340345049063882753> ^^

https://termbin.com/4z8y

**benjaminion** 16:32
(It's already Monday for Adrian 🤔)

**ajsutton** 20:38
<@!557201004060213248> Thanks.  Those were the block production errors fixed late last week with https://github.com/PegaSysEng/teku/pull/1998 Will trawl through for any other interesting problems to fix today as well.


### 2020-06-01

**wschwab** 06:22
The Witti README for Lighthouse says ti use the `faster-genesis` branch, but they just confirmed for me to use `master` - I submitted a PR updating the README: https://github.com/goerli/witti/pull/16

**protolambda** 09:28
Witti validator participation rate has dropped below 2/3 and the chain stopped finalizing. Investigating. Could just be external users that tried it for a while and then stopped without exiting validators. But could also be a crash somewhere, hmm

**benjaminion** 09:32
<@203220829473996800> See conversation above re <@557201004060213248>'s 128 Teku validators. They remain offline and account for a good fraction of the missing vote.

**protolambda** 09:35
That certainly is part of the problem. But now it went just further, below 2/3. So I'm wondering what changed

**benjaminion** 10:00
651++ are also recently offline. Graffiti is "terence".

**protolambda** 10:04
Think it's 3am for him. That will be a nice Monday morning 😬

**donschoe** 10:50
Sorry guys, I was half way through upgrading my Teku validators when I got distracted

**donschoe** 10:50
I'll finish that right now

**terence0083** 13:49
My validators are online now, and we just finalized. Sorry for getting everyone inactivity penalties. I’ll work on:
  * A better monitoring and alarm system for my local setup
  * when local validators go offline, I’ll get notified via text/call

**djrtwo** 13:52
All good

Entered into inactivity leak and no consensus split, right?

**djrtwo** 13:52
Good news

**djrtwo** 13:52
And vals had been previously slashed

**torfbolt** 14:19
Yep, all of mine are offline by now for reasons 😁 
Didn't bother yet to set up new ones

**donschoe** 14:21
So we restored finality but only to 75%

**donschoe** 14:21
That's a lot of offline validators after just 1 week

**torfbolt** 14:22
Btw, what's the high level plan for witti at the moment? Onboarding new clients or stress testing the current 3?

**benjaminion** 14:27
> That's a lot of offline validators after just 1 week
I'm still not seeing anything from 312-439... that's ~18% of the total validators.

**wschwab** 18:41
Is this normal for now (Lighthouse):
[attachment: light_bn_trouble.png]

**wschwab** 18:41
[attachment: light_val_trouble.png]

**djrtwo** 18:42
do you consistently have 0 peers?

**wschwab** 18:43
I think so? I haven't been monitoring, and it did seem to somehow sync the beacon chain, or am I reading the output in the top screenshot wrong?

**djrtwo** 18:44
It appears to me that you couldn't find any peers and instead ended up transitioning through hundreds of thousands of empty slots until all the validators were ejected from your local state

**djrtwo** 18:44
Just a guess. <@!361447803194441738> will probably be able to confirm

**djrtwo** 18:44
(this isn't normal and working through this and being able to recover from this strange edge case is important!)

**wschwab** 18:44
If so, is the prognosis to shut it off, kill the history, and restart?

**wschwab** 18:45
(Or should I keep it running in the name of science?)

**djrtwo** 18:45
Make sure to save the logs if you do

**djrtwo** 18:45
Our australian-based lighthouse friends are probably asleep right now so waiting until they hop back on would be good in the name of science

**wschwab** 18:46
Sure thing. I posted in their Discord too, probably hear back from them in their morning. Thanks for the help!

**djrtwo** 18:47
no problem! Thanks for running the software and for reporting issues! super important to share any problems at this phase


### 2020-06-02

**mpetrunic** 07:27
Who's node is `16Uiu2HAmK3aw5p4Uw7RYRFeUcL4u1pg3u6JN8MnyT5wRshNLvHqU`? Can someone check at least on what libp2p stack is it running

**pawandhananjay** 07:38
it's a lighthouse node

**handelaar2** 07:49
<@!557201004060213248> ?
[attachment: 2020-06-02_09-48-54.png]

**mpetrunic** 08:08
tnx

**mpetrunic** 08:10
~~<@!557201004060213248> is that lighthouse bootnode? How come it doesn't support noise? Does it serve rpc requests?~~ sorry for spam, seems like we were blacklisted, worked with new peer id 😄

**donschoe** 08:36
😉

**donschoe** 08:36
I run all kind of clients on that ip

**wschwab** 10:24
If I just fired up a validator, should I be expecting to wait in queue before publishing attestations every block?

**wschwab** 10:28
(I am right that a validator should be publishing attestations every block, no?)

**protolambda** 10:43
After deposit you have to wait for the deposit to be inserted in the eth2 chain, and then wait for activation. This may take a few hours

**protolambda** 10:44
And a validator attests every epoch, i.e. every 32 slots it is assigned participate in a random committee

**wschwab** 10:45
Aha, that clears things up for me. Thanks!

**notmcd** 13:26
What’s an useful amount of validators to run on the short lived multiclient testnets? I am currently running 6, but is there a benefit for you if I would run 100+?

**wschwab** 14:57
Just published a guide for validating on Witti using Nethermind for Goerli, and Lighthouse for Witti: https://medium.com/nethermind-eth/using-nethermind-to-run-a-validator-in-eth2-5c227653e197


### 2020-06-04

**tobiwo** 07:38
A short question out of curiosity (I kind of just started to dig into Eth2.0 😉): Did I get it right that beside Witti or the Prysm testnet, there will be an "official" eth2-testnet soon (based on spec 0.12.1)?

**torfbolt** 08:28
wohoo, my nimbus is synced up to head 🥳

**tersec** 08:47
<@!710132892197453824> https://github.com/goerli/witti/issues/17

**torfbolt** 13:49
<@203220829473996800> do you know the metrics url for nimbus for the eth2stats client? There's no docu yet for this in the repo..

**protolambda** 13:53
I'll look, 1 sec

**protolambda** 13:54
Hmm, I don't have the metrics configured for my previous schlesi nimbus node

**protolambda** 13:55
But nimbus should support it, although with less metrics gauges than prysm/teku/lighthouse

**protolambda** 13:56
quick search in their source says `BASE_METRICS_PORT=8008` and configurable with:
```
  --metrics \
  --metrics-address="127.0.0.1" \
  --metrics-port="some port here" \
```

**protolambda** 13:57
<@!645357884300853258> Hope that helps. It's awesome that you're pushing nimbus onto witti. I currently don't have time for that, but will join with a nimbus node later again for sure 🙂

**torfbolt** 14:12
help message says the same, but even with all those options set the port doesn't show up in `netstat -nlp`. <@449019668296892420> bug?

**arnetheduck** 14:15
the metrics sit behind an insecure http server, so they need to be enabled with an extra `make NIMFLAGS="-d:insecure" witti` during build (https://github.com/status-im/nim-beacon-chain#visualising-simulation-metrics)

**torfbolt** 14:54
<@449019668296892420> <@!386151184869752834> getting there, but it still fails because process_resident_memory_bytes is not explicitly declared as `TYPE gauge`. Better fix this in nimbus or in eth2stats?

**torfbolt** 14:55
eth2stats doesn't realize that the whole section is marked as `gauge`

**arnetheduck** 14:59
I'm not sure tbh - that would largely depend on what the prometheus specification says is correct - let me summon our metrics wizard <@456226577798135808>talpalaru

**stefantalpalaru** 15:05
It appears like this, on http://127.0.0.1:8008/metrics:
```text
# HELP process_info CPU and memory usage
# TYPE process_info gauge
process_virtual_memory_bytes 471379968.0
process_resident_memory_bytes 253702144.0
process_start_time_seconds 1591283054.55
process_cpu_seconds_total 22.41
process_max_fds 1024.0
process_open_fds 19.0
```

**stefantalpalaru** 15:08
"All lines for a given metric must be provided as one single group, with the optional HELP and TYPE lines first (in no particular order)." - https://prometheus.io/docs/instrumenting/exposition_formats/#grouping-and-sorting

**stefantalpalaru** 15:08
Are you assuming that those HELP and TYPE lines are mandatory?

**torfbolt** 15:09
For the other clients each of the metric fields has its own `HELP` and `TYPE` line.
I wouldn't say those are mandatory, but they are expected by the current eth2stats client

**stefantalpalaru** 15:10
OK.

**stefantalpalaru** 15:11
It would make my code more verbose, but it's doable on my side.

**protolambda** 15:11
https://github.com/Alethio/eth2stats-client/blob/9ebd46e2415c0e50b54c9eab504ec1bb31f33235/watcher/metrics/metrics.go#L85

This is what eth2stats client currently does for metrics extraction

**stefantalpalaru** 15:16
Do you have the exact error produced by that for our metrics?

**stefantalpalaru** 15:21
Found `TextToMetricFamilies()`: https://github.com/prometheus/common/blob/df021da9b3f7560c0f38880d5817e9db13f63fdd/expfmt/text_parse.go#L100

**torfbolt** 15:24
The error I'm getting is this one:
https://github.com/Alethio/eth2stats-client/blob/9ebd46e2415c0e50b54c9eab504ec1bb31f33235/watcher/metrics/metrics.go#L101

**stefantalpalaru** 15:27
Any idea where `GetGauge()` is coming from?

**stefantalpalaru** 15:34
The default type for a sample that doesn't match a "# TYPE" comment in a metric family seems to be `dto.MetricType_UNTYPED`

**arnetheduck** 16:53
so looking at the prom docs, it looks like putting multiple metrics without a type line each is valid: https://github.com/prometheus/docs/blob/master/content/docs/instrumenting/exposition_formats.md#text-format-example

**alex.g.t** 17:19
it may be the prometheus library that we are using to extract the data , it s quite picky, and a gauge type is expected

**alex.g.t** 17:19
will try and look at it later tonight as well

**alex.g.t** 17:20
> The default type for a sample that doesn't match a "# TYPE" comment in a metric family seems to be `dto.MetricType_UNTYPED`
<@519657611394547732>  GetGauge is from a prometheus parsing lib

**stefantalpalaru** 17:22
So is `GetUntyped()` ;-)

**alex.g.t** 17:27
yeah, which would then make it fail for prysm and teku :)))

**alex.g.t** 17:27
i could make it try untyped if it fails gauge

**alex.g.t** 17:27
but sooo fugly 🙂

**torfbolt** 18:32
Yes, making it typed identically for all clients sounds cleaner imo

**arnetheduck** 18:56
just by looking at that example from spec, I'd assume it's stateful and uses whatever type it last saw?

**jonny.derp** 19:22
Should next_fork_version on Witti be 113?  If so, I'm  seeing a node with the correct fork_digest and next_fork_epoch, but the wrong next_fork_version.  Does anyone recognize this node? 

I am omitting your ip, but this is the info i have

```json
[
    {
        "node_id": "9262472bf7063668ac1fc20dc3db9027abbddba4bb0f6fb29d1588e24954ecf4",
        "next_fork_version": 0,
        "next_fork_epoch": 18446744073709552000,
        "fork_digest": "f6775d07",
        "tcp4": 13000,
        "udp4": 12000,
        "subnet_ids": [14],
        "seq_no": 2140,
        "city": "Madrid",
        "country": "Spain"
    }
]
```

**protolambda** 19:25
Witti is small, the only user in spain on eth2stats is "Agusx1211 🐙" running Prysm

**jonny.derp** 19:26
hmm ... is it tracking the head?

**protolambda** 19:26
Client version says: "Prysm/Git commit: {STABLE_GIT_COMMIT}. Built at: 2020-06-03T16:47:23Z"  - looks like git was not available during the build. But at least we've the build time

**protolambda** 19:27
Yes, it's tracking the head

**protolambda** 19:28
Question really is, do we have another user from spain? Eth2stats says it's running in madrid. Does that match your info?

**protolambda** 19:28
Nvm, can't read, yes it matches

**jonny.derp** 19:28
I can also tell you that this node is subscribed to subnet_id 14

**jonny.derp** 19:29
so it *seems* like a validating node with one validator attached

**protolambda** 19:30
Sounds right, Agus is likely validating, he has attestations in his attestation pool showing on eth2stats

**protolambda** 19:30
I tagged you in prysm discord, we can find just talk with Agus and see what prysm version is affected. I think it's an older bug

**jonny.derp** 19:34
ok thanks...i'll dbl check and see if i see other Madrid nodes.  BTW, it would make sense bc i see quite a few fork_id mismatches on topaz

**alex.g.t** 20:46
update eth2stats client to try extracting mem from untyped as well, did not have a chance to test it yet with lighthouse

**butta** 21:21
<https://goerli.etherscan.io/tx/0xa2784acaf5fdcf8cb1e9fe4d416d84a23aa5ff37677846f2a4bf1ce7f9bb1dd4>
<@!203220829473996800>  :^)

**butta** 21:21
*waiting*

**torfbolt** 21:28
<@!386151184869752834> looks like it's working, at least for prysm, lighthouse, nimbus & teku

**protolambda** 21:32
Cool, was about to make one for Topaz <@!97774605351010304>

**protolambda** 21:32
Do we know who owns that validator? It would be nice if we can learn how they ended up making the bad deposit, and fix whatever tool they used

**protolambda** 21:33
*not make a deposit, but sign other operations

**protolambda** 21:33
For witti, before we get the bad validator slashed, it would be fun to try and make an attestation using it

**protolambda** 21:35
Also, not to take away the fun, but Milagro BLS, through the python bindings at least, accepts the signature

**protolambda** 21:36
So what's left is: checking teku BLS, and possibly Nimbus. And there is always a chance that a client has an edge case for this special BLS point, and splits off not due to BLS

**butta** 21:38
> Do we know who owns that validator? It would be nice if we can learn how they ended up making the bad deposit, and fix whatever tool they used
<@203220829473996800>  i wish, maybe if this gets public 🙉

**terence0083** 21:53
I have a malicious proposer branch. Let me know If anyone is keen to slash my validators. https://github.com/prysmaticlabs/prysm/pull/6056


### 2020-06-05

**butta** 04:41
<@203220829473996800> https://witti.beaconcha.in/validator/c00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000#pills-attestations


### 2020-06-06

**benjaminion** 07:48
<@!203220829473996800> can confirm that Teku considers valid any message with signature and pubkey being the points at infinity in the respective subgroups. I can't find anything in the IETF draft that covers this case, and the math checks out, so I'm assuming this makes sense. There doesn't seem to have been a fork on Witti, and the validator has been inducted, so it looks like Teku, LH and Prysm all agree about this.

**butta** 08:54
witti.beaconcha.in is currently down, might take a bit :p

**p_bitfly** 17:45
hm both our prysm witti nodes are unable to find any peers

**p_bitfly** 17:45
which is why the explorer is currently not syncing

**p_bitfly** 17:46
```
prysm-node-witti    | time="2020-06-06 17:45:31" level=info msg="Waiting for enough suitable peers before syncing" prefix=initial-sync required=1 suitable=0
prysm-node-witti    | time="2020-06-06 17:45:36" level=info msg="Waiting for enough suitable peers before syncing" prefix=initial-sync required=1 suitable=0
prysm-node-witti    | time="2020-06-06 17:45:41" level=info msg="Waiting for enough suitable peers before syncing" prefix=initial-sync required=1 suitable=0
```

**protolambda** 18:21
<@!471975503859810316> Hmm, if you can save the latest logs before trying a restart that would be nice

**butta** 21:42
just before the explorer went down, teku client didn't propose any blocks for a while. Is anyone running one except <@!573787335796326400>  ?
[attachment: firefox_2020-06-06_23-41-15.png]

**ajsutton** 21:45
I’m running three teku nodes. There was a period around 2am UTC where witti went 40 epochs without finalising. We’re still working to avoid memory growth during nonfinalisation. Two of my nodes struggled, one restarted a couple of times before finality was restored and they went back to normal.

**ajsutton** 21:45
The third node is on my recent code and sailed through without an issue which Is nice

**ajsutton** 21:46
[attachment: image0.jpg]

**benjaminion** 21:47
I changed my graffiti, so I don't show up there... I'll check my logs in the morning. Late here now. I know that Afri's Teku validators have been down for a week now.

**ajsutton** 21:48
Validators 53 to 62 are mine which is the box that restarted a few times.


### 2020-06-07

**nishant0** 01:55
<@!471975503859810316> which Prysm commit version are you running ?

**nishant0** 01:56
a few important fixes have gone in, which will help with syncing

**p_bitfly** 08:39
Latest witti Tag

**philcares** 09:10
Is Witti doing fine? witti.beaconcha.in is still down..

**nishant0** 09:35
<@!471975503859810316> can you try pulling again ?

**nishant0** 09:35
i just pushed up the latest witti images for docker

**p_bitfly** 12:24
just pulled the latest image

**p_bitfly** 12:24
hope it will recover now

**p_bitfly** 12:36
still no luck:
```
prysm-node-witti    | time="2020-06-07 12:35:41" level=info msg="Waiting for enough suitable peers before syncing" prefix=initial-sync required=1 suitable=0
prysm-node-witti    | time="2020-06-07 12:35:46" level=info msg="Waiting for enough suitable peers before syncing" prefix=initial-sync required=1 suitable=0
prysm-node-witti    | time="2020-06-07 12:35:51" level=info msg="Waiting for enough suitable peers before syncing" prefix=initial-sync required=1 suitable=0
prysm-node-witti    | time="2020-06-07 12:35:56" level=info msg="Waiting for enough suitable peers before syncing" prefix=initial-sync required=1 suitable=0
```

**p_bitfly** 12:37
are there any new bootnodes we can try?

**protolambda** 12:41
One minute, I'll fetch some ENRs of my nodes

**protolambda** 12:44
```
enr:-LK4QPbsOiAmcMj597EDdwsK3mzfp6T_4-buY_56tjW_1wDYNZNSfCIikq8-MzW7QXjy12PKjwargjcIoXzp-LqZJLkBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpD2d10HAAABE___________gmlkgnY0gmlwhBLoSU2Jc2VjcDI1NmsxoQP3p87WcSVYYkpIc-SeyW1U0m1XRq5eCdBuScVKQz4dxYN0Y3CCIyiDdWRwgiMo
```
Here's the ENR of my lighthouse node, try that <@!471975503859810316>

**protolambda** 12:46
And here's a prysm ENR:
```
enr:-LK4QAoo5zY6KhwOcN3i9FdqRKSHTequFoZmK8Y8qW_TETLuXWTJmxCBrNnJPZnjHfQoVOivoK8ZuqOi2sFJ1MbPuVEgh2F0dG5ldHOIAAJQoBUCAACEZXRoMpD2d10HAAABE___________gmlkgnY0gmlwhDbOGrWJc2VjcDI1NmsxoQKTY17G8q4cx7jBuHSq-2Q6Kbb4qu5S3_8gaU6IKJLT54N0Y3CCIyiDdWRwgiMo
```

**nishant0** 12:48
It might be that your bootnodes are down, probably best to a few new ones

**p_bitfly** 13:01
thanks <@!203220829473996800> I have added them as bootstrap nodes

**p_bitfly** 13:11
hm, removed the --dev flag in prysm and now it works again

**nishant0** 13:24
odd

**nishant0** 13:25
see no reason why `dev` should cause any issues with peering

**butta** 18:46
<https://witti.beaconcha.in/>
back up btw


### 2020-06-08

**donschoe** 08:53
> I changed my graffiti, so I don't show up there... I'll check my logs in the morning. Late here now. I know that Afri's Teku validators have been down for a week now.
<@!573787335796326400> nooo... I restarted them last week. They must have crashed again.

**donschoe** 08:53
Sorry was out for the weekend. Let me check the logs.

**donschoe** 08:54
Indeed ...

**donschoe** 08:54
```
05:23:30.113 FATAL - PLEASE FIX OR REPORT | Unexpected exception thrown for nioEventLoopGroup-3-12 io.netty.channel.ExtendedClosedChannelException (See log file for full stack trace)
```

**ajsutton** 09:07
That one isn’t actually fatal (log level reduced and I’m hunting it down to get rid of it). There was a period of ninfinalisation over the weekend though so I suspect you’ll find an out of memory error in there which really was fatal.

**benjaminion** 09:10
<@557201004060213248> - is 357 one of yours? Apparently it hasn't made any attestations since 30 May. The whole block 312 - 439 is the same.

**donschoe** 09:11
yes, those are all mine.

**donschoe** 09:12
I restarted them on June 1st but apparently they were still not fixed

**donschoe** 09:12
I'm just about to pull latest master and try again

**donschoe** 09:27
wow my validator has 208 peers on witti

**protolambda** 11:52
Witti is having small problems. It looks like there is no split, but the latency is high, and there are many small forks and reorgs

**protolambda** 11:52
[attachment: unknown.png]

**protolambda** 11:53
On the left: state table (incl skip slots) see how block-root stays the same sometimes (= skip slot) and even reverts back to an older one a few times (= parallel fork)

**protolambda** 11:53
I've been indexing the Witti chain for analysis/charts, will share those later this week.

**p_bitfly** 12:57
our prysm witti node went out of sync:
```
prysm-node-witti    | time="2020-06-08 11:58:00" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 11:58:15" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 11:58:30" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 11:58:45" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 11:59:00" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 11:59:15" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 11:59:30" level=warning msg="eth1 client is not syncing" prefix=powchain
```

**p_bitfly** 12:58
also after restarting it is unable to find any peers

**protolambda** 12:59
The eth1 client warning is because Goerli had some issues. Not sure why that would make prysm stop syncing eth2 though

**p_bitfly** 12:59
looks like the prysm goerli node is out of sync or the goerli issues do affect the eth2 chain

**p_bitfly** 12:59
those are our last log messages when the node went out of sync:
```
prysm-node-witti    | time="2020-06-08 09:28:12" level=info msg="Finished applying state transition" attestations=6 attesterSlashings=0 deposits=0 prefix=blockchain proposerSlashings=0 voluntaryExits=0
prysm-node-witti    | time="2020-06-08 09:28:16" level=info msg="Peer disconnected" active=0 peer=16Uiu2HAkxVKcqXfKLjSccKrxzrhgiRYLDq5FwtHUgF42gFtZ6U98 prefix=p2p
prysm-node-witti    | time="2020-06-08 09:28:16" level=info msg="Verified and saved pending attestations to pool" blockRoot=28bc55ad6713 pendingAttsCount=8 prefix=sync
prysm-node-witti    | time="2020-06-08 09:50:30" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 09:50:45" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 09:51:00" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 09:51:15" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 09:51:30" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 09:51:45" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 09:52:00" level=warning msg="eth1 client is not syncing" prefix=powchain
prysm-node-witti    | time="2020-06-08 09:52:15" level=warning msg="eth1 client is not syncing" prefix=powchain
```

**butta** 14:03
<@!203220829473996800>  witti should be working again 😄

**arnetheduck** 16:09
is anyone scraping witti peers btw and compiling page with their ENR records btw?

**arnetheduck** 16:10
also, how's everyone dealing with `noise` vs `secio`? both or just one?

**protolambda** 16:24
<@!604062686623432740> is doing scraping

**protolambda** 16:25
And for noise vs secio you should ask in the <#646778960830660623> channel, I'm not 100% sure about latest client approaches there

**jonny.derp** 16:40
> is anyone scraping witti peers btw and compiling page with their ENR records btw?
<@449019668296892420> 

Do u need a list of enrs?

**arnetheduck** 16:42
I'm a bit interested in a live list of peers on the network, what versions they're on etc - if I have a list I can filter peers I'd like to test connecting to, more easily

**protolambda** 16:43
For a quick look, the lighthouse API has a neat peerstore dump API endpoint

**protolambda** 16:43
I'll get you a list, should cover most of witti, but not all, unlike scraping

**protolambda** 16:45
<@!449019668296892420> https://gist.github.com/protolambda/ebdd737ad491e3ff43c374f4795126cb

**jonny.derp** 16:51
> I'm a bit interested in a live list of peers on the network, what versions they're on etc - if I have a list I can filter peers I'd like to test connecting to, more easily
<@449019668296892420> 

I'll DM u a list from the last crawl I did

**jonny.derp** 16:58
> wow my validator has 208 peers on witti
<@!557201004060213248> do u mind sharing the peerstore for this?  i'm curious if they are all witti nodes

**butta** 17:02
<@203220829473996800> i thought the client implementation (prysm,teku..) are not public?

**protolambda** 17:15
the libp2p identify protocol is active currently, I think we should disable it for privacy though

**jonny.derp** 17:18
> <@!449019668296892420> https://gist.github.com/protolambda/ebdd737ad491e3ff43c374f4795126cb
<@!203220829473996800> i'm seeing peers with a head slot in the 60,000 range.  They don't have the "Sync_Status":"Behind" or "Synced" property...instead it is "Advanced".  Does this mean they have a different fork-digest?

**protolambda** 17:18
You need to ask <@!498009160982724610> about the exact meaning of those peerstore fields

**protolambda** 17:20
It's probably just older sync info that stuck around after a sync, while the node moved on

**jonny.derp** 17:24
> It's probably just older sync info that stuck around after a sync, while the node moved on
<@!203220829473996800> im too dumb to understand those words

**jonny.derp** 17:24
However in the lh code i see this:

```
    /// The peer has greater knowledge about the canonical chain than we do.
    Advanced { info: SyncInfo },
```

**jonny.derp** 17:39
> It's probably just older sync info that stuck around after a sync, while the node moved on
<@!203220829473996800> 

so if what u are saying is true, then these peer counts could be inflated by nodes that are no longer online and only lazily removed

**protolambda** 17:58
No what I'm saying is that at some point the peer may have synced from my lighthouse node, or my node synced from them, and it never removed that knowledge from the peerstore after the sync.

**protolambda** 17:58
Best guess though, I'm not familiar with this peerstore approach of Age


### 2020-06-09

**agemanning** 03:05
> <@!203220829473996800> i'm seeing peers with a head slot in the 60,000 range.  They don't have the "Sync_Status":"Behind" or "Synced" property...instead it is "Advanced".  Does this mean they have a different fork-digest?
<@!604062686623432740> 
This is a really interesting edge case and I'd like to see logs if you have any. That state is reserved for when we connect to a peer and they claim to be further ahead in the chain than we are. We therefore would try to sync from them. If they are lying, at some point we will identify it and boot them

**agemanning** 03:05
If they are lingering then the logs I'd be very interested in

**jonny.derp** 03:45
> If they are lingering then the logs I'd be very interested in
<@498009160982724610> 

@proto should have the the logs.  I was just trying to divine what I could from the gist of the peerstore that he published.  Did u see that?

**agemanning** 06:19
Yeah just had a look. It seems those peers are on a different chain. I'm not sure how they are possibly being classified as AHEAD, with the other peers being synced. If <@203220829473996800> has some debug logs for that node, it would be handy to see what's going on.

**agemanning** 06:20
Also, does anyone own or know of these peers in the DHT (so either Witti or topaz or probably any DHT) : 
```
 0xc9e7..43f4, 95.217.18.248:30000
 0x4b3b..ee3d, 217.155.195.176:9000
 0x64d8..2798, 37.24.95.197:9500
 0x8bb1..e478, 54.80.145.124:30303
 0x0d31..e5c1, 167.172.123.76:9000
```

**benjaminion** 07:29
One of those may or may not be my IP address 😉 Teku on Witti node + validator.

**agemanning** 08:15
Oh ok awesome. If that's the case, then Teku's discv5 has a small bug. It sends Nodes responses with a total greater than 5 (which shouldn't happen)

**benjaminion** 09:35
Thanks, Age - we'll look into it.

**donschoe** 09:49
> <@!557201004060213248> do u mind sharing the peerstore for this?  i'm curious if they are all witti nodes
<@!604062686623432740> https://gist.github.com/q9f/8b7486d562fadefb2c35c9cdcd417395

**donschoe** 09:49
It's only 95 since I restarted the node yesterday

**protolambda** 10:02
<@!498009160982724610> extracted logs and sent on telegram, hope you can figure out the peerstore thing

**agemanning** 10:02
Perfect. Thank you!

**tersec** 10:32
What's the launch timeline for Altona?

**donschoe** 10:50
Well, I'd carefully say two weeks max if clients are ready.

**donschoe** 10:51
We could try booting a new testnet next week if teku and lighthouse are ready. What's the Nimbus status?

**donschoe** 10:58
This time we could try to launch four genesis clients.

**donschoe** 10:58
I wish we could meet in person somewhere to make that happen.

**tersec** 11:21
Well, that's part of why I ask

**tersec** 11:21
https://github.com/status-im/nim-beacon-chain/pull/1149 is current status

**tersec** 11:22
short version, I need to implement the changes in attestation subnets, "we" (I'm not implementing it) need to finish gossipsub 1.1, and that should be mostly it, at least to get the same point we are for .11.3

**tersec** 11:23
It passes all EF spec tests

**tersec** 11:23
https://github.com/status-im/nim-beacon-chain/issues/1147 shows status of GossipSub 1.1

**protolambda** 11:24
<@!654267572107083777> including the new rewards/penalties tests?

**tersec** 11:24
<@!203220829473996800> yes

**tersec** 11:27
ah, nice, https://github.com/goerli/witti/issues/17 lists it now

**donschoe** 11:28
magic 🧙

**tersec** 11:33
<@!203220829473996800> 2 or 3 months ago, after enough instances of just not noticing new tests, as we had a sort of whitelisted-test setup, I set up all the test fixtures to scan for all tests and run them. Initially some tests needed to be skipped, but the last few spec versions it's totally automatic that it scans the test directories and runs all the EF spec tests

**benjaminion** 11:51
Yeah, we did exactly the same, only a little more recently 😉. Teku now passing all ref tests on our v0.12 branch 🎉

**benjaminion** 11:51
(just don't mention ssz-generic... 😂)

**protolambda** 11:52
ssz generic isn't pretty yes, the problem is that we don't have a format to support arbitrary SSZ types

**tersec** 11:52
Well, not least of which is some of those types aren't used in the protocol

**tersec** 11:52
for phase 0, so I'm not sure why it'd be interesting to test them

**protolambda** 11:53
To cover invalid containers better I started a new repo that mixes together edge case definitions. Things like shuffled variable elements (With correct offsets, but shuffling is illegal) that the fuzzer likely won't reach

**protolambda** 13:53
target-attestating stake of 100.000 slots (well, almost, Witti is at 97k slots)
[attachment: witti100kstake_curr.png]


### 2020-06-10

**ajsutton** 01:50
Looks like the only thing left for Teku on v0.12 is to implement the stricter checks for rpc size limits and accept rpc error responses as bytes not strings.  I don't think either would cause incompatibilities - we'd just accept more messages than we should (probably reject them later in processing) and potentially record a bunch of gibberish error reasons in logs but Java is very forgiving when reading UTF-8.

**djrtwo** 02:28
Nice @adrian
Makes sense. Have yall run any internal nets or simulations with the v0.12 branch?

**nishant0** 02:32
nice, Is this all already merged onto your master branch ? <@!340345049063882753>

**ajsutton** 02:37
It's on the 0.12.1-integration branch currently. Passes the reference tests but we haven't done any serious testing on it yet.  The key networking changes for compatibility with other clients has only just landed recently (naming of attestation topics and potentially a couple of other bits).

**nishant0** 02:46
ok great thanks, will try that branch out for v0.12 then.

**nishant0** 02:47
also just to clarify this log 
```
10:45:36.456 INFO  - Minimum genesis time reached
```
does it mean we already have the final genesis state ?

**ajsutton** 06:45
I missed that last question here and wound up answering on a different discord...  But for the record no that means we found an ETH1 block that satisfied the minimum genesis time condition.  We still need to meet the mininum validators condition.  I've put up a PR to clarify the message.

**butta** 11:07
https://witti.beaconcha.in/validators/eth1deposits

**butta** 11:08
eth1 deposits / eth2 received added

**butta** 13:31
<@!471975503859810316> 
sneak peek: https://eth2.ethernodes.org/

**protolambda** 13:51
Great work 🙂

**ajsutton** 19:31
<@!97774605351010304> Is there anything I can do to help it identify Teku nodes?

**butta** 19:37
only <@!471975503859810316> knows 😅

**ryg9705** 20:20
Love that one guy is staking on a dialup connection on Topaz. 😄


### 2020-06-11

**jonny.derp** 00:16
<@!557201004060213248> is `16Uiu2HAmK3aw5p4Uw7RYRFeUcL4u1pg3u6JN8MnyT5wRshNLvHqU` one of your nodes?

**jonny.derp** 00:17
<@!557201004060213248> maybe i can DM u on telegram.  i have an odd request

**wschwab** 07:36
Do we know what the timeline for Altona is looking like?

**tobiwo** 08:52
I think it's like Blizzard: It's done when it's done 😉 , referring to the fact that client-teams implementing eth2 specs version 0.12.1 currently.

**jgm** 08:53
You can keep track of the progress at https://github.com/goerli/witti/issues/17

**donschoe** 09:39
is there an easy way to find out my validator indices?

**paulhauner** 09:41
We have the `validator/duties` endpoint, but I'm not sure if it's "easy" (i.e., one-liner `curl` command):

https://lighthouse-book.sigmaprime.io/http/validator.html#validatorduties

**paulhauner** 09:42
The standard API has a nice method IIRC, but we don't have it implemented yet 😦

**donschoe** 09:43
aha. well that should do


### 2020-06-12

**.paulharris** 02:28
the post `/beacon/validators` on teku responds with the validator index, and i believe lighthouse is basically the same, so have a look at https://lighthouse-book.sigmaprime.io/http/beacon.html#beaconvalidators <@!557201004060213248>


### 2020-06-13

**yushao13141651** 10:27
When will the nodes of the beacon chain officially start running? Who knows the answer? Thank you

**ajsutton** 23:54
We've lost finalization on witti.  Looks like a sharp step down in participation so if you're running a lot of validator would be good to check they aren't having issues.


### 2020-06-14

**yushao13141651** 01:54
When will the nodes of the beacon chain officially start running? Who knows the answer? Thank you

**djrtwo** 02:08
Are we seeing all three clients in proposer graffiti?

**nishant0** 02:10
https://witti.beaconcha.in/charts/participation_rate
seems like a 10% drop-off in participation

**nishant0** 02:15
I am seeing lighthouse and prysm in the graffiti, havent been able to find for teku though

**nishant0** 02:15
ok nvm , just saw teku

**nishant0** 02:15
seems like someone with a large amount of validators went offline

**djrtwo** 02:54
Im okay with just watching  and seeing what happens

**djrtwo** 03:19
Kind of want to see the network heal through leaked deposits but also kind of expecting sme clients to have menory growth isues

**ajsutton** 03:19
Teku will last a bit longer as it can drop states now but it’s still going to increase memory requirements so will eventually be doomed.

**djrtwo** 03:23
Think lighthouse mem remains constant during  a leak. Not sure about prysm

This is probably worth an information exchange

**paulhauner** 03:27
Our memory will grow slightly as we hold the unfinalized DAG in memory. However, we only store a few hundred bytes per block (nothing for skip slot). It should take more than a year to get to a GB.

**djrtwo** 03:27
Ah, right forgot about forkchoice

**prestonvanloon** 03:41
Prysm should be ok for a long period of no finality, the biggest side effect is excessive state storage on disk

**terence0083** 03:45
Prysm is the same as lh. With proto array fork choice, we'll gain a few KB on per block level. Other than that, everything is capped

**donschoe** 09:43
would be nice to see inactive validators to be kicked out. we had some right after genesis, when would we start seeing this? after 28 days?

**nishant0** 09:44
it would take a while, the threshold to kick them out would be 16 ETH, which will take much longer without 
inactivity leak penalties

**donschoe** 09:44
uh

**nishant0** 09:45
yeah those guys will be around for a few months lol

**butta** 09:53
are we going to test hardfork coordinations on phase0 testnets?

**handelaar2** 10:58
It seems to be the teku node of this eth1-address: https://witti.beaconcha.in/validators/eth1deposits?q=0xeef4aB970751CA4F315FB1D9c61729949aBD29E7 (or at least a major "contributor")

**handelaar2** 11:09
<@!557201004060213248> You sent over 12000 eth to the above address: https://goerli.etherscan.io/tx/0xaf8b965aa5cadf19e5182ffa4da711dd90a1e2ba6b2bead703147553cb93f49e

**handelaar2** 11:10
(maybe you remember who it was)

**benjaminion** 15:59
Hey, anyone having trouble with stack overflow on Teku during this period of non-finalisation, the quickest workaround is to increase the Java stack size (something like `JAVA_OPTS=-Xss8m` should be plenty). I've got a proper fix in the pipeline (https://github.com/PegaSysEng/teku/pull/2145) but want to test it out for a while before committing.

**protolambda** 16:16
<@!573787335796326400> you can/should likely keep get-ancestor optimized for getting the ancestor of a recent block, but for a worst-case of looking tens of thousands of blocks back, you can optimize it using proto-array forkchoice: it's an array with insertion order, so you can binary search it by slot attribute, with the exception that pivot points may not be canonical, in which case you've to look for another pivot. Checking if it's canonical is O(1), since each node references the head, which you already have. So you can find the ancestor for a given slot (or most recent if the slot is empty) in `O(log(n))` (ignoring pivot misses, but oh well, if that becomes a problem you can add a "lowest seen slot" attribute to each proto-array node to speed things up).

**benjaminion** 16:19
Thanks, <@!203220829473996800> - I was sure there'd be a better method. I'll pass this on to those responsible for this bit of code: I'm just hacking enough to keep us running for now 😂

**protolambda** 16:20
Yes, makes sense, and in the regular case of looking up a recent block it's the better approach. It's only with crazy long non-finality when the nice things start to break

**ajsutton** 21:04
The good news though - last time we ran out of memory before we got to this issue. 🙂

**paulhauner** 21:12
<@203220829473996800> Regarding that optimisation, I’m not sure the O(1) lookup to determine the link between ancestor/descendant works since get_ancestor deals with descendants that are not necessarily the canonical head.

**protolambda** 21:13
Oh good point, forgot about that 😦

**protolambda** 21:13
But adding the "lowest seen slot" attribute to each node would work around that

**protolambda** 21:14
basically put the `max(last_node.lowest_seen_slot, new_block.slot)` in each node you append

**paulhauner** 21:14
For get_ancestor we use the proto_array to do a simple parent-by-parent search backwards. Since you’re just skipping around an array by index it’s quite fast.

**protolambda** 21:14
then binary search with lowest-seen

**paulhauner** 21:15
> basically put the `max(last_node.lowest_seen_slot, new_block.slot)` in each node you append
<@203220829473996800>  hmm still not convinced. What if you have three heads that all come from the same finalised checkpoint.

**paulhauner** 21:15
And one that doesn’t <— ignore that

**protolambda** 21:16
at worst the fragmentation could cause the lowest-seen to not be distributed nicely, making search slower

**paulhauner** 21:16
I can’t think of the exact scenario to break that, but it just doesn’t feel right that you can link block to arbitrary ancestor using only two slot values.

**protolambda** 21:19
Ok, alternative optimization idea: every N slots, reference the node at the start of the interval. And have every interval reference the previous interval. That way you can speed up traversal from head by approx. N times.

**protolambda** 21:20
Idk, it's not too difficult to trade memory for cpu here. Just not doing it recursively to avoid stack frames is a good start.

**benjaminion** 21:21
Skiplists are cool 🙂

**protolambda** 21:22
The idea is a lot like a skip list yes, except just one direction, and forking the other direction.

**paulhauner** 21:22
Yeah we built a stateful iterator that doesn’t use recursion.

**protolambda** 21:24
Great. And compared to the beacon state transition, it probably takes several 10s of thousands of slots in forkchoice for iteration to start become noticeable (in Rust at least)

**protolambda** 21:32
Hmm, paul is right about the binary search, lowest-seen breaks when forks are inserted with delays. Order of insertion is preserved, but not over all forks. So skip-lists it is if it ever becomes a real problem. Or just iterate in-place instead of recursion, should be fine

**protolambda** 21:44
Also, if you've the state of the block you are getting the ancestor for ready anyway, you get to just read it from the block-roots, good for 8,192 slots (=~27 hours)

**paulhauner** 21:45
IIRC there’s only one case where you don’t already feasibly have the state on hand


### 2020-06-15

**arnetheduck** 06:41
we've removed recursion as well, early on - we have a pretty aggressive recursion limit in place since these tend to happen in edge cases only otherwise (like long lack of finalization) - it served us well to remove these - but when replacing with iteration, we also added an iteration limit to guard against excessivly long iterations (ie longer than a few weeks of slots, because these should "never" happen since the chain will finalize or die trying after a few weeks

**benjaminion** 06:51
All this hate against recursion doesn't bode well for my beacon-chain-in-Haskell side project 😂 (But I'd hope the compiler would spot the tail-recursion in this case and not trouble the stack with it...)

**paulhauner** 06:52
> All this hate against recursion doesn't bode well for my beacon-chain-in-Haskell side project 😂 (But I'd hope the compiler would spot the tail-recursion in this case and not trouble the stack with it...)
<@!573787335796326400> <@!602753420033785856> and I have dreams of a CBC-Haskell implementation post-eth2

**paulhauner** 06:53
perhaps we can team up and make something *truly* academic

**paulhauner** 06:54
(i.e., not going to be used)

**paulhauner** 06:55
(no offence if you were gunning for lead client with that Haskell impl 😧)

**sproul** 06:55
I actually want to write it in F* now 😉

**paulhauner** 06:55
hmm.. we're gonna have to take this offline

**arnetheduck** 08:49
I'm in on the haskell angle!

**arnetheduck** 08:50
aaah, the freedom of writing something that will never have to face reality

**donschoe** 12:38
Do we know why so many epochs have 0% participation?
[attachment: Screenshot_2020-06-15_Ethereum_2_0_Beacon_Chain_Phase_0_Block_Chain_Explorer_-_Epochs_-_beaconcha_in.png]

**donschoe** 12:43
> <@!557201004060213248> You sent over 12000 eth to the above address: https://goerli.etherscan.io/tx/0xaf8b965aa5cadf19e5182ffa4da711dd90a1e2ba6b2bead703147553cb93f49e
<@!219523277163331586> that's my address fortunately. Sorry, I was out for the weekend. Just checking everything.

**donschoe** 12:44
was there any split?

**donschoe** 12:44
my pryms bootnode has 0 peers and my teku node has 2

**donschoe** 12:45
whereas my lighthouse bootnode has 82

**donschoe** 12:46
I can no longer shutdown prysm without any panic

**nishant0** 12:52
dont think so

**nishant0** 12:52
https://witti.beaconcha.in/blocks

**nishant0** 12:52
I see prysm,lighthouse,teku blocks in there

**nishant0** 12:52
but there was a very large drop in participation

**nishant0** 12:52
not sure what happened there, it dropped from 75% to 25%

**nishant0** 12:53
it just seems like a lot of validators are offline 
https://witti.beaconcha.in/vis

**donschoe** 13:01
> not sure what happened there, it dropped from 75% to 25%
<@!476250636548308992> when?

**nishant0** 13:02
https://witti.beaconcha.in/charts/participation_rate

**nishant0** 13:02
mostly the last day

**handelaar2** 13:05
<@!557201004060213248> all your 356 validators are offline. That is 38% of the total  https://witti.beaconcha.in/validators/eth1deposits?q=0xeef4aB970751CA4F315FB1D9c61729949aBD29E7

**donschoe** 13:06
But I'm not the only one running validators. Why does it drop to 0?

**handelaar2** 13:06
The rest may be ripple effect because lack of finality (memory issues, people switching to onyx, etcetera)

**nishant0** 13:11
it cycles between 0 - 60 % ,

**nishant0** 13:13
after it goes below a certain threshold the majority of proposers miss their slot to propose, which makes it worse, probably why we see such a varied participation rate

**donschoe** 13:14
Ok. My nodes are up again. It just takes another hour to resync.

**nishant0** 13:15
<@!557201004060213248> next time if you want a quick start for prysm nodes use this flag 
```
--unsafe-sync
```

**nishant0** 13:15
it starts the node from the previous head block , instead of the last finalized checkpoint

**donschoe** 13:24
ok

**djrtwo** 14:02
The 0% participation on some epochs but still having plenty of blocks with attestations is a surprising.
It's highly unlikely even with high latency that 100% of attestations can't get the ffg  "target" right.

I'm assuming the % shown in beaconcha.in is the FFG target (that's what makes sense to me), but if it is head vote, it's a bit more likely could could see 0% (lots of short range forks/late blocks) but even then, still unlikely

I don't have time to do investigation right now, but I would look at the attestations included in an epoch and see if that match to source/target/head of canonical chain at all.
Also let's ask <@!97774605351010304> to clarify what the epoch % is in the block explorer

**donschoe** 14:05
The following logs of my Prysm node indicate it's processing a long fork:

```
[2020-06-15 16:02:02]  INFO sync: Requesting parent block currentSlot=140819 parentRoot=20bde8349c3d
[2020-06-15 16:02:04]  INFO sync: Requesting parent block currentSlot=140818 parentRoot=8f25b6762efb
[2020-06-15 16:02:08]  INFO sync: Requesting parent block currentSlot=140817 parentRoot=5d0b28d74a84
[2020-06-15 16:02:12]  INFO sync: Requesting parent block currentSlot=140816 parentRoot=63d83b4c9131
[2020-06-15 16:02:16]  INFO sync: Requesting parent block currentSlot=140815 parentRoot=57e1395dad97
[2020-06-15 16:02:20]  INFO sync: Requesting parent block currentSlot=140812 parentRoot=17e303d820af
[2020-06-15 16:02:24]  INFO sync: Requesting parent block currentSlot=140808 parentRoot=bce842ad72db
[2020-06-15 16:02:28]  INFO sync: Requesting parent block currentSlot=140807 parentRoot=9b70094a9b77
[2020-06-15 16:02:32]  INFO sync: Requesting parent block currentSlot=140806 parentRoot=164ef5c34bde
[2020-06-15 16:02:36]  INFO sync: Requesting parent block currentSlot=140805 parentRoot=01b72a5c35a1
```

**donschoe** 14:05
My teku nodes are no longer able to sync the chain, they keep getting stuck:

```
16:02:48.359 INFO  - Sync Event  *** Current slot: 141014, Head slot: 140173, Connected peers: 19
16:03:00.347 INFO  - Sync Event  *** Current slot: 141015, Head slot: 140173, Connected peers: 20
16:03:12.350 INFO  - Sync Event  *** Current slot: 141016, Head slot: 140173, Connected peers: 20
16:03:24.346 INFO  - Sync Event  *** Current slot: 141017, Head slot: 140173, Connected peers: 20
16:03:36.355 INFO  - Sync Event  *** Current slot: 141018, Head slot: 140173, Connected peers: 20
16:03:48.345 INFO  - Sync Event  *** Current slot: 141019, Head slot: 140173, Connected peers: 20
16:04:00.358 INFO  - Sync Event  *** Current slot: 141020, Head slot: 140173, Connected peers: 20
16:04:12.358 INFO  - Sync Event  *** Current slot: 141021, Head slot: 140173, Connected peers: 20
16:04:24.353 INFO  - Sync Event  *** Current slot: 141022, Head slot: 140173, Connected peers: 20
16:04:36.349 INFO  - Sync Event  *** Current slot: 141023, Head slot: 140173, Connected peers: 20
16:04:48.346 INFO  - Sync Event  *** Current slot: 141024, Head slot: 140173, Connected peers: 20
16:05:00.345 INFO  - Sync Event  *** Current slot: 141025, Head slot: 140173, Connected peers: 20
16:05:12.345 INFO  - Sync Event  *** Current slot: 141026, Head slot: 140173, Connected peers: 17
```

**donschoe** 14:12
This blocks me from putting the teku validator back in service ... 🤔

**benjaminion** 14:21
Anything more detailed in the Teku log file? And did you up the stack limit for Java as mentioned above ☝️

**donschoe** 14:22
Just went through the logs but can't seem to find anything helpful

**donschoe** 14:22
It takes around 30 minutes to start the node.

**benjaminion** 14:24
Yes, Teku is finding this non-finalisation a bit challenging. My node is still going, but I've applied a stack size fix, and given it plenty of memory (currently at 5G). Restart is slow - I don't want to have to do that 😬

**donschoe** 14:24
```
2020-06-15 14:54:02.166+02:00 | main | INFO  | teku-status-log | Teku version: teku/v0.11.4-dev-e3319cbd/linux-x86_64/oracle_openjdk-java-11
2020-06-15 14:54:21.914+02:00 | main | INFO  | teku-status-log | Initializing storage
2020-06-15 15:19:26.865+02:00 | StorageUpdateChannel-0 | INFO  | teku-status-log | Storage initialization complete
```

**donschoe** 14:25
let me try to bump the stack limit

**butta** 14:26
> Also let's ask <@!97774605351010304> to clarify what the epoch % is in the block explorer
<@!291925846556540928>  i always thought that this is the ratio between proposed/missed. Looks like i was wrong (or the prysm api returns wrong data)

**benjaminion** 14:26
`JAVA_OPTS=-Xss8m` was ok for me.

**benjaminion** 14:30
Also, <@557201004060213248> - if you're not up to date with the latest whatever-we're-now-calling-master it's worth fetching for recent improvements.

**donschoe** 14:33
I am on the latest master. did you rename it to main?

**djrtwo** 14:34
>  i always thought that this is the ratio between proposed/missed
so is it supposed to have to do with proposals or attestations included?

**benjaminion** 14:37
> did you rename it to main?
Not yet. I'm about to merge a fix for the stack overflow issue, but CI is going to take 10 mins or so.

**benjaminion** 14:47
Right, the fix is in (master branch).

**donschoe** 14:50
here's my teku log <@!573787335796326400> https://termbin.com/nygd

**donschoe** 15:24
So we are back at 59%

**donschoe** 15:24
Once my teku nodes are back, we should have finality

**torfbolt** 15:30
My prysm node doesn't find any peers at all, are the bootnodes in the witti repo still valid?

**handelaar2** 15:41
<@!645357884300853258> Otherwise try this one. It is one that Nishant once proposed: `--bootstrap-node=enr:-Ku4QAGwOT9StqmwI5LHaIymIO4ooFKfNkEjWa0f1P8OsElgBh2Ijb-GrD_-b9W4kcPFcwmHQEy5RncqXNqdpVo1heoBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpAAAAAAAAAAAP__________gmlkgnY0gmlwhBLf22SJc2VjcDI1NmsxoQJxCnE6v_x2ekgY_uoE1rtwzvGy40mq9eD66XfHPBWgIIN1ZHCCD6A`

**mbaxter5749** 15:46
<@!557201004060213248> - for the stuck teku instance, can you increase the logging level to TRACE and post those logs??

**donschoe** 15:52
Yes, stay tuned

**torfbolt** 15:58
<@219523277163331586> thanks, that one works, so it looks like the prysm config in the witti repo is outdated

**handelaar2** 16:02
<@!645357884300853258> The above is in fact a Topaz bootnode.  😁

**donschoe** 16:53
<@!680421298249531451> https://termbin.com/4hqv


### 2020-06-16

**torfbolt** 08:10
wow, finality 🥳

**nishant0** 08:16
Awesome

**nishant0** 08:17
<@557201004060213248> did you bring your validators online ?

**handelaar2** 08:25
He did: https://witti.beaconcha.in/validators/eth1deposits?q=0xeef4aB970751CA4F315FB1D9c61729949aBD29E7

**donschoe** 08:28
yes, after the stack overflow patch from teku, we have finality again

**nishant0** 08:28
Nice

**butta** 08:42
> Also let's ask <@!97774605351010304> to clarify what the epoch % is in the block explorer
<@!291925846556540928>  it's the participation rate of the whole epoch

**butta** 08:43
[attachment: unknown.png]

**butta** 08:43
<@!557201004060213248> is this art?

**arnetheduck** 08:51
boring 🙂

**arnetheduck** 08:51
that long unfinalized period was a nice stress test

**ajsutton** 08:57
Personally I appreciate the break so we can go apply the things we’ve learnt without discovering new things for a bit.

**ajsutton** 08:57
But I think it would be worth having a testnet run for long enough for finality to be restored just through inactivity penalties.

**torfbolt** 11:43
Nimbus seems to sync & keep in sync now on witti, no problems or excessive memory usage while syncing through the unfinalized period. Haven't tested validating yet though.

**donschoe** 12:29
I think we should discuss the inactivity penalty.

**donschoe** 12:29
It takes too long to kick inactive validators.

**donschoe** 12:29
They should be booted after 4 weeks.

**donschoe** 12:29
I don't think we have the patience to run such a testnet for a couple of months

**donschoe** 12:31
Doesn't the time required to kick them indirectly correlate with number of validators? Wouldn't it be much slower the more validators we have?

**djrtwo** 12:34
It takes about 2.5 weeks to reduce those offline to 60% of their balance. This means that if 50% remain offline, then it takes about 2.5 weeks for the 50% online to become a 66% and start finalizing. If the amount offline is less than 50% then it takes less than the 2.5 weeks to get there

**djrtwo** 12:34
The kick isn't what matters here it is the leak of funds

**djrtwo** 12:35
in the 50% scenario, no one even has to get kicked (becuase the offline lost 40%, rather than the 50% (16 total ETH) required to kick them)

**djrtwo** 12:35
when vals do get kicked for low balance, they do enter into the exit queue so if a lot of them get kicked at once, they won't quickly get out. But if there is still an inactivity leak, they will still continue to quadraticly increasingly lose capital

**djrtwo** 12:37
> I don't think we have the patience to run such a testnet for a couple of months
I think we can and should run some of these types of tests on the side rather than on user facing nets. In some of the stress tests we want to run, we want to reduce slot time aggressively (say 3 seconds), this would make the leak we are looking for happen in 4 or 5 days without adjusting constants.

**donschoe** 12:38
aha

**donschoe** 12:38
where do you get 2.5 weeks from?

**djrtwo** 12:38
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/beacon-chain.md#rewards-and-penalties

**donschoe** 12:38
On witti we didn't see any exits and it's more than 3 weeks now

**djrtwo** 12:38
The INACTIVITY_PENALTY_QUOTIENT equals INVERSE_SQRT_E_DROP_TIME**2 ...

**donschoe** 12:38
this validator never validated and his balance is 30 https://witti.beaconcha.in/validator/7

**djrtwo** 12:39
ah, so when there is no finality, penalties increase more and more

**djrtwo** 12:39
offline penalties*

**donschoe** 12:39
well, we only lost finality for two days

**djrtwo** 12:39
right

**djrtwo** 12:39
so the "quadratic leak" was still ramping up

**djrtwo** 12:40
`get_inactivity_penalty_deltas` this function serves to increasingly penalize those offline during a period of non-finality

**djrtwo** 12:41
when there is finality and you are offline, you only stand to lose about as much as you could have made (if could make +10% over the course of a year, you could make -10%)

**donschoe** 12:41
ok.

**donschoe** 12:41
I'll continue observing this.

**donschoe** 12:42
I feel many were distracted by the Onyx launch this weekend. I'm happy we got back to 70% pariticipation.

**djrtwo** 12:42
we can make a net with one node but just 50% of the vals and observe just to trigger this consensus path

**djrtwo** 12:42
or make a net with 3-4 nodes (one each client) and 50% vals

**donschoe** 12:45
ok

**donschoe** 12:45
well, at least we should keep witti around even after altona launch

**djrtwo** 12:45
continue to run a few nodes as users drop off

**djrtwo** 12:46
each node that has vals that can continue forward will eventually finalize. I expect some optimizations for this scenario coming soon on some (e.g. teku) so not all of them will necessarily make it on v0.11

**tobiwo** 13:10
On some resource I read about that you guys are plan to setup specific testnet(s) for trying to break the chain? Sounds like such a testnet would be good for the issue you discussing. As <@!291925846556540928> wrote with low slottime. I don't know if it adds value (because you can off course setup in a small team or between implementers) but if those are public maybe some coordinated attacks (e.g. going offline) could be organized (on which ever vector).

**donschoe** 14:42
once we have testnets that we manage _not_ to break ... 🙂

**ajsutton** 23:33
Interestingly some of the things we learnt for teku in this round weren't just about the long non-finalization period but also about peer and REST API requests and the impact their demands had on resources.  We wouldn't have hit those issues just syncing through the non-finalized period - you had to really live through it.

**ajsutton** 23:34
So would be good to have a busy testnet that we deliberately break finality on at some point in the future.  Based on current experience I suspect that may be unavoidable anyway...


### 2020-06-19

**handelaar2** 08:21
<@!97774605351010304> Problems with: https://witti.beaconcha.in ? It seems stopped.

**butta** 10:32
> <@!97774605351010304> Problems with: https://witti.beaconcha.in ? It seems stopped.
<@!219523277163331586> we back 👼

**donschoe** 10:49
lost finality again

**donschoe** 10:50
looks like people create new validators but fail to bring them online.

**donschoe** 10:50
participation slowly drops with increasing validator count ....

**butta** 10:54
are onyx keys compatible with witti?

**donschoe** 10:57
keys yes but you would need different desposits and sign differently

**nishant0** 10:57
the keys are but the deposits wont

**nishant0** 10:57
yeah exactly


### 2020-06-21

**protolambda** 17:27
Witti is having finalization problems. When pulling the latest state, these validators are inactive (total 474):
```
0,1,2,3,4,5,7,8,9,10,12,13,14,15,16,17,19,26,39,40,41,42,43,44,52,73,82,312,313,314,315,316,317,318,319,320,321,322,323,324,325,326,327,328,329,330,331,332,333,334,335,336,337,338,339,340,341,342,343,344,345,346,347,348,349,350,351,352,353,354,355,356,357,358,359,360,361,362,363,364,365,366,367,368,369,370,371,372,373,374,375,376,377,378,379,380,381,382,383,384,385,386,387,388,389,390,391,392,393,394,395,396,397,398,399,400,401,402,403,404,405,406,407,408,409,410,411,412,413,414,415,416,417,418,419,420,421,422,423,424,425,426,427,428,429,430,431,432,433,434,435,436,437,438,439,440,442,449,450,462,463,465,487,488,490,491,494,495,496,497,498,499,501,502,503,504,505,506,507,508,509,510,511,512,513,514,515,516,517,518,519,520,521,522,523,524,525,526,527,528,529,530,531,532,533,534,535,536,537,538,539,540,541,542,543,544,545,546,547,548,549,550,551,552,553,554,555,556,557,558,559,561,562,563,564,565,566,567,568,572,578,579,582,588,594,617,620,621,622,623,624,625,626,627,637,638,639,640,641,642,643,644,645,646,647,648,649,650,682,684,685,686,687,688,689,690,691,692,697,698,699,700,701,702,703,704,707,708,709,710,711,712,713,714,716,717,738,740,741,742,752,753,754,755,756,757,758,759,760,761,763,766,777,778,780,781,782,783,784,785,787,788,790,791,792,793,794,796,797,798,799,800,801,802,803,804,805,806,807,808,809,810,811,812,813,814,815,819,820,821,822,823,824,828,829,830,831,832,833,834,835,836,837,838,840,841,843,844,845,846,851,855,856,857,858,860,862,863,867,868,869,873,874,875,879,880,883,884,885,886,888,889,890,891,892,895,899,900,901,902,903,904,905,906,907,908,909,910,911,912,913,915,917,918,919,920,921,922,923,924,925,926,927,928,929,933,934,935,936,937,941,946,947,948,950,955,956,957,958,959,960,961,962,963,964,965,966,967,968,969,970,971,972,973,974,975,976,977,978,979,980,981,982,983,987,988,989,990,991,992,993,994,995,996
```

**protolambda** 17:27
And beaconchain explorer seems stuck in sync

**terence0083** 17:50
My validators are online. From looking at local metrics, the participation is around 50% which correlates to ~474 offline

**protolambda** 18:01
The 312-440 part is teku of <@!557201004060213248>  (based on graffiti and insight from <@!604062686623432740> ). Then looking the others up at random, they seem to be running dappnode and/or teku. So I think it's the memory stress on nodes that is causing the validators to go offline. And it will only get worse for these nodes with longer non-finalization, older teku versions kept it in memory afaik.

**protolambda** 19:23
If it's teku only then it's mostly fine: the memory problem is known and being fixed (if not already there for v012, not sure). And finality can recover with some updates/restarts. But if there's more happening on Witti, then that would be interesting, any information helps.

**ajsutton** 21:03
My Teku nodes are keeping up fine but they have plenty of memory available.  The participation rate had been right on edge for a while so it wouldn't have taken much to lose finalization.


### 2020-06-22

**philcares** 05:21
Whats the reason behind the prysm guys being so quick implementing v0.12 compared to other clients?

**ajsutton** 05:26
It's just a matter of priorities.  For example Teku has implemented v0.12.1 to the point of passing reference tests but we're mostly focussed on implementing the things we've learnt from Witti rather than on the next testnet.  I think Lighthouse has also implemented v0.12.1 but are doing more of their own testing on it before they want to spin up a public testnet.

Basically, implementing the spec is a relatively easy part of building a client and public testnets take up quite a lot of time and attention to spin up and support.  So we don't necessarily need to rush to creating a new testnet to continue making good progress and different teams have prioritised it in different ways.

**donschoe** 09:31
Is there any reason why we keep losing finality every week on Sundays? I see a pattern here 🤔

**tobiwo** 10:42
Do cloud/server providers upgrade on Sunday? I thought most of the validators currently running on private machines. So maybe there is less attention on Sunday for those private machines. But still this does not explain why they go offline at all?

**donschoe** 10:44
<@!97774605351010304> any word on the witti explorer?

**donschoe** 10:45
Ah this one is still in sync https://witti.blockaction.io/

**ppf.** 12:19
Hm yeah I am currently looking in to it, having a first time bug like this with our prysm-node for epoch 5622 `rpc error: code = Internal desc = Could not retrieve archived state for epoch 5622: could not process block: could not process block header: parent root 0xee2e2339a7a23a2ed1683ed7390edd403d3c9a6df895d8cbcc9af15eaee8ad59 does not match the latest block header signing root in state 0xc1c8962e1c40d1aed157b8dd7c60175300fb8a09256fdf90e3dd102d2b0352c9`

**ppf.** 12:45
will skip this epoch I guess, not sure why the node fails to respond here

**protolambda** 12:48
<@!476250636548308992> maybe an interesting bug, maybe just something corrupt in db or invalid in api. Can you look into the above?

**ppf.** 12:55
note that the node syncs just fine according to the logs, just cant get that one epoch (the next epoch is working)

**nishant0** 13:04
it looks like an issue with our archiver now

**nishant0** 13:05
might be a corrupt entry in the db for that epohc

**nishant0** 13:05
*epoch

**ppf.** 13:14
let me know if I can help with any further information (5gb db)

**nishant0** 13:35
you could try resyncing from before that epoch

**poojaranjan** 14:02
<@476250636548308992> Witti has stopped after epoch 5955

**protolambda** 14:08
<@!642887713246150666> It has not, it's the explorers that are having sync problems because of long non-finality (causing memory problems since the case of large amounts of hot data is not handled well in some clients). Check eth2stats: https://eth2stats.io/witti-testnet
Latest epoch 5982

**poojaranjan** 14:10
Ah ! okay let me check again. Thank you, <@203220829473996800>

**protolambda** 14:15
No problem, and we are planning to move to a new testnet, on v0.12.1 spec version, with more clients at genesis. So Witti going through this is not so bad. Clients are still holding up and staying on the same chain, while half of the network (in terms of validators, not nodes) stopped participating. Could be worse.

**donschoe** 14:58
I'll try to keep witti around to see if it eventually manages to recover.

**donschoe** 14:58
My nodes are back online but we are barely scratching the 60%

**donschoe** 14:59
Would be good to have a working explorer though

**donschoe** 14:59
Both are down now

**benjaminion** 16:39
And.... we've finalised 🎉


### 2020-06-23

**poojaranjan** 09:48
> Would be good to have a working explorer though
<@557201004060213248>  Explorer started syncing again. https://witti.blockaction.io

**donschoe** 14:29
can we have an altona channel in addition to witti? we might have both running in parallel

**djrtwo** 14:30
done

**donschoe** 17:43
thanks


### 2020-06-25

**butta** 10:41
[attachment: unknown.png]

**butta** 10:42
finality issues on witti

**butta** 10:42
(new feature 🙏🏽  in the header)


### 2020-06-26

**benjaminion** 11:08
<@!449019668296892420> do you think y'all could slow down your sync a bit? You're making the rest of us look bad 😂
[attachment: NimbusSync.png]

**arnetheduck** 11:09
just trying to cover up our memory usage 😉


### 2020-06-29

**butta** 07:23
https://witti.beaconcha.in/block/10880#pills-votes

<@573787335796326400> those are teku validators right? multiple votes from the same validator

**butta** 07:23
found by <@!386151184869752834> 👀

**benjaminion** 07:34
<@!97774605351010304> What's the issue? That we were including so many attestations (duplicates, and inefficient, but not actually against the protocol)? If so, I think this was fixed in https://github.com/PegaSysEng/teku/pull/2000

**arnetheduck** 07:39
<@!573787335796326400> speaking of that - do you do anything to try to optimize the attestations you add in a block? or just whatever unique that shows up on the attestation channel?

**ajsutton** 07:39
Note that Teku will still include aggregates we have if they include votes from validators that we haven't yet seen in a block. So there may be duplicate votes in that aggregate but some validators we believe are new votes.

**ajsutton** 07:41
Teku basically takes all the attestations it's been told about, filters down to the ones that are valid in the block we're trying to create then starts with the attestation that already has the most validators embedded in it and tries to aggregate as many other attestations into that one (if there's overlap of validators you can't aggregate them).  Then we move on to the unaggregated attestation with the next most validators and try to aggregate with that.  Repeat until we either fill the block with attestations or run out of valid attestations to include.

**ajsutton** 07:42
But back in those early slots of Witti we were failing to remove attestations we'd already seen included in blocks so we mostly just filled the blocks. 🙂

**alex.g.t** 07:43
using teku to fetch those blocks/attestations yielded no duplicates that i can see

**alex.g.t** 07:44
but i guess <@!97774605351010304> is fetching them another way via prysm

**arnetheduck** 07:53
right - yeah, the computatinally hard problem I guess is combining attestations optimally so you can fit as many as possible - but then again, it's not necessarily a "real" problem since we can fit quite many in a block

**arnetheduck** 07:53
thanks <@!340345049063882753>

**ajsutton** 08:08
<@!449019668296892420> Yeah it's an interesting problem - I'm pretty sure the "start with the biggest and shove it all in" strategy was taken from Paul's description of what Lighthouse did at DevCon.

**paulhauner** 08:08
yeah we do some maximum coverage stuff that gets kinda complicated

**paulhauner** 08:09
i'm not sure we've ever actually seen it doing its magic though, only in testing

**ajsutton** 08:09
It makes sense to me as a very cheap heuristic that should work out good enough.  Since we throw any individual attestations we happen to pick up from subnets in there as well if you're running enough validators to be subscribed to all subnets you will wind up with a single fully aggregated attestation per committee per block.  But you may wind up doing more work aggregating individual attestations than you absolutely had to.

**benjaminion** 08:17
<@!449019668296892420> As it happens, I assigned myself an issue on this last week https://github.com/PegaSysEng/teku/issues/2192. It's not yet our most pressing challenge, though 😅

**arnetheduck** 08:18
lol, I know that feeling 🙂


### 2020-07-13

**donschoe** 11:41
Hello everyone, did we abandon Witti already?

**donschoe** 11:41
I was hoping to keep this around for a bit 😊

**torfbolt** 11:46
https://media2.giphy.com/media/hEc4k5pN17GZq/giphy.gif

**arnetheduck** 13:05
would be fun to see what happens when it runs with <64 validators

**arnetheduck** 13:05
ie when the rest have been ejected

**donschoe** 13:38
does it require finality to eject validators?

**donschoe** 13:38
or is it impossible to self-heal once validators shut down?

**donschoe** 13:39
and if yes, are we entirely betting on the incentive that such a scenario will never happen on mainnet even though it's very unlikely?

**donschoe** 13:41
what if we see a massive fragmentation due to technical, geographical, or political issues that we do not control?

**arnetheduck** 13:56
my latest recollection is that the non-ejected validators will form their own finality when that happens and that a "hard" fork is needed to heal such a network split

**arnetheduck** 13:56
so we're preferring that some network lives on instead of everything grinding to a halt

**donschoe** 14:18
so, I could just keep my witti nodes running and see what will happen?

**jonny.derp** 14:23
Why not? It would be interesting to see the inactivity leak work

**arnetheduck** 14:28
that'll be a fun block to process, the epoch transition where most validators are removed in one big go

**donschoe** 14:28
ok, I'll check on their health tomorrow

**ajsutton** 20:53
I'm still running witti validators.  It's been a good verification of the improvement we put in to reduce memory usage during non-finalization.  I'm surprised at how slowly validator balances are dropping though - still going to be a while before we get to kick anyone out.


### 2020-07-14

**donschoe** 09:53
```
Jul 14 11:53:30.007 INFO Synced                                  slot: 348567, block: 0x8a65…2961, epoch: 10892, finalized_epoch: 6920, finalized_root: 0xea49…0cd6, peers: 227, service: slot_notifier
```

**donschoe** 09:54
my witti validator has 227 peers? is this even possible on witti?

**donschoe** 09:54
do we maintain connections with peers on different networks?

**donschoe** 09:55
```
[2020-07-14 11:53:39]  INFO blockchain: Synced new block block=0xec8e17d6... epoch=10892 finalizedEpoch=6920 finalizedRoot=0xea49cdcb... slot=348546
```

**donschoe** 09:55
my prysm validator has a different slot count than the lighthouse one. not sure which one is the correct one. what does teku show on witti <@!340345049063882753> ?

**donschoe** 09:56
I observe an offset of 22 slots. what could cause that?

**ajsutton** 09:56
My witti node has a head block slot of 348581.

**donschoe** 10:01
I have 566 (Prysm) and 607 (Lighthouse)

**ajsutton** 11:29
My Teku looks like it's in sync with your lighthouse as reported on https://eth2stats.io/witti-testnet

**donschoe** 11:31
Ok, that's explaining why I still see blocks 🙂

**ajsutton** 11:35
Yep, my 10 little validators are pumping away. Nearly 16,000 attestations produced since the last restart.  About to celebrate 4000 epochs free from the tyranny of finalization.

**donschoe** 11:37
Regarding validator penalties, it does not appear to hurt being offline unless you completely forget about your node for weeks.

**donschoe** 11:37
I'm not sure this is a good thing.

**donschoe** 11:38
I'm all for being mild to short downtimes, but on the other hand, we should be very strict about validators failing their duties long-term....


### 2020-07-28

**hsiaowei** 07:57
<@!557201004060213248> Is it okay to move this channel to graveyard?

**donschoe** 07:58
😭 sure

**donschoe** 07:58
😉


### 2020-07-29

**Deleted User** 01:24
good bye witti


### 2020-08-19

**donschoe** 10:38
```
Aug 19 12:38:18.000 INFO Synced                                  slot: 607991, block: 0xe74e…c85f, epoch: 18999, finalized_epoch: 18997, finalized_root: 0x920b…6a06, peers: 28, service: slot_notifier
```

**donschoe** 10:38
Witti finalized 🙂

**donschoe** 10:42
28 peers 🤔

**protolambda** 10:43
which client(s) are you running on witti? Lighthouse has a good api endpoint to see peer data. `/lighthouse/connected_peers`

**donschoe** 10:49
I was running Lighthouse, Prysm, and Teku.

