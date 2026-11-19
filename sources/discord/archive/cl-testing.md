# #cl-testing

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2021-11-18

**timbeiko** 15:13
Created a new channel to coordinate testing efforts around The Merge, cc: <@!892053833121923094> <@!393119312350543872> <@!439556036647714817> <@!360491619402776577> <@!543900561460822016> <@!203220829473996800> <@!425572898787426305>

**lightclient** 15:19
gm!

**protolambda** 15:38
gm

**timbeiko** 15:39
Mikhail proposed we have a call next week to deep dive into the testing requirements for the merge and align the various efforts. Does the consensus layer call time (Thursday 14:00 UTC) work for people here?

**timbeiko** 15:39
I'd personally prefer 1h later, but if the usual time works best for folks, I will be there 🙂

**marioevz** 15:41
15:00 UTC works better for me too 😀

**lightclient** 15:52
I'll be AFK most of thursday for US holiday

**timbeiko** 16:03
Oh wait that's true! I'm also flying on Thursday for US thanksgiving 🦃 🇺🇸

**timbeiko** 16:03
How about Wednesday 15:00 UTC?

**terencechain** 16:13
Works for me 👍🏻

**dimitry8570** 17:06
Good

**marioevz** 17:06
Works ok for me too 🙌

**mariusvanderwijden** 17:07
👍

**timbeiko** 17:18
Ok creating an issue now

**timbeiko** 17:21
https://github.com/ethereum/pm/issues/422

**timbeiko** 17:22
Also added to the Protocol google cal

**marioevz** 17:38
I think the date is Wednesday, Nov 24 instead of 25

**ryanleeschneider** 18:10
I followed https://github.com/parithosh/consensus-deployment-ansible#instructions-to-join-testnet (using geth/teku) to join Pithos and my nodes are synced but I've noticed that the EL seems to only be getting new blocks from the CL in "bursts" several minutes apart.  For example if I watch newHeads the new blocks are few and far between:

```
$ echo '{"jsonrpc":"2.0", "id": 1123123, "method": "eth_subscribe", "params": ["newHeads"]}' | sudo nc -U /mnt/local/pithos/execution_data/geth.ipc | grep -o '"number":"0x[[:alnum:]]*"'
"number":"0x32458"
"number":"0x32483"
"number":"0x324b0"
"number":"0x324e0"
"number":"0x3250c"
"number":"0x32530"
"number":"0x3254e"
"number":"0x32577"
```

The logs for both layers corroborate this behavior, teku seems to `engine_executePayload` batches of 30-45 blocks every ~10m or so rather than a steady trickle of new blocks.  In between I see a bunch of "Slot Event" logs:

```
18:07:40.211 INFO  - Slot Event  *** Slot: 253813, Block:    ... empty, Epoch: 7931, Finalized checkpoint: 7929, Finalized root: 4197b0..2614, Peers: 18
```

But nothing else.  Is this maybe due to spotty peering leading to my CL hearing about the new blocks in bursts?

(Also is this the right channel for these sorts of questions?)


### 2021-11-19

**ryanleeschneider** 16:20
^ FWIW restarting the teku node did the trick, seemed to be a peering issue at the CL layer.  Anyways I know Pithos is pretty out-of-date now I just wanted to try something a bit less bleeding-edge before diving into Kintsugi 🙂


### 2021-11-23

**timbeiko** 18:38
Merge Testing Call tomorrow (Nov 24) at 15:00 UTC
Agenda: https://github.com/ethereum/pm/issues/422
Zoom: to be shared here prior to the call. 

We will go over the testing requirements for the merge and try to assign folks to the various outstanding tasks. If your team has the bandwidth to contribute, please join 😄


### 2021-11-24

**dimitry8570** 11:29
Random opcode tests same as blockhash are to be implemented in bc test format

**m.kalinin** 11:58
I am actively working on this document, https://hackmd.io/@n0ble/merge-test-plan. Sorry for not being able to share it in advance. The work is in progress, and it's more a draft of the plan yet. And this is a high level plan rather than detailed set of test cases

**parithosh** 14:01
Could you share the call link please?

**timbeiko** 14:22
Yes sharing in ~30 minutes

**ralexstokes** 15:03
assuming call link is not here yet

**ralexstokes** 15:04
(and that i'm not missing something...)

**marioevz** 15:04
https://ethereumfoundation.zoom.us/j/88342317295?pwd=TTNWYnJVdW5ZbldZSkxrV282UkUrUT09

**dimitry8570** 15:52
Google XLM 
https://docs.google.com/spreadsheets/d/1V8egI6VbtZR_sqUNCdX2QeRVb9fCJ3QmzCu8VZFs5pA/edit?usp=sharing

**lightclient** 15:53
says i have to request access

**dimitry8570** 15:54
are you in Ethereum gmail?

**lightclient** 15:56
no 😦

**dimitry8570** 15:58
https://docs.google.com/spreadsheets/d/1V8egI6VbtZR_sqUNCdX2QeRVb9fCJ3QmzCu8VZFs5pA/edit?usp=sharing

**dimitry8570** 15:58
updated for everyone

**dimitry8570** 16:11
`list of ommers and each ommer isn’t verified (don’t know how to check though as the list must be empty)`

means that if PoS block has uncles / ommers   the header is invalid ?

**mariusvanderwijden** 16:12
yes

**dimitry8570** 16:15
<@!425572898787426305> https://hackmd.io/rDJk8dqqTpCiwCbaiNSB3g
thanks a lot. good overview !


### 2021-11-26

**marioevz** 16:17
Hi, I started digging into hive to try to add support for some merge tests, at least from the EL side, one thing that we might require is support for engine_* api calls in the github.com/ethereum/go-ethereum/ethclient library, since it's the one used by ethereum/rpc simulator, and I took this simulator as basis to create the new tests.

**mariusvanderwijden** 16:28
You can always use the rpc client for a raw rpc client to implement this. I have an implementation for that in merge-fuzz

**marioevz** 16:30
Oh cool, could you share a link to take a look please ? 👀

**mariusvanderwijden** 16:30
https://github.com/MariusVanDerWijden/merge-fuzz/blob/master/merge/rpcnode.go

**mariusvanderwijden** 16:31
It still has the old methods though

**marioevz** 16:31
awesome, thanks!


### 2021-11-27

**marioevz** 00:34
Added this hive draft PR: https://github.com/ethereum/hive/pull/489 which adds a very basic simulator "ethereum/engine" that replaces mining with PoS calls to produce blocks and runs the same tests as simulator "ethereum/rpc"

**dimitry8570** 19:04
https://github.com/ethereum/retesteth/releases/tag/v0.2.1-difficulty


### 2021-11-28

**timbeiko** 23:21
Better late than never: recording of our testing call from last week: https://youtu.be/69IXGROswBM


### 2021-11-29

**mariusvanderwijden** 15:02
Hey all!
I've been trying to onboard > 150 new testers today to help with testing around the merge.
For everyone who made it here: Welcome!
Just a small reminder that everytime you write a message here, hundreds of people will hear a "pling" in their living room, so please keep chatter to a minimum

I created an initial writeup of ideas to work on here: https://hackmd.io/WKpg6SNzQbi1jVKNgrSgWg#
And a document of how to connect to the current devnet here: https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw
It would be great if client teams could add their instructions to the second document on how to join the devnet.
And if you have ideas for interesting test cases or things to work on, feel free to dm me or add them as comments to the first document.

**m.kalinin** 15:23
This is great <@!360491619402776577> 👍

**ajsutton** 21:08
Looks great.  I've added in Teku instructions.  I wonder if we need separate Linux & Mac sections. The instructions for both are identical except for how to install the JDK.

**alexeirox** 23:03
i got two problems concerning connecting to the localhost testnet. if im not wrong about this 
1st i have to do everything this document says:
https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw
which i did and everytime i tried to run the code: docker logs lighthouse_beacon -f --tail=20
i got this error: Failed to parse enr-address <IP> while im sure i followed all the steps one by one. 
my second problem is adding the local host which gives me this error: chainID invalid, are you sure about the rpc url. 
i'm running vscode on Macos 11.2.3

**alexeirox** 23:04
i checked my docker and dependencies, i'm good with that aspect. and i followed every step


### 2021-11-30

**parithosh** 08:38
1. Did you make sure to update the `merge-devnet-1.vars` file with your public IP?
2. What do you mean by adding the localhost? Did you try adding it to metamask or to something else?

**alexeirox** 08:39
Yes ofc i updated it. And yeah i mean trying to add it to metamask

**parithosh** 08:42
1. Okay, could you try running `docker inspect lighthouse_beacon` and have a look if any of the cli params look sus? Alternative explanation, mac has some issues with docker `host` networking, so if you know how to modify the compose files - try switching to `bridge` networking with port maps? (i can help if you aren't sure how)(alternatively test on a linux machine)
2. Did you use `1337402` as the chainID?

**parithosh** 08:46
I'll be working on `merge-devnet-2` today, it will be based on the same spec version as `merge-devnet-1`.

In case any client team has a change in the branch i should use/container image/cli flags, please do let me know. I'll add info on updated tooling, etc later today. 

Afaik - the aim of the devnet hasn't changed since last week. If there is some specific condition you wish to test please do let me know. If there's interest in following the chain through the merge transition, I can *try* to set the TTD super high(so it happens sometime tomorrow) and share configs beforehand to allow others to join in - if not, I'll just set it low and let people join in post merge. 

<@!360491619402776577> has there been a fix for the two miners at TTD issue we faced in `merge-devnet-0`? If so, do we want to test that again?

**mariusvanderwijden** 08:46
No, no fix yet

**parithosh** 08:46
cool, treating it with gloves then 😄

**alexeirox** 09:01
I will try doing that when i get home, im at work atm. Mind if i DM u with questions? Ill try to bother you in minimum possible ways 😀

**parithosh** 09:01
sure, no problem 🙂

**parithosh** 17:01
`merge-devnet-2` is up and running! Its based on the same specs as last week, so NOT the specs that were announced just now. 

Configs: https://github.com/eth2-clients/merge-testnets/tree/main/merge-devnet-2
beacon explorer: https://beaconchain.merge-devnet-2.wenmerge.dev/
execution explorer: https://explorer.merge-devnet-2.wenmerge.dev/
faucet: https://faucet.merge-devnet-2.wenmerge.dev/
forkmon: https://forkmon.merge-devnet-2.wenmerge.dev/

TTD hasn't been hit yet, we're about ~20% there. Merge epoch is has almost been hit.

**parithosh** 17:32
For the testers in the house, I've updated the quick-run scripts (listed under Docker instructions in Marius's testing doc) - you just have to specify the `--env-file=merge-devnet-2.vars` while running docker-compose and you'd join `merge-devnet-2`.

**gaming_in_rust** 19:16
I'm getting this error every few slots:

**gaming_in_rust** 19:17
`error: Failed to update eth1 block cache: "FailedToInsertEth1Block(InconsistentTimestamp { parent: 1638298354, child: 1638298278 })", retry_millis: 60000, service: eth1_rpc`

**gaming_in_rust** 19:17
Started around slot 857. Is that to be expected?

**parithosh** 20:24
which client combo and devnet are you trying to sync?

**parithosh** 20:24
`merge-devnet-2` crossed TTD, we're in PoS waters now

**parithosh** 20:24
no chaos so far

**gaming_in_rust** 20:32
geth (fix-optimistic-sync) and lighthouse (kintsugi). In this case I assume it's a problem with my setup. Transition worked fine here as well

**parithosh** 21:18
ah can you try geth (beacon-ontopof-... something) branch?

**Deleted User** 23:02
I made a pull request but if anyone wants a simple script to start your node, here it is (only for macOS):

**Deleted User** 23:02
[attachment: runGethLH.sh]
[attachment: runGethTeku.sh]

**ajsutton** 23:21
I've added scripts for starting geth and teku on merge-devnet-2 at https://github.com/ajsutton/merge-scripts (merge-devnet-2 directory). It will automatically checkout and build geth and teku on the first run.


### 2021-12-01

**parithosh** 09:00
Announcement🚨 :
`merge-devnet-1` will be shut down tomorrow ~12PM CEST. If there are any objections to the shutdown, please do let me know. 

In the meantime, please migrate your testing to `merge-devnet-2`.

I do have extra validator keys in case anyone wants to run their own validator. Otherwise you can get eth from the faucet and make a deposit for your own validator.

re-sharing links for easy access:
Configs: https://github.com/eth2-clients/merge-testnets/tree/main/merge-devnet-2
beacon explorer: https://beaconchain.merge-devnet-2.wenmerge.dev/
execution explorer: https://explorer.merge-devnet-2.wenmerge.dev/
faucet: https://faucet.merge-devnet-2.wenmerge.dev/
forkmon: https://forkmon.merge-devnet-2.wenmerge.dev/

**ligi42** 11:30
is eth.syncing broken in the devnet(-2) ?

**ligi42** 11:31
it returns false for me - but I am not synced

**ligi42** 11:31
currently at:

**ligi42** 11:31
```
> eth.blockNumber
5955
```

**ligi42** 11:31
but explorer reports higher

**mariusvanderwijden** 11:33
Syncing only shows true/info if there's a sync in progress. 
Your node probably don't know that there is a higher chain, so it doesn't know that it should sync.
Which CL are you running?

**ligi42** 11:35
running teku now

**ligi42** 11:35
but syncing seems in progress - getting new blocks in

**ligi42** 11:35
now at 6061

**mariusvanderwijden** 11:51
For the Teku team:
I'm getting a bunch of these errors
````
2021-12-01 12:43:41.842 ERROR - Total Difficulty of Terminal Block parent is invalid! Must be lower than TTD!
``` 
I've first started a geth node which was already synced past TTD by a lighthouse node, then shutdown the lighthouse node and started Teku.
Teku reorged the already synced node 
```
INFO [12-01|12:45:55.283] Setting head                             head=7aad3b..dbc271
ERROR[12-01|12:45:55.352] Impossible reorg, please file an issue   oldnum=3594 oldhash=7aad3b..dbc271 oldblocks=3714 newnum=3594 newhash=7aad3b..dbc271 newblocks=0
```
And started full syncing (inserting each block and setting head) from there. 
The error subsequently went away, but I think this not good behavior to replay all blocks after TTD (might be because of non-optimistic sync though)

**mariusvanderwijden** 12:09
Alright, the same thing happened with Lighthouse too.
```
INFO [12-01|13:05:36.343] Inserted block                           number=7408 hash=7e55c8..b925c2 txs=0   elapsed="175.109µs"
INFO [12-01|13:05:36.358] Setting head                             head=7e55c8..b925c2
INFO [12-01|13:05:36.358] Set the chain head                       number=7408 hash=7e55c8..b925c2
INFO [12-01|13:05:47.484] Setting head                             head=f7db84..07220e
ERROR[12-01|13:05:47.493] Impossible reorg, please file an issue   oldnum=7308 oldhash=f7db84..07220e oldblocks=100  newnum=7308 newhash=f7db84..07220e newblocks=0
INFO [12-01|13:05:47.494] Set the chain head                       number=7308 hash=f7db84..07220e
```
To reproduce: 
Start lh-geth 
Stop lh
Start teku with same geth
Let it run for a while
Stop teku, start LH
LH will reorg EL to the last block that it saw

**mariusvanderwijden** 12:13
Right now these issues are not really visible, since we don't have much state on the network.
On mainnet a block reorg of 1 hours worth of blocks, and then re-applying the same 1 hour of blocks will take at least 2 minutes

**ligi42** 12:51
seems difficulty() returns 0 - would expect a random number now

**mariusvanderwijden** 12:52
No, difficulty will stay 0, the randomness is stored in the mixhash of the block

**ligi42** 12:52
I mean the opcode

**mariusvanderwijden** 12:53
Or do you mean in contracts? In contracts the difficulty opcode should return the randomness now

**ligi42** 12:53
this contract: 0xFB20858f8F5D450FA7bB9E88BD89f37282D8534b

**cross2259** 16:43
Hey guys excuse the noob question. Running into error when trying to run "make geth"

**cross2259** 16:44
[attachment: Screenshot-20211201114315-1077x392.png]

**cross2259** 16:44
[attachment: Screenshot-20211201114104-1842x581.png]

**parithosh** 16:45
Do you have `go` installed? check with `go version`

**cross2259** 16:47
Perfect! Ran into another error now lol

**cross2259** 16:47
[attachment: Screenshot-20211201114711-1836x302.png]

**lam350ck5** 16:57
I just had the same error, and this thread fixed it for me: https://forum.restic.net/t/malformed-module-path-hash-maphash/4389/3

sudo add-apt-repository ppa:longsleep/golang-backports
sudo apt update
sudo apt install golang-go

**cross2259** 17:03
Awesome. Fixed it for me as well. Thanks Ian.

**cross2259** 17:30
So I'm trying to run the second command in the connect GETH-LH

**cross2259** 17:31
[attachment: Screenshot-20211201123106-1060x237.png]

**cross2259** 17:31
And I received an error and noticed this

**cross2259** 17:31
[attachment: 1.png]

**cross2259** 17:32
It's referencing the wrong chain ID, I think the new chain ID was changed to 1337402

**cross2259** 17:33
Is there a specific file I can modify to fix this?

**cross2259** 17:34
Actually, scratch that. Just noticed the error. Since I copied and pasted the command.

**parithosh** 22:22
I've updated the DNS records to point to a new, more stable reverse proxy for all the tooling links sent earlier. Pardon any funky behaviour while DNS settles down.


### 2021-12-02

**dv8s** 00:34
hey I'm a docker n00b but I'm trying to follow: https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw and when I get to step #6 I get something like this:
```bash
dv8s@instance-1:~/consensus-deployment-ansible/scripts/quick-run/merge-devnets$ docker-compose --env-file merge-devnet-2.vars -f docker-compose.geth.yml up -d
Define and run multi-container applications with Docker.

Usage:
  docker-compose [-f <arg>...] [options] [COMMAND] [ARGS...]
  docker-compose -h|--help

Options:
  -f, --file FILE             Specify an alternate compose file (default: docker-compose.yml)
  -p, --project-name NAME     Specify an alternate project name (default: directory name)
  --verbose                   Show more output
  --no-ansi                   Do not print ANSI control characters
  -v, --version               Print version and exit
  -H, --host HOST             Daemon socket to connect to

```

**dv8s** 00:34
seems to just output the help

**dv8s** 00:34
really no deviation from the steps

**dv8s** 00:34
docker-compose version 1.17.1 Ubuntu (on google cloud currently)

**dv8s** 00:35
it allows progress if I get rid of the --env-file argument but then it doesn't get any of the env vars so that ends up messing it up downstream

**dv8s** 00:35
I can probably work around -- just reporting my issue

**dv8s** 00:39
for now I'll just use the steps in the Linux part 🙂

**souper5980** 01:44
I'm a linux noob in general but do you need to be superuser? I managed to make it to step 8 but kept getting an error stating couldn't find the log file so I gave up 🤷‍♂️

**dv8s** 01:51
tried with/without sudo -- no diff. Seems more like some kind of command line arg thing. The output of that command is just very unexpected. Maybe it is the terminal doing something funny. I'll end up just trying locally sometime soon to see 😄

**dv8s** 01:55
what's your exact error message? re the log file

**dv8s** 01:55
actually just realized that docker-compose is pretty old version on the g cloud machine. might be it.

**souper5980** 01:58
I'm not sure exactly but basically it couldn't find the dir and log file... even though dir showed it was there

**dv8s** 02:00
be better to have exact output to see if I can help but I can understand if that isn't possible

**souper5980** 02:02
appreciate it.. let me fire up the VM and i'll paste it

**souper5980** 02:18
having some difficulties with the VM but I'll get back to you

**gaming_in_rust** 02:46
Does anyone have a cli only way to create a new validator?

I tried to adapt the "official" way by hacking the staking-launchpad and eth2-deposit-cli (quick and dirty)

 Even though my contract call looks fine in the block explorer, the validator never activates.

Did anyone succed in adding a new validator to devnet2?

**parithosh** 09:11
I'm working on making this process easier + documenting it right now. There seems to be a bug with the beaconchain explorer that shows the deposits as invalid even though they are valid. 

Besides that, the validators have a voting period of 64 epochs (i have to cross check) - so you'd have to wait for them to get activated. If you are running lighthouse (unsure if other clients have a similar endpoint), you can query the deposit cache with `curl localhost:5052/lighthouse/eth1/deposit_cache` and check if your validator is in the cache.

**gaming_in_rust** 09:13
Thanks. I didn't know that. Will check it later.

**ohraemez** 11:58
I created a validator with lighthouse yesterday using these commands

`lighthouse --testnet-dir=<merge-devnet-2> account wallet create
lighthouse --testnet-dir=<merge-devnet-2> account validator create --count 1`

this will create a eth1-deposit-data.rlp in $HOME/.lighthouse with a hex code, which you can add to metamask when sending the deposit

**ohraemez** 12:01
My validator is active according to https://beaconchain.merge-devnet-2.wenmerge.dev/validator/30104 but validator client says: 
`Dec 02 12:59:06.002 INFO Awaiting activation                     slot: 13170, epoch: 411, validators: 1, service: notifier` 🤷‍♂️

**gaming_in_rust** 12:01
Awesome thanks

**gaming_in_rust** 12:01
I'll look into it

**gaming_in_rust** 12:15
It now seems to work with my validator from yesterday but it took longer than I expected

**ohraemez** 12:21
I think the reason my validator client does not see the deposit is because the beacon node was started with --dummy-eth. The problem is that if I remove this parameter beacon node complains 

`Dec 02 13:16:31.693 CRIT Could not connect to a suitable eth1 node. Please ensure that you have an eth1 http server running locally on http://localhost:8545 or specify one or more (remote) endpoints using `--eth1-endpoints <COMMA-SEPARATED-SERVER-ADDRESSES>`. Also ensure that `eth` and `net` apis are enabled on the eth1 http server, warning: BLOCK PROPOSALS WILL FAIL WITHOUT VALID, SYNCED ETH1 CONNECTION, service: eth1_rpc`

although geth is running and those apis are active. Does anyone know what the problem is?

**gaming_in_rust** 12:27
There should be an error message directly below or above telling you more

**ohraemez** 12:29
`Dec 02 13:27:40.609 ERRO Failed to update eth1 cache             error: Failed to update Eth1 service: "All fallback errored: http://localhost:8545/ => EndpointError(FarBehind)", retry_millis: 60000, service: eth1_rpc`

**gaming_in_rust** 12:30
This is telling you that geht is not yet caught up with the chain. It sometimes takes a few minutes.

**ohraemez** 12:35
Wait we already merged on the devnet-2, didn't we? So geth needs beacon to catch up, but beacon is refusing to talk to geth because it is not caught up yet?

**gaming_in_rust** 12:36
No beacon needs to tell geht about the blocks and only once geth has executed them block production can start

**ohraemez** 12:45
OK I am validating now!

I started beacon again with --dummy-eth and geth started syncing immediately. I let it catch up and then restarted beacon this time without --dummy-eth and now everything is fine. Thanks for your help

**chrishobcroft** 19:40
This sounds like the right place to talk about <#753271902520213625>TheMerge thank you Tim Beiko.

**chrishobcroft** 20:29
Currently not seeing any peers running geth on devnet-2:
[attachment: unknown.png]

**chrishobcroft** 20:30
resetting the db and starting again

**dv8s** 20:56
minor PR fyi https://github.com/parithosh/consensus-deployment-ansible/pull/14 . -- also running the docker-compose on a local VM -- works without the issues I had on google cloud instance

**ohraemez** 23:43
just tried syncing on a different VM and geth crashed.
[attachment: console.txt]


### 2021-12-03

**kaptan_alephkratos** 14:09
may I ask a super newbie question mates? I am trying to following step by step and get this error on step 6. I have no dev skill 😦
[attachment: step_6.png]

**mariusvanderwijden** 14:10
Seems like you don't have docker-compose installed?

**kaptan_alephkratos** 14:13
I just realised that docker compose need to be installed individually. also have no idea what it is. but now downloading it to install and I will learn. sorry for the noob quest. thx 😅

**pbb_snyc** 14:22
hello where i can find my local rpc ?

**mariusvanderwijden** 14:45
With geth it's printed in the console: `INFO [12-03|15:45:26.759] HTTP server started                      endpoint=127.0.0.1:8545 prefix= cors=* vhosts=localhost`

**pbb_snyc** 15:08
Need some help here, the network id is from the merge 2.var
[attachment: unknown.png]

**mariusvanderwijden** 15:51
try http://127.0.0.1:8545 instead of localhost

**pbb_snyc** 15:56
already tried but doesn't work even 4000,8546,9000 are not working

**pbb_snyc** 16:26
in the mean time i have this
[attachment: unknown.png]

**ryg9705** 17:57
<@!542790137088835595> The information about the address of different services like discovery and rpc is printed at the very beginning when you start your node. Which command line options did you pass to geth when you started it?

**diegolosada** 18:36
Hi, guys. We've manage to run and sync Geth+Lighthouse (and send a transaction with Metamask) but we are getting some trouble with Prysm and Nimbus (Nimbus syncs but it falls behind the chain and Prysm doesn't sync). Should we open an issue directly on the teams Github or is there other location to report to the kintsugi issues?

**diegolosada** 18:42
All tests were ran on a Raspberry Pi 4 with 8 GB RAM

**diegolosada** 18:42
And all clients compiled as instructed

**parithosh** 19:12
I think it would be best to create issues at the respective client team repo's for visibility. I think the prysm team is aware they have a sync issue, but i haven't faced an issue with nimbus - so it would be interesting to see what it is 🙂

**diegolosada** 19:17
Great, I will try to do some more tests and collect the data this weekend.

**remyroy** 20:56
Trying to build `fix-optimistic-sync` branch from http://github.com/mariusvanderwijden/go-ethereum and I'm getting the following error. Anyone knows how to fix this?
> $ make geth
> env GO111MODULE=on go run build/ci.go install ./cmd/geth
> >>> /usr/lib/go-1.13/bin/go build -ldflags -X main.gitCommit=6273aecfb546ec0637ed77917ca9bff39ce658d8 -X main.gitDate=20211130 -extldflags -Wl,-z,stack-size=0x800000 -trimpath -v -o /home/remy/go-ethereum/build/bin/geth ./cmd/geth
> build github.com/ethereum/go-ethereum/cmd/geth: cannot load hash/maphash: malformed module path "hash/maphash": missing dot in first path element
> util.go:46: exit status 1
> exit status 1
> make: *** [Makefile:12: geth] Error 1

**remyroy** 20:58
<@!360491619402776577> ?

**mariusvanderwijden** 21:00
Maybe https://github.com/mattermost/mattermost-server/issues/15337 ?

**remyroy** 21:02
Let me try with a more recent version of golang

**remyroy** 21:18
Works with a more recent version of golang 👍

**ohraemez** 21:56
Is this firefox or chrome(based)? i have the same issue with metamask in firefox, but no problem with metamask in brave.

**remyroy** 22:14
Does this look good for running on merge-devnet-2?
[attachment: running.png]

**remyroy** 22:48
It would be nice to have a running validator on merge-devnet-2. If there is no instruction on how to do it, maybe I could write it up.

**ohraemez** 23:51
i got validators running with lighthouse, feel free to dm me if you need support


### 2021-12-04

**pbb_snyc** 07:18
It’s on brave and Firefox metamask I will try chrome

**ryg9705** 11:32
That would be great. I think most are only familiar with depositing with their validator data via the launchpad.


### 2021-12-05

**nico_sz** 19:08
Hi I'm a bit stucked. I try the merge on docker (ubuntu) with geth + lighthouse on merge-devnet-2, and it works. But they are listening on 127.0.0.1 and I'd like to connect from Metamask from another computer in the same subnet.
What is the best way to configure it in my localdomain ?
1. Change `network_mode: host` the docker-compose files ? (if so, I'm not sure which ports to expose)
2. redirect ingoing trafic with something like `iptables -t nat -A PREROUTING -p tcp --dport 8545 -j DNAT --to-destination 127.0.0.1:8545` (this one fails)
3. other ?
I you have a quick answer I'll take it, otherwise it's not a problem ; as a linux sysadmin I'm just starting to learn about nodes and the call about the merge test is a good opportunity for me to do something useful and maybe help.
And I'll be grateful if you give me some links to dig in faster 😉

**canbo3** 19:15
i am using port forwarding of ssh command to access my EL client remotely
```
ssh user@server -v -N -L 8545:127.0.0.1:8545
```

**balkshamster** 19:15
I get the following error when I run docker-compose:

yuno@yuno-pc:~/git/consensus-deployment-ansible/scripts/quick-run/merge-devnets$ docker-compose --env-file merge-devnet-2.vars -f docker-compose.lighthouse.yml up  --remove-orphans
Removing orphan container "geth"
Removing orphan container "geth_init"
Starting lighthouse_beacon ... done
Attaching to lighthouse_beacon
lighthouse_beacon    | Unable to open testnet dir at "/custom_config_data": Unable to open deploy_block.txt: Os { code: 2, kind: NotFound, message: "No such file or directory" }
lighthouse_beacon exited with code 1

**balkshamster** 19:26
What OS do most people use?

**nico_sz** 19:28
Nice one ! I'll try it tomorrow

**justheretolooook** 19:28
I use win10.

**balkshamster** 19:32
100%  wind10 with docker?

**balkshamster** 19:40
I get the following

```
Unable to open testnet dir at "/custom_config_data": Unable to open deploy_block.txt: Os { code: 2, kind: NotFound, message: "No such file or directory" }
```
when I follow this tutorial:
https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw

**nico_sz** 19:40
I've read something on windows while trying to solve my issue ; hope it helps :
https://docs.docker.com/network/host/ 
`The host networking driver only works on Linux hosts, and is not supported on Docker Desktop for Mac, Docker Desktop for Windows, or Docker EE for Windows Server.`
and the docker-compose I use defines `network_mode: host` (note that I'm on Linux)

**balkshamster** 19:40
Okay yeah I am on Linux Mint right now

**balkshamster** 19:40
I thought it would be easier than Windows

**balkshamster** 19:42
I think I am missing custom_config_data

**nico_sz** 19:44
what says the command `ls -l consensus-deployment-ansible/merge-devnet-2/custom_config_data/deploy_block.txt` ?

**balkshamster** 19:45
```
ls: cannot access 'consensus-deployment-ansible/merge-devnet-2/custom_config_data/deploy_block.txt': No such file or directory
```

**balkshamster** 19:46
Hey I lied

**balkshamster** 19:46
It exists

**balkshamster** 19:47
Its just a file with ```0``` in it

**nico_sz** 19:49
I have the same here. from `[...]consensus-deployment-ansible/scripts/quick-run/merge-devnets` the one we should use is `../../../../consensus-deployment-ansible/merge-devnet-2/custom_config_data/deploy_block.txt`

**balkshamster** 19:49
yeah that is where I was running the docker-compose commands

**balkshamster** 19:50
Do I need to edit my docker file?

**balkshamster** 19:51
../../../$TESTNET_NAME/custom_config_data

**balkshamster** 19:52
Is that wrong?

**nico_sz** 19:52
I had no need to modify it with xubuntu. Just ./merge-devnet-2.vars to set my external IP in  L2: IP_ADDRESS=

**balkshamster** 19:52
Which directory did you run the docker-compose commands from?

**nico_sz** 19:53
first (just in case), are we following the same tutorial : https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw ?

**balkshamster** 19:53
```
yuno@yuno-pc:~/git/consensus-deployment-ansible/merge-devnet-2/custom_config_data$ ls
boot_enr.yaml               config.yaml                 deposit_contract.txt  nethermind_genesis.json
bootstrap_nodes.txt         deploy_block.txt            genesis.json          README.md
compute_genesis_details.py  deposit_contract_block.txt  genesis.ssz           tranches
```

**balkshamster** 19:53
Weird, I see the data there

**balkshamster** 19:54
Yep same tutorial

**nico_sz** 19:55
you must be in `[...]/consensus-deployment-ansible/scripts/quick-run/merge-devnets
➜  merge-devnets git:(master) ✗ ls -l
total 40K
drwxrwxr-x 3 nick nick 4.0K Dez  4 19:12 beacon_data
-rw-rw-r-- 1 nick nick  853 Dez  5 19:08 docker-compose.geth.yml
-rw-rw-r-- 1 nick nick  715 Dez  5 16:17 docker-compose.lighthouse.yml
-rw-rw-r-- 1 nick nick  787 Dez  4 18:50 docker-compose.lodestar.yml
-rw-rw-r-- 1 nick nick  738 Dez  4 18:50 docker-compose.nethermind.yml
-rw-rw-r-- 1 nick nick  594 Dez  4 18:50 docker-compose.nimbus.yml
-rw-rw-r-- 1 nick nick  915 Dez  4 18:50 docker-compose.teku.yml
drwxrwxr-x 4 nick nick 4.0K Dez  5 19:00 execution_data
-rw-rw-r-- 1 nick nick  482 Dez  4 18:50 merge-devnet-1.vars
-rw-rw-r-- 1 nick nick  474 Dez  4 19:05 merge-devnet-2.vars `

**balkshamster** 19:55
Yep, that is where I am at

**balkshamster** 19:58
K...I am making progress. I removed the " in the merge-devnet-x

**balkshamster** 19:58
```
TESTNET_NAME=merge-devnet-2
```
instead of
```
TESTNET_NAME="merge-devnet-2"
```

**nico_sz** 20:01
on my side it works with the double-quotes

**balkshamster** 20:01
Hmm

**balkshamster** 20:01
What version of docker are you using?

**balkshamster** 20:01
Are you using devnet-1 or devnet-2?

**balkshamster** 20:03
This is what I get when I try to run geth
```
WARN [12-05|20:02:08.909] Catalyst mode enabled                    protocol=eth
panic: Catalyst started without valid total difficulty

goroutine 1 [running]:
github.com/ethereum/go-ethereum/eth/catalyst.NewConsensusAPI(0xc0003d5860, 0x0)
    github.com/ethereum/go-ethereum/eth/catalyst/api.go:105 +0x2e7
github.com/ethereum/go-ethereum/eth/catalyst.Register(0xc000135380, 0xc00031d100)
    github.com/ethereum/go-ethereum/eth/catalyst/api.go:63 +0xa5
github.com/ethereum/go-ethereum/cmd/utils.RegisterEthService(0x0, 0xc00031d100, 0x1)
    github.com/ethereum/go-ethereum/cmd/utils/flags.go:1733 +0x2b1
main.makeFullNode(0x1)
    github.com/ethereum/go-ethereum/cmd/geth/config.go:164 +0x2bc
main.geth(0xc000138160)
    github.com/ethereum/go-ethereum/cmd/geth/main.go:318 +0xb8
gopkg.in/urfave/cli%2ev1.HandleAction({0x12a2160, 0x15bc668}, 0xc0000c0000)
    gopkg.in/urfave/cli.v1@v1.20.0/app.go:490 +0x5a
gopkg.in/urfave/cli%2ev1.(*App).Run(0xc000103040, {0xc00003c0e0, 0xe, 0xe})
    gopkg.in/urfave/cli.v1@v1.20.0/app.go:264 +0x5e6
main.main()
```

**nico_sz** 20:04
devnet-2 just like the tuto 
Docker version 20.10.11, build dea9396
docker-compose --version
docker-compose version 1.29.2, build 5becea4c

**balkshamster** 20:04
Oh yeah my docker is older than yours

**balkshamster** 20:05
Actually just docker compose

**balkshamster** 20:05
docker is the same

**nico_sz** 20:13
what says `docker logs geth_init ` ?

**balkshamster** 20:14
https://gist.github.com/spardue/dcb2382fd4b04a9fcf468f4d1f24d3f6

**balkshamster** 20:15
I had to post it in gist because discord doesn't like the length of the error message

**balkshamster** 20:15
My docker-compose is up to date now.

**nico_sz** 20:19
I'm not sure, but because of `Fatal: Failed to write genesis block: database contains incompatible genesis`
I'll try to `rm  -rf [...]/consensus-deployment-ansible` and start again from the beginning, on a fresh `git clone ...`

**balkshamster** 20:20
commit 1bce15be89dd522461cc89909a0869cfd22c7663 (HEAD -> master, origin/master, origin/HEAD)
Merge: 242fb1c 70b4aca
Author: Parithosh Jayanthi <parithosh.jayanthi@ethereum.org>
Date:   Fri Dec 3 11:38:21 2021 +0100

    Merge pull request #14 from dv8silencer/nimbus_env_var_issue
    
    Fix nimbus docker-compose yml

**balkshamster** 20:21
That is the commit I am on

**balkshamster** 20:21
<@!801522834023120919>  should I run the `rm -rf` command or is that what you are doing?

**nico_sz** 20:24
That's what I'll try if I were you, with my knowledge ^^ ; cleanup the data, so clear all and restart from the beginning. Be careful with rm -rf of course ; pass it with the only argument consensus-deployment-ansible

**balkshamster** 20:28
So I shouldn't run ```rm -rf /``` ...jk

**balkshamster** 20:34
NICE I got it to work <@!801522834023120919>

**balkshamster** 20:34
Thanks a lot

**nico_sz** 20:35
Yeah ! nice!

**balkshamster** 20:37
So I am a node now on the public devnet?

**balkshamster** 20:37
Or is this only local to my machine

**balkshamster** 20:46
Nice I guess it is public because I just got 100 ETH from doing the faucet

**balkshamster** 20:55
> Deposit into the deposit contract

**balkshamster** 20:55
How do I do that?

**balkshamster** 20:55
What is the "deposit contract"?

**balkshamster** 21:08
I assume it is:
https://explorer.merge-devnet-2.wenmerge.dev/address/0x4242424242424242424242424242424242424242/transactions

**balkshamster** 21:25
Anyone know why all my transactions in the link above failed? I got an out of gas exception so I increased the gas to way over the amount and then I see the other failures as "execution: reverted"

I am 0x5e12d8a014a6537c157EfdF6Afa24aEa3633E1Db

**nico_sz** 22:21
I'm not on this stage yet (so I cannot tell you how yet). You must not send ether, but interact with the contract by using the `deposit` function. Compare with other tx in https://explorer.merge-devnet-2.wenmerge.dev/address/0x4242424242424242424242424242424242424242/transactions

**nico_sz** 22:23
one way should be in the "Write contract" tab.

**balkshamster** 22:29
Aha thank you

**balkshamster** 22:29
I was sending eth

**balkshamster** 23:06
<@!801522834023120919> Would you mind sending me your public wallet address so I can send you some ETH? On the testnet


### 2021-12-06

**dv8s** 04:22
That is the deposit addr? Are you just sending 32 ETH? The deposit transaction needs more than just an adequate value

**dv8s** 04:23
(needs data)

**dv8s** 04:29
https://explorer.merge-devnet-2.wenmerge.dev/tx/0x1779d69b804c22b6e0b8b85b627f298a3688b2968b00f2eefcb7372a7bca12b0/internal-transactions see the input there

**nico_sz** 09:16
Thanks again it works well.

**nico_sz** 09:19
On my desktop, Metamask works with Brave but not Firefox.

**nico_sz** 09:22
MM versions (xubuntu):
10.1.0 on Firefox, where I have `Could not fetch chain ID. Is your RPC URL correct?`
10.6.4 on Brave.
Also works with Frame, which has no "send" functionality yet.

**nico_sz** 09:25
Oh! a free airdrop ? 😄 
I sent you 1 'ETH' from my 0x1C11 test address.

**nico_sz** 09:59
[attachment: frame.png]

**nico_sz** 16:22
Trying to be a validator, I'm waiting to be processed by the beacon chain (since 5hours)
https://beaconchain.merge-devnet-2.wenmerge.dev/validator/940e9c65ca3c7fe17ea8977994aeb5a336a545b4197e67612c14ac6c4957ace2e43c1353d19d1ab6780705094189a0d2#deposits
I wrote a doc in french, but the most important can be read by everyone I guess.
Feel free to comment, I'll wait to be sure that everything is fine before doing anything else.
https://sznicolas.github.io/sysadmincrypto//ethereum/node/2021/12/05/staking-merge-devnet.html

**ryg9705** 19:15
<@!801522834023120919> Looks good. I spun up 3 validators as well 2 days ago.  I forked the eth2-deposit-cli for it and created a new option for the --chain parameter for this devnet. I also wanted to fork the launchpad and run it locally with a custom environment template which you can easily define but ran into issue building it due to some errors around the sha3 dependencies. Maybe my nodejs version is incompatible.  In the end used ethabi-cli to create the hex data for the function call manually. Your approach seems easier.

**parithosh** 19:30
This is awesome guys! 
I've been using a combination of eth2-val-cli and ethereal to perform deposits. But I was testing to get a combination of ethdo + ethereal to see if it's easier to use. 

I think a forked eth2-deposit cli might be the least friction since so many guides already describe how to use it. Would you mind linking it or writing something up so we can point people to it?

**parithosh** 19:31
I think you can generate the data with your forked eth2-deposit-cli and submit it with ethereal

**ryg9705** 19:41
Yes let me publish the code for the deposit-cli. Still don't know why I can't build the launchpad since this was also pretty trivial to change to support a different network. Wanted to throw the static files onto a GCP storage account to host it.

**ryg9705** 19:45
Aren't we about to launch devnet-3 this week which would come with a new chain-id? Then it might make sense to wait.

**ryg9705** 20:05
I also tried to spam the network a bit but for some reason was only able to get a few thousand transactions in. https://explorer.merge-devnet-2.wenmerge.dev/address/0x6767d3e0146098F53F617B87bC197A1cBF5027da/transactions I unlocked my account in geth and put the sendTransaction JSON-RPC call into an infinite loop and sent some 100.000 transactions. It filled the next 1-2 blocks with my ETH transfers but then didn't mine any more of my transactions. Tried different gas prices and gas settings. A lot showed in the explorer as "pending" but were never included.Does the mempool expire transactions after some time?

**ohraemez** 21:34
same here. tried sending 10k transactions. not all were mined and now i am getting the following message in geth when trying to send a transaction 
`INFO [12-06|21:32:00.145] Set the chain head                       number=40912 hash=9d8584..7b9f6f
WARN [12-06|21:32:01.207] Served eth_sendTransaction               conn=192.168.0.1:38018  reqid=13            t="544.378µs" err="block not found"`

**parithosh** 22:04
interesting, did you have some issue with the nonce maybe?

**parithosh** 22:04
agreed, new chainID and network info should come sometime tomorrow


### 2021-12-07

**m.kalinin** 08:20
<@&595685821026271242> may we pin this message?

**parithosh** 09:13
I've started planning the `merge-devnet-3`, you can track progress here: https://github.com/eth-clients/merge-testnets/issues/3

Aiming for genesis post lunch, high TTD (ideally hits tomorrow) to give people enough time to use the pre-merge chain + take part in the merge

**amichaines** 09:14
any idea why I can’t add the testnet network?
[attachment: IMG_2979.png]

**parithosh** 09:15
<@!694541718044934194> can you give us some info on if you are using the docker-compose files? are you able to send a request to 127.0.0.1:8545? And are you synced?

**amichaines** 09:15
for now I am just trying to add the network on my metamask but it says rpc url is wrong

**mariusvanderwijden** 09:16
Is your node running in the background?

**amichaines** 09:17
well I will start from 0 and try from a computer first. I tried to add the network from my cellphone 🙂

**mariusvanderwijden** 09:18
You need to setup your node locally first, otherwise metamask will not be able to connect to it. 
Don't think it its possible to run on a phone though

**amichaines** 09:19
that’s the point. will do. thanks for your support

**sky.cactus** 09:37
<@694541718044934194> Sorry for brushing you off earlier.  I didn't realize you were trying to help test The Merge.

**amichaines** 09:37
no prob:)

**ryg9705** 11:38
If you're using docker to run the nodes 127.0.0.1 is not your host machine but the container host. You can refer to "host.docker.internal" as host: https://stackoverflow.com/questions/24319662/from-inside-of-a-docker-container-how-do-i-connect-to-the-localhost-of-the-mach
Will add this to the documentation. I guess this is what people are running into.

**ryg9705** 11:47
No wait. Since we're not refering to the host machine from within the container it shouldn't be needed. Exposing the port should be enough. Added a PR for exposing the port.

**parithosh** 13:00
Configs for `merge-devnet-3` are up:
https://github.com/eth-clients/merge-testnets/tree/main/merge-devnet-3

Working on tooling and links, expect links soon. 

Genesis: 2PM CEST
altair: epoch 10
merge: epoch 20

TTD: 5000000000 (quite high so we can get usage on chain before ttd)

Currently running 20 nodes (slightly smaller testnet than previous week), so expect fewer peers. 

Combinations: 
Geth + {LH,Teku,Nimbus,Lodestar,Prysm}
Nethermind + {LH,Teku,Nimbus,Lodestar,Prysm}

No majority client this time, we need multiple combinations to work to finalize (LH: 55%, Teku: 15%, rest 5% each) - Taking some training wheels off this week 😄

**parithosh** 13:03
damn you lot are fast, i see 4 unknown peers already

**ohraemez** 13:20
It's possible that the nonce is the issue. If I fire of 10k transactions and not everyone gets mined, then get will try to send transactions with a nonce that is too high, right?
I tried to solve this issue by restarting geth and after that I started getting this block not found message.
I just tried it again, and the issue is reproducable.

**skylenet** 15:23
Additional tooling for the merge devnet 3 is live. Go checkout https://devnet3.themerge.dev/ . We're testing out a new way to roll out tooling and eventually testnets using kubernetes. If you're curious you can find more information about that here: https://github.com/skylenet/ethereum-k8s-testnets

**canbo3** 15:27
i was getting an error when i tried to start geth using docker image (in merge-devnet-3)
```
docker.errors.InvalidArgument: "host" network_mode is incompatible with port_bindings
```
I removed those 2 lines below from docker image file (docker-compose.geth.yml) and now geth is running
```
    ports:
      - "8545:8545"
```
Am I doing sth wrong?

**parithosh** 15:28
ah you need to remove the line `network_mode: host` if you use port maps

**parithosh** 15:28
you can't have both at the same time

**ryg9705** 16:07
Strange it worked when I tested the change locally without removing it.

**ryg9705** 16:09
https://github.com/timjp87/eth2.0-deposit-cli This branch can use --chain devnet3 to generate deposit data.

**ryg9705** 16:15
https://github.com/timjp87/staking-launchpad/tree/devnet3 This has the settings for the devnet but I'm struggeling a bit with the relative imports when hosting it statically even when defining a "homepage" in package.json.

**parithosh** 16:33
what's the error you're seeing?

**ryg9705** 16:41
https://storage.googleapis.com/mergedevnet-launchpad/index.html It's adding the localization /en to the url and then can't refer to the main page.

**parithosh** 16:46
navigating to https://storage.googleapis.com/en/ seems fine though

**ryg9705** 16:46
Ahh wait.. it's working.

**ryg9705** 16:47
Still strange because /en would be the bucket name something doesn't line up.

**ryg9705** 16:47
But since it's a single page app it's working I guess.

**ryg9705** 16:48
But you need to go over the index.html once.

**ryg9705** 17:01
Will publish a new version and try to fix it and also set the explorer urls for the devnet.

**parithosh** 17:11
thank you! 🙂

**chrishobcroft** 17:54
Hello, are there some instructions for how to deposit then start validating on merge-devnet-3?

**ryg9705** 18:25
<@!365524730628931598> Above I shared a link to a fork of the deposit-cli which can generate a deposit data json when using --chain devnet3. I also hosted a fork of the launchpad, you only need navigate to "Launchpad home" after accessing the index.html. Still needs a bit of polish. This should work when you also have set up your Metamask to connect to your local geth with the right chain ID to send the transaction.

**mariusvanderwijden** 19:19
Something broke on devnet-3, is someone from <@&595683849225240704> currently online to help us with investigation?

**parithosh** 19:26
Some <@&836981489430036500> help would be appreciated as well

**chrishobcroft** 19:42
cc. <@!491624610215886849>

**chrishobcroft** 19:42
cc. <@!425907307621122049> <@!425567222635954178>

**parithosh** 19:56
Writing the lighthouse bug:
I'm currently running lighthouse `latest-unstable`, image ID `262385b0499f`. 

Lighthouse nodes are failing to produce a block, and geth logs indicate an API incompatibility:
```
WARN [12-07|19:36:12.024] Served engine_forkchoiceUpdatedV1        conn=127.0.0.1:46956 reqid=1 t="59.302µs"  err="invalid argument 1: missing required field 'suggestedFeeRecipient' for PayloadAttributesV1"
``` 

Teku bug:
Nooo clue. Teku-nethermind proposes blocks and teku-geth doesn't. Logs don't indicate anything unhealthy, might need some help digging deeper.

**mahdiamer5272** 19:57
Hi

**canbo3** 20:19
My teku (paired with geth on devnet-3) node also writes an error message related with feeRecipient (for ExecutableDataV1)
```
2021-12-07 20:09:38.642 WARN  - Failed to verify execution payload for block 0xb80e7d1a54b21975cf60917d0449b5208c094f2d7729dbca318ce7b11a4b4737
java.util.concurrent.CompletionException: java.lang.IllegalArgumentException: Invalid remote response: -32602: invalid argument 0: missing required field 'feeRecipient' for ExecutableDataV1
....
```
(docker image: consensys/teku:develop)

**canbo3** 20:20
Similar logs on lighthouse client (docker image: sigp/lighthouse:latest-unstable)
```
WARN [12-07|20:18:21.453] Served engine_executePayloadV1           conn=127.0.0.1:51822 reqid=13            t="601.369µs" err="invalid argument 0: missing required field 'feeRecipient' for ExecutableDataV1"
```

**benjaminion** 20:24
If you are running the latest `:develop` (or master branch) of Teku then (aiui) you need to specify `--Xvalidators-suggested-fee-recipient-address <eth1 address>`. This was updated today to reflect the latest spec changes.

**canbo3** 20:25
previously i was using -Xvalidators-fee-recipient-address

**canbo3** 20:25
i tried to change it as -Xvalidators-suggested-fee-recipient-address  but then received an error message

**canbo3** 20:25
let me try again

**canbo3** 20:26
(i'm using docker image btw)

**parithosh** 20:27
Pawan is working on a fix for lighthouse, we'll announce info soon 🙂
and ben's right, setting the new flag shouldn't give you that error on teku, i can share the image i'm using if it helps

**parithosh** 20:27
teku: `parithoshj/teku:merge-b6d8129`

**canbo3** 20:28
thanks, i was using consensys/teku:develop

**ajsutton** 20:57
`consensys/teku:develop` should work but you need to make sure you have the latest version (`docker pull consensys/teku:develop`).

**ryg9705** 22:20
https://storage.googleapis.com/mergedevnet-launchpad/index.html This now works apart from having to navigate to "Launchpad home". Was able to get 3 deposits in which were mined. Unfortunately can't see them on the explorers because of the network issues, but my balance was updated in metamask.

**ajsutton** 22:20
I'm catching up on the fun of devnet-3 and not entirely sure what the actual canonical chain is.  Current state from what I can see:
- teku+nethermind remains broken because nethermind just keeps returning `SYNCING` forever (same problem we saw on devnet-2)
- teku+geth can sync "a" chain and is producing blocks and attestations. 
- forkmon shows teku+geth to be insync with lighthouse+geth and nimbus+geth, nimbus+nethermind and lodestar+nethermind
- block explorer seems to be following a different chain or just isn't syncing properly and isn't showing the teku+geth blocks.

So I think I believe forkmon and teku+geth is doing ok (there were some failures to produce blocks earlier which I'll try to dig into).

**parithosh** 23:29
things should stabilize on devnet-3 now. 

- agreed, nethermind had an update for me that i'm yet to apply, unsure if its related
- teku + geth seems to be on the right chain and doing things correctly now. unsure what changed compared to earlier when it failed to produce blocks.
- forkmon might be outdated right now, it doesnt handle updates too well. a restart should fix it to show the correct info 
- block explorer should have caught up now

- i've deployed pawan's lighthouse fix on the chain, so a ton of vals should be back up. for anyone else, use this branch for lighthouse: https://github.com/sigp/lighthouse/commits/merge-devnet-3

**ajsutton** 23:32
Closing the loop on the teku+geth block production failures - we were failing to produce the merge block itself. I've found one issue on the teku side but that wouldn't cause the failure we actually saw on the testnet so that needs some more work.


### 2021-12-08

**balkshamster** 02:23
Why was devnet-3 added?

**balkshamster** 02:28
I get this error:
```
ERROR: for a340eb38df74_geth  "host" network_mode is incompatible with port_binding
```
When I run docker-compose up for the following commit:
```
Merge: 166f9cf e5eb0dc
Author: Parithosh Jayanthi <parithosh.jayanthi@ethereum.org>
Date:   Tue Dec 7 20:40:02 2021 +0100

    Merge pull request #17 from jgresham/patch-2
    
    Remove extra quotes in docker compose environment file
```

**canbo3** 06:30
Please check your docker image file. You need to remove the last line `network_mode: host` or the two lines starting with ports & "8545:8545"

**errrr7609** 13:04
Hi, I just setup Ethereum node for testing (geth + lighthouse on Ubuntu). I sent request for the 100 eth. On the block explorer I can see that I have Balance = 100 ether but on Metamask not. Is that proper behavior?

**errrr7609** 13:04
[attachment: unknown.png]

**mariusvanderwijden** 13:10
Nope it's not, can you show me the log from your geth node?

**errrr7609** 13:38
Sure

**errrr7609** 13:40
[attachment: ethLogs.txt]

**mariusvanderwijden** 13:43
Your node is not synced, because you're running a newer version of lighthouse with an old version of geth
WARN [12-08|14:34:56.634] Served engine_executePayloadV1           conn=127.0.0.1:39468 reqid=1 t="341.817µs" err="invalid argument 0: missing required field 'feeRecipient' for ExecutableDataV1"
The geth version you're using is the correct one for devnet-2
But you might update it to the following branch `merge-devnet-4` so that you can join the new devnet

**errrr7609** 14:34
Well I checked it again but I have the newest version from merge-devnet-4 branch

**errrr7609** 14:34
[attachment: unknown.png]

**errrr7609** 14:35
also built once again but have same error

**mariusvanderwijden** 14:43
Try updating lighthouse to `merge-devnet-3`

**errrr7609** 14:44
ok

**canbo3** 19:36
my validators are attesting properly (according to logs).
even in "Validator History" window, there are only positive balance changes.
but i see a lot of missed attestations on https://beaconchain.merge-devnet-3.wenmerge.dev/

i've also checked top validator in "Validator Leaderboard".
same problem for the top one.
[attachment: Screenshot_2021-12-08_at_20.33.03.png]

**parithosh** 20:17
could you check here?
https://beaconchain.devnet3.themerge.dev/

we're running a forked version of the beaconchain explorer and deployed a fix on the newer infra but left the old one alone for emergiencies.

**canbo3** 20:35
here, everything seems ok. thanks 👍


### 2021-12-09

**canbo3** 13:02
i was running lighthouse and teku clients for a while with same validator set (939b7f3, 8762f86, 873ba1c, 8a97019, 860707a, 97fdcb6)
and slasher was enabled in lighthouse beacon node.

attestations didn't cause any trouble (i don't know if that's normal) until now.
but double proposals (from different validators) created slashing incidents.

so for your info,
those slashing incidents (validator 939b7f3 & 8762f86) were on purpose...

+++ EDIT: After running prysm slasher, all my remaining validators are immediately slashed because of Attestation Violation. 

https://beaconchain.devnet3.themerge.dev/validators/slashings

**parithosh** 14:14
thanks for handling the test case! 🙂
looks like nothing broke as a result, so happy outcome

**diegolosada** 15:51
Hi, Guys.

    I'm running Geth+Lighthouse and I'm getting a Bad Block on Geth:

########## BAD BLOCK #########
Chain config: {ChainID: 1337602 Homestead: 0 DAO: <nil> DAOSupport: false EIP150: 0 EIP155: 0 EIP158: 0 Byzantium: 0 Constantinople: 0 Petersburg: 0 Istanbul: 0, Muir Glacier: <nil>, Berlin: 0, London: 0, Arrow Glacier: <nil>, MergeFork: 100, Engine: unknown}

Number: 1240
Hash: 0xeabc85e83f7a66652798198dbd0bfd554eeb56d19180a2d931210c178a593a67

I'm on merge-devnet-3 branch (Lighthouse) and merge-devnet-4 branch (Geth)

I'm running these commands:

./go-ethereum/build/bin/geth init genesis.json  --datadir "datadir-lh"
./go-ethereum/build/bin/geth --datadir "datadir-lh" --http --http.api="engine,eth,web3,net,debug" --http.corsdomain "*" --networkid=1337602 --syncmode=full  --catalyst console

And:

./lighthouse/target/release/lighthouse   --spec mainnet   --testnet-dir ./   --debug-level info   beacon_node   --datadir ./testnet-lh1   --eth1   --http   --http-allow-sync-stalled   --metrics   --merge   --execution-endpoints http://127.0.0.1:8545   --enr-udp-port=9001   --enr-tcp-port=9001   --discovery-port=9001   --boot-nodes="enr:-Iq4QKuNB_wHmWon7hv5HntHiSsyE1a6cUTK1aT7xDSU_hNTLW3R4mowUboCsqYoh1kN9v3ZoSu_WuvW9Aw0tQ0Dxv6GAXxQ7Nv5gmlkgnY0gmlwhLKAlv6Jc2VjcDI1NmsxoQK6S-Cii_KmfFdUJL2TANL3ksaKUnNXvTCv1tLwXs0QgIN1ZHCCIyk

Do you see something wrong or should I open an issue?

**mariusvanderwijden** 15:57
This is a known issue, 1240 contains a Difficulty/Random transaction. If your node is not on the correct chainconfig it will break on this block. Could you try  the `merge-devnet-3` branch for geth?

**mariusvanderwijden** 15:57
You might need to nuke your datadir, but try it without nuking it first 🙂

**ajsutton** 21:00
To follow up on the attestations not getting you slashed, you do get away with that for a fair while because creating the *same* attestation in two places isn't slashable (you still only created one unique attestation).  But you get slashed as soon as you wind up producing different attestations for any reason (typically a block is received on time at one node and late at the other so you vote for a different head).


### 2021-12-10

**jmozah** 06:48
i ran geth-prysm,  geth-lighthouse and get-teku for devnet-3

**jmozah** 06:51
with the latest prysm (we also had the feeReceipt bug, its fixed in the latest kintsugi branch) and teku, iam getting`  invalid merkle root` error from geth

```
INFO [12-10|10:26:25.290] Inserted block                           number=1239  hash=22bb36..578cc1 txs=0 elapsed="50.966µs"
INFO [12-10|10:26:25.290] Skip duplicated bad block                number=1240  hash=eabc85..593a67
ERROR[12-10|10:26:25.290]
########## BAD BLOCK #########
Chain config: {ChainID: 1337602 Homestead: 0 DAO: <nil> DAOSupport: false EIP150: 0 EIP155: 0 EIP158: 0 Byzantium: 0 Constantinople: 0 Petersburg: 0 Istanbul: 0, Muir Glacier: <nil>, Berlin: 0, London: 0, Arrow Glacier: <nil>, Engine: unknown}

Number: 1240
Hash: 0xeabc85e83f7a66652798198dbd0bfd554eeb56d19180a2d931210c178a593a67
         0: cumulative: 75152 gas: 75152 contract: 0x67fC157cf79AF3d66A24D97A8fec285Abbdd9497 status: 1 tx: 0x7d4e741c6c946675f2939cba5daafe5357755ec040becfa17a973c9b371d3072 logs: [] bloom: 00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 state:


Error: invalid merkle root (remote: 8c7a81e3bd45e4baad3afbe7ff8f154db638adc70862c3447ffdafe86d8d781d local: 103b664512b152f0119087dd13c75ad770dee680eb9fd37ecf8e2e30f1360de9)
##############################
```

**jmozah** 06:52
nv, looks like someone already got this error

**jmozah** 07:17
- without nuking, tried merge-devnet-3 branch with geth-teku, same problem
- nuking geth and prysm dir,  tried merge-devnet-3 branch with geth-prysm, same problem
- nuking geth and teku dir,  tried merge-devnet-3 branch with geth-teku, same problem

**mariusvanderwijden** 07:49
Hmm :( let me take another look

**mariusvanderwijden** 09:43
Have you tried with the newest version? I pushed this fix yesterday: https://github.com/MariusVanDerWijden/go-ethereum/commit/7e766a6e183fb43507da7ee1da1c67c3967b3d04

**mariusvanderwijden** 09:52
Nvm, can reproduce

**mariusvanderwijden** 10:59
Alright, newest commit should fix it. If not `merge-devnet-4` branch should work regardless. `-3` just has a couple of optimizations

**diegolosada** 12:52
Hi, it works now with merge-devnet-3 with the newest commit (Geth+Lighthouse)

**diegolosada** 12:53
Going to try Nimbus and Prysm ASAP


### 2021-12-12

**muddlebee** 14:20
>     beacon_data/
>     execution_data/

these two folders inside `consensus-deployment-ansible/scripts/quick-run/merge-devnets` needs to be deleted on re-run.

Im writing a bash-script to automate the installation from docker to start/stop containers. I hope it will resolve this issue.

**balkshamster** 15:07
LMK when I can pull


### 2021-12-13

**jmozah** 05:39
With this commit and the latest in `merge-devnet-3 `(eb2f01ccf7dc925f1a01d746e71e135ef889cf09
- i could still see the  "Bad Block" issue in Geth when using with Prysm and Teku

With the latest commit in `merge-devnet-4` (dd90624af970ede198ee3a373fa7c6a4fe0dab1a)
- Geth is silent but Prysm says that the EL returned INVALID for that payload
- With Teku, Geth still reports the "Bad Block" in its logs

I am not able to test with lighthouse since its kintsugi branch still has the "feeRecipient" issue.

**jmozah** 05:40
which geth and lighthouse  branch and commit did you use?

**jmozah** 06:18
Anyone know which` dotnet` version to use to run Nimbus. i have 6.0.100 and throws this error
```
tpp.c:82: __pthread_tpp_change_priority: Assertion `new_prio == -1 || (new_prio >= fifo_min_prio && new_prio <= fifo_max_prio)' failed.
```

**jmozah** 06:23
I am using ubuntu 20.04, and` libsnappy-dev libc6-dev libc6` are all the newest version it says.

**diegolosada** 08:57
Both merge-devnet-3. Commits was the latest available at the time.

**mariusvanderwijden** 09:00
You might need to nuke geth's datadir and resync, but there should not be a bad block error

**diegolosada** 09:45
Worked with Nimbus as well. We are having problems with Prysm but it is a network issue, not related to this.

**jmozah** 12:10
I did nuke both the geth and prysm dirs

**mariusvanderwijden** 12:42
Weird... Which block is rejected?

**mariusvanderwijden** 12:43
Which syncmode do you use?

**jmozah** 16:12
I follow this document (https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw)
I am not sure about which bloc as it happens during intial sync. But it always happens around around 2100.
```
[2021-12-13 10:36:19]  INFO initial-sync: Processing block batch of size 14 starting from  0xb80e7d1a... 2113/40806 - estimated time remaining 59m42s blocksPerSecond=10.8 peers=3
[2021-12-13 10:36:19]  WARN initial-sync: Batch is not processed error=invalid payload
```
syncmode i am not sure. i start Geth as said in the above doc.

**jmozah** 16:56
at the same time i see this in Geth logs
```
WARN [12-13|22:24:10.040] Synchronisation failed, dropping peer    peer=9df6d12ec022bd7ed6bae21260362204e950f5e29520950cd98e14ccaf3d9564 err="retrieved hash chain is invalid: syncing canceled (requested)"
```

**jmozah** 17:18
I nuke all the directories ans resycn again always.
I see this error in branch merge-devnet-4 commit dd90624af970ede198ee3a373fa7c6a4fe0dab1a
Always the same block
```
########## BAD BLOCK #########
Chain config: {ChainID: 1337602 Homestead: 0 DAO: <nil> DAOSupport: false EIP150: 0 EIP155: 0 EIP158: 0 Byzantium: 0 Constantinople: 0 Petersburg: 0 Istanbul: 0, Muir Glacier: <nil>, Berlin: 0, London: 0, Arrow Glacier: <nil>, MergeFork: 100, Engine: unknown}

Number: 1240
Hash: 0xeabc85e83f7a66652798198dbd0bfd554eeb56d19180a2d931210c178a593a67
     0: cumulative: 75152 gas: 75152 contract: 0x67fC157cf79AF3d66A24D97A8fec285Abbdd9497 status: 1 tx: 0x7d4e741c6c946675f2939cba5daafe5357755ec040becfa17a973c9b371d3072 logs: [] bloom: 00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 state: 


Error: invalid merkle root (remote: 8c7a81e3bd45e4baad3afbe7ff8f154db638adc70862c3447ffdafe86d8d781d local: 103b664512b152f0119087dd13c75ad770dee680eb9fd37ecf8e2e30f1360de9)
##############################
```

**jmozah** 17:20
do you have the commit

**mariusvanderwijden** 17:20
Ah dd90 is broken, try eb2f01ccf7dc925f1a01d746e71e135ef889cf09

**jmozah** 17:20
1 sec

**jmozah** 17:25
ok. in this one i get  "invalid payload" as error, while executing the payload.

**mariusvanderwijden** 17:37
Hmm, try removing the datadir one last time please 🙈 Sorry for all that

**diegolosada** 17:51
This works for me.

**lightclient** 20:07
i'm a noob at running consensus clients, any idea where to start to debug this error importing genesis into lighthouse?
```
CRIT Failed to start beacon node             reason: Unable to parse genesis state SSZ: OffsetOutOfBounds(3916701587)
```

**parithosh** 20:10
could you give us some more info?

What flags are you using? What testnet is this for? Which genesis.ssz are you using?

**lightclient** 20:14
ah yes, context is good - i'm trying to add support for merging in hive and so i'm building off this PR: https://github.com/ethereum/hive/pull/481 so i'm using these flags: https://github.com/ethereum/hive/blob/f9c983ea4b33153c6b5374a8fcfc2277aa136b90/clients/lighthouse-bn/lighthouse_bn.sh#L44-L60

the genesis.ssz is being generated in hive

**lightclient** 20:18
this is my wip diff that has managed to make the genesis.ssz unreadable: https://github.com/ethereum/hive/compare/master...lightclient:merge-testnet?expand=1

**lightclient** 20:23
okay apparently it was cause by me change `ALTAIR_FORK_EPOCH = 10` to `ALTAIR_FORK_EPOCH = 0` <a:pepeMeltdown:840031953650581526>

**lightclient** 20:23
any idea why?

**ajsutton** 20:35
That will change the format expected in the genesis state. With Altair fork at 0 the genesis state must be an Altair state but if Altair fork is later the genesis state needs to be a phase0 state.

**ajsutton** 20:35
Last I checked proto’s testnet genesis creator tool only created phase0 states so I’ve wound up having to start from phase0 in my testnets.

**lightclient** 20:36
got it, thanks <@!340345049063882753> !

**kevin.k1502** 21:44
I am getting the following log errors while running Geth on Kintsugi merge-devnet-3.  I have port 30303 wide open.  The logs go on like this for hours and Geth never finds acceptable peers.  I see similar errors when running Nethermind.  Does anyone have any ideas?
[attachment: Screenshot_2021-12-13_133351.png]


### 2021-12-14

**jmozah** 03:51
Sorry for later reply, TZ diff between us
I  nuked the `datadir`  multiple times and i get the same result (INVALID) while doing ExecutePayload api with EL.
I inspected the offending EP, that was being passed to EL.
The transactions field was empty. I am not sure if this can trigger INVALID from EL.
All this is during `initial sync` of blocks from peers. Prysm received every batch and validates the EP and this EP fails.

I will do some debugging in Geth and see which condition is exactly triggering this and update you.

**jmozah** 08:13
<@!360491619402776577>  These are some observation that i saw.
Good News, I don't get any "Bad Blocks" in this commit eb2f01ccf7dc925f1a01d746e71e135ef889cf09.

Prysm and Teku seems to go bonkers when they encounter EL block 6836 (my guess is that's when we reach TTD).
In Prysm this is also the first time we call ExecutePayload().
I saw two scenarios in Prysm
 1) if Geth is still syncing and we call ExecutePayload() of block 6836,
     Even though Geth seems to sends a SYNCING message here (https://github.com/MariusVanDerWijden/go-ethereum/blob/merge-devnet-3/eth/catalyst/api.go#L276), we get a EOF in our 
     ExecutePayload() https response.  i caught the http response and saw this EOF.

2) If Geth has synced and then we call ExecutePayload() of block 6836,
      Geth finds our block as INVALID here (https://github.com/MariusVanDerWijden/go-ethereum/blob/merge-devnet-3/eth/catalyst/api.go#L288), and we get "invalid payload" from our 
     ExecutePayload(). Why geth finds our EP as invalid is not known.

I am using the commit eb2f01ccf7dc925f1a01d746e71e135ef889cf09.

**jmozah** 08:41
Happy to give more info or logs on this

**mariusvanderwijden** 08:46
Could you link me a branch for prysm and teku to try it out?

**alleria7777** 08:48
hello, could you share me a bootnode for devnet-3, my geth always Looking for peers

**jmozah** 08:50
--bootnodes enode://6b457d42e6301acfae11dc785b43346e195ad0974b394922b842adea5aeb4c55b02410607ba21e4a03ba53e7656091e2f990034ce3f8bad4d0cca1c6398bdbb8@137.184.55.117:30303

**alleria7777** 08:51
thanks a lot!

**jmozah** 08:54
Prysm: branch "kintsugi" , commit f84c95667c5a34d24f8ef3490ef6b5b29476bfb2
Teku:  branch "master" , commit 38d50575a1933355d8a4bf757d7cd7f2ea790a05    (the hacmd doc doesnt talk about any branch )
Geth: branch"merge-devnet-3", commit eb2f01ccf7dc925f1a01d746e71e135ef889cf09

**jmozah** 08:56
Lighthouse "kintsugi" branch still has the FeeReceipient bug, so i could not test with that

**mariusvanderwijden** 09:15
I did find this...
```diff
diff --git a/eth/catalyst/api.go b/eth/catalyst/api.go
index e127d068f..4ce0eaafe 100644
--- a/eth/catalyst/api.go
+++ b/eth/catalyst/api.go
@@ -46,7 +46,7 @@ var (
        VALID            = GenericStringResponse{"VALID"}
        SUCCESS          = GenericStringResponse{"SUCCESS"}
        INVALID          = ForkChoiceResponse{Status: "INVALID", PayloadID: nil}
-       SYNCING          = ForkChoiceResponse{Status: "INVALID", PayloadID: nil}
+       SYNCING          = ForkChoiceResponse{Status: "SYNCING", PayloadID: nil}
        UnknownHeader    = rpc.CustomError{Code: -32000, ValidationError: "unknown header"}
        UnknownPayload   = rpc.CustomError{Code: -32001, ValidationError: "unknown payload"}
        TTDNotReached    = rpc.CustomError{Code: -32002, ValidationError: "TTD not reached yet"}
```

**mariusvanderwijden** 09:16
Not sure how that ended up there 🤡 🥸

**mariusvanderwijden** 10:54
<@!306415870010327041> Looks like the `BaseFeePerGas` that you provide is wrong

**mariusvanderwijden** 10:55
```
{"parentHash":"0x629d50e058fb944e85c2c5c731259103e574386f36233d7c829c29069fba2cd8","feeRecipient":"0xa18fd83a55a9bedb96d66c24b768259eed183be3","stateRoot":"0xb7d22cb31932a6f71c241d4cda9d2cb7d77d15345745daa560e574989374d82f","receiptsRoot":"0x9096c39e962687d9898aff9d35f3156b29ed643e236d503a6623847a2d23c211","logsBloom":"0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000","random":"0x1d0ca87b370ccbe928fd7ca71a3b3d284376ccd39d85a599d773217b19ad8e09","blockNumber":"0x1ada","gasLimit":"0x7a1200","gasUsed":"0x78bbb0","timestamp":"0x61afcb8c","extraData":"0x","baseFeePerGas":"0x7","blockHash":"0x31b1de7cbd0ae927ea5423bd185281dee9469874c27818880d44b8efedeb889f","transactions":["0x ...
```
This is what you provide

**mariusvanderwijden** 10:55
and this is the correct block
[attachment: message.txt]

**mariusvanderwijden** 10:56
Which produces the following error:
`"blockhash mismatch, want 31b1de7cbd0ae927ea5423bd185281dee9469874c27818880d44b8efedeb889f, got c33e08881bd3a5e17e3abb28e479f29a519e290bf9b3a4e69dd2c30a6b3dbd29"`

**mariusvanderwijden** 10:59
Yep, when I hardcode the basefee to 263, the block is correctly imported and the sync fails on the next block with basefee `27` (according to prysm) but `295` in reality

**jmozah** 12:42
Awesome. i looked at it this morning and i didn't see it too :-). Happens.

**jmozah** 12:43
Beautiful. Thanks for identifying our bug. 
A bug for a bug makes the world a better place.

**terencechain** 13:09
https://github.com/prysmaticlabs/prysm/blob/f84c95667c5a34d24f8ef3490ef6b5b29476bfb2/beacon-chain/blockchain/process_block.go#L641 It's been one of our todo. Thank you 🙂

**jmozah** 16:24
i fixed this, now the block is accepted but i get some errors
```
INFO [12-14|21:52:34.907] Ignoring already processed block         number=11289 hash=f8c77d..2aec82
INFO [12-14|21:52:34.910] Setting head                             head=f8c77d..2aec82
INFO [12-14|21:52:34.912] Set the chain head                       number=11289 hash=f8c77d..2aec82
ERROR[12-14|21:52:34.912] Failed to reset txpool state             err="missing trie node e66110f5014e2ab974dce4127afd87e69fddbefcd0e5e46d129fbbf8e3bce899 (path )"
ERROR[12-14|21:52:34.912] Failed to create mining context          err="missing trie node e66110f5014e2ab974dce4127afd87e69fddbefcd0e5e46d129fbbf8e3bce899 (path )"
```

**jmozah** 16:25
Just concerned about the ERROR above, otherwise i dont see any other error in Geth or Prysm

**mariusvanderwijden** 16:27
Yeah I've seen that too, but it's more an issue of the txpool and should not impede node operation

**jmozah** 16:27
Thanks. That helped.


### 2021-12-15

**jmozah** 07:01
when EL is syncing and we try to to get`ethclient.SyncProgress` from Geth, we get this error
```
error=json: cannot unmarshal string into Go struct field SyncProgress.CurrentBlock of type uint64
```

**mariusvanderwijden** 07:59
We changed the format of the sync progress jnternally to better reflect what is going on with snap sync and didn't update the ethclient yet. Will fix

**redpill_tw** 08:36
I am running merge-devnet-3 with geth and lighthouse. All looks good apart from this repeating error.ERROR[12-15|08:34:56.160] Snapshot extension registration failed   peer=968fed87 err="peer connected on snap without compatible eth support"

**m.kalinin** 08:47
Moving a discussion from <#692062809701482577> https://discord.com/channels/595666850260713488/692062809701482577/920365953232019456

<@!360491619402776577> <@!199561711278227457> may have valuable input on this tool as they are contributing a lot of efforts into Merge testing and devnets

cc  <@!316784424593129472>

**mariusvanderwijden** 09:11
This is a known issue. Since a lot of projects are forking geth, they will rename the networking protocol `eth` to something else. 
If they connect to your node, we will reject them, because they have `snap` but not `eth` network protocols and throw this error.
It should be downgraded to a warning, but there's some additional complexity. Best to just ignore it.

**mariusvanderwijden** 09:35
<@!316784424593129472> Your screenshots already look really useful to me. Would be great to also get info about the head blocks, (`eth.getBlock("latest")`) maybe bad blocks?, total difficulty, last pow block hash/ number of merge block

**parithosh** 09:52
yea that would be useful, especially when there are bad blocks. Also how many ELs and CLs can we connect to this? Is the idea that it represents info from 1 client or a bunch?

**parithosh** 10:16
fyi, i'd be taking down the 2 week's old devnet `merge-devnet-2` later today if there's no objection. So all testing should happen on `merge-devnet-3`(last weeks) and eventually on `kintsugi` from tomorrow.

**jmozah** 13:53
Thanks

**johns4** 17:10
<@!360491619402776577> <@!199561711278227457> Thanks for feedback! I'll can get working on <@!360491619402776577> 's feedback. <@!199561711278227457> I can definitely add the ability to connect multiple clients. What are some things you'd like to see with regards to this? Would a view where you can see the current status & state of each client be useful? What values would you want for each EL and CL?

**johns4** 17:16
Code is available here https://github.com/jgresham/ethvis, ipfs link here too. Documentation needs some work, but there are a few commands documented to get it running https://github.com/jgresham/ethvis#run-ethvis-locally.


### 2021-12-16

**parithosh** 15:33
The new testnet is live, we're past the merge epoch and just waiting for TTD now. All the info can be found here: https://kintsugi.themerge.dev

**canbo3** 15:58
on the new testnet,
when i try to send 32 eth to deposit contract (0x4242424242424242424242424242424242424242) using metamask, i get an error: "invalid sender"
```
WARN [12-16|15:54:03.668] Served eth_sendRawTransaction            conn=127.0.0.1:36608 reqid=1410551748998 t="217.144µs" err="invalid sender"
```

**mariusvanderwijden** 16:03
You need to change the network id on metamask

**canbo3** 16:03
right

**mariusvanderwijden** 16:04
to 1337702

**ryanleeschneider** 17:53
I have a geth/teku pair synced now

**ryanleeschneider** 17:54
hmm but just saw:

```
TTDD reached
ERROR[12-16|17:53:24.324]
########## BAD BLOCK #########
Chain config: {ChainID: 1337702 Homestead: 0 DAO: <nil> DAOSupport: false EIP150: 0 EIP155: 0 EIP158: 0 Byzantium: 0 Constantinople: 0 Petersburg: 0 Istanbul: 0, Muir Glacier: <nil>, Berlin: 0, London: 0, Arrow Glacier: <nil>, MergeFork: 100, Engine: unknown}

Number: 7234
Hash: 0x2db4178ecde1d213c68ffd24f220af055282844143c371a0efe60c938486abd4
         0: cumulative: 21004 gas: 21004 contract: 0x0000000000000000000000000000000000000000 status: 1 tx: 0xa1479c38a5eeb8197b9af5f17810c1074d89ff2ed27110cde13298ee0165c607 logs: [] bloom: 00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 state:


Error: invalid merkle root (remote: 99420179093b585df3b842b08fd90383ab8eb47f433465ccd92c516d6bffa280 local: a000b42cdd58db6ba2e124e293c4008e8de0af07e2d0a2f1b8b2c3674a37f8e0)
##############################
```

**mariusvanderwijden** 17:55
yeah, seems like besu is creating some invalid blocks at the moment

**tbenr** 18:01
seems we have problems

**tbenr** 18:02
-32000: invalid merkle root

**mariusvanderwijden** 18:02
teku-geth seems good afaict

**tbenr** 18:02
which node are you looking?

**mariusvanderwijden** 18:03
The block explorer

**mariusvanderwijden** 18:03
https://beaconchain.kintsugi.themerge.dev/blocks?q=teku-geth

**tbenr** 18:05
right, looking good 🙂

**ryanleeschneider** 19:00
are multi-block reorgs expected when a validator produces a bad block?  I'm not seeing anything in my geth logs but my indexing code is detecting a reorg, havent fully debugged on my side yet though

**mariusvanderwijden** 19:01
There are multi block reorgs on the beaconchain yes

**mariusvanderwijden** 19:02
It looks like some nodes are not reacting to bad blocks very gracefully. Once there's a bad block, there are usually a few missed slots afterwards

**diegolosada** 20:36
I'm getting bad blocks as well: Number: 7802 and 7816. Is it ok? (Geth+Lighthouse)

**mariusvanderwijden** 20:37
Yes, Besu is creating bad blocks

**mariusvanderwijden** 20:37
It's not an issue

**mariusvanderwijden** 20:38
The only issue is that it seems that lighthouse won't reorg the chain if they receive a bad block, so they will only create a block on top once another client reorged the beacon chain

**diegolosada** 20:57
ok, thanks!

**ryanleeschneider** 21:31
I don't see any related logs in geth but I have a toy program grabbing all the "details" of every block (e.g. receipts for all the txs, etc) that seemed to get back a non-JSON empty response for one of the tx receipts in block 7913, but I can't reproduce.  Just curious if others are exercising the RPCs as well.

**mariusvanderwijden** 21:32
I'm just constructing and sending transactions, no other RPC's for me

**ryanleeschneider** 21:56
Is there a preferred start/stop order between the EL and CL when restarting nodes?  My guess is start EL then CL, stop is CL then EL, and that seems to be what works w/ my testing so far.

**mariusvanderwijden** 21:58
Yes, that seems to be the best order. CL's are not really great a handling a missing EL


### 2021-12-17

**terencechain** 15:02
Kintsugi faucet is down
[attachment: Screen_Shot_2021-12-17_at_7.01.59_AM.png]

**terencechain** 15:34
^ works now 🙌

**tbenr** 16:05
deposit contract should be followed quite quickly right? ETH1_FOLLOW_DISTANCE: 16

**tbenr** 16:06
I don't see my deposit included yet 🤔

**tbenr** 16:09
deposited 2h ago https://explorer.kintsugi.themerge.dev/tx/0x8bddaf7319f6346a664ca57a7834b228e6edd0bf45686a8d4a86f880f51d7d16

**tbenr** 16:16
EPOCHS_PER_ETH1_VOTING_PERIOD: 64 😿

**parithosh** 16:38
It should show up on the beacon explorer soon 🙂

We do have a bug with the forked beaconchain explorer where it shows valid deposits as invalid, we haven't had time to debug it yet.

**ryanleeschneider** 20:47
Any idea what `beacon chain gapped` warnings are about?

```
INFO [12-17|02:33:12.196] Set the chain head                       number=9413 hash=c301ac..555598
WARN [12-17|02:33:36.111] Beacon chain gapped                      head=8146           newHead=9415
...
WARN [12-17|20:40:22.731] Beacon chain gapped                      head=9522           newHead=9526
WARN [12-17|20:40:22.732] Beacon chain reorged                     tail=9526 newHead=9526
WARN [12-17|20:40:22.732] Beacon chain forked                      ancestor=9526 hash=640a96..97a363 want=0b79e4..83ec71
WARN [12-17|20:40:22.733] Beacon chain gapped                      head=9527           newHead=9529
WARN [12-17|20:40:22.734] Beacon chain reorged                     tail=9529 newHead=9526
WARN [12-17|20:40:22.734] Beacon chain reorged                     tail=9526 newHead=9526
WARN [12-17|20:40:22.735] Beacon chain reorged                     tail=9526 newHead=9522
WARN [12-17|20:40:22.735] Beacon chain gapped                      head=9522           newHead=9533
```

I had a ton of them in my geth logs, _but_ it might be because I'd left `screen` in copy mode so maybe geth was blocked trying to write to stdout?  Did anyone else see logs like this a couple minutes ago?  I do also see that my teku logs are reporting lots of empty blocks around the same time period.

**ryanleeschneider** 20:49
In fact it looks like my blocks were empty as far back as my scroll buffer goes which was ~3h or so until here:

```
20:42:40.055 INFO  - Slot Event  *** Slot: 9488, Block:    ... empty, Epoch: 296, Finalized checkpoint: 294, Finalized root: fac211..521e, Peers: 62
20:42:52.053 INFO  - Slot Event  *** Slot: 9489, Block: 3077ee..1e56, Epoch: 296, Finalized checkpoint: 294, Finalized root: fac211..521e, Peers: 62
```

**ryanleeschneider** 20:53
Ya I'm _pretty_ sure this was caused by my ssh session timing out while screen was in copy mode and thus blocking geth from writing to stdout since for example 9488 looks fine at https://beaconchain.kintsugi.themerge.dev/block/9488

**ryanleeschneider** 20:54
I'm actually impressed it recovered ok w/o me needing to restart anything 🙂


### 2021-12-18

**seamonkey82** 06:15
Attempting to submit a validator deposit, but I keep getting this:
```
➜  eth ./devnet_deposits.sh 
USE AT YOUR OWN RISK
Are you sure you've double checked the values and want to make this deposit? y
Sending deposit for validator "m/12381/3600/0/0/0" "85c256fb6d5cb7ec372396fe3204a8386540f05023c9474d21158403ca92b0eaa39493b5bb4e89fffbcc8ba584e36441"
Failed to send deposit: net/http: nil Context
Sent deposit for validator "m/12381/3600/0/0/0" "85c256fb6d5cb7ec372396fe3204a8386540f05023c9474d21158403ca92b0eaa39493b5bb4e89fffbcc8ba584e36441"
```

**mariusvanderwijden** 07:55
Had the same issue with the downloaded version of ethereal. It worked once I built from source. You can also try to use the pathto  the geth.ipc (in startup log) instead of 127.0.0.1 in the script

**seamonkey82** 20:32
I hit the faucet enough to cover eight validators.  Provided that I maintain my validators and promise to properly exit them if I choose to stop running them, is there a particular limit I should restrict myself to?  I figured I should ask as a matter of etiquette.

**parithosh** 20:51
I guess it just depends on what you are trying to test or what you need the validators for 🙂
If you are testing some sort of infra, then feel free to onboard as many validators as needed to meaningfully test it.

**seamonkey82** 21:01
I'm a non-dev validating purely to be a part of the process.  I think my only "need" to run more validators would be to increase the chances of getting that sweet proposer cred. 😁  So... eight's probably enough, eh?

**parithosh** 21:45
haha 😄
Considering how few external validators there are currently, you'd definitely have some street cred 🙂

It would be great if you could write down the steps you used to get it up and running, your perspective would definitely be different. Or have a look at some of the other testing scenario's we have in the doc, maybe some seem interesting to you.


### 2021-12-19

**seamonkey82** 01:58
I used both the hackmd guide and Remy's as a reference, but the vast majority of my configuration doesn't match up with Remy's guide.  Nonetheless, I tried to provide some notes to help others until Remy adds validator configuration to his guide.  
https://www.reddit.com/r/ethstaker/comments/riacuf/the_kintsugi_public_merge_testnet_is_live_and/hp44rhz/

**seamonkey82** 05:41
Mostly running smoothly, but just happened to catch this in my validator log.
`Dec 19 00:37:28.002 CRIT Error during attestation routine        slot: 19362, committee_index: 16, error: "All endpoints failed http://localhost:5053/ => RequestFailed(\"Failed to produce attestation data: ServerMessage(ErrorMessage { code: 500, message: \\\"INTERNAL_SERVER_ERROR: optimistic head hash 0x77bd51fee236d3a4aba8935bfac8fb8bd0ac752a7df2a60024569a721dd67f80 has not been verified by the execution layer\\\", stacktraces: [] })\")", service: attestation`

**seamonkey82** 05:45
Looks like a succession of `blockhash mismatch` errors in the eth1 node caused both nodes to fall out of sync temporarily.

**parithosh** 12:47
I see the same on one of my lighthouse-geth nodes (`lighthouse-geth-6`). It'd be great if someone from <@&595683849225240704> and or <@!360491619402776577>  can look into it whenever you have time. 

`lighthouse-geth-6` still fails to produce slots and shows this in the logs:
```
Dec 19 12:44:56.005 CRIT Failed to produce sync contribution     error: All endpoints failed http://127.0.0.1:4000/ => Unavailable(Offline), http://127.0.0.1:4000/ => RequestFailed(ServerMessage(ErrorMessage { code: 500, message: "INTERNAL_SERVER_ERROR: optimistic head hash 0x3dc6cce3401e66621a72c0eb208bd4c27375761e04b2cbdc021668b30c4197d1 has not been verified by the execution layer", stacktraces: [] })), beacon_block_root: 0x1faf5da70d152f48eb4bae679aa2d27ab669f2ed20aabebc87f46676ea299859, slot: 21499, service: sync_committee
```

seeing the same on another random lighthouse-geth node `kintsugi-lighthouse-geth-21`. Seems like it could be a pattern.

Testnet is still finalising as expected, so it could be some edge case that was triggered.

**parithosh** 12:49
by comparison i don't see any negative logs on `teku` nodes, so it could be related to optimistic sync.

**parithosh** 12:52
(these lighthouse-geth nodes haven't been touched since genesis, so the issue seems to have manifested during regular network operation)

**blazedup123** 14:25
Can someone loan me 50-100 ropsten eth for testing a casino bankroll? I'll send it back in 2 days along with a thank you present

**mpj** 17:52
Send me your address <@790865406771724308>

**blazedup123** 17:55
Will dm thanks


### 2021-12-20

**alleria7777** 02:27
Prysm is always being  reorged

**alleria7777** 02:28
WARN [12-20|10:27:07.217] Beacon chain reorged                     tail=7052 newHead=7052

**alleria7777** 02:28
time="2021-12-20 10:28:21" level=warning msg="Range is not processed" error="Range had no valid blocks to process" prefix=initial-sync
time="2021-12-20 10:28:21" level=info msg="Processing block 0xdaf0940d... 1440/25616 - estimated time remaining 14m8s" blocksPerSecond=28.5 peers=4 prefix=initial-sync
time="2021-12-20 10:28:21" level=warning msg="Range is not processed" error="Range had no valid blocks to process" prefix=initial-sync
time="2021-12-20 10:28:25" level=info msg="Processing block 0x8b1527c5... 1504/25617 - estimated time remaining 34m29s" blocksPerSecond=11.7 peers=4 prefix=initial-sync
time="2021-12-20 10:28:25" level=info msg="Processing block 0x6a891025... 1536/25617 - estimated time remaining 31m6s" blocksPerSecond=12.9 peers=4 prefix=initial-sync
time="2021-12-20 10:28:26" level=warning msg="Range is not processed" error="Range had no valid blocks to process" prefix=initial-sync

**stevencook** 07:01
I see this pretty frequently as well (running lighthouse+geth), and geth look something like this when it happens:
```
INFO [12-20|06:40:48.282] Setting head                             head=bd25b6..2a5540
INFO [12-20|06:40:48.282] Set the chain head                       number=29802 hash=bd25b6..2a5540
WARN [12-20|06:41:00.354] Served engine_executePayloadV1           conn=<snip>:32904 reqid=1 t="185.187µs" err="blockhash mismatch, want 7ef1f1cfb92582d01cc2f6e2ae1a67547c898dbdac17076e1d232935382fc22e, got fd65f21b1b3f24c400a566a06c4156c0e93ef128bb2131a406dd53dd1386ec42"
INFO [12-20|06:41:00.562] Setting head                             head=7ef1f1..2fc22e
WARN [12-20|06:41:00.562] Served engine_forkchoiceUpdatedV1        conn=<snip>:32904 reqid=1 t="310.787µs" err="Server error"
INFO [12-20|06:41:37.960] Inserted block                           number=29794 hash=90e0d6..416db8 txs=22 elapsed=2.623ms
WARN [12-20|06:42:13.463] Served engine_executePayloadV1           conn=<snip>:32904 reqid=1 t="205.476µs" err="blockhash mismatch, want 1ac8a03089b88b0d8adde8f102e488ba6654318afda07a2f5efbd50605bca5cb, got 5d0468178222cd96ebae142ed4cf133cdc17914f0de4c7c556c498de2ea80584"
INFO [12-20|06:43:25.541] Inserted block                           number=29803 hash=29b484..6be66b txs=17 elapsed=3.026ms
INFO [12-20|06:43:36.411] Inserted block                           number=29804 hash=11eed9..6419ef txs=1  elapsed="816.542µs"
```

**stevencook** 07:02
and lighthouse bn has logs something like this:
```
Dec 20 06:41:00.328 INFO New block received                      root: 0x71b58169f4dd743fcd936704615b50825188f5505d0b9d4ca7fedf175fe5292a, slot: 26880
Dec 20 06:41:06.001 WARN Head execution payload is unverified    execution_block_hash: 0x7ef1f1cfb92582d01cc2f6e2ae1a67547c898dbdac17076e1d232935382fc22e, service: slot_notifier
Dec 20 06:41:06.001 INFO Synced                                  slot: 26880, block: 0x71b5…292a, epoch: 840, finalized_epoch: 838, finalized_root: 0x7df6…6a87, exec_hash: 0x7ef1…c22e (unverified), peers: 39, service: slot_notifier
Dec 20 06:41:16.002 WARN Error processing HTTP API request       method: GET, path: /eth/v1/validator/attestation_data, status: 500 Internal Server Error, elapsed: 281.521µs
Dec 20 06:41:18.001 WARN Head execution payload is unverified    execution_block_hash: 0x7ef1f1cfb92582d01cc2f6e2ae1a67547c898dbdac17076e1d232935382fc22e, service: slot_notifier
Dec 20 06:41:18.001 INFO Synced                                  slot: 26881, block:    …  empty, epoch: 840, finalized_epoch: 838, finalized_root: 0x7df6…6a87, exec_hash: 0x7ef1…c22e (unverified), peers: 39, service: slot_notifier
Dec 20 06:41:30.001 WARN Head execution payload is unverified    execution_block_hash: 0x7ef1f1cfb92582d01cc2f6e2ae1a67547c898dbdac17076e1d232935382fc22e, service: slot_notifier
Dec 20 06:41:30.001 INFO Synced                                  slot: 26882, block:    …  empty, epoch: 840, finalized_epoch: 838, finalized_root: 0x7df6…6a87, exec_hash: 0x7ef1…c22e (unverified), peers: 39, service: slot_notifier
Dec 20 06:41:37.470 INFO New block received                      root: 0x93663dbf02cc79719dcd6cd7e16079e1943be4cc1b97218bbf6047e06f646e75, slot: 26883
Dec 20 06:41:40.001 WARN Error processing HTTP API request       method: GET, path: /eth/v1/validator/attestation_data, status: 500 Internal Server Error, elapsed: 165.106µs
Dec 20 06:41:40.002 WARN Error processing HTTP API request       method: GET, path: /eth/v1/validator/attestation_data, status: 500 Internal Server Error, elapsed: 237.546µs
```

**remyroy** 12:42
Is there a fork of the launchpad for Kintsugi?

**smokesnft** 13:28
User here, willing to help test this puppy out.

**mariusvanderwijden** 13:50
not yet afaik, there was a fork for a devnet if I remember correctly

**mariusvanderwijden** 13:51
here

**remyroy** 13:51
Thanks

**remyroy** 13:57
If you are not scared of reading some manuals and exploring on your own, check out the main guide to connect to the Kintsugi testnet: <https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw> . If you want a little more instructions and details but only for Geth+Lighthouse, check out my guide <https://github.com/remyroy/ethstaker/blob/main/merge-devnet.md> to get started.

**stevencook** 15:18
Thanks for putting together https://kintsugi.themerge.dev/ and https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw .  It was very easy to follow and I was able to get everything running in my kubernetes environment within 2 hours.

**stevencook** 15:19
<@!360491619402776577> very very helpful 🙂

**parithosh** 16:03
If You're in the k8s ecosystem, consider using our helm charts and help us improve it :)

https://github.com/skylenet/ethereum-helm-charts

**stevencook** 16:10
thanks i will commit to testing some of this - i've been in the k8s ecosystem for ~6 years now

**nico_sz** 16:42
I started to play with Brownie on Kintsugi :
```
# brownie networks add Ethereum kintsugi  host=https://rpc.kintsugi.themerge.dev/ chain_id=1337702

# mkdir /tmp/testingthemerge ; cd /tmp/testingthemerge
# brownie init

# brownie console --network kintsugi
```
```
>>> accounts.add()

<LocalAccount '0x72...'>
>>> accounts[0].balance()
0
```

Copy the created account and go to the faucet:
https://faucet.kintsugi.themerge.dev/

```
>>> accounts[0].balance()
50000000000000000000

"""Create a new account"""
>>> accounts.add()
"""Send some Ether"""
>>> accounts[0].transfer(accounts[1], "1 ether")
...
>>> accounts[1].balance()
1000000000000000000
```

**nico_sz** 16:43
If you thing it could be useful I can write a doc somewhere.

**stevencook** 17:11
seems to resolve after a re-org, so perhaps another client is submitting an invalid block?
```
Dec 20 06:43:30.001 WARN Head execution payload is unverified    execution_block_hash: 0x7ef1f1cfb92582d01cc2f6e2ae1a67547c898dbdac17076e1d232935382fc22e, service: slot_notifier
Dec 20 06:43:30.001 INFO Synced                                  slot: 26892, block:    …  empty, epoch: 840, finalized_epoch: 838, finalized_root: 0x7df6…6a87, exec_hash: 0x7ef1…c22e (unverified), peers: 39, service: slot_notifier
Dec 20 06:43:36.357 INFO New block received                      root: 0x0b6e29bcd4a85bb5aa3f1b22697ebc38e23f455b65968a3a36bf68cce677b8d1, slot: 26893
Dec 20 06:43:36.483 WARN Beacon chain re-org                     reorg_distance: 1, new_slot: 26893, new_head: 0x0b6e…b8d1, new_head_parent: 0x1f18…8376, previous_slot: 26880, previous_head: 0x71b5…292a, service: beacon
Dec 20 06:43:42.001 INFO Synced                                  slot: 26893, block: 0x0b6e…b8d1, epoch: 840, finalized_epoch: 838, finalized_root: 0x7df6…6a87, exec_hash: 0x11ee…19ef (verified), peers: 39, service: slot_notifier
Dec 20 06:43:54.001 INFO Synced                                  slot: 26894, block:    …  empty, epoch: 840, finalized_epoch: 838, finalized_root: 0x7df6…6a87, exec_hash: 0x11ee…19ef (verified), peers: 39, service: slot_notifier
Dec 20 06:44:04.029 INFO Unaggregated attestation                validator: 72173, src: api, slot: 26895, epoch: 840, delay_ms: 24, index: 4, head: 0x0b6e29bcd4a85bb5aa3f1b22697ebc38e23f455b65968a3a36bf68cce677b8d1, service: val_mon
Dec 20 06:44:06.001 INFO Synced                                  slot: 26895, block:    …  empty, epoch: 840, finalized_epoch: 838, finalized_root: 0x7df6…6a87, exec_hash: 0x11ee…19ef (verified), peers: 39, service: slot_notifier
Dec 20 06:44:08.101 INFO Attestation included in aggregate       validator: 72173, src: gossip, slot: 26895, epoch: 840, delay_ms: 90, index: 4, head: 0x0b6e29bcd4a85bb5aa3f1b22697ebc38e23f455b65968a3a36bf68cce677b8d1, service: val_mon
```

**johns4** 18:47
Do you use this to run all combinations of ECs and CCs? I'd like to know your setup.

**johns4** 18:51
Anyone know what would be the best way to detect from subscription or get "bad blocks" from the RPC JSON apis?

**parithosh** 20:17
Currently we use ansible to get all client combinations up. We're slowly moving to a full kubernetes setup. Currently the tooling and some node combinations are running on k8s.


### 2021-12-21

**moon_223** 03:51
Hi. I am running Kintsugi testnet. I setup --mine --miner.etherbase 0xabcde... in GETH options,
today I got proposal, but miner is displayed 0x000000... (not  my etherbase address. it's default address. ) in Block Explorer.
Does anyone know how setup etherbase address in geth to get 'Priority Fee/Tip' ?

**moon_223** 03:51
my Geth version is 
Version: 1.10.14-unstable
Git Commit: d99ac5a7d250c0f3ea6adafcf816f1156ab7860b
Git Commit Date: 20211214

**bronnan** 03:52
are you all testing on the same hardware you are using for your validators?

**moon_223** 03:53
and I use lighthouse(Lighthouse v2.0.1-9be3d4e)

**moon_223** 03:53
yes. I am running all of it on same hardware.

**stevencook** 05:04
i thought for lighthouse you set this in the `--fee-recipient` config flag for the beacon node
```
        --fee-recipient                  Once the merge has happened, this address will receive transaction fees
                                         collected from any blocks produced by this node. Defaults to a junk address
                                         whilst the merge is in development stages. THE DEFAULT VALUE WILL BE REMOVED
                                         BEFORE THE MERGE ENTERS PRODUCTION
```
i set it, but it isn't having any effect for me either

**stevencook** 05:04
my guess is it isn't complete in-code... let me check

**stevencook** 05:08
https://github.com/sigp/lighthouse/blob/unstable/beacon_node/src/config.rs#L19-L22

**moon_223** 05:13
thank you your opinions.
https://explorer.kintsugi.themerge.dev/blocks
there are some custom miner address in kintsugi blocks, so I am curious this code is released in dev branch or not.

**stevencook** 05:13
in some lighthouse ones or kintsugi in general?

**moon_223** 07:48
I used GETH+Lighthouse. I  got 4 proposals, but all of it, my proposal's blocks didn't apply my miner.etherbase options (it's default address 0x000000...)

**moon_223** 07:51
it's Block at Slot : https://beaconchain.kintsugi.themerge.dev/block/31587
it's Block https://explorer.kintsugi.themerge.dev/block/33812/transactions

**alleria7777** 09:51
ERRO Beacon node is configured for a different network, our_genesis_fork: [0, 0, 0, 0], bn_genesis_fork: [96, 0, 0, 105], endpoint: http://localhost:5052/

**alleria7777** 09:52
I used GETH+Lighthouse, and had imported validator key, but got this error

**pawandhananjay** 10:14
looks like you are pointing your vc to a different `testnet-dir` than the bn

**stevencook** 15:13
that was my point though - when you say you see some with a fee recipient (miner), it is possible none of the lighthouse implementations are

**moon_223** 16:21
Oh, I see.  I checked your github link. it seems it's not implemented in lighthouse side.  
I will try another CL Client. Thank you 👍

**caotic8721** 16:49
hello , i have this error "Error while processing the terminal-total-difficulty-override=5000000000 parameter: Parsed integer outside of valid range
Try nimbus_beacon_node --help for more information.
" when trying to follow the tutorial at https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw#Connect-Geth-Nimbus

**johns4** 16:59
If anyone will find a UI that connects to local clients useful, I am working on one and would like input/feedback! available here https://ethvis.xyz/ or you can run locally.

**tersec** 16:59
what kind of platform are you running on?

**tersec** 16:59
(OS, bitness)

**johns4** 17:03
If anyone can point me in the right direction with regards to finding "bad blocks" using json rpc apis, that'd be greatly appreciated. Or any blocks that one might like warned or highlighted.

**caotic8721** 17:04
Raspbian 32 bit

**tersec** 17:06
As a general note, we (Nimbus) encouraging using 64-bit Raspbian/Raspberry Pi OS. But this should work.

**tersec** 17:06
Looking into it.

**tersec** 17:07
It's likely because the TTD override is outside the 32-bit integer range, and for some yet-to-be-determined reason, that's constraining the parameter parsing.

**caotic8721** 17:18
Yes i plan to run Ethereum on ARM image which is based on ubuntu-server 64bit in the future but i wanted to try first to setup from sratch with my current setup and understand what were the steps to make it work

**caotic8721** 17:18
Ok thanks

**tersec** 18:29
pushed an update to the `kintsugi` branch which should avoid the codepath causing that

**tersec** 18:29
so should work as well on 32-bit platforms as 64-bit platforms

**caotic8721** 18:49
OK I will tr

**caotic8721** 18:49
try

**caotic8721** 18:49
thanks

**caotic8721** 20:14
Its working

**maddiaa** 20:26
hey guys, I'm looking to spin up 50-60 validators, but I'm having no luck with the facet, are there any whales I could dm to get some kintsugi eth?

**parithosh** 20:28
send me an address and i can send you kiEth

**maddiaa** 20:32
amazing thank you dmed <@199561711278227457>

**redpill_tw** 22:54
I got an Internal Server Error trying to use the faucet. If you could send some KiEth pls?
0x4B8c833e4E6d9Ad4154754412d549639B564338C

**parithosh** 23:09
should work if you try again, but sent you some in the meantime


### 2021-12-22

**alleria7777** 03:14
yes, pointing to a wrong datadir, had fixed it, thanks!

**codex0468** 03:33
how to test?

**muddlebee** 04:19
Yo. check pinned posts

**tersec** 05:45
Good to know

**diegolosada** 11:27
Hi, <@!199561711278227457> . We are trying Nethermind combos (Nimbus, Prysm and Lighthouse) and I think there is a little error in the "Connect Nethermind-LH" section. It should be `--config kintsugi_devnet` instead of `--config kintsugi`

**parithosh** 14:05
I'm afk right now, but I'll check and get back to you on that. Maybe <@758579010027782144> could confirm and correct it in the docs? Thanks!

**marekm3498** 14:09
`--config kintsugi` is for kintsugi, `--config kintsugi_devnet` is for merge-devnet-3

**marekm3498** 14:13
I see 🙂 I will change it 🙂 Thanks <@!484346539989532684> 🙂

**diegolosada** 14:47
Thanks!


### 2021-12-23

**seamonkey82** 06:43
Anyone have Prysm up and running?  My node seems to connect to geth and sync just fine, but I still get repeated `Unable to retreive genesis ETH1.0 chain header: not found`.

**seamonkey82** 07:16
Nishant said those errors were cosmetic and could be ignored, but then when running validators, I get contradicting messages as to whether or not ETH1 is connected.
```
2021-12-23 02:10:31]  INFO powchain: Connected to eth1 proof-of-work chain endpoint=http://192.168.0.2:8549
[2021-12-23 02:10:32] ERROR powchain: Unable to retrieve genesis ETH1.0 chain header: not found
[2021-12-23 02:10:34]  WARN rpc/validator: Not connected to ETH1. Cannot determine validator ETH1 deposit block number
```

**handelaar2** 07:40
Prysm not working for me.  Followed these steps: https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw  using Docker containers for both EL and CL. On top updated the Prysm Kintsugi docker version (30ed0d->97027b) Seeing your error as well as getting weird sync behaviour and sync loops. Had to change the bootstrap node in order to get peers. Also: `ERROR powchain: Could not connect to powchain endpoint error=json: cannot unmarshal string into Go struct field SyncProgress.StartingBlock of type uint64` I'm using Nethermind as EL.

**terencechain** 17:39
Does it work when using Geth as EL? I will look into Nethermind now

I also updated the instruction to correct bootstrap node and added `kintsugi-testnet` flag. Running beacon node becomes easier: 
`bazel run //beacon-chain -- --genesis-state $PWD/../genesis.ssz --datadir $PWD/../datadir-prysm --http-web3provider=http://localhost:8545 --kintsugi-testnet`

The latest docker image is: `gcr.io/prysmaticlabs/prysm/beacon-chain:kintsugi-9475bc`

**seamonkey82** 20:12
Update on this: Once the validators became active, the WARN message went away, and attestations are submitted successfully, but the ERROR message remains.

**seamonkey82** 21:13
<@!363800010518822915> I created an issue for the sync loop issue and included the log.  It happens with nethermind, but not geth.
https://github.com/prysmaticlabs/prysm/issues/10037

**marekm3498** 22:08
That is probably a Nethermind issue. We have some known bugs during the sync. We're working on it. (cc: <@!474451342094499868> <@!363800010518822915> )


### 2021-12-24

**r.alxz** 06:51
i am updating the ethereumjs client to devnet-3 specs and sync goes well until i request block number 100 from the bootnode, then i get an empty response if block num 100+ is included in the devp2p request range. i noticed this is mergeForkBlock, but it hasn't reached ttd, so i assume i should be able to continue syncing until the ttd block?

**mariusvanderwijden** 07:36
Yes, did you implement the forkid correctly?

**handelaar2** 07:56
Thanks <@!363800010518822915>! Could you also update the 'Nethermind-Prysm'-combo with this new (`--kintsugi-testnet`) parameter option? Also the Prysm command here mentions parameter `--interop-genesis-state`. I guess it must be `--genesis-state` in order to be consistent with the Geth-Prysm info (not sure what is the difference between the two). And I would kindly suggest to create some kind of "merge-testing"-channel in the Prysm discord to discuss Prysm merge specifics.
[attachment: 2021-12-24_08-54-28.png]

**r.alxz** 08:57
I believe so, since I’m getting initial sync, I’ll double check in the morning, what should happen on/after block 100? Does the forkId update and fork_next becomes 0 again? I figure we’re not exchanging new status messages then so I wonder why would devp2p stop returning  after number 100 🤔

**r.alxz** 08:59
I’ll read the changes more closely


### 2021-12-25

**thekkiidd** 06:12
following this guide now https://github.com/remyroy/ethstaker/blob/main/merge-devnet.md  trying "make geth" gives me the following error:

env GO111MODULE=on go run build/ci.go install ./cmd/geth
env: ‘go’: No such file or directory
make: *** [Makefile:12: geth] Error 127

**mariusvanderwijden** 08:21
You need to install golang

**thekkiidd** 13:31
thanks, i am trying now. odd because the steps before this mention installing it in the Prerequisites section and it all installed fine. GUessing there is a difference between go and golang?

**mariusvanderwijden** 13:33
No there's not 🙈 could be that you didn't have golang installed properly (maybe it is not in your PATH)

**seamonkey82** 14:53
Anyone get nimbus working?  I'm getting this:
```
WRN 2021-12-25 09:15:38.005-05:00 Unknown constants in config file           unknowns="@[\"TERMINAL_BLOCK_HASH_ACTIVATION_EPOCH\"]"
INF 2021-12-25 09:15:38.014-05:00 Threadpool started                         topics="beacnde" numThreads=1
INF 2021-12-25 09:15:38.268-05:00 Loading block dag from database            topics="beacnde" path=~/eth/kintsugi-nimbus-geth/db
INF 2021-12-25 09:15:38.419-05:00 Block dag initialized                      topics="beacnde" head=3bed1de7:0 finalizedHead=3bed1de7:0 tail=3bed1de7:0 totalBlocks=1 backfill="(0, \"00000000\")"
FAT 2021-12-25 09:15:38.420-05:00 Failed to locate the deposit contract deployment block topics="beacnde" depositContract=0x4242424242424242424242424242424242424242 deploymentBlock="(isHash: true, hash: 0000000000000000000000000000000000000000000000000000000000000000)"
```

**thekkiidd** 15:11
Not sure. But originally I just followed the directions on the website I linked:
Install a recent version of Go.

$ wget https://go.dev/dl/go1.17.5.linux-amd64.tar.gz
$ sudo rm -rf /usr/local/go && sudo tar -C /usr/local -xzf go1.17.5.linux-amd64.tar.gz
$ export PATH=$PATH:/usr/local/go/bin
$ echo 'PATH="$PATH:/usr/local/go/bin"' >> ~/.profile
$ rm go1.17.5.linux-amd64.tar.gz

This time it worked when I installed using:  sudo apt install golang-go

**seamonkey82** 15:17
<@!394119781084823552> Just a warning that if you use both methods to install go, you may end up with both `/usr/local/go/bin` and `$HOME/go/bin`, so you'll want to pay attention to which directory `go install` places things and make sure that one is included in your $PATH.

**thekkiidd** 16:20
OK, thanks. So I got this when trying to "make" lighthouse 
error: failed to run custom build command for `mdbx-sys v0.11.1`

Caused by:
  process didn't exit successfully: `/home/t730/lighthouse/target/release/build/mdbx-sys-b45cf768acee4f3d/build-script-build` (exit status: 101)
  --- stderr
  thread 'main' panicked at 'Unable to find libclang: "couldn't find any valid shared libraries matching: ['libclang.so', 'libclang-*.so', 'libclang.so.*', 'libclang-*.so.*'], set the `LIBCLANG_PATH` environment variable to a path where one of these files can be found (invalid: [])"', /home/t730/.cargo/registry/src/github.com-1ecc6299db9ec823/bindgen-0.59.2/src/lib.rs:2144:31
  note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
warning: build failed, waiting for other jobs to finish...
error: failed to compile `lighthouse v2.0.1 (/home/t730/lighthouse/lighthouse)`, intermediate artifacts can be found at `/home/t730/lighthouse/target`

Caused by:
  build failed
make: *** [Makefile:28: install] Error 101

**seamonkey82** 17:36
<@!394119781084823552> Try `cargo build --bin lighthouse --release`.  I don't know if it will make a difference, but that's how I built in order to avoid overwriting my existing stable version of lighthouse.

**seamonkey82** 17:39
If it builds successfully, the binary can be found in `$HOME/.cargo/bin`

**ohraemez** 21:58
I got Nimbus running with geth. I also saw this error at first, when the connection to geth was not working correctly. I think the problem was that the doc said to use --web3-url=ws://127.0.0.1:8545, but geth has the WebSocket on port 8546 per default.


### 2021-12-26

**seamonkey82** 00:41
Nice catch! Thanks!

**seamonkey82** 00:51
<@!199561711278227457> Can you please update to the correct port for websocket?

**thekkiidd** 01:10
thanks, <@!474451342094499868> but the new command didn't work. I get
error: failed to run custom build command for `mdbx-sys v0.11.1`

Caused by:
  process didn't exit successfully: `/home/t730/lighthouse/target/release/build/mdbx-sys-b45cf768acee4f3d/build-script-build` (exit status: 101)
  --- stderr
  thread 'main' panicked at 'Unable to find libclang: "couldn't find any valid shared libraries matching: ['libclang.so', 'libclang-*.so', 'libclang.so.*', 'libclang-*.so.*'], set the `LIBCLANG_PATH` environment variable to a path where one of these files can be found (invalid: [])"', /home/t730/.cargo/registry/src/github.com-1ecc6299db9ec823/bindgen-0.59.2/src/lib.rs:2144:31
  note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
warning: build failed, waiting for other jobs to finish...
error: build failed

 <@!612776905380200459> for the help, what is the command to fix this? Sorry, newb here, just trying to do my part even though I can't troubleshoot without hand holding.

**ohraemez** 01:23
can you please execute this command `sudo apt install -y git gcc g++ make cmake pkg-config llvm-dev libclang-dev clang` these are the lighthouse dependencies, i think your guide is missing those. seamonkeys problem is not applicable to you (you are building lighthouse, the problem was with nimbus).

**thekkiidd** 06:50
Thanks, will give it a go. BTW, is there a better guide that I should follow that's more complete? Thanks

**ohraemez** 07:00
I think it's the most noob friendly guide we have so far. If something is missing or is unclear just tell<@!102952036382830592> so he can improve the guide 🙂

**thekkiidd** 08:21
Thank you, this works. Now I get an error when  "Initialize your Geth node with the Kintsugi genesis file." 

sudo -u goeth /usr/local/bin/geth \
    init ~/consensus-deployment-ansible/kintsugi-testnet/custom_config_data/genesis.json \
    --datadir /var/lib/goethereum
Fatal: Failed to read genesis file: open /home/t730/consensus-deployment-ansible/kintsugi-testnet/custom_config_data/genesis.json: permission denied

**seamonkey82** 10:08
`ls -al /home/t730/consensus-deployment-ansible/kintsugi-testnet/custom_config_data/genesis.json`

**thekkiidd** 10:18
ls -al /home/t730/consensus-deployment-ansible/kintsugi-testnet/custom_config_data/genesis.json

Message <#910910348922589184>
-rw-rw-r-- 1 t730 t730 39252 Dec 26 16:09 /home/t730/consensus-deployment-ansible/kintsugi-testnet/custom_config_data/genesis.json
Message: command not found

**seamonkey82** 14:24
`ls -ald /var/lib/goethereum`

**thekkiidd** 15:11
drwxr-xr-x 2 goeth goeth 4096 Dec 26 16:16 /var/lib/goethereum


### 2021-12-27

**ryanleeschneider** 16:44
try `sudo -u goeth ls -al /home/t730/consensus-deployment-ansible/kintsugi-testnet/custom_config_data/genesis.json` maybe `goeth` doesn't have access to parent dir?

**ohraemez** 17:31
are you guys using a dedicated el client for each cl client? I have teku-nethermind, nimbus-geth and besu-lighthouse running and would like to setup lodestar and was wondering if it is ok for testing purposes to connect lodestar to the same geth instance that nimbus is connected to? as long as nimbus and lodestar are in consensus this should not be a problem, right?

**mariusvanderwijden** 17:35
Not atm, you need your own EL for every CL. Otherwise a race between them could mess up the EL

**mariusvanderwijden** 17:41
https://twitter.com/vdWijden/status/1475522141521076237


### 2021-12-28

**thekkiidd** 01:45
ls: cannot access '/home/t730/consensus-deployment-ansible/kintsugi-testnet/custom_config_data/genesis.json': Permission denied

**baum_stern** 04:27
`Dec 28 04:24:23.904 WARN Block arrived early` happens consistently for my lighthouse client on my Mac machine. What is supposed I do?

**sky.cactus** 05:28
Sync your computer's clock with a high accuracy time server.

**baum_stern** 07:31
Ok I'll try it


### 2021-12-29

**ohraemez** 07:52
<@!199561711278227457> can you please change the port to 8551 for nethermind-nimbus? same problem here as with geth. https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw#Connect-Nethermind-Nimbus

**davlee** 09:31
I have successfully started the test net
[attachment: unknown.png]

**davlee** 09:32
how do I find my local RPC address?
[attachment: unknown.png]

**davlee** 09:33
My current metamask settings as follows.
From the tutorial, it seems that I need to change the one indicated by top arrow to my local RPC
But how about the scan address? keep it the same?
[attachment: unknown.png]

**ohraemez** 09:43
Did anyone get nimbus to work properly? nimbus-geth loses sync every few hours for me
[attachment: nimbus-geth.txt]

**ohraemez** 09:46
nimbus-nethermind does not sync past block 85966
[attachment: netmind.txt]
[attachment: nimbus.txt]

**ohraemez** 09:48
connecting nimbus to a synced nethermind instance seems to also break nethermind
[attachment: unknown.png]

**ohraemez** 09:50
it is probably http://127.0.0.1:8545

**marekm3498** 10:22
good catch. I changed the port for Nethermind. Thank you 🙏

**davlee** 10:27
it doesn't work. I also tried my public IP as well.
[attachment: unknown.png]

**ohraemez** 11:03
you are using https, can you try it with http please?

**davlee** 13:04
tried http also the same error

**tersec** 13:53
interesting

**tersec** 13:56
those time remaining estimates are sort of secondary -- the important part is whether it otherwise works. And, in general, the model being currently prioritized is for 1:1 CL <-> EL pairing, so anything else is effectively undefined behavior as far as Nimbus is concerned

**muddlebee** 15:18
> mac has some issues with docker host networking,

Im facing this issue with mac. let me try with the given solution here. 👍  thanks

works fine in linux env though.

**tersec** 15:59
<@!612776905380200459> are you using the git branch directly or a Docker image for Nimbus?

**seamonkey82** 17:06
<@!612776905380200459> nimbus-geth stopped syncing at the same block (85966) and went into a loop.
```
INFO [12-28|21:36:01.218] Ignoring already processed block         number=85966 hash=326fad..94b9e3
INFO [12-28|21:36:01.615] Setting head                             head=726f91..e9eba9
INFO [12-28|22:12:27.364] Writing clean trie cache to disk         path=/home/seamonkey/eth/kintsugi-nimbus-geth/geth/triecache threads=1
INFO [12-28|22:12:27.364] Regenerated local transaction journal    transactions=0 accounts=0
INFO [12-28|22:12:27.370] Persisted the clean trie cache           path=/home/seamonkey/eth/kintsugi-nimbus-geth/geth/triecache elapsed=5.694ms
> INFO [12-28|23:12:27.364] Writing clean trie cache to disk         path=/home/seamonkey/eth/kintsugi-nimbus-geth/geth/triecache threads=1
INFO [12-28|23:12:27.364] Regenerated local transaction journal    transactions=0 accounts=0
INFO [12-28|23:12:27.370] Persisted the clean trie cache           path=/home/seamonkey/eth/kintsugi-nimbus-geth/geth/triecache elapsed=5.666ms
```

**tersec** 17:09
same question, docker image or git branch directly?

**tersec** 17:15
The Kintsugi Nimbus/Geth nodes don't seem to have that particular issue, but they aren't trying to sync through it. They're still proposing blocks, et cetera.

**lightclient** 19:00
Are there any tools that can generate genesis states for the merge fork?

**seamonkey82** 19:29
git branch directly

**tersec** 19:37
syncing from genesis in a new setup, so will see soon if the same thing happens, in which case it's something I can look at more closely. if it doesn't, that's interesting too, in different ways

**seamonkey82** 20:19
nimbus-nethermind appears to be stuck at `headslot=90427` and repeating `Received invalid sequence of blocks`

**tersec** 20:38
Oh, that's an indirect issue. The problem is that the blocks are being (presumably invalidly) marked as invalid, which is a process driven by the part of the code which emits that warning. The interesting part is why they're being marked as invalid -- do you have any further logs on the issue?

**mariusvanderwijden** 20:53
Do you know which block is marked invalid?

**tersec** 20:56
Okay, I see the block 85966 issue. it's a timeout in the executepayload

**mariusvanderwijden** 20:56
* which blocknumber/hash on the EL

**tersec** 20:56
Okay, I see the block 85966 issue. it's a timeout in the executepayload

**tersec** 20:57
it's not finishing within 650ms (Discord reordered messages, fixing)

**mariusvanderwijden** 20:57
85966 looks empty to me

**tersec** 20:58
yeah I noticed that

**mariusvanderwijden** 20:58
Why would an empty block time out?

**tersec** 20:58
duration=2m59.8etc seconds from Geth

**tersec** 20:58
for `Served engine_executePayloadV1`

**tersec** 20:59
and yes, it is minutes

**mariusvanderwijden** 21:01
INFO [12-29|09:25:52.804] Inserted block                           number=85966                      hash=326fad..94b9e3 txs=0   elapsed="79.77µs"

**mariusvanderwijden** 21:01
Do you know the proposerIndex of this block?

**tersec** 21:02
it's looping locally at (CL head slot) 90427

**tersec** 21:02
looking in Nimbus logs to see if that's the same place this occurred

**tersec** 21:04
i.e. I'm also seeing this. I think they're the same issue

**tersec** 21:08
> {"lvl":"DBG","ts":"2021-12-29 20:54:11.044+00:00","msg":"executePayload: inserting block into execution engine","parentHash":"3dc1f013","blockHash":"726f91c8","stateRoot":"13c6ff88","receiptsRoot":"c1a247c7","random":"b076680b","blockNumber":85966,"gasLimit":9390592,"gasUsed":611050,"timestamp":1640745360,"extraDataLen":0,"baseFeePerGas":{"data":{"lo":{"lo":7,"hi":0},"hi":{"lo":0,"hi":0}}},"numTransactions":22}

**tersec** 21:09
The block explorer hasn't caught up

**tersec** 21:10
so I can't link to this block/slot

**mariusvanderwijden** 21:10
```
> eth.getBlock("85966")
{
  baseFeePerGas: 7,
  difficulty: 0,
  extraData: "0x3dc1f013a9192ce7060408eded968e6e069987d79819e2b62c7377ca03e5e44c",
  gasLimit: 9390592,
  gasUsed: 0,
  hash: "0x326fad7350baabd41a61d06863428d241f79641e598b9b87dddd4e189694b9e3",
  logsBloom: "0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
  miner: "0x0000000000000000000000000000000000000001",
  mixHash: "0xb076680b1f7403216d6f8d50269db89bcdef651d7ac45ee49a2a70806f8257df",
  nonce: "0x0000000000000000",
  number: 85966,
  parentHash: "0x3dc1f013a9192ce7060408eded968e6e069987d79819e2b62c7377ca03e5e44c",
  receiptsRoot: "0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421",
  sha3Uncles: "0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347",
  size: 544,
  stateRoot: "0xa931af8be194548b46f9371aba6f2dbc1501fcf944daf02be5cc3e6d32d21904",
  timestamp: 1640745036,
  totalDifficulty: 5000588874,
  transactions: [],
  transactionsRoot: "0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421",
  uncles: []
}
```

**mariusvanderwijden** 21:10
This is the block in my local chain, seems like the network split?

**mariusvanderwijden** 21:11
My node was shut down when the block actually happened

**mariusvanderwijden** 21:11
* or the block you have was forked off

**tersec** 21:12
maybe, https://consensusmonitor.kintsugi.themerge.dev/ is just a bit dysfunctional anyway at the moment, so hard to tell. either that or the network's breaking down

**tersec** 21:13
and, one thing with sync is that at least the nodes it's syncing from think it's real. which could, of course, involve a network split. but would this explain the executePayload timeout?

**tersec** 21:13
```
{"lvl":"DBG","ts":"2021-12-29 20:54:11.696+00:00","msg":"newExecutionPayload failed","msg":"Future operation cancelled!"}
{"lvl":"INF","ts":"2021-12-29 20:54:11.696+00:00","msg":"runQueueProcessingLoop: newExecutionPayload timed out"}
```

**mariusvanderwijden** 21:15
Hmm, the parenthash looks correct to me, so the EL wouldn't go and start a sync

**tersec** 21:16
I can of course just increase the timeout, and there's a better approach anyway that it should use so it doesn't executePayload on all the blocks, but if there is a network fork, that's exactly where it's hazardous to do so (obviously, if the EL says VALID on a decendent executionpayload, then all ancestorpayloads => VALID, in EL already, don't bother executePayload'ing, don't run into this issue), so in a more optimized implementation, it wouldn't be a problem to have a larger timeout

**mariusvanderwijden** 21:16
The extradata and parenthash are the same in my block, but not set in yours, also my bock is earlier (timestamp) than yours

**mariusvanderwijden** 21:17
The extradata and parenthash being the same might be a modification that my bad block node does btw

**tersec** 21:19
Is that the first EL block to do anything particularly exotic?

**mariusvanderwijden** 21:19
No, there have been a few bad blocks before that

**tersec** 21:20
because even if there is a split, the specific failure mode of an executePayload timeout is odd

**tersec** 21:20
Geth is typically doing that operation in microseconds, not even milliseconds

**mariusvanderwijden** 21:21
So how did you repro? Just synced a geth-nimbus from scratch?

**tersec** 21:21
yeah

**tersec** 21:21
just followed the instructions

**tersec** 21:21
on https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw#Connect-Geth-Nimbus

**tersec** 21:25
As a Nimbus bug, maybe, it then unconditionally fcU's, and gets
> {"lvl":"INF","ts":"2021-12-29 20:54:11.700+00:00","msg":"runQueueProcessingLoop: forkchoiceUpdated failed","err":"{\"code\":-32000,\"message\":\"Server error\"}"}

from Geth

**ohraemez** 21:43
I am only using 1:1 CL<->EL

**tersec** 21:43
It is a fork, maybe, or at least a consensus issue:
> {"lvl":"INF","ts":"2021-12-29 20:53:09.818+00:00","msg":"Invalid block","blockRoot":"a0621a32","blck":{"slot":90428,"proposer_index":25898,"parent_root":"6b10345a","state_root":"cef822d4","eth1data":{"deposit_root":"0c079abe878c78c7f56bc4975bfa5ac737102d7a92b40a991737f772ad1799a8","deposit_count":253,"block_hash":"fda52dadbd92d938a9ce248d0b15c8b90b7fe11aee28349ae93f48965fbb47df"},"graffiti":"lighthouse-geth","proposer_slashings_len":0,"attester_slashings_len":0,"attestations_len":19,"deposits_len":0,"voluntary_exits_len":0,"sync_committee_participants":430}}
because
> {"lvl":"NOT","ts":"2021-12-29 20:53:09.814+00:00","msg":"Block: root verification failed","block_state_root":"cef822d4","state_root":"c00bc709"}

**ohraemez** 21:44
git branch

**tersec** 21:47
so (deterministically) Nimbus is rejecting, on the CL side, slot 90428, and finding an alternate fork (which maybe another Nimbus created) which had no blocks it had a CL problem with. After already finding an executionpayload at that block height valid:
> {"lvl":"INF","ts":"2021-12-29 20:53:09.818+00:00","msg":"runQueueProcessingLoop: running forkchoiceUpdated","headBlockRoot":"326fad73","finalizedBlockRoot":"68eb9c1b","block_hash":"326fad73","parent_hash":"3dc1f013","executionPayloadStatus":"VALID"}
the CL-side rejection (which explains why it happens with both Nimbus + Geth and Nimbus + Nethermind) is a kind of root cause.

It then starts down executepayload'ing the other branch:
```
{"lvl":"DBG","ts":"2021-12-29 20:53:15.207+00:00","msg":"executePayload: inserting block into execution engine","parentHash":"e6c00496","blockHash":"d7a48837","stateRoot":"1226088d","receiptsRoot":"a6565eaa","random":"39588ae3","blockNumber":85943,"gasLimit":9390592,"gasUsed":55550,"timestamp":1640744700,"extraDataLen":0,"baseFeePerGas":{"data":{"lo":{"lo":7,"hi":0},"hi":{"lo":0,"hi":0}}},"numTransactions":2}
```
(blockNumber resets by about 20 blocks), until it reaches 85966 again. still not 100% certain why it has the issue there, but it's a downstream issue in this instance

**mariusvanderwijden** 21:52
I would suspect it has something to do with the extradata

**mariusvanderwijden** 21:53
Maybe during marshalling/unmarshalling

**tersec** 21:55
seems likely, yeah. interesting that Geth is apparently okay with the roundtripping done here

**tersec** 21:55
> {"lvl":"INF","ts":"2021-12-29 20:53:39.293+00:00","msg":"runQueueProcessingLoop: running forkchoiceUpdated","headBlockRoot":"5cfb79ec","finalizedBlockRoot":"68eb9c1b","block_hash":"326fad73","parent_hash":"3dc1f013","executionPayloadStatus":"VALID"}

**tersec** 21:55
(that's the block rejected CL-side)

**tersec** 22:18
https://beaconchain.kintsugi.themerge.dev/block/90428 is the triggering block

**tersec** 22:22
https://github.com/status-im/nimbus-eth2/blob/6b60a774e0bb6b83cbbd0fa504c8809c8cf0fb7b/beacon_chain/spec/state_transition_block.nim#L514-L528 mystery solved, it didn't copy extra_data over to the cached version in beaconstate

**tersec** 22:36
<@!612776905380200459> <@!474451342094499868> https://github.com/status-im/nimbus-eth2/pull/3093/commits/d5aefa15da3e6e504d96f73de80c3d40d6f6679e works for me at least

**tersec** 22:38
(I guess the main kintsugi Nimbus nodes also will need this update)

**seamonkey82** 22:45
<@!654267572107083777> Sorry, noob question here, but what's the git command for integrating these changes.

**tersec** 22:46
if you're already in the `kintsugi` branch, `git pull` should suffice

**tersec** 22:47
it will complain when you build about not having run `make update`, probably, unless you do so. it doesn't actually matter here, but harmless and suppresses a false-positive warning

**seamonkey82** 22:47
Heh, oh.  I thought there was more to it.

**tersec** 22:48
if unsure, run `git log` and make sure that the commit linked above is the most recent

**tersec** 22:49
I didn't have to reset my Nimbus database, at least. It recovered automatically

**ohraemez** 22:50
sync looks good for me so far (way past the problematic block now)

**tersec** 22:51
good to know -- definitely curious if it continues working for everyone testing it


### 2021-12-30

**seamonkey82** 05:42
Looking good here.  Thanks for the fix!

**ohraemez** 05:56
<@!654267572107083777> my node is stuck again
[attachment: geth.txt]

**ohraemez** 05:57
on the nimbus side it is trying to sync permanently. not sure which part of the log is relevant. cant find the error message

**ohraemez** 05:59
[attachment: nimbus.txt]

**tersec** 06:03
Are you seeing any "Block received", "Block resolved", or "Block processed" log messages?

**ohraemez** 06:17
no

**tersec** 06:20
What are the most recent few "Current syncing state" and "Requesting blocks from peer" messages?

**ohraemez** 06:23
DBG 2021-12-30 05:49:30.932+00:00 Current syncing state                      topics="beacnde" workers_map=sssssssPss
sleeping_workers_count=9 waiting_workers_count=0 pending_workers_count=1 wall_head_slot=98622 local_head_slot=97900 p
ause_time=0ns avg_sync_speed=0.0 ins_sync_speed=0.0 direction=Forward

**ohraemez** 06:29
message is the same for the last 30 mins (that i checked) only the head_slot changes

**tersec** 06:30
and in that time, no "Requesting blocks from peer" or "Creating new request for peer"?

**ohraemez** 06:32
not a single one

**tersec** 06:37
We've seen this issue periodically. As you noted initially, it's a sync issue

**tersec** 06:40
any "Peer's syncing status" or "Peer status" messages?

**tersec** 06:41
I'm particularly interested in if their `remote_head_slot` has been changing (i.e. is the node doing anything, even noting changing external conditions, or is it just quiescent)

**tersec** 06:45
e.g., one possibility is that all the peers it's currently trying to sync with/from aren't reporting a (their local/your node's remote) head slot any newer than what your node already has

**ohraemez** 06:50
sorry i restarted nimbus and now the scrollback buffer is gone. does nimbus create a logfile somewhere? if not i will get back to you when it happens again.

**tersec** 06:52
Yeah, restarting's honestly a reasonable action here. It doesn't create one by default. We're a bit in flux there (it used to until 1.5.2 or 1.5.3, maybe 1.5.4, but not 1.5.5). Better to redirect stdout to some file. However, the default display format's not great for later parsing, so I usually add `--log-format=json` to the command line flags to get something machine-readable back.

**tersec** 06:52
and that branch is based on something post-1.5.5

**tersec** 06:53
is it at least syncing again?

**ohraemez** 06:54
ok will do that and redirect to stdout.
yes, it synced again.

**tersec** 06:59
something else to try, if you haven't already, is to use the `--nat:extip:x.y.z.w` flag to get more peers. It's a bit brute-force, but especially in smaller networks it can help avoid getting stuck

**tersec** 07:00
What you encountered's still a bug; this might just make it less likely to occur

**ohraemez** 07:08
oh i actually limited the amount of peers to 10 per client that i am running, because i am running to many clients and my router seems to just die after a certain amount of peers. that's probably the reason that i trigger this bug so easily?

--nat:extip unfortunatly i have a dynamic ip at home which changes every 24h. so that would advertise the wrong ip after my ip changes, right?

**tersec** 07:20
Yeah, reasonably likely related. Will be interested, if it re-occurs, about the questions above -- is it somehow deadlocked into not being able to launch block requests, or process them, or is it more just that it's unaware of that there are peers with newer heads to request from. The latter would be more likely, in particular, with fewer potential peers (not all of which are going to participate in/cooperate with syncing).

And, indeed, sounds likely better to avoid `--nat:extip` in this situation

**parithosh** 12:45
I'll be shutting down the `merge-devnet-3` and `pithos` testnets in the next hour. If there is any reason to leave them alone, please do reach out. This doesn't affect Kintsugi in any way. 

Repeating that, few older testnets will be destroyed. Kintsugi will stay untouched and function normally for quite a while longer.

**lightclient** 16:10
<@!203220829473996800> hi

**lightclient** 16:10
i have mutilated your simulator, i'm sorry

**protolambda** 16:11
Hahaha, no worries

**protolambda** 16:11
Looking into that PR of yours to see what's wrong

**lightclient** 16:11
i expect many things

**protolambda** 16:12
Does Lighthouse use the new engine RPC port yet? You may have to change some things to connect it properly when using the merge version of lighthouse

**lightclient** 16:12
hmm will have to look, was just sort of following how to setup the clients for kintsugi

**protolambda** 16:14
I don't think the `--catalyst` flag applies anymore, there is a TTD config var in the geth chain config iirc

**protolambda** 16:14
We should probably check the consensus ansible repo from Pari to see the latest params to use

**protolambda** 16:16
https://github.com/parithosh/consensus-deployment-ansible/blob/master/kintsugi-testnet/inventory/group_vars/eth1client_geth.yml
https://github.com/parithosh/consensus-deployment-ansible/blob/fd1e4be2a9c8c5d9822987a75f6ebfee0eb6b067/kintsugi-testnet/custom_config_data/genesis.json#L15

**powerful_dragon_89378** 16:16
Hope it's ok to ask here, trying to synch the kintsugi test net, after 12 hours have messages  "Regenerated local transaction journal    transactions=0 accounts=0" the console says eth.syncing / false. At the beginning, eth.syncing had some output (  currentBlock: 1626, highestBlock: 94925, all others 0). I restarted the whole process from initial state and got the same result (syncing is not false for ca. 5 minutes)

**powerful_dragon_89378** 16:16
How to track this down? What is expected?

**protolambda** 16:18
"Regenerated local transaction journal  " is not an error. I think it happens on a slow interval to clean up previous things

**powerful_dragon_89378** 16:18
Should it not sync the whole chain?

**protolambda** 16:18
I think it did

**powerful_dragon_89378** 16:18
Before starting all the other steps from https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw

**protolambda** 16:19
It'll probably take a while to sync, and you need to make  sure it has peers to sync from

**powerful_dragon_89378** 16:20
Oh you think syncing completed?

**protolambda** 16:21
Maybe, there was no reason to wipe the local state at least. Just let it sync

**powerful_dragon_89378** 16:21
How to make sure there are peers?

**protolambda** 16:29
<@!915387219169120256> there should be logs (maybe change your logging verbosity to "debug" if you can't see any). Try read from the RPC endpoint otherwise

**powerful_dragon_89378** 16:34
Read what from RPC endpoint?

**protolambda** 16:37
The peers. You can list the peers you have. Logs should tell you it's syncing from them until it reaches the latest block

**powerful_dragon_89378** 16:40
admin.peers.length gives 11. But eth.syncing is false

**protolambda** 16:43
<@!915387219169120256> And what's the latest block you see? Does it match what the testnet block explorer shares?

**powerful_dragon_89378** 16:48
eth.blockNumber = 94946

**powerful_dragon_89378** 16:50
https://explorer.kintsugi.themerge.dev/ has 95248

**parithosh** 17:11
👋 <@!543900561460822016> 

So like proto said, latest params are found in the repo he linked😃  

Your `genesis.json` also needs the field `mergeForkBlock` right above TTDs definition. So before TTD happens, the merge epoch should be hit on the CL side and mergeforkblock on the EL side: https://github.com/parithosh/consensus-deployment-ansible/blob/master/kintsugi-testnet/custom_config_data/genesis.json#L14

Glanced through the PR, and `lighthouse_bn.sh` has `--dummy-eth1` set, it needs to be changed to `--eth1`. You already are setting  `  --execution-endpoints={{execution_engine_endpoint}}` on the lighthouse bn, so that should work fine. All lighthouse related flags can be found here: https://github.com/parithosh/consensus-deployment-ansible/blob/fd1e4be2a9c8c5d9822987a75f6ebfee0eb6b067/kintsugi-testnet/inventory/group_vars/eth2client_lighthouse.yml

Your `chainID` is 1, which should be fine and not cause any issues. But for the sake of conformity, it might make sense to set it to something unique? 

Could you point me to where the `genesis.ssz` file is created? I can't seem to find the command in the PR

**protolambda** 17:19
<@!199561711278227457>
> Could you point me to where the genesis.ssz file is created? I can't seem to find the command in the PR
It's programmatically generated, and <@!543900561460822016> is looking to kickstart it from the Merge on CL (but before transition, and maybe with pre-mined eth1 votes for voting testing), so he may change it. Already gave some pointers in DM, and he can copy/adapt things from the testnet genesis tool. That said, I just updated the testnet-genesis tool to kintsugi: https://github.com/protolambda/eth2-testnet-genesis/pull/3

**parithosh** 17:22
ahh got it!
Just fyi, during amphora we had an issue that nimbus didn't like a merge genesis state and wanted a phase0 state. Not sure if that's still the case. But either ways, looks like lh/geth is first up.

**protolambda** 17:25
Copying from DM with <@!543900561460822016>, summary of things I think we'll need to change to make the PR work:
- Engine RPC port exposed on geth node
- Lighthouse node instructed to use that engine RPC port
- Eth2 config overrides to activate merge on CL (fork epoch == 0, but embedded payload is fully zeroed until TTD transition actually happens)
- Eth2 genesis state from `merge.BeaconState` instead of `phase0.BeaconState` type (modify genesis generation, similar to that separate tool I shared)
- If above works, it shouldn't complain about not having eth1 blocks to vote on
- update geth chain config with TTD and merge fork block
- ~~remove old catalyst flag~~ (maybe not? see below)

**parithosh** 17:29
I'm still using the catalyst flag on my geth nodes, not sure if its already been deprecated. Maybe <@!360491619402776577> can chime in on that?

**mariusvanderwijden** 18:18
At the moment you still need to specify --catalyst

**tersec** 21:43
I think I've found and fixed this one

**tersec** 21:44
as before, `git pull && make update`

**powerful_dragon_89378** 23:34
Restarted the synching and again , it stopped the process with these messages, DEBUG[12-30|15:30:20.808] Inserted new block                       number=96845 hash=648c67..589dd1 uncles=0 txs=0     gas=0         elapsed="674.105µs" root=71c4b5..639af9
INFO [12-30|15:30:20.808] Imported new chain segment               blocks=2    txs=0     mgas=0.000    elapsed=2.550ms     mgasps=0.000   number=96845 hash=648c67..589dd1 dirty=42.45MiB
DEBUG[12-30|15:30:20.809] Reinjecting stale transactions           count=0
DEBUG[12-30|15:30:20.888] No more headers available                peer=0d0b2bbb
DEBUG[12-30|15:30:20.889] Header download terminated               peer=0d0b2bbb
DEBUG[12-30|15:30:20.889] Block body download terminated           err=nil
DEBUG[12-30|15:30:20.889] Receipt download terminated              err=nil
DEBUG[12-30|15:30:20.889] Synchronisation terminated               elapsed=4m43.898s

**powerful_dragon_89378** 23:34
Why would it not continue? Is it meant to work like this?


### 2021-12-31

**ohraemez** 00:19
thank you. the node did not get stuck over night. but i will update anyway.

**tersec** 09:13
Geth SIGSEGV running on Kintsugi
[attachment: geth_sigsegv.txt]

**mariusvanderwijden** 09:17
Yeah I fixed that already on a different branch, need to pull it into the kintsugi one

**tersec** 09:17
sounds good

**mariusvanderwijden** 11:31
I've updated the branch with the fix, it should now print a warning instead of an error. 
Would be great if you could send me another log if this warning  Header not found in skeleton is hit.

**mariusvanderwijden** 11:36
I think a remote node can trigger it by providing a block with invalid parent, it's a bug in the binary search used to determine the common ancestor of two nodes

**tersec** 15:24
Updated to that branch. Will watch for said Header not found warning and send you logs if I see it.

**powerful_dragon_89378** 23:18
Is there a better forum to ask about my synch problem /  " Synchronisation terminated" /  Why would it not continue? Is it meant to work like this?" (kintsugi test network)


### 2022-01-01

**seamonkey82** 21:38
Not enough information to go on here.  Do you have logs?


### 2022-01-02

**powerful_dragon_89378** 01:18
The thing is totally reproducible, basically it synch's for ca 5 minutes, after which it logs as follows.  After the 5 minutes it logs "Synchronization terminated". I can't see any logs of interest just all kinds of peers connected / rejected. But eth.synching just says false. The last non-false eth.synching output that I got was eth.syncing
{
  currentBlock: 107029,
  healedBytecodeBytes: 0,
  healedBytecodes: 0,
  healedTrienodeBytes: 0,
  healedTrienodes: 0,
  healingBytecode: 0,
  healingTrienodes: 0,
  highestBlock: 109528,
  startingBlock: 0,
  syncedAccountBytes: 0,
  syncedAccounts: 0,
  syncedBytecodeBytes: 0,
  syncedBytecodes: 0,
  syncedStorage: 0,
  syncedStorageBytes: 0
}
[attachment: message.txt]

**powerful_dragon_89378** 01:19
Note -- DEBUG[01-01|17:10:17.488] Synchronisation terminated               elapsed=5m21.836s

**powerful_dragon_89378** 01:20
Command I ran : ./build/bin/geth  --cache 4096  --syncmode=full  --http --datadir /tmp/eth-test/ --metrics --metrics.expensive  --pprof --networkid=1337702 --catalyst  --http.api="engine,eth,web3,net,debug" --http.corsdomain "*" --http.addr "0.0.0.0" --verbosity 4

**powerful_dragon_89378** 01:21
As far as I can tell, it never resumes synchronizing

**powerful_dragon_89378** 03:25
(message.txt has quite a lot more logs / expand)

**seamonkey82** 23:28
Can't seem to get besu to peer.  With geth I use `--nat:extip` to advertise the correct IP.  It appears that `--p2p-host` in besu should accomplish the same thing.  Here's my full command line:
`./besu --data-path "/home/seamonkey/eth/kintsugi-lighthouse-besu" --genesis-file "/home/seamonkey/eth/kintsugi-lighthouse-besu/besu_genesis.json" --rpc-http-apis="ETH, NET, WEB3, DEBUG" --rpc-http-cors-origins="moz-extension://a0ffd254-28a5-4292-bf02-4195ced390d3,moz-extension://f6780ea6-1162-4fe5-b170-c37b605ae299" --network-id=1337702 --sync-mode=full --p2p-port 13453 --rpc-http-port 8548 --p2p-host "1.2.3.4" --rpc-http-enabled`
Also, I tried running with `--Xmerge-support=true`, but that yields `Unable to start mining without a coinbase`.  Something else I need to add/change?


### 2022-01-03

**ohraemez** 02:13
this is how i am starting besu. but this is also the first time for me using besu. your problem is likely the missing `--p2p-enabled=true` 

`$BESU_BIN \
--data-path=$BESU_DATA \
--genesis-file=$DEVNET_PATH/besu_genesis.json \
--network-id=$NETID \
--rpc-http-enabled=true \
--rpc-ws-enabled=true \
--rpc-http-api=ADMIN,CLIQUE,MINER,ETH,NET,DEBUG,TXPOOL,EXECUTION \
--rpc-ws-api=ADMIN,CLIQUE,MINER,ETH,NET,DEBUG,TXPOOL,EXECUTION \
--host-allowlist="*" \
--rpc-http-cors-origins="*" \
--p2p-enabled=true \
--Xmerge-support=true \
--rpc-http-host=0.0.0.0 \
--rpc-ws-host=0.0.0.0 \
--rpc-ws-port=9999 \
--max-peers=$MAX_PEERS \
--bootnodes=$EL_BOOTNODE \
--p2p-port=$BESU_P2P_PORT \
--rpc-http-port=$BESU_JSON_PORT \
--miner-coinbase=$FEE_RECIPIENT`

**ohraemez** 02:19
I am running lighthouse-besu so I set `--miner-coinbase` to the same eth1 address as `--fee-recipient` in lighthouse. but not sure this is correct. because the only transactions fees that i receive are from my teku-nethermind instance.

**mariusvanderwijden** 09:23
Just set up a new prysm node (since all prysm nodes on the consensus monitor looked unhealthy)
Hit this after a couple of seconds:
```
[2021-12-31 12:54:19]  INFO blockchain: Finished applying state transition attestations=22 slot=639 syncBitsCount=493
[2021-12-31 12:54:19]  INFO initial-sync: Processing block batch of size 53 starting from  0xb4d312ea... 640/107646 - estimated time remaining 58m34s blocksPerSecond=30.4 peers=22
[2021-12-31 12:54:19]  WARN initial-sync: Batch is not processed error=incorrect random
github.com/prysmaticlabs/prysm/beacon-chain/core/execution.validatePayload
    beacon-chain/core/execution/process.go:99
github.com/prysmaticlabs/prysm/beacon-chain/core/execution.ProcessPayload
    beacon-chain/core/execution/process.go:52
github.com/prysmaticlabs/prysm/beacon-chain/core/transition.ProcessBlockForStateRoot
    beacon-chain/core/transition/transition_no_verify_sig.go:330
github.com/prysmaticlabs/prysm/beacon-chain/core/transition.ProcessBlockNoVerifyAnySig
    beacon-chain/core/transition/transition_no_verify_sig.go:198
github.com/prysmaticlabs/prysm/beacon-chain/core/transition.ExecuteStateTransitionNoVerifyAnySig
    beacon-chain/core/transition/transition_no_verify_sig.go:77
[...]
    beacon-chain/sync/initial-sync/round_robin.go:296
github.com/prysmaticlabs/prysm/beacon-chain/sync/initial-sync.(*Service).processFetchedData
    beacon-chain/sync/initial-sync/round_robin.go:133
github.com/prysmaticlabs/prysm/beacon-chain/sync/initial-sync.(*Service).syncToFinalizedEpoch
    beacon-chain/sync/initial-sync/round_robin.go:86
github.com/prysmaticlabs/prysm/beacon-chain/sync/initial-sync.(*Service).roundRobinSync
    beacon-chain/sync/initial-sync/round_robin.go:49
github.com/prysmaticlabs/prysm/beacon-chain/sync/initial-sync.(*Service).Start
    beacon-chain/sync/initial-sync/service.go:105
runtime.goexit
    GOROOT/src/runtime/asm_amd64.s:1371
```
Would be great if someone from <@&595683609080365088> could take a look at this

**nishant0** 09:28
hey, let me take a look at it

**nishant0** 09:32
which image are you running with ?

**mariusvanderwijden** 09:34
```
commit 51ef502b04b286fe920aeaf06aa49c53ffabd754 (HEAD -> kintsugi, origin/kintsugi)
Author: terence tsao <terence@prysmaticlabs.com>
Date:   Thu Dec 23 09:29:26 2021 -0800

    clean ups
```

**nishant0** 09:34
gotcha, thanks . Looking at this now

**tersec** 09:52
The Nimbus nodes all look unhealthy on the consensus monitor, but they're fine (and all four are proposing blocks and have been steadily for days). Part of this is a consensus monitor issue -- it just stops updating sometimes

**nishant0** 11:45
<@!360491619402776577> If you can run your prysm branch from 
```
41f5fa7524e35c895f3cda0783de6b4a2ab1d25a
```
it should work again

**nishant0** 11:45
It seems our latest commit to the branch broke it

**terencechain** 15:56
fixed, please use the following commit. Thanks for the report 🙂

```
commit 7b59ecac5eb1401f18001460fc986e56bbe6e81d (HEAD -> kintsugi, origin/kintsugi)
Author: terence tsao <terence@prysmaticlabs.com>
Date:   Mon Jan 3 07:55:37 2022 -0800

    Sync with develop, fix payload nil check bug
```

**mariusvanderwijden** 16:04
Wörks! Thanks for the quick fix

**djrtwo** 16:05
These two new vectors on CL should capture the `extra_data` consensus bug on nimbus from the other week
https://github.com/ethereum/consensus-specs/pull/2787

**ryanleeschneider** 21:19
For kintsugi geth, should we continue to use Marius' `merge-kintsugi` branch or switch to 1.10.14?


### 2022-01-04

**mariusvanderwijden** 08:03
Continue on my branch, 10.14 doesn't have all the code yet

**mariusvanderwijden** 10:21
<@!199561711278227457> Could you update prysm to this?

**parithosh** 10:58
yup, on it 🙂

**tersec** 11:17
Nimbus evidently is proposing fine -- so why is https://consensusmonitor.kintsugi.themerge.dev/ still indicating its heads are weeks out of date?
[attachment: 2022-01-04-121517_850x1048_scrot.png]

**parithosh** 11:19
Might be co-related to a nimbus update, the consensus monitor doesn't handle updates too well currently. <@!131476523050860545> could you restart the consensus monitor once to see if it fixes the issue?

**skylenet** 11:25
restarting

**tersec** 11:27
Also, `Nimbus    Geth (0)    Nimbus/v1.5.5-e62309-stateofus` etc (the cluster of four Nimbus entries at the bottom of the consensus monitor list) seems never to have run?

**mariusvanderwijden** 11:37
<@!363800010518822915> Prysm syncs fine, but it keeps outputting these errors for me:
```
[2022-01-04 12:35:48]  INFO blockchain: Synced new block blockRoot=0x341fa10f... epoch=4261 finalizedEpoch=4259 finalizedRoot=0x8abb0189... parentRoot=0x341fa10f... slot=136354 slotInEpoch=2 version=merge
[2022-01-04 12:35:48]  INFO blockchain: Finished applying state transition attestations=27 slot=136354
[2022-01-04 12:35:49]  INFO powchain: Connected to eth1 proof-of-work chain endpoint=http://localhost:8546
[2022-01-04 12:35:49] ERROR powchain: Unable to retrieve genesis ETH1.0 chain header: not found
```

**nishant0** 11:38
You can ignore those for now, they are pretty much cosmetic

**mariusvanderwijden** 18:13
<@!476250636548308992> Just noticed that if I shutdown geth and let prysm run for a bit without EL and restart geth, then prysm will not continue to sync.
I think I have seen similar behavior on Lighthouse as well

**terencechain** 18:17
This is correct. It's a bug that we need to fix. We'll look into this soon

**terencechain** 18:20
Fyi in the latest commit, I have...
 - reenabled batch syncing, this speeds up the Prysm syncing to 4x-5x faster than before
 - hide the cosmetic errors when `--kintsugi-testnet` flag is applied

```
commit b45826e7317ffd0d5bf5a875d63d0e7d4e35b7f9 (HEAD -> kintsugi, origin/kintsugi)
Author: terence tsao <terence@prysmaticlabs.com>
Date:   Tue Jan 4 10:15:40 2022 -0800

    Speed up syncing, hide cosmetic errors
```

**blasteasy** 19:11
FWIW: are you connecting via RPC? I eventually had to switch from RPC to HTTP due to the former disconnecting and not being able reconnect (this made _some_ sense, but I was also running all of this over docker, which adds a layer of fuckery). I finally opted for HTTP


### 2022-01-06

**ohraemez** 07:41
fix looks good. have not had any problems with this version for a week now.

**Deleted User** 16:21
hi guys, im looking for some help. im very new to this space, with very little knowledge... i am trying to connect to the kintsugi testnet from macOS. ive followed all the steps on https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw#Connect-Geth-LH1 but im struggling to connect Geth to lighthouse. when i type the text into terminal i get the prompt "zsh: command not found: lighthouse".  what do i need to put before 'lighthose' to make this run?

**stevencook** 16:58
lighthouse needs to be accessible from your path - if you built it, you could move the lighthouse binary to `/usr/local/bin/` - you could also just copy the lighthouse binary to where you are running command and do `./lighthouse` instead of `lighthouse`

**Deleted User** 16:59
perfect thank you, will try now

**Deleted User** 17:01
<@!860004003902259231> do you mind if i message you directly?

**stevencook** 17:06
sure


### 2022-01-07

**willianrampanelli** 02:15
Go

**seamonkey82** 03:09
39075 validators missing?  https://beaconchain.kintsugi.themerge.dev/

**parithosh** 10:21
we're looking into it:
https://twitter.com/parithosh_j/status/1479383392911245314
https://twitter.com/vdWijden/status/1479377978400419843

**mariusvanderwijden** 11:29
Writeup of the first issue we found: https://twitter.com/vdWijden/status/1479414817551261699

**ohraemez** 16:55
what clients are the beaconchain and transaction explorer for kintsugi using?

**marioevz** 17:00
Added test case on this hive PR:  https://github.com/ethereum/hive/pull/496
on commit 08dc0f3

**parithosh** 17:23
lighthouse-geth, but for some reason this lighthouse-geth is in a different fork (its in the fork with nethermind-besu) instead of the fork with other lighthouse-geth's. How/Why that happened is still an open question.

**mariusvanderwijden** 17:28
Do you know if this lh-geth also encountered the initSync panic?

**parithosh** 17:29
nope, logs don't indicate any issues. Yet to deep dive into this issue tho.


### 2022-01-08

**seamonkey82** 02:47
kintsugi-prysm-besu seems stuck at block 143712
```
2022-01-07 21:46:16.602-05:00 | nioEventLoopGroup-3-6 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0x819ba4e2b2cb34c91f... at block 143712
2022-01-07 21:46:16.637-05:00 | EthScheduler-Services-25 (downloadBodies) | INFO  | AbstractRetryingPeerTask | No peers available, waiting for peers: 25
```

**ohraemez** 06:24
Is besu already fixed?
Did you manage to get the other client combinations on the correct fork?  I switched my lighthouse-besu to lighthouse-geth, but it still continued on the wrong fork. Basically not really talking to geth it said `exec_hash: xxx (unverified)`. Had to resync lighthouse for it to pick up the correct fork.
Is there a better way?

**ohraemez** 06:30
also i saw that lighthouse supports more than one EL client at the same time. if you run lighthouse-nethermind-besu-geth what does lighthouse do when the EL clients disagree? would there be a way for lighthouse to tell which of the EL clients is correct?

**ohraemez** 07:46
compiled the latest teku-nethermind and it found the correct fork without resync

**parithosh** 08:40
It seems like there's anothed smaller fork that's happened. We're still looking for a root cause. 

You currently need some sort of multiplexer that can forward the request to multiple ELs and make sense of it. One is under development(minority client by peter), but not ready yet. So it's best to just stick to 1 cl- 1 el

**parithosh** 08:41
Yea if you fresh sync you should be getting on the right fork. Its just a hacky way to get on the right fork 😅

**eysteinh_nbx_anp** 22:24
Hey guys new here. My lighthouse beacon seem to have trouble.

**eysteinh_nbx_anp** 22:24
lighthouse"filed to update eth1 cache             error: Failed to update Eth1 service: "All fallback errored: http://localhost:8545/ => EndpointError(FarBehind)", retry_millis: 60000, service: eth1_rpc "

**eysteinh_nbx_anp** 22:25
ran fine for 3 days now today seems to have trouble updating suddenly.

**eysteinh_nbx_anp** 22:36
How to fresh resynch on lighthouse?

**eysteinh_nbx_anp** 22:37
It looks like I am on some wrong fork. Has this happened often on testnet?

**eysteinh_nbx_anp** 22:37
Would it help if I was better connected when it came to peers ?

**terencechain** 22:55
I see prysm-geth submits block ok, but I'm not sure which chain it is currently on. It's not on the same chain that block explorer is on

```
time="2022-01-08 11:25:12" level=info msg="Submitted new block" blockRoot=0x49c6614da59c fork=merge graffiti="prysm-geth" numAttestations=128 numDeposits=0 prefix=validator pubKey=0xaf8483792ecc slot=165101
```


### 2022-01-09

**ohraemez** 08:53
which EL client are you using (e.g. geth, nethermind)?

**ohraemez** 10:15
i made a backup of the datadir before doing a fresh sync yesterday. tried again today with this datadir on the wrong fork and lighthouse actually reorged itself to the correct fork. so the non-hacky way also works 😆

**eysteinh_nbx_anp** 12:56
geth

**eysteinh_nbx_anp** 12:56
geth client looks fine

**eysteinh_nbx_anp** 12:56
And thanks for responding 🙂

**eysteinh_nbx_anp** 13:13
deleted db of geth and restarted it just in case.

**eysteinh_nbx_anp** 13:21
hmm head of geth is 145819 while on transcaction explorer it is 145771

**ohraemez** 13:23
if you were using geth you should be good. the problem is that the network split and there are to many empty slots at the moment. after a certain number of sequential empty slots lighthouse seems to trigger the `EndpointError(FarBehind)` error that you are seeing.

**ohraemez** 13:24
as long as you are seeing ` exec_hash: xxxx…xxxx (verified)` in lighthouse everything works correctly.

**eysteinh_nbx_anp** 13:58
Thanks. I am recieving like for example this in lighthouse "ed_epoch: 4828, finalized_root: 0x635d…27a3, exec_hash: 0x3b20…14c4 (verified), peers: 27, service: slot_notifier"

**eysteinh_nbx_anp** 13:58
but also these: "WARN Previous epoch attestation(s) failed to match head, validators: ["72457"], epoch: 5405, service: val_mon"

**eysteinh_nbx_anp** 13:59
my balance is slowly draining from 32.17 to 32.07 today

**eysteinh_nbx_anp** 13:59
"slashed": false still so wierd.

**eysteinh_nbx_anp** 14:26
also " WARN Invalid parent chain                    last_peer: 16Uiu2HAmTExquFQuCTKNANAbZAoD3rCCxQNYDbgSFRoJbEySdbFS, outcome: ExecutionPayloadError(RejectedByExecutionEngine), score_adjustment: Mid Tolerance Error, service: sync"

**ohraemez** 15:09
it is normal that the balance is going down during non-finality. 
i have not seen your warnings on my system. maybe try asking in the lighthouse discord?

**eysteinh_nbx_anp** 15:15
thats a good idea

**eysteinh_nbx_anp** 15:16
Thanks

**parithosh** 15:22
During non-finality, if we have a fork, you're technically "missing" on the other fork. So you'd be inactivity leaking there on atleast 1 of the forks. It depends if you're loosing funds or not depending on what the resulting "correct" fork everyone joins back. The loss should be minimal, the fork started ~2 days ago, so your loss would be the same as if you turned off your machine for two days (not that much eth).

**ohraemez** 15:25
btw according to the exec hash it looks like you are on the same fork as the block explorer and all my clients https://beaconchain.kintsugi.themerge.dev/block/173061 😃

**eysteinh_nbx_anp** 16:19
Thanks for the feedback OhraeMez!

**eysteinh_nbx_anp** 16:19
So I guess I am atleast in the right fork 🙂

**eysteinh_nbx_anp** 16:21
Resynching now and chain head is 145448 while explorer (https://explorer.kintsugi.themerge.dev/) shows 146034

**eysteinh_nbx_anp** 16:22
(the geth 1.0 network)

**eysteinh_nbx_anp** 16:27
Interesting now I restarted geth again with genesis from testnet it seems to synch up correctly to 146... and ligthouse now is not complaining errors either

**seamonkey82** 18:32
kintsugi-nimbus-geth
geth told me to file an issue, so I did.
https://github.com/ethereum/go-ethereum/issues/24217

**seamonkey82** 18:42
Some guidance on what to look for in each client to verify we are on the correct fork, and how to proceed if we are not, would be appreciated. 🙂

**eysteinh_nbx_anp** 19:18
hmm yeah https://beaconchain.kintsugi.themerge.dev/ shows epoch 5455 but my lighthouse shows 5458

**eysteinh_nbx_anp** 20:17
I guess the 3 forks are the cause and not much I can do? I wish I knew how to connect to a snapshot of a peer with correct epoch

**ohraemez** 21:33
the problem is that the beacon explorer shows data which is 20 mins too old. that is why you are seeing a smaller epoch number on the block explorer. you can make sure that you are on the same fork by opening a proposed block e.g https://beaconchain.kintsugi.themerge.dev/block/175227
and then calling the following command:
`curl http://localhost:5052/eth/v1/beacon/headers?slot=175227 | jq`
and you should see the same block root hash as on the explorer.

**parithosh** 21:36
Beacon explorer is on the right fork last i checked, its just lagging a bit since its on the same machine as the beacon node. Beacon node is using a lot of ram/cpu due to non-finality and causing the delay. Besides that, <@!612776905380200459>'s comment is spot on 🙂


### 2022-01-10

**shitfuck27** 15:47
what kind of behavior can one expect during non-finality? Neither besu or geth seem to be doing anything, and Lighthouse seems to be acknowledging that there's a moving head but can't sync further than slot 179702

  `Jan 10 17:39:54.000 INFO Syncing                                 est_time: --, distance: 1072 slots (3 hrs 34 mins), peers: 60, service: slot_notifier`
  `Jan 10 17:39:54.000 WARN Syncing eth1 block cache                est_blocks_remaining: 3816, service: slot_notifier`

**ohraemez** 16:25
you still should be able to sync up to head. the problem is that during non-finality there are a lot forks which the node needs to process. therefore high cpu load and high ram consumption is expected.
something similar happened to me earlier, teku was not able to sync and was falling behind. all 8 cpu threads were maxed.

**gaming_in_rust** 17:02
Is it expected that the chain starts finalizing again by itself?

**parithosh** 17:06
Nope, we're leaving it in its current state until some bugs are figured out. The chain will finalize again after we bring the validators back to the same fork, with some updates and resyncing.

**eysteinh_nbx_anp** 18:03
Appriciate both of you guys sharing knowledge 🙂

**ajsutton** 20:52
I was able to sync kintsugi from scratch yesterday and didn't see massive CPU usage.  The biggest delays were when sync had to search for a common ancestor with a chain - it often wasn't able to find anything close so had to request and download a lot of blocks it wound up already having so didn't make any visible progress for quite a while (plus a lot of peers were failing to return blocks within the 5 second timeout which made it even slower).

**ajsutton** 20:52
Once you're in sync CPU usage can wind up being higher because the gossip is all over the place but sync shouldn't be too bad.

**ohraemez** 21:14
thank you for explaining what is going on internally. that was basically what i was seeing. teku synced within about 100 slots of chain tip, 8 threads were maxed and teku seemed to fall further and further behind.
i tried syncing on my desktop machine which has a 16 thread and it had no problems syncing. but all 16 threads were maxed while nearing the chain tip. and like you said as soon as teku was synced cpu load relatively low on teku.

**ohraemez** 21:16
lighthouse is the other way around seems to sync quicker but then has stretches where it maxes the cpu out


### 2022-01-12

**johnydony** 05:40
if one execution client to many beacon client can be tested?

**mariusvanderwijden** 08:16
No, that's not possible. You can only do one beacon to multiple execution layer clients

**mariusvanderwijden** 08:16
You could write a proxy for the other way around, but it's not so trivial

**johnydony** 09:09
Thank you marius!

**lightclient** 14:33
Hey, I'm working on a doc with some transition test cases to implement in Hive. I'd really appreciate some feedback on it - I've tried to roughly explain what I expect to happen and the checks I'll do to verify the network eventually becomes healthy. Please feel free to comment on it / edit however you see fit: https://hackmd.io/@matt/HyH46iOhY

**lightclient** 21:55
on a machine with decent specs, what's a reasonable slot time for a local testnet? i feel like i was running into some issues with 1s slot times whereas 2s seems to be more stable?

**terencechain** 22:46
we have tried 2s, and it worked well, but this was Altair without engine API.  I can try the latest soon


### 2022-01-13

**seamonkey82** 04:49
Most of my client pairs are back on track now, but lighthouse-nethermind is still showing unverified even after clearing both databases and syncing from scratch.

**seamonkey82** 04:54
and prysm-nethermind is now throwing
`ERROR powchain: Could not process deposit log: received incorrect merkle index: wanted 12 but got 13`

**ohraemez** 08:41
same here with lighthouse-nethermind and lighthouse-besu. it is stuck at 
`Jan 13 08:30:42.001 WARN Syncing eth1 block cache                est_blocks_remaining: initializing deposits, service: slot_notifier`
Noticed this warning a few days before we started finalizing so I think it broke before that. But it was displaying a number in the thousands for me for est_blocks_remaining. But doing a fresh sync (on both EL and CL) it got stuck at initializing deposits.

lighthouse-geth works for you?

**ohraemez** 08:52
also <@!340345049063882753> i tried attaching my lighthouse validator client to teku, while lighthouse beacon was giving me trouble. it is attesting fine, but fails to produce blocks. Does this generally work?

`Jan 13 05:21:48.066 CRIT Error whilst producing block            message: All endpoints failed http://localhost:64002/ => RequestFailed("Error from beacon node when producing block: ServerMessage(ErrorMessage { code: 500, message: \"An u
nexpected error occurred\", stacktraces: [] })"), service: block`
[attachment: teku.txt]

**ajsutton** 08:59
Looks like Teku wasn't able to get a payload ID that was suitable from the EL client.  Not entirely sure why but we tried to call `preparePayload` on the EL and return that but for some reason it still couldn't return one.  Not sure if there's more in the logs above that - it's quite a surprisingly complex bit of code to get all the interactions right which also means unfortunately it can be hard to give clear logging without upping the level to trace and being very noisy so we might not have a huge amount to go on.

**ajsutton** 09:01
It might be that we hadn't yet been told by the lighthouse VC that it was running that validator and needed us to call preparePayload for it, or possibly an incompatibility in that REST API between us, I'm not sure what the state of standardisation for that new API is.

**ohraemez** 09:14
nothing interesting above that. if it helps i can increase the loglevel, just tell me which one you need.

**ajsutton** 09:40
hmm, debug level is probably enough to get a better idea of what teku is doing.

**seamonkey82** 09:42
My lighthouse-nethermind is also stuck at `initializing deposits`.  lighthouse-geth is fully synced and not throwing any warns or errors.

**seamonkey82** 09:46
Though what I don't quite understand is that while there are no errors and lighthouse shows slot  ~200603 and verified, geth shows the chain head at ~151974 with both seeming to steadily increase at the same rate.

**seamonkey82** 09:51
I just double-checked my config to verify that it's not pointing at another eth1 endpoint too.

**seamonkey82** 09:53
even proposed a block 10 hours ago
https://beaconchain.kintsugi.themerge.dev/block/c1f4a01a97cf496442ebc025e2d0190bb8a6c086809e9532dd7ba8d27280d42e

**mariusvanderwijden** 09:54
Not every slot is populated by a block. There can be slots without a block

**mariusvanderwijden** 09:54
That's why theres a difference between geth and lighthouse

**ohraemez** 10:13
Interesting. Just had a look at the lighthouse logfile. while running against besu it said
`DEBG Eth1 cache sync status, ready: false`
switched to geth and it said
`DEBG Eth1 cache sync status, ready: true`
and synced the cache

**ohraemez** 10:13
but i don't see any indication what the problem is

**ohraemez** 10:15
ok teku is running with debug loglevel. i will get back to you when i (fail to) produce a block

**pawandhananjay** 11:04
you should have a log like `CRIT Could not connect to a suitable eth1 node` on lighthouse which should indicate the problem on besu

**ohraemez** 11:13
that is what i am seeing
`Jan 13 08:47:46.022 WARN Eth1 endpoint is not synced, action: trying fallback, last_seen_block_unix_timestamp: 1641239676, endpoint: http://127.0.0.1:63003/, service: eth1_rpc, module: eth1::service:265
Jan 13 08:47:46.022 CRIT Could not connect to a suitable eth1 node. Please ensure that you have an eth1 http server running locally on http://localhost:8545 or specify one or more (remote) endpoints using `--eth1-endpoints <COMMA-SEPARATED-SERVER-ADDRESSES>`. Also ensure that `eth` and `net` apis are enabled on the eth1 http server, warning: BLOCK PROPOSALS WILL FAIL WITHOUT VALID, SYNCED ETH1 CONNECTION, service: eth1_rpc, module: eth1::service:697
Jan 13 08:47:46.022 ERRO Failed to update eth1 cache, error: Failed to update Eth1 service: "All fallback errored: http://127.0.0.1:63003/ => EndpointError(FarBehind)", retry_millis: 60000, service: eth1_rpc, module: eth1::service:816`

**marekm3498** 13:53
<@!612776905380200459> <@!474451342094499868> docker or building Nethermind from source code? could you DM me nethermind logs? 🙂

**killari.** 14:39
How robust the network is currently if one were to DOS the current proposer? As I think that's still known in advance?

**tersec** 14:44
It is known in advance, for at any given time between `SLOTS_PER_EPOCH` and `2*SLOTS_PER_EPOCH` slots. It's a real concern -- at one point I saw it called the "validator privacy" problem. Don't know its current status though.

**killari.** 14:46
I assume Kintsugi is vulnerable to it?

**mariusvanderwijden** 14:49
Yes, but you need to find out which pk corresponds to which IP

**killari.** 14:51
That doesn't hard like a super hard problem, I would assume they tend to maintain quite consistent IP's too

**parithosh** 14:58
Yup, testnets tend to be a lot more centralized and if you listen for long enough you'd be able to build a list of IPs and DoS them. This would be harder on mainnet, but not impossible. 

afaik this is in the works to remedy this problem? https://ethresear.ch/t/whisk-a-practical-shuffle-based-ssle-protocol-for-ethereum/11763

**experience_** 14:59
It's my understanding that Algorand already solves this particular problem, they have a system wherein validators *privately* compute a function to determine whether they are the current leaders.

**experience_** 14:59
So they are the first to know, and other nodes only become aware of it after the block is proposed.

**experience_** 15:00
Not sure if ETH researchers have looked into this implementation and evaluated it?

**experience_** 15:01
Because if there is some solution working and already deployed on another mainnet while having been running smoothly for a while, it seems that we might as well use it if possible instead of expending resources re-inventing another solution

**parithosh** 15:03
Tagging <@!862973562243252234>  as he's probably the relevant person for this discussion

**pietjepuk** 15:06
https://www.reddit.com/r/ethfinance/comments/rd1tmi/comment/hnzaii9/

**pietjepuk** 15:07
Post by Justin Drake on that question.

**killari.** 15:13
It sounds bit risky to me to move to PoS without that defence

**killari.** 15:14
I guess it wouldn't add that much to demostrate the attack on the testnet?

**tersec** 15:56
Another mitigation could be if the proposals to switch to fewer slots per epoch, to finalize more often, go through. The issue now is that proposers (and everything else, more or less) get determined based on an epoch-wide shuffling. Smaller epochs => less lookahead or preparation time to find any given proposer. Not up to almost 13 minutes, but potentially a small fraction of that.

**tersec** 15:56
(Those affect the whole protocol balance, so it's not just a question of reducing `SLOTS_PER_EPOCH` in isolation)

**pietjepuk** 16:00
Or hope for the best after the minimal viable merge, and otherwise use ddos protection if things do go south? For home stakers I hope a VPN like mullvad will suffice, and most hosted solutions will already have anti-ddos in place.

**tersec** 16:01
Partly, it's just not that valuable an attack, against one proposer in isolation. To undermine liveness, one has to be able to keep retargeting it, and consistently knock out proposer after proposer's ability to propose.

**tersec** 16:03
It'd be useful for efforts such as MEV, or other scenarios where one wants to allow only specific proposers to do so, but there should be so many that it'd amount to something similar -- with almost 300k validators, even an attacker with thousands of validators would have to be pretty aggressive in their DoSes.

**killari.** 16:17
300k validators are not running behind 300k ips but way less


### 2022-01-14

**pk910** 00:28
is it possible to find the ip of a validator that easily?
if i understood correctly a validator might connect to various beacon nodes and is not bound to a specific one - so it'll just switch to another when the beacon node gets ddos'ed and the VC has fallback BNs..  
the VC is not visible to the net as the IP is not announced anywhere and should be safe?

**m.kalinin** 05:13
It depends on the setup. If VC is on the same machine as BN then the task of finding VC address is reduced to finding BN address that is serving particular validator which isn't that hard considering trivial heuristics like BN subscription to subnets and other more advance heuristics exist.

If VC is connected to multiple BNs via intranet it's hard to figure out VC address. And as you've mentioned VC connected to multiple BNs is more resistant to DoS attacks as it's always has fallback BNs, and potentially disseminates blocks and attestations through several BNs at the moment (or all of them).

**killari.** 09:04
I don't know the distribution of how many ip's run x% of all the validators. But I would think that you don't need to DOS that many IP's to take majority of validator power out.

Anyway, after a such attack has been conducted, I believe validators would enforce their defenses. So the attack is probably only going to be super effective for a short while. Unfortunately such defenses make it more and more expensive to run validators and we get economies of scale

**matt_mm** 09:25
I have one interesting question. I've manage to run EL+CL. I've used my own `genesis.json` for EL - but the contract storage is 1:1 with `kintsugi`. I've generated CL state file (`genesis.ssz`) using my mnemonic and 70 validators (pubkeys). After chain started (CL genesis time reached) CL was able to attest and submit blocks... How it's possible?

**parithosh** 09:31
So the contract storage is just the deposit contract, it has 0 deposits by default. The `eth2-testnet-genesis` tool adds the deposits based on information from `mnemonics.yaml`, which you defined and hence have a different validator set from Kintsugi. Your CL chain is just going to be different than the Kintsugi chain, it just happens to have the same EL deposit contract. You can reuse the EL deposit contract across as many CL chain as you like. Even if you choose the same fork version, your genesis state would be different and no kintsugi node *should* peer with you or accept your blocks in the canonical chain.

**matt_mm** 11:36
got it <@!199561711278227457> , one more time - thank you 🙂

**kommstar** 14:34
I think it is trivial to change you validators to another beacon node, also could you private network sync nodes to allow blocks, attestations and the like to be available from multiple ips at various data centers globally?

**killari.** 14:35
its trivial to find the new ips too, unless you change them constantly

**kommstar** 14:35
At some point though the attacker is going to feel like they are attacking all the nodes

**killari.** 14:36
if you arebig staker, you can invest more in infra ofcourse

**kommstar** 14:36
You could do all that on a relatively small budget

**killari.** 14:36
they attack all, but only one at time

**ryanleeschneider** 18:21
Is the following expected behavior for syncing a new geth/teku pair to kintsugi?

- geth snap syncs up to current block 
- teku independently syncs the beacon chain up to current slot
- teku then seems to set geths head to the first post-merge block, and then each block is replayed but ignored by geth in sequence

This causes geth to start spamming missing trie errors, presumably because the txpool and mining contexts aren't aware that the head was rolled back?  For example:

```
Jan 14 18:20:49 ip-10-0-65-185 geth[9213]: INFO [01-14|18:20:49.628] Ignoring already processed block         number=11179   hash=04b387..468d33
Jan 14 18:20:49 ip-10-0-65-185 geth[9213]: INFO [01-14|18:20:49.645] Setting head                             head=04b387..468d33
Jan 14 18:20:49 ip-10-0-65-185 geth[9213]: INFO [01-14|18:20:49.648] Ignoring already processed block         number=11180   hash=356876..340b4d
Jan 14 18:20:49 ip-10-0-65-185 geth[9213]: INFO [01-14|18:20:49.657] Set the chain head                       number=11179   hash=04b387..468d33
Jan 14 18:20:49 ip-10-0-65-185 geth[9213]: ERROR[01-14|18:20:49.657] Failed to reset txpool state             err="missing trie node e414ea4fc4c0bd464f1b138f8cee316e89b697496394bac90e90f652f882f4ed (path )"
Jan 14 18:20:49 ip-10-0-65-185 geth[9213]: ERROR[01-14|18:20:49.657] Failed to create mining context          err="missing trie node e414ea4fc4c0bd464f1b138f8cee316e89b697496394bac90e90f652f882f4ed (path )"
```

**mariusvanderwijden** 18:25
Right now, yes. We will change geth to only sync up to ttd point

**ryanleeschneider** 22:55
Things seemed to stall out so I restarted both teku and geth and got this error:

```
Jan 14 22:54:02 ip-10-0-65-185 geth[50961]: ERROR[01-14|22:54:02.228] Impossible reorg, please file an issue   oldnum=148,276 oldhash=62f857..0972ca oldblocks=0 newnum=148,276 newhash=62f857..0972ca newblocks=0
```


### 2022-01-17

**seamonkey82** 08:13
[attachment: nimbus-besu-state-root-mismatch.txt]

**tersec** 11:09
I don't think I've tried that combination yet, interesting

**tersec** 11:09
nor is it in the EF forkmon

**parithosh** 13:15
I haven't tested that combo yet either, afaik <@!524738020033691659> was testing a few other combos and might know more

**seamonkey82** 15:30
Can't recreate that error.  nimbus gets stuck at slot 1219.
```
INF 2022-01-17 10:29:27.203-05:00 newExecutionPayload failed                 msg="Transport is not initialised (missing a call to connect?)"
WRN 2022-01-17 10:29:27.203-05:00 Unexpected missing parent, rewind happens  topics="beacnde" peer=16U*QGbUmc rewind_to_slot=1152 rewind_epoch_count=2 rewind_fail_slot=1219 finalized_slot=1152 request_slot=1216 request_count=32 request_step=1 blocks_count=19 blocks_map=xxxx.xx.xx.x.xxxxx.xxx.xx.......
```

**matt_mm** 16:01
What are these `eth1` txs in `kintsugi` network for `10.71 Ether` and `0.00000001 MERGE`?

**seamonkey82** 16:58
10.71 ETH is how much the faucet doles out per transaction.

**matt_mm** 16:59
ahh yes... thank you

**matt_mm** 17:01
One more question I see... If you provide for example 10 `genesis validators` + `EL` deposit contract like in `kintsugi` (start network from `phase0` EL+CL), then how are you able to join with new non-genesis `validator`? I should just use `ethereal beacon deposit` for my validator? that's all?


### 2022-01-18

**ajsutton** 03:13
Heads up: Shortly we'll be merging a change into Teku to update it to match the latest beacon chain spec which renamed the `MERGE` fork to `BELLATRIX`.  That means renaming a number of config items in the network definition files.  The kintsugi network definition hasn't yet been updated with those renames so if you're pointing teku at the kintsugi network definition from GitHub you'll find it fails to start when you update next.

Fortunately teku now has a Kintsugi network definition built in and we can keep that one working.  So you can now just run:
```
teku \
  --network kintsugi \
  --Xee-endpoint http://localhost:8545
```
and it will work both before and after we merge that rename PR.

**parithosh** 08:57
From what I can tell all the client teams are ready with their PRs. I'll work on updating the official docs and configs today.

**parithosh** 09:37
Uhh I don't think i get your question exactly. 

So for kintsugi, we embed the deposits into the genesis state (72100) of them to be exact. Assuming no one has made any deposits to the deposit contract, the kintsugi chain will only detect 72100 validators. 

Now some time has passed and we have ~100 new deposits registered in the deposit contract. 

Say you want to have your own chain with the same deposit contract (BUT different genesis fork version) - your chain would know nothing about the kintsugi 72100 "embedded" genesis validators. It would additionally deem the ~100 deposits it tracks on the deposit contract as invalid (since the genesis fork version doesn't match).

**johnydony** 10:30
Kintsugi testnet will be maintained till the Merge finished?

**m.kalinin** 10:42
We're aiming to release a new version of the spec the next week or so and then make a plan on when Kintsugi testnet will be restarted/replaced with the newer one. And this newer one is definitely not the last till the actual Merge

**johnydony** 10:44
Thank you <@!425572898787426305> .

**kedos25.eth** 11:44
Will this be the last spec update or is there another one planned before the spec freeze is happening?

**m.kalinin** 11:52
This is gonna be the last major update, then we're expecting to have other minor updates and polishing before the freeze

**kedos25.eth** 14:27
Thanks!

**jgm** 21:03
Is there a public beacon node endpoint for kintsugi?

**jgm** 21:04
(for the beacon node REST API)


### 2022-01-19

**parithosh** 09:14
There isn't a public one right now, But I can DM a private one to you

**parithosh** 11:19
We've updated the kintsugi config files to include the renaming from `MERGE` to `BELLATRIX`, the new kintsugi config can be found here: https://github.com/eth-clients/merge-testnets/blob/main/kintsugi/config.yaml#L24

This change just affects CL clients, all clients have either merged renaming related changes into their unstable branches or into the kintsugi PR. Some clients even ship with a `--kintsugi` flag to make things easier 🙂

When in doubt, refer to this doc for which version is compatible: https://notes.ethereum.org/BTKyjy_GSlebktLQfVN2zg?view

Trying to use the older configs with a newer version of the client will lead to errors.

**diegolosada** 14:33
Works for Teku (was struggling with the BELLATRIX error). Thanks!

**ajsutton** 23:03
I'd recommend `--network kintsugi` with Teku - we have the config built in now. 🙂


### 2022-01-20

**seamonkey82** 03:27
I made some edits to the besu launch commands on the hackmd guide.  All of them had `--rpc-http-api` without `--rpc-http-enabled`, which doesn't happen by default, and they all include the `MINER` api which isn't necessary and will cause besu to fail to launch without also including `--miner-coinbase` and `--miner-enabled`.

**seamonkey82** 03:28
For nimbus, I removed the rpc-http flags entirely since it can only use rpc-ws anyhow, and I removed `MINER` from the `--rpc-ws-api` flags.

**seamonkey82** 03:31
That said, I've still been unsuccessful at getting nimbus-besu to sync past slot 1219.

**seamonkey82** 04:39
Um... just tried to start a fresh instance of besu without any of the mining flags and it's insisting on a coinbase.  Perhaps I jumped the gun and it only allows these flags to be omitted after the merge block has been reached.

**seamonkey82** 04:49
` WARN  | Besu | --miner-coinbase has been ignored because --miner-enabled was not defined on the command line.`

Okay, that definitely seems like a bug.  It won't do an initial launch without `--miner-coinbase` but it ignores it and proceeds because `--miner-enabled` wasn't passed.

**asn_d6** 08:13
Uhm yeah I completely forgot to shill the Whisk proposal which is made to solve that exact problem: https://ethresear.ch/t/whisk-a-practical-shuffle-based-ssle-protocol-for-ethereum/11763

Thanks <@!199561711278227457> for the pass.

While it's indeed harder in mainnet, it's definitely not too hard: https://twitter.com/Istvan_A_Seres/status/1472519296622419971

**killari.** 08:16
hey, Yeah I read that proposal. The protocol sounds quite inefficient as everyone need to shuffle the deck all the time (a lot communication). I have been thinking if one can come up with more efficient protocol. I don't know enough about the topic to know if that's possible or not. Algorand also has one solution, but it also has some features that I am not fan of.

**parithosh** 09:59
Yea I faced similar issues and was informed to use the the miner related flags😅  Afaik the team is already aware of this.


### 2022-01-21

**tbenr** 11:50
headsup: in teku we just merged a PR which renames --Xvalidators-suggested-fee-recipient-address option to --Xvalidators-proposer-default-fee-recipient. develop dockerhub image will be automatically updated shortly. Whoever is running kintsugi node with teku , if he refreshes the docker image or rebuilds against the latest master, have to update the param accordingly. <@!199561711278227457>

**parithosh** 11:58
thank you for the update 🙂

**suburbandad_** 13:54
Whoops my bad on the hackmd params.  FYI leaving off `--miner-enabled` and `--miner-coinbase` will keep besu from proposing blocks prior to the PoS transition, but otherwise will propose blocks post-PoS as long as the consensus client is passing a suggestedCoinbase.  

I'll file an issue with besu to clarify coinbase config behavior.  🙏

**metanull** 23:38
I have taken the official kintsugi testnet instructions for Prysm/geth and filled in some details necessary when starting from a base Ubuntu installation. There are some other good options for getting up and running on kintsugi, but as I have been doing since 2019, I have documented my process for my own purposes and hope others can benefit. https://github.com/metanull-operator/eth2-ubuntu/blob/master/kintsugi.md


### 2022-01-22

**cbrzn** 20:35
hey guys I am checking the documentation of the merge test plan (https://hackmd.io/@n0ble/merge-test-plan) and the link of `consensus-spec` here seems broken (sorry if this is not the right channel to say this, please let me know where I should comment these kind of things if this is not the correct place)

**pietjepuk** 20:50
it is indeed, https://github.com/ethereum/consensus-specs/tree/dev/specs/bellatrix is the new one.


### 2022-01-27

**remyroy** 13:31
What is the expected lifespan for Kintsugi?

**djrtwo** 13:32
We have a couple of minor but breaking changes coming in the engine API this week

Kintsugi will be dropped in favor of a reboot on the order of two weeks from now

**djrtwo** 13:32
assuming no further changse, this reboot would likely run through the merge

**chris2_2_2** 22:20
To comment on the meeting this morning, most of the public likely doesn't have the patience to join in multiple testnets. My suggestion would be to just have a big one before the merge. This will lead to the best test possible for the merge to ensure there are no bugs (most participants), will greatly increase confidence for the merge, and will also best help prepare people for the merge/advertise it. Also your going to have a lot of support requests on the R&D channel whenever there is a large public testnet so not having multiple will likely save some headache.

**timbeiko** 23:02
Hmm, the challenge is we have multiple testnets with usage *today*

**timbeiko** 23:03
So we need to do something about them, and I suspect most users would actually be more mad if we just shut them down. Also, each time we run one through the merge, we may learn something new/find a bug, so that's a valuable process.


### 2022-01-28

**chris2_2_2** 02:02
Agree with this. Current usage is probably a fraction of a fraction of what the final testnet will get though. Hopefully there is one major final merge testnet and if there is a bug it just repeats until there aren’t any bugs.

**timbeiko** 02:05
Yes, we plan to do at least one more major testnet before we schedule the existing ones like Goerli, Ropsten, etc. to fork. Obviously, any major bug we find means we’ll pause and re-evaluate

**killari.** 06:17
I think we get the best test coverage by merging all the existing testnets and let people to continue to use them. Its also educational for the users as they then go through the merge before it happens on mainnet

**killari.** 06:22
I guess there could be blogposts talking about what users (dapp developers, network users, node runners,..) should do

**diegolosada** 10:13
Hi!. I can't get Lighthouse to parse the new` boot_enr.yaml ` file (it works with the old one which was only one line). Could anybody confirm? <@!199561711278227457>?

**yorickdowne** 10:55
I am going to run a training program(me) for Chainlink node operators after ETHDenver. I think I'd like to run it on Sepolia, as that's the "new hotness long-running testnet". Do you have any word from the etherscan crew on whether they are already planning for sepolia.etherscan.io, and maybe even a rough ETA?

**parithosh** 11:17
The format looks correct to me, maybe someone at lighthouse can look into it?

**pawandhananjay** 11:20
can you link to the file? is it in the kintsugi config?

**parithosh** 11:21
updated ENRs are here: https://github.com/eth-clients/merge-testnets/blob/main/kintsugi/boot_enr.yaml

**pawandhananjay** 11:27
the last enr there (`enr:-LW4QDjMMkdOpr-i8cCPUboyhd1o2tcIYE93BclFLwCnmFabLya7x0sW-nHkRhlC8l7_B7UhGumRhFe5YlJLwQZSvocYh2F0dG5ldHOI__________-EZXRoMpDucelzYgAAcf__________gmlkgnY0gmlwhKEjQ92Jc2VjcDI1NmsxoQI8gwIOKKHBI3bMWwFi6gBP9YXG9L-sbtPExBUqm7VA4ohzeW5jbmV0cw-DdGNwgiM`) seems to be invalid

**pawandhananjay** 11:27
can confirm it with https://enr-viewer.com/ as well

**parithosh** 11:28
... i must've copied it wrong. Sorry about that!

**parithosh** 11:29
removed the invalid ENR now

**diegolosada** 11:33
Thanks guys!!!


### 2022-01-29

**diegolosada** 12:20
Hi!,

    as we are finishing our config for the Raspi Kintsugi image we are adding a flag for each client in order to make a port change more intuitive for the user.

There are a lot of options here depending on the client. As this is a key config flag (particularly for running several clients at once in a testnet) we thing it should be somehow standarized. These are the current flags:

Prysm: --p2p-tcp-port --p2p-udp-port
Lighthouse: --port
Teku: --p2p-port --p2p-udp-port
Nimbus: --tcp-port --udp-port

Geth: --port
Nethermind: --port
Besu: --p2p-port

Personally, I like the --port flag and think that all clients should include it.

**potuz** 15:14
This may be possible on prysm but it will require a change on logic cause historically tcp and discovery are in different ports

**diegolosada** 16:41
Sure,  I think that the --port flag should be additional to the TCP and UDP flags (meaning that --port opens both UDP and TCP  in the same port).


### 2022-01-30

**tersec** 08:26
Also handling cases where both `--port` one/both of TCP and UDP port flags are specified.

**tersec** 08:27
Separate TCP & UDP port flags are relatively unambiguous wrt edge case and cover possible configurations

**jgm** 08:34
`--port` is somewhat generic though, when you have P2P, metrics, HTTP API, perhaps gRPC API all of which have separate ports.

**ajsutton** 09:01
I'm not at all a fan of trying to standardise CLI options. There has to be a point where clients are allowed to actually differ. Teku has a style guide for it's CLI options that we follow and leads us to use `--p2p-port`  so it fits in with all the other p2p related options that start with `--p2p` (and as jgm said to differentiate from the rest api port and so on).  And unless we're going to standardise every CLI option tools will have to be able to use different CLI options for each client for a whole bunch of things anyway.


### 2022-01-31

**tersec** 08:40
the fix for this isn't some `--port` option, but `--p2p-port`, `--http-port`, (or other way to specify it, but not pretending there's one idea of "port" or that TCP or UDP namespaces overlap at all)


### 2022-02-05

**seamonkey82** 18:12
Anyone mind sending 22 kETH to seamonkey.eth?

**parithosh** 22:03
<@474451342094499868> sure, I can help with that. What do you have planned for the kiETH if I may ask? :D

**seamonkey82** 22:05
Already taken care of, but thanks.  Spun up eight additional validators for use with nimbus-besu now that the websocket frame size issue is fixed.


### 2022-02-06

**tersec** 14:48
oh, nice

**tersec** 14:49
hopefully that can also be included in the next testnet as one of the "official" pairs


### 2022-02-07

**r.alxz** 19:40
hey all, i am syncing kintsugi with ethereumjs and am stuck at block height 13323 with "invalid receipts root" error. i started going one by one to compare the tx results and at tx #2, how was this contract created using only 192 gas? https://explorer.kintsugi.themerge.dev/tx/0xcfffe667b2b27448ccc6749632253b78b5d34a8db9ca145a47e658c926926e9d

**r.alxz** 19:40
our vm is reporting 55,240 gas used for the same tx 🤔

**r.alxz** 19:43
oh did it self destruct in the constructor ?

**mariusvanderwijden** 19:44
Looks like a transaction created by my fuzzer, do you have a trace for it?
I'm currently on vacation but can try to produce a geth trace tomorrow

**r.alxz** 19:45
thanks that's very nice of you, no need to interrupt your vacation 🙂 let me dig in a bit more and i'll report back with what i find

**r.alxz** 20:57
<@!792822129019584562> helped me pull the debug_traceTransaction for it, here it is
[attachment: block-13323-trans2.json]

**r.alxz** 20:59
interesting it says `"gas":"0xd7c8"` which is the `55,240` number i reported above. maybe the explorer is showing some wonky numbers then? `Gas Used by Transaction 192 | 0.19%`

**r.alxz** 21:06
i checked against the public RPC and it's also reporting the same, so looks like it's an issue with the explorer dapp then 😄 
> ```bash
> ❯ curl -X POST https://rpc.kintsugi.themerge.dev/ -H 'Content-Type: application/json' -d '{"jsonrpc": "2.0","id": "1","method": "eth_getTransactionReceipt","params": ["0xcfffe667b2b27448ccc6749632253b78b5d34a8db9ca145a47e658c926926e9d"]}'
> {"jsonrpc":"2.0","id":"1","result":{"blockHash":"0xa3746ae40e987b470b5bf73bb05b48f5f9f71cd54ee02b5c18e0d8d9bc914544","blockNumber":"0x340b","contractAddress":"0x6e8285d6a195248dc1063f48cd6e9fb9221e68b7","cumulativeGasUsed":"0x25e68","effectiveGasPrice":"0x3b9ac9e5","from":"0xd00b5f53ea2a66ad33c3fee304bb22857dfb8a87","gasUsed":"0xd7c8","logs":[],"logsBloom":"0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000","status":"0x1","to":null,"transactionHash":"0xcfffe667b2b27448ccc6749632253b78b5d34a8db9ca145a47e658c926926e9d","transactionIndex":"0x1","type":"0x1"}}
> ```


### 2022-02-08

**mariusvanderwijden** 05:15
Ahh I remember someone already talking about this some time ago. It might be that somethings wonkey with the explorer. It changes gas costs after some time, don't know if its an issue with the explorer or geth

**mariusvanderwijden** 05:16
Since the rpc seems correct, I don't think the error is within geth

**parithosh** 08:17
We're running the blockscout explorer `v4.0.0-beta`, happy to provide more version info or logs if needed. But perhaps you can create an issue in their repo so they know?

**parithosh** 10:11
To kickoff the 2022 testnet season, I've created a doc here to list branch/docker image information (entered version/branch should be compatible with kiln spec v1) : https://notes.ethereum.org/@ExXcnR0-SJGthjz1dwkA1A/ryoL1py1q/edit

The current plan is to have `merge-devnet-4` by the end of the week if there's enough interest. It'd be great if participating client teams can update the doc linked above and perhaps send me a small list of changes I might need to make to flags/deployments (if any) 😄

Incase someone has already tried interop or local testnets with other clients, do let me know! 

To help with local testing, the team from Kurtosis has built something awesome for us. We now have the ability to spin up a multi-client, local merge testnet. This could be really valuable to test client changes against known working versions of other clients. We'd look into potential integration testing in the future. Kurtosis also supports writing tests modules, if someone has ideas, do reach out. 

Information on how to get started can be found in this note: https://notes.ethereum.org/@ExXcnR0-SJGthjz1dwkA1A/H11OzhRAK
Current version numbers, etc in the kurtosis docs are pinned to kintsugi, once we have newer versions for kiln I can update it and client teams can use kurtosis until the devnet is launched.

Potential workflow for client teams:
Build/test locally -> Test few combinations with kurtosis -> Test large scale on weekly devnet/Kiln -> Make public releases/rc's

**diegolosada** 14:50
Hi all 🙂

This is Diego from Ethereum on ARM.

We've released a Kintsugi image for the Raspberry Pi 4. It is Plug and play so it does all the necessary configuration and includes all clients ready to run through systemd services. For instance, if you want to run Geth and Lighthouse as EL+CL just start both services by running:

`sudo systemctl start geth-lh && sudo systemctl start lh-geth-beacon`

Additionally, we published an AWS ARM64 AMI for users that want to give it a try but don't have a Raspberry Pi (it is the same image but for this environment).

Please take a look at our docs for further info:

https://ethereum-on-arm-documentation.readthedocs.io/en/latest/kintsugi/kintsugi-testnet.html

Feel free to join our Discord or post here your feedback.

https://discord.gg/jU9cP64mPe

Thanks!

**timbeiko** 17:46
Very cool!

**m0_ox** 20:23
Yeah... this looks like something I mentioned a bit ago but it seems to be corrected now for newer transactions. The `gas` values and fee values used to post correctly but then diminish to some low value after some time. Always felt like the issue was at the block explorer (or API) level... but seems to not do it anymore though.

Looks like your tx was from 2 months ago but those values are still wonky in the explorer I suppose?

**seamonkey82** 21:19
kintsugi-nimbus-besu is stuck in a loop.
```
2022-02-08 16:17:25.724-05:00 | nioEventLoopGroup-3-8 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0x94f0b2087bf1f61293... at block 334654
2022-02-08 16:17:26.512-05:00 | nioEventLoopGroup-3-8 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0x94f0b2087bf1f61293... at block 334654
2022-02-08 16:17:27.478-05:00 | nioEventLoopGroup-3-8 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0x94f0b2087bf1f61293... at block 334654
2022-02-08 16:17:28.037-05:00 | nioEventLoopGroup-3-8 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0x94f0b2087bf1f61293... at block 334654
```
Restarting doesn't fix it.  
besu commit: f28dae8c4dfd7c83f3d322da11eb8bbe2a8a2563
nimbus commit: feafd6a7b9cc3ef065f489c2455acbe2282592e1

**seamonkey82** 21:27
kintsugi-prysm-besu also in a loop.
```
2022-02-08 16:26:52.074-05:00 | nioEventLoopGroup-3-9 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0x4e06b46b1daf0cb1bf... at block 334573
2022-02-08 16:26:52.936-05:00 | EthScheduler-Services-42 (importBlock) | INFO  | FullImportBlockStep | Import reached block 334600 (0xd0f72856a215a91d593bbb5b69291fda64b963b033bc620ad04866f7f5d8417e), - Mg/s, Peers: 25
2022-02-08 16:26:52.939-05:00 | EthScheduler-Services-42 (importBlock) | INFO  | FullImportBlockStep | Import reached block 334800 (0x1da16c1915745dedcbf0d6f235ff5704248f89dab90f07953344ca98fb64bd6c), 107.942 Mg/s, Peers: 25
2022-02-08 16:26:53.110-05:00 | nioEventLoopGroup-3-9 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0x4e06b46b1daf0cb1bf... at block 334573
2022-02-08 16:26:53.571-05:00 | EthScheduler-Services-39 (importBlock) | INFO  | FullImportBlockStep | Import reached block 334600 (0xd0f72856a215a91d593bbb5b69291fda64b963b033bc620ad04866f7f5d8417e), - Mg/s, Peers: 25
2022-02-08 16:26:53.573-05:00 | EthScheduler-Services-39 (importBlock) | INFO  | FullImportBlockStep | Import reached block 334800 (0x1da16c1915745dedcbf0d6f235ff5704248f89dab90f07953344ca98fb64bd6c), 161.913 Mg/s, Peers: 25
2022-02-08 16:26:53.748-05:00 | nioEventLoopGroup-3-9 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0x4e06b46b1daf0cb1bf... at block 334573
```

**seamonkey82** 21:30
kintsugi-teku-besu Invalid block at #333142
[attachment: kintsug-teku-besu.txt]

**seamonkey82** 21:31
kintsugi-lodestar-besu loop
```
2022-02-08 16:30:53.451-05:00 | EthScheduler-Services-18 (importBlock) | INFO  | FullImportBlockStep | Import reached block 334800 (0x1da16c1915745dedcbf0d6f235ff5704248f89dab90f07953344ca98fb64bd6c), - Mg/s, Peers: 25
2022-02-08 16:30:53.606-05:00 | nioEventLoopGroup-3-3 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0xe15d530dcd14bb6a4a... at block 334601
2022-02-08 16:30:54.158-05:00 | EthScheduler-Services-17 (importBlock) | INFO  | FullImportBlockStep | Import reached block 334800 (0x1da16c1915745dedcbf0d6f235ff5704248f89dab90f07953344ca98fb64bd6c), - Mg/s, Peers: 25
2022-02-08 16:30:54.347-05:00 | nioEventLoopGroup-3-3 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0xe15d530dcd14bb6a4a... at block 334601
2022-02-08 16:30:54.910-05:00 | EthScheduler-Services-18 (importBlock) | INFO  | FullImportBlockStep | Import reached block 334800 (0x1da16c1915745dedcbf0d6f235ff5704248f89dab90f07953344ca98fb64bd6c), - Mg/s, Peers: 25
2022-02-08 16:30:55.119-05:00 | nioEventLoopGroup-3-3 | INFO  | SyncTargetManager | Found common ancestor with peer Peer 0xe15d530dcd14bb6a4a... at block 334601
```

**parithosh** 22:05
Seems like the EF teku-besu nodes are down too. But lighthouse-besu seems up.

**ajsutton** 22:12
We did recently discover that besu is (correctly) validating the finalized hash that it gets sent. Teku this whole time turns out to have been sending the head hash as the finalized hash.  So might be worth pulling the latest teku develop image to get that fix.


### 2022-02-09

**suburbandad_** 05:10
<@!474451342094499868> - We will try to reproduce tomorrow with that sha.  The canary nodes we are running have not had any incidents, but they are several commits back.  Thx for the bug report


### 2022-02-10

**tersec** 07:50
On the Kintsugi  (`merge-kintsugi`) branch of Geth from the "how to connect to kintsugi" hackmd, commithash `63a89820ca9721ef2256859391db5a5920faf16c`:

`ERROR[02-08|23:35:24.090] Please file an issue, skip known block execution without receipt hash=6723bf..8052d5 number=335,210`
and
`ERROR[02-08|23:35:24.098] Please file an issue, skip known block execution without receipt hash=e54cac..f2096e number=335,264`

**parithosh** 08:52
Has anyone tried to use kurtosis to test their local kiln v1 compatible builds? Would love to hear how that went 🙂

**tbenr** 09:05
in that regard, if anyone wants to test teku in "kiln" mode, there is new hidden param  `--Xee-version kiln` . If not specified, teku is currently configured to run in "kintsugi" mode by default.

**parithosh** 09:09
that's good to know! thanks 🙂

**mariusvanderwijden** 09:53
Yeah that error message can be ignored. With the new semantics we break the assumption in another place that we can not reorg to a head below the current head

**tersec** 15:07
"All-to-All persistent testnet – All ready EL and CL teams create a long-lived devnet to replace Kiln 🔥🧱"replace Kintsugi" presumably?

**timbeiko** 15:35
Yes exactly

**timbeiko** 15:35
Ahh, just noticed the typo, thanks!

**seamonkey82** 18:02
ETH development moving so fast that devnets are superseded before they launch now. 🚀 😁

**seamonkey82** 23:39
The latest lodestar commit breaks things for kintsugi.
```
WARN [02-10|18:36:33.739] Served engine_newPayloadV1               conn=127.0.0.1:45284 reqid=12633 duration="12µs"     err="the method engine_newPayloadV1 does not exist/is not available"
```


### 2022-02-11

**potuz** 00:38
I've seen this error three times and in the three different occasions it was my fault: not initializing the chain, not enabling engine in the API, not running the right branch

**seamonkey82** 00:56
Startup commands for geth and lodestar remain unchanged.  I've been using the master branch for lodestar.  Rebuilding and restarting lodestar after `git reset --hard HEAD~1` has yielded no additional errors in geth.  That said, it isn't doing anything at all yet because lodestar takes a painfully long time to peer.

**seamonkey82** 00:59
...even with `--enr.ip`, `--enr.udp`, and `--enr.tcp` explicitly defined and forwarded.

**seamonkey82** 02:03
Hmm.  Still happening with the previous commit as well.  Both lodestar-geth and lodestar-besu are showing the same error.
```
Feb-10 21:03:16.289 [CHAIN]           error: Block error slot=403969, errCode=BLOCK_ERROR_EXECUTION_ERROR code=BLOCK_ERROR_EXECUTION_ERROR, errorMessage=JSON RPC error: Method not found, engine_newPayloadV1
Error: BLOCK_ERROR_EXECUTION_ERROR
    at verifyBlockStateTransition (/home/seamonkey/Downloads/merge-testnets/kintsugi/lodestar/packages/lodestar/src/chain/blocks/verifyBlock.ts:265:15)
    at runMicrotasks (<anonymous>)
    at processTicksAndRejections (node:internal/process/task_queues:96:5)
    at verifyBlock (/home/seamonkey/Downloads/merge-testnets/kintsugi/lodestar/packages/lodestar/src/chain/blocks/verifyBlock.ts:46:40)
    at processChainSegment (/home/seamonkey/Downloads/merge-testnets/kintsugi/lodestar/packages/lodestar/src/chain/blocks/index.ts:101:34)
    at Timeout.JobItemQueue.runJob [as _onTimeout] (/home/seamonkey/Downloads/merge-testnets/kintsugi/lodestar/packages/lodestar/src/util/queue/itemQueue.ts:85:22)
```

**potuz** 02:56
Wait, in Kintsugi you shouldn't be using `newPayload` you should be using `executePayloadV1` perhaps you're using kiln branches of the EL clients?

**potuz** 03:06
Or rather perhaps you're using kiln CL with Kintsugi EL

**seamonkey82** 04:21
Looks like the kiln spec was recently merged into lodestar master, so I guess I have to stay on one prior for kintsugi.
https://github.com/ChainSafe/lodestar/pull/3736

**seamonkey82** 04:36
I just noticed that the instructions for besu on the hackmd kintsugi doc use a `kintsugi` branch, which doesn't exist.  There is only `merge` and `merge-kintsugi-v3`.  I've been using `merge`.

**seamonkey82** 05:06
Switching to `merge-kintsugi-v3` appears to have fixed most besu issues.  However, teku-besu is throwing 
```
2022-02-11 00:00:12.279 ERROR - PLEASE FIX OR REPORT | Unexpected exception thrown for beaconchain-async-11
java.util.concurrent.CompletionException: java.lang.IllegalArgumentException: Invalid remote response: -32000: Parent block not found
```

**ajsutton** 05:18
So teku is being too noisy about that (I may have managed to tone it down a bit but it's probably still not right) but I'm not sure why besu would be returning that - if it doesn't have the parent block it should trigger a sync and return SYNCING.  The only other time I've seen that reported besu had no peers and so couldn't ever reach the TTD block and the errors stopped happening once the networking issue was fixed.

**seamonkey82** 05:33
besu shows continuous `Consensus fork-choice-update` messages while teku repeats that error.

**seamonkey82** 05:37
```
2022-02-11 00:37:00.239 INFO  - Epoch Event *** Epoch: 12755, Justified checkpoint: 12753, Finalized checkpoint: 12752, Finalized root: e58beb432baf56de3adb43406a6c9736823653bc417bf64152bdf1662ddf4cfd
2022-02-11 00:37:00.466 INFO  - Execution Client is back online
2022-02-11 00:37:02.554 ERROR - Execution Client is offline
```

**ajsutton** 05:40
Yeah I think besu is returning an error from ever fork choice updated message we send.

**tersec** 10:53
`mergemock` doesn't seem to implement `eth_getBlockByNumber`? So far I'm having to hardcode the eth1 genesis block hash for it to be willing to create payloads.

**tersec** 10:53
(Well, and then execute them successfully)

**tersec** 16:01
<@!360491619402776577>  What's the difference between your `engine-api-new` branch of geth (referenced in the engine API test vectors, which oddly also say they're on "v1.0.0.alpha.5+" instead of "v1.0.0.alpha.6") and the `kintsugi-v2-sync` branch?

**mariusvanderwijden** 16:03
Doesn't matter, you should use merge-kiln. Updated the test vectors accordingly

**mariusvanderwijden** 16:03
I made the vectors before the spec was released, thus 5+

**tersec** 17:20
```
$ scripts/check_merge_test_vectors.sh 
engine_forkchoiceUpdatedV1 response: {"jsonrpc":"2.0","id":67,"result":{"payloadStatus":{"status":"VALID","latestValidHash":null,"validationError":null},"payloadId":"0xa247243752eb10b4"}}
Unexpected response to engine_forkchoiceUpdatedV1
```

**tersec** 17:20
i.e. it's `null`, not whatever other representation of 0 or a null-ish value, as the test vectors would suggest

**tersec** 17:21
Also
> ERROR[02-11|18:19:01.479] Impossible reorg, please file an issue   oldnum=0 oldhash=3b8fb2..1ddd4a oldblocks=0 newnum=0 newhash=3b8fb2..1ddd4a newblocks=0

**tersec** 17:46
<@!360491619402776577> likewise for the "execute the payload" step, it's returning
> {"jsonrpc":"2.0","id":67,"result":{"status":"VALID","latestValidHash":"0x3559e851470f6e7bbed1db474980683e8c315bfce99b2a6ef47c057c04de7858","validationError":null}}
instead of the stated:
> {"jsonrpc":"2.0","id":67,"result":{"status":"VALID","latestValidHash":"0x3559e851470f6e7bbed1db474980683e8c315bfce99b2a6ef47c057c04de7858","validationError":""}}

**mariusvanderwijden** 17:48
Yeah, the real behavior is correct, the stated one is outdated

**mariusvanderwijden** 17:48
I'm on vacation. Will fix on monday

**tersec** 17:48
Alright


### 2022-02-12

**g11tech** 11:27
right ✅  , just fyi for rest, one can target `kintsugi` branch of lodestar for kintsugi builds, master now tracks `kiln` apis. 🙏


### 2022-02-13

**0xhummingbird** 08:28
When can I get the test coin?

**0xhummingbird** 08:31
When can I get Kintsugi test coin?

**batenieth** 08:31
check this 
https://faucet.kintsugi.themerge.dev/

**0xhummingbird** 08:32
thank you！

**0xhummingbird** 08:35
[attachment: unknown.png]

**0xhummingbird** 08:35
No to the account

**0xhummingbird** 08:36
I check the block browser and it shows that the last payment was made a day ago.


### 2022-02-14

**tersec** 08:32
```
> WARN [02-14|09:29:11.568] Reorg to previous block 
ERROR[02-14|09:29:11.568] Impossible reorg, please file an issue   oldnum=0 oldhash=3b8fb2..1ddd4a oldblocks=0 newnum=0 newhash=3b8fb2..1ddd4a newblocks=0
INFO [02-14|09:29:11.569] Chain head was updated                   number=0 hash=3b8fb2..1ddd4a root=ca3149..2bdf45 elapsed="386.624µs" age=52y10mo2w
INFO [02-14|09:29:11.569] Creating new payload for sealing 
INFO [02-14|09:29:11.569] Producing block                          parentHash=3b8fb2..1ddd4a
DEBUG[02-14|09:29:11.569] Reinjecting stale transactions           count=0
INFO [02-14|09:29:11.569] Created payload for sealing              id=0xa247243752eb10b4 elapsed="374.668µs"
DEBUG[02-14|09:29:11.569] Served engine_forkchoiceUpdatedV1        conn=127.0.0.1:40632 reqid=67 duration=1.719387ms
DEBUG[02-14|09:29:11.597] Served engine_getPayloadV1               conn=127.0.0.1:40636 reqid=67 duration="475.937µs"
INFO [02-14|09:29:11.613] Imported new potential chain segment     blocks=1 txs=0 mgas=0.000 elapsed="184.277µs" mgasps=0.000 number=1 hash=3559e8..de7858 age=52y10mo2w dirty=0.00B
INFO [02-14|09:29:11.613] Left PoW stage 
DEBUG[02-14|09:29:11.613] Served engine_newPayloadV1               conn=127.0.0.1:40638 reqid=67 duration="616.749µs"
INFO [02-14|09:29:11.627] Chain head was updated                   number=1 hash=3559e8..de7858 root=ca3149..2bdf45 elapsed="68.412µs"  age=52y10mo2w
```
`Impossible reorg` running the merge test vectors on `merge-kiln` using https://github.com/status-im/nimbus-eth2/blob/unstable/scripts/check_merge_test_vectors.sh

**tersec** 08:34
those are just the merge test vectors copied into a shell script

**mariusvanderwijden** 08:34
Again, this is just a weird error message (since setHead breaks an assumption that we previously had), you can just ignore it

**tersec** 08:35
alright

**tersec** 08:38
(also, spelling nit, "Forkcoice requested unknown head")

**mariusvanderwijden** 08:39
Thanks fixed


### 2022-02-15

**terencechain** 17:27
<@!360491619402776577> May I pick your brain for this one? I'm running local interop between Prysm and Geth and observed this odd behavior:

Geth logs:
```
INFO [02-15|09:16:20.076] Chain head was updated                   number=5 hash=aec60d..ab02bf root=ca3149..2bdf45 elapsed="408.525µs" age=17m28s
INFO [02-15|09:16:20.076] Creating new payload for sealing
INFO [02-15|09:16:20.076] Producing block                          parentHash=aec60d..ab02bf
INFO [02-15|09:16:20.076] Created payload for sealing              id=0x1511e4dc081eee62 elapsed="148.36µs"
WARN [02-15|09:16:20.329] Forkchoice requested unknown head        hash=d49a41..d6adf5
WARN [02-15|09:16:32.056] Forkchoice requested unknown head        hash=d49a41..d6adf5
```

- Prysm called fcu with attri and received payload where `parentHash=aec60d..ab02bf`, 
- Prysm received payload `hash=0xd49a41`, `parentHash=aec60d` and `number=6`
- Prysm called `newPayload` with `hash=0xd49a41` and received `VALID`
- Then prysm called fcu with `headBlockHash=0xd49a41` with attri and got `VALID` but `payloadID` is `nil`. This corresponds to `Forkchoice requested unknown head` in geth logging

**terencechain** 17:28
(runing `d401077427294283d5bcfa1e70ff73fc7f6da0e8` on `merge-kiln`)

**mariusvanderwijden** 17:29
Hmm that's weird :/ shouldn't happen imo, do you have some repro for this?

**terencechain** 17:29
I'll document the steps now. Will share in a sec. Thanks!

**mariusvanderwijden** 17:39
I'm ooo already, will take a look tomorrow

**terencechain** 17:44
no worries, thanks!

**terencechain** 18:04
when you get a chance: https://hackmd.io/@prysmaticlabs/HyH_Xwt15


### 2022-02-16

**terencechain** 00:07
The previous bug was on our end. I fixed it and I pushed the fix to the latest commit and I updated the interop doc.

I ran into another odd behavior. This one is geth returning `INVALID_BLOCK_HASH` on `NewPayloadV1`. Reason:
```
blockhash mismatch, want c6f474a6a47d6846d56bbdba906b91cf5a01e5145626febef06dbff70345764f, got 18aa04050395fd4664f75f85c0825b918b88418d2569b670a145528640516a7d"
```

Although I can confirm that the right hash was received via:
```
Engine API request received              method=ExecutePayload number=6 hash=c6f474..45764f
```

I updated the interop doc to reflect this odd case. Lmk if I'm missing anything obvious 🙏

**ja_0001** 01:08
Hi. Is there a MEV defined for the merge ? What is the EIP ?

**tersec** 02:33
One of the main efforts on the consensus side is https://github.com/flashbots/mev-boost

**ja_0001** 02:44
So is feeRecipient pre-determined? Is it fixed ? How is it calculated? EIP ?

**terencechain** 02:56
Figured this out. This was another bug on our end. We didn't correctly marshal/unmarshal base fee per gas in our newly implemented engine API client (endianness). Everything is resolved. Thanks 🙂

**mariusvanderwijden** 06:50
So I don't need to do anything? :D Thanks for figuring it out!

**terencechain** 07:04
Nope! Prysm and Kiln can interop on kiln v1 spec. I will try to include other CL/El clients combo now

**mariusvanderwijden** 07:06
🔥 🔥

**parithosh** 09:44
whoop whoop whoop 😄
can you DM me image info so i can test it locally as well?

**tersec** 12:43
<@!199561711278227457> would it be possible for Nimbus to get some validators to run on top of any EF ones for devnet-4?

**parithosh** 13:26
yes of course! 🙂

**parithosh** 19:08
`merge-devnet-4` would most likely be tomorrow, current participants would be: teku, nimbus, prysm, lodestar + geth,nethermind. It'll be a small scale testnet, meant as a dress rehearsal for kiln and to allow client teams to have something to sync to, Kiln spec v1 implementation is required to be a part of the testnet. I think i have the latest branch/flag info from all the teams, do lemme know if i should wait for any PR or missed your client 🙂

**mariusvanderwijden** 19:10
Will you add some extra keys for LH, Besu + clients? So that they can join later on

**parithosh** 19:12
Yup, I'll keep a few keys set aside + the queue will be empty anyway, we can make as many deposits as we like for new clients.


### 2022-02-17

**parithosh** 12:25
If someone wants to join `merge-devnet-4`, configs and enr/enode have been published here: https://github.com/eth-clients/merge-testnets/tree/main/merge-devnet-4

**parithosh** 12:25
Please do note that this is just a dress rehersal testnet, it is not meant as a replacement for Kintsugi. The aim of the testnet is to help us test a new spec version in a semi-public manner.

**tersec** 12:37
Is there going to be a block explorer and fork/consensus monitor?

**parithosh** 12:44
Yup, probably a bit delayed but I will share the link. 

Gonna DM you the nimbus keys now

**tersec** 12:48
got them, thanks

**djrtwo** 15:41
Awesome <@!199561711278227457> !

**tbenr** 15:47
hey <@!360491619402776577>  is there a branch with which I can play with kilnV2 (config exchange + jwt auth)?

**mariusvanderwijden** 16:16
Not yet, can build something for you

**tbenr** 16:26
if you have something, why not

**mariusvanderwijden** 16:27
https://github.com/MariusVanDerWijden/go-ethereum/tree/merge-kiln-jwt

**mariusvanderwijden** 16:27
Here you go

**tbenr** 16:35
one other question about command line. When i run a single local node, to start mining o run miner.start() in console (i'm using the same genesis.json of testnet-4). But  it starts mining very fast and maxing out the cpu. using this command line
```
$GETH --networkid=1337752 --http --ws --http.api "admin,engine,net,eth" --http.port 8488 --datadir "${DATADIR}" --allow-insecure-unlock --unlock "0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b" --password "" --bootnodes "" --mine --port 30323 console
```

**tbenr** 16:36
should i do something different?

**mariusvanderwijden** 16:36
You can use miner.start(1) to only start a single thread

**tbenr** 16:36
great thanks

**mariusvanderwijden** 16:36
or --miner.threads 1 on startup

**tbenr** 16:42
or maybe switching to this https://raw.githubusercontent.com/ajsutton/merge-scripts/main/geku/execution-genesis.json ?

**mariusvanderwijden** 16:45
You could do that too

**mariusvanderwijden** 16:45
Will produce a block once every 5 seconds until ttd of 200 is reached

**tbenr** 16:46
yeah, more convenient. thnx

**parithosh** 18:50
We had multiple competing miners pre TTD and the eth1 chain had forked off. Some nodes observed a different terminal block than the others. However, the nodes did later on agree on just one terminal block and I guess re-orged to the correct chain as expected. So yaaay resilience 😄

The chain is continuing  and finalizing as expected. Our beaconexplorer however relies on a lighthouse node, so we are unable to set one up at this time. The remaining tooling can be found here: https://devnet4.themerge.dev/

**tersec** 18:57
are these real, or? it's a bit odd that all of Nimbus, Prysm, and Teku have nodes doing this, while others nodes running are apparently mostly fine
[attachment: 2022-02-17-195554_739x424_scrot.png]

**parithosh** 19:00
Noo, i think the monitor is off

**parithosh** 19:00
i'm ssh'ed into the node and they're all on the same head (prysm isn't, but its being looked into)

**timbeiko** 19:16
Nice! How long did it take nodes to re-org to the correct chain, and how "deep" was the re-org?

**parithosh** 19:19
First terminal block was detected at 17:02 and the next one at 17:03, so not too long apart. The other forks were too far behind, so i think the nodes skipped forward to the one ahead.

**timbeiko** 19:19
Got it, thanks!


### 2022-02-18

**m.kalinin** 08:15
this is great! 🔥


### 2022-02-21

**sdfgsdfg0** 00:08
is the kintsugi faucet not working ? It said successfully sent tokens, but the chain explorer doesn't show anything ? Could it be because I'm using the same mainnet wallet ? I thought they were interoperable

**parithosh** 08:40
<@!131476523050860545> seems like the faucet is down, I'm unable to get some kiETH as well

**skylenet** 08:42
I'm working on applying some fixes right now. Should be more stable soonᵀᴹ

**skylenet** 09:09
Fixes have been applied and hopefully it's more stable now 🙏

**marioevz** 16:34
Hi all, the hive CL mock test vectors for the execution clients have been merged to ethereum/hive master: https://github.com/ethereum/hive/tree/master/simulators/ethereum/engine
I'm keeping a tracking page for the test results over here:
https://notes.ethereum.org/xnKiAcNlT2aZ66DdH8LM6g?view
At the moment the tests have only been executed in geth and nethermind, because changes are necessary to the hive client in order to run the tests.
Please reach out to me and I can help out running the test on remaining clients 🙌


### 2022-02-23

**leobago** 15:24
Hello, as some of you know, my team is doing a performance analysis of all clients. We will be contacting your teams in case of questions or for debugging. The goal of this project is not to say "X is good, Y is bad" but rather to provide feedback to client teams, to publish data for the whole community and in general to be as constructive as possible for the benefit of the ecosystem. While we would love to go into a deep detailed analysis of the different optimizations applied by different teams, this work is more to make sure most clients are ready for the merge and provide corrective guidelines when needed. Hopefully, this data can be of support for those running nodes/validators to have a clear vision of the whole spectrum of clients available and their performance.

**leobago** 15:24
Here I leave a small draft of what we are planning, feel free to provide comments/remarks or ask questions.

**leobago** 15:24
https://hackmd.io/@0osaCWP4RK6mRQxVyU54OA/SyOtylbg9


### 2022-02-24

**parithosh** 16:02
I've updated the kurtosis docs to use the latest client team images. If anyone want to try local testnets, you can follow the docs here: https://notes.ethereum.org/@ExXcnR0-SJGthjz1dwkA1A/H11OzhRAK


### 2022-02-25

**marioevz** 19:40
Hi all, I have updated the hive simulator Engine API test vectors to match the requirements of the kiln public testnet in this PR over here: https://github.com/ethereum/hive/pull/507
And updated the tracking page with a couple of new tests also:
https://notes.ethereum.org/xnKiAcNlT2aZ66DdH8LM6g?view
The tests do send the JWT header, but a client modification in hive needs to be done in order to include the secret parameters.
Again if any clients would like to run these tests please let me know 🙌


### 2022-02-27

**wildmolasses** 17:55
Hey everybody, any recommendation on how to deploy https://eips.ethereum.org/EIPS/eip-1820#deployment-transaction ? It seems pre-eip155 txs are not accepted over rpc

**wildmolasses** 18:53
oh, perhaps it can be sent to a node which allows such tx via `--rpc.allow-unprotected-txs`


### 2022-02-28

**wildmolasses** 05:09
hey if anyone is bored and feels like sending this (already signed) eip 1820 deploy raw tx, please dooo...

I can't do it via https://rpc.kintsugi.themerge.dev because of replay protection(EIP155), meanwhile i'm trying to sync execution layer via geth docker image but each restart no peers have been found 😵  alternatively if i'm to blame for some networking misconfiguration plz let me know, thanks a bunch 🙏
[attachment: Screen_Shot_2022-02-27_at_11.06.39_PM.png]
[attachment: message.txt]

**johnydony** 08:59
Hello Guys. 
When I started to using geth repo is ; https://github.com/MariusVanDerWijden/go-ethereum/tree/merge-kiln

This repo and branch is suited to attach devnet 4?

**mariusvanderwijden** 08:59
yes

**johnydony** 09:01
Thank you!

**parithosh** 13:24
In case any client team is interested in running some validators for the kiln testnet, do let me know and I can plan you guys in. I've already set aside keys for those who asked 🙂

**lightclient** 17:54
Anyone else see lighthouse issuing fcu with zero hashes? Seems like it kicks off after it fails to get a payload:
```
[cd662e2b] Feb 28 17:52:31.078 INFO Found terminal block hash               block_hash: 0x7f7129c4559f34a23282a22ad461ad9d3dea78939bb2aec4a92054bc22b503fb, te
rminal_total_difficulty: 5000000, terminal_block_hash_override: 0x0000000000000000000000000000000000000000000000000000000000000000, service: exec
[a99cc40d] Feb 28 17:52:28.001 WARN Low peer count                          peer_count: 1, service: slot_notifier
[0b290468] INFO [02-28|17:52:39.078] Created payload for sealing              id=0x4c1bdf7b8309c71a elapsed="261.408µs"
[e9a255ce] Feb 28 17:52:23.052 CRIT Error whilst producing block            message: All endpoints failed http://172.17.0.50:4000/ => RequestFailed("Error fro
m beacon node when producing block: ServerMessage(ErrorMessage { code: 500, message: \"UNHANDLED_ERROR: GetPayloadFailed(EngineErrors([Api { id: \\\"http://17
2.17.0.49:8545/\\\", error: Json(Error(\\\"missing field `status`\\\", line: 0, column: 0)) }, Api { id: \\\"http://172.17.0.49:8545/\\\", error: Json(Error(\
\\"missing field `status`\\\", line: 0, column: 0)) }]))\", stacktraces: [] })"), service: block
[cd662e2b] Feb 28 17:52:31.080 INFO Execution engine online                 id: http://172.17.0.52:8545/, service: exec
[0b290468] INFO [02-28|17:52:39.119] Looking for peers                        peercount=1 tried=21 static=0
[e9a255ce] Feb 28 17:52:23.668 INFO Connected to beacon node                endpoint: http://172.17.0.50:4000/, version: Lighthouse/v2.1.0-79db2d4/x86_64-linu
x
[cd662e2b] Feb 28 17:52:31.080 INFO Issuing forkchoiceUpdated               id: http://172.17.0.52:8545/, forkchoice_state: ForkChoiceState { head_block_hash:
 0x0000000000000000000000000000000000000000000000000000000000000000, safe_block_hash: 0x0000000000000000000000000000000000000000000000000000000000000000, fina
lized_block_hash: 0x0000000000000000000000000000000000000000000000000000000000000000 }, service: exec
```

**pawandhananjay** 17:56
which branch for lighthouse and geth?

**lightclient** 18:04
mmm i think maybe forgotten to pull the latest docker images

**lightclient** 18:04
does `latest` for lighthouse work with `MariusVanDerWijden/go-ethereum:merge-kiln`?

**pawandhananjay** 18:06
yep that should work, we have some more changes to get in before being `merge-kiln-v2` compliant

**lightclient** 18:12
okay, just pulled `latest` and still seeing some fcu's with zero hashes

**pawandhananjay** 18:13
hmm not sure why tbh, can you send me the logs?


### 2022-03-01

**wildmolasses** 04:11
hey yall, peer count been at 0 for a few days on kintsugi execution layer, do i need to open some ports or is everyone on kiln already? thanks!

**parithosh** 08:56
Kiln hasn't been launched yet and Kintsugi should still have more than enough peers. Maybe you can try adding more bootnodes? you should be able to find a list here: https://github.com/eth-clients/merge-testnets/tree/main/kintsugi

**parithosh** 13:58
Hey everyone, 

We'd like the Kiln testnet to be the last public testnet before we starting merging existing testnets. In order to ensure a smooth experience for end users: with documentation, releases, tooling and stable clients, we'd like to delay the testnet to next week. 

We would still have a devnet this week instead, the devnet would require a minimum of kiln v1 + renaming from v2 as discussed earlier. This would allow us to still test the spec and yet gain some time for the more public testnet. 

If all client teams are ready next week, we would like to launch kiln with the full v2 spec, i.e, with auth as well. 

Configs and information about merge-devnet-5 would be made available tomorrow morning, if client teams still want to take part in running validators - please do let me know. The PoW phase for the devnet will be quite long, so anyone should be able to join pre-merge.

**djrtwo** 14:01
Just some additional context/thoughts

We have two goals with these testnets -- harden the software to prepare for production and ensure users can test their setups

Pushing back a "public kiln" doesn't really set the former back as we continue onward with developmnt and devnets.

and usrs having Kiln for all of march prior to forking our "main" public testnets" also satisfies the latter goal.
And the latter goal is best satisfied with feature-complete software (and maybe docs??? 😅 )

**tersec** 15:53
I'm a little concerned about how compelling the with-auth version is for now: https://github.com/ethereum/execution-apis/issues/162#issuecomment-1054199968

**tersec** 15:54
> We have been discussing this and ended up with TLS as a solution for encrypting communication channel between CL and EL. In this case extra auth scheme becomes redundant.

There's not 100% agreement with him, e,g, the last comment ("TL;DR: based on the constraints of the spec, JWT works fine as there is no serious downside that necessitates using a more niche schema."), of course.

**ajsutton** 21:05
Sounds good. Can we get the network config and genesis state soon? If we're wanting the public to use this it would be good to have it in actual releases which takes time.


### 2022-03-02

**pi118** 03:46
Hello, kiln test net to send to me, thank you

**parithosh** 11:53
Yup, I'll def hand out kiln configs well ahead of time.

**parithosh** 11:55
Configs for `merge-devnet-5` are out now: https://github.com/eth-clients/merge-testnets/tree/main/merge-devnet-5

CL genesis only happens tomorrow at 4 UTC, so everyone participating should have enough time. 

EL genesis has already occurred, TTD is set 100x more than last times so we should be in PoW mode for a few days. 

Links to tooling will be shared shortly


### 2022-03-03

**skylenet** 11:46
Tooling for devnet5 is up: https://devnet5.themerge.dev/

**ohraemez** 19:46
I think the TTD on the main page is wrong should have two more zeros 🙂
https://github.com/eth-clients/merge-testnets/blob/488013d73cf03fe01e528777708bfae886ac2d29/merge-devnet-5/config.yaml#L26

**ohraemez** 19:51
Do we still need to specify specify this in command line? According to the kintsugi doc Prysm and Nimbus need it (but not prysm-geth 🤷‍♂️ ).
https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw

**skylenet** 20:39
You're right! Thanks for reporting. I just fixed it 🙏

**lightclient** 21:33
I'm having trouble starting nethermind in mining mode, any thoughts? I've set in `Init` in the config for `IsMining` to be true, but it doesn't seal any blocks


### 2022-03-04

**lightclient** 05:26
Also having issues with teku, any idea why it thinks the current slot is undefined? Teku then terminates
```
[4f7208aa] 2022-03-04 05:23:49.270 INFO  - Syncing     *** Target slot: 0, Head slot: 0, Remaining slots: 0, Connected peers: 1
[963a6780] 2022-03-04 05:23:49.328 INFO  - Syncing     *** Target slot: 0, Head slot: 0, Remaining slots: 0, Connected peers: 1
[4f7208aa] 2022-03-04 05:23:51.003 INFO  - Not performing attestation duties for slot 1 because it is too far ahead of the current slot UNDEFINED
[4f7208aa] 2022-03-04 05:23:51.006 INFO  - Not performing block aggregation duties for slot 1 because it is too far ahead of the current slot UNDEFINED
[4f7208aa] 2022-03-04 05:23:51.007 INFO  - Not performing attestation aggregation duties for slot 1 because it is too far ahead of the current slot UNDEFINED
[963a6780] 2022-03-04 05:23:51.003 INFO  - Not performing attestation duties for slot 1 because it is too far ahead of the current slot UNDEFINED
[bc232e55] INFO [03-04|05:23:51.006] Looking for peers                        peercount=1 tried=13 static=0
[963a6780] 2022-03-04 05:23:51.007 INFO  - Not performing block aggregation duties for slot 1 because it is too far ahead of the current slot UNDEFINED
[963a6780] 2022-03-04 05:23:51.007 INFO  - Not performing attestation aggregation duties for slot 1 because it is too far ahead of the current slot UNDEFINED
[2f85af00] 2022-03-04 05:23:51.029 WARN  - Validator   *** Slashing protection not loaded for validators: 8ad0890, b88c7ca, 8dcd8d9, b46bfec, 92c72cd, b348957
, a5a3303, 8ffa99a, af01340, 96d777b, 9497c98, a0ab450, a2d95d2, 8ee610c, 82132f0, abacfae, 8dff607, b64ba5f, 8c2dce7, a56eef6? (32 total)
[0a243b69] 2022-03-04 05:23:51.031 WARN  - Validator   *** Slashing protection not loaded for validators: b98136d, a6d3a72, 88d34de, aeedfd8, a1a6130, aaef6c2
, aeb0f58, 8700336, 9125e1f, 98bf021, 9269c97, 8dacfba, 8a4b488, 828fd6a, 8b62119, a7337dc, a93720c, adaf074, 87c4672, b6be9da? (32 total)
[0a243b69] 2022-03-04 05:23:51.039 ERROR - Failed to request validator duties for epoch 0. Retrying after delay.
[0a243b69] java.util.concurrent.CompletionException: tech.pegasys.teku.api.exceptions.RemoteServiceNotAvailableException: Server error from Beacon Node API (u
rl = http://172.17.0.6:4000/eth/v1/validator/duties/proposer/0, status = 503)
```

**lightclient** 05:42
oh, i'm running these as separate processes, could that be the issue? cc: https://github.com/parithosh/consensus-deployment-ansible/blob/143a9252af3a78f63d5813e5f7cf5f5a7afeae8b/kintsugi-testnet/inventory/group_vars/eth2client_teku.yml#L72

**parithosh** 08:47
A while back the teku team told me to use the single service instead of split beacon/validator. I haven't re-evaluated that advice since like dec😅 

But I can confirm that im running quite a lot of teku beacon/validators as a single process and have no issues.

**marekm3498** 12:39
We don't mine with PoW. This setting will work with Clique/AuRa consensus, but we don't support mining with PoW 🙂

**lightclient** 14:00
Thank you <@!199561711278227457> + <@!758579010027782144> 👍


### 2022-03-05

**ohraemez** 00:21
my lh-geth ran fine for a few hours on merge-devnet-5. but now I am seeing the following error:
`Mar 05 00:19:02.443 ERRO Failed to update eth1 cache             error: Failed to update eth1 block cache: "FailedToInsertEth1Block(InconsistentTimestamp { parent: 1646386176, child: 1646385811 })", retry_millis: 60000, service: eth1_rpc`

**jgm** 08:01
Is there a list anywhere of the particular branches and command line options that each client needs to run to join devnet 5?

**parithosh** 08:14
The branches can be found here: https://notes.ethereum.org/D5xK4XrmTb6MKGudf_hcrg?view

I don't think we have an easy list for the commands yet. But you should be able to get it from the configs here: https://github.com/parithosh/consensus-deployment-ansible/blob/master/merge-devnet-5/inventory/group_vars/eth2client_lighthouse.yml

**parithosh** 08:15
Is your el active and healthy?

**ohraemez** 08:40
the problem went away for now without me intervening. but geth looked healthy throughout
[attachment: lighthouse.txt]


### 2022-03-06

**terencechain** 00:44
Sync aggregate % has been around 66% on devnet5, which seems low?


### 2022-03-07

**pi118** 14:37
<:prysm:595688759572299806>

**parithosh** 14:40
I'll look into it, I remember it being higher :\

**parithosh** 14:41
We just hit TTD on devnet-5 😄

Multiple miners and some zombie miners (just continue post ttd) are present.

**pi118** 14:51
What is a zombie miner?

**parithosh** 15:05
A miner that just continues post TTD. So a malicious miner could configure to mine post the "official" TTD, someone could forget to update their nodes and so on.

**pi118** 16:01
Kiln out yet?

**mariusvanderwijden** 16:07
No, that was just the devnet


### 2022-03-08

**ajsutton** 01:22
<@!199561711278227457> Just circling back on this as it went unanswered (sorry) - remote validator does work fine with Teku and Bellatrix now. Early on there were some REST APIs that hadn't been defined yet so only the internal worked but that got resolved a while back.  I'd still generally recommend running the validator client internally to reduce overhead (RAM mostly).

**parithosh** 22:51
`merge-devnet-4` will be sunsetted tomorrow, please migrate any running infra or tests onto `merge-devnet-5`.


### 2022-03-09

**parithosh** 17:51
While testing JWT auth on some CLs, my file mistakenly had a newline character added at the end. That caused the CLs to error out with `Invalid hex string: OddLength`. The fix was easy, to just strip the newline. But perhaps it would make sense for clients to strip EOL since I can imagine users running into this exact issue. 

Also perhaps we can add to the spec if the JWT hex file needs a `0x` or not? I think most clients allow for both, but it would be nice to have it specified.

**g11tech** 17:52
hope you didn't have it on lodestar, it strips the eols

**parithosh** 17:52
nope 😄

**marioevz** 17:53
Similar issue was found for geth, and I think it will be commonplace if users do `echo 0x123... > jwt.f` for example, since it inserts the new line by default

**parithosh** 18:15
Yea I had the same thing happen to me 😅

**mariusvanderwijden** 18:18
I fixed it in geth though 🙂

**tersec** 21:21
pending a specification, I set Nimbus to start conservatively, because anything it accepts now has to be accepted in the future, but not vice-versa. But if there's a consensus, as it were, that this amounts a bug if it rejects the version with a newline, I'm fine having that be part of what's accepted

**parithosh** 21:52
The configs for Kiln have been released earlier today! 😄

The beaconchain genesis will only be friday at 14:00 UTC. The PoW chain has already started and we expect the PoW phase to last ~a week. 

You can find the files and bootnodes here here: https://github.com/eth-clients/merge-testnets/tree/main/kiln

We have tooling up already: https://kiln.themerge.dev/

The eth2.0-deposit-cli should already work and launchpad will be announced in the coming days. 

Client teams are still working on releases, so the doc is a bit unfinished, but you can find info on versions and how to run them here: https://notes.ethereum.org/qrDBhhydTsyKFmGaBl2COQ?view

We'd definitely appreciate community help is getting the guides up and running. In the meantime, feel free to use our public RPC to deploy your smart contracts.


### 2022-03-10

**parithosh** 18:08
It'd be great if no one else runs miners on Kiln. If you know anyone running a miner, please ask them to stop it 🙂

Its crazy hard to estimate when TTD happens on these testnets since we have no idea what hashpower will join in. It's a biiit easier to do if we control all the miners.

**timbeiko** 18:12
<@&836981603216654336> is that you perhaps? saw a bunch of mining-related PRs open this AM 🙂

**suburbandad_** 18:15
There was a batch of blocks last night that we mined with stratum but it was for just like 60 seconds.

**suburbandad_** 18:16
<@!199561711278227457> would you post that ask on twitter and I will socialize it?

**parithosh** 18:17
sure 🙂

**suburbandad_** 18:17
we have 3 cpu miners that are active, but they are suuuuper low hashrate

**mariusvanderwijden** 18:18
Oh yeah seeing a bunch of reorgs atm

**parithosh** 18:19
Yea, i'd say its a gpu miner

**suburbandad_** 18:19
not us

**suburbandad_** 18:21
that said, when we get closer to TTD besu would like to gpu mine so we can test that our stratum miner correctly stops there

**tdelabro** 21:26
I followed this guide: https://notes.ethereum.org/qrDBhhydTsyKFmGaBl2COQ on how to run a node on Kiln.
I tried with Lighthouse, Prysm and Lodestar and couldn't have a single one to run. That's because the author just copy-pasted instruction out of context. When you execute the commands one after the other as prompted by the guide, you can't get a single consensus layer to run. There are inconsistencies between the actual state of my machine when I follow the guide and the command I'm prompted to execute. That make it impossible to run a Kiln node by following this guide. Which is sad, because it is the only purpose of this guide.

**remyroy** 22:30
Some interesting guides for doing your Kiln setup:
- Geth+Lighthouse: https://github.com/remyroy/ethstaker/blob/main/merge-devnet.md
- Geth+Teku: https://agstakingco.gitbook.io/kiln-testnet-ethereum-staking-guide/

**terencechain** 23:10
I added some basic instruction for prysm and geth here: https://hackmd.io/@prysmaticlabs/B1Q2SluWq


### 2022-03-11

**kyrers** 00:25
Hey all, noob here so bare with me please. 
I'm testing the merge running geth and teku. I made the deposit without using kiln launchpad, how can I access the dashboard in the attached image? 
I uploaded my deposit json file and connected the wallet used for the deposit which I assumed would detect the deposit has been made, instead it says I have insufficient funds, which is true seeing I've already done the deposit.
[attachment: image.png]

**seamonkey82** 01:01
https://notes.ethereum.org/qrDBhhydTsyKFmGaBl2COQ?view
prysm branch is 'kiln' per <@!363800010518822915> 's instructions
nimbus branch 'kiln' exists, though I see no official instructions stating that's the one to use

**seamonkey82** 01:09
Also, there are nethermind instructions on the page with 'kiln' branch, but top still says TBA.

**seamonkey82** 02:10
Build instructions for nethermind are missing the `--recursive` flag when cloning the repo.  Build will fail without this.

**seamonkey82** 02:20
Also, when executing nethermind, it states to run from the `kiln` folder, when it should be `kiln/nethermind/src/Nethermind/Nethermind.Runner`

**seamonkey82** 04:07
teku-nethermind:
`"Method engine_exchangeTransitionConfigurationV1 is not supported"`

**parithosh** 07:13
Thanks for all the notes! I'll make the changes in a bit. 

Pinging <@758579010027782144> for the config message. It might be a cli flag issue because we aren't seeing it on the ef teku-nethermind nodes

**marekm3498** 09:55
<@!474451342094499868> Could you try this instruction: https://github.com/NethermindEth/nethermind/pull/3805

We will update instruction with <@!199561711278227457> 🙂

**gaming_in_rust** 10:25
Sorry. I did some CPU Mining yesterday (mainly for the sake of nostalgia).

**parithosh** 10:26
No worries 🙂
Seems like we're on track again

**seamonkey82** 10:33
I was previously using a modified version of the kiln config.  Instead, I used the stock config and specified all of my overrides on the cli, and that seems to have fixed it.

**tdelabro** 10:38
Hey,
I have a geth + lighthouse node in sync on kiln right now. What should I do when it's ready ? What kind of tests are required, is there some tools I can use to easier the process ?

**mariusvanderwijden** 11:00
Here's a (non-conclusive) list of test cases that would be interesting to test: https://hackmd.io/WKpg6SNzQbi1jVKNgrSgWg
There will be a launchpad for Kiln to make it easy to create a deposit and run a validator soonish

**johnydony** 11:43
Now I started to geth-prysm pair for klin. 
But prysm couldn't attach with geth.

**johnydony** 11:43
```
ime="2022-03-11 11:41:44" level=error msg="Could not check configuration values between execution and consensus client" error="got an unexpected error: Post "http://127.0.0.1:8545": dial tcp 127.0.0.1:8545: connect: connection refused" prefix=powchain
time="2022-03-11 11:41:54" level=error msg="Could not check configuration values between execution and consensus client" error="got an unexpected error: Post "http://127.0.0.1:8545": dial tcp 127.0.0.1:8545: connect: connection refused" prefix=powchain
time="2022-03-11 11:42:04" level=error msg="Could not check configuration values between execution and consensus client" error="got an unexpected error: Post "http://127.0.0.1:8545": dial tcp 127.0.0.1:8545: connect: connection refused" prefix=powchain
time="2022-03-11 11:42:14" level=error msg="Could not check configuration values between execution and consensus client" error="got an unexpected error: Post "http://127.0.0.1:8545": dial tcp 127.0.0.1:8545: connect: connection refused" prefix=powchain
time="2022-03-11 11:42:24" level=error msg="Could not check configuration values between execution and consensus client" error="got an unexpected error: Post "http://127.0.0.1:8545": dial tcp 127.0.0.1:8545: connect: connection refused" prefix=powchain```

**johnydony** 11:43
Because TTD block not reached yet?

**johnydony** 11:43
<@!360491619402776577>

**parithosh** 11:44
What did you configure `--execution-provider=` as?

**johnydony** 11:47
--execution-provider=http://127.0.0.1:8545

**parithosh** 11:47
Yea the exec port has been changed, it should be 8551 by default if you have configured a jwt secret 🙂

**johnydony** 11:47
Got it

**johnydony** 11:47
Thank you.

**johnydony** 11:48
This one is for the Engine api auth only once??

**parithosh** 11:48
What do you mean by that?

**johnydony** 11:49
I mean when engine-api running, initial phase will be with auth. 
So I think 8551 port will be used only once for the auth.

**johnydony** 12:09
AH. 
I don't configured jwt secret. 
how can I set it up?
Would you please let me know this?

**suburbandad_** 12:40
halfway to TTD.

**mariusvanderwijden** 12:43
Let's not hit TTD on the weekend please

**philngo** 12:45
Lodestar instructions for setting up Kiln with Geth/Nethermind with our setup script released: https://hackmd.io/@philknows/By5qahdZc

**g11tech** 12:48
with just one command (and docker and git) test the entire setup (EL + CL  + Validator). no figuring out the configs/images/arguments. all taken care of! 🚀 🔥

**g11tech** 12:51
works like a charm with nethermind / geth (cc <@!758579010027782144> <@!360491619402776577> ) ethereumjs (experimental) integration coming soon (cc <@!263093996044156938> <@!425269142615097345> ) 🚀 🔥

**tersec** 13:07
wasn't this supposed to take 2x or 3x as long to reach TTD?

**mariusvanderwijden** 13:10
Yeah, people from the community started running gpu miners

**matkt0** 13:23
is the kiln faucet working ? I tried and I received nothing

**mariusvanderwijden** 13:25
Some miner keeps mining empty blocks

**matkt0** 13:35
I see transactions in the explorer but still nothing after more than 30 minutes. I will wait we will see

**mariusvanderwijden** 13:35
I can send you some if you need

**nishant0** 13:45
hey <@!360491619402776577> , this is unrelated to kiln but is geth able to run a clique based merge network ?  I am trying to run a short local testnet with prysm and geth, but have been unable to do it succesfully. Specifying the terminal difficulty of 2 doesnt seem to work and just stalls the chain

**mariusvanderwijden** 13:46
yes it is

**mariusvanderwijden** 13:46
Did you create the genesis block correctly?

**nishant0** 13:47
this is the config that I used 
```json
  "config": {
    "chainId": 1337,
    "homesteadBlock": 0,
    "eip150Block": 0,
    "eip155Block": 0,
    "eip158Block": 0,
    "byzantiumBlock": 0,
    "constantinopleBlock": 0,
    "petersburgBlock": 0,
    "istanbulBlock": 0,
    "berlinBlock": 0,
    "londonBlock": 0,
    "mergeForkBlock": 300,
    "terminalTotalDifficulty": 2,
    "clique": {
      "period": 2,
      "epoch": 30000
    }
  },
```
to create the genesis data for geth

**mariusvanderwijden** 13:48
Did you correctly create the extradata? The authorized signers for clique are specified there

**nishant0** 13:50
Yeap the extradata is all correct, I was running clique succesfully before, but the moment I added in these 2 fields 
```json
    "mergeForkBlock": 300,
    "terminalTotalDifficulty": 2,
```
It stops working, interestingly if I bump up the terminal total difficulty to 1000 the chain works again but it never can  hit the 'merge' then

**mariusvanderwijden** 13:51
Can you try to bumb the ttd to 10?

**nishant0** 13:51
[attachment: geth_config.json]

**nishant0** 13:52
The config incase you are interested ^

**nishant0** 13:52
Still doesnt work 😦 , i tried 10, 100 and both of them stalled

**mariusvanderwijden** 13:52
Weird

**nishant0** 13:55
Yeah, I kind of got it working in a very hacky way where I use this flag with geth
>         "--override.terminaltotaldifficulty=2",

But I want to avoid doing this as I encounter other issues: 

A config mismatch from prysm:
```
time="2022-03-11 13:41:01" level=error msg="Could not check configuration values between execution and consensus client" error="invalid ttd: EL 1000 CL 0x2: client error while processing request" prefix=powchain
```

**mariusvanderwijden** 13:56
I just fixed an issue related to this on merge-kiln-v2

**nishant0** 13:56
ah k, which commit was that ?

**mariusvanderwijden** 13:56
ttd override was broken

**nishant0** 13:56
in that case, let me try that branch then

**mariusvanderwijden** 14:00
Nvm I broke something there

**nishant0** 14:01
ah k, np then. I can come back to this later

**mariusvanderwijden** 14:02
Now 😉

**nishant0** 14:06
cool 🙂 , trying again now

**Deleted User** 14:09
Does anyone know about wave v3 project?

**parithosh** 14:17
<@!476250636548308992> how can i check the ttd in prysm?

**nishant0** 14:17
ok so the fix here actually brought it back to its old state lol. The sealer only seals the 1st block and then does nothing, so we are back to where we started with ttd=2 in the genesis config

**nishant0** 14:17
you should be able to fetch it from the api

**nishant0** 14:18
give me a sec, let me look it up

**nishant0** 14:20
<@!199561711278227457> 
```
curl -X GET "/prysm/url/eth/v1/config/spec" -H  "accept: application/json" | jq .
```

**nishant0** 14:20
this should return the whole config and the ttd should be in there

**parithosh** 14:22
perfect, prysm also updated the ttd

**mariusvanderwijden** 14:23
Yes, because the fix fixed the ttd override

**nishant0** 14:24
terence mentioned he has it working without the `mergeForkBlock` field in the genesis config, so I will try removing that and running it again

**johnydony** 14:31
Looks like my `prysm-geth` pair attached kiln in success??
```
time="2022-03-11 14:30:48" level=info msg="Synced new block" block=0x0ca79fe4... epoch=4 finalizedEpoch=2 finalizedRoot=0xe07194ee... parentRoot=0xc6662786... prefix=blockchain slot=129 slotInEpoch=1 version=phase0
time="2022-03-11 14:30:48" level=info msg="Finished applying state transition" attestations=25 prefix=blockchain slot=129
time="2022-03-11 14:31:02" level=info msg="Peer summary" activePeers=45 inbound=0 outbound=45 prefix=p2p
time="2022-03-11 14:31:12" level=info msg="Synced new block" block=0x1e385c21... epoch=4 finalizedEpoch=2 finalizedRoot=0xe07194ee... parentRoot=0x0ca79fe4... prefix=blockchain slot=131 slotInEpoch=3 version=phase0
time="2022-03-11 14:31:12" level=info msg="Finished applying state transition" attestations=50 prefix=blockchain slot=131```

**mariusvanderwijden** 14:33
That looks good yes

**jgm** 14:34
FYI `ethdo` 1.18.1 has been released, which has support for displaying the execution payload in its `block info` command (with the `--verbose` flag, for most of it).  For example (running on a local devnet):

```
$ ethdo block info --verbose
Slot: 88
Epoch: 2
Timestamp: 2022-03-11 14:17:40 +0000 GMT
Block root: 0xe949fc7fac7a46bfd89b2900c49465be4a18bb2179b6e62bbc4424b252bbc5c6
...
Execution payload:
  Execution block number: 165
  Base fee per gas: 7 Wei
  Block hash: 0xb4ea3d957370868bd8424f348425101a7fdc34b871ee6c23bedb7dd00989f5d4
  Parent hash: 0xab2ab9d7722fd1c52e40aeef474586da52862f1673981262d515eb4b7bc84e6d
  Fee recipient: 0x0000000000000000000000000000000000000001
  Gas limit: 4926987
  Gas used: 0
  Timestamp: 2022-03-11 14:17:40 +0000 GMT (1647008260)
  Prev RANDAO: 0x9c30addd677ca8f8f0e5cb7efb5038592f60445b7c72203f9274d0f3842bdad1
  Receipts root: 0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421
  State root: 0x3ebf9fd6ceb3706550407fd60141a3056705795a17fef8b6be65babbe6f5f341
```

May be useful for debugging, or just general info if people are interested (you can also dump the entire block with either `--json` or `--ssz` if desired).

**johnydony** 14:37
This one looks good. 
Where can I find it?

**johnydony** 14:38
https://github.com/wealdtech/ethdo

**johnydony** 14:38
This one?

**jgm** 14:38
Yes

**nishant0** 14:49
On this, it turns terence was running a miner too which is why ttd was hit for him. I will try to continue debugging this later on why the chain gets stalled on my end

**mariusvanderwijden** 15:04
https://twitter.com/vdWijden/status/1502298485302910980

**mandrigin** 15:22
hmm, my validator is still "pending"
https://beaconchain.kiln.themerge.dev/validator/0xa6312c153083ed276c8a0001ea145a61299c6ab1291479943482dc735d0b9aff2f79627e446e9410df13045e261c012a#deposits

**mandrigin** 15:22
or is there so many pending validators and the explorer just doesn't show it?

**parithosh** 15:36
there are like a 1000 pending validators

**parithosh** 15:36
the queue will take a while 😛

**parithosh** 15:37
https://beaconchain.kiln.themerge.dev/validators/eth1deposits
1335 deposits were made in the last 2 days

**mandrigin** 15:43
ahh, I just have seen that
[attachment: unknown.png]

**mandrigin** 15:43
looks like this part is just broken

**parithosh** 15:46
yea sorry :\
Its still a fork of the beaconchain and we attempt to just maintain the bare necessary changes. But there is now a PR to merge it into the beaconchain main repo, so it should be muuuuch better soon-ish.

**mandrigin** 15:57
ah, okay, gotcha

**parithosh** 16:45
I think we just hit the old TTD. So if you feel like your chain is stalled, everyone is offline or something looks funky, you need to update it to the new TTD 🙂

**marioevz** 16:46
That was fast 😮  there must be many gpu miners online

**parithosh** 16:46
Yea someone took it up as a challenge :p

**parithosh** 16:47
even sent like 20k testnet eth to the miner to see if they stop 😦

**pk910** 16:51
hmm, transaction explorer is stalled 😐

**parithosh** 16:51
<@!131476523050860545> could you look into it?

**parithosh** 16:52
underlying network seems to be fine according to my nodes atleast

**skylenet** 16:52
checking

**skylenet** 17:05
back online

**tersec** 17:58
what's the general timeline for shutting off `kintsugi`?

**tersec** 17:59
it's not very sporting without the kind of mining difficulty one sees on eth mainnet

**parithosh** 18:02
I don't think we've made a decision on that yet. I'd say a week or two after Kiln has gone through the merge? Unless we want to have it around for any scenario testing...

**djrtwo** 18:42
I see little value in keeping it running. Code has diverged quite a bit since then

**tersec** 18:45
I'd prefer to shut it down sooner than later. Realistically I'm not going to invest a lot of effort into troubleshooting/fixing potentially kintsugi-specific things, personally

**tersec** 18:47
if we want scenario testing, it might make sense to have a second network based on all the same protocols (kiln meta-spec v2.1)

**parithosh** 19:25
Yea that sounds fair to me too. We can spin up a newer devnet for whatever we want to test out.

**seamonkey82** 19:45
Why would I see sync committee errors when my validator isn't active yet?
```
Mar 11 19:43:40.001 CRIT Failed to spawn sync contribution tasks, error: Error fetching duties for slot 1693, service: sync_committee
Mar 11 19:43:40.001 WARN Missing duties for subscription         slot: 1693, service: sync_committee
Mar 11 19:43:42.001 INFO Connected to beacon node(s)             synced: 1, available: 1, total: 1, service: notifier
Mar 11 19:43:42.001 INFO Awaiting activation                     slot: 1693, epoch: 52, validators: 1, service: notifier
```

**parithosh** 20:36
That looks like lighthouse?

**seamonkey82** 20:56
yes

**kyrers** 22:09
```INFO [03-11|22:08:10.271] Legacy sync reached merge threshold      number=25871 hash=71b5cc..98411e td=1,000,280,299,023 ttd=1,000,000,000,000
INFO [03-11|22:08:14.021] Legacy sync reached merge threshold      number=25871 hash=71b5cc..98411e td=1,000,280,299,023 ttd=1,000,000,000,000
WARN [03-11|22:08:14.021] Local chain is post-merge, waiting for beacon client sync switch-over... 
INFO [03-11|22:08:16.183] Legacy sync reached merge threshold      number=25871 hash=71b5cc..98411e td=1,000,280,299,023 ttd=1,000,000,000,000
INFO [03-11|22:08:17.307] Legacy sync reached merge threshold      number=25871 hash=71b5cc..98411e td=1,000,280,299,023 ttd=1,000,000,000,000```
Is this what I'm supposed to see on geth right now?

**seamonkey82** 22:18
There was a change in TTD for kiln.  See https://hackmd.io/DhdBFJLKR822lRjrrQw0lA?view for instructions.

**kyrers** 22:19
Yeah I got home from work and just now saw it on twitter. On it, thanks!

**parithosh** 22:24
Perhaps someone from <@&595683849225240704> can help?

**paulhauner** 22:40
This has been fixed in `unstable`

**paulhauner** 22:41
Reference: https://discord.com/channels/605577013327167508/605577013331361793/951952302779019326

**kyrers** 22:41
Hmm, after overriding TTD teku is fine but I can't seem to process blocks on geth. Any ideas?

```INFO [03-11|22:40:08.777] Looking for peers                        peercount=0 tried=72  static=0
INFO [03-11|22:40:18.812] Looking for peers                        peercount=0 tried=86  static=0
INFO [03-11|22:40:28.818] Looking for peers                        peercount=0 tried=58  static=0
ERROR[03-11|22:40:37.735] Snapshot extension registration failed   peer=86f42d03 err="peer connected on snap without compatible eth support"
INFO [03-11|22:40:39.486] Looking for peers                        peercount=0 tried=151 static=0```

**mariusvanderwijden** 22:51
Yeah there might be an issue with geth having reached the ttd once and then pushing the ttd after (via the override) Have you tried with the new genesis config instead?

**seamonkey82** 22:51
I'm on the unstable branch.  The only update since the one I was using is the TTD fix.

**kyrers** 22:54
Yeah but it wasn't working. I just deleted the go-ethereum folder and cloned it again an everything is working now

**parithosh** 22:55
Was it just a logging but or a critical one that should be updated on all nodes?

**seamonkey82** 22:58
I did only see it once, and it hasn't persisted.  It might have happened prior to providing the TTD override, if that could have been a factor.

**gaming_in_rust** 23:00
Roughly how long will kiln run in a best case scenario until upgrading the regular testnets can be considered?

**paulhauner** 23:22
It’s nothing serious, it’s just a logging issue. The service will be fine once validators are active.

**paulhauner** 23:22
Oh ok, thanks for the info. We’ll follow it up.


### 2022-03-12

**seamonkey82** 00:07
<@!524738020033691659> Why is it that when I pass `--rpc-http-enabled --rpc-http-port=8571` besu attempts to open up a second JSON-RPC on port 8550?

**suburbandad_** 00:18
8550 is the execution engine json-rpc endpoint.  execution clients will by default have 
8545-> json rpc 
8546 -> web sockets
8550 -> execution engine json-rpc (jwt auth'd)
8551 -> execution engine web sockets (jwt auth'd)

**suburbandad_** 00:19
for besu, you need to use `--engine-rpc-http-port` and `--engine-rpc-ws-port`

the docs PR hasn't merged yet, but the details are here:
https://github.com/hyperledger/besu-docs/pull/967/files

**seamonkey82** 00:19
Perfect.  Thanks!

**seamonkey82** 01:41
When `--execution-provider` is passed in prysm-besu, it errors with 
```
[2022-03-11 20:35:20] ERROR powchain: Could not check configuration values between execution and consensus client error=hex number with leading zero digits
could not decode received terminal total difficulty
github.com/prysmaticlabs/prysm/beacon-chain/powchain/engine-api-client/v1.(*Client).ExchangeTransitionConfiguration
        beacon-chain/powchain/engine-api-client/v1/client.go:181
github.com/prysmaticlabs/prysm/beacon-chain/powchain.(*Service).checkTransitionConfiguration
        beacon-chain/powchain/check_transition_config.go:57
runtime.goexit
        GOROOT/src/runtime/asm_amd64.s:1581
```

**seamonkey82** 02:48
nimbus kiln branch still reports `SPEC_VERSION=1.1.9`.  This shouldn't be compatible, should it?

**tersec** 03:20
it's not, at least not with the JWT part. `kiln-dev-auth`

**tersec** 03:20
will update the hackmd

**tersec** 03:21
the docker image listed should be fine -- it's what the EF nodes are running. Also, the CL specs haven't changed in an incompatible way between 1.1.9 and 1.1.10

**yokem55** 04:53
It doesn't look like there has been a block for over half an hour....

**seamonkey82** 08:07
Another suggested addition to the hackmd doc...
In the ethereumjs after "Start the client" include `cd packages/client`, as the subsequent npm command must be executed from this directory.

**seamonkey82** 08:14
Because of this, `../genesis/genesis.json` should actually be `../../../genesis.json`

**mariusvanderwijden** 08:17
Ah sorry, I did that manually without actually trying the command. Thanks for noticing, will fix

**seamonkey82** 08:27
Might want to also include the `--jwt-secret`, since `--rpcEngine` is included, and it is explicitly defined in the startup commands for the other clients.

**seamonkey82** 09:56
So far, I've been unsuccessful at getting lighthouse to connect to ethereumjs's RPC engine port.
```
Mar 12 09:51:31.027 ERRO Failed to update eth1 cache             error: Failed to update Eth1 service: "All fallback errored: http://localhost:8583/ => EndpointError(FarBehind)", retry_millis: 60000, service: eth1_rpc

Mar 12 09:51:31.363 WARN Execution engine offline                id: http://localhost:8584/, error: ServerMessage { code: -32601, message: "Method not found" }, service: exec
Mar 12 09:51:31.363 CRIT No synced execution engines             service: exec
Mar 12 09:51:31.363 ERRO Unable to get transition config         execution_endpoint: 0, error: Offline { id: "http://localhost:8584/" }, service: exec
```
but
```
[03-12|04:17:17] INFO Started JSON RPC Server address=http://localhost:8583 namespaces=eth,web3,net,admin
[03-12|04:17:17] INFO Started JSON RPC Server address=ws://localhost:8585 namespaces=eth,web3,net,admin
[03-12|04:17:17] INFO Started JSON RPC server address=http://localhost:8584 namespaces=engine rpcEngineAuth=true
[03-12|04:17:17] INFO Started JSON RPC Server address=ws://localhost:8586 namespaces=engine rpcEngineAuth=true
```

**jgm** 10:03
Do we have an approximate date for when we want to reach TTD on kiln?

**mariusvanderwijden** 10:48
Wednesday during CET working hours I think#

**nishant0** 12:04
<@!360491619402776577> So ended up figuring what was wrong, in the event ttd is reached earlier the main worker which is in charge of committing new blocks does nothing and skips sealing it. 
https://github.com/MariusVanDerWijden/go-ethereum/blob/master/miner/worker.go#L1142

I have configured the ttd to time exactly with when the consensus layer forks so that  ttd is reached at the  exact same time the consensus layer forks into bellatrix and that works for us now.

**cristofue** 13:49
Hello. I'm setting up kiln, to test it with Flashbot's mev-boost. How can I get the ether to test a validator?

**cristofue** 13:50
I tried the faucet one, but still not getting anything. And now I have to wait one hour to try again 🙄 🙂

**yokem55** 14:23
At the current hash rate and ttd, it will be quite a bit longer. Are we expecting gpu miners to come back before wednesday?

**cristofue** 14:30
oh yes, I have 32ETH now! 😎

**tokey1475** 17:33
https://discord.com/channels/694822223575384095/916065900623441950/952115075961995306

**tokey1475** 17:33
yes

**seamonkey82** 19:36
teku-ethereumjs - teku fails to connect to the `rpcEnginePort`
```
Caused by: java.lang.IllegalArgumentException: Invalid remote response: Failed to connect to localhost/127.0.0.1:8588
at com.google.common.base.Preconditions.checkArgument(Preconditions.java:220) ~[guava-31.1-jre.jar:?]
at tech.pegasys.teku.ethereum.executionlayer.ExecutionEngineChannelImpl.unwrapResponseOrThrow(ExecutionEngineChannelImpl.java:100) ~[teku-ethereum-executionlayer-develop.jar:22.3.0+56-g216f8d9]
at java.util.concurrent.CompletableFuture$UniApply.tryFire(CompletableFuture.java:642) ~[?:?]
```

**metanull** 19:53
Instructions for getting up and running on Kiln using Prysm and Geth, starting with a base Ubuntu Server install on an Intel NUC. https://github.com/metanull-operator/eth2-ubuntu/blob/master/kiln.md

**dv8s** 19:54
any reason the prysm graffiti largely dropped off about 13 hours ago?

**dv8s** 19:55
seems like there were none between ~13 hours ago and 13 minutes ago. Lot more prior to 13 hours ago

**parithosh** 19:57
Terence found an issue with prysm proposals, I'm deploying the new image + testing now. I'll update the docs in a bit, but it seems like prysm is proposing again

**dv8s** 19:57
kool strong work

**parithosh** 20:14
If you're running a prysm node, please update to include a bugfix regarding proposals. 
For docker users, switch to this image: `gcr.io/prysmaticlabs/prysm/beacon-chain:kiln-ee1ee6`

**seamonkey82** 20:27
When `--execution-provider` is passed in prysm-besu, it errors with 
```
[2022-03-11 20:35:20] ERROR powchain: Could not check configuration values between execution and consensus client error=hex number with leading zero digits
could not decode received terminal total difficulty
github.com/prysmaticlabs/prysm/beacon-chain/powchain/engine-api-client/v1.(*Client).ExchangeTransitionConfiguration
        beacon-chain/powchain/engine-api-client/v1/client.go:181
github.com/prysmaticlabs/prysm/beacon-chain/powchain.(*Service).checkTransitionConfiguration
        beacon-chain/powchain/check_transition_config.go:57
runtime.goexit
        GOROOT/src/runtime/asm_amd64.s:1581
```

**parithosh** 20:32
umm perhaps <@!524738020033691659> can help with that one?

**parithosh** 20:32
I think besu should be pushing out updates and a new image soon-ish


### 2022-03-13

**suburbandad_** 00:17
will check it out - at a guess I would presume something is getting returned in decimal rather than hex

**seamonkey82** 04:26
Anyone testing Erigon on Kiln?

**ryg9705** 07:17
Kiln Transaction explorer is stuck? Last block was 20 minutes ago.

**_tachyonic** 07:45
https://beaconchain.kiln.themerge.dev/blocks Looks like blocks are still being produced.

**parithosh** 08:14
Yea mining hashrate is weirdly fluctuating. I've started another miner to help speed up blocks now.

**redpill_tw** 11:51
trying to get a test stack up on lighthouse / geth but geth sitting without any peers.. 'peercount=0 tried 6' etc. Any help pleasae?

**redpill_tw** 11:56
...answered my own question I think.. Needed to open port 30303 on Linode firewall

**kyrers** 15:47
Q: Can my validator be activated if offline? I realize after activation I can't shut it down.
I'm asking because I'm using my personal laptop for the test and need to switch OS to do some other work 😦
After tomorrow, I'll leave it running until after the merge.

**seamonkey82** 16:39
Once your deposit has been made, your validator enters the activation queue and will be activated regardless of whether or not you have it online.

**kyrers** 16:43
So it's fine if I just get it running tomorrow, even though I already made the deposit?

**seamonkey82** 16:55
Yes.  Your validator will just incur inactivity penalties while it is offline.

**kyrers** 17:19
That's what I figured. Thanks

**tersec** 19:43
would it be possible to get https://github.com/status-im/nimbus-eth2/blob/unstable/docs/running_nimbus_on_kiln.md into the "How to run a node on Kiln" hackmd?

**seamonkey82** 20:37
Am I missing something, or does lodestar not have a flag for suggested fee recipient?  I don't see anything of the sort listed in `--help` for the beacon or validator.

**seamonkey82** 22:23
Same with nimbus


### 2022-03-14

**tersec** 09:05
implemented `--suggested-fee-recipient` along the lines of Lighthouse and Prysm

**johnydony** 09:18
Hello guys. 
```
INFO [03-13|06:12:15.873] Legacy sync reached merge threshold      number=25871 hash=71b5cc..98411e td=1,000,280,299,023 ttd=1,000,000,000,000
INFO [03-13|06:12:15.985] Legacy sync reached merge threshold      number=25871 hash=71b5cc..98411e td=1,000,280,299,023 ttd=1,000,000,000,000
INFO [03-13|06:12:16.185] Legacy sync reached merge threshold      number=25871 hash=71b5cc..98411e td=1,000,280,299,023 ttd=1,000,000,000,000
```
Geth is stuck block height 25871( it's prysm-geth).

**johnydony** 09:18
`kiln` EL-CL clients need update?

**parithosh** 09:20
You seem to still be using the old TTD, you need to look at these docs and update your TTD: https://hackmd.io/DhdBFJLKR822lRjrrQw0lA?both

**johnydony** 09:21
Old block data has to be removed? EL &. CL both of them?

**parithosh** 09:22
Uhhh I think it should work without removing the data. But I'm not sure since your node is already in an unhealthy state. Maybe a clean setup would be the easiest.

**pk910** 09:23
what's the current TD? and when is the merge expected to happen in kiln?

**parithosh** 09:24
Current TD is ~53% of TTD. We are trying to plan the merge for wednesday.

**johnydony** 09:40
<@!199561711278227457> Even if TTD reached, Geth has to be working isn't it?

**parithosh** 09:48
Yes, Geth and the other ELs will still need to be online after the merge. They would help produce blocks + continue to store state + expose the JSON RPC interface and so on. Its just that the mining aspect will cease to work.

**johnydony** 09:53
Thank you for the kind explain 🙏

**parithosh** 12:13
Here's a backup faucet in case anyone is having issues with the main faucet: https://faucet.kiln.ethdevops.io/
We'd prefer not to advertise it widely, hopefully the bots won't find it easily?

**jgm** 12:14
Anyone know which branch should be used for lighthouse now?  https://notes.ethereum.org/qrDBhhydTsyKFmGaBl2COQ?view mentions both `unstable` and `kiln`

**parithosh** 12:17
Everything should be now merged into `unstable`, i'll remove the references to `kiln`

**tersec** 13:23
updated this more properly to CL specs 1.1.10 (no real change, but it reports the current version, reflecting that it passes 1.1.10 test vectors)

**tdelabro** 15:57
Hey I followed this tutorial: https://github.com/remyroy/ethstaker/blob/main/merge-devnet.md
I did the last part, about becoming a validator, and what I get is this:
```
Mar 14 15:57:04.001 CRIT Failed to spawn sync contribution tasks, error: Error fetching duties for slot 22160, service: sync_committee
Mar 14 15:57:04.001 WARN Missing duties for subscription         slot: 22160, service: sync_committee
Mar 14 15:57:06.000 INFO Connected to beacon node(s)             synced: 1, available: 1, total: 1, service: notifier
Mar 14 15:57:06.000 INFO Awaiting activation                     slot: 22160, epoch: 692, validators: 1, service: notifier
```
Is there something I should do, or should I just wait a bit ?

**seamonkey82** 19:43
Those CRIT and WARN messages will go away once your validator is active.  It's a bug.


### 2022-03-15

**jonaburg** 06:51
hiya guys, followed this documentation for geth + teku merge testnet for kiln https://notes.ethereum.org/@launchpad/kiln
teku, my consensus layer is having issues coming up despite being appropraitely set.
```
2022-03-15 06:50:25.748 ERROR - an error occurred while querying remote transition configuration
java.util.concurrent.CompletionException: java.lang.IllegalArgumentException: Invalid remote response: Invalid response received: 403; signature is invalid.........
``` 
does anyone know what this could be about?

**jonaburg** 06:51
also interesting that we had the same datadir in kintsugi but no longer in kiln?

**jonaburg** 06:55
sorry, the earliest error i can gather from says:

2022-03-15 06:55:25.256 ERROR - Execution Client is offline

however, the execution client is running on the same machine

**jonaburg** 06:58
ah looks like they have teh same jwtsecret now and are communicating

**jonaburg** 06:58
sorry bout that

**jonaburg** 06:59
but now my geth execution layer spits out: ERROR[03-15|06:58:45.125] Snapshot extension registration failed   peer=9a2e6f86 err="peer connected on snap without compatible eth support"

**ajsutton** 06:59
Yep 403 is unauthenticated which indicates a JWT auth token issue.  Glad you got it working.

**ajsutton** 06:59
You can ignore this - it just means geth connected to a peer that didn't support snap sync.

**ajsutton** 07:00
Or rather claimed to support snap sync but didn't do so in a way that made geth happy. Either way, it happens a bunch and geth probably shouldn't be so noisy about it. 🙂

**jonaburg** 07:00
ah great! thanks! 🙂

**king___arthur** 08:52
are there any working ropsten faucet?

**nico_sz** 10:47
Hi! Thanks for your great doc. I've tried to run Prysm + Geth, on VirtualBox/Ubuntu server, but my deposits are stuck. I am restarting the process from the beginning with new keys, but something still remains unclear for me in your doc ;
``` Note: At this point in the process, any widgets showing details from the validator will show "N/A", because the validator still has no keys configured. As soon as keys are configured for the validator, the validator details should begin to show up.```
 Do I have something to do to configure the keys ?

**diegolosada** 10:55
Hi all!
    
Our Kiln PnP image for Raspberry Pi is live. If you have a Raspberry Pi and want to join the Kiln Testnet, please give it a try.
    
It installs all necessary software, from EL+CL clients to the deposit tool and network configuration. All you have to do is start 2 Systemd services (EL+CL), for instance (Geth+Lighthouse):
    
`sudo systemctl start geth-lh
sudo systemctl start lh-geth-beacon`
    
There is a step-by-step guide for enabling a validator as well.
    
Additionally, if you don't have a Raspberry Pi but own an AWS account we published an AWS ARM64 AMI to run a Kiln node in the cloud.
    
More info here:
    
https://ethereum-on-arm-documentation.readthedocs.io/en/latest/kiln/kiln-testnet.html
    
Join us!

**johnydony** 11:47
Hello EF team. 
I'm using teku & geth pair. 
geth works well. 
But Teku got an error

```
ERROR - Execution Client is offline org.web3j.protocol.exceptions.ClientConnectionException: Invalid response received: 403; invalid host specified (See log file for full stack trace)
```

**johnydony** 11:47
Build commit is a564429fe4e4098ebfad892234a45faba71d7184 on the master branch

**johnydony** 11:47
this issue becase of jwtToken?

**johnydony** 11:51
Fix by myself : add `--authrpc.vhosts=*` to EL client

**0xfornax** 13:31
Hey guys, nodes were running ok until this morning when I started getting errors "Failed to update eth1 cache" on lighthouse due to "inconsistentTimestamps". eth1 is running on geth on the same machine, and pretty healthy.

**metanull** 14:13
No. As long as you have configured the keys for your Prysm client, the validators will start to show up in the dashboards on their own. It will take an epoch or two to show up after your validators have become active. There are no further steps to take. A few of the widgets on the dashboard may still need to be updated for merge-related changes.

**terencechain** 20:04
We have fixed a few bugs on Prysm. Thanks <@!892053833121923094> <@!360491619402776577> 
The latest beacon node image is: gcr.io/prysmaticlabs/prysm/beacon-chain:kiln-3ea8b7
With that image, everything looks solid from our end

Working on a post mortem, will share that soon


### 2022-03-16

**evanvanness** 00:23
i'm getting lots of 503s on the beaconchain explorer.  am i the only one?

**samcm** 00:29
Not just you, it's offline at the moment

**seamonkey82** 00:46
Restart your lighthouse beacon with `--eth1-purge-cache`

**0xfornax** 01:04
Awesome, it worked! Thanks

**seamonkey82** 01:27
Anyone running besu?  None of my instances are syncing now.

**ryg9705** 07:47
<@!474451342094499868> I did a fresh sync with new data dir and it stops at 5500 (hash: 0x3367b402ece0f97395af9f78310c2b658c2acb2f2ad8ca2ff4fd378f8f09259d) Reports that chain download is complete but doesn't seem to import new blocks from there

**ryg9705** 07:49
I don't know if I'm just missing a config flag. These are mine: https://pastebin.com/qqcztkn0

**robocopsgonemad** 19:02
I'm running Besu/Teku, am in sync right now

**mariusvanderwijden** 19:08
What was the issue?

**robocopsgonemad** 19:28
did you build besu yourself or are you running a docker? if so which hash is the build from. I cannot reproduce using the startup settings from your pastebin

**robocopsgonemad** 19:44
ah, you meant 55000, not 5500 as confitmed by your hash. Yes, besu stopped there since we hit TTD at 55182(?). It will not import more blocks from peers after that, it waits for the CL to direct it

**seamonkey82** 20:36
I'm on 45aa25ea6f1eb8a885f46870d55cd5585687635f.   None of the CL clients trigger syncing past 55126.

**seamonkey82** 20:48
I love this error. 😂 
```
Cannot merge previous historical run because headers of 0x2b64ffbec3ef505b94 and 0xd80f3807ffa52b698f do not equal. Ignoring previous run. Did someone lie to us?
```

**seamonkey82** 20:50
I tried clearing the besu database folder, and now I'm seeing lots of that along with BackwardSyncStep errors.

**redpill_tw** 22:31
ERRO Validator is missing fee recipient... why??

**redpill_tw** 22:33
also my validator which was validating a few days ago is now pending. how can that be?

**potuz** 22:46
The second one is interesting, what's the client?

**redpill_tw** 22:50
lighthouse


### 2022-03-17

**seamonkey82** 01:52
I completely wiped my kiln-lighthouse-besu configuration and started from scratch, and it's now syncing correctly.  Guess I'll do the same with all of the other clients.  Still don't really understand why they all started throwing `WARN  | EngineExchangeTransitionConfiguration | not called in 120 seconds, consensus client may not be connected` and refusing to communicate, but at least I know it's possible to get it working now.

**seamonkey82** 02:01
...nope.  As soon as I restart besu and lighthouse, lighthouse stops updating besu.  Was synced to 64431, and now besu just sits at `Chain download complete`.

**parithosh** 07:30
I had the same thing happen on my nodes as well. Besu team is aware of a sync issue and I think they already have a PR and eventual release for it.

**diegolosada** 08:35
Use 8550 port instead of 8551 for --execution-endpoints.

**seamonkey82** 10:28
8550 is occupied by nethermind.  All of my besu instances are already using custom ports.

**diegolosada** 11:45
Currently, this is what I think is happening:

`--engine-rpc-http-port` is the port that should be listening on 8551 but it is on 8550.
`--engine-rpc-ws-port` this is the one listening on 8551 (and doesn't accept HTTP requests).

So you should point your CL client to `--engine-rpc-http-port` (except from Nimbus that works on `--engine-rpc-ws-port`)

Anyway, there is a problem with the sync process, it gets stuck at ~55.000.

**robocopsgonemad** 13:31
That API is used as a heartbeat between CL and EL. It is called at startup, and then monitored for regular calls.

**jgm** 18:36
In case anyone needs it, `chaind` 0.6.0 is compatible with bellatrix so can run against kiln instances.

**ohraemez** 21:51
nice, finally proposed my first block with erigon. (edit: turns out #68806 was actually my first erigon block😇 )

**ohraemez** 21:51
`INFO[03-17|21:03:00.056] Received GetPayload                      payloadId=4
INFO[03-17|21:03:00.056] [GetPayload] acquiring lock
INFO[03-17|21:03:00.056] [GetPayload] lock acquired
INFO[03-17|21:03:00.107] Received NewPayload                      height=69692 hash=0x201d7d4705a4923a56c1f78a5da1dd19f18b3594494cef85eab48451eaadd502
INFO[03-17|21:03:00.107] [NewPayload] acquiring lock
INFO[03-17|21:03:00.107] [NewPayload] lock acquired
INFO[03-17|21:03:00.107] [NewPayload] sending block               height=69692 hash=0x201d7d4705a4923a56c1f78a5da1dd19f18b3594494cef85eab48451eaadd502
INFO[03-17|21:03:00.107] [1/16 Headers] Handling new payload      height=69692 hash=0x201d7d4705a4923a56c1f78a5da1dd19f18b3594494cef85eab48451eaadd502`


### 2022-03-18

**seamonkey82** 00:52
Interesting... With the latest besu commit, lodestar, teku, and prysm all survived a restart, while lighthouse got stuck at `Chain download complete` again and had to be resynced from scratch.  I also ended up wiping and resyncing nimbus, but I think it's experiencing other issues, as a fresh sync results in many of the `Did someone lie to us?` and `BackwardSync` errors.

**seamonkey82** 01:24
Yeah... nimbus still gets stuck at `finalized_slot=29056` and goes into a loop.

**pawandhananjay** 07:23
Hey! Do you have the logs for lighthouse? They shouldn't happen ideally

**diegolosada** 13:49
Hi <@!687974325072035882>. Would it be possible to add a --jwt-secret-file flag to Erigon? We want to add Erigon as a Systemd service and this should make things much easier.

**funnygiulio** 14:16
we have `jwt-secret`

**funnygiulio** 14:16
it specify the path to the secret

**diegolosada** 14:24
Thanks. I saw this in rpcdaemon but not on the erigon binary. Do we need to run rpcdaemon as well?

**funnygiulio** 15:05
oh sorry, we had a UX refactoring for the CLI lately, i need to expose that flag from erigon

**funnygiulio** 15:05
you can run it through the rpcdaemon in the meanwhile but you need to omit `--http` and `--http.api` flags

**diegolosada** 15:11
Ok, thanks!!!

**diegolosada** 15:12
As a suggestion, it would be great if we could point to the file (not just the path) so we can use the same file for all clients.

**funnygiulio** 16:03
The argument is a file

**funnygiulio** 16:04
The path to a file

**diegolosada** 16:09
Ah, ok, perfect.

**funnygiulio** 17:13
we are working on making the option avaible natively from erigon right now 🙂

**seamonkey82** 17:52
For posterity, here is lighthouse syncing fine on a fresh sync...
[attachment: Screenshot_from_2022-03-18_13-44-42_kiln-lighthouse-besu_synced.png]

**seamonkey82** 17:54
...and here it is after restarting both clients
[attachment: Screenshot_from_2022-03-18_13-53-12_kiln-lighthouse-besu_unsynced.png]

**seamonkey82** 17:56
Here's the lighthouse log.
[attachment: lighthousebesu.txt]

**seamonkey82** 18:15
I just pulled the latest commit for besu, and now it won't even start.
```
org.rocksdb.RocksDBException: Column families not opened:
```

**seamonkey82** 18:31
Had to wipe the besu db.


### 2022-03-19

**seamonkey82** 00:46
Typo in this besu output.
```
BackwardSyncContext | The previous backward sync finished without **and** exception
```

**seamonkey82** 07:05
Was just able to restart lighthouse-besu without clearing the db.

**parithosh** 08:20
https://github.com/hyperledger/besu/pull/3607

Did you test it with this pr fix?

**seamonkey82** 08:21
No, I'm currently on 0fce76cc9f54520d5f8f2f2bd9ef89e7807dd9b7 (current head of main)

**ryg9705** 11:31
<@!199561711278227457> I'm running the bugfix branch of besu and it worked for me.

**ryg9705** 11:31
At least I assume that getting a EngineForkchoiceUpdated log every 12 seconds when my Teku node receive a new block after syncing to head is what is expected.

**ryg9705** 12:34
Only strange thing is that besu keeps logging 2022-03-19 13:31:50.572+01:00 | vert.x-eventloop-thread-1 | WARN  | EngineExchangeTransitionConfiguration | not called in 120 seconds, consensus client may not be connected
Even though everything seems fine.

**tersec** 13:27
https://github.com/ethereum/execution-apis/blob/v1.0.0-alpha.8/src/engine/specification.md#engine_exchangetransitionconfigurationv1
> Execution Layer client software SHOULD surface an error to the user if it does not recieve a request on this endpoint at least once every 120 seconds.

**ryg9705** 14:20
Yes but how is it doing the EngineForkchoiceUpdated every 12 seconds without communicating with my teku node. This is what seems contradictory to me.

**tersec** 15:27
It's about requests on that specific (API) endpoint, by my reading

**tersec** 15:27
The `engine_exchangeTransitionConfigurationV1` RPC specifically

**seamonkey82** 16:58
[attachment: message.txt]

**seamonkey82** 20:08
[attachment: message.txt]

**seamonkey82** 20:19
teku-ethereumjs perpetually one slot behind / losing consensus client connection
```
[03-19|16:17:53] WARN [ CL ? ] Losing consensus client connection...
[03-19|16:18:00] INFO [ CL ] Consensus client connection established
[03-19|16:18:00] INFO [ CL ] Synchronized blockchain at height=82729
[03-19|16:18:00] INFO [ CL ] Executed blocks count=1 first=82728 hash=f9ad1092... baseFee=7 hardfork=merge last=82729 hash=c2cf45ea... txs=6
[03-19|16:18:02] INFO [ CL ] Last consensus payload received block=82729 parentHash=0xf9ad10920198001e9549b7b9e455288e2f741aabdc2c9a3751b04b887450eee0
[03-19|16:18:02] INFO [ CL ] Last consensus forkchoice update headBlockHash=0xc2cf4... finalizedBlockHash=0xf659f0b48ad32d819a6cdf8820c5f76a60f2d6915aa7a8cc56aa53cc4fcfa3ca
[03-19|16:18:03] WARN [ CL ? ] Losing consensus client connection...
```
```
2022-03-19 16:17:24.021 INFO  - Syncing     *** Target slot: 59462, Head slot: 59461, Remaining slots: 1, Connected peers: 24
2022-03-19 16:17:36.023 INFO  - Syncing     *** Target slot: 59463, Head slot: 59462, Remaining slots: 1, Connected peers: 24
2022-03-19 16:17:48.022 INFO  - Syncing     *** Target slot: 59464, Head slot: 59463, Remaining slots: 1, Connected peers: 24
2022-03-19 16:18:00.022 INFO  - Syncing     *** Target slot: 59465, Head slot: 59464, Remaining slots: 1, Connected peers: 24
2022-03-19 16:18:12.023 INFO  - Syncing     *** Target slot: 59466, Head slot: 59465, Remaining slots: 1, Connected peers: 24
```

**ajsutton** 20:49
Teku currently stops calling this after the merge completes at which point the test call is pointless. But this latest addition to the spec unfortunately means we have to keep making the pointless call forever because the EL may not have synced.


### 2022-03-20

**tersec** 04:00
Sure, wasn't saying it's useful or not, but Besu appears to be implementing the spec, as written, faithfully, in displaying such a message. I'm basically skeptical for similar reasons that it's that useful to keep performing this call.

**ajsutton** 05:15
Yeah I thought it was agreed we’d stop making the call but then the spec changed so the EL would complain if it didn’t get a call which broke that. 
Personally I think the spec is wrong and the EL should stay silent. The CL can much more reliably complain if the call isn’t working

**ryg9705** 07:10
As an end user I would like that EL and CL indicate to me that communication between both is working before and after the merge. Can't they just PING,PONG each other? The way it is now with EL reporting "EngineExchangeTransitionConfiguration | not called in 120 seconds, consensus client may not be connected" just creates confusion that things may or may not be ok. It either is OK or it isn't. People will see this as a health check but engine_exchangeTransitionConfigurationV1 seems to have a different purpose.

**ajsutton** 07:27
The connection is always one way from the CL to the EL. Hence I think it makes the most sense for the CL to report that the EL is available and configured correctly.

**ajsutton** 07:28
But it’s not really the end of the world. Post merge we’ll just remove the warning from ELs first and then everyone can stop using the call a bit later. You’ll know things are working because blocks are importing.

**diegolosada** 15:53
I just tried the "Expose jwt-secret flag in erigon"PR and synced with Lighthouse. It works great. We will publish another image this week including Erigon (configured with Lighthouse, Prysm, Teku and Nimbus).

Thanks!!!

**funnygiulio** 15:57
very happy to hear that 🙂 !  <@!458053965423312910>


### 2022-03-21

**nishant0** 05:55
Hey <@!360491619402776577> , when you get some time do you mind looking at:
https://github.com/MariusVanDerWijden/tx-fuzz/pull/3

Its a simple change

**mariusvanderwijden** 06:53
LGTM

**diegolosada** 08:35
Did someone try Erigon+Nim? I can't get it to work. I think is a WS issue (tried using rpcdaemon as well).

**funnygiulio** 08:37
erigon do not support websocket for engine api yet

**funnygiulio** 08:37
is it really necessary for Nim? i managed to use it with http

**diegolosada** 08:45
Yes, you are right, it works with --web3-url=http://127.0.0.1:8551. I was assuming the same config as Geth 🙂

All set. Thanks again!!!

**funnygiulio** 08:51
I will add support to it then, might be useful surely

**m.kalinin** 09:08
The idea behind EL surfacing an error if it's not connected to CL is for users who used to look at EL logs and used to run EL clients before the merge. I think EL may stop surfacing and error when the Merge has happened, but I see the problem for while syncing.

> if it does not recieve a request on this endpoint at least once every 120 seconds.
It should rather be:
> if it does not recieve a request on this or any other `engine_` endpoint at least once every 120 seconds.

**tersec** 09:33
Yes, that would be a good change

**tersec** 09:33
There's separate motivation for that endpoint, to verify compatibility and allow for friendlier/more informative error messages by either or both of the CL or EL clients, but there's no reason for that to be every `n` seconds

**tersec** 09:33
just once is fine

**tersec** 09:35
Yes, websocket is much better supported by Nimbus. We do support http:// in theory, but there's some merge-unrelated crash (it happens in the usual `unstable` branch, not just the kiln branches): https://github.com/status-im/nimbus-eth2/issues/3521

**tersec** 09:36
not necessary exactly, but more robust, and right now, that's why the launchpad docs say to use ws:// and why my default response at this point to people encountering issues is, try websocket

**parithosh** 09:38
🚨 Kintsugi and merge-devnet-5 deprecation🚨 

We would like to deprecate both testnets on Thursday this week (24th March). Kintsugi relies on an older spec and is using older versions of most clients and we believe most scenario's we want to test wouldn't make sense there. Devnet5 also runs older versions of clients and is smaller in general. We'd like to move to a shadow forking approach for scenario tests so that we can have a state + load as well (More shadow forking info coming tomorrow😉 )

If anyone has arguments to be made for keeping either testnet alive, do let us know and we can reconsider. 

In the meantime, please migrate to the Kiln testnet. Resources can be found here: https://kiln.themerge.dev

**holgerd77** 12:06
Just analyze some combined Slot/Block status on the testnet explorers for some selected blocks to improve the EthereumJS client logging output.

Here is a slot 29,990 https://beaconchain.kiln.themerge.dev/block/29990 which points to an EL block hash `0x4a1d9bd...` which - according to the EL block explorer - would be EL block number `52520` https://explorer.kiln.themerge.dev/block/52520/transactions.

Regarding the output of our client the merge only happened at block `55127` and td `20001479054577`. Am I missing something? 🤔 😋

Or is this some weird result from the fuzzers from <@!360491619402776577> ???

**mariusvanderwijden** 12:10
This slot points to 55739 for me (which is a valid post-merge block)

**mariusvanderwijden** 12:11
Maybe there was an issue with the beacon explorer? When I follow the link I get 55739

**holgerd77** 12:15
I copy the Eth 1 Data block hash in the clipboard (`0x4a1d9bd3012759ea3abb66ecc33ee348a819606b134e7fa16e0fd583b447b98a`)  then paste it into the search from https://explorer.kiln.themerge.dev/ and get to the https://explorer.kiln.themerge.dev/block/52520/transactions site.

Is the behavior different for you (on these steps)?

**mariusvanderwijden** 12:16
The eth1 data hash is not the execution payload

**parithosh** 12:17
The eth1 data field you refer to is for the deposit processing and not the exec payload 🙂

**parithosh** 12:17
deposit processing lags by 16 blocks or something to account for re-orgs (need to check the config for the actual value)(on testnets). That is muuch higher on mainnet.

**holgerd77** 12:32
Ah, interesting. Thanks.


### 2022-03-22

**parithosh** 09:30
I've got the nightly kurtosis run working with each client team as a majority client. The testnet is spun up parallelly between 3-5AM (there are a loooot of combinations). 

Current testnets:
1. One testnet with 10x of each EL-CL combo (with caveats when a EL cannot mine). E.g: 10x prysm-geth,...
2. One testnet with all clients in equal split
3. (TODO) mainnet distribution

The result of each run can be found here:
https://github.com/parithosh/nightly-kurtosis-test/actions

Since I'm using github actions matrix feature, you have to click on a specific run to see the information about your respective CL-EL. E.g, this is today's cl-geth majority testnets: https://github.com/parithosh/nightly-kurtosis-test/actions/runs/2020092115

The logs from all participating runs are dumped and can be accessed from the artefacts. That will tell you the commands used to run the client, the logs, etc. The only piece of information you would need to know otherwise is that the node marked cl-0-.... is connected to the node marked el-0-... and so on. 

Last night was the first attempt to do this and kurtosis was recently updated, so expect a ton of things to break. Chances are veeeery likely that kurtosis itself is missing a flag/broken rather than the client. I'll look at reducing the errors today and perhaps tomorrow's run would be better. 

It'd be great if client teams can help figure out failed runs once things are a bit more stable. <@!199253896399421440> would be tying it up with some monitoring infra to allow for some easier notifications. 

We'd still need help writing better test cases for these runs, reach out to <@!892053833121923094> or <@!360491619402776577>  if you want to help!

**parithosh** 09:32
Since Kurtosis works with docker images, it'd be great if client teams can confirm the following assumptions i've made of what images to use:
Bleeding edge from directly client team's CI:
- Teku: `consensys/teku:develop`
- Lighthouse: `sigp/lighthouse:latest-unstable`
- Lodestar: `chainsafe/lodestar:next`

Pinned branches where images are built by me and used in that night's run:
- Geth: Marius's `merge-kiln-v2`
- Nimbus: `kiln-dev-auth`

Team provided images, not updated until explicitly mentioned: 
- Prysm (same as kiln nodes)
- Nethermind (same as kiln nodes)
- Besu (same as kiln nodes)

We can play around with any of the above options. If you want to switch such that the tests use your bleeding edge images or switch to a stable one that's manually updated - Reach out and i can reconfigure it 🙂

**mariusvanderwijden** 09:32
You can use geth's `master` branch now

**mariusvanderwijden** 09:33
There is a known issue with it that will be fixed in the next couple of minutes/hours

**g11tech** 09:34
thanks <@!199561711278227457> !!! 🚀 will adopt them for lodestar CI 🙂

**mariusvanderwijden** 09:37
The ttd might be a bit high right? Most of the failures I see are from not reaching ttd in time

**parithosh** 09:39
Probably... its a new build machine and i think its significantly faster than my laptop (Where i got the ttd number from) 😦

**fredrik** 09:47
what type of notice is relevant? just the names of the failed runs and a link to it? could probably grep for certain things in the output logs and tag the failures for certain known failure types too if that's of value

**parithosh** 10:06
I think a notice of failure with a link to the relevant artefacts would be a great first step

**nishant0** 10:07
Geth's current master branch has all the support for the merge (including the respective flags) ?

**mariusvanderwijden** 10:08
Yes 🤓

**nishant0** 10:09
Perfect ! This is great news we can finally merge all this to our main branch then 🙂

**parithosh** 12:29
I need to free up some resources for the goerli-shadow-fork. So merge-devnet-5 will be deprecated today unless there's any objection. As mentioned earlier, Kintsugi will still be deprecated on thursday the 24th.

**marioevz** 13:33
Hey Pari, will these be short-lived testnets or for how long would these be running? I would like to test the code I wrote to check the health of a merge testnet if possible 👀

**parithosh** 13:39
These are testnets that just live for like 40mins or so, until the test case has been done. You can run them locally as well, I can get you a config if you like.

**pi118** 14:59
<@!199561711278227457> You mean kiln test coins are useless?

**parithosh** 15:01
They're quite valuable for testnets and testing, but no they do not have any real world value besides the one we give them. But the discussion being had has nothing to do with Kiln.

**pi118** 15:02
All right. Thank you.

**seamonkey82** 15:11
First block proposal with lighthouse-erigon!
https://beaconchain.kiln.themerge.dev/blocks?q=lighthouse-erigon

**parithosh** 23:22
Goerli shadow fork configs are out! They can be found here: https://github.com/eth-clients/merge-testnets/tree/main/goerli-shadow-fork-1

Tooling links: 
- https://beaconchain.goerlishadowfork.ethdevops.io
- https://explorer.goerlishadowfork.ethdevops.io
- https://rpc.goerlishadowfork.ethdevops.io
- Use a goerli faucet
- Use the same versions as the kiln docs

The goerli chain is already up and running(duh) and the beaconchain will undergo genesis at 9AM UTC on the 23rd of March (like 10h from now). The merge will however only happen ~3PM UTC the day after (24th March), so over a day and a half to get nodes up. 

The aim of the testnet is not to test the transition explicitly, but rather to provide a sync target for testing over the next weeks and to benchmark performance. We're additionally testing a mainnet client split.  It is not meant for the general public, but if you're so inclined then feel free to join us, there won't be any official guides written. 

A word of warning, since this is a goerli shadow fork, we will gossip transactions to-from the main goerli chain. So while transactions on the fork shouldn't reach the canonical chain, they still might find a route - be prudent in spending your goerli ether.


### 2022-03-23

**nishant0** 02:33
Is there a write up somewhere of how a shadow fork works under the hood ?

**mariusvanderwijden** 06:02
We sync el nodes on the normal chain, and deploy a deposit contract with all the validators that we want. Then we set the ttd on our nodes. Our nodes will see if ttd is hit and tell our cl nodes. Our cl nodes will start creating the pos chain. The normal chain will just move on, basically as if not enough miners updated their nodes. We've seen on our last shadow fork that the two networks will stay connected, s.th. transactions from goerli will also be executed on our fork. Since they might be ordered differently, the state of the network will diverge over time

**parithosh** 07:28
[attachment: IMG_20220323_082825_869.jpg]

**nishant0** 07:42
Thanks for the summary ! Once the EL nodes switch over to pos mode with the beacon, wouldn't the other 'normal' EL nodes kick them out for being on a fork ? Ex: Normal node performing a handshake would reject the shadow nodes as they have a different fork-id

**m.kalinin** 08:00
EL clients in the shadow fork should maintain the same `chainId` and `networkId` to stay connected and be able to replay transactions between blocks.

**m.kalinin** 08:01
> Our nodes will see if ttd is hit and tell our cl nodes
This sounds like a deviation from the EIP. Why not set TTD into the future and wait while it hits as it would be in a normal transition scenario?

**nishant0** 08:06
Would these shadow EL nodes cause issues for normal EL nodes ? Ex: They return requests with blocks from the shadow chain to nodes following the normal chain. Nodes try to process these blocks but can't because of altered consensus rules in the shadow fork.

**m.kalinin** 08:09
Yeah, I see what you mean. Post-Merge difficulty remains the same and new node that is connecting to the network should favour regular goerly nodes because their TD will be bigger than TD advertised by nodes that are in PoS network. This is just my guess from how a node observes the network in PoW/Clique and makes a decision on what to sync with. <@!360491619402776577> must know better

**parithosh** 09:15
afaik the `mergeForkBlock` param in the modified genesis.json means that the EL would be on a different fork and wouldn't actively peer with the canonical goerli nodes but it'll stay connected and listen to gossip

**nishant0** 09:17
How does that work though ? not being actively peered with goerli nodes but still being able to listen and propagate tx traffic

**parithosh** 09:17
that sounds like a marius question to me, so I'll hit pass😅

**m.kalinin** 09:26
Oh, it actually means that nodes will disconnect once forkId doesn't match as <@!476250636548308992> has mentioned

**mariusvanderwijden** 09:40
Yes

**mariusvanderwijden** 09:40
Thats why we don't activate the mergeForkBlock on shadow forks

**mariusvanderwijden** 09:40
Since we don't have peer scoring on the el the nodes will not disconnect each other

**mariusvanderwijden** 09:41
And they correctly handle "invalid" blocks from the other chain

**mariusvanderwijden** 09:41
I'll write a longer answer, am donating blood atm

**mariusvanderwijden** 10:31
Yes exactly new nodes will favor nodes with a higher td, however we will not evict nodes with a low td, otherwise these nodes could never sync up to the network

**nishant0** 11:52
That makes sense, so according to all the other goerli nodes the shadow nodes are still in the same fork and network. Even if the shadow fork nodes are propagating invalid blocks(according to the normal nodes) they are rejected by the normal nodes and the normal chain continues without issues.

**m.kalinin** 13:01
> they are rejected by the normal nodes and the normal chain continues without issues.

This is what worries me a bit in shadow forking Mainnet. Ideally, our mainnet shadow network should be isolated but the complexity of isolating it might be too high

**mariusvanderwijden** 13:20
There is no way we can impact mainnet with shadow forking. We would need to run a significant number of nodes for that.
If this were possible, we wouldve seen lots and lots of attacks on mainnet already

**m.kalinin** 13:22
Agreed, if we have a comparatively negligible number of nodes then it should be fine

**funnygiulio** 16:12
now we support websocket

**tersec** 16:13
nice, that should make Nimbus/Erigon nodes much more stable, pending Nimbus fixing that bug

**funnygiulio** 16:13
you need the `--ws` flag in Erigon

**tersec** 16:14
what ports does it use (JWT, non-JWT, etc)?

**funnygiulio** 16:14
non-jwt: 8550

**funnygiulio** 16:14
jwt: 8551

**ryanleeschneider** 16:22
If this happens to cause an issue, geth for example supports ` --whitelist` (recently renamed to `--eth.requiredblocks` in master) that can be used to drop peers w/ a non-matching block hash.  So if for example the shadow fork blocks cause too much disruption on the real goerli chain node operators can add `--eth.requiredblocks XXXX=YYYYY` where XXXX is a block number after the divergence and YYYY is the canonical hash on the real chain.  Not sure if other ELs have a similar feature.  We use this feature on ropsten since there was an invalid chain still being mined (IIRC some old miners kept running after the London or Berlin fork, I forget which).

**mariusvanderwijden** 16:27
Since they use different fork choice rules and the rules of the respective other chains are not valid, we can not use `requiredblocks` for this.
`requiredblocks` is only useful if you have two competing **valid** blocks under the same fork choice.
The shadow chain blocks are invalid on the real network and vice versa, so they get dropped super quickly.
The only issue that could arise is if our nodes would eclipse mainnet nodes, s.th. the mainnet nodes only have peers that drop the mainnet blocks, but this is very very unlikely

**ryanleeschneider** 16:36
Ah ok I misunderstood that the two chains would be "interoperable" until some tx ordering or other difference caused them to diverge

**diegolosada** 16:51
Tested and it works great. Thks.

**phi.go** 19:48
motivated by <@!291925846556540928> and the latest FInalized... is there anything I can do, testing-wise, with a system that only has a 250 GB SSD in? It's the only solid state storage I have lying around right now outside of my actual validator rig. I haven't run a test net since Medalla and I don't remember how the size requirements compared to main net...

**timbeiko** 19:49
Kiln is definitely much less than 250GB!

**phi.go** 19:50
ok thanks, i know what i'm doing tomorrow then 🙂

**timbeiko** 19:51
Ethstaker has some tutorials, and there are high level instructions linked in the EF blog post about Kiln 😄

**phi.go** 19:52
yup, thanks, the "how" won't an issue, just the "whether or not i could with the hardware i have at my fingertips"

**djrtwo** 20:50
🙌 

And like I've said in other places, put your open source contributor hat on when you run through it all. Is something broken? Report it. Is the tutorial dated with an old cli flag? Make a PR! Etc etc

**galaxybloom.** 21:12
My pre-merge version of Kiln actually got pretty close to 250GB ... maybe I had something in the setup wrong but it was a fresh VM with a completely fresh install.  🧐

**galaxybloom.** 21:13
do you have any suggestions for those of us who are not in the dev world to help with this? i followed the instructions and set up a working, deposited validator just before the merge on Kiln, and found some errors in the flow of the instruction pages (some to outdated golang, etc.) but I'm not quite there to know how to "pull a PR" and don't know where/how to best report what I know.

**galaxybloom.** 21:15
I know that I could be useful in translating my own tech nerd experience with setting up a node, not knowing much about the dev side, but I'm just not clear on where/how to jump in at the level I'm at.

**galaxybloom.** 21:19
I know enough CLI to get myself in trouble and to follow well-built instructions, and to troubleshoot errors in such instructions, but also have the perspective of someone who is somewhat flailing blindly in the dark ... which is how a lot of new validators might feel in getting things set up. but I want people to know it's completely doable even if you really don't know wtf you are doing. 😅

**marioevz** 21:54
Hey <@!360491619402776577> , geth is crashing on my kurtosis testnet (parithoshj/geth:merge-87d642d is the image) with this error:
`panic: runtime error: index out of range [-1]

goroutine 20575 [running]:
github.com/ethereum/go-ethereum/core.(*HeaderChain).ValidateHeaderChain(0xc000214510, {0xc00540a580, 0xf993bb3d522e840
0, 0x4}, 0x1)
        github.com/ethereum/go-ethereum/core/headerchain.go:340 +0xab2
github.com/ethereum/go-ethereum/core.(*BlockChain).InsertHeaderChain(0xc0002ca400, {0xc00540a580, 0x0, 0x4}, 0xc00664$
c60)
        github.com/ethereum/go-ethereum/core/blockchain.go:2300 +0xb3                                                 
github.com/ethereum/go-ethereum/eth/downloader.(*Downloader).processHeaders(0xc00003c180, 0x1, 0xc0004b7e40, 0xc000046780, 0x0)
        github.com/ethereum/go-ethereum/eth/downloader/downloader.go:1377 +0x9df
github.com/ethereum/go-ethereum/eth/downloader.(*Downloader).syncWithPeer.func7()
        github.com/ethereum/go-ethereum/eth/downloader/downloader.go:584 +0x31
github.com/ethereum/go-ethereum/eth/downloader.(*Downloader).spawnSync.func1()
        github.com/ethereum/go-ethereum/eth/downloader/downloader.go:605 +0x70
created by github.com/ethereum/go-ethereum/eth/downloader.(*Downloader).spawnSync
        github.com/ethereum/go-ethereum/eth/downloader/downloader.go:605 +0x65`

Is this the same error you saw a couple days ago ?

**mariusvanderwijden** 21:55
Yes, that should be fixed in the current master

**marioevz** 21:57
ok thanks! 😄

**parithosh** 22:09
I can build a new image and update the docs in the morning 🙂

**djrtwo** 23:19
It depends on the issue you run into on where to fix it. If it was a notes/hackmd doc, ping me or <@!552133098075193354> to find the right place to edit. If it's github, that's the place! you can open an "issue" or if you know how to fix it make a code change with a "pull request"


### 2022-03-24

**phi.go** 00:12
i've just got geth and lighthouse up and running and some of the pre-requisites (https://notes.ethereum.org/@launchpad/kiln) are a bit unclear, or it's not immediately clear how to install them. I'm on ubuntu and the lighthouse make failed a few times - firstly because it didn't like the apt-installed rustc (`curl https://sh.rustup.rs -sSf | sh` worked fine) and also you need to install clang

**phi.go** 00:13
oh, and go for the geth build

**phi.go** 00:14
idk if it's in the package manager but downloading the tar.gz worked

**phi.go** 00:15
i appreciate it's difficult to cater for every os though

**dv8s** 00:54
yeah you need to install clang. maybe the webpage linking to https://lighthouse-book.sigmaprime.io/installation-source.html#dependencies might be easier/more complete

**dv8s** 00:55
I think on Ubuntu if you have the `build-essential` metapackage then you only need clang (and rust of course) on top of it to build Lighthouse.

**dv8s** 00:57
It does mention Go being required for geth, I'm sure you could get it successfully installed variety of ways.

**sky.cactus** 06:04
Why is the shadow fork prior to TTD?  It feels like the shadow fork should occur *at* TTD, but the chain remains in sync up until that point.

**sky.cactus** 06:06
You can create a tiny little bridge app that just ports transactions from mainnet to shadow-mainnet.

**sky.cactus** 06:08
So both production client and shadow client would follow the same chain up to TTD, then the shadow client and production clients would split off at that point into separate networks.  You have a bridge app that ports every pending transaction it sees from the production network over to the shadow network from then on.

**sky.cactus** 06:09
On mainnet, I suspect state will diverge relatively quickly because of flashbots (these transactions don't show up in pending pool and they execute out of order so shadow network would end up with different AMM state, which would likely result in failed swaps pretty quickly across the board as prices diverge).

**mariusvanderwijden** 06:20
You're right, the graphic is just a bit misleading

**mariusvanderwijden** 06:21
Yes, I wanted to create a node that can be on two forkid's. But that is not that easy and I had a lot of other stuff to do.
But we will probably create something like this soon

**sky.cactus** 06:22
I don't think a custom client is required.  Just an app that receives pending pool over JSON-RPC from mainnet and submits all of those transactions to shadow-mainnet over JSON-RPC.

**sky.cactus** 06:22
The only requirement is that the chain ID is the same for mainnet and shadow-mainnet.

**sky.cactus** 06:22
Script could just be a little node/python app.

**parithosh** 08:37
Kintusgi will be deprecated in a few hours, last chance to pay your respects 🙂

**aaron7674** 09:25
If I'm already running mainnet validators and EL node behind my router, can I help testing with the merge or will I have problems with port forwarding?

**parithosh** 12:29
Shadow fork should be happening in the next hour or so 😄
Links to explorers to see how things go are linked in the message

**parithosh** 12:30
You should be able to run multiple nodes in the same network 🙂

**g11tech** 13:31
test goerli shadow fork with lodestar: https://github.com/ChainSafe/lodestar/pull/3870

**robocopsgonemad** 14:26
question regarding merge-fuzz: when trying to run the differential fuzzer should it be hitting 2 EL clients that also have corresponding CLs, or is the fuzzer acting like a CL for each EL?

**mariusvanderwijden** 14:27
The fuzzer is acting like a cl for each el

**robocopsgonemad** 14:28
when you ran it recently and reported a geth/besu failure, were both of them setup on kiln?

**mariusvanderwijden** 14:29
They were both setup on the same genesis (not kiln)

**mariusvanderwijden** 14:30
And the issue is that besu allows for block.timestamp == parent.timestamp via fcu which all other clients forbid

**robocopsgonemad** 14:31
yeah, i fixed that. trying to verify. can you send me that genesis?

**mariusvanderwijden** 14:31
Also I kept thinking about it and the non-differential fuzzer did not crash. This means that besu might accept blocks where block.timestamp == parent.timestamp via newPayload

**robocopsgonemad** 14:33
now that is interesting because the check was not in newPayload, so I added it there

**mariusvanderwijden** 14:35
```
{
"config": {
"chainId":1,
"homesteadBlock":0,
"eip150Block":0,
"eip155Block":0,
"eip158Block":0,
"byzantiumBlock":0,
"constantinopleBlock":0,
"petersburgBlock":0,
"istanbulBlock":0,
"muirGlacierBlock":0,
"berlinBlock":0,
"londonBlock":0,
"clique": {
"blockperiodseconds": 5,
"epochlength": 30000
},
"terminalTotalDifficulty":0
},
"nonce":"0x42",
"timestamp":"0x0",
"extraData":"0x0000000000000000000000000000000000000000000000000000000000000000a94f5374fce5edbc8e2a8697c15331677e6ebf0b0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
"gasLimit":"0x1C9C380",
"difficulty":"0x400000000",
"mixHash":"0x0000000000000000000000000000000000000000000000000000000000000000",
"coinbase":"0x0000000000000000000000000000000000000000",
"alloc":{
"0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b":{"balance":"0x6d6172697573766477000000"} 
},
"number":"0x0",
"gasUsed":"0x0",
"parentHash":"0x0000000000000000000000000000000000000000000000000000000000000000",
"baseFeePerGas":"0x7"
}
```
This is the geth genesis, the besu genesis was very very similar iirc

**robocopsgonemad** 14:35
thx, can port that

**andrew051894** 15:21
Hi, has the Goerli Shadow Fork happened? Was it successful?

**parithosh** 15:45
Hasn't happened yet. There's like ~4400 difficulty left and goerli fluctuates between 1&2 difficulty per block. Unfortunately its been 1 more often than 2 so that put off our timing.

**mariusvanderwijden** 15:48
```
> 9692860 - eth.getBlock("latest").totalDifficulty
4444
```
geth console ftw

**robocopsgonemad** 17:27
how is the fuzzer supposed to get a jwt secret for authenticating to the engine api?

**mariusvanderwijden** 17:27
It can't, can only be used on the unauthenticated atm

**robocopsgonemad** 17:28
welp, that explains besus failure then. we only have authenticated engine api

**mariusvanderwijden** 17:31
Are you sure? It worked when I tested it

**mariusvanderwijden** 17:32
I might have used an old version though...

**mariusvanderwijden** 17:32
commit 0d182b80ae629711ddaff9ad4d0e3f5fe68a7a7d (HEAD -> main, origin/main, origin/HEAD)
Author: matkt <karim.t2am@gmail.com>
Date:   Tue Mar 22 12:21:07 2022 +0100

**mariusvanderwijden** 17:33
Not that old

**robocopsgonemad** 17:33
🤔

**robocopsgonemad** 17:33
which fuzz function was that?

**mariusvanderwijden** 17:39
FuzzRandom for fuzzing a single client and FuzzDifferential for multiple

**robocopsgonemad** 18:11
merge-fuzz halp

**a35u** 23:52
anyone know why the kiln beacon explorer is missing a bunch of random blocks right after the merge but I can query them from the LH api? for example: https://beaconchain.kiln.themerge.dev/block/29151 vs 
```    "root": "0xb50671cd259aba840135b54200c9727f456b11e32378ead14e7e7daec43d4b49",
    "canonical": true,
    "header": {
      "message": {
        "slot": "29151",
        "proposer_index": "94022",
        "parent_root": "0x38548940e7fb08579b5ae46be764c9a3db6aba275330658cd27771c55c4c463f",
        "state_root": "0x73a42480576e340333cc4e9cb4d78297187ca4b7e7002bd372c07575a2301378",
        "body_root": "0x177a09cd4ee02aff8afc094f8306d8a52d6a13a942da071c54c1c9198ae616bc"```


### 2022-03-25

**timbeiko** 00:33
<@!708771937983397898> the explorer had issues right around the merge, that could explain it...

**a35u** 00:37
I noticed that, it seemed like it re-synced a few times. It was showing those blocks before though. but then over night a few days ago my misses went from 19 to 85, days after the merge actually happened and now I see a bunch missing from epoch 911-985

**dv8s** 00:39
base fee on goerli is only 7 -- I think 2-4 hours until the shadow fork merge? It shouldn't take long to get the base fee up right

**dv8s** 00:40
1266 difficulty left.  is the difficulty of a goerli block ( 1 vs 2) random?

**timbeiko** 01:00
It can 10x every ~5 minutes, so in 10 minutes it should be sufficient.

**ajsutton** 01:02
Semi-random.  If Clique is working properly is should always be 2, but Görli has exposed a number of problems with Clique (and there's some rather poor implementations that don't help), plus some validators are often often.  All of which leads to a lot of out of turn blocks with a difficulty of 1.

**ajsutton** 01:03
So not really random, but still pretty unpredictable.

**a35u** 03:24
I think it is worth making sure the beacon explorer is 100% merge ready too as that's one of the primary ways people will judge if the merge is successful (whether or not it's correct)

**dv8s** 03:38
Hi I'm getting a 503 @ https://explorer.goerlishadowfork.ethdevops.io/ is this expected? ty

**dv8s** 04:01
guessing <10 min to it

**dv8s** 04:06
next block!?

**dv8s** 04:14
looks like (shadowfork goerli) beaconchain site hasn't updated in the last 12 minutes

**dv8s** 04:16
https://goerli.etherscan.io/block/6596856 ttd 9692860 reached 10 minutes ago

**dv8s** 04:22
doesn't seem like any of the proposed blocks the explorer is showing have any execution data

**dv8s** 04:26
also seems like besu has been the only one to be part of the graffiti after the ttd -- which is the last 30+ minutes

**dv8s** 04:43
Ahhh Frens keep up the strong work! My blind basic guess is that 1) either just frontend thing 2) **if not**, just shadowforkmerge (new dictionary term?) growing pains (config? peering/networking issues?) and well worth it (not sure if it has been done before) -- hopefully some basic config changes would fix this (if 1) is not the case) 🙂

**dv8s** 04:44
I don't want to come off as a a whining spectator but perhaps that is all I am. Sorry to flood the channel. I'll look for updates later.

**parithosh** 06:41
^ just waking up so I've only got preliminary info. 

Goerli shadow fork was a success, chain is finalizing and healthy proposal numbers. 

I forgot to add a jwt secret to node connected to the beaconexplorer, so everything just crashed when it tried to use the engine api(oops). This just happened because the explorer runs on the bootnode and I tend to set up bootnodes manually. It's been fixed now, but the remnant of the forgetfullnes exists in the missing attestation+proposals from when the node was down. I'll rebuild that db in a bit. 

I'll update everyone with a more detailed split about client performance, etc after I'm properly awake 😅

**parithosh** 06:43
Looks like we went down from 99.6% participation to ~85%, not too bad considering we have mainnet split and far higher load than previous testnets. I think some clients already said they knew things that might break. I'll see if there were unexpected issues.

**dv8s** 14:19
Nice!

**robocopsgonemad** 15:52
does anyone here other than Marius (no offense buddy, you're busy) have experience with `mege-fuzz`? I am a go newbie and I can't seem to make it work correctly. If so, details are in <#956608253465346168>


### 2022-03-26

**ohraemez** 04:19
So I have an interesting problem with lighthouse:
Take a lighthouse instance with a synced data dir and an EL with a fresh data dir.
Geth syncs up without any problems, but Nethermind and Besu do not.

Nethermind errors look like this:
`2022-03-26 04:08:36.2070|Syncing... Block 0x78c3d6fb73334a2bb9dd65062552fc0629bc43823d57658c29987ae3438f3f86 not found.`


Besu errors look like this:
`2022-03-26 03:59:55.935+00:00 | nioEventLoopGroup-3-4 | WARN  | BackwardSyncContext | there was an uncaught exception during backward sync
java.util.concurrent.CompletionException: org.hyperledger.besu.ethereum.eth.sync.backwardsync.BackwardSyncException: Did not receive a header for hash {}0xcf9e2f23fd50da1477dece87675c27b303f40f9c66a3fe49c4fd9177987eacd0
        at java.base/java.util.concurrent.CompletableFuture.encodeThrowable(CompletableFuture.java:314)
        at java.base/java.util.concurrent.CompletableFuture.completeThrowable(CompletableFuture.java:319)
        at java.base/java.util.concurrent.CompletableFuture$UniApply.tryFire(CompletableFuture.java:645)
        at java.base/java.util.concurrent.CompletableFuture.postComplete(CompletableFuture.java:506)
        at java.base/java.util.concurrent.CompletableFuture.complete(CompletableFuture.java:2073)
        at org.hyperledger.besu.util.FutureUtils.lambda$propagateResult$1(FutureUtils.java:74)
        at java.base/java.util.concurrent.CompletableFuture.uniWhenComplete(CompletableFuture.java:859)`

**ohraemez** 04:57
Hmm just repeated the same test but with Teku as CL.
`teku-geth -> OK
teku-nehtermind -> Not OK (Same Problem as with Lighthouse)
teku-besu -> OK (but did not work with Lighthouse as CL)`
Not I am even more confused... 🤷‍♂️ 🙂

**marekm3498** 19:32
Hi, Thx for reporting. We are aware of some syncing issues. Our team is reworking syncing code.


### 2022-03-28

**seamonkey82** 03:31
I know most of the focus is on the goerli shadow fork now, but just to give an update, I'm now down to only two client pairs that are not fully synced and attesting on Kiln, and those are lighthouse-ethereumjs and nimbus-ethereumjs.  lighthouse-ethereumjs gets stuck at slot 62106 and nimbus-ethereumjs gets stuck at 36031.

**tersec** 08:13
investigating nimbus-ethereumjs

**pawandhananjay** 08:48
checking LH now

**seamonkey82** 09:26
It looks like nimbus is still progressing, though very slowly and with a lot of rewinds.  It's now hopping between 36767 and 36703.

**parithosh** 11:26
<@!476250636548308992> <@!491624610215886849>, seems like both LH&Prysm are only seeing `engine_exchangeTransitionConfigurationV1` messages on geth and no fcu's and eventually lists the eth1 node as still syncing/too far behind. 

Just wanted to tag you two since you're both debugging seemingly similar issues

**tersec** 11:30
seeing similar rewinding begin as soon as merge happens

**tersec** 11:31
root cause appears to be that 
```INF 2022-03-28 11:28:05.710+00:00 newExecutionPayload failed                 msg="{\"code\":-32601,\"message\":\"Method not found\"}"  peers: 17 ❯ finalized: 4db6b255:909 ❯ head: 176310da:911:17 ❯ time: 3800:15 (121615) ❯ sync: 00h00m (23.92%) 1537228672809129216.0000```

**mariusvanderwijden** 11:31
BTW we found and fixed (not merged yet) two issues in geth, one where we would panic during sync

**tersec** 11:31
but I'm not sure I've configured EthereumJS properly -- that error suggests it just doesn't have the `engine_` namespace available in that config. used the kiln launchpad setup

**mariusvanderwijden** 11:32
`newExecutionPayload`?

**pawandhananjay** 11:32
is it merged to geth master?

**tersec** 11:32
that's the error message, presumably it's using `newPayload` though, should fix the error message

**mariusvanderwijden** 11:32
no

**mariusvanderwijden** 11:32
We are not sure about the root cause yet, thus don't want to merge the fix to hastly

**nishant0** 11:35
yeah having some difficulties with syncing prysm

**tersec** 11:49
<@!474451342094499868> the JWT auth isn't interoping for me. I'm getting a 401 Unauthorized from EthereumJS

**pawandhananjay** 13:33
checking the lighthouse logs, its looking like all non `exchangeTransitionConfig` engine api calls to geth are timing out. Consequently, LH block production routine is erroring because getPayload calls are failing

**pawandhananjay** 13:40
<@!360491619402776577> any idea why engine api calls to geth are timing out?

**mariusvanderwijden** 14:11
The node is working on stuff pretty hard probably and cls hammer the node with lots and lots of calls, so timeouts should be expected. Thats why I wanted to have shadow forks asap, as we can see how the performance post merge looks like. I am currently trying to sync a lh-geth combo, so I'll take a look at uts performance

**mariusvanderwijden** 14:12
Whats the timeout btw?

**pawandhananjay** 14:13
2 secs for getPayload and newPayload, 500ms for fcu

**mariusvanderwijden** 14:15
Get payload should not timeout (just a lookup in a map) fcu might execute blocks and sethead

**mariusvanderwijden** 14:15
So 500ms are way to short

**mariusvanderwijden** 14:15
2 sec should be ok for new payload, weird that it times out

**pawandhananjay** 14:16
haven't seen newPayload time out actually because haven't received a block since forever. I'll increase fcu timeout

**mariusvanderwijden** 14:17
Fcu also needs to construct the block which can take 2sec

**potuz** 14:18
even in the canonical chain if it has the parent?

**mariusvanderwijden** 14:18
Block construction is currently synchronous, might make it async in the future (not really relevant though)

**mariusvanderwijden** 14:18
Yes

**mariusvanderwijden** 14:18
You need to apply all transactions

**mariusvanderwijden** 14:20
It is kinda io constraint. And since cl clients are using **alot** of io, 2 secs are not unheard of (especially on smaller machines)

**parithosh** 14:26
The existing shadow fork seems to be just what we needed to find edge cases, but I feel like its current state + resource constraints on every node isn't letting us actually patch fixes.

Perhaps we can relaunch it tomorrow(~this time?) if there are enough patches put in?

I'd say we can vote on the following options:
1. Destroy existing shadow fork, Relaunch tomorrow with patched versions + more resources(8c/16gb)
2. Leave existing net up, Launch new shadow fork tomorrow with patched versions + more resources(8c/16gb)
3. We need more time, do nothing and redo poll on Wednesday - use the existing net to patch more issues. Perhaps a relaunch on thursday.

**marekm3498** 14:34
Guys <@!360491619402776577> <@!425572898787426305>. Correct me if I'm wrong, but I think EL shouldn't do it in this way. IMO, EL shouldn't block fcU for full block preparation, because of the same reasons as for getPayload. If CL calls fcU and getPayload very quickly we should return an empty block. That is my spec understanding, so it will be good to confirm with you.

**m.kalinin** 15:01
Yes, you're right. EL should respond to `fcU` and start payload build process asynchronously.

**mariusvanderwijden** 15:01
Yes, thats what the spec says :) i just didn't implement it that way

**marekm3498** 15:06
Ok, ok thx! :)👍 🙏

**seamonkey82** 16:24
I run with auth disabled.
`npm run-script client:start -- --datadir ~/eth/kiln-nimbus-ethereumjs --gethGenesis ../../../genesis.json --saveReceipts --rpc --rpcport=8591 --ws --wsPort=8591 --bootnodes=165.232.180.230:30303 --port=13479 --extIP "1.2.3.4" --multiaddrs=/ip4/127.0.0.1/tcp/50585/ws --rpcEngine --rpcEnginePort=8591 --rpcEngineAuth=false --logging debug --rpcDebug`

**parithosh** 18:00
re-linking for visibility, opinions and votes

**tersec** 18:05
voted for (1) because once fixed, semi-arbitrary JVM memory limitations aren't that interesting

**parithosh** 18:12
Yea I'd tend to agree. The only reason i'd see to keep the existing one around is if we have unanswered questions.

**seamonkey82** 22:59
Got my first block proposal with prysm-ethereumjs.
https://beaconchain.kiln.themerge.dev/block/a6bae13238d3ad6791da5cb69cb8e75d16724f0e89e10fcf89f12428384a71a6

**paulhauner** 23:32
<@!360491619402776577>, we've increased the timeout for newPayload and fcU to 6 seconds to give some headroom. I figure anything above that is interesting and worth knowing about now. It's running through our CI now, will be in unstable in 1-2hrs.


### 2022-03-29

**tersec** 08:56
<@!474451342094499868> at least part of the issue is Nimbus repeatedly hitting a timeout (set semi-arbitrarily at 650ms) on its `newPayload` calls

**tersec** 08:57
it keeps running into the same blocks where EthereumJS responds too slowly, and its (non-optimistic) head loops around those blocks

**tersec** 09:01
it's running now with a timeout of 6+ seconds, and so far it's okay, but it's not a real fix. `newPayload` taking almost a second (or more, not timing it) on even kiln is probably on the slow side, and within 12-second slots, would require a bit of refactoring in terms of how the async is architected not to become a bigger problem in other areas. So, if increasing it slightly helps, alright, but one general theme of Nimbus development is that it's been useful to find and eliminate places where it "pauses". For merge testnets, it's not an unreasonable thing to try, but it's not (without bigger rearchitecting) viable in Nimbus to, say, allow the EL 2 seconds to respond atomically.

One thing some ELs will do is, they'll keep running that block and while the initial timeout still registers, and causes a brief loop of this sort, it gets resolved the next time it tries the same block because the result is cached, and approximately instant.

**tersec** 09:05
so in terms of immediate actions for the sake of compatibility, I'll go with `WONTFIX`, but if you want to try this, https://github.com/status-im/nimbus-eth2/blob/2b9d9763d51c9627b85b762bb515d165eb37dfdc/beacon_chain/consensus_object_pools/blockchain_dag.nim#L1913 is where this can be changed

**parithosh** 09:33
^could you point me to the higher timeout PR? I wanna deploy it on the goerli shadow fork net as well

**tersec** 09:35
I can at least increase the timeout somewhat. there's no PR as such right now, but I'll experiment locally until it gets through at least a couple dozen epochs, plus some headroom, if it's not a ridiculous timeout that's required, to `kiln-dev-auth` .

**tersec** 09:37
hm. it should be fine, actually, to make that timeout fairly big. this loop runs separately/freely from the rest of Nimbus, so it's just a question of throughput.

**parithosh** 09:43
thanks! It'd be great if you could test it on last weeks goerli-shadow-fork instead of kiln. afaik its more likely to hit edge cases on this compared to kiln.

**parithosh** 09:43
configs are at the usual location and you can use geth master(no need to rely on marius's fork anymore)

**tersec** 09:54
alright

**tersec** 09:55
it's useful in a way, to finally have some data on what the correct number should be here. This is literally the first time it hasn't been basically arbitrary

**parithosh** 11:21
<@!360491619402776577> <@!361447803194441738> and <@!491624610215886849> might have a way to break the deadlock with the lack of proposers on the goerli shadow fork. I'll let them explain the idea 🙂

**pawandhananjay** 11:25
Is it possible to build a null payload on the CL side? I'm assuming if we have zero txs in the payload, then except the block_hash field, everything else in the ExecutionPayload object (state_root, receipts_root etc) can be same as the last valid payload. So if the assumption is right, we will have to just rlp encode the payload and hash it to get the block hash? please excuse my ignorance on how to generate the payload

**yperbasis** 11:31
Do you want it to be valid? Then you also have to set BaseFee correctly. For an EL example see https://github.com/ledgerwatch/erigon/blob/devel/core/chain_makers.go#L399

**potuz** 11:50
I've been wandering about this. A bad execution is not slashable, so if the CL node is syncing without validating execution at all, it can risk attesting to every block as VALID and even propose valid empty execution blocks without being connected to the El. So untill proof of execution is included nodes can be quite selfish in this sense

**parithosh** 12:15
I've upped the resources on teku-geth, it syncs up till like ~2 days ago and then I see some `DEBUG[03-29|12:13:37.559] Served engine_newPayloadV1               conn=127.0.0.1:42048      reqid=6620744 duration=1.22107ms` calls before geth crashes and starts re-syncing the past ~5 days again (presumably since last finalized epoch). cc <@!360491619402776577>

**mariusvanderwijden** 12:26
Any crash logs or a silent crash?

**mariusvanderwijden** 12:30
Faking blocks is a really bad idea imo. If the EL is not synced and can not verify if the state root etc is valid and attests to them, a big huge s-show is pre-programmed

**parithosh** 12:31
Silent crash:
```
INFO [03-29|12:01:02.573] Imported new potential chain segment     blocks=1 txs=28  mgas=2.227  elapsed=10.595ms    mgasps=210.225  number=6,598,170 hash=bf1034..726b58 age=2d2h11m  dirty=255.55MiB
DEBUG[03-29|12:01:02.573] Served engine_newPayloadV1               conn=127.0.0.1:47878      reqid=6620630 duration=28.722620126s
INFO [03-29|12:01:02.585] Imported new potential chain segment     blocks=1 txs=28  mgas=2.227  elapsed=11.512ms    mgasps=193.478  number=6,598,170 hash=bf1034..726b58 age=2d2h11m  dirty=255.55MiB
DEBUG[03-29|12:01:02.585] Served engine_newPayloadV1               conn=127.0.0.1:48252      reqid=6620632 duration=13.723013175s
WARN [03-29|12:01:03.877] Ignoring already known beacon payload    number=6,598,170 hash=bf1034..726b58 age=2d2h11m
DEBUG[03-29|12:01:03.877] Served engine_newPayloadV1               conn=127.0.0.1:48876      reqid=6620634 duration=2.622891ms
DEBUG[03-29|12:01:05.661] Served eth_getBlockByNumber              conn=127.0.0.1:38860      reqid=6620637 duration="438.893µs"
DEBUG[03-29|12:01:05.842] Served net_version                       conn=5.101.66.189:36146   reqid=67      duration="107.758µs"
ERROR[03-29|12:01:07.426] Snapshot extension registration failed   peer=3bd1fdc7 err="peer connected on snap without compatible eth support"
ERROR[03-29|12:01:09.862] Snapshot extension registration failed   peer=3dce393b err="peer connected on snap without compatible eth support"
ERROR[03-29|12:01:12.936] Snapshot extension registration failed   peer=60495a2e err="peer connected on snap without compatible eth support"
```

**pawandhananjay** 13:36
I was suggesting building on the last valid (verified by EL) execution payload but i understand it's still iffy

**tersec** 13:43
<@!199561711278227457> `kiln-dev-auth` updated in general, with a 3 second `newPayload` added, because that's at least enough for `kiln` to be apparently reliable paired with EthereumJS. Next, will try the shadow fork

**tersec** 13:43
(also <@!474451342094499868> )

**sma4321** 13:56
is there use in a cross-client norm of a command line argument for changing the wait time? if hardcoding is a DoS vector on slower hardware or it makes this process happier for testers...

**robocopsgonemad** 14:27
Besu main branch has the fix for the previous issue found by merge-fuzz <@!360491619402776577>

**robocopsgonemad** 14:28
I got FuzzRandom to run against Besu, it was happy, same as you reported. Was not able to get FuzzDifferential to hit a geth/besu pair. It was hitting geth but not besu, still looking into why

**tersec** 14:32
`ERROR [ CL ] Error verifying block while running: NotFoundError: Key not found in database [h�.n]` in EthereumJS?

**tersec** 14:33
is that an internal error or reporting invalid API usage

**g11tech** 14:33
internal db error

**tersec** 14:34
okay, well, I'm hitting that and it's started returning `INVALID` a lot, which means Nimbus gets stuck

**g11tech** 14:34
which slot

**g11tech** 14:34
kiln i am assuming

**tersec** 14:34
yes

**tersec** 14:34
moment, for slot

**tersec** 14:35
```
{"lvl":"DBG","ts":"2022-03-29 14:19:57.860+00:00","msg":"newPayload: inserting block into execution engine","parentHash":"6ab734e4","blockHash":"b481fd7a","stateRoot":"3fa4b542","receiptsRoot":"ae1b7b64","prevRandao":"96eb4f48","blockNumber":60209,"gasLimit":8000000,"gasUsed":126000,"timestamp":1647426060,"extraDataLen":0,"baseFeePerGas":{"data":{"lo":{"lo":7,"hi":0},"hi":{"lo":0,"hi":0}}},"numTransactions":6}
{"lvl":"INF","ts":"2022-03-29 14:19:57.868+00:00","msg":"runQueueProcessingLoop: execution payload invalid","executionPayloadStatus":1}
```

**tersec** 14:35
that's not the CL slot, that's only execution payload information

**tersec** 14:36
should be near slot `{"lvl":"DBG","ts":"2022-03-29 14:19:57.857+00:00","msg":"Block processed","localHeadSlot":34847,"blockSlot":34847,"validationDur":"0ns","queueDur":"82ms18us251ns","storeBlockDur":"144ms41us237ns","updateHeadDur":"12ms997us9ns"}`

**g11tech** 14:36
did you happen to close ethereumjs with the nimbus running? sometimes ethereumjs's db gets corrupted that way

**tersec** 14:37
(that one processed fine -- localHeadSlot == blockSlot)

**tersec** 14:37
at one point yeah

**g11tech** 14:39
could you may be try running nimbus from a bit behind? if the error still persists then unfortunately you will need to resync ethereumjs to the merge point (and roll back nimbus to pre-merge as well because ethereumjs doesn't yet have optimistic sync)

**tersec** 14:39
ahhh was wondering

**tersec** 14:39
about opt sync

**tersec** 14:40
because, e.g., with Geth, what happens a few epochs after it kicks in for Nimbus is that Geth has caught up and it reports, endlessly, that it already saw the execution payload

**tersec** 14:40
but this has been pure spoonfeeding AFAICT

**tersec** 14:41
and yeah I saved a copy slightly pre-merge of the Nimbus database, for this kind of reason

**g11tech** 14:41
yea, spoonfeeding will be required for now, may be in a few weeks, the optimistic sync will be out

**g11tech** 14:41
also save copy of ethereumjs db pre-merge as well

**tersec** 14:42
okay, so let it run sans Nimbus until it reports that it's stopped because it's hitting the merge point, save that, then get them going together again?

**g11tech** 14:42
right!!!

**tersec** 14:42
alright will do

**g11tech** 15:01
cc <@!263093996044156938>

**tersec** 15:13
a terminology question: isn't "preMerge" not really a specific hardfork in the EL (vs Berlin, London, etc)?

**tersec** 15:15
`Imported blocks count=50 first=23051 last=23100 hash=b81c31db... baseFee=7 hardfork=preMerge peers=1`

**mariusvanderwijden** 15:15
It depends on the network, for mainnet it should be `ArrowGlacier` (hopefully ™️ ) while on others it will most likely be `London`

**tersec** 15:17
right, but looking at EthereumJS terminology here -- its logs identify the pre-merge point as `hardfork=preMerge` and say `WARN CL client connection is needed, Merge HF happening soon`

**tersec** 15:17
which confuses me.

**g11tech** 15:20
yes this logging starts to happen way way before, `preMerge` corresponds with `mergeForkBlock` to signify that ethereumjs can be transitioned into PoS mode after TTD is reached

**mariusvanderwijden** 15:21
Oh thats unsafe

**mariusvanderwijden** 15:21
We don't know whether the `mergeForkBlock` will happen before or after the merge

**mariusvanderwijden** 15:22
(Same issue why Besu didn't follow the shadow fork)

**mariusvanderwijden** 15:23
The `mergeForkBlock` should only be used for the forkid change, not for enabling any logic

**g11tech** 15:23
i think what it currently signifies in ethereumjs is not the actual merge block transition, but when to activate the TTD rules for transition

**mariusvanderwijden** 15:24
Yes and that is incorrect

**g11tech** 15:26
so post london the transition rules automatically kick in?

**mariusvanderwijden** 15:26
yes

**mariusvanderwijden** 15:27
Well the rules kick in when ttd is hit, but the node has to be in a state where the rules can be activated~~ post london~~ at all times

**g11tech** 15:27
sorry activation is the right word! 👍

**g11tech** 15:28
if TTD or TBH is specified

**mariusvanderwijden** 15:29
yes

**g11tech** 15:29
makes sense

**g11tech** 15:33
cc <@!263093996044156938>

**r.alxz** 15:40
We only functionally use it for forkid change, if ttd happens first I believe it should skip over it, but I can double check that (add a test for it in our suite). That might be good for hive too.

**mariusvanderwijden** 15:41
Yes that what we discussed yesterday too, Mario is already building a test for that

**tersec** 15:41
reached "INFO Caught interrupt signal. Shutting down..." and pressed ctrl-C (SIGINT), without Nimbus running -- was that safe for the database?

**mariusvanderwijden** 15:41
yes

**mariusvanderwijden** 15:42
As long as you don't crtl-c 10 times in a row, geth shuts down peacefully

**r.alxz** 15:44
^ same with ethereumjs 🙂 after you see that message just wait everything should gracefully quit

**tersec** 15:45
alright

**r.alxz** 15:47
If engine is executing super fast that is the one place we have seen db gets corrupted, have to work on that, so there probably best to first close down the consensus client first so the engine messages stop before stopping execution. It’s something on our list to look into and improve, more safety shutting down while in the middle of engine requests.

**seamonkey82** 21:09
Looping between 36895 and 36959 in nimbus.  ethereumjs says
```
[03-29|17:05:47] ERROR [ CL ] Error verifying block while running: Error: could not find parent header (block header number=62107 hash=0x695b6d21976a797ce5c8c9c3acd37fe81c85ef17c143c0975e02464b3af7d488 hf=merge baseFeePerGas=1021737829)
```
This is the same spot where lighthouse was getting stuck, but after updating both lighthouse and ethereumjs, it is now fully synced.

**seamonkey82** 21:19
It appears the only changes to lighthouse were increasing `ENGINE_NEW_PAYLOAD_TIMEOUT` from 2 seconds to 6 seconds and `ENGINE_FORKCHOICE_UPDATED_TIMEOUT` from 500 milliseconds to 6 seconds.

**seamonkey82** 22:57
I manually edited blockhain_dag.nim, increased the timeout from 3s to 6s, and rebuilt.  Sync is now progressing.


### 2022-03-30

**r.alxz** 00:41
i think i have a fix for this now, guarding the chain better so on close it doesn't get corrupted through engine

**r.alxz** 00:42
i am working on an optimization right now to not do double the work so fcU should be very fast, we were executing the block in both newPayload and fcu but now only doing it once and simply setting the head in fcu

**r.alxz** 00:43
PR for both above coming soon, just testing it now

**r.alxz** 01:21
<@!474451342094499868> <@!654267572107083777> here is the PR, i've been testing and it's working well for me, please let me know if you get a chance to try it, i'll try to get my team to also review and try it out, and if all is well, merge within the next day or two https://github.com/ethereumjs/ethereumjs-monorepo/pull/1827 - if you pull the branch, run `npm run clean && npm i` at root then cd into `packages/client` and run the normal start command.

**parithosh** 10:31
goerli-shadow-fork-2 configs are up now.
https://github.com/eth-clients/merge-testnets/tree/main/goerli-shadow-fork-2

Tooling link:
https://beaconchain.goerlishadowfork2.ethdevops.io/

Its a bit of a ad-hoc testnet that's just spun up to test if the fixes we had over the last days work. There's no expectation for anyone to really join in. We'd plan a "nicer" shadow fork for friday or something based on how today goes. 

Due to the ad-hoc nature, the beaconchain goes live in like 2h and TTD *should* be hit in 5h.

**robocopsgonemad** 14:11
<@!199561711278227457> incoming pr for typo in besu_genesis.json

**parithosh** 14:12
thank you! 😄

**seamonkey82** 15:17
All five client pairs using ethereumjs are now synced to the head of the chain and attesting.  Despite this, lighthouse and teku claim that they are failing to update the eth1 chain head.

**tersec** 15:29
Are these all validators proposing blocks, or just following the chain?

**seamonkey82** 15:33
prysm-ethereumjs is the only ethereumjs pair to successfully propose a block so far.
https://beaconchain.kiln.themerge.dev/blocks?q=ejs

**tersec** 15:33
is it just the first to have had a chance to do so?

**seamonkey82** 15:34
Yeah.  Others have been selected, but weren't fully synced at the time.

**seamonkey82** 15:38
I wish the explorer added the eth1 deposit data back so I could label all of my validators again.

lighthouse-ethereumjs: https://beaconchain.kiln.themerge.dev/validator/ab1432d320d5ea1958da44ca815c40df2a2597a2d5961a41490f3e37110024ed3cd6c6c8c1b4cea0ed14060dcc2708ff
lodestar-ethereumjs:
https://beaconchain.kiln.themerge.dev/validator/856259e2f34655ca9cdfe6ab1962caa8198168ab68dd6e9a2b01b3bc684c90b8e48e25c70c910f77fe2e7ed1c7203329
teku-ethereumjs:
https://beaconchain.kiln.themerge.dev/validator/b7d6bd2d27010b010a83b0eaefba005a5c87540ef09d3021158294080f1ffbe45019f481475abe30fa83e2bc3ab16b24
prysm-ethereumjs:
https://beaconchain.kiln.themerge.dev/validator/b11da221ca697f72c8c5fb37df3d3a21e9a1216b98194f7ffe6efb466cbfc1674e7c3a1fd5246b670d833624afc44aaf
nimbus-ethereums:
https://beaconchain.kiln.themerge.dev/validator/8808dc32f02cef2b75ecf4c0818b5dc79923f7948326d404b207e9109ee52edeebcb534c20958eb582d0b8752d4f7528

**g11tech** 16:22
you mean the deposit tracker is not getting updated?

**parithosh** 17:04
We passed TTD and are still finalizing 🔥 
Please try syncing your own client against the shadow fork and attempt any sort of sync tests you can imagine (pause mid-sync, re-sync EL when CL is syncing and so on)

**tersec** 17:27
anyone using `kiln-dev-auth` will need to wipe databases (just `db`, not the slashing protection necessarily) at least back to pre-bellatrix states. easier to start from genesis, probably. it's a database schema change/improvement: https://github.com/status-im/nimbus-eth2/pull/3544 / https://github.com/status-im/nimbus-eth2/pull/3551

**tersec** 17:27
next time they update

**tersec** 17:32
<@!474451342094499868> I also adjusted the timeouts to something close to what you describe LH having, though not exactly

**seamonkey82** 19:45
Here's teku failing while succeeding.  Note the successful attestation in the next-to-last line.
[attachment: message.txt]

**seamonkey82** 19:52
related ethereumjs debug output
```
[03-30|15:51:30] DEBUG [ CL ] eth_getBlockByNumber called with params:
[ '0xd758', false ]
[03-30|15:51:30] DEBUG [ CL ] eth_getBlockByNumber responded with:
{
  jsonrpc: '2.0',
  id: 38,
  error: {
    code: -32602,
    message: 'specified block greater than current height'
  }
}
```

**seamonkey82** 19:57
[attachment: message.txt]

**ajsutton** 20:55
Tracking the eth1 head is the pre-merge deposit processing stuff.  Teku apparently thinks the chain head (which it should have gotten from the EL) is a fair bit higher than EthereumJS now thinks the chain head is - the real question is why the head block seems to have suddenly shrunk by so much.  Not having the latest deposits won't stop attestations - it might stop block production if deposits needed to be included and will affect eth1 voting.

**r.alxz** 23:06
<@!474451342094499868> give our latest master a pull and clean and build, there was a chain head fix that might have caused the above from an early version of the PR

**r.alxz** 23:07
thanks for running ethereumjs!!! <:etherunicorn:420420973385482250> <:etherunicorn:420420973385482250> <:etherunicorn:420420973385482250>


### 2022-03-31

**seamonkey82** 00:42
teku looking much better now.
[attachment: unknown.png]

**seamonkey82** 00:51
lighthouse is still throwing a lot of errors and I just happened to catch it missing a proposal.
[attachment: unknown.png]

**r.alxz** 01:07
ethereumjs

**paulhauner** 04:32
the errors are not serious, i'm working on removing them now. basically, our old "eth1" service is still complaining when the EL is still syncing. after the merge it needs to be quiet because it's our job to sync it and there's no point complaining to the users.

it's not missing a proposal here, it's missing a proposal *preparation* message going from VC->BN because the BN hasn't seen a new block for 36 slots. the VC stops doing non-critical things when it thinks the BN isn't healthy, this avoids burdening it when it might be resource constrained.

**paulhauner** 04:33
which EE is connected to the BN in those examples? from those "Malformed response..." messages it looks like the EE is deviating from the API

**paulhauner** 04:36
specifically, `latestValidHash` should always be `null` when `SYNCING` is returned

**seamonkey82** 05:15
ethereumjs.  Clearing the lighthouse db and resyncing got rid of the `Malformed response` messages, but as soon as it's fully synced, it gets stuck at
```
Mar 31 05:15:35.805 ERRO Failed to update eth1 cache             error: Failed to update eth1 deposit cache: "FailedToInsertDeposit(NonConsecutive { log_index: 3075, expected: 3001 })", retry_millis: 60000, service: eth1_rpc
```

**paulhauner** 05:18
I would guess that the "Malformed response..." message stopped because ethjs stopped syncing and isn't giving us the same message again. I could be wrong though.

That `NonConsecutive` logs message indicates that either:

- ethjs has a gap in it's deposit logs (i.e., it's missing some logs from the history of the chain). we used to see this a bit with nethermind, the had to fix it on their end.
- there was an execution-chain re-org deeper than the protocol allows for and there are two conflicting versions of the deposit contract logs.

**paulhauner** 05:19
I'd suggest restarting LH with `--eth1-purge-cache` and seeing if that `NonConsecutive` log comes back. If it comes back (without re-syncing ethjs) then that would indicate an issue with the consistency of logs in ethjs.

**seamonkey82** 05:21
Tried this and got the same error.

**paulhauner** 05:27
Hmm... I think it would be worth ethereumjs checking to ensure they have *all* of the deposit contract logs (i.e. the LOG opcode) available, with no gaps. That might involve grabbing a copy of your DB.

I would also suggest they ensure that a SYNCING response always has `null` for `latestValidHash`.We'll accept the response and ignore the LVH if it's present, but we added a warning log to try and help find any inconsistencies between EEs.

I'll tag <@!263093996044156938> since he's on the ethereumjs team 🙂

**seamonkey82** 05:27
He's aware.  Further discussion in the thread up above.


### 2022-04-01

**parithosh** 12:38
Couple of updates from the `goerliShadowfork2`(merged day before):
- We had a "safe" validator split
- We have been finalising since TTD
- We did identify some minor issues/assumptions in client teams already, patches being tested now. So fluctuating participation, but remains well above the minimum needed.

Since the previous shadow fork went relatively well, we want to re-attempt it with a mainnet split. 

The plan is for it to hit TTD on Monday. The related beaconchain goes live later today. Configs can be found here: https://github.com/eth-clients/merge-testnets/tree/main/goerli-shadow-fork-3

Tooling links:
- https://rpc.goerlishadowfork3.ethdevops.io
- https://beaconchain.goerlishadowfork3.ethdevops.io
- https://explorer.goerlishadowfork3.ethdevops.io
- https://ethstats.goerlishadowfork3.ethdevops.io

This shadow fork is meant to just be another sync target to test against. `goerliShadowfork2` will still be around till we deprecate it. The aim is to see if the mainnet split brings out any issues. No client team is expected to run their own validators or anything, but it'd be great if you can help by keeping an eye out on the nodes spun up by the EF + attempt weird sync styles. 

I'm parallely working on a mainnet shadow fork with mainnet split, expect configs later today. We aren't sure if enough PRs/fixes are merged for it to make sense, but we'd rather just do it to collect some data. Its better that it breaks now rather than later. The aim is for `mainnetShadowfork1` to be next Thursday (So start syncing your nodes!)


### 2022-04-03

**pi118** 05:04
What is the total amount of kiln test coins?

**pk910** 08:58
I think its 110110254 ETH
11 x 10000000 ETH (Genesis) + 55127 x 2 ETH (PoW Blocks)
All Beacon Chain funds are locked there, so not included...
Correct me if I'm wrong 😄


### 2022-04-04

**sauliusgrigaitis** 09:07
Did anyone investigate why Kiln beacon explorer shows this - after the slot https://beaconchain.kiln.themerge.dev/block/29149 there are a lot of empty slots. The next non-empty slot according to the explorer is https://beaconchain.kiln.themerge.dev/block/29309 , however it points to the parent https://beaconchain.kiln.themerge.dev/block/b8596845ad036528e7a81da0c3fdd7c9b23beb9f89839ffbd203c508a6c6c4ef that explorer doesn't know. Same with the next non-empty slots https://beaconchain.kiln.themerge.dev/block/29325.

**parithosh** 09:14
We had a bunch of explorer issues around that time, it is possible that we switched something.. Could you query your node if hte respective block exists?

**tbenr** 15:19
following to the recent call, here are a couple of things that might be helpful in troubleshooting with Teku:
some interesting subcommands:
- `./teku debug-tools -h`
Utilities for debugging issues

Options:
  -h, --help      Show this help message and exit.
  -V, --version   Print version information and exit.
Commands:
  db                        Debugging tools for inspecting the contents of the
                              database
  pretty-print, pp          Print SSZ objects as formatted JSON
  generate-autocomplete     Generate a bash/zsh autocomplete file
  generate-swagger-docs     Generate swagger-docs for rest APIs.
  get-validator-assignment  Gets the committee assignment for a validator at a
                              specific epoch.

- `./teku debug-tools db -h`

get-deposits                List the ETH1 deposit information stored in the
                                database
get-finalized-state         Get the finalized state, if available, as SSZ
get-latest-finalized-state  Get the latest finalized state, if available, as
                                SSZ

- `./teku transition -h`
Manually run state transitions

Options:
  -h, --help      Show this help message and exit.
  -V, --version   Print version information and exit.
Commands:
  blocks  Process blocks on the pre-state to get a post-state
  slots   Process empty slots on the pre-state to get a post-state

**tbenr** 15:19
- rest api (run teku with `--rest-api-docs-enabled --rest-api-docs-enabled` and go to: http://127.0.0.1:5051/swagger-ui )
increase debug level at runtime:
`PUT /teku/v1/admin/log_level`

dump current proto array:
`GET /teku/v1/debug/beacon/protoarray`


 run archive node and storing non canonical blocks:
https://docs.teku.consensys.net/en/latest/Reference/CLI/CLI-Syntax/#data-storage-archive-frequency
https://docs.teku.consensys.net/en/latest/Reference/CLI/CLI-Syntax/#data-storage-mode
https://docs.teku.consensys.net/en/latest/Reference/CLI/CLI-Syntax/#data-storage-non-canonical-blocks-enabled

teku metrics dashboard:
https://grafana.com/grafana/dashboards/13457


### 2022-04-05

**ajsutton** 02:59
Ran a successful checkpoint sync with teku+geth on goerli-shadow-fork-2. Took geth about a day to finish syncing and it was regularly hitting 10 second time outs for execution engine calls during the process but everything carried on making slow but steady progress.  It's running in docker on a mac so likely had less ram than it would have liked and potentially slower disk than normal as well because of the emulation layer.

**m.kalinin** 07:27
What was the operation that has been timed out?

**ajsutton** 07:51
Both new payload and fcu I believe. If I had to guess I’d say there were just too many requests and it wound up building up a queue of requests to process.

**ajsutton** 07:52
It’s been fine once sync completed though. Probably should do a normal goerli sync to get a perf baseline for the setup as well

**m.kalinin** 08:36
<@!360491619402776577> what operations are time consumers during the sync process? I am curious about block hash verification in particular

**mariusvanderwijden** 08:44
Depends on the sync mode. During full sync the bottleneck is transaction execution. Fast sync (not available on geth anymore) is RTT and Snap sync is usually I/O bound (downloading and storing all blocks and state to the disk). Blockhash verification is not really an issue. We construct the reverse header chain (from the head given to us by CL down to genesis) which is pretty quick and then start fetching the blocks and state

**mariusvanderwijden** 08:44
Teku uses a lot of I/O afair, which impacts our ability to store data

**m.kalinin** 08:48
I see, i would expect that during the sync `newPayload` and `fcU` return `SYNCING` almost immediately and just downstreaming the data to the sync process

**mariusvanderwijden** 08:54
On `newPayload` we need to derive the TxHash which is a bit painful.
For both `nPl` and `fcu` we need to query the db for the block/parent block. 
If we have a lot of other accesses to the db already lined up, these can take very long. 
And if they are extensions of the current chain, we need to update the sync thread with this new information
I need to do some more benchmarking here

**m.kalinin** 09:26
Cool, it is interesting to get more information on what is the bottleneck and how we can approach timeout issues

**ajsutton** 09:35
I strongly suspect my setup had quite slow IO which is probably where all the problems stem from then.  It was definitely timing out a lot more often when geth was compacting it's db as well (unsurprisingly).

**m.kalinin** 09:39
> On newPayload we need to derive the TxHash which is a bit painful.
Btw, this is required by block hash verification. 
Everything else seems to be possible to be handled in the background.

**parithosh** 10:08
^ Calling TestingTheMerge people 😄
It'd be great if you can help us benchmark sync of various clients on the goerli shadow forks, I doubt we'd be making guides for this. But if you enjoyed setting up clients on Kiln, then this might be an interesting next step! We're looking for how long sync took, if you tried syncing in a weird way (EL or CL offline during sync), irregular disk use and so on

The configs for the shadow forks can be found here: https://github.com/eth-clients/merge-testnets/tree/main/goerli-shadow-fork-3

**tlou8882** 14:03
Hi guys, I want to deploy smart contracts on Kiln testnet, but I can't find any docs about that. Can anyone help me?

**ryg9705** 16:01
<@!889118410254975008>  Easiest way would be to use: https://remix.ethereum.org/ Then in the settings select as environment "Injected Web3" to use Metamask after adding the network to it with a simple click here: https://kiln.themerge.dev/

**dv8s** 20:28
what prysm branch should I use for goerli shadow fork merge testing

**dv8s** 20:28
and is master okay for geth

**dv8s** 20:38
and are the flags to run geth with the same as with kiln other than --goerli instead of the networkid ?  feel like must be missing some config or maybe wrong branch

**parithosh** 20:45
I'm using this image: gcr.io/prysmaticlabs/prysm/beacon-chain:kiln-b9ffd6
I guess its from their kiln branch?

You wouldn't use a `--goerli` flag, but rather specify a custom network config: 
```
  --chain-config-file="/custom_config_data/config.yaml"
  --genesis-state="/custom_config_data/genesis.ssz"
```

**dv8s** 20:47
ty

**dv8s** 20:49
ah right crap was forgetting in initial step reading the directions lol.

**dv8s** 21:04
was talking about geth -- I did the geth init genesis.json (which is a step I was forgetting...) and then ran it just like the kiln instructions except from geth master branch (not sure if that will be an issue) and with -networkid=5

**dv8s** 21:12
looks good for now

**parithosh** 21:19
Ah ya, geth master should be fine :D

**tlou8882** 22:52
thank you <@!134118181710200833> ! i will try that


### 2022-04-06

**galaxybloom.** 05:30
What’s the timeframe for when this needs to be done?

**parithosh** 06:43
There's no real deadline for it. We'll keep doing more shadow forks till the merge, so feel free to test whenever.

**tlou8882** 09:02
Hi ryg, I have successfully deployed contracts with Remix. However when I try to use truffle to deploy contracts, it always fails.

**tlou8882** 09:03
Here is the error and the network config.
[attachment: Screen_Shot_2022-04-06_at_5.03.05_PM.png]
[attachment: Screen_Shot_2022-04-06_at_5.03.18_PM.png]

**galaxybloom.** 17:39
What is the current disk requirement for mainnet state if we want to test nodes on the shadow fork? (I tried responding to <@!199561711278227457>’s relevant post in <#892088344438255616> but it’s read-only?)

**parithosh** 17:41
^ same as any mainnet node, so ~500gb-750gb to be safe.

**parithosh** 17:41
The nodes i provisioned are 1tb just to leave enough headroom

**ryg9705** 20:36
Not sure about that. Have not tried truffle with the public RPC.

**schone_wizard** 22:17
can someone help me understand what this latest talk about shadowing/shadow-testing means?

**schone_wizard** 22:17
have we moved away from going to "the merge" each of our testnet(s) and then finally mainnet?

**rufusg.** 22:29
No, that is the next step after the shadow forks


### 2022-04-07

**seamonkey82** 01:13
If anyone currently has prysm-besu or prysm-erigon synced on kiln using the latest commits, can you please share your settings?  Two days ago, an update broke things for those two pairs as well as prysm-ethereumjs.  The only way I could get ethereumjs back online was to run eth and engine on the same port *and* disable `rpcEngineAuth`.

**ryanleeschneider** 01:26
the shadow forks are just "dry run" forks that only trigger on the clients configured manually to follow the shadow fork, so that the tests can be repeated multiple times w/o actually forking a real testnet (and "wasting" it if there's a bug that makes the fork fail).  Once everyone is happy w/ the shadow forks I presume the next step will be to fork goerli, sepolia, and ropsten (not sure if in that order) and then mainnet.

**schone_wizard** 02:53
thank you very much for that explanation! all clear now!

**m.kalinin** 10:16
<@!892053833121923094> thanks a lot for your input on the test coverage. I have addressed your comments and checked what is already done. I am currently working on the transition part, would like to collect more checks from EIPs and consensus specs, then create a separate Transition section incorporating all these checks

**m.kalinin** 15:34
<@!543900561460822016> IIRC, you have some transition testing scenarios written in some doc, could you please share it?

**lightclient** 15:45
it's right here: https://hackmd.io/@matt/HyH46iOhY


### 2022-04-08

**halfinney.** 04:23
Hi, can someone tell me when are we expecting the results for the mainnet shadow fork? Is there a place I can go to for following the outcome/results?

**kedos25.eth** 05:50
The transition to PoS should be on Monday and the I think the beaconchain genesis is today.

**samcm** 06:19
Beaconchain genesis in just under 6 hours 👌

**m.kalinin** 08:57
An update on the Transition test coverage, I have finished incorporating Engine API reqs into testing scenarios, https://hackmd.io/vjgC9hV_TrK1ZuftVm1rZA?view#Transition -- they worth checking now. Some of them are already marked as done cc <@!892053833121923094>

**m.kalinin** 09:01
It seems like I have also found a blind spot in the spec.

Suppose there is a chain `TB <- INV_P0 <- P1 <- P2 <- ... <- Pn`, where `TB` is a valid terminal block, `INV_P0` is an invalid payload of a transition block.
It's not that clear what EL should respond with to `newPayload(INV_P0)` call:
- `{status: INVALID, latestValidHash: TB.blockHash, validationError: errorMessage | null}` -- but `TB.blockHash` doesn't make any sense to CL
- `{status: INVALID_TERMINAL_BLOCK, latestValidHash: null, validationError: errorMessage | null}` -- but terminal block is valid, though, this effectively will invalidate the chain starting from `INV_P0` if for instance this chain was the one a node is in sync with and would like to be able to invalidate such a chain from the very beginning

This is another input to the recent `latestValidHash` discussion

**marioevz** 14:50
Will check it now, thanks 🙏

**marioevz** 14:53
We are also having a discussion on a test case that originated from the modifications to increase coverage:
- Send `fcU(A)` where payload `A` is missing, which leads client to `SYNCING` state
- Send `newPayload(B)` where `B.parentHash==A.hash`, `B` extends canonical chain because of the previous `fcU`
- Test expects `SYNCING` response from  `newPayload(B)` because of this part in the exec spec:
`{status: SYNCING, latestValidHash: null, validationError: null} if the payload extends the canonical chain and requisite data for its validation is missing`
- All clients are currently responding with `ACCEPTED` instead of `SYNCING` because the original `fcU(A)` is not cached

**Deleted User** 15:03
[attachment: unknown.png]

**Deleted User** 15:04
Gentlemen, I'd love to test this for geth2 0 but I need 32geth. I got very little goerli at the faucet for a few days. What's the better way to get goerli

**timbeiko** 16:47
<@456226577798135808> DM me your address

**funnygiulio** 21:43
hello, while running the mainnet shadow fork i noticed i am getting the following logs on prysm: ```
`[2022-04-08 23:41:00] ERROR powchain: Could not log ttd status error=empty hex string
got an unexpected error
github.com/prysmaticlabs/prysm/beacon-chain/powchain.handleRPCError
    beacon-chain/powchain/engine_client.go:215
github.com/prysmaticlabs/prysm/beacon-chain/powchain.(*Service).LatestExecutionBlock
    beacon-chain/powchain/engine_client.go:191
github.com/prysmaticlabs/prysm/beacon-chain/powchain.(*Service).logTtdStatus
    beacon-chain/powchain/check_transition_config.go:121
github.com/prysmaticlabs/prysm/beacon-chain/powchain.(*Service).checkTransitionConfiguration
    beacon-chain/powchain/check_transition_config.go:88
runtime.goexit
    GOROOT/src/runtime/asm_amd64.s:1581
``` I am using Erigon, is anyone having similar issues? or is this a known behaviour?

**funnygiulio** 21:43
EL seems to be returning an expected response

**funnygiulio** 21:44
and i have no idea what `empty hex string`mean, but i suspect the response is invalid according to prysm, even though curling it give an expected result

**funnygiulio** 21:45
but i might be wrong


### 2022-04-09

**terencechain** 01:06
Thanks for the report, I'll try it with erigon now

**terencechain** 01:07
Do you by chance for some erigon instructions to share for running mainnet shadow fork?

**funnygiulio** 01:14
honestly it is probably us i suspect, could you please say what empty hex means in that context?

**funnygiulio** 01:14
i will write some instructions

**funnygiulio** 01:18
` curl -X POST -H "Content-Type: application/json" --data '{"jsonrpc":"2.0","method":"engine_exchangeTransitionConfigurationV1","params":[{"terminalTotalDifficulty":"0x9c27d6a7f802bd24400", "terminalBlockHash": "0x0000000000000000000000000000000000000000000000000000000000000000", "terminalBlockNumber": "0x0"}],"id":67}' http://localhost:8550`

**funnygiulio** 01:18
this is what i curl

**funnygiulio** 01:18
{"jsonrpc":"2.0","id":67,"result":{"terminalTotalDifficulty":"0x9c27d6a7f802bd24400","terminalBlockHash":"0x0000000000000000000000000000000000000000000000000000000000000000","terminalBlockNumber":"0x0"}}

**funnygiulio** 01:18
this is what erigon says

**funnygiulio** 01:18
does that looks good?

**terencechain** 01:27
I'll write a unit test to make sure that passes on our end. I will report back


### 2022-04-11

**m.kalinin** 07:56
I think that in this case `ACCEPTED` is fine because there were no `newPayload(A)` as `fcu(A)` isn't linking `A` to the canonical chain because there is no `parentHash` in the `fcU` parameter set

**parithosh** 08:23
If any client has merged any important fixes that would be needed for `mainnet-shadow-fork-1`, then please ping me with the info. 

We should be on schedule to hit TTD today.

**tersec** 08:24
would be nice to get the current `kiln-dev-auth` in there. nothing critical, I guess, but it's the result of a couple rounds of merging that branch into the main release branch, so it should be more representative of things going forward

**parithosh** 08:29
Great, I think i have whatever was commited till thursday deployed. Lemme update nimbus.

**pawandhananjay** 08:35
LH has some sync related fixes in latest unstable

**johnydony** 11:13
How can I join ethereum mainet shadow forking testnet?

**johnydony** 11:16
OK. 
Please make clear. 
Can I follow this https://github.com/eth-clients/merge-testnets/tree/main/mainnet-shadow-fork-1 config to join mainnet forking testnet?

**killari.** 14:42
is there some kind of war room that public could follow for these shadow forks?

**greysonmage** 14:43
Awesome, very exciting. Any sense of whether things went more or less smoothly than expected? Think <@552133098075193354> mentioned that what we saw today could affect merge testing and rollout timing more broadly. Any thoughts whether we should expect sooner or later?

**m.kalinin** 15:11
On the Merge test coverage front. I have added checks from EIP-3675 and EIP-4399 into https://hackmd.io/vjgC9hV_TrK1ZuftVm1rZA?view#Transition section. Checks based on Consensus + Optimistic sync specs are pending -- will add them tomorrow

**marioevz** 15:35
Ah ok, I thought the `fcU` itself was enough to link _any_ payload to the canonical chain...
The test case I was trying to model here was this bit in the exec spec:
`{status: SYNCING, latestValidHash: null, validationError: null} if the payload extends the canonical chain and requisite data for its validation is missing`
Being the missing `requisite data for its validation` the entire parent payload itself...
If that is not possible, what other missing data could trigger the `SYNCING` response from `newPayload` ?

**m.kalinin** 17:55
Good question. A client may already be `SYNCING` and respond with `SYNCING` to `newPayload(P)` if `P` is a tip of the chain it's catching up with

**m.kalinin** 18:01
Not sure if it makes sense for EL to cache `fcU`, CL will send a subsequent `fcU` with a descendant of `A` and EL should re-org to it


### 2022-04-12

**aaron7674** 01:11
How can I get some goerli eth?

**fab_10** 14:45
is there any place where I can find a fresh list of enodes of EL clients on the mainnet shadow fork?

**parithosh** 20:15
did you already try the list here?
https://github.com/eth-clients/merge-testnets/tree/main/mainnet-shadow-fork-1

**robocopsgonemad** 20:46
looks like Besu and Nethermind have halted on the same block, 14,564,207.  We are still investigating.

**parithosh** 20:53
^thats merge block afaik

**robocopsgonemad** 20:59
indeed it is

**robocopsgonemad** 21:00
i'm guessing you restarted besu and nethermind at the same time

**parithosh** 21:15
Nope, I just restarted teku-besu today to enable ethstats. So it should have synced way past merge block. Lighthouse-besu has been untouched since friday/sat i think (pre merge)

Nethermind being stuck at the merge block is totally unrelated to restarts and the team is looking into it afaik

**robocopsgonemad** 21:22
thank you for doing that btw. not touching light-besu means some very helpful clues were preserved in logs


### 2022-04-13

**robocopsgonemad** 02:34
We've found 2 different issues with Besu, the first is captured here:  https://github.com/hyperledger/besu/issues/3724

**robocopsgonemad** 02:54
https://github.com/hyperledger/besu/issues/3725

**nishant0** 10:22
In the previous/current testnets, has it been tested that eth1data voting works fine after the merge across all CL clients ? The actual execution blocktime will be 12 seconds down from  about 13 right now. Reason I am asking is that we encountered some unique edge cases in one of our devnets, around eth1data voting at the merge epoch. Although in our case it was exacerbated by more extreme parameters(ex: 2 second execution block time pre-merge)

**parithosh** 10:25
We only did deposit testing up till Kiln (so no deposit test on the shadow forks yet). The deposits were onboarded as validators as expected and nothing seemed out of the ordinary. I don't think we looked into eth1data voting explicitly since everything else looked good. 

Would there be some specific test you'd suggest? Perhaps performing a deposit and checking the eth1votes on all the clients?

**nishant0** 10:30
Yes across voting periods you can basically map eth1data votes by client. This should be done with a large amount of deposits being sent, you can have this right by the merge epoch/after. From the start to the middle of the voting period, look at eth1data votes by different clients. If everything is good it should all be the same, however if there is a consistent  split in eth1data votes carried out by different clients then there might be an issue

**nishant0** 10:33
A voting period is defined as `slots_per_voting_period = slots_per_epoch * epochs_per_voting_period` . Maybe you can insert this into kurtosis, but for us in our end to end  testing, we compare votes across the same voting period ( `current_slot // slots_per_voting_period`) . There should ideally be no difference if everything is well.

**parithosh** 10:55
Okay, I'll create an issue for that. I think it should be possible to test it semi-automated with kurtosis or add it directly into it as a test.


### 2022-04-14

**tersec** 08:58
why does https://notes.ethereum.org/@launchpad/kiln#Geth still point to `merge-kiln-v2`? As far as I know, it's in Geth master since a couple of weeks with the `--kiln` flag, and `kiln-merge-v2` looks to have been abruptly abandoned almost a month ago.

**tersec** 09:00
(<@360491619402776577> please say if this isn't correct)

**parithosh** 09:06
You're right the docs are outdated, I'll update it to master in a bit.

**fab_10** 09:24
did you already try the list here

**adorable_axolotl_54784** 17:45
<@199561711278227457> Will there also be another Mainnet shadow fork next week as well or just Goerli?

**parithosh** 18:21
The plan is to have a mainnet shadow fork on the 23rd of April. Configs aren't out yet, but you can start by syncing a mainnet node already and add the new config later on.

**adorable_axolotl_54784** 18:32
Got it. Thank you.


### 2022-04-15

**robocopsgonemad** 15:59
does geths `debug_standardTraceBlockToFile` execute with the world state as of that block? I am assuming it does....

**mariusvanderwijden** 17:07
Yes

**robocopsgonemad** 23:07
Anyone know if the geth console can give me a transaction receipt in RLP? Need it to prove a receiptsRoot


### 2022-04-20

**gezero** 07:19
Hello, does anyone have the slides from yesterdays testing tools session that Mr. <@199561711278227457> was collecting on devconnect?

**parithosh** 08:19
Yup, i'll write down everything into a doc and share it here 😄

**robocopsgonemad** 13:18
Is there ANY execution client that can get the list of RLP receipts for a transaction? Trying to reconstruct a receiptsRoot hash to figure out where Besus differed

**ryanleeschneider** 17:03
I have an implementation of `debug_getTransactionReceiptRlp` for geth that I'll open a PR for.

**ryanleeschneider** 17:13
https://github.com/ethereum/go-ethereum/pull/24726


### 2022-04-21

**ryanleeschneider** 17:09
^ FWIW I closed that PR as it's returning the receipt wrapped in an RLP but that's actually incorrect for non-legacy EIP-2718 transaction types.

**tersec** 17:41
trying to run Nethermind using https://notes.ethereum.org/@launchpad/kiln#Nethermind and it's just perpetually waiting for peers; are those instructions still current?


### 2022-04-22

**marekm3498** 08:28
Hmmm it should work. I will recheck it 🙂 Do you have logs? Could you DM me?

**marioevz** 11:51
Hey <@425572898787426305> , I am updating a test where the client is getting a newPayload with a parent hash pointing to an unknown payload (`? <- P`)...

Every single EL's behavior is to send me back a `SYNCING` and, according to the spec, `SYNCING` is only returned "if the payload extends the canonical chain", therefore they are all assuming something like `Head <- ? <- P`

**tersec** 14:56
so to resolve this here, it seems like it wasn't a Nethermind issue, but a broader issue, and <@199561711278227457> fixed it

**tersec** 14:56
apropos the kiln syncing


### 2022-04-26

**gezero** 16:14
hello, does anyone have some idea how can I in some way simulate a fork/reorg scenario and how it effects execution layer (Besu in this case)

**marioevz** 16:17
The Engine API hive test suite has some re-org + merge test scenarios here: https://github.com/ethereum/hive/tree/master/simulators/ethereum/engine#engine-api-merge-tests
Is this what you are looking for ?

**gezero** 16:17
maybe, I will have a look, thank you


### 2022-04-27

**diegolosada** 16:59
Hi, is there any doc with info about the clients branch for the shadow forks config? (or are the same than the Kiln testnet?)

**mariusvanderwijden** 17:30
You can use geth master for the shadow forks, you just need to properly init the datadir


### 2022-04-30

**seamonkey82** 14:47
Hey everyone.  It's been a little while since I've posted in this channel, because it seemed less noisy for me to report client errors more directly in their respective Discord channels.  Some client teams have a specific channel for merge or kiln while others don't.  At this point, I've shared some type of merge testing feedback with all client teams, so if any of it has gotten lost in the shuffle and/or there's a more preferred channel for me to post bug reports / logs / screenshots / etc. please ping me and let me know.  Also, while I think a quick screenshot and description might be sufficient in many situations, if it's helpful for me to create a GitHub issue for anything specific, let me know and I'd be happy to do so.

**seamonkey82** 15:02
Here's a quick rundown of what appear to be the most critical flaws observed using the latest kiln/dev commits of all clients:
~~teku-nethermind: unable to sync to the head of the chain~~
nimbus-nethermind: unable to sync to the head of the chain
lighthouse-ethereumjs: In lighthouse `Syncing eth1 block cache` never proceeds beyond `initializing deposits`
lodestar-ethereumjs: lodestar tends to get out of sync leaving ethereumjs at `status=SYNCING` which never changes to `status=VALID` without a completely fresh sync
prysm (multiple EL clients): prysm often fails to re-establish communication with the EL client when the EL client is restarted (restarting prysm as well allows it to resume sync)


### 2022-05-02

**robocopsgonemad** 16:29
so this is fun... we think that Besu isn't consistently discriminating between peers on mainnet-shadowfork-3 and the previous 2 shadowforks.

**robocopsgonemad** 16:30
anyone else run into it, and is adding a required block from mainnet proper post either shadownet TTD enough to filter out?

**mariusvanderwijden** 16:32
Geth also doesn't do that, we have peers from all shadow-forks and mainnet (otherwise we wouldn't get the transactions from mainnet). In the real world, the forkid change (mergeforkblock) will disconnect the two networks

**robocopsgonemad** 16:33
yes, we are configured with a modest 25 peers right now

**robocopsgonemad** 16:35
besu favors peers with higher block height too, which we think crowded out the mnsf3 peers

**funnygiulio** 17:35
Erigon seems to have the same problem as well

**funnygiulio** 17:36
that is the reason why we suddenly have intermittent problems syncing shadow forks but have no issue on kiln

**marekm3498** 19:12
Shouldn't peers from other shadowforks disconnect shadowfork-3 because of this? cc: <@425572898787426305> 
https://github.com/ethereum/EIPs/blob/d896145678bd65d3eafd8749690c1b5228875c39/EIPS/eip-3675.md#devp2p

"Peers that keep sending these messages after the handlers have been removed SHOULD be disconnected."? 

Updated: in spec we have SHOULD which doesn't mean MUST 😉

**lukaszrozmej** 20:10
Also isn't following peers with highest block number an attack vector? I thought beacon chain should be considered source of truth and we should follow peers that are on same chain as beacon block? Otherwise it's easy to spam nodes that will say they have very high blocks and block the network.

**lukaszrozmej** 20:11
Basically beacon node and execution API is source of truth until proven wrong

**lukaszrozmej** 20:22
btw Nethermind has similar (but bit differetnt) problems, but I am currently on it, this was also why I was potentially asking about keeping block hash announcements in spec, would make a bit easier to track which peer has what

**lukaszrozmej** 20:22
but its not necessary


### 2022-05-03

**m.kalinin** 07:10
Did you mean deprecate `NewBlock` but keep `NewBlockHashes`?

**mariusvanderwijden** 07:50
I've been thinking a bit about the hive module for CL clients. 
All issues with it stem from the unidirectionality of the overall design.
It is very easy to write test cases for the EL, since we can just mock the messages coming from CL and tell the EL what to do.
We can also very easily query the state of the EL to check in which state it is.
My idea for the CL hive tester is to write a proxy (similar to what prysm uses) to introduce faults in the communication between EL and CL.
This has the drawback that we need to wait for the CL to initiate all actions and based on the action decide whether we want to introduce a fault or not.
For the CL to initiate these actions, we would need to set up a functioning network, s.th. we could screw with one of the nodes.
We might even want to mock out the network traffic to the CL (but that would be incredibly difficult and lots of work).
Another open question for me is how to check in which state the CL is. We can probably use the rest api to get the current slot etc?!
Anyway, I'll start building the proxy and a couple of test cases as a start and figure the rest of the stuff out as we go

**nishant0** 07:54
> Another open question for me is how to check in which state the CL is. We can probably use the rest api to get the current slot etc?!
You would just need the genesis data and time and from that you could derive the current slot.

**mariusvanderwijden** 07:59
Hmm I was more looking for an equivalent to head block on eth1, so "latest filled slot" somehow?

**nishant0** 08:00
ah ok

**nishant0** 08:00
for that it would have to be a rest-api call

**nishant0** 08:01
`/eth/v2/beacon/blocks/head`

**lukaszrozmej** 09:02
Yes but as its most useful only during sync and can be handled just with asking about specific block headers then it's not necessary

**m.kalinin** 09:40
I see. This kind of change would require advertising block hashes upon receiving payload from CL with additional information whether this payload has been received via gossip or not which is additional complexity


### 2022-05-04

**moon_223** 14:26
I saw mainnet shadowfork3 new TTD (48144711970238236721152)  in <#892088344438255616> . (We should be on schedule for hitting TTD around noon tomorrow. )
But I don't know noon is what time-zone's noon?

**moon_223** 14:29
is this UTC (GMT+0), right?

**mariusvanderwijden** 15:32
Cest I think

**moon_223** 16:53
Oh, I see. Thank you for answer! 👍

**philngo** 20:28
Confirmed with <@199561711278227457> 12pm CEST


### 2022-05-05

**potuz** 00:58
It would be very nice to test a multiclient, with many branches forked scenario and trigger optimistic sync by fcu to a long branch with INVALID blocks. We only recently realized that had to call recursively FCU as many times as needed until we reorg to a VALID/SYNCING head. I bet we have many more quirks like this that didn't get right, I'm assuming the same for other clients. It would be nice to know if we survive these tests. We can now try to trigger this against lighthouse in our E2E tests.

**m.kalinin** 07:42
I am curious if multiclient environment allows for any additional checks in this kind of scenarios comparing to single client env? There is a work in progress on creating EL mock (the idea on EL mock is borrowed from prysm's EL proxy) which would allow to test fully functioning CL in Hive. In particular, EL mock should allow us to test CL's behaviour when `SYNCING` turns into `INVALID + lvh`

**potuz** 09:59
Well, there are different kinds of problems that can arise, some are of the form: we receive an INVALID block, we crash. Those can be tested in a single client environment. Others are worse: we receive an INVALID block, we split the network and continue voting happily on the wrong chain. Those can only be tested in multiclient environments. In some sense these later ones we can somewhat test ourselves by having different implementations of forkchoice, but we're still more likely to have the same bug in both implementations

**m.kalinin** 10:03
When an INVALID block is received it must be rejected, and fork choice must be reverted to a state where it was before re-orging to INVALID chain if such re-org has happened. If all CLs follow this rule then there should be no split, right? Though, what if there are 3 forks, one is invalid and another two are competing and re-org after invalidation should happen to the one that wasn't canonical before 🤔

**potuz** 11:01
this is not the case, it's a little subtler than that. You can have a situation like this
```
---- A <-- B <-- C
      \
        --  D -- E
        \
          - F -- G
```
Your head was C and you received block G, switched to it with FCU and the engine returns `INVALID`, you could have gotten enough attestations so that your new head is `E` now instead of your previous `C`, so you need to run FCU again. Since there's no bound to the number of forks you can have, you need to call fcu recursively until you find a valid or syncing branch again.

**potuz** 11:02
ah yeah, now I read the last part of your message, indeed you got it right, that's the issue that we found out only in AMS

**potuz** 11:02
and I'm sure that there are plenty of quirks like these where clients may not agree on what the head is right after being forced into optimistic sync for some reason

**m.kalinin** 11:19
And given the same inputs CL clients must agree on the fork, right? This is what we'd like to have a test for

**potuz** 11:21
Yeah, I believe we're resilient enough that even if we didn't agree on head right after such a situation then we will eventually tip to the right chain. But still it would suck to get a network split because of something silly like this. There are so many edge cases with optimistic sync that can't be covered in unit tests that it would be nice to trigger them in multiclient environments

**m.kalinin** 11:30
Sorry, I might missed something, but I still don't get why multiclient env is required to find issues. If CL clients are following the protocol by re-orging to most valuable chain which IMO can be tested in a single client env then they should work well in multiclient env too.

**potuz** 11:38
You need to have other forkchoice implementations to find out what "the most valuable chain is".

**potuz** 11:38
We have had bugs that would pass all spec tests, all of our unit tests, and still we were choosing a different head than lighthouse

**m.kalinin** 13:16
I would defer it to CL-to-CL tests and would move this out of the context of the merge and optimistic sync. What is important for an optimistic sync case is whenever INVALID payload occurs CL client must discard and invalid subchain and do a re-org to the chain that it think is canonical. Wouldn't a test like "given blocks and attestations tell me what the canonical chain from these three is" find the same bugs in the fork choice without inducing optimistic sync and invalidating a payload?

**potuz** 16:16
Yes, indeed if you have a lot of coverage you can probably come up with lots of unit tests that would cover every conceivable situation. But coming up with all these is not trivial. I don't even know if there' s a spec forkchoice test  for the situation described above where you need to call fcu several times to find the right head. Running a multiclient local testnet with a bunch of forks and invalid blocks is a much more effective way of finding these issues.


### 2022-05-06

**daniellehrner** 10:44
The engine API hive test suite uses port 8551 for all calls to the engine API. But the execution engine spec only mentions port 8550. I think we should either change the hive tests to use 8550 or add 8551 to the spec, to be consistent.

**m.kalinin** 11:04
8551 - is JWT authenticated port
https://github.com/ethereum/execution-apis/blob/main/src/engine/authentication.md#jwt-specifications

The old unauthenticated 8550 port has been left open to allow for smooth migration from one to another. I think it can be removed now, i'll submit a PR

**m.kalinin** 11:20
Here we go https://github.com/ethereum/execution-apis/pull/219

**tersec** 11:31
It's useful as a debugging fallback at times, but that probably doesn't need to be in the spec.

**tersec** 11:31
Error messages when JWT authentication fails still aren't always the best.

**m.kalinin** 11:36
This debugging port (if exists) shouldn't be enabled by default as it would devalue having authentication on the default port

**tersec** 11:36
Sure, agree

**robocopsgonemad** 13:57
Are any other ELs seeing repeated stale JWT tokens from Nimbus? Besu logs are full of 
`Client sent stale token: {"accessToken":{"iat":1651747327},"iat":1651747327,"rootClaim":"accessToken"}`
and the iat is same in all of 'em

**tersec** 13:59
Nimbus doesn't ever cache this information to my knowledge/in the code I wrote to do this, so if so, that's definitely interesting

**tersec** 14:00
it uses a callback which accesses the current clock. What one might be seeing is that Nimbus tends to use a ws:// connection though

**tersec** 14:00
and ws:// only does this check once (per engine API spec)

**robocopsgonemad** 14:01
ah, perhaps it is misconfigured and speaking ws to http

**robocopsgonemad** 14:01
we don't negotiate up to ws from http

**tersec** 14:03
And, I can say that if it's the current `kiln-dev-auth` (yes, `unstable` which we'll release next supports The Merge fine, but the testnets have been using modified branches at times), I just set it to disallow `http://` web3 URLs because they caused issues that weren't per se related to anything in the merge, or Bellatrix, but are Nimbus bugs we have to fix

**tersec** 14:03
so it's definitely using `ws://` in that case

**tersec** 14:03
that's an explanation then, yes

**robocopsgonemad** 14:09
nope, it's configured right. 😦 unfortunately there is no snooper container on this host, but this feels like the auth header is being included in every ws message over the socket.

**tersec** 14:09
it's in the header though, only, and the ws:// connection should be getting set up only once?

**robocopsgonemad** 14:10
_should be_ yes

**robocopsgonemad** 14:11
if no other EL is seeing this, i'll treat it like a besu issue... maybe broken logging?

**robocopsgonemad** 14:12
because it was still working and progressing the chain

**tersec** 14:12
On the Nimbus side, I don't think that at least `DEBUG` (or even `TRACE`, but less sure) logging would catch quirks of websocket connection setup

**robocopsgonemad** 14:12
k. thx for the help!

**robocopsgonemad** 14:33
tracking here fyi https://github.com/hyperledger/besu/issues/3796

**suburbandad_** 17:54
besu has been using 8550 for json-rpc engine api and 8551 for web socket engine api.  If the authenticated json-rpc port is now 8551, what should the engine api websocket port move to?  or are we expecting the engine api to be served on the standard 8546 web socket port?

**mariusvanderwijden** 17:55
We serve ws and http on the same port

**mariusvanderwijden** 17:55
8550 unauth 8551 auth

**jgm** 18:00
Having some execution clients running WS and HTTP on the same port, and some running on different ports, is a right pain from our side of things.

**suburbandad_** 18:04
I don't think it would be a big lift for besu to serve WS and json-rpc on the same port.  Esp considering we should only expect CL to be connecting.  Is nethermind also serving both on the same port?

**jgm** 18:06
Not sure, but if geth and besu both do it one way I'd hope the others would follow along.

**m.kalinin** 19:34
Originally there were separate ports for HTTP and WS but then the decision was made to use the same port for both comm protocols because having two is redundant and was borrowed from geth which old implementation couldn't support two protocols on the same port

**jgm** 20:18
So the final goal is one port for HTTP and WS JSON-RPC, and another for just the engine and eth namespaces, a which is authenticated? That would be a lot cleaner than what we have now, is it agreed between the client teams?


### 2022-05-07

**m.kalinin** 06:49
Yes, this is the intention. And we had rough agreement of client teams either on one of the calls or in discord, or even both venues

**pk910** 12:55
Heya,
My Kiln Geth got stuck somehow yesterday morning... It's repeating the following lines in a loop in the logs:
https://pastebin.com/RzJq3G3h

Anything I should capture before restarting geth?

**m.kalinin** 13:04
It's a bad block! It may be interesting to take a look into, I'd advise you to keep it running until geth team reaches you out. What CL client are you running?
cc <@360491619402776577>

**pk910** 13:04
lighthouse

**pk910** 13:20
I'll keep it running 🙂  
Just analyzed the logs.. It first happened yesterday at 07:00:01 in the morning. But nothing more in the log around this time

**m.kalinin** 13:27
So, it got stuck to this block and isn't trying to move forward, right?

**pk910** 13:30
yes, I don't see anything higher than number=402,572  in the logs. If you can tell me the api endpoint to get the chain head i can validate via the geth api, too 😉

**m.kalinin** 13:33
You may use `GET /eth/v1/beacon/headers/head` to query your beacon node for the head

**pk910** 13:37
Giving me this:
```{
    "data": {
        "root": "0xd3d3272df0a854c8b3f397508b490a0b275db5dd0789c133cf7597885b7b22aa",
        "canonical": true,
        "header": {
            "message": {
                "slot": "402358",
                "proposer_index": "107010",
                "parent_root": "0x6d7a7915b0459f0edc586b15003dc4cd9efb0d2a56bd8257ffb2d814d629a441",
                "state_root": "0x641d3dab0f18f4a2fa5ef783904ce317b09a3056cdc2951f5b9438ab388e82f6",
                "body_root": "0xc75343414e8578bb99e8a160cc861335475127d95fa8e0a344ddeafa63305f6d"
            },
            "signature": "0x88ea6d9469e91022c306f43fb1ecc2ea71b0d5c83d31dd8e9389f7cd85ebac53a0f3e75a220be1b2c461166b83df9d6f09a167dac50b60c22a26ea3c62c1def61bb76d3cf284d243d7a8aac3ab91ac1e0d8bb4f3b9190c5c7da9e0b9a5fa5903"
        }
    }
}```

**pk910** 13:42
Could be that it's not the newest version of geth / lighthouse..  I didn't keep it up to date in the last weeks 😅
go-ethereum  (ref: refs/heads/merge-kiln-v2):  3abd590144392160264cce0c0f095c53cc1d5520    (built: 15.03.2022)
lighthouse:   (ref: refs/heads/kiln):  972354a1788bb1d8a038d7647f44b72a2a36cc22     (built: 13.03.2022)

I don't know if there was anything critical released in meantime... Maybe thats the reason for it...

**m.kalinin** 13:53
Thanks for the info, let's wait for developers to chime in

**pk910** 14:27
proposer_index is pointing to one of my own validators there, but according to the beaconchain explorer the proposer for slot 402358 was 77400  🤔

**pk910** 15:00
Hmm, seems like something went wrong earlier.  I found some more BAD BLOCKS at 06:53:36 on slot 401043 / block 402572..  
After that it looks like it was following another chain till it got stuck 7 minutes later (when it was trying to propose a block)
I've collected all logs during this time: https://pastebin.com/x3VmD4AE (it's unfortunately quite much as there are 1024 validators running :D)

**mariusvanderwijden** 15:05
<@808969530608451584> Could you do a `debug_standardTraceBadBlockToFile`of the bad blocks?

**pk910** 15:07
yea, if you tell me how? 😄  debug namespace is enabled via http api

**andrei12750755** 15:07
<#910910348922589184>

**mariusvanderwijden** 15:12
<@808969530608451584> 
```
curl -X POST -H "Content-Type: application/json" --data '{"jsonrpc":"2.0","method":"debug_standardTraceBadBlockToFile","params":["0xBlockhash"],"id":67}' http://localhost:8545
```
Just replace 0xBlockhash with the block you want to trace

**mariusvanderwijden** 15:14
Ah wait, the bad block only has one transfer in it, so tracing it doesn't really matter

**pk910** 15:14
just giving me:   {"output":"","gasUsed":"0x0","time":1944}  in the file

**mariusvanderwijden** 15:15
yeah, not really interesting 😄

**mariusvanderwijden** 15:15
No gas used inside the EVM

**pk910** 15:17
is that line related to it?
``WARN [05-06|06:53:36.109] Failed to load old bad blocks            error="leveldb: not found"``
it was printed just before the first bad block..

**mariusvanderwijden** 15:18
No, that is only because we have never stored a bad block before (and expected)

**mariusvanderwijden** 15:19
Can you leave the node running until monday? I will take a look at this then

**pk910** 15:20
Yea, sure 👍

**andrei12750755** 15:28
<#910910348922589184>

**pk910** 18:34
Hmm, I started a backup bn on another machine to get the validators up again while primary bn is stuck...
Works fine for I'd say 99.9% of the attestations/sync committee contributions, but I'm regularly reading this message from the validators:
```ERRO Unable to publish signed contributions and proofs, error: All endpoints failed http://localhost:5052/ => Unavailable(NotSynced), http://10.16.97.2:5052/ => RequestFailed(ServerIndexedMessage(IndexedErrorMessage { code: 400, message: "BAD_REQUEST: error processing contribution and proofs", failures: [Failure { index: 0, message: "Verification: AggregatorNotInCommittee { aggregator_index: 107049 }" }] })), http://localhost:5052/ => RequestFailed(ServerMessage(ErrorMessage { code: 503, message: "SERVICE_UNAVAILABLE: beacon node is syncing: head slot is 402358, current slot is 411707", stacktraces: [] })), slot: 411707, service: sync_committee```
What is that AggregatorNotInCommittee error about?  Maybe a timing issue due to latency? (backup bn is on an external machine) 
Time is in sync on both machines...

**holiman** 18:41
If you shut the node down, you can do a 'geth snapshot verify-state'. It might help pinpoint the problem

**pk910** 18:44
Primary Geth & Lighthouse BN are still up and in this stuck state. 
I'll keep them up for <@360491619402776577>

**pk910** 18:50
Running the validator client with the external bn only (without the stuck one) made the error disappear...
Maybe lighthouse still polled some information from the out of sync bn before 🤔


### 2022-05-09

**mariusvanderwijden** 09:42
<@808969530608451584> Before shutting down, could you run 
`eth.getBalance()` and `eth.getNonce()` for these accounts: `0xf97e180c050e5ab072211ad2c213eb5aee4df134, 0xa5317ba28c72ea9f6f95166d9bcf750ff3ec1364`

**mariusvanderwijden** 09:42
Then you could shutdown the node and run 
`geth snapshot verify-state`

**holiman** 09:48
not `eth.getNonce()`, but `eth.getTransactionCount()`. And also `eth.getBlock("latest")` so we know exactly where the node is at

**holiman** 09:50
```
eth.getBlock("latest")
eth.getBalance("0xf97e180c050e5ab072211ad2c213eb5aee4df134")
eth.getTransactionCount("0xf97e180c050e5ab072211ad2c213eb5aee4df134")
eth.getBalance("0xa5317ba28c72ea9f6f95166d9bcf750ff3ec1364")
eth.getTransactionCount("0xa5317ba28c72ea9f6f95166d9bcf750ff3ec1364")
eth.getBalance("0x0000000000000000000000000000000000000000")
```
Edited to add `0x00..`

**pk910** 11:57
returned values:  https://nopaste.net/zCra03czwP

**pk910** 12:01
``geth snapshot verify-state`` returns an error:
https://nopaste.net/1xY3NznvCe

**mariusvanderwijden** 12:02
could you also run `geth snapshot traverse-state`

**mariusvanderwijden** 12:02
Do you have unclean shutdowns?

**holiman** 12:03
Please do `eth.getBlock("402572", true)` also

**holiman** 12:04
So we can see which `402572` your node ended up using

**pk910** 12:06
traverse-state:
https://nopaste.net/gmxw7EGtbB

no unclean shutdowns... VM has an uptime of 80 days now... so it hasn't been restarted

**pk910** 12:06
stopped the geth node now..  shall i start it again for this?

**holiman** 12:07
Wait a minute...

**holiman** 12:09
So there is data missing, both in trie and snapshot. I'm starting to suspect that there's something wonky with the disk. But it's strange that you haven't seen  any error messages from leveldb about checksums being wrong, in that case

**holiman** 12:09
Did it ever go out of disk, by any chance?

**pk910** 12:12
Hmm, there is enough space left on the disk (64G of 300G in use).
Disk is a NVMe SSD, that is used for prater / mainnnet, too.
I don't see any issues on the prater / mainnet nodes.

**pk910** 12:13
(2x2TB NVMe SSDs on RAID 1...)

**holiman** 12:15
instead of this, you can do `geth db get 0x68000000000006248c6e`, which should spit out the hash for that header/block

**pk910** 12:16
``key 0x68000000000006248c6e: 0xe9899d34b8ac30ae0151bb55a4b73bacce72da66e04ecf6a474e7b9ac97e9bd1``

**holiman** 12:19
Funky. `0xe9899d34b8ac30ae0151bb55a4b73bacce72da66e04ecf6a474e7b9ac97e9bd1` doesn't exist on the kiln explorer, so it must have went off on some sidechain

**holiman** 12:20
In a classic PoW testnet, that's not so strange, but I'm not sure how that can happen on a merged testnet. It means some proposer(s) also rejected the `0xfe52f07bd961987f7dc8666dbd24e3056ce53e6e7787250fd9a4c2ce7ce41b3b`, no? cc <@360491619402776577>

**mariusvanderwijden** 12:23
Yeah I guess

**mariusvanderwijden** 12:24
Looks like there is a participation rate of ~ 90% on Kiln atm: https://beaconchain.kiln.themerge.dev/

**holiman** 12:27
Kiln isn't _that_ large. Is it possible for us to either download the chaindata folder (we don't need the ancient dir though), or get access to rpc which has `debug` enabled?

**pk910** 12:28
yea, sure, both is possible 😄  what do you prefer?

**pk910** 12:29
datadir/geth/chaindata  size is 1.3G

**mariusvanderwijden** 12:30
https://beaconchain.kiln.themerge.dev/block/401042

**holiman** 12:32
If it's only 1.3G, then my preferrred option would be download. How should we do it -- one of us ssh in, or can you put it on some temporary http  share?

**pk910** 12:33
I'm just packing it into a tar gz and will move it to a webserver 👍  give me a minute or two 😉

**holiman** 12:34
Thanks a lot, it's very helpful when we're able to investigate these types of error in depth! 🙏

**pk910** 12:35
Yea, sure 👍  Thats what a testnet is for - so hopefully such things don't happen on mainnet 😉

**pk910** 12:39
http://135.181.140.168/geth-datadir.tar.gz
hope there isn't anything sensitive inside 😄

**pk910** 12:42
tell me when you got it then I'll remove it from the webserver again 😉

**potuz** 12:48
Do you guys know what was the CL block that included that payload? prysm does not prune non-canonical blocks, perhaps you can grab it from such a node

**mariusvanderwijden** 12:50
https://beaconchain.kiln.themerge.dev/block/401042 this is the block that contains the canonical el block

**potuz** 12:51
I meant `0xe9899d34b8ac30ae0151bb55a4b73bacce72da66e04ecf6a474e7b9ac97e9bd1`

**holiman** 12:54
I have it

**pk910** 13:04
I have to leave again. If you need anything more from the VM just tell me I'll add it this afternoon 😉

**jgm** 13:10
Circling back to this: should I raise an issue for besu on having a single port for both JSON-RPC and WS requests, or is this being tracked elsewhere?

**suburbandad_** 17:09
It looks like <@219015859182632960> already opened an issue for us:
https://github.com/hyperledger/besu/issues/3619

**pk910** 18:24
Hmm, my geth node on goerli got stuck 3h ago, too. No error message, no crash.. It seems It's just not getting blocks anymore 😮
Maybe there's really something broken on hardware level (disk?)....

**mariusvanderwijden** 18:24
No goerli is down atm

**pk910** 18:25
aah, great 🤣

**pk910** 18:25
well not great,  but at least it wasn't me 😅😅


### 2022-05-10

**holiman** 06:48
<@808969530608451584> Some updates. The db is corrupt, but in a way which is interesting. 

https://github.com/ethereum/go-ethereum/pull/24840

And since we've got a copy of the db, we have no need for anything more from your node now.

**ohraemez** 07:22
Is the msf4 beacon chain healthy? I am getting only empty slots.

**parithosh** 07:33
No it isnt healthy at all, I messed up the setup. I was messing with some automation for generating the genesis state. I either generated the wrong validator keys or messed up adding genesis deposits. Looking into it now, worst case I'll resetup the beaconchain. We still have ~2days till TTD anyway 🙂

**holiman** 07:55
<@808969530608451584> So, judging from the errors seen in that PR I linked above, the corruptions do not look like it comes from "geth doing something wrong", but rather bitflips. So there's one more thing that would be good: if you could do a disk-check and a ram-check on the machine. I suspect that one or the other is buggy.

**pk910** 10:37
Thanks for the in depth analysis. I'll run a memory/disk check in the next days.
Needs some preparation as my prod node is on this machine, too.. 
Sorry for the extra work if it's really just a hardware issue.. Strange that it just affected this one node..

**parithosh** 10:38
I've updated the beaconchain files for msf4: https://github.com/eth-clients/merge-testnets/tree/main/mainnet-shadow-fork-4

**ohraemez** 10:42
awesome, will try again later 🙂

**.fjl** 12:32
<@&836981603216654336> Can someone help me figure out how to configure besu for the merge in hive?

**.fjl** 12:34
The hive client definitions of geth, nethermind, erigon support the engine API

**.fjl** 12:35
Besu doesn't, yet.

**.fjl** 12:36
My questions are:

- is support for the engine API merged to the main branch of besu?
- how do I turn it on, i.e. does it need any CLI flags

**daniellehrner** 12:40
I am working right now making Besu compatible with the Hive tests for the merge. We need to update the code a bit to support HTTP requests on port 8551, right now we only support websocket on this port. I was planning to open a PR once all the changes are done.

**.fjl** 12:40
ok

**.fjl** 12:41
that's good, then I don't need to look into it


### 2022-05-11

**faraz3920** 01:56
hello what is the best way to have eth2 testnet running locally on VMs for testing.

**parithosh** 07:58
You could use one of the following tools based on what you're comfortable with:
- Kurtosis, specify testnet as a json config: https://github.com/kurtosis-tech/eth2-merge-kurtosis-module
- Kubernetes Helm charts, needs a few config steps: https://github.com/skylenet/ethereum-helm-charts/
- Ansible, needs a lot of config steps: https://github.com/ethereum/consensus-deployment-ansible
- Bash script from lighthouse team, unsure of config level needed: https://github.com/sigp/lighthouse/tree/stable/scripts/local_testnet
- Bash script from nimbus team, unsure of config level needed: https://github.com/status-im/nimbus-eth2/blob/stable/scripts/launch_local_testnet.sh
- Other teams probably have such scripts too, you might need to snoop a little bit 🙂

**cexe_dev** 23:53
For those who are working with the Sepolia testnet we have launched a faucet at https://faucet.sepolia.dev/ to give you some SEP to use in your projects, faucet initially funded with donation from <@199561711278227457> and additionally replenished by our miners 🙂


### 2022-05-12

**terencechain** 04:10
I've notified that nethermind and ethereumjs will return an error when passing zeros to `safe_block_hash`. Besides the consensus spec, there's nowhere else that specifies safe block hash could be zeros before the first justification event.  Should we specify that in https://eips.ethereum.org/EIPS/eip-3675#pos-events ? <@425572898787426305>

**m.kalinin** 10:59
`safe_block_hash` isn't a part of consensus, thus, shouldn't be in the EIP. I think we may specify it in the Engine API

**terencechain** 13:52
Heads up, Prysm has https://github.com/ethereum/consensus-specs/pull/2858 in latest `develop`, If you are using latest `develop` there may be interop issues with Nethermind, ethereumjs and erigon, we have reports that they return error while we pass safe block hash as zeros. Should I build an image without 2858 for now and for the shadow fork? cc <@199561711278227457>

**parithosh** 13:54
Yes please, that would be amazing 😄

**terencechain** 14:03
Here's the image: gcr.io/prysmaticlabs/prysm/beacon-chain:revert-safe-block-hash-4c94ed

**parithosh** 14:07
thanks! we just crossed ttd so ill wait for things to stabilize before updating

**marekm3498** 14:22
<@363800010518822915> we fixed safeBlockZero hash and it worked during MSF4 🙂

**marekm3498** 14:23
so <@199561711278227457> you don't need to apply revert safe block hash for Nethermind<>Prysm

**parithosh** 14:38
ah nice! 😄

**ohraemez** 16:37
I guess this is related to my warnings in lh-erigon?

**ohraemez** 16:37
`WARN[05-12|14:01:14.257] [1/16 Headers] Non-canonical FinalizedBlockHash forkChoice="&{HeadBlockHash:0x9779376bb0644f855f584f2bfa5967d401c7d5a257cc63710e7a32a138c5c6d9 SafeBlockHash:0x9779376bb0644f855f584f2bfa5967d401c7d5a257cc63710e7a3
2a138c5c6d9 FinalizedBlockHash:0x0000000000000000000000000000000000000000000000000000000000000000}"
WARN[05-12|14:01:14.257] Served                                   conn=127.0.0.1:40920 method=engine_forkchoiceUpdatedV1 reqid=1 t=885.436µs err="finalized block is not an ancestor of head block"`

**parithosh** 21:17
hmm, could be! <@687974325072035882> could you have a look?

**funnygiulio** 21:18
where is this?

**funnygiulio** 21:18
can i get some more context?

**funnygiulio** 21:18
also wont look at it before monday, i am on break but i would like if you shared details

**matt.nelson** 23:11
Hey folks - one of the Besu engineers Daniel wrote a guide on hackmd for testing/Debugging with Besu and Docker on Hive2. We came into some config challenges with the suite, so might be useful (or if you want to help bust Besu). https://hackmd.io/oLxmO14oTpK4pHdfKUBqRg


### 2022-05-13

**marioevz** 04:22
Awesome, I see that the main change is the port to use 8550 instead of 8551, is this configurable in besu ?

**ohraemez** 05:03
This is on msf4 right after the merge. I was getting these warnings for about 20 minutes. After that it was fine.
[attachment: msf4_erigon.txt]
[attachment: msf4_lighthouse.txt]

**ohraemez** 05:11
Having said that... I am getting this warning in lighthouse once or twice per hour:

`May 13 04:54:07.773 WARN Error whilst processing payload status  error: Api { id: "http://127.0.0.1:62003/", error: Reqwest(reqwest::Error { kind: Request, url: Url { scheme: "http", cannot_be_a_base: false, username: "", password: None,
 host: Some(Ipv4(127.0.0.1)), port: Some(62003), path: "/", query: None, fragment: None }, source: TimedOut }) }, service: exec`

I did not see it on kiln.

**fab_10** 13:17
Working on Besu integration in Hive, and I have some doubts about a test  `Two Block Re-org to Lower-Height Chain` , anyone can help me?

**mariusvanderwijden** 13:26
<@892053833121923094> maybe?

**marioevz** 13:28
Sure, what’s the issue ?

**robocopsgonemad** 13:39
yes it is, we are also in the process of consolidating everything to a single engine port, which will be 8551.

**robocopsgonemad** 13:40
is anyone from Nimbus available to check out the nimbus-besu node for mnsf4? nimbus is spamming besu with the same FCU call repeatedly.

**tersec** 13:43
checking

**tersec** 13:48
```
DBG 2022-05-13 13:47:38.584+00:00 runForkChoiceUpdated: running forkchoiceUpdated headBlockRoot=4fa5e8c0 finalizedBlockRoot=00000000
DBG 2022-05-13 13:47:38.584+00:00 runForkChoiceUpdated: forkchoiceUpdated failed err="Transport is not initialised (missing a call to connect?)"
DBG 2022-05-13 13:47:44.460+00:00 runForkChoiceUpdated: running forkchoiceUpdated headBlockRoot=04bf69fe finalizedBlockRoot=00000000
DBG 2022-05-13 13:47:44.460+00:00 runForkChoiceUpdated: forkchoiceUpdated failed err="Transport is not initialised (missing a call to connect?)"
```
?

**tersec** 13:48
but it was connected until recently

**tersec** 14:00
```
DBG 2022-05-13 13:58:21.299+00:00 newPayload failed                          msg="Could not send packet because of [AsyncStreamIncompleteError]: Incomplete data sent or received"
DBG 2022-05-13 13:58:21.299+00:00 runQueueProcessingLoop: execution payload accepted or syncing executionPayloadStatus=SYNCING
```

<@827653956955406406> looking at Besu logs, I see
```
java.util.concurrent.CompletionException: org.hyperledger.besu.ethereum.eth.sync.backwardsync.BackwardSyncException: Did not receive a ...
```
repeatedly, which might be related.

Nimbus seems to have difficulty recovering from this `AsyncStreamIncompleteError`

**robocopsgonemad** 14:02
yes, it is stuck in a backwards sync and can't find a block it wants


### 2022-05-14

**redpill_tw** 15:12
anyone point me to a guide for joining ropsten merge using lighthouse / geth please?

**tokey1475** 15:59
its not ready yet but you can start by syncing a ropsten node

**cexe_dev** 23:24
Watching the merge timer on wenmerge I noticed the countdown increased 12 days since yesterday, after looking at the difficulty of blocks from after the TTD was announced in the core devs meeting and comparing to the latest blocks I see the difficulty has dropped by almost 4 billion and continues to drop, if this continues will there need to be a change to the TTD for the ropsten merge?


### 2022-05-15

**atris.** 07:48
should I also sync a consensus client? if so, with what configuration? Is there an equivalent to Ropsten for the Beacon chain? Thanks

**mariusvanderwijden** 07:51
You will eventually need to sync a consensus client, but the beaconchain for ropsten has not been set up yet


### 2022-05-18

**seamonkey82** 00:35
I now have nimbus targeting the new unified JsonRPCService in besu, but it appears that it isn't providing `eth_subscribe`?
```
WRN 2022-05-17 20:30:30.819-04:00 Eth1 chain monitoring failure, restarting  topics="eth1" err="subscribeForBlockHeaders(p.web3, blockHeaderHandler, errorHandler) failed 3 times. Last error: {\"code\":-32604,\"message\":\"Method not enabled\"}"
```
Also, the commit claims that it `Removes websocket specific configs`, but `--rpc-ws-enabled` and `--rpc-ws-port` can still be passed, which results in a lot of unhandled exceptions.

**seamonkey82** 00:56
Also, it seems I have to run besu with `--engine-jwt-enabled=false` to see any fcu messages with nimbus.  Is jwt via websocket not working on the unified port?

**tersec** 07:04
Most of those are things only someone from Besu can address, but it's possible https://github.com/hyperledger/besu/issues/3796 is related. It might be worth trying http web3 URLs again, from Nimbus. Current (last couple days) `kiln-dev-auth` re-enables http:// URLs because an httpclient assertion bug was fixed (in general, not just for merge).

**tersec** 07:06
(the issue wrt that bug is that from what I can understand, and someone who knows Besu better can certainly correct me on this, is that there's an apparent mismatch between Besu's model of the JWT token auth and ws:// connections only being set up once, thus the timestamp not changing each time there's a new request. It works for http:// setups with less connection reuse from Nimbus)

**parithosh** 09:55
Just tried the new unified port on besu, ran into the same issue as you :\

As suggested by tersec, I'll try switching nimbus to http and see if it helps

**tersec** 10:20
(also Besu complains about lack of `exchangeTransitionConfiguration` calls, so I implemented it: https://github.com/status-im/nimbus-eth2/pull/3494/commits/e48c2912774ead030c19ab2583091ffdeae1353a)

**parithosh** 10:20
<@654267572107083777> <@827653956955406406> I've switched nimbus to use http now. The additional benefit is that I can now re-add the JSON-RPC snooper into the mix and see what's being passed. 

I see `eth_getLogs` and `eth_getBlockByNumber` calls but no exchange transition :\

**parithosh** 10:21
haha, good timing 😛

**tersec** 10:27
it calls `exchangeTransitionConfiguration` when in Bellatrix fork, but regardless of merge. What's the most correct time period during which to call this, since Nimbus doesn't necessarily know whether its web3 endpoint for phase0/altair supports it?

**tersec** 10:29
https://github.com/ethereum/execution-apis/blob/v1.0.0-alpha.8/src/engine/specification.md#engine_exchangetransitionconfigurationv1 doesn't specify that I can discern

**parithosh** 10:51
^ Seems to work!

**robocopsgonemad** 12:59
existing websocket configs for non-engine apis haven't adopted this yet, so thats why `rpc-ws` is still required. `eth_subscribe` not working is unexpected though, I will look into that

**robocopsgonemad** 13:02
you are correct, and this should've been remedied at the same time we started using a single port.

**robocopsgonemad** 13:13
can you send me the configs used to start both besu and nimbus when you experienced this?

**seamonkey82** 20:11
`./besu/build/install/besu/bin/besu --data-path "/home/seamonkey/eth/kiln-nimbus-besu" --network=kiln --rpc-http-enabled=true --rpc-http-host="0.0.0.0" --rpc-http-cors-origins="*" --host-allowlist="*" --engine-host-allowlist="*" --engine-jwt-enabled=true --Xmerge-support=true --engine-jwt-secret=/tmp/jwtsecret --p2p-port 13469 --rpc-http-port=8579 --p2p-host "1.2.3.4" --engine-rpc-port=8581 --data-storage-format=BONSAI --engine-rpc-enabled`

`nimbus-eth2/build/nimbus_beacon_node --network=. --web3-url=ws://127.0.0.1:8581 --log-level=INFO --bootstrap-file=bootstrap_nodes.txt --terminal-total-difficulty-override=20000000000000 --data-dir=/home/seamonkey/eth/kiln-nimbus-besu --bootstrap-node=enr:-Iq4QMCTfIMXnow27baRUb35Q8iiFHSIDBJh6hQM5Axohhf4b6Kr_cOCu0htQ5WvVqKvFgY28893DHAg8gnBAXsAVqmGAX53x8JggmlkgnY0gmlwhLKAlv6Jc2VjcDI1NmsxoQK6S-Cii_KmfFdUJL2TANL3ksaKUnNXvTCv1tLwXs0QgIN1ZHCCIyk --nat=extip:1.2.3.4 --tcp-port=13470 --udp-port=13470 --graffiti="nimbus-besu seamonkey.tech" --rest --rest-port=9092 --suggested-fee-recipient="0xA721da3d06813E764E94A23E377cC3E1729fCFD5" --jwt-secret=/tmp/jwtsecret`

To be clear, there are no errors saying auth failed.  besu just doesn't seem to be seeing any updates coming from nimbus.
[attachment: unknown.png]

**seamonkey82** 20:19
Switching nimbus from ws to http allows it to sync *and* gets rid of the `Method not found` for `eth_subscribe`.

**robocopsgonemad** 21:36
thx!


### 2022-05-19

**marioevz** 21:39
I'm currently adding Nimbus to hive and I am hitting an issue where the network config cannot have this config:
```
ALTAIR_FORK_EPOCH: 0
BELLATRIX_FORK_EPOCH: 0
```
because we get this error:
`State from database does not match network, check --network parameter genesis=61911d09:0 tail=61911d09:0 headRef=61911d09:0 stateFork="(previous_version: 02000000, current_version: 02000000, epoch: 0)" configFork="(previous_version: 01000000, current_version: 02000000, epoch: 0)"`
If we change the config to:
```
ALTAIR_FORK_EPOCH: 1
BELLATRIX_FORK_EPOCH: 2
```
the error goes away. Is this a known issue?


### 2022-05-20

**seamonkey82** 00:29
I didn't notice it until now since the beacon explorer has been behind, but despite its errors, lighthouse-ethereumjs successfully proposed its first block on Kiln six days ago.
https://beaconchain.kiln.themerge.dev/block/455799

**seamonkey82** 00:33
That means all 25 possible client pairs have successfully proposed blocks on Kiln now. 🚀

**seamonkey82** 00:40
Build failed for the latest besu commit. (40a6ca2c082f79d69b89965a1b54e82df71ebaee)
```
> Task :ethereum:referencetests:validateReferenceTestSubmodule FAILED

FAILURE: Build failed with an exception.

* Where:
Build file '/home/seamonkey/Downloads/merge-testnets/kiln/besu/ethereum/referencetests/build.gradle' line: 61

* What went wrong:
Execution failed for task ':ethereum:referencetests:validateReferenceTestSubmodule'.
```

**seamonkey82** 00:51
`git submodule update` fixed it

**seamonkey82** 00:52
I had nimbus crash on me after stopping the EL client (erigon in this case).

**seamonkey82** 00:52
[attachment: message.txt]

**seamonkey82** 00:59
Same thing just happened when I stopped nethermind as well.

**marekm3498** 07:02
We have known issue on restart, we're working on it 😉

**tersec** 07:04
well this is also a Nimbus issue, I know what's happening here, it's an engine API call I just added and it doesn't check for some correctness conditions like the other calls do

**gnark.** 07:33
Hi all I'm currently testing the merge  I'm following this tuto https://github.com/remyroy/ethstaker/blob/main/merge-devnet.md to run a node
All went good until this moment :

**gnark.** 07:34
[attachment: unknown.png]

**gnark.** 07:34
I'm on ubuntu running in wsl2

**tersec** 07:47
https://github.com/status-im/nimbus-eth2/pull/3494/commits/7bd4f050ba5d1894328d8fbd59472fd21ba06497 should fix it

**tersec** 08:12
well, if it's operating off an existing database and you're changing those parameters underneath it, that's going to confuse it, yes (same as if you tried to change from mainnet to kiln or vice versa using the same database)

**parithosh** 08:24
Didnt we have the issue in amphora that nimbus couldn't start from a merge genesis state and needed phase0->altair sequentially? Perhaps the same issue is hit when you set both to happen at once? No idea if that's still applicable or if it's fixed

**tersec** 08:31
Aspects of that have been fixed since Amphora, but I experimented with running Nimbus's local testnet with that `FORK_EPOCH` configuration, and it hit:
```
nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(509) init
Error: unhandled exception: Invalid baked-in state: SSZ BeaconState: object dynamic portion starts at invalid offset [AssertionError]
```
because it's trying to read in a phase0 genesis when it thinks it's in Bellatrix. Even just setting `ALTAIR_FORK_EPOCH` to 0 caused this issue.

So the code is generally capable of this, but we haven't set it up fully to work well in that configuration. I'll poke at it in `kiln-dev-auth`

**tersec** 08:54
`ALTAIR_FORK_EPOCH == BELLATRIX_FORK_EPOCH == 1` seems to work fine (and it should), too

**atris.** 13:35
Hi, does anyone have a static node for Ropsten EL? I have a lot of trouble finding peers, 5 if I'm lucky.

**fab_10** 14:03
<@892053833121923094> I have a question on the Hive test  *Transition to a Chain with Invalid Terminal Block, Lower Configured Total Difficulty*

**daniellehrner** 16:52
Does anybody know ho we can include Besu in the tests on the hive2 tests website?

https://hivetests2.ethdevops.io/

**marioevz** 16:52
<@194432762315407360> can help out with this

**.fjl** 18:30
I will add it soon

**.fjl** 18:31
Wanted to redeploy today but some other things had priority


### 2022-05-21

**marioevz** 00:12
Added a PR to add nimbus beacon and validator clients to hive: https://github.com/ethereum/hive/pull/550
Could someone from the nimbus team take a look please? I'm using `kiln-dev-auth` branch for this...
I'm using Marius' EL mock simulator and it seems to be working fine so far...

**tersec** 08:45
looks fine -- added a review, but nothing critical. `unstable` does support the merge now, but for merge testing, we're still suggesting `kiln-dev-auth`, so that's a reasonable choice, indeed.

**tersec** 13:59
goerli shadowfork 4 beaconchain explorer behind
[attachment: 2022-05-21-155739_946x1048_scrot.png]

**tersec** 14:00
unless the chain has just stopped?

**devs_sf3644** 16:17
Not sure if this is the right channel to mention this, I would like to help a little bit with the new Sepolia testnet so I have setup a faucet where developers can request funds, https://sepoliafaucet.net/, I am hoping there might be some people here that are willing to help the community and can send any extra Sepolia you have to 0xB2A8E24a90E5B5F7f4CBD26D350B83674652D65e

**atris.** 17:14
How big is the Kiln testnet rn?

**mariusvanderwijden** 17:18
Couple of gigs at most, kinda depends on your cl client. Geth uses <10gb afair

**atris.** 17:18
thanks


### 2022-05-22

**seamonkey82** 00:53
```
28G    ./kiln-prysm-nethermind
15G    ./kiln-lighthouse-ethereumjs
13G    ./kiln-prysm-geth
13G    ./kiln-lodestar-ethereumjs
13G    ./kiln-lighthouse-geth
12G    ./kiln-prysm-ethereumjs
12G    ./kiln-lodestar-nethermind
11G    ./kiln-lighthouse-besu
10G    ./kiln-lighthouse-erigon
9.6G    ./kiln-lodestar-erigon
9.6G    ./kiln-lodestar-besu
9.5G    ./kiln-lodestar-geth
9.1G    ./kiln-nimbus-ethereumjs
9.0G    ./kiln-lighthouse-nethermind
8.8G    ./kiln-teku-ethereumjs
8.3G    ./kiln-prysm-besu
8.1G    ./kiln-prysm-erigon
6.2G    ./kiln-nimbus-besu
5.7G    ./kiln-nimbus-erigon
5.3G    ./kiln-nimbus-nethermind
5.1G    ./kiln-nimbus-geth
4.7G    ./kiln-teku-besu
4.6G    ./kiln-teku-erigon
4.3G    ./kiln-teku-nethermind
4.0G    ./kiln-teku-geth
```
prysm-nethermind is running a slasher and the slasher db is 17GB.

**aadhiddengem** 12:00
any mint website where For One transaction in Kiln ...?

**potuz** 13:50
<@474451342094499868> I'm wondering are you running regularly with `--dev` on the prysm nodes? have you noticed any difference without it?

**seamonkey82** 13:55
Yes I added `--dev` to all nodes and haven't noticed any differences.

**potuz** 13:56
probably good to test also without it since any consensus problem will arise without that flag. We will be running Ropsten without that flag.

**seamonkey82** 14:00
Maybe set it off for three client pairs and on for the other two, or should I periodically test with all on then all off?  Is it likely that it would cause a conflict in one client pair but not another?

**potuz** 14:06
Oh that would be perfect. Testing different pairs with different flags should be more than fine. Those flags would affect forkchoice and hashing mostly. If you lots of bad votes on one pair and not the other then it may point to a difference in the implementations

**seamonkey82** 14:19
It sounds like periodically switching all clients to use or not use `--dev` (maybe once a week) would be the easiest way to ensure that all pairs get tested under both conditions.

**seamonkey82** 14:21
By the way, if you ever want to see what flags I'm currently using, I try to keep the publicly shared version of my tmuxinator config up to date with what I'm actually running.
https://seamonkey.tech/kiln/kiln.yml (ethfinance:1337802)

**goodman326** 14:54
how to get test ETH on the Kiln network ?

**seamonkey82** 14:55
http://kiln-faucet.pk-net.net/

**potuz** 15:21
Out of curiosity has anyone continue mining on pow kiln?


### 2022-05-23

**sirfan7676** 04:12
how to solve
[attachment: unknown.png]

**dcbuilder** 22:05
can anyone give me 40 kiln eth to dcbuilder.eth (0x642C7F7040C656d633A9267284B338FF41051541)

**atris.** 22:12
^ please help my fren out, we're setting up a validator on kiln <:ethpurple:898538253202915368>

**burnttoastytoes** 22:16
I have had two tries at the faucet fail. Most recent one is “replacement transaction underpriced,” which through a search seems like it thinks I’m trying to replace the previous claim, which also failed. Any way for me to manually tweak gas and nonce on the claim operation here, or do I need to just keep trying?

**samcm** 22:31
sent!

**samcm** 22:31
I can send you some Kiln ETH if you send me an address 🙏

**dcbuilder** 22:41
thank you so much

**burnttoastytoes** 23:08
Thanks! I had 33 ETH ready which would let me run some transactions and set up a validator node, but it errored out. I'll try once more and if not please send a bit over to 0x028cB7Ecf91256b90A15d7aeEDcb514C06C59dFf

**samcm** 23:09
Sent! 😄

**burnttoastytoes** 23:11
hey thank you!


### 2022-05-24

**pk910** 04:08
It's working again.
There was an error in the queue due to the high activity at the moment... 
I'm working on improving the queue logic to handle such errors in future 🙂

**bruderbuck** 14:08
if someone needs some kiln test eth let me know I still have some

**bruderbuck** 14:57
sent

**seamonkey82** 15:10
Latest nethermind commit (f36c767fb1cb990c7237008ceca458d0814b022c) broke things.
```
2022-05-24 10:34:23.6289|Failed to initialize plugin Merge by Nethermind Nethermind.Serialization.Rlp.RlpException: Unexpected prefix of 185 when decoding Keccak at position 1 in the message of length 32 starting with b91812b620b0807a5106fc3c2d0450f54aad0ba7992638ac5265350e0499249f
   at Nethermind.Serialization.Rlp.RlpStream.DecodeKeccak() in /home/seamonkey/Downloads/merge-testnets/kiln/nethermind/src/Nethermind/Nethermind.Serialization.Rlp/RlpStream.cs:line 695
   at Nethermind.Merge.Plugin.PoSSwitcher.LoadHashFromDb(Int32 key) in /home/seamonkey/Downloads/merge-testnets/kiln/nethermind/src/Nethermind/Nethermind.Merge.Plugin/PoSSwitcher.cs:line 291
   at Nethermind.Merge.Plugin.PoSSwitcher.LoadFinalizedBlockHash() in /home/seamonkey/Downloads/merge-testnets/kiln/nethermind/src/Nethermind/Nethermind.Merge.Plugin/PoSSwitcher.cs:line 127
   at Nethermind.Merge.Plugin.PoSSwitcher.Initialize() in /home/seamonkey/Downloads/merge-testnets/kiln/nethermind/src/Nethermind/Nethermind.Merge.Plugin/PoSSwitcher.cs:line 92
   at Nethermind.Merge.Plugin.PoSSwitcher..ctor(IMergeConfig mergeConfig, ISyncConfig syncConfig, IDb metadataDb, IBlockTree blockTree, ISpecProvider specProvider, IBlockCacheService blockCacheService, ILogManager logManager) in /home/seamonkey/Downloads/merge-testnets/kiln/nethermind/src/Nethermind/Nethermind.Merge.Plugin/PoSSwitcher.cs:line 86
   at Nethermind.Merge.Plugin.MergePlugin.Init(INethermindApi nethermindApi) in /home/seamonkey/Downloads/merge-testnets/kiln/nethermind/src/Nethermind/Nethermind.Merge.Plugin/MergePlugin.cs:line 77
   at Nethermind.Init.Steps.InitializePlugins.Execute(CancellationToken cancellationToken) in /home/seamonkey/Downloads/merge-testnets/kiln/nethermind/src/Nethermind/Nethermind.Init/Steps/InitializePlugins.cs:line 48
```

**marekm3498** 15:52
woow nice 😄 thanks a lot! fixed

**marioevz** 17:22
Hey Folks, heads up we are adding tests for `safe` and `finalized` on `eth_getBlockByNumber` in the JSON-RPC on the test engine hive suite on this PR: https://github.com/ethereum/hive/pull/552

**mariusvanderwijden** 17:34
Ah we don't have `safe` implemented yet 😄

**marioevz** 17:35
the `finalized` test works like a charm though 👍

**marekm3498** 18:25
cool, we implemented safe and finalized 🙂

**marioevz** 18:37
both tests passing without issues 💯

**tersec** 18:44
<@892053833121923094> my initial step towards enabling the (0, 0) ALTAIR/BELLATRIX fork epoch configuration you described a few days ago is https://github.com/status-im/nimbus-eth2/pull/3649 (not yet merged), but after investigating some anomalies with it, created https://github.com/ethereum/consensus-specs/issues/2902 as well.

It looks like especially in the context of something like Hive, the point of which is to be exacting and pedantic about the protocols, `ALTAIR_FORK_EPOCH == BELLATRIX_FORK_EPOCH` probably is too fragile in general, so maybe worth focusing more after all on the `ALTAIR_FORK_EPOCH == BELLATRIX_FORK_EPOCH == 0` case specifically.

**marioevz** 18:57
Yes this is the normal configuration in hive for EL clients too: set all fork block numbers 0 to speed up the tests.

I think if we can focus on that specific case on the CLs too, it would be valuable even if only for testing purposes...

**tersec** 18:59
Testingwise, for Nimbus we deliberately have it run through all the forks (it runs a local testnet as part of CI) to help ensure that older forks, as well as fork transitions themselves, don't regress, but I do agree that minimizing wasted time here is valuable.

**dcbuilder** 20:01
anyone know who is ddosing kiln?
[attachment: Screen_Shot_2022-05-24_at_22.01.14.png]

**timbeiko** 20:06
Is this the number of transactions on the network?

**dcbuilder** 20:06
yes

**dcbuilder** 20:07
https://explorer.kiln.themerge.dev/

**marioevz** 20:07
might have to do something with the NFT airdrop promised last week to kiln testers?

**dcbuilder** 20:07
someone took the testing the merge moto personally

**0xsileo** 20:09
Yeah but there's still time so why now ?

**dcbuilder** 20:13
idk, I've noticed it as I ran my script twice

**dcbuilder** 20:13
but the bulk of the txs happened yesterday and the day before

**dcbuilder** 20:14
I only submitted about 50 tx so far

**dcbuilder** 20:14
not 100k


### 2022-05-25

**ryanleeschneider** 00:30
Has anyone tried overriding the TTD on ropsten?  I know it's weird to do so now w/o the beacon chain even launched yet, but I just tried overriding to upcoming TTD and geth seems to get a bit confused.  In this case I'm using a geth/teku pair.  I overrode the TTD on both to be about 5 blocks in the future.  At first everything looked ok, but after a couple seconds or so geth started spamming "Legacy sync reached merge threshold" at a rate of about 100 logs per second (!).

Not sure if this is a corner case since the ropsten beacon chain hasn't even launched yet but figured I'd mention it.

I can provide logs if needed but so far I've been able to reproduce the issue twice.

**ajsutton** 00:34
I'm running a geth and besu from before they had the TTD embedded so I'm using the override and it seems to be working (not getting any complaints about configuration mismatch with Teku anymore).

**ajsutton** 00:35
And I'm not getting those logs from geth.

**ryanleeschneider** 00:37
Sorry I to be clear I used the override to set TTD to an _arbitrary_ TTD a couple blocks in the future from now, that's when the issue started (when the TTD was reached).  I wanted to make sure the override option actually worked in case we need to hotfix our nodes at the last minute, so used a test value just to be able to confirm the effect.

**ajsutton** 00:39
oh, did the CL have the same low override or just geth? I'd expect it to complain if it had reached TTD and the CL wasn't taking over.

**ryanleeschneider** 00:42
Ya they both had the same TTD.  Explaining future events that happened in the past is hard.  Basically at the time current total difficulty was X.  I overrode the TTD to X + (5 * latest.diffulty) on both and restarted them.  After 5 blocks geth logged "Local chain is post-merge, waiting for beacon client sync switch-over.." as expected, but then a couple seconds later it started logging the "Legacy sync reached merge threshold" message at a rate of about 100/s.  I left it running for a minute or two just to see what would happen but it didn't look to be "recovering".

Afterwards I remove the TTD override and restarted both and everything is back to normal now, so it's not a "fatal" error.

**ryanleeschneider** 00:42
(aside: I can confirm both TTDs matched, previous testing showed that if for some reason the two TTDs mismatch the configuration exchange RPC does a very good job at complaining loudly. 🙂. )

**ryanleeschneider** 00:46
Looks like that line is logged in two spots in geth's downloader, that makes me think that geth reverted to "syncing" maybe that's what happens if the CL doesn't offer something after the merge?  With the ropsten beacon chain not even started yet I wouldn't be surprised if teku isn't in a good state to handle the engine API flow.  Anyways just mentioned it as potential test case since the results were interesting.

**ryanleeschneider** 00:47
I'll definitely try it again next week after the ropsten beacon chain starts.

**ajsutton** 00:56
Yeah it's possible Geth is still getting PoW blocks and not getting anything from the CL because it isn't proposing blocks so the transition block never occurs.  But I'm really speculating here. Would be interesting to hear from the Geth folk.

**noizxxx** 03:15
Oh hey, Just setting up everything sorry I'm late. Anyone run a validator in a VM?

**mariusvanderwijden** 04:56
Is your node fully synced? I'll take a look into reducing the amount of logs

**mariusvanderwijden** 05:44
Which syncmode do you use? Looking at the code the logs should stop after a while (it's only logged on header and block requests that we send before the transition afaict)

**fab_10** 07:41
<@892053833121923094> opening a thread about the test *Invalid Ancestor Chain Re-Org, Invalid StateRoot, Invalid P1', Reveal using newPayload*

**seamonkey82** 15:29
[attachment: message.txt]

**seamonkey82** 15:35
lighthouse-besu
````
2022-05-25 11:33:16.795-04:00 | vert.x-worker-thread-2 | ERROR | JsonRpcExecutorHandler | Error streaming JSON-RPC response
io.netty.channel.StacklessClosedChannelException
        at io.netty.channel.AbstractChannel$AbstractUnsafe.write(Object, ChannelPromise)(Unknown Source)
```
```
May 25 15:33:15.126 ERRO Error fetching block for peer           error: ExecutionLayerErrorPayloadReconstruction(ExecutionBlockHash(0xf51971b2c3320ed5329354bee48e516359d0c77cfbff0abf26c691c6a5bda5ef), EngineErrors([Offline { id: "http://127.0.0.1:8572/" }, Offline { id: "http://127.0.0.1:8572/" }])), block_root: 0x8379dfbf0323df1153fbe4f2772d2e83dfe20ef846023302ef1a2cf7281a017e
```

**ryanleeschneider** 16:46
this was a full sync/archive node.  It was also using a master version from a couple days ago, I'll try again w/ 1.10.18 now that it's released.

**dcbuilder** 17:30
It's my first time running a node. I have just finished syncing Erigon on Kiln and I have Lighthouse saying that I have no synced execution engine. I think I have a networking issue, can anyone help, please?

**tokey1475** 17:43
https://discord.gg/DUsCucGv is a great server for help getting setup


### 2022-05-26

**daithi9055** 06:46
since the TTD for kilnet has been reached, I no longer need to sync geth (execution layer) with prysm. I should be able to just sync prysm on its own?
(datadir got corrupted, so need to start again)

**chris2_2_2** 06:49
I believe you need to maintain sync for both.

**daithi9055** 06:49
👍

**chris2_2_2** 06:50
Best place to ask is probably the eth staker discord or go eth discords

**0xsileo** 08:07
Hey guys, I made my 32 eth deposit 30+ hours ago and it's still not active in the beaconchain, (the status is "pending"), is this expected behaviour ?

**0xsileo** 09:09
this is what I have.
[attachment: unknown.png]

**0xsadcat** 09:46
Yes, there's still several days worth of pending deposits.

**0xsileo** 09:55
thanks for the info, is there a place where I can see my position in the queue ?


### 2022-05-27

**sleepless3077** 09:03
hi i got this error how to solve?
[attachment: unknown.png]

**atris.** 09:07
Hi, anyone have a static Ropsten node that I could connect to? Having trouble finding peers. Thanks!

**sleepless3077** 10:33
now i got this error while run make in lighthouse 😵
[attachment: unknown.png]
[attachment: unknown.png]

**raphael1234** 10:36
I would guess installing libclang-dev with your linux' packet manager should solve that

**sleepless3077** 10:41
it solved !! Thanks

**sleepless3077** 10:54
another error <:crazycry:932693133546889216>
[attachment: unknown.png]

**pawandhananjay** 10:56
are you using the unstable branch or the https://github.com/sigp/lighthouse/releases/tag/v2.3.0-rc.0 release (assuming you want to run ropsten)

**mariusvanderwijden** 10:58
The issue is "address already in use", do you use the same port for different software?

**sleepless3077** 10:58
yes i use this version

**sleepless3077** 10:58
i will try reboot vm

**seamonkey82** 15:10
I migrated all of my kiln testing to a new machine and after building the latest versions of the clients and attempting to run, all of my nethermind instances were claiming db corruption, so I cleared them and started sync from scratch.  Now they're all returning
```
:{"code":-32601,"message":"Method engine_newPayloadV1 is not supported"}
```

**hoshimgg** 15:16
Are you using geth? This happened to me on ETH1 as well.

**pi118** 15:33
kiln

**marekm3498** 16:53
Do you have logs maybe? Please DM me if you have them. We fixed one issue on restarts recently. This error message means that you don't have Merge.Plugin.dll in your plugins folder 

git clone --recursive -b kiln https://github.com/NethermindEth/nethermind.git
cd nethermind/src/Nethermind
dotnet build Nethermind.sln -c Release
cd Nethermind.Runner
dotnet run -c Release -- --config kiln --JsonRpc.Host=0.0.0.0 --JsonRpc.JwtSecretFile=/tmp/jwtsecret

with these steps (don't use no-build) you should have Merge.Plugin in your plugins folder

**seamonkey82** 17:30
I was still carrying over `--no-build` on all instances from my previous machine.  That fixed it.  Thank you!

**suburbandad_** 22:06
FYI, Besu 22.4.2 is released with the updated ropsten TTD configs:
https://github.com/hyperledger/besu/releases/tag/22.4.2


### 2022-05-28

**jc6763** 07:16
Doublechecking is kiln chainid 1337802 ?

**samcm** 07:36
Yup 👍

**jc6763** 07:38
Thx. Any chance u have kiln eth? Faucets tried a number and not working :/

**samcm** 07:42
Yup! What address and how much?

**jc6763** 10:09
Rpc.kiln.themerge.dev i think the —rpc.txfeecap needs to be set to zero; otherwise default is too low

**seamonkey82** 22:44
teku-nethermind

**seamonkey82** 22:45
[attachment: message.txt]


### 2022-05-29

**jc6763** 00:21
Any other kiln rpc except Rpc.kiln.themerge.dev ?

**taka3750** 02:40
<@84562395988508672> Hi can I get 35 kiln ETH for setting up validator?

**samcm** 04:32
samcm2715 Hi can I get 35 kiln ETH for

**seamonkey82** 14:59
Both teku-nethermind and prysm-nethermind seem to be stuck repeating
```
2022-05-29 10:56:58.8031|Syncing previously downloaded blocks from DB (partial offline mode until it finishes)
```
[attachment: unknown.png]
[attachment: unknown.png]

**seamonkey82** 15:47
(I just ended up doing a fresh sync on both)


### 2022-05-30

**seamonkey82** 03:18
What's going on here?
```
➜  lodestar git:(master) ✗ ./lodestar beacon --rootDir="$HOME/eth/kiln-lodestar-geth" --paramsFile="../config.yaml" --genesisStateFile="../genesis.ssz"  --eth1.enabled=true --execution.urls="http://127.0.0.1:8552" --network.connectToDiscv5Bootnodes --network.discv5.enabled=true --jwt-secret="/tmp/jwtsecret" --network.discv5.bootEnrs="enr:-Iq4QMCTfIMXnow27baRUb35Q8iiFHSIDBJh6hQM5Axohhf4b6Kr_cOCu0htQ5WvVqKvFgY28893DHAg8gnBAXsAVqmGAX53x8JggmlkgnY0gmlwhLKAlv6Jc2VjcDI1NmsxoQK6S-Cii_KmfFdUJL2TANL3ksaKUnNXvTCv1tLwXs0QgIN1ZHCCIyk" --port 13442 --enr.ip "1.2.3.4" --enr.tcp 13442 --enr.udp 13442 --eth1.depositContractDeployBlock 0 --eth1.providerUrls="http://127.0.0.1:8546"
 ✖ Error: string encoded ENR must start with 'enr:'
    at Function.decodeTxt (/home/seamonkey/Downloads/merge-testnets/kiln/lodestar/node_modules/@chainsafe/discv5/lib/enr/enr.js:92:19)
    at readEnr (file:///home/seamonkey/Downloads/merge-testnets/kiln/lodestar/packages/cli/src/config/enr.ts:28:14)
    at persistOptionsAndConfig (file:///home/seamonkey/Downloads/merge-testnets/kiln/lodestar/packages/cli/src/cmds/init/handler.ts:93:17)
    at Object.beaconHandler [as handler] (file:///home/seamonkey/Downloads/merge-testnets/kiln/lodestar/packages/cli/src/cmds/beacon/handler.ts:23:3)
```

**seamonkey82** 03:18
It *does* start with `enr:`

**vintageavocado** 03:54
<@474451342094499868> if you didn't figure it out already; judging by a glance at the code its not really complaining about the bootEnrs argument, but rather trying to load an enr string from a file, you might have  a file called "enr" in your rootdir with something unexpected?

**seamonkey82** 04:35
https://github.com/ChainSafe/lodestar/issues/4082


### 2022-05-31

**pi118** 03:37
Why didn't the transfer work? Is it dead?

**pi118** 03:37
[attachment: IMG_1586.png]

**tersec** 13:59
are there the usual monitoring tools up for Ropsten? (blockcha.in, transaction explorer, etc)

**jgm** 14:10
For the execution side there is https://ropsten.etherscan.io/

Consensus side there is https://beaconchain.ropsten.ethdevops.io/ and I believe a more official explorer coming soon.

**ryanleeschneider** 20:15
^ looks like that beaconchain instance is pointing to goerli.etherscan for eth1 block data: https://beaconchain.ropsten.ethdevops.io/block/8763 --> https://goerli.etherscan.io/block/0x46deeb7f5b67f1d431d8af93891625a0fb713a5b0f8cf738777649a2e4351ee3

**ryanleeschneider** 20:16
I mean in the UI, not that it's configured for the wrong EL or anything like that.

**parithosh** 20:34
its just a temp beaconchain instance, the real one will come out this week 🙂

**azurefa1c0n** 20:42
<@199561711278227457> can you say a word about how msf6 went? hope there were no major issues 🙂

**mariusvanderwijden** 21:07
Yep everything looks pretty good, some small issues with besu wrt peering (but they recovered) and erigon had some problems

**azurefa1c0n** 21:10
awesome, thanks Marius and everyone who did their part 🙂

**mariusvanderwijden** 21:12
I didn't do anything for MSF6, Pari is the genius behind all this!

**parithosh** 21:15
😄 
Yea sorry, they got too routine to make writeups about 😄 

Like Marius said, just some small issues we'd still need sorted out. Mainly relating to some proposals timing out and including 0 tx's (but still proposing) + some issues with certain erigon-cl combinations. 

In general the network is finalizing, healthy participation rates and proposals.

**pa7x1** 21:24
Thanks for the write up!

**tersec** 21:36
I have liked seeing Nimbus-Besu and Nimbus-Erigon come online as validators the last couple of these shadow forks


### 2022-06-01

**seamonkey82** 03:46
Curious what branches are being used for nimbus-besu, as ws doesn't seem to work, and http is still disabled on `kiln-dev-auth`.

**parithosh** 07:38
Im using the latest nimbus release(recommended for ropsten) + http

**.r1c4rd0** 12:33
Hi, I successfully create a test node validador on https://kiln.launchpad.ethereum.org/en/, but now I can't see my node, it says I don´t have enought eth to become a validador, how can I proceed to see my node validator again?

**.r1c4rd0** 12:34
It said "No validators found for your connected wallet"

**ocl2255** 16:13
"The last ETH1 deposit was made 6 days ago, it will take around 16-24 hours until your deposit is processed by the beacon chain." apologies if this is the wrong channel but how do I solve this? (Seems like my kiln validator will never leave pending). 😂

**potuz** 19:30
is kiln also suffering from eth1 data voting issues? timing wouldn't be a case here

**jgm** 19:35
It's only just started a new voting period, but that seems to be largely converging on the same block:

```
Slot: 592048
Voting period: 289
Incumbent: block 0xd822282eac951935909a8145d236c3c0f5c23616a3b5292a972e44b85db0c4f9, deposit count 15034
Slots through period: 176
Votes this period: 144
  block 0x22d01cc26c90df91955a334ebfcb5f26d9ded76759119c0f053f990ceb9528e6, deposit count 15045: 101 votes
  block 0x0000000000000000000000000000000000000000000000000000000000000000, deposit count 0: 39 votes
  block 0xd822282eac951935909a8145d236c3c0f5c23616a3b5292a972e44b85db0c4f9, deposit count 15034: 4 votes
```

**potuz** 19:36
hmm, then probably your validator is already active <@844721154458386432> ?

**potuz** 19:36
or there is a queue?

**potuz** 19:37
yeah there's like 1200 validators pending <@844721154458386432>

**potuz** 19:37
Thanks <@144468805697929216>

**parithosh** 20:40
Don't rely purely on the explorer, does it say pending even when you query a node directly?

**ocl2255** 21:00
Im not familiar on how to query a node directly. Do you have a guide by any chance?

**ocl2255** 21:02
A Queue exists but it may be the explorer because I have two other nodes (three total) that are all pending. All a day apart. I might need to find out how to do it manually without the explorer. // I also see that it was deposited to eth 2 but the status is pending. That may mean that it’s up but I’m not sure.


### 2022-06-02

**manunlp** 14:47
Hi, reposting here 🙂
https://discord.com/channels/595666850260713488/595701053161209866/981927541554184273

**manunlp** 14:47
(Original message on Consensus Layer / testnets)


### 2022-06-03

**remyroy** 22:26
I'll be running Ropsten clients during the merge. Is there some good dashboards I can run to show that everything went well with the merge? This might also be for a live call on YouTube.


### 2022-06-04

**samcm** 01:46
Metrics

**mlp_v65n6** 04:16
Does anyone know if one of these URLs should not be running?  This one has data on ropsten https://beaconchain.ropsten.ethdevops.io/validators/eth1deposits but this one does not: https://ropsten.beaconcha.in/validators/eth1deposits  - i got linked to the second one from Ethereum staking launchpad Ropsten version but it appears to be broken... I had discovered the first one which is working elsewhere

**mlp_v65n6** 04:19
I have a validator (Prysm) waiting to enter Ropsten - getting message: INFO validator: Waiting for deposit to be observed by beacon node pubKey=<my key here> status=UNKNOWN_STATUS - Deposit is recognized on Eth1 side and my EL and CL beacon node running fine... Does anyone know how long it is taking for Validators to be admitted onto Ropsten?  Is there a long queue?

**nishant0** 04:19
When did you deposit ?

**nishant0** 04:20
It takes a while for the deposit to be voted in

**mlp_v65n6** 04:23
not too long ago 🙂 46 minutes per the txn on ropsten etherscan.

**mlp_v65n6** 04:24
I had heard on consensus layer call a couple days ago something about voting problems on ropsten and new validators maybe not getting in - hopefully that is resolved now (?)

**nishant0** 04:27
Ah

**nishant0** 04:27
Yeah you need to wait a while then

**0xsileo** 11:19
Hi all, I made my deposit 10days ago, is it normal that my validator is not active yet ?
[attachment: Screenshot_20220604-131646_Brave.jpg]

**potuz** 11:33
No, this is not normal, there's zero pending queue currently. Is this for mainnet? Apologies, thought I was in Prysm's server, if this is for Ropsten it may well be that is pending 🙂

**0xsileo** 11:34
No, for the kiln testnet sorry I didn't specify

**Deleted User** 12:47
you can check your activation status here and see if your balance is increasing: https://kiln.beaconstate.info/eth/v1/beacon/states/head/validators/0xb845da40d85057d417bec20157fa780f9359d6e6b71eb7a1d38a9e03d5ba56fbb81482f39639cf38c4cb3c2e9af3c948 the kiln beaconchain explorer is not showing this correctly atm

**0xsileo** 13:50
Oh nice, looks like my balance is >32ETH so it should be active ! Thank you

**seamonkey82** 18:24
<@360491619402776577> https://hackmd.io/ngKLqVvvTTGZLj1bGPuCoA can be updated now that TTD has been announced. `50000000000000000`

**mariusvanderwijden** 18:28
Done, thanks for the reminder!

**seamonkey82** 21:32
Missing receipt in nethermind on ropsten
```
2022-06-04 17:30:51.4048|Error when handling ID 436, eth_getLogs({
  "address": [
    "0x6f22ffbc56eff051aecf839396dd1ed9ad6bba9d"
  ],
  "fromBlock": "0xbc1c8c",
  "toBlock": "0xbc1c8c",
  "topics": null
}) | {"jsonrpc":"2.0","error":{"code":-32001,"message":"Receipt not available for 'From' block '12328076'."},"id":436}
```

**seamonkey82** 22:20
It appears to have resolved itself on its own when left to run.


### 2022-06-05

**butta** 06:36
we'll look into it

**seamonkey82** 14:41
Might want to get rid of this at the top as well.
```
Note: the current value of 50000000000000000 will be changed on June 3, 2022 to a TTD expected to be hit around June 8, 2022.
```

**seamonkey82** 17:51
Let's go!
https://seamonkey.tech/ropsten/ropsten_validators.html

**schone_wizard** 19:47
can someone spare some ropsten ETH so I can set a validator up please?

**mlp_v65n6** 20:10
DM me an address and I can send some to you...

**schone_wizard** 20:51
when creating keys manually with ethdo, does ropsten not require a forkversion since its permissionless?

**potuz** 21:31
https://github.com/eth-clients/merge-testnets/tree/main/ropsten-beacon-chain `GENESIS_FORK_VERSION: 0x80000069`

**0xsileo** 21:37
Do you know where I can find documentation for this api ?

**sproul** 21:53
https://ethereum.github.io/beacon-APIs/

**sproul** 21:53
I don’t know if all endpoints are supported by that site, I believe <@648121539887366144> is the creator

**schone_wizard** 23:34
is TTD staying 50000000000000000 ?

**potuz** 23:59
Yeah it is, <@199561711278227457> you may want to update the eth-clients repo


### 2022-06-06

**seamonkey82** 03:24
Now I'm seeing this repeatedly with a slightly later block.  Anyone else run into this?
```
2022-06-05 23:21:11.1482|Error when handling ID 1719, eth_getLogs({
  "topics": [
    "0x649bbc62d0e31342afea4e5cd82d4049e7e1ee912fc0889aa790803be39038c5"
  ],
  "fromBlock": "0xbc2781",
  "toBlock": "0xbc2781",
  "address": [
    "0x6f22fFbC56eFF051aECF839396DD1eD9aD6BBA9D"
  ]
}) | {"jsonrpc":"2.0","error":{"code":-32001,"message":"Receipt not available for 'From' block '12330881'."},"id":1719}
```

**marekm3498** 07:01
Our team is working on it 😉 I've noticed it too

**asdacap** 07:09
What do you mean by "slightly later block" later than head? Or recent head?

**lukaszrozmej** 07:37
Hi, do you have earlier logs? This logs show the error happening but I would like to see if the block 12329283 was processed or synced correctly

**schone_wizard** 09:05
is ropsten lookback for eth1 vote data 2048 blocks as well? or is it higher than that?

**sproul** 09:12
it’s 2048 x 14 seconds, which on Ropsten is usually less than 2048 blocks

**potuz** 10:39
hi, where do I find a block explorer for ropsten? ropsten.beaconcha.in does not find any block

**potuz** 10:40
hmmm, weird it now started working

**seamonkey82** 11:12
The `'From'` block referenced by the error was a slightly higher number on the second attempt to sync. (12328076 and 12330881)

**seamonkey82** 11:16
Not at the moment, but I could sync again with logging enabled later today.

**schone_wizard** 17:04
in that case i am a bit lost as to why my validator hasn't been activated

**schone_wizard** 17:05
now its been over 2048 blocks and i'm still showing pending

**mlp_v65n6** 18:25
This works:  https://beaconchain.ropsten.ethdevops.io/

**mlp_v65n6** 18:26
Mine validator took about 20 hours to activate on Ropsten... not sure if normal or not but that's what it took

**schone_wizard** 18:43
thanks! im at 21 hours and my validator seems weird it just kinda stuck not doing anything

**stevencook** 19:13
if you submitted your deposits 21 hours ago, it should definitely be live by now

**stevencook** 19:14
if you dm me your validator public key, i'll verify for you as well

**stevencook** 19:14
you should be able to see it here by now too: https://ropsten.beaconcha.in/

**schone_wizard** 19:22
here is where it says pending

**mlp_v65n6** 19:25
Id say hang in there a bit longer... Ropsten said it can take up to 24 hours 🙂

**schone_wizard** 19:27
that i shall 🙂 thanks!

**stevencook** 19:41
<@489217181104734219> i see the block that was voted on the last round had 959 deposits and was block # 12332179

**stevencook** 19:42
you missed this block just barely, so you will be in the current vote that completes at 12:30am UTC

**stevencook** 19:43
your validator will probably switch to active 15-30 minutes after that, so in about 5 hours from now

**stevencook** 19:44
```
votes  percent  block_hash_value
464    74.95    0x1a6b6e0bcb9cd9e8777fb6fe043e27c4866996cb6ab1a2f4f6c80cd541610ed9[973]
103    16.63    0x735b5b275b1a90d3778cd4b69166fda4a42c4d7ae01cfaed22c312033e005225[959]
42     6.785    0x8d04a33929b2d62e7c2da35b5addb4f941a03ff18c507ed38107bf618a9ea457[972]
5      .8077    empty[0]
5      .8077    0x8d04a33929b2d62e7c2da35b5addb4f941a03ff18c507ed38107bf618a9ea457[405]
```

**stevencook** 19:44
high confidence the first block in that list will pas and your deposit will activate

**seamonkey82** 20:05
Here's a full log.
https://seamonkey.tech/ropsten/ropsten-teku-nethermind.nethermind.log

**schone_wizard** 20:20
thanks <@860004003902259231> i was looking for some eth1 data!

**schone_wizard** 20:20
much much appreciated

**zkfloof** 22:28
anyone want to shoot me 32 ETH to test the ropsten merge? no luck with the faucets

**timbeiko** 22:33
<@387536747476549632> dm me your address

**stevencook** 22:43
whomever is mining (heavy miner that is) now must be getting 3-5000 eth/hour

**stevencook** 22:48
looks like it stopped

**stevencook** 22:50
```
| 12336957 | 15:43:01 |   3s ⏱ |   0% |    0 ⛽ |  0.00 🔥︁ |    0 txn | 4180 Mh | 44384 TTD |  1ms |
| 12336958 | 15:43:03 |   2s ⏱ |   1% |    0 ⛽ |  0.00 🔥︁ |    9 txn | 4183 Mh | 44384 TTD |  2ms |
| 12336959 | 15:43:09 |   6s ⏱ |   8% |    0 ⛽ |  0.00 🔥︁ |   40 txn | 4186 Mh | 44384 TTD |  2ms |
| 12336960 | 15:43:09 |   0s ⏱ |   2% |    0 ⛽ |  0.00 🔥︁ |   17 txn | 4189 Mh | 44384 TTD |  1ms |
| 12336961 | 15:43:13 |   4s ⏱ |  21% |    0 ⛽ |  0.00 🔥︁ |  151 txn | 4193 Mh | 44384 TTD |  3ms |
| 12336962 | 15:43:14 |   1s ⏱ |   3% |    0 ⛽ |  0.00 🔥︁ |   21 txn | 4196 Mh | 44384 TTD |  2ms |
| 12336963 | 15:43:32 |  18s ⏱ |  69% |    0 ⛽ |  0.00 🔥︁ |  464 txn | 4199 Mh | 44384 TTD |  9ms |
| 12336964 | 15:43:35 |   3s ⏱ |   0% |    0 ⛽ |  0.00 🔥︁ |    1 txn | 4198 Mh | 44384 TTD |  1ms |
| 12336965 | 15:43:36 |   1s ⏱ |   0% |    0 ⛽ |  0.00 🔥︁ |    3 txn | 4202 Mh | 44384 TTD |  1ms |
| 12336966 | 15:43:44 |   8s ⏱ |   1% |    0 ⛽ |  0.00 🔥︁ |    7 txn | 4205 Mh | 44384 TTD |  1ms |
| 12336967 | 15:43:48 |   4s ⏱ |   0% |    0 ⛽ |  0.00 🔥︁ |    6 txn | 4208 Mh | 44384 TTD |  1ms |
| 12336968 | 15:43:52 |   4s ⏱ |   3% |    0 ⛽ |  0.00 🔥︁ |    5 txn | 4211 Mh | 44384 TTD |  1ms |
| 12336969 | 15:43:54 |   2s ⏱ |   0% |    0 ⛽ |  0.00 🔥︁ |    2 txn | 4215 Mh | 44385 TTD |  1ms |
| 12336970 | 15:45:52 | 118s ⏱ |  10% |    0 ⛽ |  0.00 🔥︁ |   29 txn | 4218 Mh | 44385 TTD |  2ms |
| 12336971 | 15:46:44 |  52s ⏱ |  47% |    0 ⛽ |  0.00 🔥︁ |   25 txn | 4194 Mh | 44385 TTD |  2ms |
| 12336972 | 15:48:08 |  84s ⏱ |   9% |    0 ⛽ |  0.00 🔥︁ |   26 txn | 4187 Mh | 44385 TTD |  2ms |
| 12336973 | 15:49:18 |  70s ⏱ |  23% |    0 ⛽ |  0.00 🔥︁ |   20 txn | 4172 Mh | 44385 TTD |  2ms |
```

**zkfloof** 23:46
sent dm!


### 2022-06-07

**kommstar** 05:16
Could I get some as well? 0x1316369e3f9f5de573a95ac3703dd941f47fe118

**seamonkey82** 05:20
https://ropsten.etherscan.io/tx/0x8785d1a508393811bd8e4c1ef3d88febdd2916387b981410b69e507d48ff56ca

**yorickdowne** 10:21
Just a quickie and not to clutter this Discord: ethstaker faucet works as of yesterday. Does require BrightID verification. The issues with BrightID were resolved and we have users successfully requesting funds from the faucet. It's a couple hoops to jump through, most notably the BrightID Meet Zoom call first, but that only needs to be done once and it's the only way we could protect the faucet from bots

**fab_10** 14:27
anyone from <@&595681804422479873> that can help me with a question on Nimbus?

**timbeiko** 14:38
Also, Paradigm's faucet should work!

**tersec** 14:38
sure, maybe not right now, going to leave for a bit, but if you ask, I'll respond when I get back

**robocopsgonemad** 17:05
does anyone have a moment to explain to me why the blocks on mnsf6 are so empty? According to https://explorer.mainnetshadowfork6.ethdevops.io/blocks there are a many empty blocks, and very few that are even half full.  Are we just decaying from mainnet, and running low on valid transactions?

**parithosh** 17:25
^ probably just decaying from mainnet. from last few attempts, we get about ~4-5 days of good testing and then it deteriorates fast.

**funnygiulio** 20:09
For whoever is running a ropsten validator with Erigon, please update to the latest Alpha, a critical bug in block proposing has been patched

**funnygiulio** 20:10
you may get slashed because of it

**0xfornax** 20:27
Big supporter of the merge, but hope you guys can think of a way to fix how we get ether on testnets after they're merged. So far I could just turn on a miner and get as much as needed without needing to explain why. Now that mining on ropsten is almost gone I have to do all kinds of things that the faucet lords tell me, give read access to my twitter, verify on bright id, come back every day to get a 0.1 eth dripped. It is a terrible experience for devs!

**stevencook** 20:50
maybe the current mining that is getting us to the merge can all go into a decent faucet with at least 50k eth by the time merge happens

**ajsutton** 21:23
How could the EL get you slashed? (Assuming Erigon isn't a super majority client)

**funnygiulio** 21:27
give you incorrect state root

**funnygiulio** 21:27
is it not a slashing condition?

**funnygiulio** 21:27
you would broadcast an invalid payload

**ajsutton** 21:30
You don't get slashed for being wrong - only for being malicious.  Specifically only three things can get you slashed: signing two different blocks for the same slot, signing two different attestations from the same epoch or signing two attestations where the source and target surround each other.

**funnygiulio** 21:32
ah okay

**yorickdowne** 23:54
The worry appears to be that multiple ELs have the same bug, together comprising a supermajority, but not all do. Muxers would be one way to protect against that.


### 2022-06-08

**potuz** 00:45
whaaat???

**potuz** 00:46
ahhh now I read the rest...

**potuz** 00:47
how can a supermajority client get you slashed?

**potuz** 00:48
I can see being deadlocked because of it... but not slashed somehow

**ajsutton** 00:50
By itself it doesn't but if a super majority justifies an invalid chain and attests to it, then you can't return to the correct chain without creating a surrounding vote. So you're either getting slashed or leak just as much. Some will get into the exit queue early and escape but there will be a huge loss to get the correct chain finalizing.  Same as with a super majority CL.

**potuz** 00:53
ahh ok, for a little bit I thought there was a slashing I couldn't understand.

**marekm3498** 12:03
Ok, we found and resolved this problem too. It was problem with eth_getLogs and empty blocks. We returned {"jsonrpc":"2.0","error":{"code":-32001,"message":"Receipt not available for 'From' block '12330881'."},"id":1719} for an empty block incorrectly. We merged fix to master and added it to docker image: nethermindeth/nethermind:ropsten We plan to release the fix soon.

**schone_wizard** 13:58
is there some kind of a watching together on youtube?

**seamonkey82** 13:59
https://www.youtube.com/watch?v=2OfRuKSPjjw

**fab_10** 16:52
Hi <@&595681771690000403> we are seeing a lot of these warnings `Jun-08 16:49:35.693[SYNC]             warn: Pruned 1 pending blocks from UnknownBlockSync` on our Besu-Lodestar combo on Ropsten, something to worry about?

**g11tech** 16:56
these warnings are pretty harmless if the client is synced and moving forward, the only downside is we might be penalizing peers

**g11tech** 16:57
we are looking into the issue why we are seemingly retrying the same block segment to sync

**fab_10** 17:03
currently everything seems fine, tnx

**seamonkey82** 20:23
Only ~~two~~ three issues I'm observing across all 20 client pairs at the moment are:
prysm-erigon
```
Unable to process past deposit contract logs: Could not process deposit log: received incorrect merkle index: wanted 0 but got 356
```
All lodestar instance throwing `Pruned 1 pending blocks` message referenced above

teku-erigon
erigon stalled syncing pre-merge and needed to be restarted

**parithosh** 20:48
hmm, i see this in my prysm-erigon:
```
time="2022-06-08 20:44:49" level=debug msg="Could not get an up to date eth1 header" error="eth1 head is more than 20m0s behind from current wall clock time" prefix=powchain
```
But it seems to still propose fine, might be a logging issue. 

My teku-erigon seems fine, its still at head and following the chain as expected. I guess it could be related to the pre-merge stall you saw. 

As 11crygpt said, I see lodestar downscoring peers and having fewer of them. But no other consequence of the log message you posted.

I'm extremely glad that you had all the client pairs running, its suuuuper useful to cross check if its an isolated config issue or not. Thanks for your work!

**seamonkey82** 21:04
Reposting this link once more, since I updated it to point at the (more) permanent ropsten beacon explorer.  I also re-added the client pairs for the custom validator names.
https://seamonkey.tech/ropsten/ropsten_validators.html

**robocopsgonemad** 21:29
when I look at this slot https://ropsten.beaconcha.in/block/66572 I see it has 30 transactions. however, when i click on the link to the block it takes me to one with only 22 transactions and is about 12 hours older https://ropsten.etherscan.io/block/0xe1e3298b43c02bc89b46e8f88a712d6e04d05ec5dfef47d69b964ff8253f71e9 .

**m.kalinin** 21:31
You seem to use a link to a block from Eth1Data section

**m.kalinin** 21:32
This is a proposer vote for Eth1Data, not an EL block that is associated with the beacon block

**robocopsgonemad** 21:33
ahhhhh thx mikhail

**seamonkey82** 23:20
Any info on the cause of this post-merge re-org?
```
Jun 08 21:36:53.200 WARN Beacon chain re-org                     reorg_distance: 4, new_slot: 66784, new_head: 0x0695c62b558436d8660d14c9e1f4c4d12ea81a20a0b8873eba61459e739e62b3, new_head_parent: 0xb3a736c47bff6656cc5bf9cb862479438070b7f2147747d5d0454d24e2605011, previous_slot: 66783, previous_head: 0x16f7dc28b3b2060b1d2ff9a4c602783ae5a5048733546e360726552c241022aa, service: beacon
```


### 2022-06-09

**urban.cowboy** 00:28
How bad is that ^

**yorickdowne** 14:26
We won't know until cause of the reorg is known, and from there the suggested remedy.

**terencechain** 22:57
Seems cosmetic and I have opened an issue


### 2022-06-10

**seamonkey82** 00:32
Looks like I've got the only block proposals so far with lodestar-erigon.  One pre-merge and one post-merge.
https://ropsten.beaconcha.in/blocks?q=lodestar-erigon

**seamonkey82** 22:35
[attachment: message.txt]

**mariusvanderwijden** 22:38
Which block was that and on which nw?

**seamonkey82** 23:07
Oops, chopped that line off.  Actually, this is periodically happening with multiple blocks.  Here are the slot numbers referenced. 80281, 80321, 80360, 80398, 80438, 80477, 80516, 80555, 80593, 80632, 80671, 80709, 80749, 80788, 80827, 80865, 80904, 80943, 80982, 81017, 81021, 81060, 81099, 81138, 81177, 81606.

**seamonkey82** 23:07
ropsten

**seamonkey82** 23:08
I see this error in erigon.
```
EROR[06-10|19:01:12.221] Staged Sync                              err="[5/16 Senders] retireBlocksInSingleBackgroundThread: [5/16 Senders Prune] retire blocks last error: DumpBlocks: DumpTxs: incorrect tx count: 1126739, expected from snapshots: 18446744073457132003, fromBlock=12300000, toBlock=12400000"
WARN[06-10|19:01:12.221] NewPayload                               err="[5/16 Senders] retireBlocksInSingleBackgroundThread: [5/16 Senders Prune] retire blocks last error: DumpBlocks: DumpTxs: incorrect tx count: 1126739, expected from snapshots: 18446744073457132003, fromBlock=12300000, toBlock=12400000"
WARN[06-10|19:01:12.221] Served                                   conn=192.168.0.2:40244 method=engine_newPayloadV1 reqid=6710 t=2.061731ms err="[5/16 Senders] retireBlocksInSingleBackgroundThread: [5/16 Senders Prune] retire blocks last error: DumpBlocks: DumpTxs: incorrect tx count: 1126739, expected from snapshots: 18446744073457132003, fromBlock=12300000, toBlock=12400000"
```

**seamonkey82** 23:53
I've noticed that with prysm-besu, nimbus-besu, and lodestar-besu, I regularly see 
```
WARN  | EngineExchangeTransitionConfiguration | not called in 120 seconds, consensus client may not be connected
```
whereas I don't see this with lighthouse-besu or teku-besu.  However, this doesn't appear to have any noticeable impact on validator performance.  Should the threshold for this warning be increased, or should the relevant CL clients be calling `EngineExchangeTransitionConfiguration` more frequently?


### 2022-06-11

**ajsutton** 02:38
Is this after the merge has completed?  Originally Teku stopped calling engine_transitionConfiguration once the merge was done as we were calling other methods that gave a better indication of things being setup right, but we had to change that and keep calling because besu would produce these warnings and even if besu was changed, there's no way to know if the EL was past the merge block yet or not so we could get these warnings again at unexpected times.  It may just be that other CLs are still stopping at the merge point.  Either way it's not a big deal if you can see things working fine otherwise - the config check is only useful prior to the merge as a sanity check.

**seamonkey82** 02:50
This is post-merge on ropsten.

**ajsutton** 03:04
I'd bet the CLs just stopped checking the config then as it's not really useful (except to make that warning not show up).


### 2022-06-12

**urban.cowboy** 06:09
Is there a list of known issues revealed by ropsten merge?

**ryg9705** 08:41
<@178407200048414721> This is probably the best list: https://twitter.com/dannyryan/status/1534928763057631232

**0xblacktemplar** 09:41
hey everyone, whats the best way to get 32 Sep in the Sepolia testnet to be ready for testing the upcoming merge? The faucets I know only hand out small amounts, is the only way mining myself?

**rufusg.** 10:58
Pretty sure sepolia won’t have a public beacon chain

**rufusg.** 10:58
Use prater/goerli instead

**chris2_2_2** 11:41
Message Tim and ask

**timbeiko** 17:00
This. Goerli is the place to test, or Ropsten which is already post merge

**seamonkey82** 20:03
I generally avoid using docker unless I have to, but today I tried the Hive2 engine tests for the first time, and damn, that is an incredibly streamlined process for client testing.  👍

**seamonkey82** 20:20
One very minor recommendation on the WebUI.
https://github.com/ethereum/hive/issues/565


### 2022-06-14

**tersec** 08:31
https://ropsten.beaconcha.in/blocks 12 hours behind

**butta** 11:22
thanks, geth node got stuck without any logs..

**butta** 11:22
catching up now

**butta** 11:26
https://gist.githubusercontent.com/guybrush/11cca5655fd0efb75d54de92ced24c2f/raw/b7a344ae90ce65f3616cd508c32e57892e630d28/gistfile1.txt

**butta** 11:26
geth logs if it helps

**mariusvanderwijden** 11:31
Looks like you have a bunch of unclean shutdowns, last one at 
`WARN [06-14|11:18:27.809] Unclean shutdown detected                booted=2022-06-13T20:16:02+0000 age=15h2m25s`
Which is roughly around the time that the logs stop

**mariusvanderwijden** 11:31
Are you running in docker?

**ppf.** 12:52
yes we run in docker

**ppf.** 12:55
https://gist.github.com/guybrush/20488bea6a69b5a170306327b917e626

**yorickdowne** 17:58
Give it 3m stop grace. 1m can be borderline

**seamonkey82** 22:10
Fee Recipient isn't being reported correctly on the ropsten beacon explorer.
https://ropsten.beaconcha.in/block/106754
https://ropsten.etherscan.io/block/12391666

**timbeiko** 22:14
cc: <@97774605351010304>


### 2022-06-15

**ppf.** 07:02
but still, the node is kind of stuck it seems

**ppf.** 07:02
without restarting

**butta** 10:16
<https://beaconchain.kiln.themerge.dev/>

**butta** 10:16
<@199561711278227457>  are you possibly running into the same issue?

**butta** 10:17
because the explorer is stuck as well

**parithosh** 10:25
Uhh the kiln issue is probably unrelated, but I'll tag <@131476523050860545> for that one

**pkkresearch** 13:22
Did anyone put out an analysis of why this reorg happened on Ropsten after the merge?

**daniellehrner** 13:28
I have a doubt about the Hive test `ForkchoiceUpdated Invalid Payload Attributes`. I think it is not correct.

The part of the spec that is tested states:
> Client software MUST ensure that payloadAttributes.timestamp is greater than timestamp of a block referenced by forkchoiceState.headBlockHash. If this condition isn't held client software MUST respond with -38003: Invalid payload attributes and MUST NOT begin a payload build process. In such an event, the forkchoiceState update MUST NOT be rolled back.

My doubt is about the last part:

> forkchoiceState update MUST NOT be rolled back.

So even though we return an error we have to apply the forkchoice update, meaning updating  headBlockHash and finalizedBlockHash, to the new values that were sent by the request. In the test it seems we don't have to apply this update and only should return the error.

**daniellehrner** 13:28
For example in Hive we have the following values for `engine_forkchoiceUpdatedV1` with an invalid payload:
```
INFO (ForkchoiceUpdated Invalid Payload Attributes): Sending EngineForkchoiceUpdatedV1 (Syncing=%!s(bool=false)) with invalid payload attributes
>> (ef558d2f) {"jsonrpc":"2.0","id":1,"method":"engine_forkchoiceUpdatedV1","params":[{"headBlockHash":"0xfdc2e9aa78716a8402e207c888bcf85a2b212b9055171c3216d17debcb7b006f","safeBlockHash":"0xfdc2e9aa78716a8402e207c888bcf85a2b212b9055171c3216d17debcb7b006f","finalizedBlockHash":"0xfdc2e9aa78716a8402e207c888bcf85a2b212b9055171c3216d17debcb7b006f"},{"timestamp":"0x0","prevRandao":"0x0000000000000000000000000000000000000000000000000000000000000000","suggestedFeeRecipient":"0x0000000000000000000000000000000000000000"}]}
<< (ef558d2f) {
  "jsonrpc" : "2.0",
  "id" : 1,
  "error" : {
    "code" : -38003,
    "message" : "Invalid payload attributes"
  }
}
```

The test above  is according to the spec and correct, but afterwards the test tries to call `engine_forkchoiceUpdatedV1` again and expects VALID as result with:
```
>> (ef558d2f) {"jsonrpc":"2.0","id":25,"method":"engine_forkchoiceUpdatedV1","params":[{"headBlockHash":"0xfdc2e9aa78716a8402e207c888bcf85a2b212b9055171c3216d17debcb7b006f","safeBlockHash":"0xf7d279f60f52a25047ee0f2b3749387021cc8d52334bc438ed05c64df0b610e0","finalizedBlockHash":"0xb54a47b2ee11a6e3e0d637b1ad11b5b067ec050c397bbe6420beea6733b08e0f"},null]}
<< (ef558d2f) {
  "jsonrpc" : "2.0",
  "id" : 25,
  "result" : {
    "payloadStatus" : {
      "status" : "INVALID",
      "latestValidHash" : "0xfdc2e9aa78716a8402e207c888bcf85a2b212b9055171c3216d17debcb7b006f",
      "validationError" : "new finalized block 0xb54a47b2ee11a6e3e0d637b1ad11b5b067ec050c397bbe6420beea6733b08e0f is not a descendant of current finalized block 0xfdc2e9aa78716a8402e207c888bcf85a2b212b9055171c3216d17debcb7b006f"
    },
    "payloadId" : null
  }
}
```

**daniellehrner** 13:28
In Besu this fails because, we have applied the forkchoice update from the first call and have set finalizedBlockHash to `0xfdc2e9aa78716a8402e207c888bcf85a2b212b9055171c3216d17debcb7b006f`. But in the second call finalizedBlockHash is supposed to be `0xb54a47b2ee11a6e3e0d637b1ad11b5b067ec050c397bbe6420beea6733b08e0f` instead, which only can be successful if the forkchoice update  from the first call is rolled back.

Is my understanding correct that the test is incorrect? Or do we have to change the behavior in Besu?

**m.kalinin** 13:50
Invalid Payload Attributes Test

**seamonkey82** 14:54
Not that I've seen.

**m.kalinin** 14:57
do you have more details on it? was it something that everyone has experienced?

**yorickdowne** 15:10
It’s been seen by multiple people. I saw it and lighthouse team confirmed it

**tersec** 15:29
running geth on ropsten and it reported, eventually
> INFO [06-15|15:24:07.432] Legacy sync reached merge threshold      number=12,350,713 hash=4e8451..5809f6 td=50,001,647,293,494,169 ttd=50,000,000,000,000,000

which disagrees with https://ropsten.etherscan.io/block/12350713 -- is this expected?

**mariusvanderwijden** 15:31
Yes there might be sibling blocks to the terminal block with higher ttd (which will be prefered by the EL) once you connect your CL to geth we will reorg to the correct block

**seamonkey82** 15:44
Lots of errors in nethermind with lodestar now.
[attachment: ropsten-lodestar-nethermind.nethermind.log]

**philngo** 21:59
Thanks for the heads up, it seems like they've all stopped attesting after epoch 3,427. Will get the team to investigate.


### 2022-06-16

**seamonkey82** 13:14
I did a resync of nethermind and it's fine now.

**seamonkey82** 15:19
I'm a little late sharing this out, but until recently this was all spread across three separate machines until I could acquire enough NVMe storage to accommodate ropsten.  Here's my tmuxinator config for ropsten.
https://seamonkey.tech/ropsten/ropsten.yml


### 2022-06-18

**robocopsgonemad** 19:37
is anyone running a public beaconchain explorer for sepolia anywhere?


### 2022-06-19

**jed1559** 03:49
https://discord.com/channels/595666850260713488/692062809701482577/987266641735872512

**tersec** 15:08
Attempting to sync just with Geth on Ropsten (for this test, no CL involved, fresh sync, default sync mode) and it seems to have stopped at 
> > eth.getBlockByNumber(12350647).totalDifficulty
> > eth.getBlockByNumber(12350648)
> null
where `0xb170ba09b382a8 == 49945015206773416`, less than the TTD. Enabling `debug.verbosity(4)` in Geth logs, it's looping around
```
DEBUG[06-19|15:07:21.362] Recalculated msgrate QoS values          proto=eth  rtt=2s           confidence=1.000 ttl=6s            next=2022-06-19T15:07:23+0000
DEBUG[06-19|15:07:22.681] Revalidated node                         b=10 id=a3d5a2a64af3d395 checks=41
DEBUG[06-19|15:07:24.641] Fetching batch of headers                id=18a0fa1213676f63 conn=dyndial count=192  fromnum=12,350,711 skip=0   reverse=false
DEBUG[06-19|15:07:24.641] Recalculated msgrate QoS values          proto=eth  rtt=2s           confidence=1.000 ttl=6s            next=2022-06-19T15:07:26+0000
DEBUG[06-19|15:07:27.920] Fetching batch of headers                id=18a0fa1213676f63 conn=dyndial count=192  fromnum=12,350,711 skip=0   reverse=false
DEBUG[06-19|15:07:27.921] Recalculated msgrate QoS values          proto=eth  rtt=2s           confidence=1.000 ttl=6s            next=2022-06-19T15:07:29+0000
DEBUG[06-19|15:07:29.872] Revalidated node                         b=16 id=6498b680504e0005 checks=16
DEBUG[06-19|15:07:31.199] Fetching batch of headers                id=18a0fa1213676f63 conn=dyndial count=192  fromnum=12,350,711 skip=0   reverse=false
DEBUG[06-19|15:07:31.199] Recalculated msgrate QoS values          proto=eth  rtt=2s           confidence=1.000 ttl=6s            next=2022-06-19T15:07:33+0000
```

**tersec** 15:14
12350647 is https://ropsten.etherscan.io/block/0x72540e8e4ba9a75caf03ca9dfed46fcfc79fd7032e2989689ccd66ad8e84949d and it agrees with the TD there -- the next block, https://ropsten.etherscan.io/block/12350648 has a TD of  49,945,888,810,944,779, also less than TTD, so I'm not sure why it stopped at 12350647

**tersec** 15:17
> > eth.getBlockByNumber('latest').number
> "0x0"

**robocopsgonemad** 15:20
saw that, but sepolia.beaconcha.in doesn't exist yet

**tersec** 17:06
Also, I have some Geth logs from <@219015859182632960> which contain a lot of
> Failed to clean stale beacon headers     err="filled header below beacon header tail: 12348671 < 12348672"

regarding which the comments say
```go
    // If the filled header is below the linked subchain, something's
    // corrupted internally. Report and error and refuse to do anything.
    if number < s.progress.Subchains[0].Tail {
        return fmt.Errorf("filled header below beacon header tail: %d < %d", number, s.progress.Subchains[0].Tail)
    }
```
(can provide logs on request)


### 2022-06-20

**seamonkey82** 00:57
If anyone was curious, here's what disk usage by client pair looks like on Ropsten right now.
```
159G    ropsten-nimbus-besu
159G    ropsten-teku-besu
160G    ropsten-lodestar-besu
160G    ropsten-prysm-besu
161G    ropsten-lighthouse-besu
161G    ropsten-teku-nethermind
162G    ropsten-lodestar-nethermind
162G    ropsten-nimbus-nethermind
163G    ropsten-prysm-nethermind
164G    ropsten-lighthouse-nethermind
229G    ropsten-teku-geth
230G    ropsten-nimbus-geth
230G    ropsten-prysm-geth
231G    ropsten-lodestar-geth
232G    ropsten-lighthouse-geth
263G    ropsten-lighthouse-erigon
263G    ropsten-lodestar-erigon
266G    ropsten-prysm-erigon
266G    ropsten-teku-erigon
272G    ropsten-nimbus-erigon
```

**Deleted User** 02:41
interesting thanks, is that besu with bonsai tries?

**Deleted User** 02:42
and do you have any data on bandwidth usage?

**seamonkey82** 03:26
Yes, that's with bonsai.  Total bandwidth usage when all clients are fully synced is ~10MB/s with some peaks ~20MB/s.  That's actually taken from total traffic on my WAN interface, but the bulk of that is client testing.

**tersec** 18:42
Restarted the Geth instance on the database shown from yesterday, still no CL, and it now seems to have imported some blocks and reports
> Local chain is post-merge, waiting for beacon client sync switch-over...

Yet
> > [eth.getBlockByNumber(12350689).hash, eth.getBlockByNumber(12350689).totalDifficulty]
> ["0xfbebe3ed657b0da33faa04f9800d873975decaeadd7fcc106f1c93f8293b6918", "0xb191d3a6f11962"]    // https://ropsten.etherscan.io/block/12350689 [this block] and https://ropsten.etherscan.io/block/12350690 both pre-TTD
> > eth.getBlockByNumber(12350689 + 1)
> null

Presumably this is intentional, but it seems odd. There's a ~25 block gap between that and TTD as accessible by `getBlockByHash` and `getBlockByNumber`, and yet it seems to know, well, a correct block to stop at anyway:
> INFO [06-20|18:41:05.853] Legacy sync reached merge threshold      number=12,350,713 hash=4e8451..5809f6 td=50,001,647,293,494,169 ttd=50,000,000,000,000,000


### 2022-06-21

**kaykay0403** 04:56
Hi team what’s the RPC for determining the longest chain?

**robocopsgonemad** 16:24
have any other clients pushed their first "post merge" release for Ropsten? aren't we planning on having a release shortly after merge where we lock in the ttd block number in our configs, after it's all finalized?

**ryanleeschneider** 16:38
Looks to have been included in geth 1.10.19: https://github.com/ethereum/go-ethereum/pull/25018/files

**robocopsgonemad** 16:39
i believe that was the placeholder we set prior to merge, not the block on which ttd was passed.

**sky.cactus** 17:48
Where does one get Goerli ETH for testing these days?

**sky.cactus** 17:48
Ideally something that doesn't require mainnet accounts or KYC.

**timbeiko** 17:58
<@301186049323958275> I'll send you some, DM me your address 👍

**seamonkey82** 19:43
Lots of errors with the latest nethermind master (11211f9246ae0ed1b85400c693cbd246550de91f)
https://seamonkey.tech/ropsten/ropsten-lighthouse-nethermind.nethermind.log
https://seamonkey.tech/ropsten/ropsten-prysm-nethermind.nethermind.log
https://seamonkey.tech/ropsten/ropsten-teku-nethermind.nethermind.log


### 2022-06-22

**sky.cactus** 06:13
<@628018527470616606> ☝️

**lukaszrozmej** 08:12
Yes thx for the links, we are actively investigating Ropsten issues, we have some regressions from recent changes too.

**yorickdowne** 11:27
<@360491619402776577> I was doing some of the Nimbus<->Geth testing. Afaik Nimbus have now made a change that allows them to sync with Geth - but from a non-dev perspective, this change looks oddly specific. Instead of giving Geth a post-TTD fcU, they now give Geth an fcU closer to wherever its head is at, at the time. With the post-TTD fcU, Geth doesn't get state and can't complete sync to TTD. With the "close to head of Geth" fcU, it can.
That can't be as designed, can it?

**yorickdowne** 11:29
<@654267572107083777> can explain what was done, and how the interop behaves, better than I can. I'm happy to run tests and provide debug logs.

**mariusvanderwijden** 11:47
Yes it is, nodes only maintain the snapshots (that we use to snap sync from) for the last 128 blocks. So to finish the sync we need to get a fcu within 128 blocks of the head

**tersec** 11:51
It seems unclear how to trigger even a state sync on the blocks it already claims to have block header-synced though

**yorickdowne** 11:55
So in practical terms: I was syncing CL and EL from scratch, and CL hits TTD first. Geth is somewhere in the 11mil, so still a bit away from TTD. It now gets a post-TTD fcU and it can't complete sync: Instead, I am hearing, it needs an fcU within 128 blocks of where its head is at so it can complete the sync. This behavior then seems to depend on where Geth's pre-TTD sync is at, when the CL hits TTD, and possibly even as to which sync mode Geth uses.

Does this require a spec adjustment, or is that requirement to send an fcU close to head already covered by spec?

**mariusvanderwijden** 11:57
No it needs a head withing 128 blocks of the current head of other nodes not of its own. It's not dependent on where we are in our sync pre-TTD. It is dependent on snap sync mode yes

**mariusvanderwijden** 11:57
This is already a requirement in the spec

**mariusvanderwijden** 11:58
That the CL continuously gives us their best head

**yorickdowne** 11:58
Okay. So then maybe the current behavior isn't as designed after all? Afaik, and please keep me honest here tersec:
- When CL gives Geth their best head, Geth cannot sync to TTD
- When CL gives Geth a head closer to Geth's current head, Geth can sync to TTD

**yorickdowne** 11:59
There are doubtless nuances to this behavior that I am not understanding or recounting correctly

**mariusvanderwijden** 11:59
It should be exactly the opposite

**mariusvanderwijden** 12:00
- When CL gives Geth their best head, Geth should be able to sync
- When CL gives Geth a head closer to Geth's current head, Geth might not be able to sync

**tersec** 12:00
"their best head" doesn't imply the rest of what you wrote

**yorickdowne** 12:00
I have debug logs of that behavior where CL hits TTD first, gives Geth an fcU of their best head, and Geth can't sync. Happy to share.

**tersec** 12:01
https://github.com/ethereum/consensus-specs/blob/dev/sync/optimistic.md
> Optimistic sync is designed to be opt-in and backwards compatible (i.e., non-optimistic nodes can tolerate optimistic nodes on the network and vice versa). Optimistic sync is not a fundamental requirement for consensus nodes. Rather, it's a stop-gap measure to allow execution nodes to sync via established methods until future Ethereum roadmap items are implemented (e.g., statelessness).

**yorickdowne** 12:01
Even if it turns out Geth is behaving as designed after all in that case, and the fcU needed to be somehow different, additional eyes on this would be immensely useful

**mariusvanderwijden** 12:02
Yeah logs would be great

**mariusvanderwijden** 12:03
Sorry I meant best optimistic head, otherwise snap sync does not work

**yorickdowne** 12:03
Debug logs are here: <https://www.dropbox.com/s/7iyl1n2x6g8jt7g/nimbus-pr3773-geth-latest-beaconheader-syncissue.tgz?dl=0>

**mariusvanderwijden** 12:03
You can still full sync without optimistic heads

**yorickdowne** 12:04
" When CL gives Geth a head closer to Geth's current head, Geth might not be able to sync" -- right so that makes me think that maybe, the current workaround Nimbus put in place is not optimal, as now sure Geth syncs, but now it's in undefined territory where it "might not be able to".

**m.kalinin** 12:06
I guess you meant full sync w/o optimistic heads pre-TTD, but post-TTD EL would need to know the head from CL to continue syncing

**yorickdowne** 12:06
And thank you for digging into this, Marius. Hugely appreciate the time. I just want to get to my happy place, and that's where I can sync any client combo from scratch and feel secure that it's all happening per-spec and in a well-defined manner 🙂

**tersec** 12:14
One concern I have is that this creates an ad-hoc, unwritten effective set of conditions for successful sync not listed anywhere in the engine API or CL specs.

**tersec** 12:15
This kind of thing creates a "folk-knowledge protocol" where one has to effectively target specific implementations, not a spec, and that's suboptimal for the health of a spec.

**mariusvanderwijden** 12:39
All snap sync implementations (and fast sync for that matter, just with more leeway) work like this

**mariusvanderwijden** 12:42
So judging from the logs we get a bunch of NewPayloads for `12,350,713` at `DEBUG[06-18|13:31:32.906`. According to etherscan this block was mined `Jun-08-2022` so 10 days earlier https://ropsten.etherscan.io/block/12350713
This means that all nodes have lost this state for now and can not serve the snap sync

**djrtwo** 12:43
It can and should be written somewhere. It is the case for ALL EL implementations

**djrtwo** 12:43
They all need crypto economically validated heads to sync

**djrtwo** 12:43
No matter the sync strategy

**djrtwo** 12:45
Erigon who block transitions from genesis also needs good heads to reverse header sync and forward block sync

**tersec** 12:46
Well, cryptoeconomically validated heads aren't equivalent to heads within 128 blocks of EL chain tip though

**djrtwo** 12:46
The optimistic sync is "opti-in" in two manners

1. If you have another way to send cryptoeconomic heads, great, do it
2. If you have a lockstep, Genesis sync with some special implementation, that could work too

**tersec** 12:46
(or whatever other small threshold block count; 128 is slightly arbitrary)

**djrtwo** 12:46
Continuously sending what you get from network would give you that except in extreme conditions at which some nodes might have trouble until you do

**djrtwo** 12:47
Also, engine api has been written with SYNCING in such a way as to imply that CL continues to send heads even if not fully validated. If that is not clear enough, we can and should clear it up

**djrtwo** 12:50
The invariant for all ELs is " if CL continues to send recent cryptoeconomic heads, EL will be able to eventually sync"

**djrtwo** 12:52
And "head" is important part of that statement. Not just random blocks somewhere in the tree

**djrtwo** 12:54
So optimistic sync as specified is 
1. Not related to consensus rules (thus optional)
2. Not the only way to send heads (thus optional)

But engine api assumes (and should be written more explicitly) that heads are sent

**yorickdowne** 13:12
Agreed it should be more explicit, it clearly caused confusion.

**yorickdowne** 13:13
In a practical manner, this makes optimistic sync not entirely opt-in: Users will want to use EL snap sync, for example, and this requires optimistic sync from the CL, if I am following this discussion.
I am not sure that having this requirement is desirable from a protocol standpoint. And I wonder how it interacts with checkpoint sync on the CL side, which is fast becoming a recommendation.

**m.kalinin** 13:40
If EL expects to receive blocks that are near to its current head from CL to be able to sync then something is definitely wrong on EL side. EL should expect to see the head of canonical chain, and further receiving follow-up updates of the head. If CL follows the Optimistic Sync spec its behaviour must meet EL's expectations

**tersec** 13:42
"If EL expects to receive blocks that are near to its current head from CL to be able to sync then something is definitely wrong on EL side." certainly seems to be happening. State sync does not seem to trigger, even on existing pre-TTD blocks with some (non-Erigon, which has its own approach) near-current... not even head, exactly, but known-about-blocks. Geth still says its `latest` block (see also the EIP155 discussion) is the genesis block

**m.kalinin** 13:44
I guess geth will keep saying that genesis is the `latest` until snap sync is finished

**tersec** 13:44
The ELs I've tested (in the last few days, Erigon, Geth, and Nethermind) all claim to stop syncing at [or near, for Nethermind -- they choose a slightly different pivot] TTD, so certainly for Erigon & Geth, providing the TTD + 1 block should be ahead of their local chains

**tersec** 13:45
And a CL isn't in a position to provide any pre-TTD EL blocks

**tersec** 13:46
even now for Geth
```
> eth.getBlockByNumber('latest').number
"0x0"
```

it's synced to very near tip

**tersec** 13:46
and still
```
Error: chain not synced beyond EIP-155 replay-protection fork block
        at web3.js:6365:9(45)
        at send (web3.js:5099:62(34))
        at <eval>:1:12(3)
```

**m.kalinin** 13:47
If state isn't available in the network (which I guess is the case for TTD + 1 block) then EL won't be able to finish state sync. If it would be a block sync then I see no obstacle for it to be accomplished

**m.kalinin** 13:47
Is it state or block synced?

**tersec** 13:48
state, or at least enough to be CL-finalized with `VALID` blocks through very recent epochs

**tersec** 13:53
e.g.
```
{"lvl":"DBG","ts":"2022-06-22 13:41:46.038+00:00","msg":"newPayload: inserting block into execution engine","parentHash":"8af305f0","blockHash":"eb363f3d","stateRoot":"c7f6315c","receiptsRoot":"a13f0470","prevRandao":"b4690313","blockNumber":12446479,"gasLimit":30000000,"gasUsed":5410637,"timestamp":1655901540,"extraDataLen":0,"baseFeePerGas":{"data":{"lo":{"lo":14,"hi":0},"hi":{"lo":0,"hi":0}}},"numTransactions":20}
{"lvl":"DBG","ts":"2022-06-22 13:41:46.051+00:00","msg":"runForkChoiceUpdated: running forkchoiceUpdated","headBlockRoot":"eb363f3d","finalizedBlockRoot":"8ffb17e5","payloadStatus":"VALID","latestValidHash":"Some(0xeb363f3dd47fbde2c08395f9ff52468b802dff14eb01f15787a26f38e88b8ae5)","validationError":"None[TaintedString]"}
```
i.e. https://ropsten.etherscan.io/block/12446480

**tersec** 13:58
```
{"lvl":"DBG","ts":"2022-06-22 13:54:49.757+00:00","msg":"runForkChoiceUpdated: running forkchoiceUpdated","headBlockRoot":"d9c1462b","finalizedBlockRoot":"8ffb17e5","payloadStatus":"VALID","latestValidHash":"Some(0xd9c1462b076808a3034c2d6653df5b5e64c704d2bba6febbb0e14f90cbc039db)","validationError":"None[TaintedString]"}
```
https://ropsten.etherscan.io/block/12446509 etc

**m.kalinin** 13:59
I am interpreting `VALID` in the response to `fcU` as a signal that EL sync has converged and it now has a state to lock-step forward

**tersec** 14:01
that seems to be what Geth does, at least (well, for `newPayload` anyway): https://github.com/ethereum/go-ethereum/blob/7c7cd410d178df851bd86528e5acc29e5e70eafd/eth/catalyst/api.go#L315-L333

**m.kalinin** 14:04
This is something that I don't understand. If `chainId` is defined in `genesis.json`, why `eth_chainId` can't return its value from the config cc <@360491619402776577>

**tersec** 14:06
well, and even if that weren't possible somehow, so, the chain is synced well past EIP-155, to appearances

**m.kalinin** 14:49
Any state sync algorithm requires EL to know a canonical chain block that the network has a state for. A block with available post-state is a moving target because of state trie pruning. This is why we have optimistic sync as the only practical way of supplying EL with the right target for state sync. The state is available for a span of blocks close to the head which is constantly updating

Block sync post-Merge may be done in the following way (as an alternative to optimistic sync):
1) CL starts up from a checkpoint, sends the checkpoint payload to EL and waits for EL to get synced to this block
2) CL lock-steps onwards after EL finishes the first part of the sync
In this case no block is required to be imported optimistically.

**m.kalinin** 14:53
But the latter can also be done with optimistic sync which makes it a generic sync approach which makes CL agnostic to a specific sync algorithm used by EL

**yorickdowne** 15:05
Right. That agnostic approach really is required from a practical UX standpoint. A CL that tells its users "works only with EL full sync" is going to have a lot of support requests. Fair enough that this is how it works.
Not sure what can be done in the spec to clarify how it works. Since this wasn't entirely clear the way it's written, some form of clarification seems desirable.

**m.kalinin** 15:31
The way the optimistic sync work is written in its spec. What we have recently discussed sounds more like a rationale behind supporting optimistic sync by client implementations, and I think we may add this rationale to avoid further confusion to the Optimistic Sync spec rationale section. I'll make it a try

**tersec** 15:58
The core part for me is that ELs require only certain blocks to initiate the required state sync, so one can follow the engine API as written and still end up with nonresponsive ELs.

**tersec** 15:59
This `eth_getBlockByNumber('latest')`/`eth_chainId` thing might be separate, because it's happening regardless, apparently of sync status, and it seems probably (?) specific to Geth

**m.kalinin** 16:00
There is an Optimistic Sync spec that CL should follow aside to Engine API, if CL client chooses to support optimistic sync


### 2022-06-23

**tersec** 06:35
```
{"lvl":"DBG","ts":"2022-06-23 06:30:26.507+00:00","msg":"newPayload: inserting block into execution engine","parentHash":"882270bc","blockHash":"0c1be6a8","stateRoot":"b24094e5","receiptsRoot":"81c59f89","prevRandao":"ddae07af","blockNumber":12450598,"gasLimit":29970705,"gasUsed":960635,"timestamp":1655962044,"extraDataLen":0,"baseFeePerGas":{"data":{"lo":{"lo":156869457146,"hi":0},"hi":{"lo":0,"hi":0}}},"numTransactions":9}
{"lvl":"DBG","ts":"2022-06-23 06:30:26.514+00:00","msg":"runForkChoiceUpdated: running forkchoiceUpdated","headBlockRoot":"0c1be6a8","finalizedBlockRoot":"560d423d","payloadStatus":"VALID","latestValidHash":"Some(0x0c1be6a80762217d8232560a01f24b59f91ed8733234f491530275b009eff588)","validationError":"None[TaintedString]"}
{"lvl":"DBG","ts":"2022-06-23 06:30:26.517+00:00","msg":"newPayload: inserting block into execution engine","parentHash":"0c1be6a8","blockHash":"ec8ff7b6","stateRoot":"8b862cd5","receiptsRoot":"8be8b35e","prevRandao":"777108cf","blockNumber":12450599,"gasLimit":29999972,"gasUsed":23914614,"timestamp":1655962068,"extraDataLen":0,"baseFeePerGas":{"data":{"lo":{"lo":138517788277,"hi":0},"hi":{"lo":0,"hi":0}}},"numTransactions":7}
{"lvl":"DBG","ts":"2022-06-23 06:30:26.523+00:00","msg":"runForkChoiceUpdated: running forkchoiceUpdated","headBlockRoot":"ec8ff7b6","finalizedBlockRoot":"560d423d","payloadStatus":"SYNCING","latestValidHash":"None[BlockHash]","validationError":"None[TaintedString]"}
```
block `0c1be6a8` (https://ropsten.etherscan.io/block/12450598) is `VALID`, but 3 milliseconds later, descendent block `ec8ff7b6` (https://ropsten.etherscan.io/block/12450599) is not?

**tersec** 06:38
> 5. The process of validating a payload on the canonical chain **MUST NOT** be affected by an active sync process on a side branch of the block tree. For example, if side branch `B` is `SYNCING` but the requisite data for validating a payload from canonical branch `A` is available, client software **MUST** run full validation of the payload and respond accordingly.

**tersec** 06:42
(Still "Error: chain not synced beyond EIP-155 replay-protection fork block" too. Not sure just how synced this chain is supposed to be before that works.)

**barabazs** 07:45
~~Where can those NFT/POAP be claimed? I performed some of the steps (before the snapshot), but I haven't found info on what to do next. (sorry if this is off topic)~~

**yorickdowne** 08:17
Completely off topic for this server. Please come to ethstaker Discord instead for that.

**m.kalinin** 09:31
what was the response to `newPayload(ec8ff7b6)`?

**tersec** 09:33
`ACCEPTED`

**mariusvanderwijden** 09:37
Do you have the logs for geth at that time?
Whenever we return ACCEPTED we log the reason for it. It's either
`Ignoring payload with missing parent` or
`State not available, ignoring new payload`

**tersec** 09:38
`State not available, ignoring new payload` is the one I've been seeing. Don't have ready access to logs for that one, but this is happening regularly

**mariusvanderwijden** 09:39
That means that the node is not synced yet

**mariusvanderwijden** 09:39
And we don't have the state for the block

**tersec** 09:39
But it returned `VALID` to fcU on its parent?

**mariusvanderwijden** 09:40
Does it log `Ignoring beacon update to old head`?

**mariusvanderwijden** 09:40
Which version are you using?

**mariusvanderwijden** 09:40
We recently changed the logic there a bit

**tersec** 09:41
Yeah

**tersec** 09:41
```
commit 01e5e9c2c3fa1cf7a9747148dca22d59ff9839b6
Author: Martin Holst Swende <martin@swende.se>
Date:   Fri Jun 17 00:44:30 2022 +0200
```

**mariusvanderwijden** 09:42
We return VALID for these blocks, even if we don't have the state for them, since they are part of our canonical chain

**mariusvanderwijden** 09:42
We verified them before at some point

**tersec** 09:44
The block this is occurring on is the head on Nimbus's side though. It's possible Geth has been getting more recent blocks elsewhere?

**mariusvanderwijden** 09:44
Hmm not really, it's weird

**tersec** 09:44
So this isn't some reorg exposing a block that Geth would have had state at some point for

**m.kalinin** 09:44
That's an interesting edge case

**tersec** 09:45
another example
[attachment: example.txt]

**mariusvanderwijden** 09:46
<@402853454126776320> Maybe you have some idea about this^ Looks really weird to me

**tersec** 09:47
`2ff2145a` is the `VALID` block (both `newPayload` and `forkchoiceUpdated`) and its child `05439091` does the same thing here. `"executionPayloadStatus":3,` is internal representation of `ACCEPTED` (enum value)

**tersec** 09:48
https://ropsten.etherscan.io/block/12451206 is `05439091` and https://ropsten.etherscan.io/block/12451205 is `2ff2145a`

**m.kalinin** 09:54
This could happen when a block that you insert is from a side chain with unavailable pre-state, or could be a bug

**tersec** 09:54
not a sidechain, see above

**tersec** 09:57
and from a local Geth perspective, literally milliseconds before, the parent in each of these cases has been deemed (a) `VALID` and (b) the fcU head, so not a sidechain either

**robocopsgonemad** 19:36
Hive tests all run docker containers, right?

**mariusvanderwijden** 19:55
Yes


### 2022-06-24

**garyrong** 02:43
Can you share some logs from Geth side?

**tersec** 23:56
Sure,
> {"ts":"2022-06-24 22:45:52.681+00:00","msg":"newPayload: inserting block into execution engine","parentHash":"e5766481","blockHash":"0bbefe93","stateRoot":"e32b4b2c","receiptsRoot":"403d825a","prevRandao":"3bf8819d","blockNumber":12454757,"gasLimit":30000000,"gasUsed":574436,"timestamp":1656020256,"numTransactions":21}
> {"ts":"2022-06-24 22:45:52.971+00:00","msg":"newPayload: inserting block into execution engine","parentHash":"0bbefe93","blockHash":"ad35f218","stateRoot":"eeb51bf7","receiptsRoot":"9c5e7cbd","prevRandao":"82283614","blockNumber":12454758,"gasLimit":30000000,"gasUsed":703737,"timestamp":1656020280,"numTransactions":25}
> {"ts":"2022-06-24 22:45:52.983+00:00","msg":"runForkChoiceUpdated: running forkchoiceUpdated","headBlockRoot":"0bbefe93","finalizedBlockRoot":"07b55985","payloadStatus":"VALID","latestValidHash":"Some(0x0bbefe933b35a282ef0ba7b2bf8a4db5487bdd40e0c0fe4368f632a2cf6dd8d3)","validationError":"None[TaintedString]"}
> {"ts":"2022-06-24 22:45:53.279+00:00","msg":"runForkChoiceUpdated: running forkchoiceUpdated","headBlockRoot":"ad35f218","finalizedBlockRoot":"07b55985","payloadStatus":"SYNCING","latestValidHash":"None[BlockHash]","validationError":"None[TaintedString]"}
from Nimbus: https://ropsten.etherscan.io/block/12454757 (`0bbefe93`) fcU-`VALID`, then its child https://ropsten.etherscan.io/block/12454758 (`ad35f218`), with `newPayload` just having provided block, is not.

Geth:
> WARN [06-24|22:45:52.684] Ignoring already known beacon payload    number=12,454,757 hash=0bbefe..6dd8d3 age=1d1h8m
> INFO [06-24|22:45:52.686] Ignoring beacon update to old head       number=12,454,756 hash=e57664..564a50 age=1d1h8m    have=0
> WARN [06-24|22:45:52.976] State not available, ignoring new payload
> INFO [06-24|22:45:52.982] Ignoring beacon update to old head       number=12,454,757 hash=0bbefe..6dd8d3 age=1d1h8m    have=0
> INFO [06-24|22:45:53.277] Forkchoice requested sync to new head    number=12,454,758 hash=ad35f2..c15bcb
[attachment: parent_valid_child_syncing.zip]


### 2022-06-25

**kaykay0403** 04:15
Any idea what happens to the node running parity open ethereum client during gray glacier ?

**m.kalinin** 06:49
Don't know, but open ethereum isn't in the list of upgraded clients, https://blog.ethereum.org/2022/06/16/gray-glacier-announcement/ 

This channel is about merge testing, you better ask in <#688075293562503241> (considering that <#745077610685661265> is permissioned)

**kaykay0403** 06:59
Thanks

**sky.cactus** 07:12
Please do not spam multiple channels, and please delete your message from all of the other channels you spammed in.

**kaykay0403** 07:12
Thanks

**stroker64** 18:52
Anyone please send me some eth for görli (no faucet seems to work), THANK YOU:
0xA0eAaf1A52588fA6F614C2f01ABce4A02811cCf1


### 2022-06-26

**atris.** 02:18
Goerli seems down.

**yorickdowne** 12:05
Görli is back up 🙂


### 2022-06-27

**abcoathup** 06:56
Used MultiFaucet to send you Goerli ETH: https://faucet.paradigm.xyz/

**potuz** 08:30
Hi, I haven't followed on all the testing that is being done financed by the EF. I'm interested in one particular line of testing and I'd like to know if this is being carried out or not before I set on the task of doing it. I would want to create a network fork without finalization for a couple of days, stop a node wait a few hours and relaunch it. That is, I want to test if a node that has the latest finalized point in db plus a few forks but possibly missing some justified points, can sync from the network. I'm worried that we've made many changes since this code was actually needed in runtime and we haven't been testing this at scale, and these are the sort of things that are only urgent when you need them. Perhaps <@219015859182632960> has been testing this?

**gaming_in_rust** 08:51
Any idea why Ethereumjs has only 55 tests instead of 110 like the other engines on https://hivetests2.ethdevops.io/?

**mariusvanderwijden** 08:53
Timeouts

**mariusvanderwijden** 08:53
There are individual timeouts per test as well as an overall timeout

**gaming_in_rust** 08:54
Oh  see. Makes sense thanks.

**yorickdowne** 09:37
Hello. That’d need to be added but would be easy to add. We are splitting a network so it stops finalizing, wait a couple days, then rejoin it. Stopping a node for a few hours and then letting it rejoin the network, before joining the network as a whole again, would be an easy addition.

**potuz** 09:38
Thanks, I'd like to know if prysm breaks under this, there have been a lot of changes lately, and init sync is a pain in the butt

**yorickdowne** 09:39
Yeah cool. Copy/pasted that in the thread where we are discussing the next testing round.

**sky.cactus** 13:55
Is the testing call happening and in the usual place (zoom is empty)?

**funnygiulio** 14:53
hello, i have a question about LatestValidHash, so what is it actually? is it the latest valid block we received from CL or the latest head (maybe not confirmed by fcu)?

**mariusvanderwijden** 14:54
It's the latest valid ancestor of the block that we are currently processing

**mariusvanderwijden** 14:55
e.g. in a chain p1 <- p2 <- p_inv <- p3 <- p4, the LVH for p4 would be p2

**funnygiulio** 14:57
got it 👍

**funnygiulio** 15:46
another thing, is it fine for returning a void hash on ACCEPTED

**funnygiulio** 15:46
in case we do not have any reconnection to the chain

**marioevz** 15:56
Yes I think null is the expected response in that case

**tersec** 16:00
One aspect I've noticed is that I've never seen an LVH in cases where the CL sends `p4`, which isn't ready yet (so, one of `SYNCING`/`ACCEPTED` depending on details, but it's caught up with `p2` in an optimistic sync, so it might be able to tell the CL that, well, it's partly caught up.

**tersec** 16:00
so as an EL gradually state-syncs, it might be able to respond with more and more recent LVHes

**tersec** 16:02
Being optimistic has a cost for a CL -- it can't really finalize anything yet, which is a major mechanism/trigger for clearing old states from needing to be accessible, for example.

**potuz** 18:30
wait what do you mean here by the CL not being able to finalize? we can certainly finalize being optimistic and **we will prune** everything from forkchoice once we have finalized, optimistic or not, and some clients will even remove from db the older, non-finalized (therefore orphaned) blocks, optimistic or not, valid or invalid.

**tersec** 20:01
Does https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#payload-validation or some other part of the specs provide enough assurance that `INVALID` can't crop up later, e.g., that either a block is immediately marked invalid or it's never invalid?

**potuz** 20:03
We can finalize an INVALID block, I'm not denying that. But that will require 2/3 of the validators to vote on an INVALID block

**potuz** 20:03
We have larger problems in that case than pruning being optimistic

**tersec** 20:06
okay, in which case, at least that's what I was getting at with "can't". But sure, it's at least internally consistent.

**potuz** 20:07
Finalization is purely a consensus concept and does not involve execution in anyway more than honest validators could not have voted for a block being optimistic


### 2022-06-28

**daniellehrner** 11:09
We have a new test suite for Hive named `rpc-compat`. With Besu we are failing the test `eth_getBlockByNumber/get-block-n` because we are not returning `type` for a transaction and because we return 3 extra fields for a transaction, which are `chainId`, `publicKey` and `raw`.

* `type`: we will add this, that is not a problem
* `chainId`: this seems to be part of the spec. Shouldn't it be included?
* `publicKey` and `raw`: Those are not part of the spec, but I am afraid of breaking third party applications by removing them. Could we make the test ignore extra fields? I don't see any harm in having additional information.

**mariusvanderwijden** 11:10
cc <@543900561460822016>

**lightclient** 13:16
Hello! Yes, we recently added the rpc-compat tests to start the conversation around improving rpc compatibility have a better spec driven standardization process for the rpc. The tests there are really just the starting point to make sure things are working end to end, e.g. we can go from the spec to generate tests and into hive. I'm currently working on standardizing the debug namespace and basically piloting this whole system.

Okay, your questions:
* yeah i think the `chainId` should be there - we recently fixed this in geth where we return the chain id for legacy txs if they have the EIP-155 chainid included, i may have accidentally generated the tests with the wrong version of geth - I will look into it
* additional fields - I realize that some clients are providing additional information on top of what the standard specifies, but I think perpetuates the problem we have with conformance. In the ideal world, users should be free to use any EL client with any tool that uses the json-rpc. However, if clients are providing different information and tools happen to start relying on that information, we get into a situation where the EL is no longer a black box and it actually matters what which EL you're running and what additional fields it exposes

**schone_wizard** 17:07
can someone send me Sepolia eth so I can start a validator ?

**schone_wizard** 17:07
(please)

**potuz** 18:01
Sepolia is permissioned

**schone_wizard** 18:40
what does that mean?

**mariusvanderwijden** 18:50
Sepolias validator set is restricted, I don't know if we baked in a mechanism to change it cc <@199561711278227457>

**chris2_2_2** 18:50
Meaning authorized users only PS (given that these are the last major testnets before the public merge it seems weird they aren’t public)

**schone_wizard** 19:14
so how does one "join" the testing of the merge on Sepolia if its permissioned?

**schone_wizard** 19:14
what is the use of making public fanfare out of this if only certain people are allowed to be on it

**daniellehrner** 19:22
Only the validators are permissioned. Everybody can join with their own node, deploy smart contracts or interact with them.

**schone_wizard** 19:40
i still think it defeats the purpose if validators can't try the transition but thats okay, so be it

**timbeiko** 19:56
<@489217181104734219> you are right that validators can't try the transition on this one - Goerli/Prater will have a public validator set, and so was Ropsten. It's just that testnets with open validator sets are much harder to maintain long term because there's no incentive to run a validator, so having one where client + infra teams control validators provides more reliability to end users. Some current testnets work like this, where Rinkeby and Goerli have permissioned validator sets.

**potuz** 20:24
I think there is also a misconception of what testnets are for. While is true that we will be testing the transition on each of the major testnets, the actual testing of the transition is being made on the countless shadow forks and hive testings, etc.  Validators and users alike will not need to actively do anything at the fork itself, they should be testing that their applications and their staking software and setup works, and this can be done in any merged testnet, in particular it can be done right now in Ropsten and it can be done by running a validator in Prater now or after it has merged. Testnets are to continuously test execution, consensus and user experience, not principally designed to test one-time events like forks (although they run these forks typically before mainnet).

**parithosh** 21:34
You can become a validator by following the steps here: https://github.com/eth-clients/sepolia/issues/12

That being said, you can always test your setup by running a EL+CL as potuz mentioned. Your EL and CL will go through the transition the same way with or without a validator, you can test most of your setup on sepolia.


### 2022-06-29

**daniellehrner** 12:08
I see your point. Thank you. I will bring this up next week when we have our contributors call.

**tersec** 12:25
Besu throwing errors:
>  nioEventLoopGroup-3-4 | ERROR | FastSyncDownloader | Encountered an unexpected error during fast sync. Restarting fast sync in PT5S seconds.
> java.util.concurrent.CompletionException: org.hyperledger.besu.ethereum.eth.manager.exceptions.MaxRetriesReachedException: Task failed: MAX_RETRIES_REACHED

repeatedly. Is this expected?
[attachment: besu.log]

**lightclient** 12:27
ty, please keep me in the loop!

**tersec** 12:43
(it seemed to recover -- it's "Completed importing chain segment" many times as well, but those error messages stand out in logs enough to wonder about)

**marioevz** 21:18
Hey <@&595683609080365088> , I found an issue where prysm is accepting beacon blocks where the execution payload references a terminal block with an invalid total difficulty, test `invalid-terminal-block-payload-lower-ttd` in this PR: https://github.com/ethereum/hive/pull/569

Basically the test sets up 4 nodes, 3 validating nodes with a certain `TTD`, and a node with no validators but `TTD==TTD-N`, where `N` is the difficulty of the terminal block (so `parent.TotalDifficulty >= TTD-N`). So according to the non-validating node, the terminal block should be invalid because its parent (or one of its ancestors) reaches `TTD`. However prysm is importing this block. Lighthouse and Teku are correctly rejecting this block...

**terencechain** 21:21
interesting, I'll look

**marioevz** 21:22
I'm producing logs right now, will send them to you via dm

**prestonvanloon** 21:24
so you are saying we reach the TTD block, then PoW keeps building on that chain and Prysm still accepts it?

**marioevz** 21:25
Yes, it seems like it accepts any block as terminal PoW even when the block that reached the TTD is a parent/ancestor of such block

**marioevz** 21:30
logs:
[attachment: prysm-bad-terminal-block.zip]

**marioevz** 21:31
bn-04.log is the node with a different TTD that's incorrectly accepting the block

**marioevz** 21:32
I tried both scenarios where the parent block barely reaches TTD, and other where there are several blocks before the terminal block that already reached the TTD, both cases it accepts the block

**marioevz** 21:33
Scenario where the TTD is higher than the other nodes passes ok, the block is correctly rejected...

**prestonvanloon** 21:34
where do you see it receiving a new PoW block after TTD has happened?

**marioevz** 21:35
I query using `/eth/v2/beacon/blocks/` looking for the execution hash

**marioevz** 21:35
that's on the simulator logs, let me share that too..

**marioevz** 21:36
[attachment: sim.log]

**prestonvanloon** 21:36
OK so you call `/eth/v2/beacon/blocks/{some_terminal_child_block_hash}` and it returns something?

**marioevz** 21:37
I call using slot number, beginning from the last slot number to the beginning and compare the execution block hash

**prestonvanloon** 21:37
which slot?

**marioevz** 21:38
last slot being `(currentTimestamp - genesis) / secondsPerSlot`

**prestonvanloon** 21:38
im trying to read the logs and connect the dots. do you know the slot number?

**marioevz** 21:39
must be slot 79 according to the simulator logs

**prestonvanloon** 21:41
So what was wrong with the block at slot 79?

**prestonvanloon** 21:41
confused about the scenario `Node with bad TTD included beacon block with correct TTD`

**prestonvanloon** 21:41
what was the bad TTD and what was the correct TTD

**prestonvanloon** 21:42
I see beacon node 4 has the same TTD as the others, 500

**prestonvanloon** 21:44
logs from all 4 beacon nodes indicate to me that TTD is 500

**marioevz** 21:46
Ah, the TTD is only configured in the execution client

**marioevz** 21:47
but at that point the EL should return that the TTD is invalid when it sends the newPayload ?

**marioevz** 21:48
it's weird because the other test is passing (TTD is configured higher)

**terencechain** 21:48
did you configure the prysm ttd?

**marioevz** 21:49
No, I think this is an issue on the test, but the EL should still tell the CL that the payload is invalid

**terencechain** 21:49
ok yeah, that seems like the main issue

**marioevz** 21:54
Yes sorry about that, I think there's still something happening here because the TTD of the EL is set to the other value and the same test case is passing for the other clients...

**prestonvanloon** 21:57
Is there something we can improve here? We haven't tested much mismatched config between EL and CL

**marioevz** 22:04
Let me run again to see if I can spot what's happening, even when the CL has the correct TTD, the EL with the incorrect TTD should return `INVALID` when the transition payload is received

**marioevz** 22:38
ok, this is due to a known issue on geth, it's doing a re-org to a chain it should deem invalid because it has an invalid terminal block:
```
TRACE[06-29|22:08:39.299] Engine API request received              method=ForkchoiceUpdated head=d549d0..3e7470 finalized=000000..000000 safe=000000..000000
INFO [06-29|22:08:39.300] Left PoW stage 
INFO [06-29|22:08:39.300] Forkchoice requested sync to new head    number=251 hash=d549d0..3e7470
```
The test passes when nethermind is used as execution client.


### 2022-06-30

**marioevz** 05:14
I ran the test again with TTD==498 on both the CL and EL and the beacon node seems to be still importing block on slot 79 with an execution payload that has a parent terminal block with a total difficulty that doesn't match the configured value, I'm not sure if there is something that could still be wrong with the test setup, here's the beacon node logs and the simulator log...
[attachment: prysm-bad-terminal-block-2.zip]

**mariusvanderwijden** 05:55
Can you retry with geths current master? It should fix that problem

**marioevz** 14:46
I'm running with geth on `5e252282`, and both clients with bad TTD, and they still re-org to clients with correct TTD it seems, it looks like the `ForkchoiceUpdated` is sent to the EL and geth simply compels and re-orgs

**marioevz** 14:46
CL:
```
time="2022-06-30 14:22:33" level=info msg="Called new payload with optimistic block" chainServiceProcessedTime=71.021996ms justifiedEpoch=0 justifiedRoot=0x00000000... parentRoot=0x1f7bfc91... payloadBlockHash=0x8a270256f8cf prefix=blockchain sinceSlotStartTime=317.306216ms slot=79 slotInEpoch=14 version=bellatrix

time="2022-06-30 14:22:33" level=info msg="Called fork choice updated with optimistic block" chainServiceProcessedTime=71.021996ms finalizedPayloadBlockHash=0x000000000000 headPayloadBlockHash=0x8a270256f8cf headSlot=79 justifiedEpoch=0 justifiedRoot=0x00000000... parentRoot=0x1f7bfc91... prefix=blockchain sinceSlotStartTime=317.306216ms slot=78 slotInEpoch=14 version=bellatrix

time="2022-06-30 14:22:33" level=info msg="Synced new block" block=0xc06dd0ce... chainServiceProcessedTime=53.674162ms epoch=2 finalizedEpoch=0 finalizedRoot=0x00000000... justifiedEpoch=0 justifiedRoot=0x00000000... parentRoot=0xc1c7f0e3... prefix=blockchain sinceSlotStartTime=298.864586ms slot=79 slotInEpoch=15 version=bellatrix

time="2022-06-30 14:22:33" level=debug msg="Synced new payload" blockHash=0x8a270256f8cf blockNumber=251 chainServiceProcessedTime=53.674162ms gasUtilized=0.00 justifiedEpoch=0 justifiedRoot=0x00000000... parentHash=0x94acbe0a39f2 parentRoot=0xc1c7f0e3... prefix=blockchain sinceSlotStartTime=298.864586ms slot=79 slotInEpoch=15 version=bellatrix

time="2022-06-30 14:22:33" level=info msg="Finished applying state transition" attestations=1 chainServiceProcessedTime=53.674162ms justifiedEpoch=0 justifiedRoot=0x00000000... parentRoot=0xc1c7f0e3... payloadHash=0x8a270256f8cf prefix=blockchain sinceSlotStartTime=298.864586ms slot=79 slotInEpoch=15 syncBitsCount=504 txCount=0 version=bellatrix

time="2022-06-30 14:22:33" level=debug msg="PoS transition is complete, no longer checking for configuration changes" prefix=powchain
```

**marioevz** 14:49
Geth:
```
TRACE[06-30|14:22:33.260] Engine API request received              method=ExecutePayload number=251 hash=8a2702..8b0575
TRACE[06-30|14:22:33.260] New skeleton head announced              number=251 hash=8a2702..8b0575 force=false
WARN [06-30|14:22:33.260] Ignoring payload with missing parent     number=251 hash=8a2702..8b0575 parent=94acbe..72601e
DEBUG[06-30|14:22:33.260] Served engine_newPayloadV1               conn=172.17.0.2:54502 reqid=611                       duration="455.106µs"
TRACE[06-30|14:22:33.281] Engine API request received              method=ForkchoiceUpdated head=8a2702..8b0575 finalized=000000..000000 safe=000000..000000
INFO [06-30|14:22:33.281] Left PoW stage 
```

**marioevz** 14:49
the bad block hash here is `8a2702..8b0575`, we do get a `BAD BLOCK` with `Error: invalid terminal block` later from geth though...

**mariusvanderwijden** 14:51
Hmm so the newPayload does not verify the ttd condition correctly?

**marioevz** 14:56
It seems to be ignoring the payload, but then receives the `fcU` and starts sync, and then we get the `BAD BLOCK, invalid terminal block`, but by this time for some reason the beacon block was already imported...

**prestonvanloon** 14:58
So we are reviewing spec, and we see the following function
```python
def is_valid_terminal_pow_block(block: PowBlock, parent: PowBlock) -> bool:
    is_total_difficulty_reached = block.total_difficulty >= TERMINAL_TOTAL_DIFFICULTY
    is_parent_total_difficulty_valid = parent.total_difficulty < TERMINAL_TOTAL_DIFFICULTY
    return is_total_difficulty_reached and is_parent_total_difficulty_valid
```

If the parent.total_difficulty is 498 and the defined `TERMINAL_TOTAL_DIFFICULTY=498` then the client should not reject the block at slot 79 as invalid when the parent is 498.

**marioevz** 15:00
But here transition payload (`0x8a2702`) has parent.TD==500, and parent.parent.TD==498, so the parent of the terminal block is the one that reached TTD

**prestonvanloon** 15:01
hmm, there is a block with 500 TD? i was seeing every block increase by 10 difficulty

**mariusvanderwijden** 15:01
Wait but this is the expected thing, no? We ignore the newPayload and on fcu we start the sync which fails. Can you add some more logs`

**prestonvanloon** 15:02
I see this in the sim logs
> INFO: CorrectTTD=500, BadTTD=498, TerminalBlockTotalDifficulty=500, TerminalBlockParentTotalDifficulty=498

**prestonvanloon** 15:03
Also, could you log this in a human readable format?
```
FAIL: Node with bad TTD included beacon block with correct TTD &{{79 50 0x32ffa836fba2b6f6499a3741911fb597a1a9b791ffbe5a37e0708b091b3b897a ...
```

**prestonvanloon** 15:03
not sure what the fields are

**marioevz** 15:05
So the correct TTD (500) is the TTD that was set on the clients validating the chain, these are building the transition block (`0x8a2702`) on top of PoW block 250 with a TD=500, this should be invalid to the client with bad TTD (498), because block 249 is the one that reached TTD with a TD of 498..

**marioevz** 15:05
Let me share full logs of the clients with bad TTD...

**prestonvanloon** 15:05
actually, spec says we can allow it

**prestonvanloon** 15:06
this is a valid block according to spec, as far as i can tell

**prestonvanloon** 15:06
oh nvm i am mistaken

**marioevz** 15:06
this part is not satisfied: `parent.total_difficulty < TERMINAL_TOTAL_DIFFICULTY`

**prestonvanloon** 15:06
yes

**prestonvanloon** 15:07
thank you sir, digging in further

**marioevz** 15:08
let me share the full logs 👍

**marioevz** 15:10
[attachment: prysm-bad-terminal-block-3.zip]

**marioevz** 15:10
contains EL and CL logs for bad TTD nodes, I have the logs for nodes with correct TTD too if necessary

**m.kalinin** 15:11
btw, there is a consensus unit test that covers the check when parent has reached TTD

**prestonvanloon** 15:13
yep we pass those. I added this specific scenario to our validation unit tests and it behaves as expected

**potuz** 15:19
The log shows 79 as optimistic

**terencechain** 15:32
I think one issue here is prysm doesn't retrospectively validate ttd post-transition under optimistic mode and other clients do that

**potuz** 16:01
<@892053833121923094> could you tell me a little about the test setup? the logs show 4 syncing regularly, does this mean that when it was importing block 79 there was still no block 80?

**potuz** 16:01
We should not have been optimistically importing this block

**marioevz** 16:15
I think what potentially happened is that geth discarded PoW block 250 because 249 had already reached TTD with the bad configuration, so when it got newPayload(251) which had parent 250 it went into `SYNCING`

**marioevz** 16:17
the setup has 4 nodes, 3 nodes validating with TTD=500, and one node without validators that has CL and EL TTD=498, so the ones with TTD=500 produce payload 251 with parent PoW block 250, but to TTD=498 this should be invalid because PoW block 249 reaches TTD...

**potuz** 17:17
<@892053833121923094> can you please send me the logs of the Teku or LightHouse test? I don't see anything wrong in the logs you send me. First, block 79 is based on top of block 77, not 78, so it's forking off 78. The EL returns that it's ACCEPTED/SYNCING the payload  and we go into optimistic mode. This block is pre-merge therefore we sync it. We can't sync any other block until we pass `SAFE_SLOTS_TO_IMPORT_OPTIMISTICALLY`

**potuz** 17:17
cc <@363800010518822915> <@399309815517544451>

**potuz** 17:18
So I'd say that prysm behavior is following the Spec.

**potuz** 17:20
Oh crap disregard the fork, It seems that I'm reading that log wrong, 79 is indeed based on 78

**potuz** 17:20
still, the EL returns SYNCING and we take this block because is pre-merged

**potuz** 17:23
Also notice that for prysm the head is still 78: 
```
time="2022-06-30 14:22:33" level=info msg="Called new payload with optimistic block" chainServiceProcessedTime=71.02199
6ms justifiedEpoch=0 justifiedRoot=0x00000000... parentRoot=0x1f7bfc91... payloadBlockHash=0x8a270256f8cf prefix=blockc
hain sinceSlotStartTime=317.306216ms slot=79 slotInEpoch=14 version=bellatrix
time="2022-06-30 14:22:33" level=info msg="Called fork choice updated with optimistic block" chainServiceProcessedTime=71.021996ms finalizedPayloadBlockHash=0x000000000000 headPayloadBlockHash=0x8a270256f8cf headSlot=79 justifiedEpoch=0 justifiedRoot=0x00000000... parentRoot=0x1f7bfc91... prefix=blockchain sinceSlotStartTime=317.306216ms slot=78 slotInEpoch=14 version=bellatrix
```
This means that it imports the block optimistically (that's the `newPayload` call there) but it still calls FCU with the slot in 78

**marioevz** 17:30
Yes, give me a couple of minutes to re-run with lighthouse/teku, I need to update the config these clients, because the test was running with `EL TTD != CL TTD`, but somehow still passing...

**potuz** 17:33
From the logs you sent me I don't see anything wrong with our syncing of that block, keeping 78 as head, and get stuck there waiting for the next blocks post merge

**potuz** 17:34
If you want to test Prysm's behavior post this issue you can let the chain advance more than `SAFE_SLOTS_TO_IMPORT_OPTIMISTICALLY` and we can see if prysm accepts it

**marioevz** 17:36
During the test we are specifically querying for `/eth/v2/beacon/blocks/79`, and this is where the test gets the block, compares the execution payload hash and fails the test

**marioevz** 17:37
Could it be possible that the node is serving block 79 even when head is 78 ?

**prestonvanloon** 17:37
this also returns `"execution_optimistic": "true"`?

**prestonvanloon** 17:37
yep, very possible

**marioevz** 17:37
Ah, interesting, I have not checked `execution_optimisic`

**prestonvanloon** 17:38
yeah, i think that is part of the block response json

**potuz** 17:41
<@892053833121923094> which commit are you using? the logs for forkchoice update are different than my current ones

**marioevz** 17:43
Prysm/v2.1.3-rc.4/8510743406e08661957f6e0232d129dacaaa36aa. Built at: 2022-06-28 14:01:18+00:00

**potuz** 17:43
Thanks will swicth to that

**potuz** 17:46
lol because of this I found a bug in our logging 🙂

**potuz** 18:48
<@892053833121923094> sorry to continue bugging with this, but could you tell me what are the configs you are using? what is the value of `SafeSlotsToImportOptimistically`?

**marioevz** 18:51
no problem 😀  I don't think this is set anywhere on the test, is it a parameter or part of config.yaml ?

**potuz** 18:53
if it's not passed then it would default to 128.  Most of the logs that you have unfortunately have a bug that makes them hard to read, half of the message has bogus information, I have an open PR to ask you to rerun this test with actual good logs. That's why I confused a fork up there, but even distilling the actual info in those logs, it seems that prysm continued importing the chain optimistically, and this is unacceptable


### 2022-07-01

**mariusvanderwijden** 13:34
I'm slowly fixing the last hive tests: https://hackmd.io/wmHIdJRZQ8amM_O2JN3XAg?view
Geth is passing 7/17 already, the others (except for 1) are issues in the tests. It's slowly coming together cc <@425572898787426305>

**mariusvanderwijden** 13:46
The remaining issues are because it is very difficult to make geth accept an invalid block (fortunately)

**lukaszrozmej** 14:11
I was already trying to fix those in Nethermind, broken through few walls, but ended up stuck on one. But that was 3 weeks ago, with never changes I'm planning to revisit it next week.

**seamonkey82** 22:39
Seeing this in ropsten-nimbus-besu. besu commit 043191a40779d68012d6dad60264ba3abe337f88
https://cdn.discordapp.com/attachments/938504958909747250/992558559193739324/message.txt
https://cdn.discordapp.com/attachments/938504958909747250/992559560848052244/unknown.png

**seamonkey82** 22:49
Did a completely fresh sync of nimbus-nethermind, and it will not progress beyond this point.
[attachment: unknown.png]

**seamonkey82** 22:52
Non-consecutive deposits error with lodestar-besu.
[attachment: unknown.png]

**tersec** 23:13
https://github.com/status-im/nimbus-eth2/pull/3793 should address this


### 2022-07-02

**seamonkey82** 00:15
Non-consecutive deposits error with teku-besu.
[attachment: unknown.png]

**Deleted User** 04:33
did this ropsten re-org turn out to be a non-issue?

**seamonkey82** 06:24
Never saw any further discussion on it so I guess it wasn't of significant concern.

**seamonkey82** 06:25
Non-consecutive deposits with prysm-besu.
[attachment: unknown.png]

**seamonkey82** 06:26
Non-consecutive deposits with prysm-erigon. (This one isn't new, but I'm just shotgun blasting all of my currently observed errors on Ropsten)
[attachment: unknown.png]

**seamonkey82** 06:29
Panic in prysm-nethermind
```
panic: send on closed channel
        panic: close of closed channel

goroutine 388 [running]:
github.com/libp2p/go-libp2p-pubsub.(*PubSub).processLoop.func1()
        external/com_github_libp2p_go_libp2p_pubsub/pubsub.go:534 +0x74
panic({0x1889c20, 0x2037c50})
        GOROOT/src/runtime/panic.go:838 +0x207
github.com/libp2p/go-libp2p-pubsub.(*GossipSubRouter).doSendRPC(0xc006712000, 0xc0181c2c40, {0xc0167f39e0, 0x27}, 0x43288c?)
        external/com_github_libp2p_go_libp2p_pubsub/gossipsub.go:1189 +0x3e
github.com/libp2p/go-libp2p-pubsub.(*GossipSubRouter).sendRPC(0xc006712000, {0xc0167f39e0, 0x27}, 0xc0181c2c40)
        external/com_github_libp2p_go_libp2p_pubsub/gossipsub.go:1161 +0x509
github.com/libp2p/go-libp2p-pubsub.(*GossipSubRouter).Publish(0xc006712000, 0xc01077cc00)
        external/com_github_libp2p_go_libp2p_pubsub/gossipsub.go:1035 +0x835
github.com/libp2p/go-libp2p-pubsub.(*PubSub).publishMessage(0xc006716000, 0xc006701a9c?)
        external/com_github_libp2p_go_libp2p_pubsub/pubsub.go:1168 +0x51
github.com/libp2p/go-libp2p-pubsub.(*PubSub).processLoop(0xc006716000, {0x204d1d8, 0xc00102c080})
        external/com_github_libp2p_go_libp2p_pubsub/pubsub.go:610 +0xb66
created by github.com/libp2p/go-libp2p-pubsub.NewPubSub
        external/com_github_libp2p_go_libp2p_pubsub/pubsub.go:322 +0xdea
```

**seamonkey82** 06:30
Panic in prysm-geth
```
panic: send on closed channel
        panic: close of closed channel

goroutine 354 [running]:
github.com/libp2p/go-libp2p-pubsub.(*PubSub).processLoop.func1()
        external/com_github_libp2p_go_libp2p_pubsub/pubsub.go:534 +0x74
panic({0x1889c20, 0x2037c50})
        GOROOT/src/runtime/panic.go:838 +0x207
github.com/libp2p/go-libp2p-pubsub.(*GossipSubRouter).doSendRPC(0xc000000f00, 0xc0132ad260, {0xc00be8b2c0, 0x27}, 0xc003d76e00?)
        external/com_github_libp2p_go_libp2p_pubsub/gossipsub.go:1189 +0x3e
github.com/libp2p/go-libp2p-pubsub.(*GossipSubRouter).sendRPC(0xc000000f00, {0xc00be8b2c0, 0x27}, 0xc0132ad260)
        external/com_github_libp2p_go_libp2p_pubsub/gossipsub.go:1161 +0x509
github.com/libp2p/go-libp2p-pubsub.(*GossipSubRouter).flush(0xc000000f00)
        external/com_github_libp2p_go_libp2p_pubsub/gossipsub.go:1764 +0x85
github.com/libp2p/go-libp2p-pubsub.(*GossipSubRouter).heartbeat(0xc000000f00)
        external/com_github_libp2p_go_libp2p_pubsub/gossipsub.go:1594 +0xbf7
github.com/libp2p/go-libp2p-pubsub.(*PubSub).processLoop(0xc000283000, {0x204d1d8, 0xc003e0e540})
        external/com_github_libp2p_go_libp2p_pubsub/pubsub.go:619 +0xbb7
created by github.com/libp2p/go-libp2p-pubsub.NewPubSub
        external/com_github_libp2p_go_libp2p_pubsub/pubsub.go:322 +0xdea
```

**seamonkey82** 06:33
Panic in nimbus-erigon
```
../csu/libc-start.c(308)
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/vendor/nim-libp2p/libp2p/stream/bufferstream.nim(452) main
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/vendor/nim-libp2p/libp2p/stream/bufferstream.nim(445) NimMain
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(2147) main
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(2015) handleStartUpCmd
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(1837) doRunBeaconNode
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(1627) start
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/beacon_chain/nimbus_beacon_node.nim(1571) run
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/vendor/nim-chronos/chronos/asyncloop.nim(279) poll
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/vendor/nim-chronos/chronos/asyncfutures2.nim(365) futureContinue
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/beacon_chain/gossip_processing/block_processor.nim(493) runQueueProcessingLoop
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/vendor/nim-chronos/chronos/asyncfutures2.nim(219) complete
/home/seamonkey/Downloads/merge-testnets/ropsten-beacon-chain/nimbus-eth2/vendor/nimbus-build-system/vendor/Nim/lib/system/excpt.nim(610) signalHandler
SIGSEGV: Illegal storage access. (Attempt to read from nil?)
```


### 2022-07-03

**tersec** 00:30
is this before or after https://github.com/status-im/nimbus-eth2/pull/3793/commits/e1e15e1de611cff3ef9b6b341d294dc97f092936 ?

**seamonkey82** 02:12
Before.  All nimbus pairs are synced and attesting now.

**seamonkey82** 10:44
Following up on this - switching nimbus to use ws completely eliminated these errors.

**seamonkey82** 10:47
[attachment: message.txt]


### 2022-07-04

**_shemnon** 16:38
I think a strict prohibition on additional fields will push the RPC standard to calcify earlier than is healthy.  There needs to be a way to add in-development and experimental data for future evolution.  It also makes it difficult for clients (both EL and CL) to provide value-added features outside of the engine pairing.  "revert reason" is an excellent example of this, a critical value add to end users but not a standard field in transaction receipts.

**_shemnon** 16:39
I was going to propose that all non-standard and experimental fields start with `X` or `X-` but that is now frowned upon by the IETF - https://www.rfc-editor.org/rfc/rfc6648.html#appendix-B

**seamonkey82** 22:33
https://github.com/hyperledger/besu/issues/4052


### 2022-07-05

**fab_10** 09:14
Hi <@892053833121923094> , just created this PR (https://github.com/ethereum/hive/pull/592) to increase the invalid ancestor timeout tests a little bit so Besu can pass them

**schone_wizard** 13:57
is there a watching by ethstaker this time for Sepolia merge?

**yorickdowne** 14:10
That's a question for the ethstaker Discord. And yes there will be. We will likely start half an hour before whatever time bordel.wtf predicts.

**schone_wizard** 14:18
thanks <@219015859182632960>

**marioevz** 15:39
Thanks Fabio, I approved but we need <@194432762315407360> to help us merge

**fab_10** 15:51
<@892053833121923094> just opened an issue for a problem that prevents test execution at least on Besu https://github.com/ethereum/hive/issues/593

**marioevz** 15:52
I'm taking a look, thanks!

**lightclient** 15:59
How do you propose we balance both the desire for broad compatibility across clients and the ability to evolve the apis? I lean towards clients simply introducing new methods if they want different functionality, preferably with a non-`eth` prefix

**lightclient** 16:01
IMO optional values within standardized methods makes it too easy for tooling to simply use those values without considering that not all clients support it

**robocopsgonemad** 16:53
issue is being tracked here:  https://github.com/hyperledger/besu/issues/3921


### 2022-07-06

**seamonkey82** 03:26
[attachment: message.txt]

**seamonkey82** 04:01
ropsten-teku-besu doing the same.
```
2022-07-05 23:59:42.911-04:00 | vert.x-worker-thread-0 | WARN  | EngineExchangeTransitionConfiguration | Configured terminal block hash 0x5010949c3acdf1d076c9e4ee8aedbb539aca48ebe19638330bc02c5b1bfb953d does not match value of consensus client 0x0000000000000000000000000000000000000000000000000000000000000000
```
```
2022-07-05 23:58:43.834 ERROR - Merge       *** Transition Configuration error: local TerminalTotalDifficulty and TerminalBlockHash not matching remote Execution Client values
  local  configuration: TransitionConfiguration{terminalTotalDifficulty=0x00000000000000000000000000000000000000000000000000b1a2bc2ec50000, terminalBlockHash=0x0000000000000000000000000000000000000000000000000000000000000000, terminalBlockNumber=0}
  remote configuration: TransitionConfiguration{terminalTotalDifficulty=0x00000000000000000000000000000000000000000000000000b1a2bc2ec50000, terminalBlockHash=0x5010949c3acdf1d076c9e4ee8aedbb539aca48ebe19638330bc02c5b1bfb953d, terminalBlockNumber=12350712}
```

**seamonkey82** 04:04
ropsten-lodestar-besu is the only besu pair that isn't doing this now.

**seamonkey82** 04:49
Adding `--terminal-block-hash-override 0x5010949c3acdf1d076c9e4ee8aedbb539aca48ebe19638330bc02c5b1bfb953d` and `--terminal-block-hash-epoch-override 0` in lighthouse results in besu throwing a different error.

```
2022-07-06 00:36:29.407-04:00 | vert.x-worker-thread-19 | ERROR | JsonRpcExecutorHandler | Error streaming JSON-RPC response
io.netty.channel.StacklessClosedChannelException
        at io.netty.channel.AbstractChannel$AbstractUnsafe.write(Object, ChannelPromise)(Unknown Source)
```

**daniellehrner** 08:40
<@425572898787426305> We have updated the genesis file for Ropsten to include the `terminalBlockHash` and `terminalBlockNumber`. This is causing the errors mentioned above, because the CL clients have the original configuration pre-merge. What is the expected behavior? 

In my opinion it makes sense to update those values post-merge, but as long as one of the CL clients decides not to do it, or does it at a later point, we will always create these error messages in the logs, even though this config change does not affect the correct behavior of the clients.

**ajsutton** 08:42
I think the key is to differentiate between terminalBlockHash and terminalBlockNumber being set as part of the override mechansim (should be used in config response) vs just being set to the block that happened to be picked and finalized in order to simplify finding peers etc (should not be used in config response).

**mariusvanderwijden** 08:43
Post merge I would vote to just remove the `exchangeTransitionConfiguration` call

**m.kalinin** 08:49
Yes, as Adrian mentioned, `exchangeTransitionConfiguration` should return TBH override values. And yes this method is the first candidate for removal post-Merge

**daniellehrner** 08:50
Ok, understood. Then we will make sure to serve those on a `exchangeTransitionConfiguration` call. Thank you!

**0xsileo** 13:30
hey all, I've been validating on the kiln network for a while, how (if it's possible) can I proceed to withdraw to my EL address ? I didn't find a guide online

**m.kalinin** 13:31
There are no withdrawals on the beacon chain yet. Its mechanism is currently in the design stage and will be shipped after the Merge

**0xsileo** 13:33
ok, because I'd like to stop my validator and test something else, but I think I'll get slashed if I just shut it down, is that correct?

**schone_wizard** 13:34
you'll leak forever until you get down to 16ETH and then get kicked out of validating

**schone_wizard** 13:34
but who cares, its a testnet

**m.kalinin** 13:36
If you want to gracefully shut down your validator you should send `ValidatorExit` message

**schone_wizard** 13:55
when do we ideally test goerli assuming success here today?

**schone_wizard** 13:55
test=merge

**0xsileo** 14:01
ok so that lets me shutdown my validator and withdraw just using my address when withdrawals are enabled ?

**m.kalinin** 14:03
yes, exactly. If it's ETH1 address then as per current design it will be withdrawn automatically once withdrawals are enabled. if it's a BLS creds then you'd need to update it with execution address to get it done

**0xsileo** 14:07
perfect, what's BLS btw ?

**gaming_in_rust** 14:08
[attachment: 20220706_160756.jpg]

**gaming_in_rust** 14:08
Getting quite a few of these with geth-lighthouse


### 2022-07-07

**fab_10** 08:37
unfortunately it seems that raising the timeout to 25 seconds is not enough on hivetests2.ethdevops.io executor, do you think it is now possible to remove the timeout override for these tests and use the default?

**daniellehrner** 08:49
Congratulations to Erigon for being the first to pass all the engine tests 🎉

**lukaszrozmej** 10:28
this is also needed for Nethermind

**marioevz** 13:49
I see on hivetests2 that the 114 tests are completing, do you mean that the executor is doing something slower than you expected ?

**funnygiulio** 14:11
Hello everyone, shouldn't we perhaps put some efforts in making the UX for running an EL-CL a bit better, post-merge?

**funnygiulio** 14:11
I mean something like a default bootstrap node for checkpoint-sync and such, it seems to me very concernig that nodes operator could not get right the node configuration neither in ropsten and sepolia

**funnygiulio** 14:12
I think it might be a pretty big issue if it also happen on mainnet with rocket pool or lido and it is also very concerning how everyone just assumed it will just "work" on mainnet when we never saw it working

**yorickdowne** 14:50
The issue with Sepolia is that folx got confused with the needed ttd change. That ux won’t be used for mainnet. One announced ttd and no changes, is the intent afaik.

**fab_10** 15:04
It is Besu that needs some more time to complete the "Invalid Ancestor Chain Re-Org", that are now passing for me, so I suggest to remove the timeout override for these tests, that was introduced some time ago, when all the client were failing them, but now should be safe to remove, since more client are passing them

**schone_wizard** 15:15
but sepolia had a one TTD announced and that's it too...

**fab_10** 15:16
It is Besu that needs some more time to

**schone_wizard** 15:17
maybe it would be better to have a default URL or something that provides a TTD for those who aren't using the manual ttd override

**schone_wizard** 15:18
so if you dont specify an override, your CL and EL clients go to that ethereum.org url and get the TTD we should all ideally be on

**yorickdowne** 15:26
No, Sepolia had two announced. First a very high one, then the correct override.

**schone_wizard** 15:26
i must have missed the original one? what were the two numbers i'm curious

**yorickdowne** 15:27
The ttd is baked into the clients. For Goerli And mainnet, expect clients to release with the final ttd and not adjust later. At least that’s the intent.

**yorickdowne** 15:28
Both numbers are here: <https://blog.ethereum.org/2022/06/30/sepolia-merge-announcement/>

**yorickdowne** 15:29
That this is something that people can, and did, miss, is the point.

**yorickdowne** 15:29
This is specific to Ropsten and Sepolia though. A miner cant trololol mainnet and 2x or more the hashrate there.

**yorickdowne** 15:30
For mainnet, because hashrate is near a petahash, announcing a ttd and then letting it play out is entirely reasonable

**schone_wizard** 15:32
ah i guess i joined late enough to only see the ``17000000000000000`` number and used that

**schone_wizard** 15:32
its annoying that this late in the game with Ropsten behind us, people still missed setting a TTD

**schone_wizard** 15:32
but okay i guess thats life

**schone_wizard** 15:33
any word on when Goerli is going to be merged?

**yorickdowne** 15:33
Soon(tm)

**yorickdowne** 15:35
Some discussion tomorrow. <https://github.com/ethereum/pm/issues/562>

**yorickdowne** 15:36
Acd after that is the 21st, so as early as then you might see intent to discuss possibly announcing a ttd.

**schone_wizard** 15:38
cool, i'll join that call on youtube

**schone_wizard** 15:38
thank you <@219015859182632960>

**dirigible6945** 18:18
Goerli, the mainnet dry run. Exciting


### 2022-07-08

**seamonkey82** 16:34
Invalid block hash in prysm-besu
```
2022-07-08 12:31:48.385-04:00 | vert.x-worker-thread-0 | INFO  | EngineNewPayload | New payload: number: 12552175, hash: 0x1ca8224f084e91262b69fa53906b1b4c312435b2f8c2697dab10f30526ea2411, parentHash: 0xfdaffa571f8e8bb25f4e9ea84b85d5cfa778ebe48f3f7b600bf425b586e5ef93, latestValidHash: null, status: INVALID_BLOCK_HASH
```
```
[2022-07-08 12:31:48] ERROR sync: Could not handle p2p pubsub error=could not verify new payload: received an INVALID_BLOCK_HASH payload from execution engine
could not process block
github.com/prysmaticlabs/prysm/beacon-chain/blockchain.(*Service).ReceiveBlock
        beacon-chain/blockchain/receive_block.go:46
github.com/prysmaticlabs/prysm/beacon-chain/sync.(*Service).beaconBlockSubscriber
        beacon-chain/sync/subscriber_beacon_blocks.go:32
github.com/prysmaticlabs/prysm/beacon-chain/sync.(*Service).subscribeWithBase.func1
        beacon-chain/sync/subscriber.go:190
runtime.goexit
        GOROOT/src/runtime/asm_amd64.s:1571 topic=/eth2/3cfa3bac/beacon_block/ssz_snappy
```

**timbeiko** 16:35
What network <@474451342094499868> ?

**seamonkey82** 16:35
ropsten

**timbeiko** 16:36
Could this be caused by the Besu DB issue that was mentioned on ACD today?

**marioevz** 17:43
Hey Folks, have a question of the CLs: what is currently being used for `SafeBlockHash` ? I thought I would find the last block of the justified epoch, but I'm getting some other hash

**ralexstokes** 18:14
try the first block?

**ralexstokes** 18:15
the way we assemble checkpoints of epoch boundary blocks it is the first block of an epoch, not the last

**ralexstokes** 18:15
i also am not sure the status of `safe block hash == justified`

**marioevz** 18:17
yes, sorry, it's not the last block (I assumed it was), it's the execution payload on the roots returned by `/eth/v1/beacon/states/head/finality_checkpoints`

**marioevz** 18:18
then compare `finalized` to `FinalizedBlockHash`, and `current_justified` to `SafeBlockHash`

**marioevz** 18:19
it's working for Teku for example, but not for Lighthouse

**ralexstokes** 18:20
its a minor gotcha in the protocol 😅

**ralexstokes** 18:21
yeah im not sure all clients have implemented the `current_justified` for that field

**ralexstokes** 18:21
some may have but i can't recall if we landed on this being a blocker for the merge or not

**marioevz** 18:23
I understand, it's not set in the spec so I think I cannot verify this in the tests, finalized is working ok though

**marioevz** 18:25
It just says `the "safe" block hash of the canonical chain under certain synchrony and honesty assumptions` 🤔

**ralexstokes** 18:47
yeah there is some research into what these assumptions should be to provide pareto-style re-org safety

in the mean time i think think we were either gonna return an empty hash or just the latest justified hash

**potuz** 18:59
There were some discussions about this a while ago and Mikhail pointed out that whatever conditions we choose, they will at the very minimum assume synchrony and honesty assumptions that were the initial case in the safe head idea, so that the justified checkpoint could not be reorged. So we return the current justified checkpoint (although internally I tried to get to return finalized here instead)


### 2022-07-11

**m.kalinin** 09:33
Justified block hash as safe block hash is in the spec: https://github.com/ethereum/consensus-specs/blob/dev/specs/bellatrix/fork-choice.md#safe_block_hash. We can and we should be checking it in Hive. There are no consensus-spec-tests covering this requirement which could be convenient way of testing it, there is an issue about that. cc <@539495253418180618> <@892053833121923094> <@755590043632140352>

**m.kalinin** 09:41
The following seems to be the right way to check it:
```
justifiedBeaconBlock = /eth/v1/beacon/blocks/justified
safeBlockHash == justifiedBeaconBlock.body.executionPayload.blockHash
```
Not sure if it's easy to obtain `safeBlockHash` by any `eth_` method call. Probably we can do an indirect comparison using e.g. `parentHash` values, like `eth_getBlockByNumber("safe").parentHash == justifiedBeaconBlock.body.executionPayload.parentHash`


### 2022-07-14

**marioevz** 17:51
Hi all, <@360491619402776577> has been helping us on some hive updates to the "Invalid Ancestor" tests in this PR:
https://github.com/ethereum/hive/pull/560
Basically all tests would now get the invalid payload retrieved from p2p via Sync, and ~~most of the clients are failing the tests again~~ some tests are failing again, but we think these are genuine new issues, so I wanted to share the results of running these changes before committing them.
You can see the logs here: https://github.com/ethereum/hive/pull/560#issuecomment-1184730752

**daniellehrner** 20:04
Did <@425572898787426305> verify the changes as well?  He was the one bringing up the attack vector, so I would like to make sure that the tests still cover that.

**marioevz** 20:29
In my opinion this implementation is more in line with the original idea of the attack scenario, the newPayload implementation was a workaround because we could not deliver invalid blocks via sync, but Marius wrote a node that now delivers them via p2p.

**marioevz** 21:53
Besu's hive run (https://hivetests2.ethdevops.io/viewer.html?file=results/besu/client-54563a8ecc04eda51f2643e40d0c496f41095b3029ac525e9b49ff8fdb83f0ab.log) failed with the following error:
```
java.lang.IllegalStateException: Attempt to start an already started BlockPropagationManager.
```
Running locally does not reproduce the issue. Has this been seen before ?


### 2022-07-15

**daniellehrner** 07:31
I have neither seen that before. Thank you for mentioning it, I will look into it. 

In general we have some flaky behavior that I cannot reproduce locally. I've opened 2 issues for that:

https://github.com/ethereum/hive/issues/602
https://github.com/ethereum/hive/issues/603

**marekm3498** 07:37
https://github.com/ethereum/hive/issues/602 hmmm this test is flaky in Nethermind too

**m.kalinin** 11:56
This implementation looks good to me 👍

**marioevz** 14:08
Thanks I'm taking a look on both issues

**tersec** 14:48
msf9 hasn't finalized for a day?

**parithosh** 14:50
Yea, we were just above the needed amount for finality. Some more nodes went offline for some testing so we're below now. Once they come back up, we'd finalize again.


### 2022-07-19

**dpcexau0570** 01:12
Hi Everyone, just letting you know that we have the following Goerli and Sepolia resources live and ready to use:

SEPOLIA - Faucet, RPC and other resources can be found on the page linked below:
https://sepolia.dev/
Quick links
Faucet: https://faucet.sepolia.dev/
RPC:` https://rpc.sepolia.dev`

GOERLI - Faucet, RPC and other resources can be found on the page linked below:
https://goerli.dev/
Quick links
Faucet: https://faucet.goerli.dev/
RPC: ` https://rpc.goerli.dev`

**daniellehrner** 09:27
On sepolia.dev there is a small leftover from pre-merge times. It still says:
> Consensus Engine: Ethash (PoW)

**tersec** 09:36
https://forkmon.mainnetshadowfork9.ethdevops.io/ shows a title of "MSF7"?


### 2022-07-20

**dpcexau0570** 00:31
Thank you for letting us know, this has been fixed up 🙂

**tersec** 01:24
https://sepolia.beaconcha.in/validator/273 (e.g., but in general, `/validator/`) show "Internal server error"

**tersec** 01:25
same on `ropsten.beaconcha.in/validator/foo`

**butta** 07:39
sorry, we just fixed


### 2022-07-21

**seamonkey82** 14:56
Periodically seeing this in all of my ropsten-teku instances now.  Same hash for all of them.
```
2022-07-21 10:53:00.508 ERROR - Could not find latest valid execution payload hash (0xfa87aa1b3ee36c763fb5b083aa3fed49fd037371ffc4949b03f894fcf5c3c099) in the non-finalized chain. Optimistic sync may have finalized an invalid transition block.
```

**ryanleeschneider** 15:14
^ I'm not seeing that error am am seeing bad blocks like this one recently, running teku/geth on ropsten:

```
INFO [07-21|15:06:38.133] Chain head was updated                   number=12,637,518 hash=3985ff..42ee6a root=3b6ba1..9f152a elapsed=1.96124ms
2022-07-21 15:06:40.488 INFO  - Slot Event  *** Slot: 374433, Block: de313e08506597ab7e39c1058044fe0f159bf7e36023ccddc15a1872c109a73a, Justified: 11700, Finalized: 11699, Peers: 16
ERROR[07-21|15:06:48.457]
########## BAD BLOCK #########
Chain config: {ChainID: 3 Homestead: 0 DAO: <nil> DAOSupport: true EIP150: 0 EIP155: 10 EIP158: 10 Byzantium: 1700000 Constantinople: 4230000 Petersburg: 4939394 Istanbul: 6485846, Muir Glacier: 7117117, Berlin: 9812189, London: >
Number: 12637519
Hash: 0xf81f46149a0aa8139091651b2cd20f376cb023a1c320d85b07392aa8347d2e63
Error: could not apply tx 8 [0x5d7c132dbcab7511b78de0fad3d4a37988b438bd50db5f77e63213b691dd1c1f]: invalid chain id for signer
##############################

WARN [07-21|15:06:48.457] NewPayloadV1: inserting block failed     error="could not apply tx 8 [0x5d7c132dbcab7511b78de0fad3d4a37988b438bd50db5f77e63213b691dd1c1f]: invalid chain id for signer"
```

**mariusvanderwijden** 15:15
Is this a canonical block? Or a real bad block?

**ryanleeschneider** 15:17
I _think_ its a real bad block but need to dig in more, first time looking at ropsten logs since right after the merge as I kind of forgot that network 🙂

**ryanleeschneider** 15:17
I'll make a thread above.

**tersec** 18:24
https://kiln.themerge.dev/ points to https://beaconchain.kiln.themerge.dev/ which shows "503 Service Temporarily Unavailable" -- is that supposed to still be running, and if not, should `kiln.themerge.dev` point somewhere else?

**ryanleeschneider** 18:47
I mentioned this in the "Bad Blocks" thread above but I think worth calling out separately here: seems like geth seems to silently convert `Block.Header.Difficulty = nil` to `Block.Header.Difficulty = 0` when importing blocks.

**parithosh** 18:49
It is the right URL, We'll look into getting it back up

**dirigible6945** 21:07
any update on the participation of today's GSF?

**ajsutton** 22:10
Yep someone mentioned that last night and it turns out to be a bug in teku.  It *is* an invalid block and Teku winds up doing exactly the right thing, except that we log that error in the process.

**djrtwo** 22:12
Is  this the erigon produced invalid block being investigated? (Looks like included bad chainid tx)

**ajsutton** 22:13
Yes I think so.  I only saw this briefly after ACD last night so didn't look into why the block was bad but besu and geth on multiple nodes agreed it was bad and the explorer said the slot was missed.  It was an erigon block I saw so probably the same issue discussed in the thread.

**djrtwo** 22:14
Cool cool


### 2022-07-25

**marioevz** 16:36
Hey folks, just a heads up that the `iat` deadline of the jwt in hive tests is being updated in this PR: https://github.com/ethereum/hive/pull/614
According to the latest change of the specs to 60 seconds.
So tests might start failing if the client has not updated yet

**obone1** 20:22
Hey all - does anyone have a good guide for setting up Geth-Lighthouse node on Goerli?

**yorickdowne** 21:52
One option: <https://github.com/eth-educators/eth-docker/blob/merge-getready/MERGE-READY.md>

**yorickdowne** 21:53
Keep in mind Geth hasn't released a merge-ready client yet. Use an override TTD for now, or wait for the next Geth release

**ravensslayer** 21:54
clients will be out before friday?

**mariusvanderwijden** 21:54
Yes, releases will be out by tomorrow, wednesday latest


### 2022-07-26

**robocopsgonemad** 15:40
I am assuming we didn't do a mergeNetSplit fork for Ropsten because it is deprecated, so Sepolia is the first net we've got one for. Is there any value in doing it on Ropsten anyway for testing? I am currently struggling with Besu maintaining peers on Ropsten once we enable the code that disconnects PoW peers, and was wondering if anyone else sees value in a forkId for a soon-to-be-deprecated Ropsten.

**marioevz** 17:18
Hey all, I recently made a change in the Hive Engine suite to separate the tests into sub test suites, and just realized the naming is not very obvious in the https://hivetests2.ethdevops.io/ page: What was before `engine`, is now `engine` + `auth` + `sync` + `transition`.

I have a PR to change these names for it to be more obvious they are part of the Engine simulator here: https://github.com/ethereum/hive/pull/620
So the names will be `engine-api`, `engine-auth`, `engine-sync` and `engine-transition`...

`--sim ethereum/engine` still runs all the tests from all of these suites, so no CI changes are necessary...

Feedback welcome 👍

**timbeiko** 17:36
> I am currently struggling with Besu maintaining peers on Ropsten once we enable the code that disconnects PoW peers
right, I feel like if we truly want to treat it as deprecated, then this is maybe a feature and not a bug? Otherwise, people will keep using it and we won't be able to sunset it.

**daniellehrner** 19:02
In my opinion as long as we support it, we should provide the best user experience possible. And not finding peers will be blamed on the clients not on the network itself.


### 2022-07-27

**sky.cactus** 03:52
Ropsten is *not* supported anymore IIUC.

**sky.cactus** 03:52
It'll keep running as long as it runs because it is censorship resistant and we can't turn it off, but it isn't receiving anymore updates I believe.

**ajsutton** 04:01
It'll keep running because there's a bunch of client teams and the EF still running validators for it too... If we want to kill it we should probably stop doing that.

**sky.cactus** 04:08
This wouldn't actually stop it though, it would just stop finalizing until enough validators leak out right?  Then it would go back to finalizing with the remaining validators.

**ajsutton** 04:10
It would massively cripple it given we run something like 90% of the validators.  It would continue progressing and leak out that 90% eventually but in the mean time would miss 90% of the blocks which will significantly reduce its usability.

**daniellehrner** 05:13
The official shutdown is Q4 2022. Which is very close, but it’s still supported.

https://blog.ethereum.org/2022/06/21/testnet-deprecation/

**sky.cactus** 05:16
> Ropsten, Ethereum’s longest-lived proof-of-work testnet, has transitionned to proof-of-stake. It will be shut down in Q4 2022.
Hmm, what does it even mean to "shutdown" a testnet with public validators?

**sky.cactus** 05:17
Is it just that the EF has committed to continue running its clients until then?

**killari.** 05:21
thats how I would understand it, EF would no longer support it

**parithosh** 07:11
Yea it means we would just exit the EF validators for Kiln & Ropsten in Q4. If someone wants to maintain their own validators and wait for ours to exit out, that's perfectly fine.

**tersec** 08:46
it also might become more difficult for others to join if client software (CLs and ELs) start dropping built-in support for it

**timbeiko** 14:39
Yes, and I also think other client teams will shut down their validators too as they are basically just a cost that these teams pay. Of course, anyone is free to take over the network. That said, a bunch of teams reached out about this when we first announced it and none of them ended up doing it

**cmamcmam** 18:47
Does anyone know of anywhere I can get Goerli ETH to set up a validator node before the switch to PoS? I’ve been using different faucets over the last few days that are only “dripping” ETH and have managed to get up to 14.85 ETH, but the main one I was using - the PoW one - appears to be empty now. Any help here would be GREATLY appreciated!

**seamonkey82** 20:25
Reposting here for visibility, as the besu Discord channel is a bit noisy at the moment.

I was seeing this warning repeatedly in goerli-teku-besu.  It eventually went away. What does it mean?
```
2022-07-27 11:54:00.229-04:00 | vert.x-worker-thread-4 | WARN  | BackendQuery | Zombie backend query detected [ matchingLogs - blockIsOnCanonicalChain ], aborting process.
```

**seamonkey82** 22:18
#goerli-prater on the ethstaker Discord
https://discord.gg/5Wcpj5hr

**Deleted User** 22:46
hey any info on this yet? i get them zombie errors too, repeatedly, including concurrent verbosity-storm in teku, also they abate when i stop teku. i obv have no idea but think its when teku-besu try to do their engine dance. i read that besu wont do its moves until besu has TTD baked into the release, but it also doesnt work after updating to besu to RC3 (which should have goerli ttd)..

**cmamcmam** 22:46
Thanks for the info Sea Monkey. Much appreciated 😀


### 2022-07-28

**ryanleeschneider** 00:14
FWIW I haven't seen these errors running RC2 w/ `export BESU_OVERRIDE_GENESIS_CONFIG terminalTotalDifficulty=10790000` to set the TTD manually, I also haven't seem the errors (yet) w/ RC3 but just updated to it a couple minutes ago.

I'm not too familiar w/ the besu codebase but AFAICT the log message you are seeing is originating here: https://github.com/hyperledger/besu/blob/a5dd7b86b2ee64b7b756ca346c238384f04ca273/ethereum/api/src/main/java/org/hyperledger/besu/ethereum/api/query/BlockchainQueries.java#L777 which if I understand the code correct (big if!) seems to be related to serving `eth_getLogs` RPCs, are your nodes perhaps get overloaded w/ too many/too large of a block range w/ these RPCs?  Regardless it doesn't _appear_ to be Merge related so this channel might not be appropriate location to discuss.

**daniellehrner** 10:10
I've started a thread to investigate it on the Hyperledger Discord: https://discord.com/channels/905194001349627914/1001880964642914334/1002148107657691176

**m.kalinin** 10:24
It's been a while but I have finally submitted a PR, https://github.com/ethereum/consensus-specs/pull/2958

**daniellehrner** 11:10
There are two flaky tests for Besu on https://hivetests2.ethdevops.io. I cannot reproduce the issue locally and don't see any error in Besu's log file. Is it possible to increase the log level to 4 for Besu when running the enginge tests? 

One of the flaky test is this one: https://hivetests2.ethdevops.io/?page=v-pills-results-tab&suite=1658996328-2f59c22ed148a48c7cabb2b87e36bbd1.json

**ryanleeschneider** 14:27
Has anyone else noticed that recently goerli is having a _lot_ of 1 block reorgs?  Anecdotally, looking at my logs, seems like almost _every_ block is being imported 3 different times, (this is from a non-signer regular geth 1.10.21 node):

```
INFO [07-28|14:13:02.361] Imported new chain segment               blocks=1   txs=1    mgas=0.021   elapsed=1.031ms     mgasps=20.368   number=7,305,656 hash=842afe..668ff0 dirty=0.00B
INFO [07-28|14:13:02.897] Imported new chain segment               blocks=1   txs=21   mgas=5.514   elapsed=33.166ms    mgasps=166.242  number=7,305,656 hash=23efae..cbd454 dirty=0.00B
INFO [07-28|14:13:03.179] Imported new chain segment               blocks=1   txs=20   mgas=5.493   elapsed=30.399ms    mgasps=180.682  number=7,305,656 hash=85bb0b..58f945 dirty=0.00B
```

I'm assuming this is an issue w/ one or more of the Clique validators? Ours looks fine, but for example I can see that our validator tried and failed to mine the above block multiple times, presumably because one or more of the others were offline, logs here: https://gist.github.com/ryanschneider/124fb99b9d97190db106fc00d775ce53

Anyways, the main reason I bring this all up here is I've no idea if this will make the merge transition more difficult, or where the best place is to get in touch w/ the other Goerli Clique signers these days.

**parithosh** 14:45
I think a couple of them are still on gitter?

**mariusvanderwijden** 14:57
Reorgs on goerli are extremely common (due to small blocktime)

**seamonkey82** 15:45
Validators for all client pairs ready to go on Goerli.
https://seamonkey.tech/goerli/goerli_validators.html

Tmuxinator config that loads it all:
https://seamonkey.tech/goerli/goerli.yml


### 2022-07-29

**mlp_v65n6** 02:40
Does anyone know how to get 32+ Goerli ETH to test through the Goerli / Prater merge?  I had a good samaratin give me Ropsten ETH to allow testing running a validator there which was great.  The faucets all are very laborious to get test ETH.  Thanks for any help!

**tersec** 18:25
Is there going to be an analogous central site as https://kiln.themerge.dev/ for Goerli/Prater, linking to the block explorer(s), launchpad-guide, etc all in one place to point people to?

**parithosh** 18:41
We have https://goerli.net/ and https://sepolia.dev/

Both community run 😄


### 2022-08-02

**m.kalinin** 13:14
I've recently submitted a PR with "No viable head due to optimistic sync" test scenario, https://github.com/txrx-research/TestingTheMerge/pull/12

I am keen to any input on this scenario, especially on the ideas about extending this scenario to cover the case of not only handling "no viable head" case correctly but also checking that CL is recovering from this state after importing viable chain


### 2022-08-04

**jc6763** 23:33
Hi, What are the prater explorers? Or there’s only one? (Didnt find others on goerli.net)

**.paulharris** 23:35
https://prater.beaconcha.in/ what you're looking for?

**jc6763** 23:36
Yeh that’s the one i know… but want to check it against another one/s.   (Also great job on teku!)

**.paulharris** 23:37
ah fair, im not sure i know of any others but you can request blocks etc via api pretty reasonably if you're looking at things like block roots...

**.paulharris** 23:37
infura has prater configuration, so i use that a bit to get specific things, but no real visualization per-say, all api

**.paulharris** 23:38
always happy to hear feedback on teku 🙂 glad you like it 🙂


### 2022-08-05

**seamonkey82** 06:11
Post-Bellatrix, I'm seeing this error in goerli-lodestar-geth and goerli-nimbus-geth.  However, validators for both are still able to successfully attest.
```
WARN [08-05|00:31:51.728] Merge is configured, but no beacon client seen. Please ensure you have one available before the transition arrives! eta=5d16h26m
```

**m.kalinin** 06:38
I would assume CL doesn't make regular `exchangeTransitionConfiguration` calls which makes geth think that no CL is communicating with it

**ryanleeschneider** 15:19
Speaking of ETA messages: I thought for sure that for the Sepolia and Ropsten merge either geth or teku was routinely announcing the ETA to TTD in my logs, but I'm not seeing anything in my prater/goerli logs.  Am I misremembering that as a feature or does it come closer to the TTD, or perhaps I'm scanning for the wrong message?  I confirmed here that the engine API traffic all looks correct: https://discord.com/channels/595666850260713488/892088344438255616/1004883674342359133

edit: just found via an internal thread that the ETA isn't displaying correctly due to the low TD delta per block in Clique.


### 2022-08-08

**potuz** 16:05
<@291925846556540928> probably better the combo here than polluting your PR. I changed the code in prysm to use bits instead of balances. If there's a spectest vector with <https://github.com/ethereum/consensus-specs/pull/2967> we will fail it and I don't think we should fix this. And even if we were to fix this, certainly don't want to touch that code a release from mainnet merge

**potuz** 16:07
We got the fuzzing tests and when we realized it was due to a bogus beaconstate, we decided to maintain our correct behavior as per-spec. I feel such a vector will impose implementation rather than specification.

**potuz** 16:07
The right thing to do here is to fuzz with valid input parameters

**djrtwo** 16:09
This case keeps being hit on fuzzing. Although it requires a degenerate state to trigger, it would be a bug amplification vector to cause a chain split once the attacker can create the degenerate state

Id like to get it cleaned up

**djrtwo** 16:09
We have no formal definition of "correct state"

**djrtwo** 16:10
So I think clients should implement the logic as specified instead of relying on some abstract definition of unreachable state

**potuz** 16:11
I would adopt a formal definition of correct state as one that can be obtained from Genesis by applying state transition. It's easy to define and then to impose behavior on a state you need to produce the state transitions that led to it

**djrtwo** 16:11
The bit logic on prysm currently assumes "x is unreachable, thus I'd equivalent". I don't think we should be in the habit of making "x is unreachable" claims because it makes  reasoning more difficult

**djrtwo** 16:11
Ah but we'd have to explore all state spaces to define this!

**djrtwo** 16:12
And would greatly restrict testing to those tests that we can finagle into certain shapes

**djrtwo** 16:12
Which is hard

**potuz** 16:12
I disagree, I don't think the spec should make assumptions as to how are the internal functions of clients laid out. For us splitting balances and bits is an important optimization in computing unrealized justification

**djrtwo** 16:30
I'm not making assumptions about how code is laid out. I'm making a claim that your code is not the same logic unless you assume bounds on the prestate

**djrtwo** 16:30
Which the spec does not

**potuz** 16:47
I claim the spec does have this bound by defining a genesis state and a state transition. If I can formally prove that this situation cannot happen then would it be acceptable? I mean if we didn't have execution specs but a yellow paper then this would be a non issue. I believe these are one of those situations that Colvin was arguing were specification leaks into implementation

**potuz** 23:14
Kept thinking about this and although I maintain that this should not be tested at all and we should not change our behavior here, I would rather we **don't** agree in this hypothetical situation than risking agreeing on a bogus state


### 2022-08-11

**ryanleeschneider** 02:10
Anyone else seeing issues w/ erigon/teku on goerli/prater?  Seems like our pairs are spinning on waiting for each other for something.  Running `thorax/erigon:v2022.07.04` and `teku:22.7.0`

Erigon:

```
[INFO] [08-11|02:07:44.459] RPC Daemon notified of new headers       from=7382819 to=7382820 header sending=13.767µs log sending=280ns                                                          [INFO] [08-11|02:07:44.459] [1/16 Headers] Waiting for Beacon Chain... 
```

Teku:

```
2022-08-11 02:07:40.339 INFO  - Slot Event  *** Slot: 3639638, Block:                                                        ... empty, Justified: 113734, Finalized: 113733, Peers: 70         
2022-08-11 02:07:44.526 WARN  - Unable to import blocks because execution client is offline.                                                                                                    2022-08-11 02:07:49.615 WARN  - Unable to import blocks because execution client is offline.  
```

**ryanleeschneider** 02:23
^ FWIW took awhile but started progressing again

**schone_wizard** 02:57
Wonder what client is on a diff fork given the low vote rates

**yperbasis** 10:23
Could you share full Erigon's log please?

**yperbasis** 10:25
Also, there was a bug in Erigon version v2022.07.04. It's better to use v2022.08.01.

**yorickdowne** 10:29
I appear to have proposed an invalid block with a Lighthouse/Erigon combo. Erigon `devel` , `git_branch=alpha git_tag=v2021.10.03-1610-g7dabdc326-dirty git_commit=7dabdc3269f1e3b098fee5ab4d96ec843823a6fd`

**yorickdowne** 10:29
https://goerli.beaconcha.in/block/3639696

**yorickdowne** 10:30
Logs around the time of that block, if I am reading the UTC right

**yorickdowne** 10:30
[attachment: erigonlogs.txt]

**yperbasis** 10:37
Erigon had a bug with transaction indexing in v2022.07.04, which we fixed in v2022.08.01.

**yperbasis** 10:38
But your node is v2022.08.01, right?

**yorickdowne** 10:38
Let me just verify that was the actual version. I think it wasn't. One sec. I restarted this a few times, it'd grab from `alpha` each time

**yorickdowne** 10:39
OK yep that was the version, the one linked above. Whatever that commit translates to.

**m.kalinin** 10:41
It is weird that the tag has a date that is almost an year in the past

**yorickdowne** 10:42
I think that's a build artefact with how they do the alpha docker images

**yorickdowne** 10:43
`thorax/erigon                               alpha           b87a9f82686b   5 days ago      643MB`

**yorickdowne** 10:44
So that'd be v2022.08.01, yes

**funnygiulio** 11:03
There is no release with that fix yet

**funnygiulio** 11:03
It was not included

**funnygiulio** 11:04
We decided not to do a released with it since we wanted to test it, and then i think we forgot

**m.kalinin** 11:10
<@687974325072035882> Can you confirm that the version of Erigon from the Goerli release returns SYNCING if merge transition payload is build atop of a side fork block?

**funnygiulio** 11:54
If with that, you refer to the Terminal block then yes

**m.kalinin** 11:56
Yeah, a terminal block from a side fork, i.e. the one that hasn't been executed. You have mentioned previously that this logic has been patched to be capable of responding VALID/INVALID

**funnygiulio** 11:56
Below PoS we return SYNCING

**funnygiulio** 11:57
No, that was downloading blocks on the fly, that other one is still being worked on

**m.kalinin** 11:58
To clarify:
```
A <- CANONICAL_TB // This is the HEAD
 \
  <- SIDE_FORK_TB <- TRANSITION_PAYLOAD
```

What Erigon version from the Goerli release respond to `newPayload(TRANSITION_PAYLOAD)` given the above state of the client?

**funnygiulio** 11:59
If PoW block are involved we dont count them as side forks and just return SYNCING/ACCEPTED

**m.kalinin** 12:01
Got it, thanks

**funnygiulio** 12:08
Could that be the reason of the stall btw?

**funnygiulio** 12:08
Erigon process terminal blocks but could not process pos

**funnygiulio** 12:08
Another thing i noticed was that the issue presented with Teku

**m.kalinin** 12:09
Yes, if CL sees SYNCING response on `newPayload(mergeTransitionPayload)` it will wait for 128 slots to call `fcU` with this block and proceed with processing this chain

**m.kalinin** 12:10
What do you mean by "process terminal blocks" in this context?

**funnygiulio** 12:10
The last PoW block

**funnygiulio** 12:11
Which should be accessible by all clients pre merge anyway

**potuz** 12:17
Perhaps <@687974325072035882> can correct me, but my understanding here is different: erigon sends SYNCING/ACCEPTED for the POW TTD block which is not in PoS. So the CL will not send a `notify_newPayload(terminal_block)` for this block since it is not execution enabled. Then if the CL wants to sync the merge block in that branch it will send a `notify_newPayload(mergeBlock)`, Erigon is stuck cause it hasn't executed the parent TTD block. Do they also return SYNCING here? or is it VALID/INVALID? this is now a PoS block.

**funnygiulio** 12:33
Okay if a side fork have a PoW block in it (like a new terminal block) we dont validate it


### 2022-08-13

**schone_wizard** 15:37
When is it expected that we move our mainnet beacon chains to hit our execution clients on the Engine API port?

**tokey1475** 16:05
you can do that now on geth and I think others as well

**schone_wizard** 17:08
Is it correct / safe to do so?

**ajsutton** 21:48
Releases with the final config are planned to be out by 21 August at the latest. To avoid getting warnings in logs about mismatched configuration I’d wait for those.


### 2022-08-16

**sproul** 06:10
PSA: the Sigma Prime/Lighthouse validators will be attempting some 1-slot re-orgs on Ropsten as we test out this branch: https://github.com/sigp/lighthouse/pull/2860

There are 2.5k validators proposing blocks 8 seconds late, and another 5k validators attempting to re-org those late blocks.

**potuz** 09:53
I wonder how this fits with your running of forkchoice 500ms earlier: if I understand correctly you run forkchoice again at second 0, just faster, to confirm your head. I can see how it's very unlikely that head will change between these two calls. However. I suspect that getting 10% of the committee (the default in this branch) is much more likely to trigger a change of head here


### 2022-08-17

**sproul** 01:39
Yeah, to guard against that and to make the strategy work with execution enabled I've added a new restriction that we only try to re-org if the block arrives locally later than the attestation deadline.

I was forced to adopt this heuristic in addition to the weight check because execution nodes don't like it when you send them fcU for a block and then try to build a payload on its parent (see condition 2 here: https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#engine_forkchoiceupdatedv1). So when the re-org strategy is enabled we suppress fcU for blocks that arrive late when we're due to propose the next slot. In the case where a block is late but exceeds the re-org threshold then we'll get a bit screwed because we'll only send the fcU to the EE right when we try to propose, which means the EE won't have had any time to prepare a payload :\

I think I'll try and muck around with it so we don't suppress the fcU from the run 500ms before the slot starts, because that's the earliest point at which we can dequeue attestations for the current slot and work out whether they constitute enough weight to not re-org the late block.


### 2022-08-18

**potuz** 20:36
Oh I had assumed that the condition of the block being after attestation time was given since otherwise you're already competing against 40% of PB and it's hard to justify forking a block as "late" when you have it PB. But still my fear of reaching 10% of the committee in the last 500ms of a slot stands. I was thinking that it makes sense to stagger the condition: 5% by -500ms, 10% at 0 or something like that


### 2022-08-19

**sproul** 06:08
The proposer boost wears off by the start of the next slot though, so you don't necessarily need to fight it

I'll have a think about the tapered weight check. I'm a bit hesistant to adopt it because I think a common case will be the block having 5-10% weight 500ms before, which would result in an fcU, which then rules out the option to re-org the block even if it _still_ has 5-10% weight by the time the next slot starts. So the threshold is essentially 5% rather than 10%.

Recently there was some talk of the ELs adding a 500ms min build time to `getPayload` which would save our bacon even when we have fully suppressed the fcU and decide not to go through with the re-org

**tersec** 16:28
https://notes.ethereum.org/@launchpad/goerli#Run-an-Execution-Layer-Client still reads "Support for ropsten is baked into the besu main branch"

**tersec** 22:22
also, when using the Besu configs with the current Besu version, it shows:
> main | WARN  | MergeOptions | --Xmerge-support parameter has been deprecated and will be removed in a 
> future release.  Merge support is implicitly enabled by the presence of terminalTotalDifficulty in the genesis config.

because said parameter is, indeed, present, in the example command line options. Not sure if it's better or useful to have that regardless, maybe for some older versions of Besu, or whether `--Xmerge-support` is better just removed from the guide.

**potuz** 22:52
Fair point. We should have strict statistics by now on a single node basis of votes received on late blocks. I suspect dispersion would not be high


### 2022-08-20

**nicobilinkis** 01:14
hey guys, Nico here at ETHMexicoCity. I'm looking for a ETH2 API that has a suscription/endpoint to get all the orphaned blocks. anyone that could help out with that?

**ajsutton** 01:31
There isn't a service that provides that as far as I know.  You can tell Teku to retain orphaned blocks rather than pruning but you'd have to have been online at the time to collect them.

**nicobilinkis** 01:32
I can gather all the new blocks, but I'm not sure if there is an easy way to identify which of those blocks were actually orphaned. Any ideas, <@340345049063882753>?

**ajsutton** 01:33
`/eth/v1/beacon/headers` can list all headers at a specific slot (there may be more than one block per slot in the case of forks or slashable offenses) and it includes a flag to indicate whether each one is canonical or not.

**nicobilinkis** 01:45
That's great. Do you have an example of an actual block that was orphaned on Goerli?

**potuz** 02:58
Can you guys remind me what was said today during the call about kiln deprecation? Was it due before mainnet right? Can we exit our validators? <@199561711278227457>

**ajsutton** 03:04
One example is slot 3688221 block root 0x2650f62577d4030ec3a40426748628fd57bf84cc589d72923bb9bebabd9d252a wound up being orphaned.

**sky.cactus** 03:56
Early deprecation will be announced in the Tuesday blog post, then 2 weeks later we'll deprecate unless someone shows up with a good argument not to.


### 2022-08-22

**tokey1475** 00:55
on teku 22.8.1 (just released with TTD) and geth master I'm getting "Merge is configured, but previously seen beacon client is offline. Please ensure it is operational before the transition arrives! eta..." in Geth log repeatedly.  Teku seems happy.  Is this expected?

**ajsutton** 00:59
That's a new one to me.  Is this on MainNet?

**tokey1475** 00:59
yes

**ajsutton** 00:59
hmm, for MainNet I'd expect Teku to be logging the error `Caused by: java.lang.IllegalArgumentException: Invalid remote response: -32601: Method engine_exchangeTransitionConfigurationV1 is not supported` since the latest geth release doesn't yet have the mainnet merge config enabled.

**tokey1475** 01:00
this is with the current geth code

**tokey1475** 01:00
I was getting something like that before I updated geth ( i think it was acutally a ttd mismatch error)

**tokey1475** 01:01
I got an "execution client is back online" from teku after updating geth to the latest master version

**ajsutton** 01:01
Ok, so that means Teku is able to call the engine_exchangeTransitionConfigurationV1 correctly. I'm not sure why Geth is expecting more than that at this stage. Probably have to get input from one of the Geth devs on that. (cc <@360491619402776577> )

**mariusvanderwijden** 05:21
It's a new message we introduced that is locked every couple of minutes if we haven't seen a engine call. Might be something borked with the logic

**mariusvanderwijden** 07:37
Yeah I think we check every 30 seconds

**mariusvanderwijden** 07:39
Whats the interval in the spec? And where can I find it?

**mariusvanderwijden** 07:52
Found it, its 120 seconds and specd here: https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#authentication

**tokey1475** 15:28
that fixed it 🙏


### 2022-08-23

**tersec** 01:42
CloudFlare reports that https://notes.ethereum.org/ is down

**sky.cactus** 01:45
https://discord.com/channels/595666850260713488/745077610685661265/1011446287536754709 (not sure which channel is more appropriate, would be good to know once this gets resolved)

**parithosh** 06:44
its back up 😃
I guess we're using it more now and the instance couldn't handle it?

**arnetheduck** 10:49
fwiw, `nimbus` starts calling `engine_exchangeTransitionConfigurationV1` only once we fork into bellatrix on the consensus side


### 2022-08-24

**tersec** 13:03
Besu RocksDB timeout exception on Goerli/Prater
[attachment: besu_rocksdb_timeout.txt]

**tersec** 13:09
Besu hitting " uncaught exception during Backwards
 Sync" with `java.util.ConcurrentModificationException`
[attachment: concurrent_modification_exception.txt]


### 2022-08-25

**arnetheduck** 10:25
is there a forkmon running for prater somewhere?

**parithosh** 10:25
I don't think so :\


### 2022-08-26

**yorickdowne** 09:46
"With regard to JWT setup, an idea that came into my mind is that we could standardize the unauthorized error when CL calls the json-rpc endpoint without\wrong a JWT and respond with the file path"
Can work in a systemd setup; utterly useless in docker. And in systemd: If there is a common location for jwt, wouldn't it be specified for both CL and EL? If there isn't a common location, responding with the file path might not lead to desired results either. Could, depending on setup and permissions, but no guarantee.

**yorickdowne** 09:46
All of the popular systemd guides use a common file path for the jwt secret.

**lightclient** 13:19
it's not exactly for either scenario, it's for more casual users who are running EL+CL across two terminal windows

**yorickdowne** 20:30
Something something "filthy FILTHY hoomans" ... and ok yeah I get it 😄


### 2022-08-30

**tersec** 14:53
https://prater.beaconcha.in/
> This website prater.beaconcha.in/ is currently offline. Cloudflare's Always Online™ shows a snapshot of this web page from the Internet Archive's Wayback Machine. To check for the live version, click Refresh.

**butta** 14:54
we are on it 😄

**tersec** 16:01
and it's back

**butta** 16:01
Pressed the green button <:salute:797216768728105031>


### 2022-08-31

**pi118** 00:31
@Protocol Support Team

**pi118** 00:41
@Tomo Saito


### 2022-09-01

**m.kalinin** 07:05
We're looking for input from CL client devs on the new Optimistic Sync tests format (built into consensus spec tests).
Here is the PR https://github.com/ethereum/consensus-specs/pull/2982

It would be great if one or two client teams implemented the basic test and provided the feedback on the format before we merge the PR and continue to write more tests. There are tarballs with tests attached to the PR.

Kudos to <@415109946682769408> for implementing the format support and the first test!

**potuz** 20:59
First test we tried and it failed: 
```
--- FAIL: TestMinimal_Bellatrix_Forkchoice_DoublyLinkTree (0.01s)
    --- FAIL: TestMinimal_Bellatrix_Forkchoice_DoublyLinkTree/from_syncing_to_invalid (0.01s)
        assertions.go:30: builder.go:94 Values are not equal, want: true (bool), got: false (bool)
```
Like the format

**potuz** 21:12
We fail because we have the step "valid" with a different semantics: we expect an error on every "invalid" and this test says "invalid" for optimistic blocks. Which we don't return an error


### 2022-09-02

**m.kalinin** 09:53
It is expected that a client fully supporting optimistic sync tests ignores the `valid` flag
Those that are not supporting the format may ignore `on_payload_info` and both will end up with the same fork choice state

But should we care about those that are not supporting extended format? If not, then we may just omit `valid: false` when the payload is eventually invalid

**potuz** 10:25
But are you going to change as well the forkchoice tests? the thing is that if I want to keep the previous forkchoice test-vectors and these sync vectors in the same code, I would much rather have the meaning of `valid: false` being equivalent to `INVALID`

**potuz** 10:26
Currently the meaning is `valid: true` being equivalent to VALID

**m.kalinin** 10:27
We want this extension to be backward compatible with the format, so, no changes to forkchoice tests should be made. What would be the `valid` bit for SYNCING then?

**potuz** 10:28
So currently for our forkchoice tests we use `valid: false` to be equivalent to the payload being `INVALID`. The sync tests break this

**m.kalinin** 10:33
`valid` flag holds validity status of entire block including payload. The complexity here comes from SYNCING -> INVALID/VALID which makes us think about the third value for a flag OR
say that `valid` is strictly about beacon block and payload validity should be derived from its status

**m.kalinin** 10:36
so `valid: true, status: SYNCING` may turn into `valid: true, status: INVALID` which means that the block is invalid

**potuz** 10:39
The semanthics we use is: `valid: true` --> We expect no errror from `on_block`... `valid: false` we expect errors from `on_block`. We do not error on SYNCING blocks.

**tersec** 10:43
Optimistic sync is about "validity" not being binary

**tersec** 10:44
There's no intrinsic tension here, just that modeling this as true/false creates a false dichotomy

**potuz** 10:57
We have the full optimistic status from the `status` field.  Let me put it in a different way: If I run testvectors from forkchoice the same vectors, but with some blocks being SYNCING and with this format, I should pass the tests without changing my code. This will not happen because of the `valid` field.  If all testvectors from forkchoice are also changed to conform to this format then I don't mind at all cause I can just ignore the `valid` check and that's it

**m.kalinin** 11:19
Ok, I get it, thanks

**m.kalinin** 11:20
Do we need additional `is_payload_eventually_valid` status?

**potuz** 11:45
I don't think so: the payload status has all the information we need


### 2022-09-07

**pi118** 14:27
Why doesn't the Rospen website open? Do you have a website?

**ryanleeschneider** 16:20
IIRC someone mentioned a tool they were using to sniff the localhost engine API traffic?  `tcpflow` has an annoying bug where it only parses gzip when writing to files, not to stdout, I vaguely recall someone mentioned some other tool they were using but tried searching here and couldn't find it.

**parithosh** 16:38
you can use this: https://github.com/ethDreamer/json_rpc_snoop (its what we use for merge testing)

```
docker run --name=snooper --network=host parithoshj/json_rpc_snoop:v1.0.0-x86 ./json_rpc_snoop -p 8560 http://127.0.0.1:8551
```
will listen on port 8560 and dump req/response to logs before forwarding it to 8551

**ryanleeschneider** 18:16
thanks that's what I was looking for, I remembered the word "snoop" was in it but Discord search doesn't hit it.

**ryanleeschneider** 22:44
FWIW I ended up writing a function to send the tcpdump output through to decode the gzip "inline", something along the lines of `tcpdump -i lo -w - tcp port 8551 | go run main.go`

https://go.dev/play/p/PGRaR7MElX9


### 2022-09-08

**m.kalinin** 11:56
<@755590043632140352> regarding your recent comment (https://github.com/ethereum/consensus-specs/pull/2982#issuecomment-1239225605) I would like to clarify one thing.

Is test runner tries to apply a block if `valid: false` and then checks that the block hasn't been applied or it is not trying to apply invalid blocks at all?

**potuz** 11:57
Our test runner checks that `on_block` returns an error whenever `valid: false` and **does not** return an error whenever `valid: true`, so if we have `valid: true` for blocks that the EE deemed INVALID we're in trouble cause `on_block` errors out

**m.kalinin** 11:58
got it!

**potuz** 11:58
and I think this is the right behavior: as far as the spec is concerned, the EE saying INVALID means the block is invalid for the CL side as well, so I find it weird that we will have `valid: true` for these cases

**m.kalinin** 11:58
Yes, it does seem reasonable to me

**potuz** 11:58
It's not a big deal, I don't mind changing the runner, as long as there's one fixed approach for both sync and forkchoice tests we should be fine

**sproul** 12:00
I don’t mind changing the behaviour either, because we do the same as Prysm and I had to special-case the EL error for the immediately invalid block

so valid=true means “valid to be imported fully or optimistically” and false means “not valid to be imported at all, should error immediately on attempted import”

**m.kalinin** 12:13
My summary: https://github.com/ethereum/consensus-specs/pull/2982#issuecomment-1240631284

**sproul** 13:22
perfect


### 2022-09-10

**quezacoa** 04:35
Would there be any advantage in testing a rollback, e.g. to a pre merge block on one of the testnets that are being sunset? Maybe even more than one time? I guess different scenarios could be tested (merge fails amd we roll back pre merge, consensus bug post merge, ...)

Probably the test could not be finished till the merge so a failed merge scenario might be obsolete...

**sky.cactus** 05:11
I can't think of any situation where we would want to rollback.  I think the risk of rollback is just so much higher than moving forward in basically all scenarios.

**sky.cactus** 05:12
For starters, miners may not be available to mine at the necessary difficulty if they have all shutdown already.


### 2022-09-12

**ryanleeschneider** 18:33
Is it expected that the `safe` block lags behind `latest` quite a bit on both Goerli and Sepolia?  For example on Sepolia:

```
> eth.getBlockByNumber("latest", false).number - eth.getBlockByNumber("safe", false).number
42
> eth.getBlockByNumber("latest", false).number - eth.getBlockByNumber("safe", false).number
42
> eth.getBlockByNumber("latest", false).number - eth.getBlockByNumber("safe", false).number
44
```

My rough understanding was the `safe` should only lag behind latest by 4s or so?  Is this due to low participation or finality issues?

**ryanleeschneider** 18:35
Seems more like `safe` is roughly 1 epoch ahead of finalized?

**ryanleeschneider** 18:37
Ah just saw this somewhat being discussed in <#892088344438255616> 

> There is an idea to improve safe block algorithm over time to reduce its distance behind the head, ideally to [0; 1] range. The work on that is being in progress

I (and perhaps many others) thought this was already implemented.

**potuz** 19:44
this is not an implementation detail, there's no sound concept of safe head along those lines yet


### 2022-09-13

**ekryski** 21:16
Not to throw shade **at all**, but seems like I wasn't the only one with confusion here. https://discord.com/channels/595666850260713488/598292067260825641/1018668709235150998

Just a couple days ahead of the curve I guess... 😅 

Maybe worth an edit/update to Tim's November blog post??


### 2022-09-14

**tersec** 12:03
Prater beaconcha.in saying ETH is 0
[attachment: 2022-09-14-140202_1041x521_scrot.png]

**butta** 12:06
are you saying goerli eth has value??

**butta** 12:06
😛


### 2022-09-15

**m.kalinin** 07:41
Congratulations and huge shout out to the Merge testing crew! <@199561711278227457> <@892053833121923094> and others
All these shadow forks and Hive tests are in the foundation of today's ideal Mainnet transition


### 2022-09-16

**tersec** 20:13
looks like another Görli ETH collapse
[attachment: 2022-09-16-221230_1041x345_scrot.png]


### 2022-09-18

**tersec** 09:20
> This website sepolia.beaconcha.in/ is currently offline. Cloudflare's Always Online™ shows a snapshot of this web page from the Internet Archive's Wayback Machine. To check for the live version, click Refresh.

**butta** 09:55
the sepolia explorer has been down for a while. We will revive it soon


### 2022-09-19

**m0_ox** 19:03
Shouldn't the transition tests in `ethereum/tests` be `GrayGlacierToMergeAtDiff...` rather than `ArrowGlacierToMergeAtDiff...`? 🤔

**m0_ox** 19:04
guessing they were probably written pre gray glacier


### 2022-09-20

**terencechain** 17:10
<@199561711278227457> and team, have we came up with a date for Ropsten deprecation?

**parithosh** 17:46
I think there's no official date, but infra providers like etherscan and infura should be deprecating over the next month or two. I guess it'll be a gradual shutdown?

**terencechain** 18:16
got it, when you have the earliest date, can you please let us know? our lovely DevOps team be very happy to run one less cluster

**parithosh** 18:42
Sure, can do 😄

We'll also be happy to have one less testnet running on our setup🔥


### 2022-09-21

**pk910** 20:56
Heya,
I think Ropsten is currently the only testnet where end-users can easily test their staking setup.
Goerli is great too, but for quite many users it's too complicated and time consuming to collect the amount of GoETH to run a validator.
(Or they just buy the required funds, which is definitely not what we encourage to do)
Maybe there should be another short-lived testnet (like kiln) for testing staking setups?


### 2022-09-22

**yorickdowne** 06:26
Or make Goerli LUNA again. Irregular state change to create trillions of Goerli eth; relax the faucets to where they give out more or with less requirements such as “you have a 2 week old discord name and you didn’t get goeth in the last 28 days” and handle the inevitable farmers by having so much goeth it doesn’t matter

**yorickdowne** 06:26
Farmers benefit from scarcity. Take away the scarcity and things should be okay.

**jgm** 07:18
Has someone jumped the gun on ropsten?  Hasn't been finalizing for the past few hours.

**jgm** 07:22
Looks like significant drop-off from EF/Nethermind/Erigon/Teku/Nimbus as per the indices at https://github.com/eth-clients/merge-testnets/tree/main/ropsten-beacon-chain

**ajsutton** 07:57
Our nodes are still running but getting alerts about not finalising. I haven’t had a chance to look at it yet but based on the alerts I’ve seen I had guessed there were a lot of missing blocks causing low attestation inclusion (probably in addition to a lot of attestations being entirely missing because validators are offline)

**jgm** 08:01
Seeing teku nodes not proposing either, from the looks of it (if that's you in the 50-60K range, and I haven't mucked up my script):
```
Epoch 25808:
  Proposals: 23/32 (71.88%)
    Slot 825857 (1/32) validator 61019 not proposed or not included
    Slot 825858 (2/32) validator 101470 not proposed or not included
    Slot 825861 (5/32) validator 62332 not proposed or not included
    Slot 825864 (8/32) validator 18111 not proposed or not included
    Slot 825872 (16/32) validator 61236 not proposed or not included
    Slot 825876 (20/32) validator 52123 not proposed or not included
    Slot 825878 (22/32) validator 53706 not proposed or not included
    Slot 825886 (30/32) validator 101568 not proposed or not included
    Slot 825887 (31/32) validator 51549 not proposed or not included
```

**ajsutton** 08:03
Interesting. Some we run with MeV which I think has been shutdown. Should fallback to local rather than fail to produce but I guess it depends exactly how MeV is failing. 
Guess I’d better go find my laptop and see what’s going on…

**parithosh** 08:38
I think one of our nodes is down, but that should be a very small percentage. They are running older versions though, I can run a round of updates on them.

**sky.cactus** 08:58
Related to above conversation perhaps? https://twitter.com/eyalmarkov/status/1572616363054612486

**ajsutton** 09:01
Found one of our nodes was being problematic and it's catching back up now.  That's running 5k validators so will have had quite the impact.

**ajsutton** 09:57
All our nodes are back up and running but we're still falling just short of finalizing. Looks like we justified a couple of times.

**jgm** 10:57
Looks like <@&688101493978562687> and <@&595681804422479873> validators are still down, along with some EF nodes, but we're scraping over the line of finality at the moment.

**etan_status** 10:59
Ropsten is deprecated?

**yperbasis** 11:00
What version of Erigon are you using? Any errors in its log?

**jgm** 11:00
These are the ropsten validators that are being run by yourself.

**tersec** 11:01
It's not intentional on our side, at least, will look at it

**jgm** 11:02
If you could look at your sepolia validators whilst you're there that would be good 🙂

**tersec** 11:02
sure

**mandrigin** 11:02
I will check erigon ropsten validators

**mandrigin** 11:03
I think I see one issue with Erigon right now that still causes it to stop syncing until restarted, but let me dig deeper.

**tersec** 11:06
<@144468805697929216> the ropsten host was down/not running for unknown reasons, but reset/restarted, checking Sepolia next

**tersec** 11:07
i.e. it wasn't per-se an Ethereum software issue (CL, EL, or anything else)

**mandrigin** 11:22
restarted nodes, they are catching up now

**mandrigin** 11:22
looks like there was some issue with erigon's sync, collected the logs from there

**parithosh** 11:29
Which EF validators do you see as offline? We have 1 node that's syncing up to head but that's the only one i can see that's in a weird state

**jgm** 11:39
Going on sync committee participation:
```
    Validator 2012 included 0/26 (0.00%)
    Validator 2205 included 0/26 (0.00%)
    Validator 2242 included 0/26 (0.00%)
    Validator 2324 included 0/26 (0.00%)
    Validator 2423 included 0/26 (0.00%)
    Validator 3112 included 0/26 (0.00%)
    Validator 3245 included 0/26 (0.00%)
    Validator 3873 included 0/26 (0.00%)
    Validator 5550 included 0/26 (0.00%)
    Validator 5729 included 0/26 (0.00%)
    Validator 5921 included 0/26 (0.00%)
    Validator 7389 included 0/26 (0.00%)
    Validator 7485 included 0/26 (0.00%)
    Validator 8097 included 0/26 (0.00%)
    Validator 8319 included 0/26 (0.00%)
    Validator 8364 included 0/26 (0.00%)
    Validator 8379 included 0/26 (0.00%)
    Validator 8403 included 0/26 (0.00%)
    Validator 8412 included 0/26 (0.00%)
    Validator 8650 included 0/26 (0.00%)
```

Attestation inclusion is trickier due to the number of missed blocks, but only about half of the attestations from validators in the 1-9500 range made it in to the last epoch.

**parithosh** 12:03
Thanks!

**tersec** 12:05
<@144468805697929216> of what look to be 5 Sepolia nodes total, 2 of them do at least believe they're attesting/proposing. https://sepolia.beaconcha.in/ is down so there's no easily linkable version of this claim to check

**jgm** 12:10
```
Epoch 21131:
  Proposals: 28/32 (87.50%)
    Slot 676195 (3/32) validator 624 not proposed or not included
    Slot 676207 (15/32) validator 686 not proposed or not included
```

This is from the last epoch on sepolia.  Around 50% of the 6xx validators didn't attest (or weren't included on-chain).

**tersec** 12:11
that's ethdo?

**jgm** 12:12
Yeah

**pk910** 12:44
Yea, aggree. But there was no consensus for a irregular state change on a testnet (GöeIP-001/GöeIP-002 discussion ).
I had a chat with q9f yesterday, he doesn't plan to revive the inflate supply proposal again and said that goerli will probably die and users should migrate to sepolia.. 
That's why I'm asking for another testnet... Looks like the situation can't be solved on goerli?

Don't get me wrong, Goerli is still great for dapp testing. But I think it doesn't really work for testing validator setups due to the limited supply.

**tersec** 12:44
isn't sepolia PoA?

**funnygiulio** 12:45
Well yes but actually no

**funnygiulio** 12:45
Validator set is closed

**funnygiulio** 12:45
So technically it is i guess

**tersec** 12:45
yeah, I mean in practice

**tersec** 12:45
it's PoS I guess now so

**funnygiulio** 12:45
I mean it is PoS

**tersec** 12:45
but with PoA properties

**funnygiulio** 12:45
But validator set is closed so it actually is PoA

**funnygiulio** 12:45
Well, that is an interesting question

**funnygiulio** 12:46
Well it is PoS as you still need to stake

**jgm** 12:46
sepolia and goerli are meant to be different use cases.  sepolia for those that want to test execution (_i.e._ smart contracts) with a (supposedly) cleanly finalizing chain, and goerli for those who want to test consensus (_i.e._ validators).

**pk910** 12:47
Yea, users can't run validators on Sepolia, which is fine as Sepolia is meant to be a "stable" testnet.

**tersec** 12:48
but this means that this suggestion is still incomplete

**jgm** 12:52
We still need goerli, or something that looks very like goerli.  It may be easier to start a new chain at this stage, given that an ISC is work for client teams to handle.

**pk910** 12:55
Yea it is.
When there is no consensus for a irregular state change on goerli we'll need a new testnet with enough supply to test validator setups.
I'd prefer not killing goerli immediately, as it's quite valuable to have a network that has popular dapps deployed on it.

**tersec** 12:57
At least Nimbus explicitly documents using Goerli to test one's CL client setup before trying on mainnet, for example, yeah: https://nimbus.guide/prater.html

**pk910** 12:57
Just would be great to discuss this..
The current situation is really annoying for many users. And it really doesn't need to be.
Gathering GoETH is getting more complex than the whole validator setup procedure 😅

**tersec** 12:58
one valuable property is that it has approximately the same number of validators (well, within a smallish factor) as mainnet

**jgm** 13:01
We can start a new testnet with as many validators as we want, so that wouldn't be an issue.  Distribution of said validators is much better on goerli (prater) though, as lots of people have set up on it over time.  On the flipside, participation is a bit lower because same people end up abandoning their testnet setups at some stage.

**parithosh** 13:20
The issue with starting a new testnet from scratch is finding people to run it reliably. Client teams already have enough on their plate and running another testnet the size of prater is both economically and logistically unfeasible. Deprecating goerli would take too long, a lot of orgs just moved to goerli now after ropsten was deprecated. It'd be unfair to ask them to move again so quickly, besides it'll take a while for the ecosystem (rpc, explorers, etc) to catch up. 

We can launch a new beaconchain on sepolia for e.g, one that isn't permissioned. But if we have x stakers join in and abandon their setup soon after, we'll quickly have an unusable setup. The solutions would have to be on the lines of: guaranteed exiting or somehow performing a re-genesis every few months. 

I guess going back to https://github.com/eth-clients/goerli/issues/97 and seeing how we can inflate the supply might be the easiest path forward :/

**pk910** 13:36
Hmm, what about a testnet with a much higher ejection balance?
Something like 31ETH, so inactive validators get leaked out much faster.

**parithosh** 13:45
hmm, yea or even something higher could potentially mitigate the problem if we go with a fresh testnet. we'd have to make sure its token gated or something to avoid wasting the native supply.

**tersec** 13:54
<@144468805697929216> other sepolia nodes are stuck syncing in a way they're not recovering from; that might need code fixes, not sure yet

**jgm** 14:00
I don't think that starting a new testnet that's broadly equivalent to goerli would be a terrible thing, and inflating the Ether supply on goerli wouldn't come without its own issues.  Not least it would be easy to grief consensus by starting up and abandoning lots of validators if Ether is plentiful.

**tersec** 16:10
<@144468805697929216> it was a Nimbus bug, should be fixed by https://github.com/status-im/nimbus-eth2/pull/4161 so those nodes can recover

**ryanleeschneider** 17:22
> Not least it would be easy to grief consensus by starting up and abandoning lots of validators if Ether is plentiful.

That's a _really_ good point.  PoS doesn't work so well when what's being staked is worthless. 🙂

**ajsutton** 21:38
I like the idea of inflating goerli supply because we do need somewhere for people to register validators and test. In terms of the griefing it’s not a bad thing to have a testnet that regularly has long periods of non finality. And it would force us to make the social layer slashing simple to do so we could periodically remove offline validators. 
May need a hard fork to increase the ejection limit which is unfortunately hard to do because for some reason config values are immutable so we’d actually have to change code now rather than just updating the config at a specific epoch.

**ryanleeschneider** 23:12
Actually, how much supply do we actually need on goerli?  IIRC Afri gave each of us validators 10M GoETH, if we pooled all that behind a couple faucets would that be enough?  12M goeth is enough to double the current validator set of 380k, how many validators do we actually _want_ on goerli?

**ajsutton** 23:15
The problem isn't that there isn't enough for validators, it's that bots keep draining all the faucets and hording goeth.  The aim is to have so much goeth that everyone realises it's worthless and bots can have relatively minimal restrictions without always running out.

**ajsutton** 23:15
It is a good lesson that if we ever launch other testnets we should use the erc-20 version of the deposit contract with a token that we can arbitrarily mint more of so supply is never limited.


### 2022-09-30

**yorickdowne** 12:04
I know it’s not the most pressing thing, and, it’s difficult for solo stakers to test their rigs. Can this be added to an upcoming ACD to discuss whether to either do a state change and create 4 trillion or so GoETH and possibly change forced exit amount to 31, from 16; or spin up a new testnet with ERC-20 deposit contract, and also consider changing amount at which forced exit happens.

**jgm** 12:13
Bear in mind that providing practically unlimited goerli Ether creates a "nothing at stake" problem, where it would be easy for someone to grief the network by creating lots of validators and then "owning" the consensus side of things (it would take some time for them to ramp up with the entry queue, but they could start by flooding it with validators and so stop any others from creating validators of their own).

**parithosh** 12:30
How's the ethstaker facuet been with brightID? Do you think if we fund it sufficiently, it'll help alleviate the problem for a while?

I agree that inflating goerli supply and funding every faucet will just lead to chaos, we'd need to inflate the supply and still be careful about where the supply ends up. But atleast we can be more liberal with the funds and try out more things.

**jgm** 12:32
Unlimited Ether plus gated deposit contract seems to be the best compromise, but that would require a new chain (or changes to CL logic).

**djrtwo** 13:09
I suggest maybe doing a testnet that resets every four to eight weeks on a known cycle. A know end of life each time. Faucets can be a bit more liberal because (1) if it gets messed up, its not terrible and (2) the hording of testnet eth is less rational because the testnet was built to be soon destroyed

This could be a good place to test validator setups

That said, I think someone else needs to lead the charge. There seems to be little appetite from devs to support another testnet and this would require additional automation to do the scheduled build and tear down

**parithosh** 13:16
That would be the most straightforward approach, but we'd definitely need to find a group of people willing to do this. 

Additionally, if the testnet isn't a standard supported one - neither would launchpad or the staking-cli support it.  So you quickly diverge from the mainnet staking direction, meaning it isn't a useful enough testnet to simulate the full experience.

**yorickdowne** 13:17
BrightID and now gitcoin passport keep farmers out - they also create quite the hurdle, as BrightID’s tech fails on the regular.
Fingers crossed the new passport option makes this easier for people.

**remyroy** 16:19
Our faucet is doing well, but it's a pain for potential stakers who need to pass all these barriers. It creates a lot of support requests and some abandon midway. I think an irregular state change that would inflate Goerli supply by many orders of magnitude coupled with a much higher `EJECTION_BALANCE` would be ideal. Tooling would stay the same mostly. No need to update or change the launchpad, staking-deposit-cli or clients much (besides the `EJECTION_BALANCE` network config on clients). *Nothing at stake* would still remain an issue which does not seem to have any easy solution.

**remyroy** 16:43
The current Goerli network also has the *Nothing at stake* issue. It simply has not been exploited yet maybe because it's somewhat difficult to get any large amount of GoETH. You would need around 12.3M GoETH to gain a 51% validator share. It would be quite visible and it would take months before all these validators would be activated. I'm guessing some kind of Goerli fork would be coordinated in time if it were to happen now. Maybe that solution would be good enough as well for a Goerli network that has a very large GoETH supply.

**parithosh** 17:01
The issue with having too "simple" faucets seem to be that they get drained. It was a pain to maintain the kiln faucet cause bots drained it constantly, even though there was 0 incentive to. People will inevitably hoard goerli eth if its made too easy to have, leading back to the exact situation we're in right now. 

That's the main reason I'm in favor of inflating the supply but still gating access. The increased ejection balance is a great idea, we should do that irrespective of what solution we go with.

**remyroy** 17:27
Our faucet is not in the "simple" kind. Even with a larger supply, we could keep it somewhat hard to request GoETH. The only public faucets remaining on Goerli are either in the "hard" kind or in the kind that give 0.01 GoETH.

**parithosh** 19:15
What sort of faucet do you imagine working that is easier than the current ethstaker one but enough to deter bots? 

I'd vote for making sure the ethstaker faucet is well funded as a stop gap(especially if you think that'll help or make experimentation easier) until we have a more permanent solution.

Also it isn't much, but if you give me the ethstaker faucet address, I can set that as the fee recipient address for the EF goerli validators.

**remyroy** 19:32
It's always a tech war and a balancing act between bot and legitimate user requests. There is no perfect solution only compromises. I like the approach of giving users multiple ways of proving they are not sybils or that they have a legitimate purpose. We might implement more ways in the future. It's also a good opportunity for us to do A/B testing and see which way is better in terms of user experience, preventing sybils, less support involved, etc.

Our current faucet address is `0x4D496CcC28058B1D74B7a19541663E21154f9c84`.

**parithosh** 19:50
Have you guys tried out performing deposits on behalf of the users? So they give you the deposit data and you do the final transaction? 

Any idea what number of users request eth and setup validators every month?

Great, I'll set it during the next round of updates.

**remyroy** 20:42
We have both ways. Our direct deposit is less restricted but the user experience is less interesting as well. It's more complicated and it differs from the full experience someone can expect on Mainnet. We still keep it because it's another alternative that some users like.

**remyroy** 20:48
In the last month, we provided deposits or transfers for around 650 validators on Goerli.


### 2022-10-01

**potuz** 00:56
One thing that can be done is set up a well funded contract in Goerli and a version of the Goerli  launchpad that takes deposits and generates the transaction to that contract. Now this contract is whitelisted so only people that got Goerli from ethstaker can submit. The only difference from the real transaction will be that they send 0.1ETH instead of 32. The proxy contract funds the remaining 29.9 and sends the deposit to the actual contract. Now the ethstaker faucet can be less strict and give away very little money. One can argue that evil people can make a lot of deposits anyway but my understanding is that this is no change from the current status

**ajsutton** 01:06
Yeah I wouldn’t worry too much about people registering a heap of validators. It’s ok if the chain doesn’t finalise for a while (good testing and sepolia is the nice stable chain). Plus if it’s bad it will force us to implement and run through the social slashing scenario to remove the problematic validators. Exercising that is a pain in terms of coordination but good to do so we know exactly how it will work if we ever need it at short notice.

**remyroy** 17:19
That's not a bad idea and we already have something similar where we have a bot do the deposit on behalf of the user, but it diverges from the *full* experience of staking. It prevents some problems (abuses, farming, etc) while it might create others (expectations, confusion, more support, delays, etc). Ideally, we want the experience of testing staking on Goerli to be as close as possible as what will happen on Mainnet to fully prepare stakers.

**potuz** 17:26
That's the only reason I'm proposing this, so that the experience is *almost* the same, only difference being the value

**remyroy** 17:33
Yeah, I can see us implementing this other alternative.


### 2022-10-02

**yorickdowne** 12:10
I like that a lot. While it doesn't 100% fix the farming issue, it drives farmers to at least run a client and submit an exit message, with the hopes of getting the GöETH later. That might just be enough to deter them. And we'd still be restrictive, just maybe a little less so.

**yorickdowne** 12:12
And this doesn't require the client teams to do anything. "All it takes" is a contract, and funding it. Do you have code we could base it on, so we don't have to start from scratch?

**yorickdowne** 12:12
<@102952036382830592> I think this idea is strictly better than spinning up our own ERC-20 testnet, which would be a completely different experience from mainnet because users would need to configure with custom testnet parameters instead of just `--chain testnet` in their client of choice.

**yorickdowne** 12:15
I can see something where we do BrightID or Gitcoin Passport threshold 20 for 32.1; and add Gitcoin Passport threshold 10 to those two for 0.1 and contract deposit. Exact Passport thresholds TBD.


### 2022-10-03

**ryanleeschneider** 19:57
What if the order of operation was changed, would this work instead?

- I tell a "staking faucet" on Goerli that I want to stake w/ a new public key K
- That faucet deposits say 31.99 Eth on behalf of my public key K
- I now go through the normal flow for setting up a validator on goerli, but only need to include 0.1 Eth in my signed deposit

Actually, maybe better, the "staking faucet" consumes the same `deposit_data-*.json` files, so the flow is something like:

- User runs `deposit new-mnemonic --chain=goerli --num_validators=1 --use-staking-faucet=31.99` (the new `use-staking-faucet` option basically tells the deposit CLI to change the `amount`field in the deposit_data file to `REQUIRED_AMOUNT - $use_staking_faucet_argument` so in this case `amount` would be `10000000` since we are asking the faucet to cover 31.99 for us)
- User then uploads `deposit_data-*.json` to the new "staking faucet" which in turn deposits the amount necessary on behalf of the user
- The user then completes the normal launchpad flow, signing a tx to deposit `0.1` GoEth

Obviously this flow requires a new faucet and some changes to the deposit tool(s) but doesn't require any on-chain changes and just adds a step in the launchpad vs fundamentally changing the flow between mainnet and goerli.

**potuz** 20:13
That increases the amount that the faucet should give, as the minimum deposit is 1ETH, but I think it works too


### 2022-10-04

**remyroy** 02:05
I just completed the first prototype for this. It's my first smart contract too. A Goerli deposit for 0.0001 GoETH <https://goerli.etherscan.io/tx/0x9809fd6908945ee6529e0e894b4cef56203ab76f7dad5c970d3ed0051e9f7d73>. We should be able to create a custom launchpad to use this proxy deposit contract soon.

**remyroy** 15:40
There is another farming threat with any process to help stakers do their deposit on Goerli once withdrawal is added. Deposit for cheap > withdraw your deposit ASAP > farm GoETH > win.

**remyroy** 16:03
This would be a long con to start working on this today, but we've seen a lot of unexpected behaviors around Goerli. Modifying the withdrawal credentials along the way might help if possible.

**timbeiko** 19:34
If someone needs GoETH to fund such a faucet at medium-scale, happy to provide it and see how long it lasts 😅

**remyroy** 20:31
Our implementation is up! Try it and let us know. Cheap deposits can be whitelisted on your wallet address on https://discord.com/channels/694822223575384095/1026679645808119868/1026952485761454101 . Once you are whitelisted, you can do your deposits on this custom launchpad <https://goerli.launchpad.ethstaker.cc/>.


### 2022-10-09

**marioevz** 18:54
<@&595685821026271242>


### 2022-10-12

**funnygiulio** 15:18
do someone happen to know the latest sync commitee period?

**funnygiulio** 15:18
i cannot find it anywhere for mainnet

**jgm** 15:27
```
ethdo chain status
...
Sync committee period: 597
```

**funnygiulio** 15:27
uh is there a formula to compute it from time?

**funnygiulio** 15:28
in the specs i cant find it

**funnygiulio** 15:28
and yet there is this compute_sync_period

**funnygiulio** 15:28
which is never defined, at least not in phase0 and altair

**funnygiulio** 15:30
btw you are my savior for today thank you ❤️

**jgm** 15:32
A sync period is 256 epochs, so just current epoch / 256.

**funnygiulio** 15:32
okay nice


### 2022-10-13

**ctrl_alt_lulz** 05:39
<@892053833121923094> <@199561711278227457> 

Any of you all at devcon? Or any other devs focused on e2e testing and tooling there free for some brainstorming chats this week? One of the modules I’m building for a larger project could help make progress on lots of these discussions around faucets, testnet setups, etc but would be great to hear from some of you first hand around your biggest pain points and gaps in current tooling. I’d also make these libraries OS/MIT licensed so anyone could use it, since I think they’d have way more value for the community than privately held and I’d be building this sort of tech already for what I need, but I’d really like such an OS library contribution to be as useful as possible instead of just being a thoughtless offhand clone from something I build internal or being overly complex to the general audience, or relying too heavily on tech that’s difficult to setup or understand how to use properly.

**parithosh** 13:18
Yea we're both here, let's coordinate on DMs?


### 2022-10-16

**displaystyle** 05:15
Hello everyone, I need 32 Goerli ETH, it takes a long time to ask for a faucet ? 

0x8475c6b593D4d88704090F1C548Db046b8E4392e


### 2022-10-17

**abcoathup** 00:57
ethStaker Goerli testnet validator deposit updated to only require 0.0001 GoETH
https://goerli.launchpad.ethstaker.cc/en/

**displaystyle** 08:51
Thanks


### 2022-10-25

**parithosh** 11:09
I've set the EF Goerli validators fee receipient as the EthStaker address you posted. Please do let me know if it changes.

You can see some fees being collected 😄
https://goerli.etherscan.io/address/0x4D496CcC28058B1D74B7a19541663E21154f9c84#mine

~9goETH of fees goes into the faucet every ~1h. I hope that helps slow down the burn! 😄 Maybe if other client teams are not using their Goerli funds, they can also do the same. A few more client teams taking part should do wonders for slowing down faucet depletion.

**remyroy** 11:26
Thanks! We should be good for the next few months. There are a lot of devs asking for testnet ETH. We don't have a good solution for them besides telling them to use the popular online faucets.


### 2022-10-26

**potuz** 10:15
Why are devs testing on Goerli instead of Sepolia?

**potuz** 10:15
Do they like the thrill of reorgs and missing blocks?

**ralexstokes** 13:27
i would imagine many people simply don’t know about sepolia


### 2022-10-27

**potuz** 11:58
<@504202741933932544> <@602753420033785856> <@881905303011086387>  there's an interesting stress test that <@926231272303517796> is carrying and it seems we don't recover from a long network split. Could you tell him how to enable forkchoice dumps in your client so that we have a complete picture? 🙏

**etan_status** 12:01
`--debug-fork-choice=true`, then periodically poll/save the REST endpoint https://github.com/ethereum/beacon-APIs/pull/232

**sproul** 12:06
ours is <https://lighthouse-book.sigmaprime.io/api-lighthouse.html#lighthouseproto_array>

**potuz** 12:07
Thank you!

**tbenr** 12:20
ours is https://consensys.github.io/teku/#tag/Teku/operation/getProtoArray . it is enabled as long as you have rest api enabled

**potuz** 12:25
thank you Enrico.


### 2022-11-01

**tersec** 20:47
Any plans to resuscitate https://sepolia.beaconcha.in/ ?


### 2022-11-04

**remyroy** 19:30
<@97774605351010304> ⤴️ ?

**butta** 19:30
<:soontm:230340006219087873>

**butta** 19:45
~~We are on it, but will take some time. It will be our staging environment instead of prater in the future.~~


### 2022-11-05

**butta** 11:52
Available now - https://discord.com/channels/595666850260713488/598292067260825641/1038416935903309854


### 2022-11-29

**jgm** 21:09
<@&595685821026271242> ^^


### 2022-12-19

**seamonkey82** 13:20
It's been a little while since I've posted in here, so I thought I'd post an update.  I'm still running validators for all 20 client pairs using the develpment branches for each client on Goerli, and they're all functioning well at the moment.

Links to the validator dashboard and individual links for each client pair:
https://seamonkey.tech/goerli/goerli_validators.html

Tmuxinator config that loads everything:
https://seamonkey.tech/goerli/goerli.yml

Some disk usage stats:
```
643G    nimbus-erigon
639G    lighthouse-erigon
431G    lodestar-erigon
390G    teku-erigon
344G    lighthouse-nethermind
330G    prysm-nethermind
329G    prysm-erigon
318G    nimbus-nethermind
312G    teku-nethermind
304G    lighthouse-geth
288G    lodestar-nethermind
281G    nimbus-geth
273G    lodestar-besu
270G    teku-geth
268G    lighthouse-besu
248G    lodestar-geth
241G    nimbus-besu
239G    teku-besu
218G    prysm-geth
142G    prysm-besu
```

**pietjepuk** 14:42
Is this besu with checkpoint sync (that doesn't backfill iirc)? And Prysm was lacking something like that as well

**pietjepuk** 14:43
Don't quite understand how geth can be so low though, also not backfilling?

**barnabasbusa** 15:30
I was curious how much space our nodes use, and here are some numbers for the mainnet nodes: (note that Besu has been resynced from scratch with their bonsai structure, thats why its so appealing```
1.6T erigon-lodestar
1.6T erigon-prysm
1.5T erigon-nimbus
1.5T erigon-lighthouse
1.4T erigon-teku
1.2T nethermind-lodestar
1.1T nethermind-nimbus
1.1T nethermind-lighthouse
1.1T nethermind-prysm
1.0T nethermind-teku
1.0T geth-lodestar
947G geth-lighthouse
946G geth-prysm
923G geth-nimbus
886G geth-teku
688G besu-lodestar
645G besu-prysm
604G besu-nimbus
631G besu-lighthouse
577G besu-teku
```

**parithosh** 15:32
(I think a freshly synced nethermind should also take up ~700G now?)

**seamonkey82** 16:15
Yes, besu is using `--sync-mode=X_CHECKPOINT`.  All non-default configuration parameters that can be defined on the command line are in the goerli.yml linked above.  prysm-besu was most recently re-synced after some invalid forkchoice issues which have since been resolved.

**ajsutton** 20:38
The next version of Teku will also support `--data-storage-mode=MINIMAL` which only keeps historic blocks as far back as required by the spec (~5 months) rather than all the way to genesis (and like `PRUNE` doesn't store finalized states).  It won't be the default but will get the consensus layer disk usage to be almost fixed size (around 42Gb on MainNet).

**ajsutton** 20:39
I believe Nimbus is looking at supporting block pruning too.

**barnabasbusa** 22:24
would this mean that theoretically eventually (if everyone starts using pruning), then nobody going to be able to sync from genesis?

**barnabasbusa** 22:24
but only with checkpoint sync?

**ajsutton** 22:25
Potentially yes. Though no one should be syncing from genesis either. That said we do need to build out ways to get these historic blocks to support creating archive nodes and for historic records etc.  The Nimbus team have done a bunch of work on that.

**ajsutton** 22:26
We've been holding off supporting block pruning since before genesis so that we'd get those systems setup, but it's a bit of a chicken and egg problem. Supporting block pruning but not making it default is basically cracking the egg to try and get the chicken moving....

**ajsutton** 22:27
Might have strained that analogy a bit too much...


### 2023-01-03

**dimitry8570** 17:24
Following the EOF specific tests suggestion:
the simple vectors format that will check if the given eof code valid or not 
generatable with t8n 
```

"Filler"
{
    "testname" : 
    {
        "data" : [
            ":raw 0xeof",
            ":label code :raw 0xeof2"
        ],
        "expect" : [
            {
                "indexes" : {
                        "data" : -1
                },
                "network" : [">=Berlin"],
                "result" : true
            }
        ]
    }
}

"Test"
{
    "testname" : 
    [
        {
            "index" : "0",
            "code" : "0xeof0",
            "results" : 
            {
                "Berlin" : false,
                "Shanghai" : true
            }
        },
        {
            "index" : "1",
            "code" : "0xeof2",
            "results" : 
            {
                "Berlin" : false,
                "Shanghai" : false
            }
        }
    ]
}
```

**dimitry8570** 17:26
https://github.com/ethereum/tests/issues/1130


### 2023-01-06

**dimitry8570** 14:42
More EOF tests from Ori

https://github.com/ethereum/tests/pull/1126

**dimitry8570** 14:42
You can check /src/README.MD for test vector description


### 2023-01-12

**m.kalinin** 13:28
I have outlined high level checks that should cover Engine API changes introduced in Shanghai spec, https://hackmd.io/@n0ble/rywPcPTci cc <@892053833121923094>

**m.kalinin** 13:30
Those are basic and doesn't take into account what has already been covered

**marioevz** 14:02
Thanks <@425572898787426305> I'll work on merging this with the ones already implemented in my hive PR and ping you when I have the full list ready.

I'm currently finishing up the interop hive simulator because I think this will improve devnet stability in general.


### 2023-01-14

**jochembrouwer** 15:01
What is the current status of Shanghai tests on ethereum/tests ?

**jochembrouwer** 15:07
It seems like currently on develop the WithdrawalsRoot is set to 0x000...00 so this is invalid?

**jochembrouwer** 15:07
(on Shanghai)


### 2023-01-17

**siladu** 10:04
Aynone else had trouble with withdrawals hive tests 3 and 4 since the latest spec changes? Think it's related to the change from `-38003: Invalid payload  -> -32602: Invalid Params` in engine_forkchoiceUpdatedV2

```
./hive -sim "ethereum/engine" --sim.limit "engine-withdrawals" -client besu_local-a7c96ca-arm -docker.nocache besu
...
INFO[01-17|19:33:41] API: test started                        suite=0 test=3 name="Withdrawals Fork on Block 2 (besu_local-a7c96ca-arm)"
INFO[01-17|19:33:44] API: client besu_local-a7c96ca-arm started suite=0 test=3 container=13478766
INFO[01-17|19:33:46] API: test ended                          suite=0 test=3 pass=false
INFO[01-17|19:33:46] API: test started                        suite=0 test=4 name="Withdrawals Fork on Block 3 (besu_local-a7c96ca-arm)"
INFO[01-17|19:33:49] API: client besu_local-a7c96ca-arm started suite=0 test=4 container=ff63f477
INFO[01-17|19:33:51] API: test ended                          suite=0 test=4 pass=false
```

**marioevz** 17:47
Yes I made this update based on this spec change: https://github.com/ethereum/execution-apis/blob/main/src/engine/shanghai.md#request
It expects 32602 because we are sending the withdrawals pre-shanghai, or null-withdrawals post-shanghai, both in newPayload and fcU

**marioevz** 17:49
~~Ah wait, I made this change only on https://github.com/ethereum/hive/tree/engine-withdrawals-2, not on https://github.com/marioevz/hive/tree/engine-withdrawals-2 ~~<@341574016160497665>
Change is in both branches

**siladu** 20:57
Thanks. Yeh seems like we're sending 32602 correctly but tests 3 and 4 still consistently fail.


### 2023-01-19

**dimitry8570** 09:53
EOF test suite example WIP 
https://github.com/ethereum/tests/pull/1148/files


### 2023-01-20

**marioevz** 18:31
I was working on a test requested by <@360491619402776577> regarding EIP-3860, and the tx pool, the test was supposed to send tx with `initcode>MAX_INITCODE_SIZE` before and after Shanghai, and the `eth_sendRawTransaction` was supposed to accept the tx before the fork and reject it only afterwards, but both geth and nethermind seem to be rejecting it before, and I guess this is ok since this is left to client specific behavior, but just to confirm, are all clients going to do this ?

And to clarify, the test is not meant to test transaction inclusion in blocks, only rejection from RPCs, tx pool.

**mariusvanderwijden** 18:37
I think its okay to reject the tx before the fork. We just merged the change recently so old versions should still be able to execute those transactions

**marioevz** 18:38
I'll also check that newPayloadV2 returns invalid if these txs are included

**dimitry8570** 19:01
You can actually make a test with the block that has this transaction in the rlp and see if it gets verified on block import

**marioevz** 19:10
Yes, the test already exists in the execution-spec-tests, but I wanted to test the tx pool with this other one, because Marius found a bug where a tx with an initcode exceeding the limit was not rejected


### 2023-01-23

**siladu** 10:31
<@892053833121923094> what's the latest branch/instructions/etc for running withdrawals hive tests locally please?

**jasonframe** 10:33
<@892053833121923094>  Besu has been using https://github.com/ethereum/hive/tree/engine-withdrawals-2 branch for testing Withdrawals. Hopefully that is the right one

**marioevz** 10:34
Yes that is correct, and for the interop suite it's: https://github.com/ethereum/hive/tree/eth2-withdrawals-interop

**siladu** 13:12
GitHub - ethereum/hive at engine-withdra...


### 2023-01-24

**.fjl** 07:40
All current withdrawals tests are now in hive's master branch.

**dimitry8570** 10:21
Not the final Shanghai test pack, but we have a lot of new tests for a package.
EIPTests folder is not mandatory to pass and can contain tests out of specs

https://github.com/ethereum/tests/releases/tag/v11.3


### 2023-01-31

**marioevz** 16:43
Hey all, I'm finishing GetPayloadBodies tests on hive engine api test suite, but I wanted to get a general idea of whether all teams have this already merged or planning on merging soon? What's the general status for this ? Thanks!

**mariusvanderwijden** 16:45
We have an open pr here: https://github.com/ethereum/go-ethereum/pull/26232

**siladu** 20:05
We have a PR more or less ready: https://github.com/hyperledger/besu/pull/4980 
but need to test with a CL before we merge it, so if any CLs have it ready on master or in a branch please let me know.

**marioevz** 20:11
If you have a docker image I could run the current hive test set

**siladu** 20:17
It's mostly performance testing we need to do, but would be awesome to get a look ahead if we would pass hive...building image now cc <@1016224469704003675>

**siladu** 20:49
`docker pull siladu/besu:get-payload-bodies` 🙏


### 2023-02-02

**draganrakita** 15:01
Just stumbled on this, who is prunned and who is archive node? Geth is probably prunned and erigon is probably archive, what about nethermind and besu?

**chrishobcroft** 18:09
Don't know if this is the right place to raise this, but it's my best guess. I'm seeing weird behaviour on Zhejiang. Made some keys from staking-deposit-cli, deposited 20hrs ago using the launchpad, with funds from faucet, beaconcha.in sees the deposit, but my CL client (teku) reports `Unable to retrieve status for 2 validators`. Perhaps I'm out of touch when it comes to depositing, how long things take, what the process is, but I wonder whether teku ought to be reporting some kind of change of state for validator so far? Also, maybe the Zhejiang config is different from other networks, but something feels off. Also, perhaps anecdotally, beaconcha.in took longer than usual to report Validators with newly deposited funds. That's what first set off my senses.

**chrishobcroft** 18:10
Is anyone else seeing anything like this?

**barnabasbusa** 20:37
We having some issues getting correct votes on deposits. Basically the current genesis validators can’t agree on the newly deposited validator set yet.  Looking into how to fix it now.

**acolytec3** 23:42
We just merged our implementation in Ethereumjs so should be ready to go once CLs have something integrated

**marioevz** 23:48
latest hive tests are over here: https://github.com/ethereum/hive/pull/700
Should be merged soon, but feel free to grab this branch and run locally 👍

**acolytec3** 23:53
Will give it a shot.  We have a pretty low pass rate on engine api with hive tests so I don't have high hopes


### 2023-02-03

**acolytec3** 02:40
Finally got the `getPayloadBodiesByRange` tests running and one thing I noticed is hive is passing what look like JSON numbers in the `engine_getPayloadBodiesByRange` parameters list and not hex strings (e.g. passing `1` instead of `0x1` for `start`).  Shouldn't the `start` and `count` parameters be passed as hex prefixed strings, following on how other numeric parameters are passed?

**marioevz** 03:42
Hey thanks for pointing this out 🙂 I’ll take a look and see how I can fix it 👍

**acolytec3** 10:44
Cool, let me know when updated and will run them again

**acolytec3** 13:29
I can confirm that we do pass both of the `getPayloadBodiesByHash` tests (after a couple of small fixes in our code - so call that a trophy for `hive` maybe?)

**acolytec3** 13:59
Actually, I take that back.  I looked a little closer at the "fixes" I made and here again, I'm wondering if the test is wrong.  It looks like the `getPayloadBodiesByHash` tests are calling `newPayloadV1` with an `ExecutionPayloadV2` where `withdrawals` field populated with `null`, which is against spec if I understand things correctly.  `newPayloadV1` input parameter should be an `ExecutionPayloadV1` and should not have a `withdrawals` field at all

**marioevz** 14:50
Actually I take that back I looked a


### 2023-02-06

**chrishobcroft** 13:11
Hey, it seems that this fixed, we are experiencing similar on Ephemery testnet - do you have any wisdom to share?

**barnabasbusa** 13:23
got a config dir for ephermery?

**barnabasbusa** 13:26
We had the issue for `--contract-deployment-block on prysm/lodestar had to be set to 0` and change the eth1-follow-distance from 12 -> 2048

**barnabasbusa** 13:27
but the eth1 follow distance might not matter much

**pk910** 17:03
I think it's a different problem we have in ephemery. 
ETH1 votes look fine and are consistent (but took longer than expected to be consistent), 
however the network is currently not finalizing due to some bad block issues.
I guess new validator deposits are not processed during non-finality?

**sproul** 19:25
~~deposits _are_ processed during non-finality, just won’t be finalized~~

my bad, deposits are processed but `is_eligible_for_activation` checks finality before activating the validator


### 2023-02-13

**acolytec3** 16:01
Hive Withdrawals tests


### 2023-02-15

**gakonst** 05:52
Quick Q: Does Hive run on M1 without any problems?

**siladu** 06:15
I've not run into any


### 2023-02-16

**marioevz** 14:38
<@360491619402776577> I've added the empty tx + empty withdrawals sync test to this pr: https://github.com/ethereum/hive/pull/711
And can confirm that it catches the issue before the geth fix, and passes it afterwards

**mariusvanderwijden** 14:38
Nice, thanks!


### 2023-02-20

**rjected** 22:18
Hey! I have been setting up reth for continuous hive testing, and while testing found what I think is a known bug, leading to an incorrect `chain.rlp`. The core issue is that `rpctestgen` uses `gen.AddWithdrawal`, which can create a block that has multiple withdrawals with index 0. This behavior was noted in the withdrawals PR:
https://github.com/ethereum/go-ethereum/pull/26484/files#r1073061482

I have a repro in both `rpctestgen` and `go-ethereum`:
rpctestgen: https://github.com/Rjected/rpctestgen/tree/withdrawal-repro (just adds logs showing that the withdrawal indexes are both zero)
to run: build the `rpctestgen` binary and run it

go-ethereum: https://github.com/Rjected/go-ethereum/tree/dan/withdrawal-gen-repro
to run: run the tests in `core`, the test `TestGenerateWithdrawalChain` should fail

I discovered this when running `rpc-compat` tests on reth, which use a `chain.rlp` generated by `rpctestgen`, added here:
https://github.com/ethereum/execution-apis/pull/334

Who is the best person to talk to for investigating this, so the `chain.rlp` included in that test suite can contain proper indexes? Right now reth verifies that the indexes are monotonically increasing when we import the chain, so I assume `gen.AddWithdrawal` just needs to be fixed?


### 2023-02-21

**.fjl** 16:58
If you have a good fix, just submit it to go-ethereum!

**.fjl** 16:58
We'll review it and then the chain can be regenerated

**rjected** 17:36
cool! sounds good, will attempt a fix


### 2023-02-22

**gfukushima** 10:37
Hi there, I've created this PR https://github.com/ethereum/hive/pull/730 to patch a previous change I've added to the besu.sh file on hive.
Please kindly review that and let me know if there's any additional changes required.


### 2023-02-23

**.fjl** 21:54
I have deployed the besu change to hivetests2 and hivewithdrawals!

**.fjl** 21:55
btw, not sure what's happening with besu, but it has 11 failures in the withdrawals tests: https://hivewithdrawals.ethdevops.io/suite.html?suiteid=1677177561-ea47510ce6dd7c2bfabda68879da2617.json&suitename=engine-withdrawals

**.fjl** 21:56
it was passing all tests previously

**.fjl** 21:57
Some of these tests were changed recently to use JSON-RPC batch requests

**.fjl** 21:58
That could be related


### 2023-02-24

**siladu** 01:42
Thanks! We updated the default batch request max size to be 1024…are you sending batches larger than that?

**gfukushima** 05:52
thanks for the heads up, we already identified what caused that regression.


### 2023-02-28

**pi118** 08:13
Sep, transferred to others, others have been received on the blockchain, but the wallet does not show! Sep, this is hard!

**mariusvanderwijden** 08:16
Yeah there might be an issue with metamask atm. Looks like they do not show some balances correctly


### 2023-03-01

**robocopsgonemad** 14:17
anyone testing validator exits yet on sepolia? None are indicated on beaconcha.in but idk if the explorer supports it yet?

**jgm** 14:24
No exits on sepolia to date.

**parithosh** 14:41
Not yet, I've only tried out BLS changes but I can trigger an exit of one of the inflation validators.

**parithosh** 20:31
I just triggered a voluntary exit of validator 1550: https://sepolia.beaconcha.in/validator/1550#withdrawals


### 2023-03-06

**joyvoister** 11:24
hello guys, good afternoon.. 

I want to build a public testnet on a VM that anyone can participate in validating to my public blockchain,
by utilizing tools from 
https://github.com/ethpandaops/ethereum-genesis-generator for all config testnet
https://github.com/protolambda/eth2-bootnode for built ENR bootnodes.

after all configs are made. what is the next step sir?

**joyvoister** 15:43
<@456226577798135808>


### 2023-03-07

**joyvoister** 04:44
any team online?


### 2023-03-16

**gatheca.george** 16:56
I have a beacon/validator (prysm, lighthouse, teku, nimbus) running, the beacon is using a bootnode to find peers and is peered successfully to other clients on the custom network. Am curious to know the recovery mode of a beacon when I kill/stop all existing connections using a tool like conntrack in linux. Does the beacon know how to recover from that, i.e detect that TCP peering connection has been killed and reconnect again.

Context: Am running a custom testnet and doing some network issues tests. Example placing a firewall to block peering port and stopping all existing connections, then the validator is unable to finalize without peers. After a while, am removing the firewall and observing the beacon/validator. Noted its still not able to finalize even when given enough time, but when I restart them, they detect peering is possible now without firewall and finalize correctly. This happens for all client types.
Question: Should it not be able to recover without a restart?


### 2023-03-21

**yperbasis** 10:46
Who runs this erigon validator https://sepolia.beaconcha.in/validator/333 ?

**mariusvanderwijden** 10:47
cc <@199561711278227457>


### 2023-03-22

**barnabasbusa** 13:08
https://github.com/eth-clients/sepolia/tree/main/bepolia it should be ran by Erigon team. EF only runs 0-99 validators. (and some more "inflation ones")


### 2023-03-24

**seamonkey82** 14:08
Asking here since the answer might vary from client to client,.  How do each of the Shapella-ready CL clients respond to a bls-to-execution change pre-fork?

**barnabasbusa** 15:12
Some clients support it, e.g prysm/lodestar/lighthouse, and some don't support it before the activation slot, like nimbus/tteku.

**pietjepuk** 15:52
"support" as in, allow you to put it in some local queue. Broadcast will only happen after the fork, and I presume incoming messages are ignored until the fork (I know for sure LH does ignore them pre-fork, not sure about the other clients)


### 2023-03-25

**yorickdowne** 01:05
Interop note: Erigon falls over with current Lighthouse. "Falls over" as in stops responding on Engine API / eth_syncing and can't shut down fully on SIGTERM. Reproducible on Goerli and mainnet. <https://github.com/ledgerwatch/erigon/issues/7172>


### 2023-03-27

**sproul** 10:31
If you have LH debug logs from this occurring please DM them to me 🙏 I would like to investigate it from our side to see if it is the getPayloadBodies methods that are causing strife

<@&688101493978562687> Is there an investigation on-going on your side? If there's anything you need to know about LH's behaviour please let us know

**yorickdowne** 10:32
Can do you one better: debug and trace logs are attached to the issue. <https://github.com/ledgerwatch/erigon/issues/7172>

**yorickdowne** 12:34
Pari thought this was fixed with latest releases, but both mine and an ethstaker user's testing show the issue persists.

**parithosh** 14:20
ah updating erigon didn't help, but upgrading lighthouse to their latest release helped

**parithosh** 14:20
i.e: LH `v4.0.1-rc0` & erigon `v2.41.0` is still borked. But LH `v4.0.1` and erigon `v2.41.0` seems fine on our system.

**yorickdowne** 14:53
I tested `4.0.1` with `2.41.0` and so did another user. After ~1 hour on Goerli, issue seen.

**yorickdowne** 14:53
Fully synced Erigon and Lighthouse

**yorickdowne** 14:59
<@199561711278227457> , `4.0.1` is literally just a version number change. <https://github.com/sigp/lighthouse/commits/stable> If `4.0.1-rc.0` fails so will `4.0.1`

**parithosh** 16:34
definitely got no explanation on my side then :/
I am still syncing the node, earlier it refused to sync but now it does. Perhaps the issue i saw was then unrelated and i'd face yours once the sync is done


### 2023-03-28

**yorickdowne** 11:31
Prysm<->Erigon also fails. This strengthens the idea it’s a GetPayloadBodiesByRange problem, as Prysm v4 added that functionality, just like Lighthouse v4 did

**nishant0** 11:34
Not exactly <@219015859182632960>

**nishant0** 11:35
We haven't added it to our main engine paths, so our engine methods will not use it

**nishant0** 11:35
It is implemented as a separate method, but that isn't used anywhere

**yorickdowne** 11:35
Interesting. Then how does someone see this issue with Prysm - curious

**yorickdowne** 11:36
Got it

**nishant0** 11:36
Can you link where they have issues with prysm erigon ?

**yorickdowne** 11:41
In the Erigon Discord, which requires an invite: <https://discord.com/channels/687972960811745322/687972960811745326/1090222073181380628>

**yorickdowne** 11:42
I noticed Erigon building a block for every block, when paired with Prysm. Does Prysm always ask the EL to prepare a block, even if no proposal is requested by the chain?

**yorickdowne** 11:45
There's a report of Nimbus:Besu failing. Nimbus team is on it. <https://discord.com/channels/613988663034118151/771033358363918347/1090182584195108865>

**yorickdowne** 11:48
Not to put too fine a point on it - maybe Pari and team can help client teams set up test environs where they can soak-test their client paired with all clients on the other side? So a CL team tests with all four (soon five?) ELs, an EL team tests with all five (six if also Grandine) CLs.

**nishant0** 11:51
Yeah I don't have access to that server. I don't think this is true, otherwise I expect it to be the case for all ELs not just erigon. But prysm logs would be helpful to diagnose if its indeed some issue on our end

**yorickdowne** 11:52
Do you want debug logs in that case?

**nishant0** 11:52
yes, that would help

**yorickdowne** 11:52
OK give me a few

**yorickdowne** 12:09
<@476250636548308992>
[attachment: prysm-erigon-block-prod.debug.log.tar.gz]

**nishant0** 12:09
ty

**yorickdowne** 12:10
On the Erigon side I see this, which it doesn't do when paired with other CLs:
```
execution_1  | [INFO] [03-28|12:07:14.220] [1/5 MiningCreateBlock] Start mine       block=8732553 baseFee=124388253093 gasLimit=30000000
execution_1  | [DBUG] [03-28|12:07:14.220] [1/5 MiningCreateBlock] DONE             in=81.037µs
```

**yorickdowne** 12:14
This issue has a pprof when Prysm:Erigon hangs: <https://github.com/ledgerwatch/erigon/issues/7172#issuecomment-1486727377>

**parithosh** 12:50
we actually have something designed just for it, was waiting for all client releases to be up to run it (which i guess is now): https://github.com/samcm/ethereum-sync-testing

at this point we'd wait till erigon's regression is fixed i guess

**yorickdowne** 12:52
Erigon team has been quiet, no engagement in the Github issue and minimal engagement in Discord. If you have a contact, can you gently prod them?

**parithosh** 12:52
Yup, on it 😄

**yperbasis** 14:29
Please check if https://github.com/ledgerwatch/erigon/pull/7199 helps

**yorickdowne** 15:34
Thanks! Will check in tonight and then tomorrow. Test is running.

**yorickdowne** 22:54
It went well so far. I’ll be switching the test over to v2.42


### 2023-03-29

**yorickdowne** 11:02
Good for 12 hours, and the 7199 pr was good for 7 hours before that. Previously it showed in 5-6 hours or faster. 
Thanks for getting this fixed!

**yorickdowne** 20:53
User reports of Nimbus:Besu connection woes. I appear to be able to reproduce. Grabbing debug logs. <https://github.com/status-im/nimbus-eth2/issues/4773> as well as <https://github.com/hyperledger/besu/issues/5281> because I can't tell whether it's a Nimbus issue or a Besu issue.


### 2023-03-30

**yorickdowne** 13:45
Still testing - maybe not a general concern but only something that happens on a "potato"


### 2023-03-31

**siladu** 03:27
Seems https://goerli.checkpoint-sync.ethdevops.io/eth/v2/debug/beacon/states/finalized is down.
Is there an alternative other than pointing to existing nodes?

**siladu** 07:28
added some questions and analysis to https://github.com/hyperledger/besu/issues/5281


### 2023-04-18

**gfukushima** 23:40
Hi<@892053833121923094>, how often does hive get updated to run using the latest commit of the master branch?

**marioevz** 23:42
Hey, I think right now it's a manual process, I don't think it's automated

**gfukushima** 23:47
Alright, thanks!


### 2023-04-29

**jwasinger** 18:02
what is the `tf` command referenced in the README/docs for https://github.com/ethereum/execution-spec-tests ?


### 2023-05-01

**lightclient** 12:57
"test filler" it's the executable provided by the repo

**jwasinger** 15:42
okay.  i've followed the installation instructions in the readme and `tf` is not on my path

**lightclient** 15:45
hmm that i'm not sure about

**marioevz** 15:49
Could any of the lines or the venv activation failed? It should be in `./execution-spec-tests/venv/bin/tf` after running the instructions in the readme

**jwasinger** 17:05
it ended up being a python version mismatch (and having to install a million packages on my new machine lol)


### 2023-06-01

**sproul** 13:58
Opened an issue for c-kzg about making it easier to compile with both minimal & mainnet configurations: <https://github.com/ethereum/c-kzg-4844/issues/312>

**sproul** 13:59
This may ease some pains with enabling minimal specs in clients. It would certainly help Lighthouse, where we usually compile binaries and tests to support minimal & mainnet


### 2023-06-29

**marioevz** 19:18
In the case surfaced by Marius where the network version of a blob transaction made it into a block, and this somehow spread to other clients, we are adding a test where the full network version of the transaction is received in `engine_newPayloadV3`, I'm unsure about what to actually expect as response here, whether it could be an error such as `invalid params` or `INVALID`, because the payload could actually be valid, and responding `INVALID` could make the CL take an incorrect decision. I'd like to hear others' opinions <@425572898787426305> <@277500722655002624> <@360491619402776577>


### 2023-06-30

**m.kalinin** 10:33
To be more precise, `ExecutionPayload` contains an unsuitably formatted transaction? I.e. the format is correct, the payload is correct but this format does not meant to be used in the `transactions` list?

If this is the case then `INVALID` would be the response; `invalid params` is for the case when CL messes up with the params while this is clearly not this type of situation. This is more the payload has been built incorrectly, like if there were a malformed RLP string in it.

**marioevz** 14:28
Exactly, the transaction is well formatted as the network version of the blob transaction, but the version we expect in the header and the payload is the version without the full blobs.


### 2023-07-01

**m.kalinin** 08:28
Got it! Then I think `INVALID` should be returned


### 2023-07-03

**stefanbratanov** 08:46
Got a question about the p2p changes for Deneb introduced in https://github.com/ethereum/consensus-specs/pull/3360/ 

Specifically the rule:
```
[IGNORE] the epoch of aggregate.data.slot is either the current or previous epoch (with a MAXIMUM_GOSSIP_CLOCK_DISPARITY allowance) -- i.e. compute_epoch_at_slot(aggregate.data.slot) in (get_previous_epoch(state), get_current_epoch(state))
```

Given we are retrieving the previous epoch and the current epoch from the ssz `state`  and the slot is available as `aggregate.data.slot` how can  we account for the MAXIMUM_GOSSIP_CLOCK_DISPARITY in this case?


### 2023-07-04

**sproul** 00:17
the way I've always understood gossip clock disparity is that you accept messages based on what the oldest allowable/newest allowable slot would be with the tolerance. So in this case the minimum is `slot(previous_epoch.start_slot() - 500ms)` i.e. `previous_epoch.start_slot() - 1`. And the maximum is `slot(current_epoch.end_slot() + 500ms)` i.e. `current_epoch.end_slot() + 1`. This does seem a little strange

**m.kalinin** 06:44
In this particular case it is impossible to hit the minimum while the maximum is theoretically possible but not sure if it is useful. I think the disparity is rather applicable to short ranges, in this case it doesn't seem to matter that much


### 2023-07-07

**_shemnon** 15:07
Working on EIP-6780, and I'm looking for some clarifications.
Pre-EIP if an account self-destructed with itself as beneficiary it would wind up losing it's ether (supported by https://github.com/ethereum/execution-specs/blob/master/src/ethereum/homestead/vm/instructions/system.py#L354-L357).

Post EIP, should that set-to-zero be replaced with ether-stays-in-account?  If so I think it deserves a callout in the EIP as a change in behavior, even though it could be derived.


### 2023-07-19

**timbeiko** 08:37
<@403707149043105803> is this the same issue as mentioned here? https://ethereum-magicians.org/t/eip-4758-deactivate-selfdestruct/8710/38

**_shemnon** 12:33
Yes it is.  That's some very clear signal ether burning should stay for same tx self destructs.


### 2023-07-28

**marioevz** 01:00
Hey all, if there is any execution client with 4788 implemented let me know your branch, I have some hive tests for verification of the new Engine API methods but have not been able to test my tests 🙂

**robocopsgonemad** 18:25
it looks like the execution tests have moved from `https://github.com/ethereum/execution-spec-tests/blob/main/fillers/cancun/eip4844_blobs/blob_txs.py` (for example). I ran into this while trying to run hive locally, and all my tests are failing and those test links are all 404ing.  This was running off of the master branch of hive. Is there another branch we should be using to make sure clients are passing hive prior to devnet8?

**marioevz** 19:08
The test files moved from `fillers` to `tests`, and the files now all have `test_` prefix, so the new path is https://github.com/ethereum/execution-spec-tests/blob/main/tests/cancun/eip4844_blobs/test_blob_txs.py

**marioevz** 19:11
We need to refill them all with 4788 still and update the pyspec sim, please try these branches for the engine api checks:
- without 4788: https://github.com/marioevz/hive/tree/engine-api-blobs
- with 4788: https://github.com/marioevz/hive/tree/engine-api-blobs-beacon-root

Run either of them using:
```
./hive --sim ethereum/engine --sim.limit "engine-blobs/" --client-file ./configs/4844.yaml --client <the client>
```

**robocopsgonemad** 22:02
We need to refill them all with 4788


### 2023-07-29

**spencer_tb** 12:02
If you want to do a further sanity check on the 4844 changes only, you can run the updated 4844 only `execution-spec-tests` in the pyspec sim on this branch: 
https://github.com/spencer-tb/hive/tree/cancun-dn8-4844-only
(geth & nethermind are passing these on my end)
```
./hive --sim ethereum/pyspec --client-file ./configs/cancun.yaml --client <the client>
``` We will post the 4884 & 4788 pyspec sim branch asap


### 2023-07-31

**barnabasbusa** 10:50
Hey <@892053833121923094> how are devnet 8 tests coming along?

**marioevz** 14:16
We made a lot of progress on the Engine API and the execution-spec-tests and need to put it all together today

**marioevz** 14:19
The 4788 issue, we are going to workaround it in the tests but I think we need to discuss a proper solution in ACD-E, and we need to pre fund the stateful precompile account in the devnet

**parithosh** 14:46
is that different from the other precompiles that we fund?
random example: https://github.com/ethpandaops/4844-testnet/blob/master/network-configs/devnet-7/genesis.json#L234

**marioevz** 14:49
Ah it's exactly the same 🙂 this should work: https://github.com/ethpandaops/4844-testnet/blob/55895464d4afc52382078341c265df2f3f6ce33b/network-configs/devnet-7/genesis.json#L54

**marioevz** 14:50
We had to add this to every Cancun test so we don't have issues with the state root not matching, but it seems like it's working and we should be able to fill all tests soon 🙂

**parithosh** 14:56
Awesome, that should be extremely simple for us to add to the genesis tool in that case. cc <@861807242156572722> in case you wanna update the etb tooling stack.

**parithosh** 14:56
could i bother you for the opcode? afaik we have to fund the opcode with 1 right?

**marioevz** 14:57
It's that exact line I linked, we just need to make sure that it's in the alloc for the devnet, and in our case all tests

**marioevz** 14:58
```
"0x000000000000000000000000000000000000000b": {
"balance": "1"
}
```

**marioevz** 14:58
The problem in our case is that without it, the storage was cleared because the precompile was detected to be an empty account and deleted

**parithosh** 15:00
ahh got it! thanks 😄
i guess we dont need to make any changes then

**marioevz** 15:00
Yep it should work as is right now 🙌

**parithosh** 15:01
the infinite wisdom of <@&904097637085614120> saves us time years later


### 2023-08-03

**arnetheduck** 11:42
<@&688090867927482525> known issue?
```
Aug 02 22:04:30 brevis geth[775]: ERROR[08-02|22:04:30.584] Beacon backfilling failed                err="missing beacon header 12107819"
Aug 02 22:04:30 brevis geth[775]: panic: runtime error: invalid memory address or nil pointer dereference
Aug 02 22:04:30 brevis geth[775]: [signal SIGSEGV: segmentation violation code=0x1 addr=0x0 pc=0xe2d5c5]
Aug 02 22:04:30 brevis geth[775]: goroutine 99 [running]:
Aug 02 22:04:30 brevis geth[775]: github.com/ethereum/go-ethereum/eth/downloader.(*skeleton).cleanStales(0xc001751180, 0xc03b718240)
Aug 02 22:04:30 brevis geth[775]:         github.com/ethereum/go-ethereum/eth/downloader/skeleton.go:1145 +0x445
Aug 02 22:04:30 brevis geth[775]: github.com/ethereum/go-ethereum/eth/downloader.(*skeleton).sync.func3()
Aug 02 22:04:30 brevis geth[775]:         github.com/ethereum/go-ethereum/eth/downloader/skeleton.go:375 +0x45
Aug 02 22:04:30 brevis geth[775]: github.com/ethereum/go-ethereum/eth/downloader.(*skeleton).sync(0xc001751180, 0xc00ea14b40?)
Aug 02 22:04:30 brevis geth[775]:         github.com/ethereum/go-ethereum/eth/downloader/skeleton.go:434 +0xe05
Aug 02 22:04:30 brevis geth[775]: github.com/ethereum/go-ethereum/eth/downloader.(*skeleton).startup(0xc001751180)
Aug 02 22:04:30 brevis geth[775]:         github.com/ethereum/go-ethereum/eth/downloader/skeleton.go:271 +0x208
Aug 02 22:04:30 brevis geth[775]: created by github.com/ethereum/go-ethereum/eth/downloader.newSkeleton
Aug 02 22:04:30 brevis geth[775]:         github.com/ethereum/go-ethereum/eth/downloader/skeleton.go:233 +0x1da
```

**arnetheduck** 11:43
mainnet instance catching up after a few weeks of downtime

**.fjl** 11:43
probably

**.fjl** 11:43
was it a repeatable issue or just one time?

**arnetheduck** 11:44
let's see

**arnetheduck** 11:45
it started again at least, let's see if it crashes

**holiman** 12:09
Not a known issue, no

**holiman** 12:09
What is the commit hash of the geth you're using?

**holiman** 12:09
(full version string)

**arnetheduck** 12:25
instance=Geth/v1.11.6-stable-ea9e62ca/linux-amd64/go1.20.3

**holiman** 12:33
Could you please file a ticket?

**spencer_tb** 19:43
Pre-release of `execution-spec-tests` - includes our current devnet-8 fixtures that we are running in the pyspec hive simulator
https://github.com/ethereum/execution-spec-tests/releases/tag/v1.0.1

Once we consolidate on the beacon root spec change a full release will be made with additional coverage shortly afterwards


### 2023-08-04

**__flcl** 09:19
<@543900561460822016> <@&688090867927482525> could you take a look? Geth most likely has/had the same issue https://discord.com/channels/981263820997673040/981264182261473280/1134549427412017363

**lightclient** 11:41
could you add me to server?

**signalone** 11:52
done


### 2023-08-07

**marioevz** 16:36
Just to recap, we are going to put the precompile bytecode in the genesis for hive/testnets, and, just for devnet 8, no system transactions yet, the client must do a state update at the beginning of the block execution, just like it was doing before for the version that had no bytecode.

Is this correct?

**g11tech** 16:37
and address stays same?

**marioevz** 16:37
Just for devnet 8 yes

**g11tech** 16:38
sounds good to me

**marioevz** 16:39
We'll work on the hive updates today then, also for execution-spec-tests 👍

**__flcl** 17:10
Do you guys expect the nonce change?

**marioevz** 17:11
I think we should remove that, is that ok?

**demiurgos_23** 17:13
and what should be done in it's place to avoid account cleanup ?

**marioevz** 17:13
We'll add the bytecode to the alloc, in all hive tests and the devnet genesis

**marioevz** 17:13
the genesis alloc*

**demiurgos_23** 17:14
so the account will be there since the start ?

**marioevz** 17:15
Yes, just like if it was predeployed in mainnet, at 0xb, the address might change after devnet 8

**demiurgos_23** 17:16
perfect then


### 2023-08-08

**marioevz** 15:23
Hey all, I created this issue on the hive repo to discuss Devnet 8 implementation for 4788: https://github.com/ethereum/hive/issues/818

Please feel free to comment and include anything I missed 🙌

**marioevz** 23:20
Preliminary PRs for hive and execution-spec-tests for the EIP-4788 pre-deploy: https://github.com/ethereum/hive/pull/820 https://github.com/ethereum/execution-spec-tests/pull/246


### 2023-08-11

**marioevz** 18:27
Release v1.0.2 for the execution spec tests containing 4788 v2 is now out! https://github.com/ethereum/execution-spec-tests/releases/tag/v1.0.2

Contains 4788 v2 Blockchain JSON Tests with the considerations listed in the release page.

We will be updating hivecancun web page in the following hours to run these fixtures, so the failure/pass rate might go up due to this.

Please let us know if you find any issues running these tests! 🙌

**marioevz** 18:29
cc <@543900561460822016> <@758579010027782144> <@583892532644151312> <@508125616940515329> <@827653956955406406>

**marioevz** 23:04
https://hivecancun.ethdevops.io/ is now live with the new v1.0.2 fixtures containing 4788v2, and most of Cancun tests should still pass, but all tests that call the Beacon Root pre-deploy will fail, mainly because of the gas usage on the call, since we are not using a pre-compile with fixed gas anymore, and also there are new tests that use access lists when calling the beacon roots contract


### 2023-08-13

**jochembrouwer** 06:35
We pass all the tests here: https://github.com/ethereumjs/ethereumjs-monorepo/pull/2955

Changes are in the description, the final 2 points are which fix these fixtures for us (other changes have to do with engine api).

Notably, it found the  bug that EthJS did not charge for 4844 access lists 😮


### 2023-08-18

**yperbasis** 14:30
<@892053833121923094> Could you pls set HISTORY_STORAGE_ADDRESS in Hive tests to the same value as in https://github.com/ethereum/EIPs/pull/7456 ?

**yperbasis** 14:51
Actually, is BEACON_ROOTS_ADDRESS supposed to be 0x89e64Be8700cC37EB34f9209c96466DEEDc0d8a6 or  0xBeAC00541d49391ED88ABF392bfC1F4dEa8c4143 ? I'm confused. cc <@543900561460822016> <@211091239112671234>

**holiman** 15:02
The latter afaic

**marioevz** 15:14
Hi, we were going to wait until the address is finalized to avoid updating the tests multiple times because the code and the address is still subject to change, that’s the reason it’s set to 0x0b in the tests currently

**marekm3498** 15:31
Shouldn't we pass an address via genesis/chainspec parameters to clients in hive tests then? Wdyt?

**marioevz** 15:34
I think that could work for nethermind but geth has no parametrization options for the precompiles (or special addresses) in the past iirc

**marioevz** 15:36
What I like about not having to parametrize values in tests is that I'm more confident that I'm testing what will end up in mainnet

**marioevz** 15:37
But that's just my feeling, if everyone else feels like parametrizing we'll change the tests no problem 🙌

**marekm3498** 16:21
yeah, that is a good point 🙂 agreed


### 2023-08-22

**poojaranjan** 18:27
PEEPanEIP testing with <@199561711278227457> <@892053833121923094> <@412614104222531604> . If you want to join the call. starting in 3 mins. 

Join Zoom Meeting
https://us02web.zoom.us/j/89886867265?pwd=anZEVC9kWm4yNkhYNFRoaDVCQUhKdz09


### 2023-09-06

**marioevz** 20:11
I'm adding more tests to the Engine API sim in hive, and I noticed that this excerpt from the paris version for `engine_forkchoiceUpdatedV1` is no longer followed by some clients on `engine_forkchoiceUpdatedV3`:
> the payload is deemed `VALID` and `forkchoiceState` has been applied successfully, but no build process has been started due to invalid `payloadAttributes`
That is, the head of the chain is not applied on missing `parentBeaconBlockRoot`.

So I just wanted to check whether this ok, because on V1, the head was updated, and there is no mention of this changing on the cancun version of the spec

<@758579010027782144> <@543900561460822016> <@508125616940515329> <@827653956955406406> <@583892532644151312>

**jochembrouwer** 20:17
Which clients do not follow this? I have not thoroughly checked but it seems that Cancun changes do not override the Paris spec (? - please recheck 🙂 ) -> therefore, clients should follow the spec, or the spec should be updated 🙂

**marioevz** 20:19
I've only tried eth-js and geth, and I'm trying the rest right now, and they return the error but do not apply the head update

**marioevz** 20:20
They _do_ apply the head if, for example, what's incorrect is the timestamp (equal to zero or less than the parent on top of which the payload is being built)

**jochembrouwer** 20:25
I am not 100% certain but I think this is wrong behavior. With wrong `payloadAttributes` we should definitely error (I am not sure what the tests result into)

**jochembrouwer** 20:25
So I would argue that the original Paris rules are correct. (What does EthJS / Geth return in this scenario?)

**jochembrouwer** 20:26
(Might also have understood this scenario wrong 😅 )

**marioevz** 20:54
Yes, and it does error out in all cases, but the thing is that Paris rules have a case where due to invalid payload attributes, it errors out, and it also updates the forkchoice, so the error is different in the case of the beacon root, but the thing I'm not sure is whether the forkchoice must be applied or not.

My guess is that it probably should because if the CLs have been making assumptions based on this since the beginning, it would be better not to break them.

**marioevz** 20:58
Although there are two different errors for this:
- On V1 it's error `-38003`, which is `Invalid payload attributes`
- On V3 it's error `-32602` due to the missing beacon root

**jochembrouwer** 21:00
Ok great, thanks 😄

**jochembrouwer** 21:01
I will investigate tomorrow 🙂


### 2023-09-07

**jochembrouwer** 15:18
I think you are right here, in this case the behavior seems to be equal to the Paris rules (except the error code is different), but the same (old) behavior should work. Maybe <@792822129019584562> could also take a look here? 🙂

**marioevz** 15:58
Awesome, thanks for taking a look 🙌  this test is included in this PR: https://github.com/ethereum/hive/pull/840

**g11tech** 16:20
yes we might bot be applying head update because we might be inspecting timestamp in the begining itself

**g11tech** 16:23
for paris/v1 we(ethereumjs) are not validating timestamp as well so v1 will get applied and additional input will just be ignored (most likely)

**g11tech** 16:25
imo the validations whatever can be done in start, should be done in start, so would favor not applying fcU if the timestamp is of future.

**g11tech** 16:28
but ofcourse we should be able to update our validations post applying fcu as well

**marioevz** 23:06
Another slight difference in behavior I just found is that ethJS can reject a payload that has an incorrect BlobGasUsed with `INVALID` even during syncing, which I think makes a lot of sense, geth and nethermind return `SYNCING`

I can add a check to accept either of the responses, or force requiring `INVALID` on this specific test case but would like to know the opinion of others <@543900561460822016> <@758579010027782144>

**marioevz** 23:09
IMO the spec does explicitly require this on:
> sync is understood as the process of obtaining data required to validate a payload
But the information is there because it has the transactions and the blobgasused does not depend on the parent


### 2023-09-08

**marekm3498** 09:44
Yes, I agree with you. I also think that it should be `INVALID` . Do you have a hive test that we could run? cc:<@277500722655002624>

**lightclient** 11:56
makes sense to me to return invalid there

**marioevz** 14:48
Yes you can use branch https://github.com/marioevz/hive/tree/refactor-legacy-engine-api-tests and command:
```
./hive --client-file ./configs/cancun.yaml --client <nethermind or go-ethereum or any client> --sim ethereum/engine --sim.limit "engine-cancun/Invalid Blob"
```

**marioevz** 14:50
Should run four similar test cases, but two of them are syncing variants.

If you have time and want to check the rest of the tests you can run with `--sim.limit "engine-cancun/"`, and this will run around 180 tests, but there might be some test issues here and there

**marioevz** 14:51
also the logs have increased significantly because almost all tests send blob txs and these end up in the logs, I still need to work on reducing these sizes

**__flcl** 15:15
Thanks!


### 2023-09-09

**ryanleeschneider** 19:43
How does one get the full blob from a tx on devnet-8?  For example this blobscan tx? https://blobscan.com/tx/0x857d3783098e9b0e0fc8b3d5278360a2178f5699f7d96cf5ff29e16b40b6ce6b I found the blob here in the explorer: https://light-beaconchain-explorer.dencun-devnet-8.ethpandaops.io/slot/175476 is that using beacon chain APIs to get the data?

**ryanleeschneider** 19:47
Actually how do I know which of the three sidecars is for the above tx?

**pk910** 21:30
Yes, there is a beacon api for it:
https://ethereum.github.io/beacon-APIs/#/Beacon/getBlobSidecars
The actual tx is a special type 3 tx that links to the committment

**ryanleeschneider** 21:37
Thanks! Is there a public beacon API for devnet-8 available? Is didn’t see one listed on the eth panda ops site.  Also how do I know which blob aligns with which 4844 tx in the block?  Basically trying to figure out if I have a tx hash of a recent blob tx how I would get the actual blob from there. Or more specifically how I would recreate the entire “network payload” of that tx.

**ryanleeschneider** 21:38
The tx has the blob versioned hashes but how do I go from that to a commitment?

**pk910** 22:40
I think you'll need to do it the other way round. 
You get a list of commitments from the beacon block and you can get the versioned hash from each of these via:
`blob_versioned_hash = 0x01 + sha256(commitment)[1:]`
then compare the versioned hash with what is linked from the tx


### 2023-09-10

**parithosh** 08:53
we have one behind basic auth, happy to share the credentials with you if you need it (doesn't really change between devnets for a given fork)


### 2023-09-11

**marioevz** 16:31
Hey EL devs, I'm having different issues with a hive test that corrupts the versioned hashes and expects an invalidity response.

I'm having various responses and different fails from each client, but basically the test is based off a template test where we invalidate one payload, e.g. by modifying the state root, then we force syncing by setting the head to a parent of the invalid payload.

This works for any other field because the client syncs and detects the issue, but for the versioned hashes, this doesn't work because the versioned hashes list that the CL provided is only sent on the NewPayload directive, but not kept on chain (afaik).

It seems to me that this is an spec issue, but wanted to bring it up to hear other opinions.

If you want to run the test please use https://github.com/marioevz/hive/tree/refactor-legacy-engine-api-tests branch and run:
```bash
./hive --client-file ./configs/cancun.yaml --client <go-ethereum/ethereumjs/any client> --sim ethereum/engine --sim.limit "engine-cancun/Invalid VersionedHashes NewPayload"
```
<@543900561460822016> <@508125616940515329> <@758579010027782144> <@583892532644151312> <@827653956955406406>

**marioevz** 16:37
By Versioned Hashes I mean `expectedBlobVersionedHashes` in here: https://github.com/ethereum/execution-apis/blob/main/src/engine/cancun.md#request


### 2023-09-12

**marekm3498** 11:53
We've analyzed those test cases, and in the case of Nethermind, it's all about LatestValidHash. It will be less complex for us to maintain the current logic. Nonetheless, I assume that we have to pass LVH here, so we are going to fix it.

Question for CL devs: Do you think ELs should support LVH in the case of malformed `expectedBlobVersionedHashes`?

**m.kalinin** 12:43
Isn't `blobVersionedHashes` check similar to `blockHash` check in which a payload is self-contained and can be rejected even though the parent payload isn't available to EL? Thus, the LVH is set to `null`. Tho the spec doesn't say anything about when this check should be run, i.e. the order of checks isn't clear

**marekm3498** 13:44
<@425572898787426305> - exactly. That is how Nethermind works now and we would like to stay with this logic if no problems for CLs.

We reject such invalid payload before we even check if we have a parent

**robocopsgonemad** 15:40
Besu does not implement this the same way as Nethermind, but it would not be difficult to adopt that approach.


### 2023-09-13

**marioevz** 03:31
Hi all, the latest hive update to the Cancun Engine API tests for devnet-9 has been merged to master: https://github.com/ethereum/hive/pull/840 and https://github.com/ethereum/hive/pull/839
It contains the updated beacon root contract (`0xbEac00dDB15f3B6d645C48263dC93862413A222D`), as well as updated tests from the Engine API suite running on Cancun and using Blob transactions everywhere, so there is an increase in the number of tests in the `engine-cancun` suite from 55 to 216 tests.
We will be updating hivecancun page in the coming days, along with the new EVM tests from execution-spec-tests, in the meantime please use the following command on hive master branch to run the entire suite locally:
```
./hive --client-file ./configs/cancun.yaml --client <client name> --sim ethereum/engine --sim.limit "engine-cancun/" --docker.nocache <client name>
```
If there are any issues please let me or <@755913785620824175> know and we can help out with triaging of any issue, or also if you need to update the docker image in https://github.com/ethereum/hive/blob/master/configs/cancun.yaml

cc <@543900561460822016> <@758579010027782144> <@508125616940515329> <@827653956955406406> <@583892532644151312>

**m.kalinin** 04:48
Although, there isn't a strict order of the checks enforced by the spec, the spec states "This validation MUST be instantly run in all cases even during active sync process." which makes the client to respond instantly if versionedHashes does not match the expected ones

**yperbasis** 08:07
Can we make a release of execution-spec-tests with the new beacon root contract address?

**yperbasis** 08:11
So https://github.com/ethereum/EIPs/pull/7672 isn't included?

**spencer_tb** 09:10
For both `execution-spec-tests` and the `engine-cancun` hive sim we need to wait for the updated bytecode - so in the meantime it be great to use the current contract in the spec, the hive sim should have a lot more coverage

**yperbasis** 11:04
But <@412614104222531604> is saying we should aim to have https://github.com/ethereum/EIPs/pull/7672 in devnet9.

**barnabasbusa** 11:11
I was suggesting that we wait till that PR gets approved, as we didn't neccessary plan to have devnet 10 anymore.

**barnabasbusa** 11:11
Happy to hear what client teams and testing teams would like to do tho

**spencer_tb** 12:20
From our end can we can have a new release of `execution-spec-tests` by the end of the day (without the additional 4788 changes) - which includes additional tests, and then create another release with #7672 included once its ready
Or we can simply wait until #7672 is approved and then simply do 1 release for the tests - is there any preference?

**spencer_tb** 12:24
Somewhat related - if dn9 is the last devnet would we want wait to include the BLOBBASEFEE opcode EIP as well (https://eips.ethereum.org/EIPS/eip-7516) ? (Or is this not being considered for Dencun)

**marioevz** 13:54
We tried this draft yesterday and the problem was that the bytecode was incorrect (the `HISTORY_BUFFER_LENGTH` is different from the EIP description to what is used in the bytecode), so we rolled back on using it until it gets merged


### 2023-09-14

**lightclient** 12:57
What do we think of this "ForkchoiceUpdatedV2 then ForkchoiceUpdatedV3 Valid Payload Building Requests" hive test? Seems like it requires we accept txs enabled in cancun before cancun is activated. At first I thought we could fix this by allowing txs N seconds / blocks before cancun activates, but the genesis timestamp of the test is 0x1234 so I think it would only be satisfied if we make it so that we accept blob txs if cancun is scheduled for the network at all.

**rjected** 18:08
need a confirmation / sanity check on an EIP-4788 detail: the nonce of the system addr (0xfff...ffe) account should not be incremented right?

**marekm3498** 18:11
yes
It shouldn't be incremented

**rjected** 18:21
awesome thanks!


### 2023-09-15

**daniellehrner** 14:54
If I remember correctly, somebody mentioned on yesterday's ACDE call that there are already Hive tests for EIP-7516. But I cannot find anything. Does anybody know where they are?

**spencer_tb** 15:08
I believe it could be this branch from `execution-spec-tests` - https://github.com/ethereum/execution-spec-tests/pull/294, once its merged we will have a new release soon after, and then these tests will be ran within the `pyspec` simulator on hive

**daniellehrner** 15:09
Thank you

**marioevz** 16:44
Btw! you also need this geth branch to fill them
https://github.com/marioevz/go-ethereum/tree/cancun-t8n-blob-gas-opcode
Then you can use:
```
fill --until=Cancun
```
And the opcode is used throughout the eip4844 tests 👍

**yperbasis** 16:51
<@755913785620824175> could you change "Cancun+1153" to simply "Cancun" in execution-spec-tests


### 2023-09-17

**spencer_tb** 13:39
Ahh nice, I've updated the fixtures in the most recent release - thanks!

**buthe3000** 14:20
Hello guys. I have 30 validators at risk. My withdrawal address is compromised. Can someone help me with that.? 
1. Maybe we can make an upgrade to change the withdrawal address
2. Or to withdraw the validators to the initial address where they originally sent from


### 2023-09-19

**sproul** 09:42
You can search this server for previous discussions, but my feel on this is that it's unlikely to happen because it's technically subtle and there's not enough momentum behind it (it's not worth upending multiple client teams for a handful of validators). If someone wrote a detailed, well-thought-out proposal (an EIP) and championed it, it might happen. AFAIK there's nobody working on that.

Your best bet might be to slash yourself with another validator, which would get you back a small fraction of the reward (1/512th of the effective balance, in your case around 2 ETH), burn a bit (around 1 ETH/validator, or 30 ETH), and give the rest to the attacker. Or if you're feeling spiteful you could just stop validating and let the validators leak to 16 ETH so that the attacker doesn't get too much.

**sproul** 09:45
Or, seeing as you've got ~$2m on the line, you could try to hire someone technical to help you with writing an EIP. But success with that strategy is not guaranteed, as Eth governance is a slow-moving beast.

**buthe3000** 09:57
Pff. Thank you. Best is that ethereum devs will implement an upgrade to change withdrawal address and that's all

**sproul** 10:22
So you have the withdrawal address private key, but so does the attacker?

**sproul** 10:23
Just saw your other messages. The flashbots route might be good, although it could be hard to time the withdrawal.

**buthe3000** 10:36
Yes


### 2023-09-20

**chfast** 10:15
Are there any tests for EIP-6780 in ethereum/tests?

**_shemnon** 14:01
The only ones I'm aware of are extracted from the execution specs - https://github.com/ethereum/tests/tree/661356317ac6df52208d54187e692472a25a01f8/EIPTests/Pyspecs/cancun/eip6780_selfdestruct


### 2023-09-21

**marioevz** 06:37
Hey folks, https://hivecancun.ethdevops.io/ has been updated to reflect the latest expected devnet-9 configuration:
- https://github.com/ethereum/execution-spec-tests/releases/tag/v1.0.4
- Beacon root address: 0xbEAC020008aFF7331c0A389CB2AAb67597567d7a
- EIP-7516: BLOBBASEFEE opcode

Please let me know if there are any issues with this or any qs 😄

**robocopsgonemad** 18:18
we're still mining addresses right, or will that be the one for D9?

**marioevz** 18:29
It's still mining yea, I guess is up to everyone if we want to wait for the new address, or go ahead as is

**robocopsgonemad** 18:29
i would like to go ahead as is, and we can change it for next network

**lightclient** 19:55
Right now FCU is defined for ELs to return status INVALID if the CL makes an FCU request for a hash that was previously marked as INVALID by newPayload. I think we should remove this requirement, at least if INVALID is due to block hash issue.

The reason being, it isn't clear how to store this information in EL. If we store the payload's blockHash field, that can be set arbitrarily and I think this could possibly be exploited. If we store the calculated value, it is a bit better, but it might be possible to send a previous known valid payload and modify the blockHash so it _looks_ invalid. Still weird.

**lightclient** 19:55
tldr; IMO the EL shouldn't try to be too fancy with FCU. If the CL thinks it is the head, then we just need to accept.

**potuz** 20:22
The problem is that there's no way the CL can deal with any reply except invalid in this case. We can however require that the CL never sends an FCU for a hash to which it has explicitly received an invalid status. I think this frees the EL from this obligation and any CL that sends an FCU for a block it has already sent new Payload and got invalid it's already doing something bad anyway

**lightclient** 20:23
isn’t this an implicit requirement already or do you think it needs to be written in the spec?

**potuz** 20:25
I am not fond of API specs so I'll defer that to someone else but I can say that as a CL dev I'm happy to assume the CL will not send such an FCU. I'm certain prysm would never do that unless we have a bug

**lightclient** 20:26
<@425572898787426305> thoughts?

**robocopsgonemad** 20:39
debugging hive tests - best practices?


### 2023-09-22

**m.kalinin** 07:11
Mikhail Kalinin mkalinin 9163 thoughts


### 2023-10-02

**smartprogrammer** 15:29
hey <@393119312350543872> ,
Was just talking to <@892053833121923094> about the latest PyTests released here:
https://github.com/ethereum/execution-spec-tests/releases/tag/v1.0.5
Can we push the same fixtures on: ethereum/tests? We utilize it to run those tests in our pipelines. would be really great to have it 🙏

**dimitry8570** 15:34
Yes, no problem, I check that everything is generated fine and publish it to the test repo

**dimitry8570** 15:35
And with this change (beacon  roots) can start all  test cancun revision.

**smartprogrammer** 16:03
just to confirm, this update should have BlobBaseFee opcode tests. Correct?

**dimitry8570** 16:04
yes
`+Tests for EIP-7516: BLOBBASEFEE opcode`

**dimitry8570** 16:10
9/11 eip.

**dimitry8570** 16:11
Here 

https://github.com/ethereum/tests/pull/1299

**smartprogrammer** 16:15
Thank you 🙏

**smartprogrammer** 16:17
i see these but no valid calls, is that intentional or do valid calls exist in these files also?
[attachment: image.png]

**dimitry8570** 16:23
This is a question to pyspec team

**dimitry8570** 16:24
<@755913785620824175> <@892053833121923094>

**marioevz** 16:24
Yes, all excess_blob_gas tests do a call that use the opcode with different blob gas values on the txs

**smartprogrammer** 16:25
its just from the file names, it seems that those are tests either before the fork, or with overflow or with no gas. so none of the file names indicate a successful usage

**marioevz** 16:27
It's on another suite, it was added to `eip4844_blobs/excess_blob_gas` tests in this PR: https://github.com/ethereum/execution-spec-tests/pull/294/files

**smartprogrammer** 16:29
got it. thanks

**dimitry8570** 16:29
In Shanghai folder?

**marioevz** 16:30
I agree that it's kind of confusing to have this check somewhere else, it might be worth it to add more tests not to increase coverage but to make it clear that we are actually testing it

**marioevz** 16:30
It should be in cancun:

**marioevz** 16:31
- `cancun/eip4844_blobs/excess_blob_gas`
- `cancun/eip7516_blobgasfee/blobgasfee_opcode`

**dimitry8570** 16:31
Also a test case versioning would be nice. A reference which exact case is covered in which test file. Like we tried in readme.md


### 2023-10-04

**thedarkjester.eth** 15:25
somewhat outside the scope of the networking/consensus/execution world. Are there any experimental solidity compilers for testing on the devnet (precompile calling - what is the address for the blob commitment verification?)? are blob hashes available via `tx.blobHash` or similar?

**mariusvanderwijden** 15:59
```
pragma solidity >=0.7.0 <0.9.0;
contract BlobCaller {
    bool _ok;
    bytes out;

    fallback (bytes calldata _input) external returns (bytes memory _output) {
        address precompile = address(0x0A);
        (bool ok, bytes memory output) = precompile.call{gas: 50000}(_input);
        _output = output;
        // Store return values to trigger sstore
        _ok = ok;
        out = output;
    }
}
```
This is the code I'm using in my tx-fuzz tester

**thedarkjester.eth** 16:00
nice - and thank you


### 2023-10-05

**robocopsgonemad** 18:25
`ForkchoiceUpdatedV2 To Request Shanghai Payload, Zero Beacon Root (Cancun)` is described as:

**robocopsgonemad** 18:26
```Description:
Test sending ForkchoiceUpdatedV2 to request a Cancun payload:
- Payload Attributes uses Shanghai timestamp
- Payload Attributes' Beacon Root zero

Verify that client returns INVALID_PARAMS_ERROR.```

**robocopsgonemad** 18:27
but genesis config for this test starts cancun at 4661, and payload attrib timestamp is 0x1235 (4661) ergo a cancun timestamp, no?

**robocopsgonemad** 18:27
is this just wrong in the docs and is meant to say `Cancun timestamp`?

**robocopsgonemad** 18:48
`ForkchoiceUpdatedV2 To Request Cancun Payload, Zero Beacon Root (Cancun)` is sending a non zero beacon root, so this test seems wrong.

**robocopsgonemad** 20:37
`Invalid PayloadAttributes: Missing BeaconRoot (Syncing) (Cancun) ` is also sending a non zero beacon root

**spencer_tb** 23:07
Ahh nice I think there a mismatch, I can update the comments and tweak the tests

**spencer_tb** 23:07
`ForkchoiceUpdatedV2 To Request Shanghai Payload, Zero Beacon Root (Cancun)`: should be a sanity check for the usage of the fcuV2 method at Shanghai (not Cancun), verifying the appropriate response when the payloadAttributes are invalid for the fcuV2 -> calling the fcuV2 method with the beacon root field present within payloadAttributes at Shanghai.

 `ForkchoiceUpdatedV2 To Request Cancun Payload, Zero Beacon Root (Cancun)`:  Its the same as the above but at Cancun. fcuV2 with the beacon root field present in payloadAttributes

**spencer_tb** 23:07
Hence for both we expect an INVALID_PARAMS error

**spencer_tb** 23:07
`Invalid PayloadAttributes: Missing BeaconRoot (Syncing) (Cancun)`: this should be similar to the above, within the test we send a fcuV3 with `parentBeaconBlockRoot":null` and expect the response to be an INVALID_PARAMS error whilst syncing


### 2023-10-06

**danceratopz** 14:41
Hey Ahmad, I just had a look how Nethermind's consumes test fixtures today and didn't manage to execute any fixtures from execution-spec-tests... it looks to me like old paths are being used in the `src/Nethermind/Ethereum.Blockchain.Block.Test/Pyspecs/*.cs` files so that the fixtures (available from within ethereum/tests) aren't found. Happy to be wrong, but I was sure enough to gather the info in an issue: https://github.com/NethermindEth/nethermind/issues/6166

In general, we could get a faster turn-around if Nethermind retrieved the execution-spec-test fixtures directly, instead of via ethereum/tests. We have them available on our Github releases page, but are open to other suggestions! https://github.com/ethereum/execution-spec-tests/releases/

**smartprogrammer** 14:48
<@334704997122179072> what do you think
Cc, <@758579010027782144>


### 2023-10-10

**robocopsgonemad** 21:04
yes, but this test is sending a non zero, non null parentBeaconRoot, with a cancun timestamp, to fcuv2. so this is well formed, just mis-targeting the wrong rpc call.

**robocopsgonemad** 21:04
https://hivecancun.ethdevops.io/suite.html?suiteid=1696952910-5de2eddb94eb86abaa4fc84bef0dbc2d.json&suitename=engine-cancun#test-14

**robocopsgonemad** 21:07
and the test is failing because it is expecting INVALID_PARAMS, but we are returning UNSUPPORTED_FORK_ERROR.

**robocopsgonemad** 21:12
holup

**robocopsgonemad** 21:18
it also seems the explanation above is now contradicted by `ForkchoiceUpdatedV2 To Request Cancun Payload, Nil Beacon Root (Cancun)`

**robocopsgonemad** 21:19
which says if you try to build a cancun payload via fcuv2, and omit the the beaconroot, it should return UNSUPPORTED_FORK_ERROR

**rjected** 22:58
~~this one was sort of weird for us to implement too, because normally unknown fields (w.r.t. the fcuv2 method arguments, which don't have a beaconroot field) are ignored. we had to make deserialization more strict to get this test working properly~~ or wait, sorry we had to do that for a different test

**marioevz** 23:16
This is trying to apply rule 1 to fcuv2: https://github.com/ethereum/execution-apis/blob/main/src/engine/cancun.md#specification-1

That is, if there are extra fields, return invalid params as the first check.

**marioevz** 23:16
Whereas this one passes the "fields strictly matches the expected one" check and then fails the rule 2


### 2023-10-11

**rjected** 01:31
In the `Request Blob Pooled Transactions` test, it looks like the expected length is the length _without_ the rlp header, I thought it would be defined as the length of the network encoding

**rjected** 01:31
If this is supposed to be correct then there definitely needs to be more specification in eth/68

**rjected** 01:33
> sizes (as defined in EIP-2718)
because this doesn't really specify whether it should be `len(type || tx body)` or `len(rlp string header || type || tx body)`

**.fjl** 11:56
it should be the length of the 'consensus encoding' of transactions (i.e. the bytes without rlp header)


### 2023-10-12

**robocopsgonemad** 13:46
when `ForkchoiceUpdatedV2 then ForkchoiceUpdatedV3 Valid Payload Building Requests (Cancun)` makes its first fcuv2 call during cancun, it is sending `"parentBeaconBlockRoot":null` and expecting success, which seems wrong?

**m.kalinin** 13:49
shouldn't it send fcuv3 in the case of Cancun instead?

**robocopsgonemad** 13:57
the tests seem to be accomodating CLs sending the last shanghai fcu to v2 but asking to build a cancun block

**m.kalinin** 14:08
It is expected that an EL sends an error in this case, the spec: https://github.com/ethereum/execution-apis/blob/main/src/engine/cancun.md#update-the-methods-of-previous-forks

**robocopsgonemad** 17:16
i see that all clients are timing out on `In-Order Consecutive Payload Execution (Cancun)` and `Re-Org Back into Canonical Chain (Depth: 10), Execute Side Payload on Re-Org (Cancun)` - should I expect that test to change soon, or work on getting it to pass as is?

**marioevz** 17:17
I'll give it a look to see if it's test related 👍


### 2023-10-13

**robocopsgonemad** 20:26
there are some spec clarifications happening in <#804019759934078987> and I suspect `Invalid PayloadAttributes: Missing BeaconRoot (Syncing) (Cancun)` will need to be updated as a result


### 2023-10-16

**jochembrouwer** 10:48
I am gonna need some help on a specific hive test, namely: `Invalid PayloadAttributes: Missing BeaconRoot (Cancun)` (note: not the `(Syncing)` variant).

What happens in hive is that:

`INFO (Invalid PayloadAttributes: Missing BeaconRoot): Sending EngineForkchoiceUpdated (Syncing=false) with invalid payload attributes: Missing BeaconRoot`

(it sends `forkchoiceUpdateV3` with `parentBlockBeaconRoot=null`)

This results in an error message:

`{"jsonrpc":"2.0","id":24,"error":{"code":-32602,"message":"invalid argument 1 for key 'parentBeaconBlockRoot': argument must be a hex string"}}`

Then, it calls `eth_getBlockByNumber` to get the latest block. We return the previous head block (so have not updated), but this throws and fails the test.

Nethermind seems to pass this test: https://hivecancun.ethdevops.io/viewer.html?suiteid=1697425804-6cd4fd262221c2c5b25514bd190cdeb2.json&suitename=engine-cancun&testid=197&showtestlog=1#L123

It does throw with same error code as we do, but it seems to update the latest block hash to the one provided by the faulty FCU. So, once `eth_getBlockByNumber` is called on latest block, it returns the block with the hash provided by the faulty FCU. (This seems wrong to me). 

CC <@&652918665943056397> <@892053833121923094> <@755913785620824175> 

<@&688101493978562687> seems to behave the same. https://hivecancun.ethdevops.io/viewer.html?suiteid=1697427763-608e891ea04220a12235f686f035a4db.json&suitename=engine-cancun&testid=197&showtestlog=1

If no `parentBeaconBlockRoot` is provided this is is invalid FCU, right? So it should reject this hash?

**m.kalinin** 14:00
This is the problem that we have recently discussed in various channels (<#892088344438255616>  and <#804019759934078987> ). The spec doesn't say it explicitly but it is expected that the forkchoice state if valid is applied disregarding payloadAttributes validity. There is a pending fix to the Engine API spec

**m.kalinin** 14:00
<@508125616940515329> https://github.com/ethereum/execution-apis/pull/476

**jochembrouwer** 14:01
Ah OK sorry I missed that discussion 🙂

**m.kalinin** 15:35
no worries!

**lightclient** 15:38
i also opened this PR to address this based on <@425572898787426305>'s comment on 476: https://github.com/ethereum/execution-apis/pull/479

**m.kalinin** 15:38
Thank you so much! I will review it tomorrow

**thedarkjester.eth** 18:39
remind me, what is the status regarding the block explorer? been getting 404s

**parithosh** 19:28
Last we heard blockscout was working on it


### 2023-10-18

**dimitry8570** 13:10
all tests vectors filled with cancun revision
https://github.com/ethereum/tests/pull/1311

**barnabasbusa** 14:45
Dank
[attachment: Screenshot_2023-10-18_at_16.45.42.png]

**barnabasbusa** 14:45
infinity files changed

**dimitry8570** 16:04
Thats all 10k tests we have

**__flcl** 16:22
<@393119312350543872> hi! As for pysepc tests, what fork does genesis block belong to typically?

**dimitry8570** 16:47
In bc test all test blocks are on fork defined in network field.

If the network field is transition fork. Then at some point (usually block5) the rules are changed to the next fork. And 5th block follows transition rules

**dimitry8570** 17:00
Genesis defined as if you started the client using 'fork' from block 0

**__flcl** 20:32
Thanks! cc <@226589605816696832>


### 2023-10-19

**_bluelite** 04:17
Hi , what's the reason for this? I was just testing an ETH transfer on dencun-devnet-9 and got this error: "message":"address already reserved"

**_bluelite** 04:18
[attachment: image.png]

**mariusvanderwijden** 05:46
This means your address has some blob transactions pending. Geth will only allow one type of transaction per account in the txpool. So if you send a blob transaction, you need to wait until its mined in order to send another transaction

**_bluelite** 07:17
Thank you very much. Based on your prompt, I modified the gas parameter of pending blob tx and then resend it . It has now been successful.

**__flcl** 09:15
https://github.com/NethermindEth/nethermind/tree/master/tools/SendBlobs 
Send blobs tool is now available with improved feature set:
- you can distribute eth between accounts(can be generated) and collect it back
- you can send loads of normal and broken transactions from those multiple accounts

Check `docker run nethermindeth/send-blobs` for general help
or `docker run nethermindeth/send-blobs distribute --help` for command help

**_bluelite** 09:53
Hi,  I plan to send blob tx to a contract account, and save the versioned_hash in the contract, And in the next transaction, I will send the data and commitment again to verify the point evaluation precompile. Where can I find contracts with these features?

**mariusvanderwijden** 09:55
```
pragma solidity >=0.7.0 <0.9.0;

    contract BlobCaller {
        bool _ok;
        bytes out;

        fallback (bytes calldata _input) external returns (bytes memory _output) {
            address precompile = address(0x0A);
            (bool ok, bytes memory output) = precompile.call{gas: 50000}(_input);
            _output = output;
            // Store return values to trigger sstore
            _ok = ok;
            out = output;
        }
    }
```

**mariusvanderwijden** 09:55
This is the contract I created for testing, you should be able to adapt it to your use case

**_bluelite** 10:29
Very useful, Is there a link to the code repository?  How did you save versionedHash to the contract when sending blob tx?  I found this https://github.com/ethstorage/eip4844-blob-hash-getter/blob/main/contracts/BlobHashGetter.sol

**mariusvanderwijden** 10:31
I am only testing the functionality of the precompile, not the workflow that users would need

**_bluelite** 10:41
OK, I need to test the DATAHASH (0x49) opcode first.


### 2023-10-25

**_bluelite** 08:05
HI, There is a question. Only point_evaluation_precompile is deployed now, but our op project needs to upload original data during the challenge (not multi-round interactive). How can this re-uploaded original data be verified to be equal to the blob?

**__flcl** 08:16
Are you asking how to send blobs? https://eips.ethereum.org/EIPS/eip-4844#blob-transaction is used for that.

**_bluelite** 09:12
NO,  Blobs have already been sent in the previous transaction and versioned_ Hash saved the contract.
Now I am sending another transaction again, which contains the same data as the blob in the previous transaction. I need to verify in the contract that the data in the second transaction is equivalent to the blob in the first transaction.

**__flcl** 09:13
You may just compare hashes, should be enough. (Seems like you need to save hash for blob from previous tx in the contract storage)

**_bluelite** 09:15
Calculate the versioned hash in the contract and compare it with the previous one? It seems impossible

**__flcl** 09:16
Oh I see, you want to send blob via calldata in the second call, right?

**_bluelite** 09:17
Yes, and verify that it is equivalent to the previous blob.

**_bluelite** 09:54
This is the process
[attachment: image.png]

**_bluelite** 09:57
Obstacle: How to use solidity verify verify (z, y) in polynomial. If you can verify that (z, y) exists in both blob and polynomial, then you can prove that data and blob are equivalent. Try passing z to polynomial in the contract to calculate y and compare it with y uploaded off-chain?

**jochembrouwer** 13:53
Hi <@892053833121923094> <@755913785620824175> , we have this test: https://hivecancun.ethdevops.io/viewer.html?suiteid=1698232457-b8b2fa526e05d96e3960d3ecdeaf8560.json&suitename=engine-cancun&testid=197&showtestlog=1 which also fails locally. Suspicious lines are (in logs):

```
>> (5ffe76e2) {"jsonrpc":"2.0","id":24,"method":"engine_forkchoiceUpdatedV3",...
<< (5ffe76e2) {"jsonrpc":"2.0","id":24,"error":{"code":-32602,"message":"invalid argument 1 for key 'parentBeaconBlockRoot': argument must be a hex string"}}
>> (5ffe76e2) {"jsonrpc":"2.0","id":15,"method":"eth_getBlockByNumber","params":["latest",false]}
<< (5ffe76e2) {"jsonrpc":"2.0","id":15,"result":{"number":"0x5", ...
DEBUG (Invalid PayloadAttributes: Missing BeaconRoot): Forkchoice is applied even on invalid payload attributes
```

We reject the FCU, and if you check the (Syncing) variant we essentially do the same - but we pass that one. I can see that other clients do not have this behavior but I am also not sure what we are doing wrong here? 🤔

**m.kalinin** 14:38
the test expects you to apply the forkchoice state in spite of invalid payloadAtrributes, there is a discussion thread on this problem: https://github.com/ethereum/execution-apis/pull/479

**jochembrouwer** 15:47
Ah great thanks 🙂

**m.kalinin** 16:20
you're more than welcome to comment on that thread

**jochembrouwer** 16:20
I will once I completely figure out what's going on and if I can add something to the discussion, thanks 🙂 And also thanks for the pointer to this one!


### 2023-10-27

**0x_dl** 10:11
Hello! I am running a private devnet 10 kurtosis network, I found 1) formerly pre-fund accounts have no money except 0x878705ba3f8Bc32FCf7F4CAa1A35E72AF65CF766 has a few, slowly increasing, and 2) there are txs automatically executing. Any idea?

**barnabasbusa** 10:17
devnet 10 and kurtosis will have different mnemonics for prefunded addresses. 

What do you mean you run a private devnet 10 network? Its either a private network or devnet 10 network.

**0x_dl** 10:22
sorry I mean I use devnet-10 of images in a kurtosis

**0x_dl** 10:23
which I used to do with devnet-8 images

**0x_dl** 10:23
current config like ```json
{
  "participants": [
    {
        "el_client_type": "geth",
        "el_client_image": "ethpandaops/geth:lightclient-devnet-10-4d161de",
        "cl_client_type": "lighthouse",
        "cl_client_image": "ethpandaops/lighthouse:devnet-10-b7a3f52",
      "count": 3
    }
  ],
  "network_params": {
      "deneb_fork_epoch": 1
  },
  "launch_additional_services": false,
  "wait_for_finalization": false,
  "wait_for_verifications": false,
  "global_client_log_level": "info",
  "snooper_enabled": true
}
```

**0x_dl** 10:28
And I was able to get funds from accounts here: https://github.com/kurtosis-tech/eth-network-package/blob/9295b3997aef6678f670d5d99c5ca7e6ff64d281/src/prelaunch_data_generator/genesis_constants/genesis_constants.star#L4, but now can't. So I suppose something changed?

**0x_dl** 10:43
And the kurtosis network with the above config seems very busy with txs running  by itself. I wonder if it is still suitable for a rollup  to test as an L1

**barnabasbusa** 10:44
You looking at an archived repository.

**barnabasbusa** 10:44
[attachment: Screenshot_2023-10-27_at_12.44.15.png]

**barnabasbusa** 10:45
Here is the latest main branch, with the proper pubkey/priv key list: https://github.com/kurtosis-tech/ethereum-package/blob/main/src/prelaunch_data_generator/genesis_constants/genesis_constants.star

**barnabasbusa** 10:46
Try to use this instead:
```json
{
  "participants": [
    {
        "el_client_type": "geth",
        "el_client_image": "ethpandaops/geth:lightclient-devnet-10-4d161de",
        "cl_client_type": "lighthouse",
        "cl_client_image": "ethpandaops/lighthouse:devnet-10-b7a3f52",
      "count": 3
    }
  ],
  "network_params": {
      "deneb_fork_epoch": 1
  },
  "additional_services": [],
  "snooper_enabled": true
}
```
or even nicer if you use yaml:
```yaml
participants:
  - el_client_type: geth
    el_client_image: ethpandaops/geth:lightclient-devnet-10-4d161de
    cl_client_type: lighthouse
    cl_client_image: ethpandaops/lighthouse:devnet-10-b7a3f52
    count: 3
network_params:
  deneb_fork_epoch: 1
additional_services: []
snooper_enabled: true
```

**barnabasbusa** 10:47
By default we have a few tools enabled by default like tx fuzzer, thats why you going to see some traffic on the network as soon as you start it up.

**0x_dl** 10:48
Perfect! Thanks!

**jochembrouwer** 20:53
I need help with another hive test 🙂 Test: `engine-cancun/Re-Org Back into Canonical Chain, Depth=5`

In this test, the following (seems) to happen:

(lots of "normal" stuff here)
FCU to Block 5, with PayloadAttributes for Block 6
NewPayload for block 6
FCU to block 6
FCU to block 5
`eth_getBlockNumber` get block 6

We throw here since this (should) not be part of the canonical chain (?). However it seems that the passing clients return the block..? Am I missing something here?

**marioevz** 21:15
I think I remember that the spec says that the FcUs that point back to the canonical chain (5 is ancestor of 6), should be ignored, let me look up the excerpt where it says this

**marioevz** 21:17
I think it's point 2 on the ref spec here: https://github.com/ethereum/execution-apis/blob/main/src/engine/paris.md#specification-1

**marioevz** 21:18
It does say `"MAY"` though, so this check might be too strict

**jochembrouwer** 21:25
Aha!!

**jochembrouwer** 21:26
Yes I think we are being too strict here, but now it is about the interpretation of "may", because we essentially reorg back to block 5 and thus block 6 is too high 🤔

**jochembrouwer** 21:30
Thanks for the pointer 😄

**jochembrouwer** 21:31
But, if we "may" skip an update, what does this actually mean? So we either reorg back to block 5, or we skip it and stay on block 6? 🤔 I'm not super sure what the spec means by this?

**marioevz** 21:40
Yep, that's why I don't really like it when the spec uses these optional parts, because the test becomes meaningless, at the most we can check that the client does not error out in this case

**jochembrouwer** 21:42
Ok right, yes I agree here

**jochembrouwer** 21:46
This confuses me a lot 😅  Because now for me the spec "canonical chain" and especially the canonical head become rather ambiguous

**jochembrouwer** 21:47
Right but just to get back to the point, hive expects us to have block 6, which thus implies we should ignore the rollback to block 5 🤔

**marioevz** 21:54
Basically yes, it forces what the spec specifies to be optional 😅 

Let me really quickly just double check that on the source 👀

**jochembrouwer** 21:57
I just skimmed over the logs at https://hivecancun.ethdevops.io/ for all other clients and it does seem that all other clients (except us) seem to (semi?)-ignore the FCU and report back the block 6 🙂

**marioevz** 21:58
It seems like we are also changing the Safe and finalized blocks in this test :/
```
api.ForkchoiceStateV1{
                    HeadBlockHash:      previousHash,
                    SafeBlockHash:      previousHash,
                    FinalizedBlockHash: previousHash,
                }
```

**marioevz** 21:58
could this be causing trouble for ethjs? I think safeblockhash nor finalizedblockhash should be updated

**jochembrouwer** 21:59
I think I checked this, I think safe and final are both the zero hash

**jochembrouwer** 21:59
Let me re-check the local logs 🙂

**marioevz** 21:59
Ah yes you're right, the safe and finalized are delayed in the config for this test 👍

**jochembrouwer** 22:00
Ah yes sorry should have mentioned, we thus crash early on, right after the "reorg"

**jochembrouwer** 22:01
If it helps for debug the logs with other clients, RPC request "id"=25 is the FCU which updates to block 5 (reorg) and then "id"=15" calls `eth_getBlockByNumber` and tries to retrieve block 6

**jochembrouwer** 22:01
Test runs up till 49 it seems so it seems we crash halfway 😂

**marioevz** 22:04
I think the test is doing something a bit wrong, so the test doesn't already actually expect for the client to update the head, it expects no error, but the head is being checked at the end of the test, but this is a mistake

**jochembrouwer** 22:06
Hmm ok, so why does it ask for block 6? Is this the thing which is mistaken?

**marioevz** 22:10
So the CL Mock executes the flow which involves sending a ForkchoiceUpdated at the end to the latest block (6), but after it does this, we do a callback where we perform this re-org to canonical test, and send the FcU to re-org back (block 5), and we don't check the head here, we simply expect no error, but then we leave the client with this, we basically override the FcU->6 with FcU->5 and never correct this

**jochembrouwer** 22:11
Ah ok, so CL Mock thinks we are at block 6, if I understand it correctly?

**marioevz** 22:12
Yes exactly 😄

**jochembrouwer** 22:12
Ah great 🙂

**jochembrouwer** 22:13
Ok, then the follow-up question and this is more spec-related: I do not understand - at all - why all clients seem to return a block (block 6) if we get a FCU to an ancestor, and then we request a block which was actually built on top of that ancestor (ancestor = 5, built on top = 6). Because this confuses to me how reorgs would actually happen at the EL side, especially regarding respecting `eth_getBlockByNumber` 🤔

**jochembrouwer** 22:14
I think I missed something in the specs, but for now it makes no sense to me that if you FCU to block 5 and then request block 6, this is a valid block (what if you would instead send to request block 0x6 to clients, the `latest` block? Would these return block 5!?)

**marioevz** 22:18
I think the purpose is that the re-org only kicks-in when there FcU points to a sidechain, I think the beacon client will never do something like this (fcu->6 then fcu->5) unless something of a concurrency issue happens, which is what I think the point of this point in the spec is

**marioevz** 22:19
(protecting the EL from listening to a call that is likely result of a race condition on the CL)

**jochembrouwer** 22:20
Ok that's actually a super good point 🙂

**marioevz** 22:22
Yeah fcu->6 then fcu->5 makes no sense in CL world, there is no way to "retract attestations" from a block in order to end up in a previous block in the same chain, only a re-org to a sidechain makes sense when the voting suddendly gains more weight on this other chain

**marioevz** 22:22
but I think someone from the CL devs can correct me if I said anything that made no sense 😅

**sproul** 22:24
Actually it would be helpful to be able to do this from the CL side. I've opened an issue about changing the EL rules here: <https://github.com/ethereum/execution-apis/issues/313>.

The reason it would be useful is that sometimes the CL wants to re-org the head, so it wants the EL to start building on the parent of the head. At the moment we work around this by suppressing the fcU for a block when we think we _might_ want to re-org it. i.e. there's an extra layer of unnecessary guess work for the CL because of this restriction.

More context here: <https://github.com/ethereum/consensus-specs/pull/3034>

**jochembrouwer** 22:26
Yes I agree FCU canonical 6 to canonical 5 makes no sense. But, what if: (and this might not even be possible, I have limited knowledge on CL side 😅 )

What if we are at block 6, and now we reorg to block 5. However, this block 5 is not part of the canonical chain at this point, it actually forked off of block 4: 

(diag)

```
      /----> 5 -----> 6
    /
4 -|
    \
     \----> 5
```

I am not even sure if this is possible, so please let me know if this can't be done 😅  But in my head with my limited knowledge on CL side this could happen if there are limited attestations and then at some point the other (the lower) chain takes over?

**marioevz** 22:28
I see, this makes sense, I think then the main distinction would be that the ForkchoiceUpdated contains or not payload attributes to instruct the EL to build payload, so if it contains payload attributes, the switch is required and the payload building process starts, whereas if it doesn't contain the payload attributes, it may decide to skip the update

**marioevz** 22:33
So assuming there are two 5's, `5` and`5'`, it's totally possible, say the block `4` of the execution chain occurred at slot `N`, then at `N+1` one proposer starts to build `5`, but if the next proposer at slot `N+2` misses block at `N+1`, it will start to build `5'`, which is a side chain, then lastly the proposer at slot `N+3` can pick on top of which `5` block to build the next one

**marioevz** 22:33
but the difference here is that `5` and `5'` are different chains, so a bit different from this specific case

**marioevz** 22:38
<@508125616940515329> Test fix is here: https://github.com/ethereum/hive/pull/934 😄

**jochembrouwer** 22:38
Ok yes, thanks 🙂

**jochembrouwer** 22:39
Ok great I will test on this branch to see if we get past the "problem point" of the test, thanks 😄

**jochembrouwer** 22:43
Heh 😄
[attachment: image.png]

**sproul** 22:44
Yeah using the payload attributes to differentiate is a good idea. Mikhail also suggested using finalization as a barrier. I'll add your suggestion to the issue

**potuz** 23:31
not even on concurrency, the only reason that a CL would get FCU 6 -> FCU 5 is if 
1) NewPayload 6 -> SYNCING
2) FCU 6 -> INVALID, LVH:5
Some CL MAY send FCU: 5 in this case. Edit: Prysm will send here in most cases too

(Removing more contrived example)

This is essentially the only situation we would revert an FCU that I can think so right now

**potuz** 23:32
Either way, all reasons always involve optimistic syncing

**potuz** 23:54
hmm, I kind of disagree with this rationale. I rather change the notion of head so that it's not a tip of the tree instead of building blocks on top of blocks that are not the canonical head. I like the invariant that the proposer always extends its canonical head


### 2023-10-28

**sproul** 01:00
you mean change fork choice so that it doesn't set the weak & late block as head? (unless it has no other option, e.g. a skip in the next slot)

**potuz** 01:01
Yeah, I think this is while ugly, it's safer. On ePBS we're doing this anyway


### 2023-10-30

**m.kalinin** 07:52
That's tricky. The spec doesn't say anything about this ancestor of the head of the canonical chain, it could be more specific by saying that *if an ancestor is `VALID`* (assuming full validation) the update may be skipped.

This would be enough to rely on the invariant that CL never sends an fcU if a beacon block enveloping the head is invalid. Thus CL will either extend the canonical chain or switch a fork by the subsequent fcU calls.

**m.kalinin** 08:03
I agree with that, I wish the spec were stricter in this particular case. The reason behind the MAY is because we didn't want to enforce any specific EL's behaviour as from the protocol's standpoint either way would be correct

**m.kalinin** 08:07
<@892053833121923094> do we have a test scenario reflecting this case?

**_bluelite** 08:26
rpc.dencun seems to have gone down
[attachment: image.png]

**parithosh** 09:13
devnet-9 has been stopped: https://discord.com/channels/595666850260713488/892088344438255616/1167472287050637453

It has the old kzg setup and client branches have moved on so we decided to stop it. devnet-11 will be launched soon and will stick around for a bit if there are no big changes.

**marioevz** 14:31
Not yet, but let me think about it because I think it should be possible but not straight-forward to do so in hive

**m.kalinin** 16:36
I am hesitant to make the forkchoice state update semantics depending on the `payloadAttributes` unless we see a strong reason for that


### 2023-10-31

**m.kalinin** 07:19
i've opened a PR clarifying EL's behavior in this case, https://github.com/ethereum/execution-apis/pull/482

**jochembrouwer** 10:02
I see that EthereumJS is currently failing on hivecancun like 50% of the tests, locally I only fail 29 tests (on our master), so not sure what is going on here? 🤔

**0x_qz** 11:58
Hi, we are using this config to setup a devnet-10 private network, and continuously sent tx to the network (every tx cost nearly 30000000 gas cap). But after some time (maybe about one hour), the whole network is down, and when we restart the nodes, the previous states are all disappeared (e.g., we could not find the contract that we deployed before)

**0x_qz** 11:59
Add we tried three times by creating a fresh new network, but this issue can be reproduced every time. Does everyone know what happened and how to resolve it?

**parithosh** 12:02
what do you mean by whole network down? there might just be a timeout involved and kurtosis nodes aren't meant to be restarted, they're more for local short term testing and not a replacement for running nodes longer term.

next time you run it, could you run `kurtosis enclave dump <enclave name>` so that we can check the data?

**0x_qz** 12:06
The whole network has 3 EL nodes, and they are all stopped (the docker container). When we "docker start"  those node again, those node launched but seems do not recover the state.

**0x_qz** 12:07
We are trying it again and can run the dump cmd when the issue appears

**0x_qz** 12:12
Is there any way to set up a private network for long-term purposes? We are asking it because devnet-10 may be shut down recently and we may not have a long-term testnet to run a long-term test.

**parithosh** 13:08
devnet-11 is up now, feel free to switch to that one - that's probably the easiest way forward for you

**barnabasbusa** 13:12
disable tx fuzz

**0x_qz** 14:59
OK, thanks!

**0x_qz** 14:59
how to disable tx fuzz?

**barnabasbusa** 15:00
in additional services create a list of tools that you want to use.

**barnabasbusa** 15:00
and don’t include tx fuzz

**spencer_tb** 15:02
I've been looking into this on and off over the past few weeks - honestly its became somewhat of a mystery to me, planning to replicate the runner to see if I can get something similar

**jochembrouwer** 15:03
I have some tests failing randomly if I run with multiple processes (due to timeout), but not so much as on the hivecancun 🤔 It swings between 29-35

**mariusvanderwijden** 15:05
Maybe timeouts or networking?


### 2023-11-01

**0x_qz** 01:44
Thanks, the yaml file we used should remove all the additional services by something like this "additional_services": [],"

**0x_qz** 02:30
This is the dump file from the stopped geth node
[attachment: out.log]

**parithosh** 07:46
is this from a running enclave or one of the enclaves with the error you mentioned earlier?


### 2023-11-02

**dimitry8570** 09:45
https://github.com/ethereum/tests/releases/tag/v13

**_bluelite** 10:00
Which version of lightclient/go-ethereum can correctly generate kzg proof for devnet11?

**mariusvanderwijden** 10:01
go-ethereum/master can sync devnet11

**dimitry8570** 10:09
https://github.com/ethereum/retesteth/releases/tag/v0.3.1-cancun

**_bluelite** 10:10
I am using Inphi/blob-utils to send blob transactions

**_bluelite** 10:12
But the trusted_setup.json of devnet11 cannot be parsed

**parithosh** 14:00
hmm, i think inphi's blob-utils might need an update


### 2023-11-03

**0x_qz** 05:31
it's from the enclave with the error

**abcoathup** 21:21
<@199561711278227457> did Goerli shadowfork 0 launch?


### 2023-11-04

**parithosh** 13:52
Yea, It did. But we found some config bugs that needed fixing, so a relaunch is planned for Monday. This time it should be smooth and more representative of a proper shadowfork.


### 2023-11-06

**stefanbratanov** 15:59
Hi <@412614104222531604> <@199561711278227457> just letting you know for Teku from this commit on master https://github.com/Consensys/teku/commit/79401634cd6e805734036cc1a444bd75d2966083 we start breaking current Deneb devnets, we are working on the new specs at the moment, can use any versions before this commit


### 2023-11-07

**marioevz** 16:27
Hello 🙂 can we use this to test https://github.com/ethereum/consensus-specs/pull/3531 changes in hive?

**stefanbratanov** 17:17
Hey, no 🙂 this is just a first of many commits to come until we are done with the specs


### 2023-11-22

**daniellehrner** 08:17
I have one doubt about the reference tests in https://github.com/ethereum/tests

My doubt is about how the tests are structured. When we execute tests for only one hardfork, e.g. Cancun, do the Cancun tests include everything up to Cancun or are those tests that are specific for Cancun?


### 2023-11-26

**jochembrouwer** 19:16
I am not sure if it runs all tests (which previous fork ran), however, the amount of tests per fork rises for each fork, see: https://github.com/ethereumjs/ethereumjs-monorepo/blob/0170906f2880e01951bc56cc2c86fc263da21cc3/packages/vm/test/tester/config.ts#L359


### 2023-11-27

**dimitry8570** 11:47
the tests include everything up to Cancun. all tests vectors on Cancun revision


### 2023-12-07

**mempirate** 14:25
Does anyone know where I can find some SSZ encoded mainnet blocks for test purposes?

**marioevz** 14:26
If you only want to test the format, you could use https://simpleserialize.com/ which supports up to capella

**jgm** 14:43
You can use https://github.com/wealdtech/ethdo to fetch them, e.g. `ethdo block info --ssz`

**mempirate** 14:44
Exactly what I needed, thanks!


### 2023-12-19

**jochembrouwer** 13:57
Hi all, I am getting myself somehwat acquinted to `execution-spec-tests`. I am wondering it seems that this address: `0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b` is the standard sender address, is this correct?

**marioevz** 18:20
Hey 😄 yes indeed, at the moment it is, but we have ideas to have this address be dynamically generated depending on the context the test is running, e.g. in the future we want to be able to bundle multiple tests into a single big-blockchain test, that contains multiple senders and smart contracts that test different things in one go, and then we cannot (probably) use a single source account for every test transaction.
So I would not take it as an immutable source of test transactions forever


### 2023-12-20

**jochembrouwer** 09:44
Ah ok, I was just checking, I don't have a test case currently where I want to have multiple senders 🙂 But good to know.

**jochembrouwer** 09:45
Is there a way to trace the test also? I am writing a bytecode test by hand but the results do not seem to match what we get at EthereumJS, and I wonder if I converted the test the wrong way 🙂

**jochembrouwer** 09:45
(if on each opcode the stack is dumped this is fine 🙂 )

**jochembrouwer** 09:47
Oh wait, I should read output better there is a `--traces` option 😅

**jochembrouwer** 14:38
I opened a PR: https://github.com/ethereum/execution-spec-tests/pull/364 

But I'm gonna need some basic help with how to run the linter for instance (I want to `tox -e tests`)

**danceratopz** 16:22
Hey Jochem, do you use VS Code or familiar with it, at least? We have some bundled Code settings and recommended plugins (.vscode/extensions.json) included in the repo which have some helpful settings. If you rename the settings file as documented (see link below) and restart code, it will then prompt you to install the recommended extensions.

After this setup, upon saving your file in VS Code, it will be auto-formatted in the required ("black") format and your module imports will be sorted as required by `isort` (the current reason why `tox` is failing in your PR).

Additionally, the linter will highlight any other problems.

Typing/typehints (getting `mypy` to run cleanly) can be trickier, I'm happy to help there if there's any issues!

Could you try to setup Code as described here and see if that helps?
https://ethereum.github.io/execution-spec-tests/main/getting_started/setup_vs_code/

**danceratopz** 16:23
The `--evm-dump-dir` flag might also be helpful to gain more insight as to how `t8n` is being called and checking output and traces, for example:
https://ethereum.github.io/execution-spec-tests/main/getting_started/debugging_t8n_tools/#evm-dump-directory

**jochembrouwer** 17:57
Great, this helps a lot, thanks!

**jochembrouwer** 17:57
Ahh just got it to work as well 😄

**jochembrouwer** 18:13
<@547171287831805972> Two more questions:

(1) I want to `mkdocs serve`:

```
mkdocs serve
Error: MkDocs encountered an error parsing the configuration file: while constructing a Python object
cannot find module 'material.extensions.emoji' (No module named 'material.extensions')
  in "/home/jochem/Documents/ejs2/execution-spec-tests/mkdocs.yml", line 84, column 20
```

What package should I install?

(2) `Tests: Included the type and version of evm t8n tool used to locally execute test cases: e.g., ref with commit hash or geth 1.13.1-stable-3f40e65.`
Where should I put this? I am just using `fill -v <testfile>` 🤔

**danceratopz** 18:59
@danceratopz Two more questions:


### 2024-01-09

**s1na** 11:23
Hey guys I'm wondering if there is a test case for this clause. Trying to debug something in geth.

> The field to [of a blob-tx] deviates slightly from the semantics with the exception that it MUST NOT be nil


### 2024-01-10

**spencer_tb** 10:20
We have a test for this here: https://github.com/ethereum/execution-spec-tests/blob/main/tests/cancun/eip4844_blobs/test_blob_txs.py#L767-L787
But it is skipped during the filling process as the `t8n` tool see the `tx.to=None`  as invalid.
We used a workaround for earlier test releases and all clients were passing this case. Although now that you have brought it up we should definitely have it filling in the latest release!

I can generate this for you just now if it helps re.debugging?

**s1na** 11:16
By now I realized that I do in fact need to check for `tx.to == nil` when user passes in blob hashes to `eth_call` via RPC. Because the way geth handles this case is it cannot deserialize a TX that is missing an address (the same thing you're describing for `t8n`). And for eth_call we use a different serialization so the check needed to be added there too.


### 2024-01-11

**0x_qz** 01:29
Hey guys, is there any timeline for shutting down devnet 12? Will it happen immediately after the Goerli upgrade?

**parithosh** 10:14
I think there's no timeline yet, we'd wait for the goerli fork and decide on the ACD after it. Its a small scale testnet, so it won't be too hard to even keep it around till mainnet if there's a need.


### 2024-01-19

**0x_qz** 04:49
hi, is there any RPC available to query the current data gas price for BLOB?

**__flcl** 08:29
At least one for devenet-12 https://hackmd.io/hwscuUSBQaGAfa3dbYt9zA#Prototype

**__flcl** 08:31
Feedback is much appreciated
cc: <@388751025789468672>

**lvxing** 09:19
Goerli doesn’t have it?

**__flcl** 09:39
Resyncing it, should be ready in 2h I guess

**__flcl** 09:42
Let me check with the team

**__flcl** 09:47
OK let us spawn a Goerli node and stop devnet-12 one.
Btw `eth_gasPrices` will not be in final API, stays there just to find potential highly interested proponents.
`eth_blobGasPrice` will be renamed to `eth_blobBaseFee` looks like soon

**__flcl** 15:53
https://hackmd.io/hwscuUSBQaGAfa3dbYt9zA#Prototype now contains both goerli and devnet-12 URLs to query using updated gas API

**koloz193** 15:54
question on replacing transactions, weve been testing out submitting some blobs and have sent quite a few underpriced transactions. we've only been able to replace them with other blob txns vs self transfers. is this expected?

**parithosh** 16:10
afaik there are mempool rules as to what is allowed in the mempool - i.e if a blob tx is in there, you can't have a regular tx in the mempool from that account as well. Unsure if every EL does it this way, but afaik geth enforces this. This ofc doesn't influence whats on the mempool of another node.


### 2024-01-21

**pk910** 12:42
in addition to what pari said:
replacing a blob transaction with another blob transaction is expected to cost much more than replacing a regular transaction.
You'll need to at least double all fee limits (gasfee, blobfee & tipfee)


### 2024-01-25

**tristan_wilson** 01:11
Can you point to the code for that in geth?

**tristan_wilson** 01:14
We'd been hoping to mix blob and non blob txs depending on price

**tristan_wilson** 01:17
https://eips.ethereum.org/EIPS/eip-4844#gas-accounting can be determined from excess blob gas in the block header

**parithosh** 09:17
Here the geth writeup:
https://github.com/ethereum/go-ethereum/pull/26940
```
Cancellation is prohibitive. Evicting an already propagated blob tx is a huge DoS vector. As such, a) replacement (higher-fee) blob txs mustn't invalidate already propagated (future) blob txs (cumulative fee); b) nonce-gapped blob txs are disallowed; c) the presence of blob transactions exclude non-blob transactions.
```


### 2024-01-30

**pdobacz** 08:32
Hi, not sure if this is the right channel, but I need some reviews on a PR https://github.com/ethereum/execution-specs/pull/868, which is updating and tidying pending opcodes documents with regards to EOF proposals. (EDIT: I now see I got the wrong testing channel)


### 2024-02-14

**robocopsgonemad** 22:07
wen mainnet shadowfork, frens?


### 2024-02-15

**parithosh** 08:34
we're waiting on all client releases, the nodes are already syncing 😄

**parithosh** 08:35
so we're ready to go the moment releases are done


### 2024-02-16

**barnabasbusa** 13:11
and all pairs have synced up


### 2024-02-17

**tristan_wilson** 02:27
txpool_content is not implemented for blobpool yet on geth... noticed that pending blob txs weren't showing up on my block explorer https://github.com/ethereum/go-ethereum/blob/master/core/txpool/blobpool/blobpool.go#L1589-L1595

**tristan_wilson** 02:57
<@206016661470314496> tagging you since you were discussing the geth blob mempool  in <#892088344438255616>

**karalabe** 08:31
It’s deliberate fwiw

**karalabe** 08:31
Because pulling in 80K tx shims throguh json would be extreme

**karalabe** 08:31
With blobs included thay would be 10GB raw binary

**karalabe** 08:32
So unsure what’s the best way

**karalabe** 08:32
Happy to add retrievability, but the “dumb” way seems unfeasible

**tristan_wilson** 10:19
Do geth operators tend to expose the txpool namespace publicly? I know the beacon API has the same problem with some of its endpoints can in theory return too much data but just error instead

**tristan_wilson** 10:28
I've been playing around with how the geth mempool currently handles mixes of blob and non blob txs. The layer that aggregates the blob and non blob tx pools currently has logic like this in several places which just takes the txs from the account in the last pool, in case of an account appearing in multiple pools. https://github.com/ethereum/go-ethereum/blob/95741b18448aaacacd0edd8f73a9364bd3df8c92/core/txpool/txpool.go#L356

**tristan_wilson** 10:29
Does it make sense for users like L2s to target this particular behavior or is it likely to change?

**karalabe** 13:34
Accounts can only be present in one pool

**karalabe** 13:34
There’s an “exclusivity” mechanism that rejects the second type of tx if the first is currently queued (blob vs nonblob)


### 2024-02-23

**tristan_wilson** 04:03
I am using blob-utils to spam blobs against my local geth/prysm devnet, and I am finding that geth is making blocks that only include 3 blob txs instead of 6... there are definitely backlogged blob txs in the geth mempool to build a block with 6 since I am spamming from two accounts and both are getting "account limit exceeded: pooled 16 txs"

**__flcl** 19:37
Not a single 6-blobs block at the beginning?


### 2024-02-28

**tristan_wilson** 23:58
I was able to get it to include 6 blobs now, must've been something wrong with my test setup


### 2024-03-04

**_bluelite** 08:28
Hi, How many blobs can Sepolia and Holesky test networks currently support per block?

**_bluelite** 08:28
Where can I find the configuration?

**barnabasbusa** 11:54
https://github.com/ethereum/consensus-specs/blob/dev/configs/mainnet.yaml#L150


### 2024-03-05

**abcoathup** 23:53
<@552133098075193354> will the Dencun interop testing call be uploaded to YouTube? (unless it was super short)


### 2024-04-10

**penguinzcoolz** 22:57
testing pyramid execution

**penguinzcoolz** 22:58
✅ all unit test pass
✅ all e2e pass
-----------
✅ all checks pass


### 2024-04-16

**marioevz** 14:56
EIP-2537 tests for Prague PR: https://github.com/ethereum/execution-spec-tests/pull/499
Compiled fixtures here: ~~https://github.com/ethereum/execution-spec-tests/files/14998309/fixtures_develop.tar.gz~~ https://github.com/ethereum/execution-spec-tests/files/15099569/fixtures_develop.tar.gz

The fixtures do _not_ contain any other EIP for Prague, and therefore could fail on clients that do implement other EIPs in the same branch.


### 2024-04-24

**marioevz** 22:44
EIP-6110 tests PR: https://github.com/ethereum/execution-spec-tests/pull/521
Compiled Fixtures: https://github.com/ethereum/execution-spec-tests/files/15101579/fixtures_develop.tar.gz


### 2024-05-01

**jochembrouwer** 08:48
Am I correct that I should thus run Prague with only 2537?

**jochembrouwer** 08:48
And for the EIP6110 tests above, should I run Prague only with 6110?

**jochembrouwer** 09:11
Nvm, can answer it myself, 6110 tests have requestsRoot and 2537 have not, so they should run in isolation 🙂

**jochembrouwer** 10:32
Small Q: are the state tests the same as the blockchain tests? (Except that they are now state tests?)

**marioevz** 15:48
Hey so the state tests are only one tx and the blockchain tests contain multiple blocks with multiple txs each, I think we are going to primarily use blockchain tests for Prague EIPs because most of them have modifications to the block header or block level operations (except maybe 3074)

**dimitry8570** 15:48
Also state tests don't count block reward

**jochembrouwer** 16:30
The EIP 2537 tests they are taken from the EIP test vectors right?

**jochembrouwer** 16:30
Did any other client try to run the tests?

**jochembrouwer** 16:31
We at EthereumJS are failing these tests

```
tests/prague/eip2537_bls_12_381_precompiles/test_bls12_g1add.py::test_valid[fork_Prague-blockchain_test-bls_g1add_g1_wrong_order+g1-]
tests/prague/eip2537_bls_12_381_precompiles/test_bls12_g1add.py::test_valid[fork_Prague-blockchain_test-not_in_subgroup_1-]
tests/prague/eip2537_bls_12_381_precompiles/test_bls12_g1add.py::test_valid[fork_Prague-blockchain_test-not_in_subgroup_2-]
tests/prague/eip2537_bls_12_381_precompiles/test_bls12_g2add.py::test_valid[fork_Prague-blockchain_test-bls_g2add_g2_wrong_order+g2-]
tests/prague/eip2537_bls_12_381_precompiles/test_bls12_g2add.py::test_valid[fork_Prague-blockchain_test-not_in_subgroup-]
```

**jochembrouwer** 16:32
For some reason these tests have the name "valid", but the names seem to imply there is something wrong. If we disable the checks if the order is valid and if the coordinates are actually on the curve, then those tests pass (but then, other tests will start to fail)

**jochembrouwer** 16:38
Wait a min, I might be on something

**marioevz** 16:39
So `bls_g1add_g1_wrong_order+g1` and `bls_g2add_g2_wrong_order+g2` were taken directly from https://github.com/ethereum/bls12-381-tests/tree/eip-2537, and `not_in_subgroup_*` are new additions in the execution-spec-tests

**jochembrouwer** 16:41
Ok great, thanks 🙂

**jochembrouwer** 16:46
So for my understanding the `not_in_subgroup_*` tests, these are nums not in a subgroup but somehow they can still produce a valid output of the bls precompile? Assuming that "valid" means that the BLS call succeeds and does not throw?

**jochembrouwer** 16:48
And I understand absolutely nothing of this crypto, but somehow you can add g1/g2 numbers which are in the wrong order which can still succeed?

**marioevz** 16:48
Yes, so not in the subgroup but still on the curve, so these inputs are only valid for the addition precompile, but none of the other ones


### 2024-05-02

**jochembrouwer** 07:20
Hey all, did some other evm implementation run the BLS (EIP 2537) tests already and maybe also run into issues?

**marekm3498** 07:26
yes, we have issues with the tests, but we haven't verified it thoroughly so it could be on our side or testing setup. We will keep you posted (cc: <@348512261955911691> )

**jochembrouwer** 07:32
Ok this is interesting to hear! Could you post which tests you are failing on? 🙂

**jochembrouwer** 07:32
We have a slight hunch that there might be an issue on the testing side, but we want to cross-verify with other implementations 🙂

**jochembrouwer** 07:33
These are currently our failing tests 🙂

**jochembrouwer** 07:34
On these tests: https://github.com/ethereum/execution-spec-tests/files/15099569/fixtures_develop.tar.gz

**marekm3498** 12:59
<@508125616940515329> it seems that we pass all the test cases (cc: <@348512261955911691> )

**jochembrouwer** 16:36
Interesting, in that case we need to investigate why we fail some certain tests 🙂 Thanks


### 2024-05-03

**abcoathup** 01:48
Suggest removing application layer tool promotion, especially when posted in multiple channels

This server is for Ethereum protocol R&D
This server is not for: ❌  Promoting one's business

**marekm3498** 11:30
Do we have any tests for 7002? 🙂 would love to check this EIP somehow before devnet

**acolytec3** 15:17
I found some in the PR under this branch in the `execution-spec-tests` https://github.com/ethereum/execution-spec-tests/pull/530 but I can't seem to get them to fill.  Pytest just skips all of them.  <@892053833121923094> are any of these 7685/7002/6110 tests ready to start running our clients against?

**marioevz** 15:27
Hey yes! You need a special geth branch to fill these:
https://github.com/marioevz/go-ethereum/tree/prague-devnet-0

After that, you should be able to fill with `fill --fork=Prague ./tests/prague/`

**acolytec3** 15:27
ah, thanks!  Was wondering what i was doing wrong

**marioevz** 15:28
And also please use these branch: https://github.com/ethereum/execution-spec-tests/tree/prague-devnet-0 

It contains all devnet-0 EIPs minus 3074

**marekm3498** 15:39
awesome! do you guys have fixtures ? 🙂

**marioevz** 15:42
Let me fill, I'll post them here in a bit

**marioevz** 15:51
Fixtures for Devnet-0 (EIPs 6110, 7002, 2537, 2935, 7685) minus EIP-3074
<@758579010027782144> <@403636673914863626> let me know if you find any issues with these 🙏
[attachment: fixtures_develop.tar.gz]

**marioevz** 15:56
Posted the link in the devnet-0 tracker, and will update when new tests or fixes are issued: https://notes.ethereum.org/@ethpandaops/pectra-devnet-0#Execution-Layer-Testing-Fixtures

**acolytec3** 15:56
awesome, thanks!  Will start looking at it

**marekm3498** 17:55
Amazing 🙂 let you know about results, probably on Monday

**jochembrouwer** 20:30
Just ran it, seems we fail almost all tests 😮

**jochembrouwer** 20:30
So for devnet0 tests I should active all the EIPs listed - right?


### 2024-05-04

**jochembrouwer** 18:30
Hi Mario, we pass all tests except 5 BLS tests. So the tests look good from our side. Those 5 BLS tests have been passed by other clients (Nethermind) so we likely have something wrong on our side 🙂

**jochembrouwer** 18:30
(PR to track our progress + any bugs found: https://github.com/ethereumjs/ethereumjs-monorepo/pull/3400 )


### 2024-05-05

**jochembrouwer** 04:42
Update: Just got all fixtures passing 😄

**jochembrouwer** 04:44
😎
[attachment: image.png]

**jochembrouwer** 07:36
Ah wait, we do need to test fixtures which have a different network (e.g. 2935 transition network)

**danceratopz** 07:42
Hey <@508125616940515329>, yes, the EIP-2935 fixtures has one test that spans the fork transition:
- Fixture Path: `fixtures/blockchain_tests/prague/eip2935_historical_block_hashes_from_state/block_hashes/block_hashes_history_at_transition.json`
- Fixture name: `tests/prague/eip2935_historical_block_hashes_from_state/test_block_hashes.py::test_block_hashes_history_at_transition[fork_CancunToPragueAtTime15k-blockchain_test-fork_at_1]`

To execute this you'll need the fork `CancunToPragueAtTime15k`.

**jochembrouwer** 07:44
Yes I was actually just doing that 🙂

**jochembrouwer** 07:44
Thanks 😄

**jochembrouwer** 07:44
Seems like we fail one test, `tests/prague/eip2935_historical_block_hashes_from_state/test_block_hashes.py::test_block_hashes_history_at_transition[fork_CancunToPragueAtTime15k-blockchain_test-fork_at_BLOCKHASH_OLD_WINDOW]`

**danceratopz** 07:45
Ah, sorry, yes there are two tests (that's the second)!

**jochembrouwer** 07:46
Yes I think we don't have the newest version of the eip implemented (blockhash_old_window stuff)

**jochembrouwer** 07:47
Thanks for the pointers 😄

**danceratopz** 07:50
No worries! Here's the latest source of that test:
https://github.com/ethereum/execution-spec-tests/blob/f2e6493b0a3a3dca1004969c31cd4109f8854427/tests/prague/eip2935_historical_block_hashes_from_state/test_block_hashes.py#L23


### 2024-05-06

**jochembrouwer** 07:46
Hey there, we fixed the test 🙂 We had a wrong setup in our test runner which never transitioned to Prague 😅 

I have some feedback for the 2935 transition tests though. I think that:

(1) There should be a test which generates more blocks than `HISTORY_SERVE_WINDOW` until the fork block. This tests that the (currently) 8192 blocks are stored and not more (yes this will be a rather large file because you need to generate 8192+ blocks 😅 )
(2) Test (1) can be expanded by building more blocks on top of the fork block, this ensures that block hashes in the contract are overwritten and not stored into "wrong" storage slots
(3) (This might already be in the non-transitioning tests): Ensure the contract is filled with 8192 blocks and now call BLOCKHASH on the contract for some arbitrary numbers (e.g. `block.header.number - 1`, `block.header.number - 256`, `block.header.number - 8191`, `block.header.number - 8192`, `block.header.number - 8193`) - this ensures BLOCKHASH can now read 8192 past blocks instead of the last 256. (Also test the contract by calling it, instead of using BLOCKHASH opcode - although this is maybe somewhat optional since this tests the contract implementation 🤔 )

**marioevz** 15:44
Thanks! Yes the 2935 are incomplete, but will try to implement these suggestions and some other tests and update fixtures today 😄

**marioevz** 15:45
BTW, is everyone ok on updating this in the tests right away? https://github.com/ethereum/execution-apis/pull/544

**0xbreadguy** 18:12
Who's goosing the blob fee market on Sepolia? 3.4k gwei 💀

**0xbreadguy** 18:12
[attachment: image.png]

**gtrintinalia** 20:24
With Hive, is there/do I need to use any particular branch of the pyspec simulator to run the tests?

**marioevz** 21:07
We haven't updated hive yet, it should be very minor changes so we'll try to finish these in the following days


### 2024-05-07

**marekm3498** 14:32
just to be 100% sure, we go with DepositReceipts for devnet-0? 😉

**marioevz** 14:56
There was this comment on the PR that suggests that we should not change anything for devnet-0: https://github.com/ethereum/execution-apis/pull/544#issuecomment-2097926610

**marioevz** 15:11
From here also: https://discord.com/channels/595666850260713488/892088344438255616/1237337393602887700 it seems like we are not doing the rename for devnet-0

**m.kalinin** 17:06
guys, sorry for being messy around this fix. The majority of CL clients are fine with keeping `deposit_requests` in the Engine API so I plan to wait till tomorrow and close the PR if there is no opposition from the rest of the teams

**marioevz** 17:07
sounds good! tests stay as they are right now 👍


### 2024-05-08

**m.kalinin** 10:40
FYI, https://github.com/ethereum/execution-apis/pull/544 is closed so there are no changes to Engine API and ELs

**marekm3498** 14:26
<@892053833121923094> We passed all those tests 🙂

**marioevz** 23:15
Updated Fixtures for Devnet-0: https://github.com/ethereum/execution-spec-tests/files/15255839/fixtures_develop.tar.gz

Contain long block history (>8192) blockchain test for EIP-2935


### 2024-05-09

**jochembrouwer** 11:14
I can report that we pass these fixtures for the Prague and CancunToPragueAtTime15k networks 🙂

**jochembrouwer** 18:25
I got some issues running hive 😦

**jochembrouwer** 18:25
```
Step 6/12 : RUN go mod download
 ---> Running in 29346da49ffa
go: errors parsing go.mod:
/source/go.mod:5: unknown directive: toolchain
EROR[05-09|20:24:37] image build failed                       image=hive/hiveproxy err="The command '/bin/sh -c go mod download' returned a non-zero code: 1"
The command '/bin/sh -c go mod download' returned a non-zero code: 1
```

**jochembrouwer** 18:25
Any pointers? 🙂

**jochembrouwer** 18:32
Nvm had to prune docker stuff completely

**marioevz** 22:07
Ok cool 👍 Do you know if the issues mentioned in the interop channel were EL or CL related?


### 2024-05-10

**jochembrouwer** 00:46
Will investigate later 🙂

**jochembrouwer** 11:43
We still are working on getting our client to run with hive. It is on our side, so EL (but it mainly seems to have to do with setting up the right configuration for the client such that it actually starts)

**prestonvanloon** 12:50
merkle_proof spectests are missing for electra, is this known?

**prestonvanloon** 12:51
<@415109946682769408> ^

**hsiaowei** 15:10
No it was not! Thanks for reporting it 🙏

**prestonvanloon** 17:00
<@415109946682769408>  I saw `tests/mainnet/electra/operations/consolidation` deleted in v1.5.0-alpha.2, will these eventually be replaced ?


### 2024-05-11

**hsiaowei** 00:57
No plan yet. The deleted tests' had issues and were infeasible with mainnet preset. We have them covered with minimal preset.


### 2024-05-16

**marioevz** 06:33
Updated fixtures today for Devnet-0: https://github.com/ethereum/execution-spec-tests/files/15330588/fixtures_develop.tar.gz

Link also updated in the devnet-0 tracker: https://notes.ethereum.org/@ethpandaops/pectra-devnet-0

**jochembrouwer** 13:16
Hey cool! I see there are AUTH* tests now too? 😄

**jochembrouwer** 13:40
Heya, I have a question about this test:

`tests/prague/eip3074_auth_authcall/test_auth.py::test_extcodesize[fork_Prague-blockchain_test]`

We fail this test. It looks like we do everything right except we set the slot of storage key 1 to 0, instead of `1` as should be in the test. This is the result of `ISZERO` after `AUTH` (so the test expects that `AUTH` somehow does not setup the stack for the right `AUTH`). However, as far as I can see it all looks correct to me 🤔 Any pointers?

**jochembrouwer** 13:45
Is it from this PR / test? https://github.com/ethereum/execution-spec-tests/blob/e3d8541625ec0c6a8d3a4a167d089761a91e8715/tests/prague/eip3074_auth_authcall/test_auth.py#L382

The poststate there looks the same as what we report? Is the blockchain test filler which filled this test perhaps wrong?

**jochembrouwer** 13:51
Nvm

**jochembrouwer** 13:51
Got it

**jochembrouwer** 13:51
We don't have the extcodesize check

**marioevz** 14:14
Yet another update to the fixtures!

https://github.com/ethereum/execution-spec-tests/files/15336541/fixtures_develop.tar.gz

BLOCKHASH gas is rolled back to 20!

**marioevz** 14:15
<@508125616940515329> <@259648573401071617> <@758579010027782144> pls tag other teams 🙏

**marekm3498** 14:18
<@486477492434239488> <@429719902363058177> <@403707149043105803> <@583892532644151312> 🙂

**jochembrouwer** 14:21
These fixtures are much smaller than the previous one is this correct? 111.8 MB -> 78.3?

**marioevz** 14:22
I filled it rather quickly and this one does _not_ contain the 8k block test, because it takes 30 minutes

**marioevz** 14:22
(to fill)

**jochembrouwer** 14:22
Ah thats fine 🙂

**jochembrouwer** 14:23
Ok, we pass them all

**jochembrouwer** 14:23
I'm not sure what this "BLOCKHASH gas is rolled back to 20" means though, if there is a gas schedule change then we should definitely fail some tests 🤔

**_shemnon** 14:24
There is no gas schedule change from cancun, that's what it means

**_shemnon** 14:24
Besu passes these, the 8k one is where the gremlins hide.

**jochembrouwer** 14:24
Ah ok 🙂

**mariusvanderwijden** 14:52
<@892053833121923094> Do you have tests for touching the blockhash contract after the blockhash opcode was called?

**marioevz** 14:53
That's how they currently work right now, the tx on the last block does BLOCKHASH then CALL to the contract and compares, might be worth it to add the other way around?

**mariusvanderwijden** 14:54
yes

**jochembrouwer** 15:59
Wait, just saw this PR on EIP 2935: https://github.com/ethereum/EIPs/pull/8564

From current EIP (so not above PR):

> Since now BLOCKHASH is served from state, the clients now additionally charge the corresponding warm or cold SLOAD costs. For verkle based networks this would imply doing and bundling corresponding accesses (and gas charges) of SLOAD.

We have never done this at all 😮 How come we passed the tests before?

**jochembrouwer** 16:05
Also side-question are the state tests the same as blockchain tests except that they are now in the state test format? 🙂

**marioevz** 16:20
8K Blocks tests
[attachment: 8k_block_test.tar.gz]

**marioevz** 16:21
I think this was implemented by geth just this week <@259648573401071617>

**jochembrouwer** 19:16
We pass this one as well 🙂


### 2024-05-17

**marioevz** 07:13
Refilled and added more BLS tests suggested by Marius:

https://github.com/ethereum/execution-spec-tests/files/15344998/fixtures_develop.tar.gz

**marioevz** 07:14
<@508125616940515329>  <@259648573401071617> <@758579010027782144> <@429719902363058177> <@403707149043105803> <@583892532644151312>

**_shemnon** 07:36
Besu's fine with these tests

**acolytec3** 14:55
Same with Ethjs

**abcoathup** 22:43
<@199561711278227457> did pectra-devnet-0 launch?
https://notes.ethereum.org/@ethpandaops/pectra-devnet-0


### 2024-05-18

**abcoathup** 00:17
https://dora.pectra-devnet-0.ethpandaops.io/

**parithosh** 14:34
Hey! Yes it did, I'll make an announcement today or early tomorrow 😄


### 2024-05-21

**acolytec3** 13:36
<@808969530608451584> Copying these from TG for followup here:

Below copied from my original TG messages -

How do I interpret these assertoor logs?
```
[assertoor] time="2024-05-17T17:33:52Z" level=info msg="received cl block 124 [0x6a4e8abeb4022ae4dcec0b22c5037fd07cbfcdacc6b1c8f337c77d81b111fa1a] streamed" client=2-ethereumjs-lighthouse module=consensus
[assertoor] time="2024-05-17T17:33:52Z" level=info msg="received el block 124 [0xf233b1e56559c84357e26d03f2401173742faa7bba066dc60faf4db266ca7103] notified" client=2-ethereumjs-lighthouse module=execution
[assertoor] time="2024-05-17T17:33:53Z" level=info msg="transaction 0xb032dcde7fa2eecd4114b86eb7cec91d3e20c554d20b239262aedb1c8ef8dc74 confirmed (nonce: 4, status: 0)" RunID=12 TestID=blockhash-test module=test task=generate_transaction taskidx=2
[assertoor] time="2024-05-17T17:33:53Z" level=error msg="task execution returned error: transaction rejected, but expected success" RunID=12 TestID=blockhash-test module=test task=generate_transaction taskidx=2
[assertoor] time="2024-05-17T17:33:53Z" level=warning msg="task failed with failure result: transaction rejected, but expected success" RunID=12 TestID=blockhash-test module=test task=generate_transaction taskidx=2
```
I'm trying to run the 2935 blockhash test for Pectra with the ethereumjs client and it's failing on the second step saying the deployment transaction was rejected. Above are the related logs from the assertoor container in my local kurtosis devnet

I inspected the EthereumJS output and it looks like the deployment transaction is succeeding and the contract is deployed

**acolytec3** 13:36
I have similar issues with the assertoor EL triggered exit test

```
17-05-2024 17:43:41  INFO  0 Fields  starting task
17-05-2024 17:43:41  INFO  0 Fields  wallet: 0x65D08a056c17Ae13370565B04cF77D2AfA1cB9FA [nonce: 5] 999997498.501481278 ETH
17-05-2024 17:43:41  INFO  1 Fields  sending tx: 0x24f74352d511974ad7150f043fcedbe75438b7baf37f27821f1f607716af9c8a
17-05-2024 17:43:47  INFO  0 Fields  transaction 0x24f74352d511974ad7150f043fcedbe75438b7baf37f27821f1f607716af9c8a confirmed (nonce: 5, status: 0)
17-05-2024 17:43:47  ERROR  0 Fields  task execution returned error: transaction rejected, but expected success
17-05-2024 17:43:47  WARN  0 Fields  task failed with failure result: transaction rejected, but expected success
```
I found this transaction in the EthereumJS logs and confirmed it was mined, validated the exit request was included as a request in the block and sent to CL and then see the pending exit request in Dora yet Assertoor thinks the transaction was rejected

**pk910** 13:59
Heya <@403636673914863626>, Sorry, I didn't have time to debug it yet. 
I'll take a look at it now. Can you send me your kurtosis config?

**acolytec3** 14:00
sure, no worries, lemme find it

**acolytec3** 14:01
```
participants:
  - el_type: ethereumjs
    el_image: ethereumjs:local
    el_log_level: debug
    el_extra_params: [
      "--logLevel=debug",
      "--rpcDebug=true"
    ]
    el_extra_env_vars: {
      "DEBUG":"ethjs,vm:*,evm:*"
    }
    cl_type: grandine
    cl_image: ethpandaops/grandine:feature-electra

  - el_type: ethereumjs
    el_image: ethereumjs:local
    el_log_level: debug
    el_extra_params: [
      "--logLevel=debug",
      "--rpcDebug=true"
    ]
    el_extra_env_vars: {
      "DEBUG":"ethjs,vm:*,evm:*"
    }
    cl_type: lighthouse
    cl_image: ethpandaops/lighthouse:ef-tests-electra

network_params:
  electra_fork_epoch: 1
  electra_fork_version: "0x50000038"
  global_log_level: debug
  seconds_per_slot: 6
  shard_committee_period: 4

additional_services:
  - dora
  - assertoor
```

**acolytec3** 14:01
Here's the basic one.  lemme track down which assertoor tests I was using

**acolytec3** 14:02
You don't necessarily need those extra env vars/params.  I was just trying to get maximal debug info from our client

**pk910** 14:02
`ethereumjs:local` seems to be a local image?  Is there some public image I can refer to?

**acolytec3** 14:02
oh, yes, that should be the same as the pandops one

**acolytec3** 14:02
I think anyway.  I had just built our master branch locally

**acolytec3** 14:02
<@792822129019584562> isn't the pandops one updated directly from our master ?

**pk910** 14:03
alright,  I'll use latest master 🙂  I think it's RPC related, so probably not too critical if not exactly the same image

**g11tech** 14:03
yes master tag from pandaops is auto build

**acolytec3** 14:03
ok, that should work then.  I didn't do any local hacks or anything

**acolytec3** 14:03
it was the 2935 test and the the last part of the 7002 tests (the el triggered exit)

**pk910** 14:05
ah, yea,  can you send the list of tests too?

**acolytec3** 14:06
```
assertoor_params:
  run_stability_check: false
  run_block_proposal_check: false
  tests:
    - { file: "https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/wait-for-slot.yaml", id: "wait1", config: { slot: 34 }}
    - { file: "https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/bls-changes.yaml", config: { validatorCount: 300 }}
    
    # EIP-6110
    - { file: "https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/wait-for-slot.yaml", id: "wait2", config: { slot: 38 }}
    - https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/massive-deposit.yaml

    # EIP-2935
    - { file: "https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/wait-for-slot.yaml", id: "wait3", config: { slot: 42 }}
    - https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/blockhash-test.yaml
    
    # EIP-7002
    - { file: "https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/wait-for-slot.yaml", id: "wait4", config: { slot: 46 }}
    - { file: "https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/voluntary-exits.yaml", config: { validatorCount: 10 }}
    - { file: "https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/wait-for-slot.yaml", id: "wait5", config: { slot: 50 }}
    - { file: "https://raw.githubusercontent.com/ethpandaops/assertoor-test/master/assertoor-tests/pectra-dev/el-triggered-exit.yaml", config: { validatorIndex: 20 }}
```

**pk910** 14:29
<@403636673914863626> 
there's no `status` field in the `eth_getTransactionReceipt` response from ethereumjs 😄
how to determinate if a transaction reverted or not?

**acolytec3** 14:34
Lemme look in a bit. Wouldn't surprise me if we just aren't 100% compliant with the spec

**acolytec3** 14:34
Wouldn't be the first time

**acolytec3** 19:31
This is interesting.  I'll have to look at it locally because it's "in our code"

**acolytec3** 19:42
have found the bug and now testing a fix locally.  Thanks for identifying this!

**pk910** 20:06
cool 🙂 let's see if assertoor likes it too 😄
do you have a branch name? can build an image via our image builder too 🙂

**acolytec3** 22:00
We just merged the fix so you can run off latest master

**acolytec3** 22:00
I verified that both tests now pass locally

**jameshe5018** 23:15
<@415109946682769408> you may know already but process_registry_updates(state) and these
```
//        process_pending_balance_deposits(state)  # New in EIP7251
//        process_pending_consolidations(state)  # New in EIP7251
//        process_effective_balance_updates(state)
```
functions don't seem to be covered in spectests under `sanity/slots/pyspec_tests` I think right now


### 2024-05-28

**hsiaowei** 15:30
Hi <@884836500037066862> !

Why sanity slots tests? I've added test vectors of these helpers in `epoch_processing` tests.

**jameshe5018** 19:11
ok it might be my mistake then I thought it fell under that section


### 2024-06-17

**master_sol_1** 06:53
How are you?


### 2024-06-25

**sauliusgrigaitis** 07:52
Hey <@412614104222531604> <@199561711278227457>, do we have a Kurtosis config for clients that already interops in Pectra devnet-1 ?

**parithosh** 08:05
Doesn't seem like there's a ready EL, last status I got was `wip`. Hence the lack of config 😅

**sauliusgrigaitis** 08:10
I see, maybe it makes sense to ping EL folks and maybe at least one is ready

**parithosh** 08:12
just pinged 🙂


### 2024-07-04

**sibkatya** 15:25
PeerDAS testing issues


### 2024-07-17

**jameshe5018** 13:23
does anyone have a launch.json file that they can share for debugging spec tests?


### 2024-07-18

**prestonvanloon** 14:27
Are there tests for el triggered withdrawal requests in assertoor? I didnt see any in pectra-dev folder

**pk910** 14:55
It's the same operation as el triggered exits. We trigger such an exit,  modifiying it to a partial withdrawal should be easy 🙂

**pk910** 14:56
to trigger a successful partial withdrawal we'll need a more complex setup first.  Like a validator with > 32 ETH and 0x02 creds set.


### 2024-07-31

**parithosh** 15:19
- When I combine 2 validators with maxEB, what validator index does the new validator have?
- Can i consolidate validators that are just deposited, i.e, `pending_initialized` or `pending_queued` or any of the other states that are not `active_ongoing`. Same question for all the other states too. Is it somehow defined what states the validator must be in to be eligible for consolidation?
- Can i consolidate a consolidated validator? i.e, add a 32 eth validator to a consolidated validator with 2015eth?
- Can the custom celing be changed once set?
- e.g: validator with 2048 ETH and churn limit of 8. Implies per epoch 8x32(256eth) can exit, so does this mean for 8 epochs no one else can exit? Or does the validator stall till the churn limit hits 64 and 1 epoch can accomodate its exit?

(Thank you for the rationale section of the EIP, having all the changes in one place really helps think about edge cases that need testing)


### 2024-08-01

**lucassaldanhaconsensys** 01:36
Hey Pari! I hope this helps. And if anyone spots an error please speak up!!!

When I combine 2 validators with maxEB, what validator index does the new validator have?

> When validators are consolidated, the whole active balance of the source validator is decreased, and it is "tranfered" to the target validator (increased by the same amount). Therefore, target validator is the one that will remain active and with the whole balance. Source validator exit is initated as part of the creation of the consolidation_request.

Can i consolidate validators that are just deposited, i.e, pending_initialized or pending_queued or any of the other states that are not active_ongoing. Same question for all the other states too. Is it somehow defined what states the validator must be in to be eligible for consolidation?

> When creating a consolidation request, the protocol checks that both validators are active (we check is_active_validator) and that they have not initiated an exit already. So they need to be active_ongoing.

Can i consolidate a consolidated validator? i.e, add a 32 eth validator to a consolidated validator with 2015eth?

> Yes. Let's say you have validators A, B and C. You can consolidate (A,B) -> B; and then (B, C) -> C.

Can the custom celing be changed once set?

> Not sure if you are asking about the max effective balance of 2048 in Electra? If this is the question, the answer is that we won't allow this to change for now. At least last time I checked we didn't 🙂

e.g: validator with 2048 ETH and churn limit of 8. Implies per epoch 8x32(256eth) can exit, so does this mean for 8 epochs no one else can exit? Or does the validator stall till the churn limit hits 64 and 1 epoch can accomodate its exit?

> I believe we maintain the same intent as before. We do not want drastic changes in the amount of staked eth. So if a large validator exits, other exits will be "delayed".

**parithosh** 06:41
Thanks for the answers! 😄

few follow ups:
- `Can the custom celing be changed once set?`, I meant this: `Permitting validators to set custom ceilings for their validator to indicate where the partial withdrawal sweep activates.`, so my maxEB might be 2000ETH and my custom celing might be 2001ETH right? So partial withdrawals will sweep anything above 2001ETH
- `So if a large validator exits, other exits will be "delayed".`, so this would imply a large validator goes first and then no one else can exit until a churn of a equal amount of validator eth has passed right? i.e this example case? `validator with 2048 ETH and churn limit of 8. Implies per epoch 8x32(256eth) can exit, so does this mean for 8 epochs no one else can exit`


### 2024-08-05

**.paulharris** 00:58
- custom ceilings isn't currently in spec
 - entry / exit is based on balance change now

I guess concretely, 256 eth is `MAX_PER_EPOCH_ACTIVATION_EXIT_CHURN_LIMIT`, and `MIN_PER_EPOCH_CHURN_LIMIT_ELECTRA` is 128 eth, so it really depends on network conditions, but for arguments sake lets say effectively like the 8 per epoch limit thats there now is the intent. 
This does mean that a 2048 eth validator is going to be the  only exit 8 epochs basically, so it'd be this 1 validator exiting, then a gap, then the next one. the `earliest_exit_epoch` on the state would be updated...
This is all new - we should really poke at it - test a large validator exiting but also test like 1000 32 eth validators exiting and see how it comes out, make sure theres no crazy gaps...
Large partial withdrawals should also have an impact, so one test might be a 2048 eth validator withdrawing 2016 eth and seeing that the exits don't continue without being affected.... or doing a large deposit and seeing that onboarding slows down, but thats probably less easy... because earliest_exit_epoch is on state, we should be able to see large deposits changing that value without actually having validators exit really...

**parithosh** 08:50
Is it planned to add it to the spec soon in that case? <@750824368438771842> <@425572898787426305> 

And thanks! Ill make a note of the test cases, please toss whatever you can think of our way and we'll sort it out on the testing side: https://notes.ethereum.org/@ethpandaops/pectra-testing-overview-doc#EIP-7251-Increase-the-MAX_EFFECTIVE_BALANCE

**m.kalinin** 08:56
There was no plan to include custom ceilings into Electra as nobody made a strong case for them

**parithosh** 08:57
ah great, could one of the EIP authors then remove it from the EIP?

**m.kalinin** 08:58
oh, i did not realize it was there, cc <@750824368438771842>

**m.kalinin** 10:08
<@654267572107083777> I am trying to build ncli to read Electra state from devnet2, what would be the right branch to build from?

**tersec** 10:09
`unstable`

**tersec** 10:09
also you probably have to adjust the `RuntimeConfig` it uses

**tersec** 10:10
so it know at what epochs to expect electra etc

**parithosh** 10:16
Could you tell us what to change in our instructions here?
https://tracoor.pectra-devnet-2.ethpandaops.io/ncli_state_transition?beaconBlockSelectorId=eb1d6cbb-4aa6-4de5-b2d1-5730003b3cbe&beaconStateSelectorId=998bbadf-2767-4393-a0f5-aab665a598d3

**tersec** 10:35
in theory, add a `--network=` parameter pointing to e.g., the devnet2 network definition

**parithosh** 10:37
and that has to be a local file and can't point to a remote one right?

**tersec** 10:38
right

**tersec** 10:38
git clone it first

**tersec** 10:38
or similar

**tersec** 10:39
also because of the quirk of how bash `~` expansion plus `foo=bar` params work can't use `~`. relative paths work fine but if one wants home dir paths, have to use `$HOME` or `${HOME}`

**tersec** 10:45
also it needs something like
`ncli transition --preState=preStateFilename.ssz --blck=blckfilename.ssz --postState=resultingstate.ssz`

**tersec** 10:45
rather than positional params only

**tersec** 10:45
(plus the `--network` part)

**m.kalinin** 10:58
(plus the `--network` part)

**barnabasbusa** 12:05
min/max churn limit


### 2024-08-14

**for3ternity** 10:39
probably not the right place to post this so please help me, but i was considering for those that seems to have lost their withdrawal credentials, if there could be a small fork before spectra where people who have both their validator credentials and withdrawal credentials could change the withdrawal address / credentials? (before allow withdrawal credentials to exit and front  run their money)
my esitimake from googling is that several decades (10s) of millions of USD are going to be lost due to compromised withdrawal credentials. perhaps in the hundreds.
i know this is just a pecent in the big picture of total ETH market cap, but still i just wondered about the idea

**tersec** 11:08
so first, yes, this is not the right place. but you seem a bit late to this? capella happened a long time ago

**tersec** 11:08
and actually at the time there was an effort to do this

**for3ternity** 12:11
Oh ok nice to hear that the idea is not totally offshoot

**for3ternity** 20:45
So you think it's too late?
I just saw a relevance to the 0x02 talk these days
And the upcoming 0x01 being able to exit
But yeah I know everything extra is a risk. I mean what i suggest above


### 2024-08-15

**tersec** 04:42
Yes, https://github.com/ethereum/consensus-specs/blob/v1.5.0-alpha.4/specs/capella/beacon-chain.md already allows for withdrawals. 0x01 (`ETH1_ADDRESS_WITHDRAWAL_PREFIX`) already happened. It is not "upcoming". Withdrawals have been happening for more than a year now, since April of 2023.

**for3ternity** 08:59
yeah but soon we will allow the 0x01 to exit validators.
people with compromised 0x01 will loose their eth.
my estimate is 10s or hundres of million worth in USD will be lost to hackers, and let’s be sure about one thing, they don’t deserve it
so i was considering that for a window of weeks or months a prior fork could be made that allows only people with both validator credentials and withdrawal credentials to change the withdrawal address.
i know this is not likely to happen nor easy, nor perhaps even possible,
i just wanted to air the idea, thank you


### 2024-08-28

**ralexstokes** 19:55
<@755590043632140352> didn't quite follow your concrete flag from last ACD around the testing of this PR to refactor the layout of the execution requests data structure: https://github.com/ethereum/consensus-specs/pull/3875

the PR makes the minimal requirements to get the tests passing under those changes, and while we will need to expand coverage before we ship the fork, it doesn't seem like anything on the testing front is blocking this PR? am i missing something?

**potuz** 20:00
I haven't reviewed that PR yet, is it passing all existing tests without skipping? That'd be awesome! My intuition would be that lots of tests would start failing but perhaps we don't have enough specific Electra tests yet which is good for this

**ralexstokes** 20:01
it is, but more just because there isn't much existing test coverage of the new features

**ralexstokes** 20:01
which is a "known issue" to resolve before mainnet

**ralexstokes** 20:02
just trying to understand if i needed to go write/fix a bunch of tests before merging, but it seems ok for now

**ralexstokes** 20:02
we do need to write more test coverage for sure

**potuz** 20:02
Perfect then it's good that we're tackling this sooner than later. That's all we would need on the testing side... It will conflict with my ePBS PR unfortunately 😢

**ralexstokes** 20:03
there are a few other points of feedback on that PR but hopefully they can be resolved before next ACDC and we can look to merge


### 2024-08-29

**lucassaldanhaconsensys** 20:40
> is it passing all existing tests without skipping? That'd be awesome! My intuition would be that lots of tests would start failing
They were... I had to fix a few 🙂

**lucassaldanhaconsensys** 20:44
I will look into it today to see why lint is failing. But all tests are good ✅

**lucassaldanhaconsensys** 20:46
I think the only "pending" point atm is <@592004585506340885> suggestion to rename the container `ExecutionLayerRequests` to `ExecutionRequests`. I'm ok with the change but left it open for more feedback.

**jtraglia** 20:49
Yes, more feedback on that name change would be appreciated.


### 2024-08-30

**m.kalinin** 03:37
either is fine with me, slightly in favour of `ExecutionRequest` as it's a succinct name

**ralexstokes** 21:20
have we done any testing on devnets with high deposit count under EIP-6110?

there's this PR: https://github.com/ethereum/consensus-specs/pull/3818

to address some of the concerns, but it seems to bring more complexity to what is already quite a complex fork

an easy win here could be moving some rate-limiting logic to the EL, like EIP-7002

**ralexstokes** 21:21
(wondering about testing, as some of the concerns come down to performance numbers under high deposit counts)

**parithosh** 21:22
Could you define high ? We did do deposit tests, but unsure what the threshold is

**ralexstokes** 21:25
say 1000


### 2024-08-31

**parithosh** 09:47
Nope, we only did like ~20 deposits of varying sizes. But happy to do so on the next devnet, the current one isn not-finalizing so i doubt its useful to add more load

**tersec** 09:51
as in, that PR for 6110 increases complexity, or 6110 does? I have no strong view on the latter for this purpose, but ensuring it doesn't have to deal with forked validator indices definitely decreases complexity compared with 6110 as initially specified

**tersec** 22:27
Another perhaps hidden (? not that hidden, but not explicitly spelled out in the spec changes) reduction in complexity is that currently CLs need to track the EL chain in a way they simply would not anymore. Whole subsystem gone. So some changes in mechanism but towards what seems to me to be a clearly overall less complex and error-prone system.

**tersec** 22:31
Right now, the complexity of this is real, but not surfaced explicitly well in the CL specs, but rather represented implicitly as one of the many implementation-specific abstractions which doesn't get meaningfully executable Python code. 6110 replaces this with a larger explicit, but smaller implicit, surface.


### 2024-09-01

**lucassaldanhaconsensys** 23:35
I have renamed it to `ExecutionPayload`

**lucassaldanhaconsensys** 23:48
Only thing I am missing now is to consolidate these changes with eip7732 changes. cc <@755590043632140352>


### 2024-09-02

**potuz** 00:51
Oh if you want to do that would we awesome 🙂 but I was planning to rebase my open PR anyway as soon as yours merges. It may be painful to fix all ePBS tests, not sure

**lucassaldanhaconsensys** 01:03
<@755590043632140352> I mean... it is not that I want to do it... but because of the change in NewPayload the linter is yelling at me :/

**lucassaldanhaconsensys** 01:04
will see if I can just get around it 🙂

**potuz** 01:08
Ah right, let's talk tomorrow if you need help with that I can help.

**lucassaldanhaconsensys** 02:07
<@755590043632140352> sorry for the little hack, but it should be fine since you are gonna rebase it later anyway, right? 🙂 

https://github.com/ethereum/consensus-specs/pull/3875#discussion_r1740256744

**potuz** 12:06
<@539495253418180618> <@415109946682769408> what would you rather do with this. I can fix this properly by adapting 7732 to this, or I can open a separate PR after this hack merges. Either way it may be better to eventually merge https://github.com/ethereum/consensus-specs/pull/3854 since that would actually keep track of the things that break with these types of changes and it's not so invasive, it's just a bunch of if-else and process the payloads in a different way

**potuz** 12:07
if you want me to fix <@720075860807254059>'s PR directly in that PR I can do that too if Lucas allows me to commit (or I can send the diff)

**lucassaldanhaconsensys** 19:57
Either way works for me. I went with the easy way out because you said you were planning on rebasing the changes. I have added you as a colaborator in my fork so you should be able to add commits to it. If it does not work send me a diff and I'll apply it.

**potuz** 20:02
By rebasing I meant my open PR, regardless of that PR we need to fix this wrt the already merged spec, which is much easier

**potuz** 20:03
I'll push to your branch them, but probably tomorrow morning if I don't get to do it tonight


### 2024-09-03

**ralexstokes** 19:21
separate PR sounds fine; i'd do whatever is simplest for you, not a huge issue either way as 7732 is a "feature-class" of spec

**kolbyml** 19:39
<https://github.com/ethereum/consensus-spec-tests/blob/master/tests/mainnet/bellatrix/ssz_static/SignedBeaconBlock/ssz_random/case_0/value.yaml>

These don't contain decode-able transactions right? Just random data (I assume)

**potuz** 20:10
Oh crap I forgot about this apologies. If you haven't merged this by tomorrow I'll push to Lucas's branch, if it's merged I'll open a new PR

**ralexstokes** 21:11
all good, i'd like to merge #3875 after the CL call thursday if there's no reason to delay, and otherwise i think anything goes for 7732 stuff at the moment

**ralexstokes** 21:12
right, they are just opaque bytes as far as the CL is concerned

see `Transaction` here: https://github.com/ethereum/consensus-specs/blob/dev/specs/bellatrix/beacon-chain.md#custom-types

**ralexstokes** 21:13
so as far as that test data is concerned, all you'd be able to do is decode a list of bytes

**ralexstokes** 21:13
no further semantics exist

**kolbyml** 21:52
thanks


### 2024-09-04

**potuz** 16:02
Getting back to this, trying to push fixes to Lucas' branch, but the linter fails locally <@415109946682769408> did we change something in the python installation? It fails locally on dev for me
```
make lint 
...
AttributeError: 'TreeRebuilder' object has no attribute 'visit_typealias'
```
This is on the `astroid/rebuilder.py` package.

**potuz** 16:03
Already tried `make install_test` to reinstall and that does not return an error, but the linter still complains a lot

**potuz** 16:06
Anyway I pushed to that PR, hopefully I didn't break anything, surely I broke all of my own PR, but I don't think any 7732 stuff should break the existing tests.

**potuz** 16:06
as long as the fork passes


### 2024-09-08

**lucassaldanhaconsensys** 23:34
<@539495253418180618> This is ready to merge now: https://github.com/ethereum/consensus-specs/pull/3875


### 2024-09-12

**lucassaldanhaconsensys** 21:16
<@539495253418180618> did you have a chance to look at https://github.com/ethereum/consensus-specs/pull/3875?

**ralexstokes** 21:25
i was kind of waiting for another client team or two to chime in w/ an approval, but there was good support last ACDC so that may suffice

**ralexstokes** 21:51
merged

**lucassaldanhaconsensys** 21:52
<@755590043632140352> should be good for your rebase now 🙂

**lucassaldanhaconsensys** 22:57
Any appetite on having a nightly build of consensus-spec published under https://github.com/ethereum/consensus-spec-tests ? cc <@415109946682769408> <@539495253418180618>

**ralexstokes** 22:57
this has come up at various points in time -- i think hww or pari would have a bit more info

**ralexstokes** 22:57
agree it would be nice to have!

**lucassaldanhaconsensys** 23:01
Yeah, in our case, the pain point is when we are ahead of the released tests, and need to selectively disable tests in our CI until we have an updated release of consensus-spec-test.

But when we have something as big as my recent PR (changing beacon state, etc), we need to basically disable all Electra tests until a new release comes out.

I am thinking about hosting a version I built locally to make it available for our CI, but having an "official" nightly would be very nice 🙂


### 2024-09-13

**hsiaowei** 09:02
we thought about it but currently we don't have an explicit approach to verify if the test vectors are all generated without errors.

I think we would not provide nightly build results (tarball files) on github release pages. wonder if there is other storage methods for that. *And* if it's okay that the nightly build tarballs *are not verified at some confidence level*.

**hsiaowei** 09:02
(I saw <@199561711278227457> was typing lol)

**parithosh** 09:04
The test vector generation is already a CI job, its just scoped to manual run. I can make it nightly if there's a wish for that. I wouldn't make it a release, but it should be easy to target the artifact of the last CI scheduled job and pull the vectors from there. e.g: grep all CI runs of a certain workflow, then pick latest of that and pull artefact?

**parithosh** 09:04
haha, basically the same thought as hww 😄

**parithosh** 09:05
alternatively, I can push it to an s3 bucket and label it with a timestamp if thats easier

**potuz** 10:00
Any eta for the testvectors including Lucas's PR? Will there be a new release this week?

**potuz** 10:00
I'll try to rebase my ePBS work on top of that, but have my local Python testing environment broken I don't know why

**parithosh** 12:47
If I have 10 consolidations from validator 1...10 and the target validator is always validator 11, all 10 consolidation requests are sent in 10 separate transactions included in 1 block. Assuming everything is above board (gas, etc all good), then is the expected behaviour that we see 10 consolidations show up as consolidation requests in the next slot? Or will i see the next slot with consolidation 1->11, then the slot after will have consolidation 2->11 and so on until 10->11, i.e, it takes 10 slots to pass these consolidations as a consolidation request in the slot?

**hsiaowei** 16:46
I hope it will be in next week before ACDC  (🤞)
https://github.com/ethereum/consensus-specs/pull/3920

**pk910** 22:52
each block contains one consolidation request.
The requests are queued in the consolidation contract on EL side,  each new block grabs one consolidation request from the queue.


### 2024-09-15

**lucassaldanhaconsensys** 22:15
I have a locally built version with my changes of the tests. I can uplaod them somewhere if you want.

**lucassaldanhaconsensys** 22:21
cc <@199561711278227457> yeah, it does not have to be a github release or anything. Just a location where we can download the latest (CI artifacts will do).


### 2024-09-16

**parithosh** 07:58
Great 🙂
PR in that case: https://github.com/ethereum/consensus-specs/pull/3922
cc <@415109946682769408>


### 2024-09-18

**jtraglia** 16:46
As an update, we merged <@199561711278227457>'s PR and fixed some testgen issues. So new test vectors will be available everyday around 5am UTC starting tomorrow. You can download them from the latest workflow run on this page: https://github.com/ethereum/consensus-specs/actions/workflows/generate_vectors.yml


### 2024-09-19

**lucassaldanhaconsensys** 15:11
We still targetting this week for alpha.6? 🙂

**jtraglia** 17:21
I'm working on it! Hopefully.

**jtraglia** 21:29
It has been released!

**lucassaldanhaconsensys** 21:33
Thanks!

**hsiaowei** 21:38
It's <@592004585506340885> 's first release!  👏😊🎉

**lucassaldanhaconsensys** 22:01
Awesome 😄 🚀


### 2024-09-20

**agnxsh** 17:00
Epic 🌋


### 2024-09-22

**tersec** 08:45
If I leave off from https://github.com/ethereum/consensus-specs/blob/v1.5.0-alpha.6/specs/electra/beacon-chain.md#modified-process_operations the last two lines:
```python
    for_ops(body.execution_requests.withdrawals, process_withdrawal_request)  # [New in Electra:EIP7002:EIP7251]
    for_ops(body.execution_requests.consolidations, process_consolidation_request)  # [New in Electra:EIP7251]
```
all the EF consensus spec `alpha.6` tests Nimbus runs pass. Are there tests which are supposed to detect this?

For reference, the specific diff:
```nim
diff --git a/beacon_chain/spec/state_transition_block.nim b/beacon_chain/spec/state_transition_block.nim
index e54481767..e7efaea3f 100644
--- a/beacon_chain/spec/state_transition_block.nim
+++ b/beacon_chain/spec/state_transition_block.nim
@@ -722,12 +722,6 @@ proc process_operations(
   when typeof(body).kind >= ConsensusFork.Electra:
     for op in body.execution_requests.deposits:
       ? process_deposit_request(cfg, state, bsv[], op, {})
-    for op in body.execution_requests.withdrawals:
-      # [New in Electra:EIP7002:7251]
-      process_withdrawal_request(cfg, state, bsv[], op, cache)
-    for op in body.execution_requests.consolidations:
-      # [New in Electra:EIP7251]
-      process_consolidation_request(cfg, state, bsv[], op, cache)
 
   ok(operations_rewards)
 ```


### 2024-09-23

**jtraglia** 13:03
Hey <@654267572107083777>, good question. I will look into this.

**jtraglia** 13:44
So there are 3 tests which should fail if `process_ops(withdrawals)` is removed:

```
FAILED tests/core/pyspec/eth2spec/test/electra/sanity/blocks/test_blocks.py::test_basic_el_withdrawal_request - AssertionError: assert 18446744073709551615 < 18446744073709551615
FAILED tests/core/pyspec/eth2spec/test/electra/sanity/blocks/test_blocks.py::test_basic_btec_and_el_withdrawal_request_in_same_block - assert 18446744073709551615 == 0
FAILED tests/core/pyspec/eth2spec/test/electra/sanity/blocks/test_blocks.py::test_basic_btec_before_el_withdrawal_request - AssertionError: assert 18446744073709551615 < 18446744073709551615
```

Which respectively link to these tests in the spec:

* https://github.com/ethereum/consensus-specs/blob/0c5ad81145fea58504b6db9e8c73214a9fcb331a/tests/core/pyspec/eth2spec/test/electra/sanity/blocks/test_blocks.py#L25-L51
* https://github.com/ethereum/consensus-specs/blob/0c5ad81145fea58504b6db9e8c73214a9fcb331a/tests/core/pyspec/eth2spec/test/electra/sanity/blocks/test_blocks.py#L54-L93
* https://github.com/ethereum/consensus-specs/blob/0c5ad81145fea58504b6db9e8c73214a9fcb331a/tests/core/pyspec/eth2spec/test/electra/sanity/blocks/test_blocks.py#L96-L140

But I don't see these three items in the released test vectors which is confusing. And it appears there are no tests which ensure `process_ops(consolidations)` is called. I'll continue looking into this and try to make a PR today.

**jtraglia** 14:40
It appears that we changed the structure for Electra sanity tests and forgot to add `from .test_blocks import *` in `sanity/blocks/__init__.py`, which prevented the tests from being run by the generator. Should be an easy fix. Thank you for noticing this <@654267572107083777>.

**jtraglia** 14:41
And we removed consolidation tests here: https://github.com/ethereum/consensus-specs/commit/e733388623dfac9bb43925298fbcc32ad835a1fd


### 2024-09-24

**lucassaldanhaconsensys** 21:42
Nice catch!


### 2024-10-14

**pawandhananjay** 21:44
<@425572898787426305> had a question about this test https://github.com/ethereum/consensus-specs/blob/dev/tests/core/pyspec/eth2spec/test/electra/epoch_processing/pending_deposits/test_apply_pending_deposit.py#L288-L302

in the test, we will first run `process_registry_updates` which will initiate the validator exit because effective balance < EJECTION_BALANCE which will set `validator.exit_epoch` to some value < `FAR_FUTURE_EPOCH`.

So when we run `process_pending_deposits`, we should be postponing the deposit because `is_validator_exited == True`. However, the test expects us to apply the deposit immediately seems like.


### 2024-10-15

**m.kalinin** 05:04
The `run_pending_deposit_applying` does not trigger registry updates:
https://github.com/ethereum/consensus-specs/blob/dev/tests/core/pyspec/eth2spec/test/helpers/deposits.py#L423-L425

Is the test runner on your side capable of doing it the same way?

**m.kalinin** 13:43
Is anyone else working on writing unit tests for Electra at the moment? I am currently finishing `get_expected_withdrawals` and next planning to take a look to other places with lack of the coverage, decided to check if such work is already in progress to avoid duplicated efforts

**pawandhananjay** 17:55
ahh i see, i think i can do this with a separate test config


### 2024-10-16

**jtraglia** 01:33
Nice, thanks! 🙏  I am not working on Electra tests right now.

**jtraglia** 17:54
Thanks <@425572898787426305>. Could some client devs take a look at this PR with a withdrawals bugfix?
https://github.com/ethereum/consensus-specs/pull/3979

**tersec** 23:30
Potential gap in consensus spec tests, `upgrade_to_electra` not copying `blob_gas_used` or `excess_blob_gas` but instead setting them unconditionally to 0 passes all the Electra fork and transition tests (which is, in theory, all of them) Nimbus runs


### 2024-10-18

**m.kalinin** 10:20
my guess is that those fields (and some others) are set to zeroes in the pre_state in the spec tests

**m.kalinin** 11:10
I am curious about the scenario in which an `AttesterSlashing` created before Electra has to be processed after the fork transition. My guess is that the SSZ encoding of the modified definition of `AttesterSlashing` is backwards compatible with its previous version and it should work. Obviously, HTR isn't backwards compatible but it should not matter in this case, should it? 🤔

**m.kalinin** 11:24
<@412614104222531604> can we run the following scenario in devnet-4:
* create AttesterSlashing message before the fork (1 slashed validator should be enough)
* disseminate the messages after the fork
* expect validator gets slashed and the message is included on chain

**barnabasbusa** 12:06
I don't think we have any assertoor tests for slashing yet. And manual slashing is a huge pain, especially if you want to time it just like that.

**barnabasbusa** 12:07
we could test this kind of stuff with assertoor + kurtosis I think.

**m.kalinin** 12:21
Ok I see, thanks! I think we were discussing this already and the decision was to test it with kurtosis 😅

**ncitron** 18:07
Do any of the CL teams who support the light client beacon APIs toss me a endpoint for petra-4 so that I can test Helios?

**barnabasbusa** 18:12
dm-ed


### 2024-10-20

**ncitron** 17:24
I think there may be a bug in the Lodestar light client API on the pectra devnet. It seems that calling the `updates` api with `period=1` and `count=1` is returning `{"code":500,"message":"No partialUpdate available for period 1"}`. Given we are currently in period 1 on the devnet, shouldn't an update be available for period 1 now so that light clients can refresth their next sync committee value? Can someone from the Chainsafe team confirm this?

**barnabasbusa** 18:20
<@792822129019584562> ^


### 2024-10-21

**g11tech** 07:27
yes we have not crossed that bridge yet (fixing the lightclient stuff) cc <@1035747431461167125> <@578356786889752586>

**nc1234** 08:37
It’s Sunday night for me. Gonna take a look tomorrow morning


### 2024-10-22

**nc1234** 04:42
Thanks for reporting. Caught the bug. Can track the fix here: https://github.com/ChainSafe/lodestar/pull/7187


### 2024-11-01

**0x0e19** 15:12
ok


### 2024-11-05

**m.kalinin** 12:38
PTAL, a proposal on the validator state testing using the existing consensus-spec-tests framework and constraint solver to evaluate all validator state distinguishable by the protocol, https://hackmd.io/@n0ble/validator_state_testing


### 2024-11-07

**0xunclebill** 03:07
PTAL at this PR https://github.com/ethereum/consensus-specs/pull/3633

I think it adds useful coverage to the fork choice tests. It's been open for a bit, hoping to either get it merged or close the PR if theres no interest in merging. thank you!


### 2024-11-08

**n0price** 10:21
Hi, 
I have question if you have validator vm (with x validators) running Teku which is connected to 3 beacons (CL + EL), `teku vc --beacon-node-api-endpoint=<ENDPOINT>[,<ENDPOINT>...]...` normally when we update a beacon it should be no performance degradation, correct?


### 2024-11-13

**silva_dev** 17:18
Hello, I'm looking forward to connecting with clients who are building projects now.


### 2024-11-19

**.paulharris** 03:16
if it loses one mid duty i'd say its possible to have degraded performance... id definitely at least expect edge cases as complexity increases

**.paulharris** 03:16
once its happy on the new endpoint will perform fine but the switch may see some quirks

**etan_status** 16:07
<@415109946682769408> <@425572898787426305>  have some test requests for consolidations:
- interactions of concurrent operations, e.g., deposits + withdrawals + consolidations at the same time. e.g., consolidating sets the exit epoch, but one can still deposit into that validator, so what's getting exited may be more than the churn permits. or, what happens if consolidating into a validator that's already exiting, or exiting the target while there are pending consolidations into it, etc.
- interactions with validator rewards. i.e., if I have a staking pool of multiple 32 eth validators, and one gets elected into the next sync committee. how much extra rewards can I cheat if I start consolidating all my validators into the one in the next sync committee right away? rewards are based on the effective balance on that next day. how does it look if I add extra deposits into it during the day before I get the sync duties? how much can be added? is it relevant for issuance? [note this is a new problem, today it is not possible to profitably cheat, because there is no way to profitably change the effective balance as maxeb == min activation balance]
- consolidations seem to transfer effective balance. can there be extra ETH generated if the effective balance is larger than the current balance? e.g., after having missed attestations the balance may be lower than effective balance.
- the request pre-queues in the EL, what happens if pools use consolidations similarly enthusiastic as the BLS to execution change on capella? will gas cost randomly go up to crazy levels while everyone tries to consolidate at the same time? will there be failed txes? do we _really_ want the pre-queue or should it be a flat fee but only limited by gas, same as deposits?
- also related to request pre-queue: the 1559 mechanism has a bug with arithmetic vs geometric mean, so the target is not 50% but can be ~53%. are the new fee markets for pre-queues using the fixed blob formula or the bugged 1559?


### 2024-11-20

**pawandhananjay** 00:23
also, could we have tests for `process_deposits` when we already have pre-electra deposit mechanism in the queue

**parithosh** 10:18
cc <@755913785620824175> and <@547171287831805972> , i think we can do some of the above tests in assertoor, but some might make more sense on hive? what do you guys think

**spencer_tb** 10:33
for the first point I think we can use hive, for the cases that require several validators I would need to think on it some more

**spencer_tb** 10:35
we still need to update the hive `ethereum/engine` simulator for prague so can look more into the latter once its updated


### 2024-11-21

**etan_status** 16:36
(1) also add voluntary exits and slashings into the mix. ideally formal verification as well with proper invariants, the code flow is quite tricky
(2) seems fine. the rewards are flat regardless of effective balance; instead, the effective balance is consulted when initializing next_sync_committee. so, the previous slot producer may manipulate it, but I don't see a way how. deposits only take effect on finality. and consolidations only trigger once min withdrawability delay has passed. so it _should_ be safe imo, but would like more eyes
(3) seems to be a misleading variable name. the source_effective_balance is actually the minimum of actual and effective balance, so it should be fine
(4)/(5) still open


### 2024-11-25

**m.kalinin** 09:25
thanks <@881905303011086387> i will take a look into that during this week!


### 2024-11-29

**funnygiulio** 18:17
hey guys - maybe not the right channel but on what cl spec is maekong built on?

**ralexstokes** 19:54
devnet-4 specs

**ralexstokes** 19:54
should be alpha.8 of CL specs

**funnygiulio** 20:55
thx bro


### 2024-12-05

**m.kalinin** 06:14
1) it is not allowed to deposit to exiting validator (including the source of consolidation) and we have tests for that; it's impossible to consolidate to a validator that is exiting, but if target has exited while there are pending consolidations it seems fine as the balance will be just moved and then swept. All that and other flows should be handled by a validator state testing suite that i am working on (just need to finish it), https://hackmd.io/@n0ble/validator_state_testing
4) we don't want to have a queue on EL to grow without any limitation, if there are many consolidations submitted in one block than the fee will be same for each of them. So first consolidations will have a really low fee, then it will increase after the first block is processed and so on. All request transactions will fail before Prague is activated but there is not limitation on submitting them to the mempool
5) Request contracts uses the same fee computation as used in 4844, so it is already fixed one

**m.kalinin** 06:15
There are old `process_deposit` tests adjusted for Electra, those tests check that a deposit is queued. THere are also tests for pending deposit processing with mixes of new and old deposits. So I think we should be fine


### 2024-12-09

**dmytro_biloshytskyi** 12:40
Hi, guys. Is it possible to generate `consensus-specs` tests only for a specific preset, e.g. only `minimal` without `mainnet`?

I tried to use `generate_tests` make command https://github.com/ethereum/consensus-specs/blob/85b4d003668731cbad63d6b6ba53fcc7d042cba1/Makefile#L92
`make -j 4 generate_tests`
and removed other presets / configs before, but did not help

**parithosh** 12:50
we have a handy script, you can take the logic used there or use the script directly: https://github.com/ethereum/consensus-specs/blob/dev/scripts/build_run_docker_tests.sh

**parithosh** 12:50
tldr: `make citest fork=$fork TEST_PRESET_TYPE=$TEST_PRESET_TYPE`

**dmytro_biloshytskyi** 13:04
tldr: `make citest fork=$fork TEST_


### 2024-12-15

**mmsaki** 09:20
Trying to run kurtosis but I get the following error 

I am using a freshly installed docker

and running 

`kurtosis run --enclave my-testnet github.com/ethpandaops/ethereum-package`

Following steps from https://github.com/ethpandaops/ethereum-package

**mmsaki** 09:21
[attachment: Screenshot_2024-12-15_at_3.21.11_AM.png]

**mmsaki** 09:30
resolved! thanks


### 2024-12-16

**lucassaldanhaconsensys** 02:47
Any other CL client running their ref-test with alpha.10? We noticed a weird behaviour when upgrading where we are getting lots of failures on Deneb tests. Still not sure if it is an issue with the test vectors or not but it is weird that none of them were failing on alpha.9.

Some failures are related to block signatures, other to root mismatches. Still looking into it trying to understand what is going on 😅

**tersec** 02:49
https://github.com/status-im/nimbus-eth2/pull/6761

**tbenr** 10:39
thanks for sharing, it helped spotting that we missed the deneb's minimal preset update 🙂


### 2024-12-25

**terencechain** 16:17
<@&595685821026271242>


### 2025-02-06

**gakonst** 22:47
Which CL is farthest along in testing PeerDAS? We're looking into EOF devnet but apparently Kurtosis doesn't let us spin w/o the full Fusaka combo (we'll look into fixing that), so in parallel we're considering just rolling with the CL that has most Fulu stuff figured out


### 2025-02-07

**jtraglia** 02:34
All CLs are making great progress. Hard to say which is furthest along. Maybe give Lighthouse a shot.

**parithosh** 06:36
It works now, please look at the eof testing channel for more context. I think coupling peerdas and eof this really is a bad idea for testing, especially when now it works without the coupling.


### 2025-02-24

**prestonvanloon** 20:01
Does anyone have resources on performing consolidations as a solo staker? Wondering if there is existing tooling before i start hacking something together

**jgm** 20:10
https://github.com/wealdtech/ethereal/?tab=readme-ov-file#validator-commands

**prestonvanloon** 20:49
thanks

**prestonvanloon** 20:50
in hindsight, this was obvious lmao. thanks again Jim


### 2025-03-02

**.paulharris** 11:30
Launchpad been updated too


### 2025-03-07

**.mavrik.** 07:05
If you use Lighthouse we have Siren that will have a consolidation feature as well 🙂


### 2025-03-20

**jgm** 12:25
Question on pectra deposits and effective balance.

I had a validator with a balance of 41.178 ETH and an effective balance of 41 ETH.  I sent in a topup of 1.83 ETH, which brought the balance up to 43.008ETH but this also increased the effective balance to 43 ETH.  Given the effective balance hysteresis I would have expected that this would result in an effective balance of 42 ETH, as it hadn't crossed the 43.25 ETH threshold.

I think that this is a side-effect of how `process_effective_balance_updates` operates with topups, am I correct in how I'm seeing this?

**m.kalinin** 14:14
this logic hasn't been changed in electra. Consider a 2 ETH top-up of 30 ETH validator in deneb, EB would be bumped to 32 ETH in this case. This happens whenever a balance change increases EB for more than 1 ETH

**jgm** 14:46
Agree that the logic hasn't changed, but it leads to what I think are undesirable outcomes.

For example, if you have a compounding validator that reaches 33.01 ETH balance, its effective balance will remain 32 ETH (until it reaches 32.25 ETH balance).  However, the staker could at this point withdraw 1 ETH and then send it back to the same validator, resulting in a faster effective balance increase to 33 ETH.

(Again, I may be reading something wrong but from my read of the specs this seems to be how it's playing out.)

**m.kalinin** 14:49
this is exactly how it will play out, so it is reasonable for a staker to waste churn for this kind of tricks 🤔


### 2025-03-21

**m.kalinin** 05:23
actually, in this example it will be:
1) 33.01 - 1 = 32.01
2) 32.01 + 1 = 33.01 < 32 + 1.25 => no EB update happens, EB = 32

But your previous example would play out a bit differently:
1) 41.178 ETH + 1.83 ETH = 43.008 > 41 + 1.25 => EB = 43, even though the balance is less than 43.25

**jgm** 07:12
That makes it worse 🙂

Rather than someone running a 200 ETH validator, they will run two 100 ETH validators and as they reach 101 ETH they will withdraw from both and top up one, so you have a 100 ETH and a 102 ETH validator.  Next time round they will do the same but end up with two 102 ETH validators.

Active stake management appears to be a thing.  Not sure about the benefit, I'll try to run some numbers over the weekend.

**jgm** 07:18
(It may be that keeping back an amount of ETH to top up the 1 ETH deposit to be a 1.25 ETH deposit is more beneficial.  But the fact that there are potentially strategies that can be deployed here is concerning.)

**m.kalinin** 07:59
I agree, but i am not sure whether such strategies will be applied in practice. If we want to make it fair then i think we will have to split the logic of upwards into two parts: same as today if EB is lower than `MIN_ACTIVATION_BALANCE` and apply a strict hysteresis above that value. Alternatively, the new logic can be applied to compounding validators only

**jgm** 08:01
Let me see what I can come up with as to if there are viable strategies with the current spec that will create queue churn.


### 2025-03-24

**jgm** 19:49
Following up on this: from some initial modelling it looks like the cost of withdrawing and then re-depositing to force up the effective balance of a validator is not going to be worthwhile, as a rule.

The exception is for validators that a low balance (<128 ETH), where it can take a long time to go from (e.g.) 129 ETH to 129.25 ETH, and using "spare" ETH that is either lying around or (more likely) comes from execution rewards can increase the APY.

But for anyone with large amounts of ETH they are better off consolidating then to ~500 ETH validators, and topping them up wiht execution rewards as they are obtained.

(The modelling was pretty simple, and didn't take queue lengths into account so that it gave a "best case" result.  We're continuing to look at other strategies to see if anything may yield results that suggest that lots of withdrawing and topping up could be significantly beneficial.)


### 2025-03-25

**m.kalinin** 13:32
This is great! Thanks Jim


### 2025-04-10

**kolbyml** 13:57
Is there a standardized testing framework clients use to make sure CL's BeaconAPI implementations are complaint with each other?

I see that <@892053833121923094>  created a draft PR for it on `ethereum/hive` <https://github.com/ethereum/hive/pull/784>, but it looks like that PR stalled out. So I am wondering if there is some other framework, or do all CL clients individually implement tests for this kind of thing?

**marioevz** 14:39
I think the PR is very outdated and definitely there could be a better approach as this was only a proof-of-concept


### 2025-04-21

**jameshe5018** 16:01
i don't think so, we had e2e tests to compare with lighthouse but they are a bit outdated

**jameshe5018** 16:01
with edgecases we are still slightly different

**nflaig** 16:07
In Lodestar we run test against the beacon-api oapi schema

**kolbyml** 16:12
Oh interesting! So far that seems like the best approach available to test the electra BeaconAPI

**kolbyml** 16:12
Thank you 3 for the information 🫡

**nflaig** 16:13
I shared more details here https://discord.com/channels/595666850260713488/1352179181634584646/1352210564587192383 before, in case you are curious


### 2025-05-12

**prestonvanloon** 19:55
<@592004585506340885> did the spectest data change since it was first uploaded? https://github.com/ethereum/consensus-spec-tests/releases/tag/v1.5.0

I am seeing these downloaded with different hashes than when we updated it https://github.com/OffchainLabs/prysm/pull/15256

**tersec** 20:10
(yes, yes they did)

**tersec** 20:10
(I'm not <@592004585506340885> )

**prestonvanloon** 20:18
can anyone explain why? we have strict dependencies and this is very unusual to switch the release assets after they are published

**tersec** 20:37
Well, first, Nimbus ran into similar issues; I adjusted all the tests for the quirks of the first version, then the second version changed this, but there was a race condition of sorts where I tested the branch with version 1, while by the time I got it running in CI, at least some CIs used version 2, leading to glitches: https://github.com/status-im/nimbus-eth2/pull/7141

The reason for this was that I pointed out an abundance of novel, empty `participation_record_updates` and `historical_roots_update` directories where they shouldn't have been. Nimbus's test harnesses/runners/fixtures notice every time directories appear/disappear here and definitely noticed this

**tersec** 20:38
Historically at least, our CI system, which caches this, ends up with sometimes inconsistent caches when the file changes like this

**prestonvanloon** 20:44
how can v1.5.0 produce different things? Shouldn't a change to test outputs be followed by a version bump?

**tersec** 20:46
the actual test outputs weren't different, only some empty directories (well, with empty `pyspec_tests` subdirectories) differed, beyond that in terms of how that gets packaged into a tarball is a question for <@592004585506340885>

**prestonvanloon** 20:54
yes i believe you there, but the sha of the assets have changed so something is changed and that breaks our strict dependency checks. I don't have a copy of the tar before so im not sure what is different and why

**jtraglia** 21:15
<@399309815517544451> Yes, this is correct. In the original release files, there were some empty test directories. Normally we delete these prior to packaging, but I (incorrectly) thought the automatically generated files did this. To fix this, I simply downloaded the original release files, unpackaged them, deleted the empty directories, repackaged the release files, and re-uploaded them. I would expect the hash to be different. Sorry for the confusion.

**jtraglia** 21:18
I'm going to make some improvements to the generator runners. I don't expect this to be a problem next time.

**prestonvanloon** 23:12
Ok sounds good, we'll update it on our side too thanks


### 2025-07-08

**jameshe5018** 16:08
<@491624610215886849> hey pawan not sure if you're the right person on lh but i was talking to barnabas and it seems there's still an issue between prysm vc and lighthouse bn
it seems like on the validator client side we are getting this 500 error from lighthouse ( UnableToReadSlot) and so our validator client fails
```
[2025-07-08 09:26:32] ERROR client: error getting validator duties error=failed to get duties for next epoch `1`: failed to get attester duties for epoch `1`: HTTP request unsuccessful (500: UNHANDLED_ERROR: UnableToReadSlot)
[2025-07-08 09:26:32] ERROR client: Failed to update assignments error=failed to get duties for next epoch `1`: failed to get attester duties for epoch `1`: HTTP request unsuccessful (500: UNHANDLED_ERROR: UnableToReadSlot)
[2025-07-08 09:26:32]  INFO client: Starting health check routine for beacon node apis
[2025-07-08 09:26:32]  INFO client: Event stream reconnecting...
[2025-07-08 09:26:32]  INFO client: Starting event stream topics=[head]
[2025-07-08 09:26:32]  INFO Listening to Beacon API events topics=head
[2025-07-08 09:26:32] FATAL client: Failed to update proposer settings error=HTTP request unsuccessful (500: UNHANDLED_ERROR: UnableToReadSlot)
```

**jameshe5018** 16:08
i think this must be something pregenesis or something at start up
kurtosis setup to reproduce
```
participants:
  - el_type: geth
    el_image: ethereum/client-go:latest
    cl_type: lighthouse
    cl_image: sigp/lighthouse:latest-unstable
    vc_type: prysm
    vc_image: gcr.io/prysmaticlabs/prysm/validator:latest
    count: 2
network_params:
  genesis_delay: 120
  min_validator_withdrawability_delay: 1
  shard_committee_period: 1
  num_validator_keys_per_node: 250
  churn_limit_quotient: 16
additional_services:
  - assertoor
snooper_enabled: false
disable_peer_scoring: true
assertoor_params:
  image: "ethpandaops/assertoor:master"
  run_stability_check: false
  run_block_proposal_check: false
  tests:
    - https://raw.githubusercontent.com/ethpandaops/assertoor-test/74a5f7c099c9f856bdca2117f6edf6e39e73cab5/assertoor-tests/block-proposal-check.yaml
```

**jameshe5018** 16:08
it could also be our call itself (I'm redesigning some parts so maybe it'll get fixed then)

**jameshe5018** 16:09
but probably shouldn't be getting a 500 error, maybe like a 400 error or something if you refuse it

**pawandhananjay** 17:47
[attachment: error]

**pawandhananjay** 17:47
keep getting this error with the kurtosis config.

**pawandhananjay** 17:48
which endpoint is this btw?

**jameshe5018** 18:12
you gotta look out for the container ( it disappears after a while not starting) you'll see when you open it up that it's the error I posted above

**jameshe5018** 18:20
to me it looks like /eth/v1/validator/duties/attester/1 attester duties for next epoch, and lighthouse is throwing HTTP request unsuccessful (500: UNHANDLED_ERROR: UnableToReadSlot)

**pawandhananjay** 18:25
ohh yeah sorry i see it now. seems like we handle the pre-genesis case for proposer duties but not for attester duties. 
i'm not sure why, i'll check


### 2025-07-10

**jameshe5018** 14:00
ohh yeah sorry i see it now. seems like


### 2025-08-13

**ethdreamer** 18:41
So today i can only get 5-7 peers on `devnet-3`... yesterday i couldn't sync `devnet-4` but i was told `devnet-4` was having issues. Anyone know what's going on?

**pawandhananjay** 19:02
there's an EL split . See https://discord.com/channels/595666850260713488/1404938250761535553

**parithosh** 19:39
You should be able to sync and use devnet 3 without any trouble though


### 2025-12-02

**not.rithik** 08:12
https://security.ethereum.org/wishlist <- for the wishlist tools here, does anyone have suggestions on what clients / particular codebases would be good places to start testing out these tools if i built them?


### 2025-12-11

**festival04687** 03:05
Hey there

**festival04687** 03:05
Is there anyone looking for a dev?

**festival04687** 03:07
I’m a blockchain developer with about six years of experience building real Web3 products, including smart contracts, DeFi systems, NFTs, and cross-chain features. I’ve built a yield-farming and staking platform on Ethereum and BNB Smart Chain, where I fixed reward-manipulation issues using a checkpoint system and reduced gas costs by moving heavy calculations off-chain.
I also created a cross-chain NFT marketplace on Polygon using IPFS, Next.js, and The Graph. To keep transfers consistent across chains, I built a lightweight relay that batches and verifies transactions—faster and cheaper than typical bridging setups.
I’ve worked with DAO tools like OpenZeppelin, Gnosis Safe, and Snapshot, and I regularly integrate wallets like MetaMask and WalletConnect. I focus on writing secure, clean, and audit-ready Solidity code that works well in real deployments.
If you need a developer who can take your Web3 idea and turn it into something solid and reliable, I’d be happy to help.


### 2025-12-12

**abcoathup** 02:31
This discord is for Eth R&D.  It isn't a job board.  Please remove this post, otherwise mods will likely treat it as spam.


### 2026-01-13

**m.kalinin** 05:27
Getting back to the CL hardening discussion. As I mentioned on the call, we are planning to work on a model based testing suite for ePBS state transition and fork choice. And what we haven't touched much during the call is integration of that tooling, specifically resource allocation for that task. I expect CL devs will find capacity to integrate changes in the test format that will allow to run those new ePBS tests. The difference from the integration of the fork choice compliance test suite we did before is that ePBS testing is on the critical path to Glamsterdam delivery thus it isn't unreasonable to put core devs resource into a testing front this time

**m.kalinin** 08:06
To ease the pain of integration one of our priorities is re-using test format that is already adopted by the clients. Even if we have to extend the format in some places we expect this extensions to be minimal

**potuz** 17:28
Again advertising here that this is a very good candidate for EPF candidates

**parithosh** 22:52
could you add this as an issue to https://github.com/ethpandaops/tooling-wishlist? i can help point epf candidates to this!


### 2026-01-14

**m.kalinin** 07:43
I believe that there is no way to avoid the requirement of a feedback from one of the client developers on the integration part of the work, and especially with analysis of the results of the test runs

**m.kalinin** 07:45
Sure! For now we only have the FC compliance suite, I think it makes sense to add this one and potentially add ePBS suite once it is ready


### 2026-01-22

**tersec** 09:48
is it correct that there are no random block sanity checks for Gloas, unlike all the other forks, as of alpha.1?

**jtraglia** 19:54
Sorry, I didn't see this. Yes that is correct. Let me look into this.


### 2026-01-28

**leolara** 07:50
it is on the way: https://github.com/ethereum/consensus-specs/pull/4872 ; if someone helps to review, even better 🙂


### 2026-02-11

**leolara** 12:21
and this should have complete the circle of having these tests for Gloas: https://github.com/ethereum/consensus-specs/pull/4903


### 2026-02-14

**iam_sofya** 09:54
Hey, I've been building an open-source EIP compliance checker that compares spec constraints against client source code. Ran it against Nethermind's EIP-1559 implementation and it flagged some interesting findings — including the FeeCollector property. Filed an issue: [https://github.com/Fosurero/PRSpec]. Would love to hear if this kind of automated spec review tool would be useful for the team


### 2026-02-16

**sproul** 01:49
~~Are the `sanity_blocks` tests intentionally omitted from 1.7.0-alpha.2? Did I miss something? There don't seem to be vectors for any fork~~

**sproul** 01:56
Nvm, I was running with fake_crypto enabled, and our runner skips them in that case

**sproul** 02:06
Did find this issue though: https://github.com/ethereum/consensus-specs/issues/4929


### 2026-02-17

**leolara** 08:47
Thank you for this, I appreciate it. I have been working on tests for process_withdrawals, process_deposit_request and process proposer slashings. But it would be really great if STEEL and me in particular get more feedback from the clients implementors about which tests are more important and urgent. Also, there is the STEEL discord where you can tell us. I will be basing priorities based on that 🙂


### 2026-03-25

**tersec** 08:54
Looking at https://github.com/ethereum/consensus-specs/releases/tag/v1.7.0-alpha.3 and there's an oddity in the test vectors:
```
$ ls tests/minimal/gloas/operations/voluntary_exit/pyspec_tests/builder_voluntary_exit__success/
manifest.yaml  post.ssz_snappy  pre.ssz_snappy
$ ls tests/mainnet/gloas/operations/voluntary_exit/pyspec_tests/builder_voluntary_exit__success/
manifest.yaml  post.ssz_snappy  pre.ssz_snappy
```
Every other Gloas voluntary exit test has a `voluntary_exit.ssz_snappy`. Is this intentional?

**nflaig** 10:04
that's a bug in the spec test, see https://github.com/ethereum/consensus-specs/pull/5005, should be fixed in the next release

**tersec** 10:19
ok


### 2026-04-20

**stefanbratanov** 14:43
For Gloas, can we remove `ssz_static/ExecutionPayloadHeader` from the spec tests? We actually extend this container for Gloas to blind the envelopes internally in Teku, so we fail the ref tests, but in any case they are irrelevant since we no longer use the header after Gloas

**jtraglia** 14:44
Let me look into this. I suspect we can.


### 2026-04-23

**m.kalinin** 13:22
If we add `should_extend_payload` check to the fork choice tests will clients be able to execute a real production code that corresponds to that check in their test runner?


### 2026-04-24

**terencechain** 00:33
If we add `should_extend_payload`


### 2026-04-30

**nc1234** 14:28
<@592004585506340885> <@845691100072509460> Lodestar's been failing networking tests since alpha.5 and I think https://github.com/ethereum/consensus-specs/pull/5050 is the cause because the state that is yielded is the post-state of slot 1 (by calling `next_slot`), not the genesis state. Given a genesis block, and a post-state of slot 1, there is no way we can start a chain without a genesis state. I think we should either revert this PR, or we yield the genesis state in addition to the post state although I don't know the purpose of the latter

**nc1234** 14:29
I think we should just revert 5050. Lodestar passes alpha.7 networking tests with 5050 reverted

**jtraglia** 15:38
Hey <@1035747431461167125> I think you’re right. I know Teku (cc <@425907307621122049>) is also has issues with it. I’ll make a PR to fix this soon.


### 2026-05-01

**dmitriishmatko** 07:44
I have issues with this test too btw https://ethspec.tools/#tests/v1.7.0-alpha.7/minimal/gloas/fork_choice/on_execution_payload_envelope/pyspec_tests/on_execution_payload_envelope__valid
Is anyone have issues with it it? execution payload has block hash 0x00 and block 2 refers to some other number so it's not built on top of it


### 2026-05-12

**m.kalinin** 10:04
We have `head_payload_status` check in the FC test format, why would we not put this check to the `head: {slot, root, payload_status}`, the letter is only rendered for Gloas tests? Is there a specific reason for `head_payload_status` being outside the head bucket?

**m.kalinin** 10:16
cc <@1019999229151821936>

**brechy** 11:22
Is this still an issue?

**brechy** 11:28
I'll review this today

**dmitriishmatko** 12:44
It was at least for alpha.7. We have ignored this test.

**jtraglia** 14:01
Ah sorry, you mentioned this to me at interop and I forgot to follow up 🤦‍♂️

**brechy** 14:03
I'll review it, no worries

**brechy** 14:10
`head_payload_status` check

**dmitriishmatko** 16:50
No worries, no hurry!


### 2026-05-19

**sproul** 23:51
Anyone else working on fork choice compliance tests in a client and run into this issue? <https://github.com/ethereum/consensus-specs/issues/5271>


### 2026-05-20

**potuz** 00:17
Cc <@755590043632140352> (tagging myself since I'll work on Pari's PR after my equivocation PR merges)


### 2026-05-21

**ahamlat** 13:58
Hey <@575994543527297055>,
Which branch are you using for bal-devnet-7 ? 🙏🏼

**ahamlat** 14:50
Hey @twoeths | lodestar,


### 2026-06-26

**abcoathup** 00:42
<@412614104222531604> Link and title need updating for EIP-7688 in glamsterdam-devnet-7 spec
https://notes.ethereum.org/@ethpandaops/glamsterdam-devnet-7

**jtraglia** 03:02
I updated it.


### 2026-08-14

**univiuz** 08:11
eth


## Thread: Hey @twoeths _ lodestar,


### 2026-05-21

**ahamlat** 14:50
I'm using directly docker image ethpandaops/lodestar:bal-devnet-7


### 2026-05-22

**tuyen4818** 01:39
<@764128349488152606>  it's `bal-devnet-5` under this commit `327fa809742225085c34589564ba48798437b263`


## Thread: If we add `should_extend_payload`


### 2026-04-24

**terencechain** 00:33
i can add test only getter, and i think it will be nice to have that tested


### 2026-04-27

**sproul** 10:44
yes we have a function called that in LH


### 2026-05-05

**nflaig** 13:19
yes no issues for lodestar either to test this


### 2026-05-19

**m.kalinin** 09:15
I think a better approach would be to `tick` into the next slot to make `should_extend_payload` be incorporated into the `head`'s node and then `head.payload_status` will be reflecting `should_extend_payload` output


## Thread: `head_payload_status` check


### 2026-05-12

**brechy** 14:10
Regarding this, there's no specific reason. I would perhaps hold off from modifying the `head` check, since I understand some clients only check `head` on FC tests (cc <@755590043632140352> ) and this would introduce breaking changes on current pipelines. 

Do you think there's a good call to take this route instead?

**m.kalinin** 14:17
Even though I believe that `head.payload_status` in the test format is more natural and convenient, I admit that it might be too late to change that because i believe there are clients that already run Gloas tests with `head_payload_status`

**potuz** 14:40
The condition of only checking head is meant to be that spectests should not test for internal structures. But the output of head is precisely what forkchoice does, so it should be tested. After Gloas the head payload status is part of the head so it is very important that we do test it

**brechy** 15:43
Ah, thanks for the clarification, I understood it as only checking correct root, so that only the actual head selection is tested. 

A PR updating this check could then be justified in line of keeping the same data structure defined in the specs, as:

```python
class ForkChoiceNode(Container):
    root: Root
    payload_status: PayloadStatus
```

<@425572898787426305> Do you think this is too big of a change for clients that already have it implemented?

**m.kalinin** 16:08
idk, might not be too big. we can ask client teams about that change on next ACDT

**potuz** 16:21
I think using this container would be fine for us. cc <@363800010518822915> just in case

**terencechain** 16:40
yep, fine for us


### 2026-05-13

**sproul** 04:02
fine either way for LH, we can easily update this on the next test vector release

in general we don’t care about breaking changes because we only maintain compatibility with 1 release of the vectors (never multiple)

**sproul** 04:02
so long as the breaking change is clearly communicated in release notes

**brechy** 19:22
Draft on this topic:

- https://github.com/ethereum/consensus-specs/pull/5250

Should be revisited after:

- https://github.com/ethereum/consensus-specs/pull/5249


### 2026-06-09

**brechy** 21:06
Hi there, just a reminder that this has been merged and it's live on latest alpha release.

`payload_status` is now embedded in `head`

