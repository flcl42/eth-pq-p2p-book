# #altona

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-06-23

**hsiaowei** 15:25
fyi: EIP-2335 changes https://discordapp.com/channels/595666850260713488/720658991763685377/724411572184809616

**donschoe** 17:46
the launch of the "altona" v0.12.1 multi-client testnet is underway and most likely happening towards the end of the week. please dm me if you need early access to the config. otherwise I will publish the config at least 48h prior to genesis anyways.

**butta** 18:18
48h sounds good 🙂


### 2020-06-24

**butta** 08:23
https://altona.beaconcha.in/

**butta** 08:23
we're waiting 👼

**alex.g.t** 11:12
grpc.altona.eth2stats.io endpoint is also ready, will enable the UI after we have a genesis times 🚀

**donschoe** 12:45
Genesis is happening around Friday Jun-26-2020 16:30pm UTC

**donschoe** 12:45
Waiting for clients to see the deposits and announce an actual genesis time.

**donschoe** 12:45
Will publish the spec now

**donschoe** 12:46
(assuming all deposits are valid)

**donschoe** 12:52
https://github.com/goerli/altona

**nishant0** 12:57
```
[2020-06-24 20:54:23]  INFO powchain: Processing deposits from Ethereum 1 chain deposits=512 genesisValidators=241
```
I think we have to wait longer

**nishant0** 12:57
nearly half the deposits are invalid

**djrtwo** 12:57
wow

**donschoe** 13:08
that's a lot

**donschoe** 13:12
so, altona is already a full success 🥳

**zahary.** 13:14
Oops, do the invalid deposits having invalid Merkle proofs? This could be us

**protolambda** 13:15
I'll try and check all deposits now

**nishant0** 13:16
from what i could see these were all with bad signatures

**protolambda** 13:25
Got 386 bad deposits. Here's a full debug dump of the processing, incl tx details, bad deposits list and current registry contents: https://gist.github.com/protolambda/e47c1adc0bd8c4d42e438d1815587d35

**protolambda** 13:25
<@!557201004060213248>

**nishant0** 13:26
I am going to guess all those with invalid depoists have a genesis fork version of
```
0x00000000
```

**protolambda** 13:27
I'll try that version and see if they are valid with that

**protolambda** 13:28
Hmm, nope, still 386 bad deposits

**djrtwo** 13:28
hmm just spit-balling
If that is _the_ problem with deposits, we could just make a **constant** (rather than a **config var**) called `DEPOSIT_FORK_VERSION` that is not configurable across different chains

**djrtwo** 13:28
ah

**protolambda** 13:28
I'll try witti fork version

**nishant0** 13:28
hmm

**djrtwo** 13:29
genesis_val_root and current_fork still give sig domain isolation across chains for any important (slashable) messages

**nishant0** 13:29
in that case they may have been using the old bls spec

**djrtwo** 13:29
possible

**nishant0** 13:30
although 386 deposits failing with that is odd, I would assume everyone is updated to the latest BLS spec

**protolambda** 13:30
wait, it's 386 still, but different ones

**protolambda** 13:30
Wow

**djrtwo** 13:31
that's strange..

**nishant0** 13:31
even more bizarre

**nishant0** 13:31
lol

**djrtwo** 13:31
implies some set are due to fork and some set are broken with both forks

**djrtwo** 13:31
raise your hand if you own pubkeys in the original failed list

**protolambda** 13:33
Here are the different bad-deposit lists: https://gist.github.com/protolambda/54d0090b73be8c94b5a97cda77c74347

**protolambda** 13:33
I'll make a version with only the valid ones per fork version now.

**protolambda** 13:35
Oh no, there are also common bad deposits between the two

**protolambda** 13:35
So there's at least 3 different signature methods

**djrtwo** 13:35
there has to be

**djrtwo** 13:36
given 386*2 is greater than the amount of deposits 🙂

**djrtwo** 13:36
so there are altona fork versions, 0x00 fork versions, and ones bad on both

**zahary.** 13:38
I'm finding our deposits in the invalid set. We currently have compile-time flags for specifying the BLS version, so I'll double what ended up being used.

**protolambda** 13:38
jacek shared a pubkey of nimbus and it looks like one of the many bad deposits

**terence0083** 13:39
> raise your hand if you own pubkeys in the original failed list
🙋‍♂️ The prysm deposits are bad. Will have to resend them. We used the onyx config for sending them deposits. Internally we'll improve how we load these configs

**zahary.** 13:39
We are supposed to target the new 12.x spec, right?

**protolambda** 13:39
yes

**protolambda** 13:39
And custom fork version, see config of afri

**zahary.** 13:40
We should be using this value `GENESIS_FORK_VERSION: 0x00000121`

**terence0083** 13:40
Yeah I just saw the config. I was under the impression it's the same config as mainnet

**benjaminion** 13:45
Deposits 0 through 127 are the Teku ones I believe - looking OK if I'm reading things right.

**protolambda** 13:48
running a script now to run through all deposits with each version, and bucket them by version.

**protolambda** 13:50
By version: https://gist.github.com/protolambda/17aa67b1aae7feaa009bbcd62590c4dc

**protolambda** 13:51
deposit #450 is one of mine and has a correct version. And the first 128 are correct too, so Teku is correct as well

**protolambda** 13:52
The pubkey of Jacek is listed under unknown version

**protolambda** 14:07
TLDR: 256 with 0 version (likely Prysm, same as Onyx. Maybe lighthouse too?), 256 with altona version (Teku + EF), 130 with unknown version (Nimbus + 2 extra?)

**terence0083** 14:13
Prysm are the ones with 0 version but only 128. I'll resend the deposits with correct version in an hour

**donschoe** 14:41
Lighthouse deposits are from address `0x8fa35b1ff7320b7b1dc24ef1bc711f699dd0623b`

**donschoe** 14:41
let me check

**donschoe** 14:42
yes that are lighthouse deposits starting at 128 cc <@!361447803194441738>

**ralexstokes** 15:41
Goerli has not implemented the Berlin EIPs yet, correct?

**ralexstokes** 15:42
if the BLS precompiles were in place we could add the deposit contract proxy to catch some of the invalid signature stuff higher upstream

**zahary.** 17:09
I think I've found the problem with our deposits and I've just made a single test one here:
https://goerli.etherscan.io/tx/0xc7c4cc014d9cebd46c8dfdfe1d69e48a21e59392a70354d38fc848291187232e

Can someone please verify whether it's accepted?

**protolambda** 17:23
<@!553610810652622860> signature seems valid, checked with a script here (change details to match your tx if you use it): https://github.com/protolambda/eth2-val-tools/blob/master/check_deposit.py

**zahary.** 17:23
yes, I used your script to find the problem

**protolambda** 17:24
I highly recommend you make a signature check through some extra tool part of the process of making deposits, to avoid problems in the future

**paulhauner** 20:33
Yep, looks like ours were invalid too. Not sure how, perhaps I just didn't save the config file before I used it or something.

**paulhauner** 20:36
Oh, I forgot to pass the `--testnet-dir` flag 🤦‍♂️

**terence0083** 20:36
Ha 🙂

**terence0083** 20:37
I have re-sent the 128 for Prysm. The last 128 deposits (sender: 0xa70c) were from us

**protolambda** 20:38
And checked them <@!363800010518822915> ?

**terence0083** 20:43
<@!203220829473996800> yep 👍

**paulhauner** 20:52
<@203220829473996800> how do you run this? https://github.com/protolambda/eth2-val-tools/blob/master/build_deposits.sh

**paulhauner** 20:52
sorry, this: https://github.com/protolambda/eth2-val-tools/blob/master/check_deposit.py

**paulhauner** 20:53
oh right `eth2spec` is on pip now

**protolambda** 20:56
It's on pip. Just create a venv (`python -m venv venv`), go into it (`. venv/bin/activate`), install latest spec (`pip install eth2spec`), and run while still in the venv (`python check_deposit.py`). (I know you know python, just documenting steps for anyone else who wants to give this a try)

**paulhauner** 20:59
Alrighty, my deposits are in from address `0x8fa35b1fF7320B7B1DC24ef1Bc711F699Dd0623b`. I checked one of them with Proto's tool and it was good.

**paulhauner** 20:59
`GOOD`, even.. not just lowercase good.

**protolambda** 21:01
I only had the "BAD" case first, and decided to print "GOOD" for good measure. And never refactored the if arms. Debug scripting be like that. But at least it's quick to script anything with spec 🙂

**paulhauner** 21:01
The caps works for me. Nothing like a good, firm response!

**paulhauner** 21:03
> I highly recommend you make a signature check through some extra tool part of the process of making deposits, to avoid problems in the future
<@!203220829473996800> We do a check to ensure that the amount supplied is consistent with the deposit root, but we don't check the signature at deposit time. We could pretty easily do this, considering we store the voting keypair alongside the deposit data file. Still not protected against user error of failing to supply flags though. I guess that will be less of a problem when we're not running use disparate specs.

**protolambda** 21:04
<@!550420431744794624> and <@!415109946682769408> and others have been working on python deposit tooling, which can function as a more mainnet-grade deposit check you could integrate.

**protolambda** 21:04
For now the import spec + that short script will work though

**djrtwo** 22:22
So did we hit min genesis deposits?

**ajsutton** 22:23
42% have reached the follow distance from my view.  But there's a bunch still too close to head I think.

**djrtwo** 22:26
So likley genesis will be in the middle of night for afri again 😂

**djrtwo** 22:26
Matters less this time with the distribution of vals across all the client teams

**ajsutton** 22:28
I have to admit, that makes me quite happy. 🙂  Sorry Afri.


### 2020-06-25

**terence0083** 00:48
Prysm validators (128) have made it to the genesis state. There's total 405 genesis validators. 235 more to go!

**ajsutton** 02:22
Up to 89% of validators...

**paulhauner** 02:23
Saturday afternoon genesis!

**paulhauner** 02:30
What are peoples thoughts on changing `GENESIS_DELAY` so we can start the net today instead of friday night/saturday morning?

**ajsutton** 02:35
If anything I'd probably increase the delay so it happens next week.  Otherwise EU/US get very little notice of the change.  But also I think we need to run a test of genesis where the minimum validators is reached before minimum time.

**paulhauner** 02:38
Both points make sense to me. We could achieve both by increasing the validator count at the same time.

**paulhauner** 02:38
I'm not sure if that's too much complexity, though.

**ajsutton** 02:38
The other option is that we all just agree to leave it unsupervised this weekend and not announce it until next week if it works or to silently restart if not. 🙂

**paulhauner** 02:46
That also works. My preference is for some action that moves the launch away from the weekend. Long term goal is to launch Eth2 without burning-out core devs.

**paulhauner** 02:50
If the consensus is to let it happen on the weekend, then I can deal with that too. It's not mission-critical so I won't be asking any of our team to give up their Saturday at short notice. I'll still be around to watch over it though, I was partly responsible for the delayed start.

**ajsutton** 02:53
Maybe one more genesis delay change to go to the standard T+2 finance model (+2 workdays).  Public holidays are a real pain though.

**djrtwo** 02:53
coordination problem. everyone but you aussies are asleep

**paulhauner** 02:54
Won't it be Friday evening for US and very early Saturday morning for Europe?

**paulhauner** 02:54
Oh sorry, I read it wrong!

**djrtwo** 02:55
I meant right now

**paulhauner** 02:55
Oh yep I'm with you

**terence0083** 02:57
> If the consensus is to let it happen on the weekend, then I can deal with that too. It's not mission-critical so I won't be asking any of our team to give up their Saturday at short notice. I'll still be around to watch over it though, I was partly responsible for the delayed start.
Pushing it out sounds good to me. Should we push it out 72 hours so it doesn't land on certain timezone's Sunday night? 😆

**paulhauner** 02:59
I think 72 hours will be Sunday here haha!

**djrtwo** 02:59
you mean 48 + 72?

**terence0083** 03:00
Yeah 48 + 72 haha

**paulhauner** 03:00
That works for me! I would slightly prefer 48 + 71 + 1 though 😛

**.paulharris** 03:01
this is one of those conversations that doesn't read back too well lol

**terence0083** 03:03
Coindesk headline: “Eth2 core devs delays multi client due to weekend”

**paulhauner** 03:06
Preferable to: "Eth2 core dev's 2yr old neice dissapointed that her uncle isn't carrying her around in a cardboard box making plane noises"

**paulhauner** 03:06
😛

**ajsutton** 03:42
So for altona genesis, currently we don't have any agreed bootnodes so some action still has to be taken before things can work.  That means we do have a chance to push back genesis if we want. So 48 + 72 delay would min GENESIS_DELAY=432000 by my calculations (but I'm not having a good week for unit conversions so you should double check that...).

**ajsutton** 03:42
We should get the last few required validators any moment now I think.

**djrtwo** 03:43
432000 looks right

**ajsutton** 03:48
ok, I think we have Lighthouse, Teku and Prysm ok with the change.  If Afri and Nimbus are ok with it I think it's worth the change.  Would be good to agree some bootnode ENRs at the same time so we can then have everything ready to kick off.

**ajsutton** 03:57
<@557201004060213248> ☝️ for when you wake up.

**paulhauner** 04:17
We can run a bootnode or two, will drop the ENR somewhere once we have it running

**ajsutton** 04:44
hmm, I'm still only at 99% of validators required.  And I *think* all the deposits should have been processed by now.

**zahary.** 06:35
Pushing back `MIN_GENESIS_TIME` would be perfectly fine for us

**donschoe** 08:19
> So likley genesis will be in the middle of night for afri again 😂

😭

**donschoe** 08:20
I'm fine with having the genesis at night tomorrow.

**donschoe** 08:21
If you insist on delaying genesis, that is fine by me, _however_, I'll be offline for two weeks starting on Sunday.

**donschoe** 08:21
So for personal reasons, I would prefer to be able seeing the genesis

**donschoe** 08:22
But yeah, weekend sucks. I understand why you would want to move it.

**donschoe** 08:24
Instead of changing `GENESIS_DELAY` I would suggest setting a new `MIN_GENESIS_TIME`

**ajsutton** 08:30
Unless something has changed since I was last at my computer it may not matter. We haven’t hit the required validator numbers so can just time the remaining required deposits to get genesis when we want.

**ajsutton** 08:30
And yes for testing purposes changing min genesis would be the better test.

**butta** 08:50
http://34.90.150.18/validators/eth1deposits?q=0x8fa35b1fF7320B7B1DC24ef1Bc711F699Dd0623b

**butta** 08:51
<@!361447803194441738> could you check if the deposits from your eth1 address have a valid sig on our explorer?

**butta** 08:52
there are a few with invalid sigs, and we are not sure whether or not the explorer does its job correctly 😛

**paulhauner** 08:52
There should be 128 invalid and 128 valid 🙂

**paulhauner** 08:53
Scrolling through it looks right to me

**butta** 08:53
so the ones that have an `invalid` sig appear as active

**butta** 08:54
and the ones with a `valid` sig appear as deposited hmm

**paulhauner** 08:54
Yeah that doesn’t sound quite right

**nishant0** 08:54
i think something is messed up

**nishant0** 08:54
like 80% of deposits are bad in the explorer

**paulhauner** 08:54
It might be that your node is using the wrong genesis fork version? Or maybe a display error?

**nishant0** 08:54
which probably isn't true

**butta** 09:11
640 validators made it through, right?

**butta** 09:11
around 50% invalid deposits

**butta** 09:11
[attachment: unknown.png]

**donschoe** 10:01
I have two Altona bootnodes setup

```
enr:-LK4QFtV7Pz4reD5a7cpfi1z6yPrZ2I9eMMU5mGQpFXLnLoKZW8TXvVubShzLLpsEj6aayvVO1vFx-MApijD3HLPhlECh2F0dG5ldHOIAAAAAAAAAACEZXRoMpD6etXjAAABIf__________gmlkgnY0gmlwhDMPYfCJc2VjcDI1NmsxoQIerw_qBc9apYfZqo2awiwS930_vvmGnW2psuHsTzrJ8YN0Y3CCIyiDdWRwgiMo
enr:-LK4QPVkFd_MKzdW0219doTZryq40tTe8rwWYO75KDmeZM78fBskGsfCuAww9t8y3u0Q0FlhXOhjE1CWpx3SGbUaU80Ch2F0dG5ldHOIAAAAAAAAAACEZXRoMpD6etXjAAABIf__________gmlkgnY0gmlwhDMPRgeJc2VjcDI1NmsxoQNHu-QfNgzl8VxbMiPgv6wgAljojnqAOrN18tzJMuN8oYN0Y3CCIyiDdWRwgiMo
```

```
/ip4/51.15.97.240/tcp/9000/p2p/16Uiu2HAkwVT363kpFmupwJBH5tkhnaNZPQSY7zANnPGB63ikD1Wp
/ip4/51.15.70.7/tcp/9000/p2p/16Uiu2HAmHV1UA1SBnNK7Ztp8ACQ8DzHwNnR49VDEPBavCU33PtVE
```

**donschoe** 10:01
They are still using the old genesis time though. Did anyone propose a min genesis time yet?

**butta** 11:26
should be correct now 🙂

**butta** 11:57
https://altona.beaconcha.in/validators/eth1deposits

**donschoe** 14:22
What about MIN_GENESIS_TIME of `1593432000`? Which is Monday 12pm UTC (3 days, ~21 hours from now).
[attachment: Screenshot_2020-06-25_next_monday_12pm_utc_in_unix_time_-_Wolfram_Alpha.png]

**treyzania** 14:32
that's pretty neat I didn't know it could do that

**paulhauner** 14:37
These are the values we generated for the current Altona parameters; would be cool to compare with others:

- head_block: `0x8318…ee3b`
- head_state: `0x482b…5fa9`
- genesis time: `1593212589`

**paulhauner** 14:41
If you do check these and they match, please say so (for my own peace of mind :P)

**terence0083** 14:57
> These are the values we generated for the current Altona parameters; would be cool to compare with others:
> 
> - head_block: `0x8318…ee3b`
> - head_state: `0x482b…5fa9`
> - genesis time: `1593212589`
<@!361447803194441738> This aligns with Prysm : )

**paulhauner** 14:57
Music to my ears! 🙏

**djrtwo** 15:00
> What about MIN_GENESIS_TIME of 1593432000?

are you suggesting that plus the original 48 hour delay?

**djrtwo** 15:01
Note, by changing this constant, this will allow more deposits to be included in the genesis state (not a bad thing just a note)

**donschoe** 15:02
Ok, the delay is added to the min genesis time even though we have sufficient amount of deposits?

**donschoe** 15:03
What's the reasoning for that?

**donschoe** 15:04
I was under the assumption that the delay happens between the deposits and the genesis time and the min genesis time is just an additional boundary

**djrtwo** 15:10
min_genesis_time is a misnomer at this point. It is minimum eth1 block timestamp that will be considered for generating the genesis state.

there is always an offset from the actual time that the first eth1 block satisfies the min_genesis_time and min deposits. This offset allows for (1) handling the follow distance safely and (2) allowing for manual intervention if needed

What we currently have (with the current min_genesis_time/min_deposits config) is some time ~9 hours ago. With `GENESIS_DELAY` tuning, we can configure whatever time we want from that point

**djrtwo** 15:10
Or we can push back `MIN_GENESIS_TIME` which would allow for potentially more deposits between now and then. Then once the time is hit, `GENESIS_DELAY` will still be applied

**donschoe** 15:13
Ok

**djrtwo** 15:39
So we can set min_genesis_time to be on saturday, leave the delay the same, and have genesis on monday

or we can work with the current min_genesis_time param (and when deposits were acutally hit) and add the offset to pick a very specific time

**djrtwo** 15:40
How about min_genesis_time as saturday at 12:30pm UTC. That would put the actually genesis time (with a 48 hour offset) at monday 12:30pm UTC. A bit early for the US, good for europe, a bit late for australia (but not quite as late as the eth2 calls)

**terence0083** 15:42
Sounds good to me. More coffee for the west coast people

**djrtwo** 15:42
lol. early for Terence but gives him a really long day to debug 🙃

**djrtwo** 20:09
https://github.com/goerli/altona/pull/21

**djrtwo** 21:19
Can we get a 👍  from nimbus, teku, and lighthouse on that PR? got one from prysm  (thanks <@!363800010518822915>) already

cc: <@!340345049063882753>, <@!449019668296892420>, <@!361447803194441738>

**ajsutton** 22:52
> These are the values we generated for the current Altona parameters; would be cool to compare with others:
> 
> - head_block: `0x8318…ee3b`
> - head_state: `0x482b…5fa9`
> - genesis time: `1593212589`
<@!361447803194441738> Teku also agrees with these (once I realised that the ETH1 node I was using had missed some deposits)


### 2020-06-26

**djrtwo** 02:25
I'm seeing someone from each of the 4 mentioned clients either thumbs-up, approve, or reference the PR from an altona config change PR. I'd say it's a go

thanks everyone! excited for monday 🙂

**paulhauner** 02:26
actually can we push it back an hour, i'm getting a hair cut

**paulhauner** 02:27
(jks don't have any hair)

**terence0083** 02:50
who do I bill for my 4am coffee? ☕

**djrtwo** 03:42
Whats your ens?

**terence0083** 03:49
Haha i was jk. I still got bunch of Affogato the Honduran coffee from devcon.  Next time 😛

**raulj** 03:53
I read that as “whats your ENR” 😅

**djrtwo** 03:55
Both are great pickup lines!

**paulhauner** 03:56
I don't think the ENR one would win you a date with <@557201004060213248> 😛

**djrtwo** 04:00
Whats your multiaddr <@557201004060213248>? You can connect to my protocol 😂

**donschoe** 08:24
😉

**donschoe** 08:24
merged the PR

**donschoe** 08:29
please add your bootnodes to github in case mine fail over the next two weeks

**donschoe** 08:29
https://github.com/goerli/altona/blob/master/altona/bootnodes.txt

**alex.g.t** 08:30
does that make the actial henesis timestamp 1593433800 ?

**donschoe** 08:35
```
latest_eth1_timestamp: 1593050426, genesis_time: 1593261000, genesis_delay: 172800
```

**donschoe** 08:35
Yes, that's how I read it. 1593261000+172800 = 1593433800

**nishant0** 15:56
uh unless I am missing something I dont think that this is true 
https://github.com/goerli/altona/pull/21 
according to this, genesis will occur on saturday not monday 

According to the spec the first valid state on which to carry out genesis is:
```py
is_valid_genesis_state(candidate_state) is True
```

```py
def is_valid_genesis_state(state: BeaconState) -> bool:
    if state.genesis_time < MIN_GENESIS_TIME:
        return False
    if len(get_active_validator_indices(state, GENESIS_EPOCH)) < MIN_GENESIS_ACTIVE_VALIDATOR_COUNT:
        return False
    return True
```

```py
    state = BeaconState(
        genesis_time=eth1_timestamp + GENESIS_DELAY,
        fork=fork,
        eth1_data=Eth1Data(block_hash=eth1_block_hash, deposit_count=len(deposits)),
        latest_block_header=BeaconBlockHeader(body_root=hash_tree_root(BeaconBlockBody())),
        randao_mixes=[eth1_block_hash] * EPOCHS_PER_HISTORICAL_VECTOR,  # Seed RANDAO with Eth1 entropy
    )
```

`        genesis_time=eth1_timestamp + GENESIS_DELAY`

This is how the genesis time is determined, meaning we determine genesis on only the first valid eth1 block at which its `eth1_block_timestamp + genesis_delay` > `min_genesis_time`

So that means genesis will be on saturday...

**philcares** 17:34
I mean if even you guys struggle with determing the correct genesis time, coudnt it be done easier?

**protolambda** 17:35
<@!476250636548308992> `genesis_time=eth1_timestamp + GENESIS_DELAY` is repeated every eth1 block until the candidate state is valid. So the `eth1_timestamp` changes, and should not be stuck to the timestamp where the first blocks were valid. But this also seems like we won't know exact genesis time, until the first eth1 block timestamp after the `MIN_GENESIS_TIME` (1593261000)

**djrtwo** 17:35
nishant is right. I didn't look back at the calculations and made an incorrect assumption

**protolambda** 17:36
Oh I see now, my bad

**djrtwo** 17:36
no, _my_ bad

**protolambda** 17:37
ok, so we've an eth1 block timestamp that slightly affects the genesis time, and a min-genesis-time that accounts for the delay incorrectly.

**nishant0** 17:38
the param `genesis_delay` is confusing in its naming

**nishant0** 17:38
easy solution would be to just make min_genesis_time on monday

**protolambda** 17:39
How we could solve it without modifying client code: anchor at a known eth1 timestamp, by setting the min-genesis-time really low. And then modify the delay to match our Monday time.

**djrtwo** 17:39
https://github.com/goerli/altona/pull/22

**protolambda** 17:39
<@!476250636548308992> that would mostly work, except it will be off a little; the eth1 timestamp on staturday will still affect it then

**djrtwo** 17:39
by like 15s

**protolambda** 17:40
yes, which I hope clients agree on

**djrtwo** 17:40
what do you mean?

**nishant0** 17:40
yeap it should be ok I think

**djrtwo** 17:40
it's based on eth1 timestamp

**nishant0** 17:41
we would have our eth1_ block to trigger genesis on saturday

**protolambda** 17:41
Yes, it should work. But since genesis time was stated earlier to be at that exact monday time, I hope nobody hardcodes it and gets it wrong.

**protolambda** 17:41
E.g. the explorer or eth2stats may have it hardcoded

**djrtwo** 17:41
yes so an eth1_block on saturday would create a valid genesis state for monday

**nishant0** 17:42
If they follow the config, it shouldn't be an issue no ?

**djrtwo** 17:42
I would assume no clients hardcoded it, but yes external tooling might do something weird

**nishant0** 17:42
yeah that is a possibility

**djrtwo** 17:43
damn, sorry again everyone

**protolambda** 17:44
Ok, so we set min genesis time to Monday 1593433800, and it may be up to 15 seconds later, depending on eth1 block on Saturday?

**nishant0** 17:44
yeap, we cant control that

**djrtwo** 17:44
yes, and that's also how min genesis time _always_ works

**protolambda** 17:44
ok, sounds good

**alex.g.t** 20:02
> E.g. the explorer or eth2stats may have it hardcoded
<@203220829473996800>  i ll add/update when we have it, no probs

**alex.g.t** 20:54
enabled altona with the approx timestamp for now <https://eth2stats.io/altona-testnet>

**ajsutton** 22:54
Teku is updated with the new new genesis time.  So much for not having to work Saturday. 😆

**terence0083** 23:06
> Teku is updated with the new new genesis time.  So much for not having to work Saturday. 😆
Prysm updated as well 😅


### 2020-06-27

**benjaminion** 16:47
So, I've got `Initial state root: 0x692e5b2e01a21f46ca232cae86ae29c72e0e0ce18fc528d5de9f2f4b93e43f1f, Genesis block root: 0x980238061b46a5a79ba00f395daded137d529bae944d3ecaf43c0208fc4b9582` Anyone confirm or deny?

**protolambda** 16:49
In progress of setting up my nodes now, will check once I've the first running

**djrtwo** 16:57
https://altona.beaconcha.in/
Is up

**djrtwo** 16:57
And theres a set of vals. Afk so havent checked it as valid

**protolambda** 16:58
https://altona.beaconcha.in/block/0
It doesn't match teku

**terence0083** 16:59
Hm. What node is that? The time looks wrong

**protolambda** 16:59
The time of the block also seems very off. "07/07/52459 6:00:00 PM (in 50439 years) ", something wrong with the explorer maybe?

**terence0083** 16:59
`07/07/52459 9:00:00 AM (in 50439 years)`

**protolambda** 16:59
was about to say, yes it stands out

**terence0083** 17:05
Here is Prysm, it differs from Teku. Looks like we have discrepancy on how clients are handling this delay:

**terence0083** 17:05
Genesis time: 1593433805
Genesis state root: 939d….eec4a
Genesis block root: 9e2ff….31b7a

**benjaminion** 17:15
<@!363800010518822915> our genesis time matches yours, at least: 1593433805. How many validators do you have? We picked up 685 by the looks of it.

**terence0083** 17:18
We also have 685 validators

**protolambda** 17:23
Teku had deposit log ordering issues previously (within the same block the order didn't match, but worked after a restart). Maybe that is the cause, since the other things seem to match? I thought it was resolved by <@!340345049063882753>

**protolambda** 17:24
<@!363800010518822915> can you look up the genesis validators root of prysm? (Sorry, going through some infra changes, not done with deploying mine yet)

**terence0083** 17:32
Here's the genesis validator root: 1b24...f794

**terence0083** 17:38
prysm's genesis state if we want to diff
[attachment: prysm_genesis.ssz]

**protolambda** 17:40
Thanks, will check things like deposit index data

**benjaminion** 17:44
Hmm, looks like <@!203220829473996800> nailed it. Re-ran Teku and get `Initial state root: 0x939d98077986a9f6eccae33614e2da1008a2f300f1aac36bc65ef710550eec4a, Genesis block root: 0x9e2ffe8ab9316e03e45409eaaffab10cf02e1b60e609276113e07240d4a31b7a`, which looks like it matches Prysm now.

**protolambda** 17:45
```
state hash-tree-root: 939d98077986a9f6eccae33614e2da1008a2f300f1aac36bc65ef710550eec4a
genesis latest header root: eade62f0457b2fdf48e7d3fc4b60736688286be7c7a3ac4c9a16a5e0600bd9e4
genesis latest header root (with updated state root): 9e2ffe8ab9316e03e45409eaaffab10cf02e1b60e609276113e07240d4a31b7a
validator reg root: 1b244843b4aa8d14d59a3e397f0a02318eefa229ae68209de78418b2fc07f794
validator count: 685
eth1 data: Eth1Data(Container)
    deposit_root: Root = 0x14ad54cce180f0bc3c31a59c37c38125ab9120b1eae83946de906228a937f249
    deposit_count: uint64 = 1078
    block_hash: SpecialByteVectorView = 0x1b75ab3e138be05eb83d084ac54c4887e9ba6b83fa5c73d8b73a30ffdcd75faa
dep index: 1078
```
Prysm details (from Terence state file)

**protolambda** 17:46
Ok, so the deposit ordering bug in Teku still exists 😦

**protolambda** 17:47
What we found last time: a block with 2 deposits in it were ordered the wrong way around

**protolambda** 17:47
I think we discussed it in the lighthouse discord. I'll look it up

**protolambda** 17:50
<@!573787335796326400> It was prysm discord, here: https://discord.com/channels/476244492043812875/619926417970429962/721131137216282754

**benjaminion** 17:59
Thanks <@203220829473996800> - I've raised an issue. At least all is well when run post facto.

**terence0083** 18:09
> Hmm, looks like <@!203220829473996800> nailed it. Re-ran Teku and get `Initial state root: 0x939d98077986a9f6eccae33614e2da1008a2f300f1aac36bc65ef710550eec4a, Genesis block root: 0x9e2ffe8ab9316e03e45409eaaffab10cf02e1b60e609276113e07240d4a31b7a`, which looks like it matches Prysm now.
Sweet! Glad to hear we are on the same page 🙂

**butta** 21:37
> The time of the block also seems very off. "07/07/52459 6:00:00 PM (in 50439 years) ", something wrong with the explorer maybe?
<@203220829473996800>  we set a random time because we didnt have a genesistime yet

**butta** 21:37
so please ignore the time for now 😅

**protolambda** 21:38
Genesis time should be set in stone now, it's `1593433805`

**protolambda** 21:40
Hmm, looks like my lighthouse node is still on the old incorrect time. Fixing that now

**prestonvanloon** 21:49
We're planning to cut a new release tomorrow with Altona support and encourage users to try it out. Current release candidate is commit a9bbbae19abac0c3c8cf7c4213b949172f97cf57. Only two commits in master since that RC, but if anyone is running Prysm and has an issue we need to cherry pick. Please let me know by 00:00 UTC June 29. Thanks and happy genesis launch!

**paulhauner** 22:13
> Genesis time: 1593433805
> Genesis state root: 939d….eec4a
> Genesis block root: 9e2ff….31b7a
<@!363800010518822915> Lightouse also gets the same roots 🎉


### 2020-06-28

**ajsutton** 01:08
I'm not getting any response from Afri's Altona bootnodes (with either teku or rumor).  Can someone confirm?

**ajsutton** 01:22
I've got a Teku running at  `enr:-KG4QLkU_qJgdh-DhT5HtONGvuqwbbW99piCe27Bpk8oO_hvC0qEYgOSpmVfZ-8iJgW71HO23ajEFCNOCvEaqpcIXiUDhGV0aDKQ_co5sAAAASH__________4JpZIJ2NIJpcIQDE_KiiXNlY3AyNTZrMaEDbBoq33b6SAUh96EJZWNYOqYwjm78pVviDreLfK-aeUKDdGNwgiMog3VkcIIjKA` which can be used as a bootnode but it doesn't know about anyone else yet because the official bootnodes are offline...

**protolambda** 01:24
I'll try in a bit 👍

**protolambda** 01:33
Can't connect to bootnodes with Rumor either. But can connect to yours

**protolambda** 01:34
I'll try add your node to start my nodes with, see if they peer

**ajsutton** 01:40
I have 16Uiu2HAmK4VhJZUEscfMDd2D8JCNBRhDMMa4o3owx9YPafA999rM as a peer now.

**nishant0** 01:41
that would be me 🙂

**protolambda** 01:41
my lighthouse node didn't peer yet

**nishant0** 01:44
although for some reason teku keeps on reseting streams whenever I send in metadata requests

**protolambda** 01:47
In  peerstore data I see my lighthouse node disconnected from your Teku, I'll try and find the logs

**nishant0** 01:47
i wonder if its because lighthouse was using yamux

**nishant0** 01:48
we have had issues with lighthouse when using yamux, and have had to use mplex instead when performing the initial handshake

**ajsutton** 01:49
Teku only supports mplex - we don't have any yamux yet.

**nishant0** 01:49
ah k

**protolambda** 01:49
```
Jun 28 01:37:39.653 TRCE Async task completed                    task: libp2p
Jun 28 01:37:39.654 DEBG Peer not known at dialed address        error: Pending connection: Transport error: Timeout has been reached, address: /ip4/3.19.242.162/tcp/9000, service: libp2p
```

**protolambda** 01:50
from Lighthouse connecting to <@!340345049063882753>

**ajsutton** 01:50
Interesting.  The port is definitely open I wonder what it timed out on exactly.

**protolambda** 01:51
I'll enable trace and try again, weird

**ajsutton** 01:54
My equivalent of the cardboard box and making plane noises is about to kick in so I'll probably disappear soon.  I think I have all day Monday my timezone before genesis time is actually reached to keep playing though.

**protolambda** 01:54
Hmm, was already in trace, and that's all I got (except for logs adding it to peerstore etc.)

**protolambda** 01:57
And reputation is still 50, no other data such as libp2p id or status. Just a quick disconnect

**ajsutton** 01:59
I had 2 libp2p connections for a while there but only one made it through the verification that it's on the same chain (which I think pre-genesis should just be STATUS message).

**protolambda** 02:02
2nd is probably my Rumor node. Tried connecting twice (with different libp2p identities). Both worked, but got disconnected after ipfs ID protocol stream was open. Was assuming it didn't like my protocols (not on gossip or anything)

**nishant0** 02:03
i got a new teku peer

**ajsutton** 02:03
Got three peers fully connected now:
  "16Uiu2HAmDgfBFuSJSV7pbh6FbqmNk7bjTgfpJ9ECymgS1tSnPJSj",
  "16Uiu2HAmK4VhJZUEscfMDd2D8JCNBRhDMMa4o3owx9YPafA999rM",
  "16Uiu2HAmMTyTbRxVV8pATcYd9jL6NMTq6vRri2ZwJBgnRr7wJ9rW"

**nishant0** 02:03
```
16Uiu2HAmMTyTbRxVV8pATcYd9jL6NMTq6vRri2ZwJBgnRr7wJ9rW
```

**nishant0** 02:06
got this peer
```
16Uiu2HAkysmtg4FyUjwE5uUW7WXXNxcUDDaZgqfxVdUQxmFkCY2q
```
but then disconnected

**protolambda** 02:06
yay, my 2 teku peers got each 2 peers via adrian

**protolambda** 02:09
Teku Paris connected to: "16Uiu2HAmK4VhJZUEscfMDd2D8JCNBRhDMMa4o3owx9YPafA999rM","16Uiu2HAmKvyXP7YTcKfyKHfssLVQDKbCSEMSnf6RnAbwynuBmkE5"

**protolambda** 02:09
Teku Sydney connected to: "16Uiu2HAmK4VhJZUEscfMDd2D8JCNBRhDMMa4o3owx9YPafA999rM","16Uiu2HAmKvyXP7YTcKfyKHfssLVQDKbCSEMSnf6RnAbwynuBmkE5"

**protolambda** 02:10
Sydney = 16Uiu2HAmDgfBFuSJSV7pbh6FbqmNk7bjTgfpJ9ECymgS1tSnPJSj

**protolambda** 02:11
Paris = 16Uiu2HAmMTyTbRxVV8pATcYd9jL6NMTq6vRri2ZwJBgnRr7wJ9rW

**protolambda** 02:14
restarting a teku node to try and get my lighthouse node in the other way around

**protolambda** 02:17
Hmm, interesting, my Teku node got a new peer id after restart. That shouldn't happen

**protolambda** 02:19
Maybe lost somewhere outside of the datadir (only thing persisted)

**protolambda** 02:25
Is someone running a peer on GCP? I got a failed connection attempt from a Google IP

**protolambda** 02:29
`Jun 28 01:40:50.126 DEBG Failed to dial address                  attempts_remaining: 0, error: Pending connection: Transport error: select error: Protocol negotiation failed., address: /ip4/  (snip)  /tcp/13000, peer_id: 16Uiu2HAmK4VhJZUEscfMDd2D8JCNBRhDMMa4o3owx9YPafA999rM, service: libp2p`
<@!476250636548308992> My lighthouse node managed to get on discv5, but fails to get peers. And this is what it says about your incoming connection attempt (prysm port 13000 and singapore = you?)

**nishant0** 02:30
yeap that is me

**nishant0** 02:30
are you using yamux ?

**nishant0** 02:31
we have had issues with yamux on lighthouse

**protolambda** 02:31
not sure, running v0.12 branch of lighthouse

**nishant0** 02:35
what is your lighthouse peer id ?

**protolambda** 02:36
1 sec, just got my prysm nodes peered with teku

**protolambda** 02:37
lighthouse (in US east) `16Uiu2HAkzfEgc3N3UTnefiw1Htt5H96jBBVDSWMCTqESuBU13MNQ`

**nishant0** 02:37
ty

**protolambda** 02:38
Lighthouse enr:  ```
enr:-LK4QLkbbq7xuRa_EnWd_kc0TkQk0pd0B0cZYR5LvBsncFQBDyPbGdy8d24TzRVeK7ZWwM5_2EcSJK223f8TYUOQYfwBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpD9yjmwAAABIf__________gmlkgnY0gmlwhAPsjtOJc2VjcDI1NmsxoQJNw_aZgWXl2SstD--WAjooGudjWLjEbbCIddJuEPxzWYN0Y3CCIyiDdWRwgiMo
```

**nishant0** 03:17
ah

**nishant0** 03:17
your lighthouse node is only running noise

**nishant0** 03:17
https://github.com/libp2p/rust-libp2p/issues/1631

**nishant0** 03:17
we can only use secio for now, because of the above ^

**nishant0** 03:18
cc <@!491624610215886849>

**nishant0** 03:18
I have disabled noise in Prysm nodes for now as its incompatible with lighthouse

**protolambda** 03:20
yep, just figured out the same with Adrian

**protolambda** 03:20
Added noise to rumor to test as well: https://github.com/protolambda/rumor/pull/2

**protolambda** 03:21
But getting an error while connecting to lighthouse

**protolambda** 03:21
It works with Teku though

**nishant0** 03:21
yeap, rust-libp2p expects and also reads for an extra length prefix when sending protobuf encoded payload, so the handshake always fails

**agemanning** 03:22
Has the noise spec changed again? Which is the correct behaviour?

**nishant0** 03:24
from what I understand rust-libp2p diverges from the spec

**agemanning** 03:24
The 12.1 spec has removed interop and so we've removed secio. If we diverge from the spec, we will update and support the spec noise for altona

**agemanning** 03:25
I'll look into this today

**nishant0** 03:25
ok great, thank you

**nishant0** 03:25
let me know when its fixed and I can give it a try again

**agemanning** 03:25
But it means if we want to talk with prysm, prysm must also support noise

**nishant0** 03:25
yeap I can make noise the default too

**agemanning** 03:26
Cool I'll ping you once I've looked into it. Won't be able to check for a few hours

**superphiz** 17:12
I don't know if y'all have other plans to watch the launch, but I've set up a 35 minute remo call that will start 15 minutes before launch: https://live.remo.co/e/altona-testnet-launch-viewing

**arnetheduck** 19:22
when are bootnodes coming up? https://github.com/eth2-clients/eth2-testnets/blob/master/shared/altona/bootstrap_nodes.txt lists a few but they seem down?

**protolambda** 19:31
I'll share my enrs. Have prysm/teku/lighthouse running and peered. And soon Nimbus, after Zah completes the deposit processing refactor 🙂

**protolambda** 19:43
<@!449019668296892420> Here's a lighthouse node: ```enr:-LK4QHe52XPPrcv6-MvcmN5GqDe_sgCwo24n_2hedlfwD_oxNt7cXL3tXJ7h9aYv6CTS1C_H2G2_dkeqm_LBO9nrpiYBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpD9yjmwAAABIf__________gmlkgnY0gmlwhANzD9uJc2VjcDI1NmsxoQJX7zMnRU3szfGfS8MAIfPaQKOBpu3sBVTXf4Qq0b_m-4N0Y3CCIyiDdWRwgiMo```

**protolambda** 19:44
I'm reconfiguring/restarting teku and prysm at the moment, will share those later

**arnetheduck** 20:19
ok - I managed to peer with something at least 😉 time to start printing enr->libp2p peer id mappings

**protolambda** 20:20
Are you going on eth2stats?

**protolambda** 20:21
-

**protolambda** 20:22
And here's prysm: ```enr:-LK4QA2AsnWWbJSsSgP6BIE4U0jjrLB5Ae3I_-hszf0eCxnxLkuyBZkOXI__a7jnEG6wZKUjmYsE36qV1HjDTaort3QBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpD9yjmwAAABIf__________gmlkgnY0gmlwhBLmhrCJc2VjcDI1NmsxoQNlU7gT0HUvpLA41n-P5GrCgjwMwtG02YsRRO0lAmpmBYN0Y3CCIyiDdWRwgiMo```

**protolambda** 20:24
Also, maybe the bootnodes of Afri are unreachable due to a difference in peer-id? Teku does not persist the p2p private key (although it has some manual options, but not as easy).

**djrtwo** 21:22
Just getting back to my computer after about 24 hours afk... y'all have been busy 😅

**djrtwo** 21:22
As people get their nodes setup, would be useful to connect to https://eth2stats.io/altona-testnet so we can get a better view into what's going on

**djrtwo** 21:23
***Quick Poll: Do you have your team's genesis vals up and running on a node and to the best of your knowledge are connected and ready to go? (react with your teams emoji if True)***

**djrtwo** 21:24
[also turns out a Monday genesis is just as bad as a weekend genesis..]

**ajsutton** 21:29
Yeah turns out the time the genesis event occurs is also a busy period.  I think we have half our Teku validators up and ready.  We're sharing responsibilities to spread the experience of supporting nodes through genesis around the team.  I'll make sure the last ones are ready in the next few hours (their owner is NY timezone so won't have much time in the morning)


### 2020-06-29

**protolambda** 02:08
Running and validating on 4 clients now 🎉

**protolambda** 02:25
Added more enrs to the bootnodes list in testnet repo, enrs of each client. Should be good to go for launch

**nishant0** 02:26
nice, we will also add in a few altona specific bootnodes

**paulhauner** 07:26
This adds the SigP/Lighthouse bootnodes:

https://github.com/eth2-clients/eth2-testnets/pull/16

**paulhauner** 07:27
Anyone can feel free to merge it

**kudeta** 10:16
Can interested observers/fans participate?

**nishant0** 10:21
Sure you can <@!543809401123897352> 🙂

**agemanning** 10:43
github's down and I can't merge PR's 😓 , did someone tell microsoft we were launching a testnet?

**kudeta** 10:45
Its back up 🙂

**agemanning** 10:45
I'm still struggling and this doesn't look promising: https://www.githubstatus.com/

**kudeta** 10:46
Disregard that only every other request is working lol.

**protolambda** 10:52
<@!476250636548308992> the prysm ENR you added to the bootnodes does not have the correct next fork-version.

**nishant0** 11:12
ah that was setup using the default mainnet config, I can get it fixed later

**superphiz** 11:46
Just a reminder that I'm hosting a launch viewing on remo.co. It will start in about 30 minutes (815 EST) and it requires an email confirmation, so best to sign up a bit early. https://live.remo.co/e/altona-testnet-launch-viewing

**butta** 12:18
`12m46s until chain genesis genesisTime=2020-06-29 14:30:05 +0200 CEST genesisValidators=685`

**nishant0** 12:31
first block received
```
[2020-06-29 20:30:17]  INFO blockchain: Starting next epoch epoch=0 finalizedEpoch=0 justifiedEpoch=0 previousJustifiedEpoch=0
[2020-06-29 20:30:17]  INFO blockchain: Validator registry information activeValidators=685 averageBalance=32.00000 ETH totalValidators=685
[2020-06-29 20:30:17]  INFO blockchain: Synced new block block=0x2549b9ea... epoch=0 finalizedEpoch=0 finalizedRoot=0x9e2ffe8a... slot=1
[2020-06-29 20:30:17]  INFO blockchain: Finished applying state transition attestations=1 attesterSlashings=0 deposits=0 proposerSlashings=0 voluntaryExits=0
```

**alex.g.t** 12:36
sooooooooooooo non eventful 😛

**p_bitfly** 12:36
our prysm nodes are not finding any peers

**p_bitfly** 12:36
using nodes from `https://github.com/eth2-clients/eth2-testnets/blob/49b371b0b434d25d36b3c7c04c99e4d9a8df907d/shared/altona/bootstrap_nodes.txt`

**paulhauner** 12:36
also getting blocks on our end

**terence0083** 12:37
<@!471975503859810316> pull latest master, we had config changes from last night for adding more boot nodes

**p_bitfly** 12:37
we are using the latest docker images

**p_bitfly** 12:39
and added bootnodes manually

**nishant0** 12:39
can you try without those bootnodes

**nishant0** 12:39
its already included in the config internally

**p_bitfly** 12:46
removing the network key helped

**p_bitfly** 12:46
the node is finding peers now

**nishant0** 12:46
ok great, nice

**nishant0** 12:47
anyone know who proposed a block at slot 64 ?
```
[2020-06-29 20:43:20] ERROR sync: Could not process block from slot 64: could not process block: could not execute state transition: could not process block in slot 64: could not process block header: signature did not verify
```
i got a sig verify error there

**butta** 12:48
altona launch > spaceX launch

**p_bitfly** 12:50
and we are live: https://altona.beaconcha.in/

**tersec** 12:56
`{"lvl":"DBG","ts":"2020-06-29 14:55:41+02:00","msg":"Finalized with rule 12","topics":"consens","tid":103934,"file":"state_transition_epoch.nim:237","cat":"finalization","checkpoint":"(epoch: 2, root: \"04e951bd\")","current_epoch":3,"pcs":"process_justification_and_finalization"}`

**paulhauner** 13:00
85% balance participation in last epoch

**djrtwo** 13:01
wooo

**djrtwo** 13:01
did afri get in genesis vals? could be his offline if so

**nishant0** 13:01
does anyone know who is running the validator index range from 139 - 200 ?

**nishant0** 13:02
it seems like they are producing bad blocks

**nishant0** 13:03
I have observed a few blocks with bad signatures coming from 
https://altona.beaconcha.in/validator/200#blocks
https://altona.beaconcha.in/validator/139#blocks

**paulhauner** 13:04
doesn't seem to be us

**arnetheduck** 13:04
yep - seen those signature issues both with blocks and attestations

**mratsim** 13:04
Noticed those aggregate signatures as well

**paulhauner** 13:05
our validators are up in the 500's range

**paulhauner** 13:06
400-500s it seems

**tersec** 13:06
Likewise regarding the signatures. I've seen ~100 total invalid signatures so far

**nishant0** 13:07
yeah it looks like a config issue

**terence0083** 13:09
> 400-500s it seems
prysm validators are 279-404ish

**paulhauner** 13:09
oh yeah cool, we were right after you

**paulhauner** 13:09
neighbouroonies

**paulhauner** 13:12
well, ggwp everyone! 🎉 it's bedtime for us aussies, don't break it before we wake up 😛

**protolambda** 13:14
Looks like some of those validators are mine. Running prysm. Hmm

**nishant0** 13:15
which image are you running ?

**protolambda** 13:15
just the latest, but from a day or so ago. Thought I passed in altona config correctly. It went through deposits etc. I think I misconfigured the validator side

**nishant0** 13:16
ah you need to also run with ```--altona``` for the validator

**protolambda** 13:17
it's updating and restarting validator now, with altona flag. Thanks

**protolambda** 13:19
should be good now

**nishant0** 13:20
seems like its fixed
https://altona.beaconcha.in/validator/200#attestations, the validator has a valid attestation now

**protolambda** 13:21
Restarting beacon nodes now too, just to be sure.

**ppf.** 13:22
you can now search for graffiti or eth1-addresses in the dashboard and add all found validators with 1 click: https://altona.beaconcha.in/dashboard

**ppf.** 13:23
the teku-dashboard: https://altona.beaconcha.in/dashboard?validators=13,33,36,40,51,65,74,78,80,82,87,88,97,100,112,115,122,123

**arnetheduck** 13:28
nice one!

**wschwab** 14:03
Do I need to make a new deposit if I'm migrating from Witti to Altona? I assume yes, but figured I'd double check.

**wschwab** 14:03
I fired up a Lighthouse validator without depositing, and I'm getting `INFO Awaiting activation`, but no errors.

**benjaminion** 14:06
<@!601063305070772244>  Yes, a new deposit is required. The contract address is different.

**wschwab** 14:06
Got it. I take it the address is in the Altona repo?

**wschwab** 14:07
Yup - 0x16e82D77882A663454Ef92806b7DeCa1D394810f

**benjaminion** 14:07
Yes, but clients are probably set up with it. Teku defaults to Altona now, or you can use the `--network=altona` flag. Idk about LH.

**protolambda** 14:12
The latest lighthouse client should default to Altona. But if you still have an old beaconchain database, or old witti validators, then those could be incorrectly detected. For Altona, you need new validators. And if you're running with new validators, activation may take a while, an eth1 link has to be made in Altona first (estimate a few hours from now, for more exact estimate we need to check eth1 voting progress)

**protolambda** 14:12
<@601063305070772244>

**mratsim** 14:56
Let the games begin: https://altona.beaconcha.in/validator/563#blocks

**djrtwo** 14:58
double proposal on purpose?

**mratsim** 15:00
it seems like a Nimbus node :p

**djrtwo** 15:00
quack

**djrtwo** 15:00
proto got the finder's fee

**djrtwo** 15:00
he's the richest validator now

**arnetheduck** 15:04
eh we're just testing that the slashers are doing their work correctly by giving the same validator keys to two nodes

**butta** 15:05
arnetheduck *quack* , nice one 😄

**protolambda** 15:13
My nimbus nodes are quacking too, but have lower validator index range (and securely controlled node assignments, <:harold:614285453201506328> )

**handelaar2** 15:52
> eh we're just testing that the slashers are doing their work correctly by giving the same validator keys to two nodes
<@!449019668296892420> No escape
[attachment: 2020-06-29_17-52-09.png]

**protolambda** 15:55
~~Thank you~~ Dankjewel <@!219523277163331586>, my proposer was lucky to mine your slashing!

**handelaar2** 15:58
<@!203220829473996800> Graag gedaan!


### 2020-06-30

**djrtwo** 02:10
1200+ vals now and activation queue is 9 hours long

**djrtwo** 02:11
Something like 900 vals active now

**paulhauner** 02:11
96% participation a couple of epochs ago

**terence0083** 02:18
nearly perfect liveness so far!
[attachment: Screen_Shot_2020-06-29_at_7.18.08_PM.png]

**djrtwo** 02:18
Nice! We were cruising at 96+ for a bit earlier today. Not sure what that drop was

**superphiz** 13:39
I'm interested in sharing the altona launch video publicly, can you all share your personal approval/disapproval? I imagined sharing it on the ethstaker YouTube, but I'm open to alternatives (I'm not trying to get views, just trying to share the experience)

https://youtu.be/3apiaM5g6jY

**tobiwo** 14:04
<@!97774605351010304> I'm always getting an DataTables warning at the Eth2-Deposits site (https://altona.beaconcha.in/validators/eth2deposits). Is this a bug? Am I the only one?

**butta** 14:04
thx

**butta** 14:05
bug, on it

**arnetheduck** 14:06
<@!97774605351010304>  one more thing - the validator-search-by-graffiti is a great feature but I'm getting a bit random results from it - ie it says there are 100 validators with `quack` but when I add them, I get like.. 20

**butta** 14:06
cc <@!514429265001971732>

**tobiwo** 14:06
> thx
<@!97774605351010304> No stress man

**butta** 14:08
<@!449019668296892420>
[attachment: unknown.png]

**butta** 14:08
it's capped to 100 validators

**arnetheduck** 14:08
yes - that's the one - when I press it, I get a list of 20 validators actualy added

**butta** 14:09
oh lol k thx

**arnetheduck** 14:09
13 right now

**arnetheduck** 14:09
[attachment: Screenshot_from_2020-06-30_16-09-14.png]

**butta** 14:10
yeah same results, something's off 🕵🏽

**phil.eth** 14:15
Maybe its an coincidence but my lighthouse validators and teku validators started producing invalid attestations about 15mins ago.
LH:
``` 
Jun 30 16:00:21.026 CRIT Published attestation was invalid       type: unaggregated, slot: 7651, committee_index: 0, message: Invalid local attestation. Error: InvalidTarget { attestation: 0x652ba008138d8b1cc1852c1401e608a2123bd60995e2878215d2aa37daa7d630, local: 0xf9e3bd6d73cf6f7dbec50fd0e3eacf855e0bd1a40d2fdd87b38d5697e7460f4b } Detail: unaggregated attestation 0 was unable to be added to fork choice, service: attestation
Jun 30 16:00:23.001 INFO All validators active                   slot: 7651, epoch: 239, total_validators: 2, active_validators: 2, proposers: 0, service: notifier
Jun 30 16:00:25.001 CRIT Error during attestation routine        slot: 7651, committee_index: 0, error: "Failed to produce an aggregate attestation: DidNotSucceed { status: 404, body: \"No matching aggregate attestation for slot Slot(7651) is known in slot Ok(Slot(7651))\" }", service: attestation
```
Teku:
```
15:59:45.216 ERROR - Validator   *** Produced invalid attestation for slot 7648 with expected validator index: 72 and actual validator index: 1266 . Invalid reason: Signature is invalid```

**nishant0** 14:16
participation has been flaky the last few hours
https://altona.beaconcha.in/charts/participation_rate

**nishant0** 14:16
wonder if its correlated

**phil.eth** 14:17
Nimbus and Prysm are fine for me. Nimbus is missing an attestation from time to time but there are no errors shown.

**butta** 14:43
<@!449019668296892420> should work now, try again with quack

**benjaminion** 14:44
<@!311126836371259402> re Teku - we have seen this, but very rarely. We are investigating... https://github.com/PegaSysEng/teku/issues/2179

**arnetheduck** 14:44
<@!97774605351010304> fantastic, works - >100 quackers in there

**arnetheduck** 14:46
<@!97774605351010304> there's one more thing I was wondering about - if I look at https://altona.beaconcha.in/dashboard?validators=128, it says 9 blocks proposed and 0 missed - but when I enter https://altona.beaconcha.in/validator/128#blocks I see 2 missed blocks

**arnetheduck** 14:47
likewise for https://altona.beaconcha.in/validator/1040#blocks - one of the blocks is orphaned, but it doesn't show up as either missed or proposed in https://altona.beaconcha.in/dashboard?validators=1040

**butta** 14:52
interesting

**butta** 14:52
we just merged a new feature and caused a few minor bugs , thanks <@!449019668296892420>

**phil.eth** 14:52
<@!573787335796326400> Does teku log by default? If so, where are they stored?

**butta** 14:54
in other news , we now display the current state of the validator
[attachment: unknown.png]

**benjaminion** 15:05
<@311126836371259402> standard logs are in `~/.local/share/teku/logs` on linux (maybe the same on MacOS). You can change the log-level on the fly via the API, see https://pegasyseng.github.io/teku/#tag/Admin

**Deleted User** 15:51
I think I found a usability bug with `altona.beaconcha.in`: if I open an URL such as this:
```
https://altona.beaconcha.in/dashboard?validators=128
```
and then I open a URL such as this in a separate tab:
```
https://altona.beaconcha.in/dashboard?validators=142
```
Then the URL of the first tab changes to `142` as well - state is shared between the 2 tabs in the browser

**Deleted User** 15:51
not sure if previously reported though

**protolambda** 15:51
That's not a bug, that's a feature 🙈

**Deleted User** 15:52
wat : |   ==> why, how ))

**protolambda** 15:52
It remembers your dashboard, it's intended for users revisiting it

**Deleted User** 15:52
so everything is a tradeoff in life... it's surprising behavior - it could remember the last opened URL, but changing the urls of the other active tabs is not common UX

**protolambda** 15:53
Yea, I also like bookmarks with data better for looking up the validators. Still a neat dashboard

**phil.eth** 16:10
<@!573787335796326400> thanks, I shared the log in the github issue.

**superphiz** 17:56
Reddit post of the video of the Altona launch: https://www.reddit.com/r/ethstaker/comments/hisbnk/heres_a_youtube_video_of_the_ethereum_2_phase_0/

**kudeta** 19:17
prysm based docker-compose setup should anyone find useful. Runs eth1-goerli, prysm-beacon, prysm-valid and eth2stats.

**kudeta** 19:17
[attachment: docker-compose.yaml]

**kudeta** 19:20
I mount everything in /mnt/data (a separate SDD). You need to set an env variable: 
export EXTERNAL_IP=$(curl -s ident.me)

**phil.eth** 20:28
my nimbus validator are now also started missing attestations. prysm is the only implementation doing fine.

**phil.eth** 20:30
unfortunately I am not getting any errors shown on nimbus. Going to restart my teku, LH and nimbus nodes/vc

**dryajov** 20:30
there appear to be issues with gossipsub in nim-libp2p, we're working on resolving them

**dryajov** 20:31
<@!311126836371259402> how long did it take to start missing attestations, btw?

**phil.eth** 20:35
well a few hours to missing aprox 1/3, and 3h ago it fall behind so that it missed all of them

**dryajov** 20:36
interesting, so it degraded to the point it couldn't catch up anymore?

**dryajov** 20:36
btw, if you have those logs, it would be super helpful 😉

**dryajov** 20:37
if you ran it with `make altona`, they would go under `build/data/shared_altona_0/`

**mratsim** 20:41
What happened with finalized block CCBBB43F6D28E6D4EBFC26F5CEB3B11DBEF8DF4991B20150208C6DEA5EAEE4EC, Was there a split?
[attachment: unknown.png]

**phil.eth** 20:48
<@!453997683431178243> I have a log but it is 164mb large

**dryajov** 20:48
ssh/ftp? 🙂

**dryajov** 20:49
if you have it publicly available, but if it is too much of hassle, no worries 🙂

**.paulharris** 21:49
https://altona.beaconcha.in/validators/leaderboard not sure if anyone has mentioned the '1 year' calculation being the same as the 31 days calculation and 7 day calculation

**jgm** 21:54
It's past income, not a projection.  So because the chain has only been running for a few days those values will be the same.

**.paulharris** 22:52
ah right, so once we're up for 32 days it'll be more interesting 🙂


### 2020-07-01

**tobiwo** 06:18
> bug, on it
<@!97774605351010304> Good morning, the bug is fixed but it now appears when I try to search a validator pubkey 😉 . Error message is:
`DataTables warning: table id=deposits - Ajax error. For more information about this error, please see http://datatables.net/tn/7`

**butta** 06:39
thx

**arnetheduck** 06:47
<@!311126836371259402> fwiw, log files compress to almost nothing with xz 😉

**butta** 07:17
<@!710132892197453824>  fixed , <@!449019668296892420> dashboard issue fixed

**arnetheduck** 07:18
great stuff, thanks!

**butta** 07:37
<https://altona.beaconcha.in/charts/network_liveness>
[attachment: firefox_2020-07-01_09-37-16.png]

**butta** 07:37
😍

**nishant0** 07:39
also participation is at 90% and pretty stable
https://altona.beaconcha.in/charts/participation_rate

**arnetheduck** 10:54
not sure who created this block, but we found a bug because of it, so thank you 🙂 :
```
{"lvl":"INF","ts":"2020-07-01 05:40:22+02:00","msg":"Block resolved","topics":"clearance","tid":228956,"file":"clearance.nim:91","blck":{"slot":11749,"proposer_index":230,"parent_root":"f72fa28f","state_root":"84dca369","proposer_slashings_len":0,"attester_slashings_len":0,"attestations_len":0,"deposits_len":0,"voluntary_exits_len":0},"blockRoot":"9f9b7212","cat":"filtering","heads":2,"justifiedHead":"e0b61254:8096","pcs":"block_resolution"}
```
notably, the parent is from 4000 slots earlier:
```
nbc20200630182956.log:{"lvl":"INF","ts":"2020-06-30 18:39:58+02:00","msg":"Block resolved","topics":"clearance","tid":13260,"file":"clearance.nim:91","blck":{"slot":8128,"proposer_index":92,"parent_root":"f0b90a0f","state_root":"be2b5092","proposer_slashings_len":0,"attester_slashings_len":0,"attestations_len":5,"deposits_len":0,"voluntary_exits_len":0},"blockRoot":"f72fa28f","cat":"filtering","heads":1,"justifiedHead":"e0b61254:8096","pcs":"block_resolution"}

```
here's the peer:
```
{"lvl":"DBG","ts":"2020-07-01 04:34:36+02:00","msg":"Peer connected","topics":"sync","tid":228956,"file":"sync_protocol.nim:225","ourStatus":{"forkDigest":"fdca39b0","finalizedRoot":"b81c0920","finalizedEpoch":354,"headRoot":"89cef1fe","headSlot":11422},"peer":"16Uiu2HAm7ukQsQ3Vx9ButibFzQ6eCJBnDDpe6QEMtfQKpXetexYq","theirStatus":{"forkDigest":"fdca39b0","finalizedRoot":"ccbbb43f","finalizedEpoch":252,"headRoot":"f72fa28f","headSlot":8128}}
```

**djrtwo** 13:57
what was the bug <@!449019668296892420>  (other than maybe dos-ing you)

**arnetheduck** 14:01
the block was in the expected slot range `[finalized_check_point.epoch.start_slot, wallClock)`, and had a parent that was part of the canonical chain, passed state validation, had the expected proposer etc - but we were missing a check that the block was no longer viable because the chain had moved on to a newer finalization checkpoint - this caused our fork choice to freak out (as it should)

**djrtwo** 14:13
nice 👍


### 2020-07-03

**roninkaizen** 00:39
👍

**philcares** 10:20
How´s altona testnet doin? https://altona.beaconcha.in/ showed all slots as "orphaned" for about 10 minutes

**butta** 11:09
not sure if it was a network issue or not, but explorer is working again <@!707707212184944702>

**butta** 11:12
happened at this block if i remember correctly @ epoch 884
https://altona.beaconcha.in/blocks?q=28288

**butta** 11:19
same proposer, different graffiti <-- might be an issue in our db

**butta** 11:20
<@!584920944762552346>  are you running the same validator on Teku & prysm?

**superphiz** 12:13
<@97774605351010304>  no, no duplicate validators and I'm only running lighthouse and prysm.

**superphiz** 12:38
Something weird  - my prysm validator gave this error for a future slot three hours ago. (Prysm was built the day before Altona launch)
`Jul 03 04:41:32 staking-green validator[95923]: time="2020-07-03 04:41:32" level=error msg="Could not request attestation to sign at slot" error="rpc error: code = InvalidArgument desc = Attestation request must be within current or previous epoch" prefix=validator pubKey=0x9061dcdd23bd slot=29157`

**superphiz** 12:39
https://altona.beaconcha.in/validator/664#blocks As butta mentioned, validator 664 shows slot 28288 from teku, but this is my validator and I don't have a teku node.

**butta** 12:40
> <https://altona.beaconcha.in/validator/664#blocks> As butta mentioned, validator 664 shows slot 28288 from teku, but this is my validator and I don't have a teku node.
Two blocks at the same slot has confused the db on our end, we'll need to dig in deeper
just wanted to make sure its not a network related issue

**superphiz** 12:40
Same with validator 663,.

**superphiz** 12:58
I wish i could provide beacon node logs for whatever happened but i don't have them.

**djrtwo** 14:31
anyone know what happened with the reported network liveness here?
[attachment: Screen_Shot_2020-07-03_at_8.31.13_AM.jpg]

**philcares** 18:58
> anyone know what happened with the reported network liveness here?
Maybe the same problem we talked about before? <@!291925846556540928> <@!97774605351010304>

**butta** 18:59
not an issue in our db from what i have been told

**djrtwo** 19:15
https://altona.beaconcha.in/epoch/881
looks like it might be a block explorer/api bug. most blocks were produced during that epoch, and many attestations (with correct target) were included

**djrtwo** 19:20
yeah, just checked my lighthouse node and it's reporting 89.68% correct target participation for epoch 881

**prestonvanloon** 19:27
Prysm reports
```json
{
  "epoch": "881",
  "finalized": true,
  "participation": {
    "globalParticipationRate": 0.8858132,
    "votedEther": "40960000000000",
    "eligibleEther": "46240000000000"
  }
}
```

**djrtwo** 19:29
funny that the percentage voting is slightly off in the calculations from prysm to lighthouse _but_ at least they agree there was a lot of activity

**djrtwo** 19:29
what doe `votedEther` mean? managed to get a vote on chain at all (so at least correct source), or is it target or head?

**prestonvanloon** 19:32
I believe voted ether means the amount of eligible ETH where their assigned attestations were included on chain

**djrtwo** 19:32
gotcha

**prestonvanloon** 19:32
so that rate is votedEther/eligibleEther

**prestonvanloon** 19:32
i think anyway, <@!363800010518822915> knows more about it

**djrtwo** 19:33
right

I'm seeing the following for epoch 882 (so previous here is 881)
```
{
  "current_epoch_active_gwei": 46240000000000,
  "previous_epoch_active_gwei": 46240000000000,
  "current_epoch_attesting_gwei": 37952000000000,
  "current_epoch_target_attesting_gwei": 37952000000000,
  "previous_epoch_attesting_gwei": 41472000000000,
  "previous_epoch_target_attesting_gwei": 41472000000000,
  "previous_epoch_head_attesting_gwei": 41408000000000
}
```

**prestonvanloon** 19:33
also i think votedEther is may be gwei so that isn't a great property name on our end

**prestonvanloon** 19:40
```json
{
  "epoch": "882",
  "finalized": true,
  "participation": {
    "globalParticipationRate": 0.86020756,
    "votedEther": "39776000000000",
    "eligibleEther": "46240000000000"
  }
}
```
882 ^

**butta** 19:47
<https://altona.beaconcha.in/charts/network_liveness>

**butta** 19:48
epoch 857

**butta** 19:50
```{
    "epoch": "857",
    "finalized": true,
    "participation": {
        "globalParticipationRate": 0.901360631,
        "votedEther": "568160000000000",
        "eligibleEther": "630336000000000"
    }
}```

**djrtwo** 19:50
same, my local node says plenty vote percentage on the epochs around 857

**djrtwo** 19:50
https://altona.beaconcha.in/epoch/857

**djrtwo** 19:50
and the explorer says similarly

**djrtwo** 19:51
whereas explorer says 1ETH voted in  https://altona.beaconcha.in/epoch/881

**butta** 19:51
yeah weird why the network liveness spiked

**butta** 19:52
we'll look into it on monday, at least it's explorer related

**djrtwo** 19:53
thanks <@!97774605351010304> !

(killer job by the way. I'm using beaconcha.in many times daily 🙂 )

**butta** 19:54
all <@!514429265001971732> and <@!577788234810130432> 😄 
i just come up with the ideas 😅

**butta** 19:54
music to our ears tho, i bet we'll sleep well tonight

**prestonvanloon** 23:18
happy 1000 epochs


### 2020-07-06

**halfinney.** 05:11
Hi Everyone, what is the current target for starting the official large scale multi client testnet? It's been almost a week now since Altona has started

**arnetheduck** 05:47
let us break this one properly before moving on to the next


### 2020-07-07

**paulhauner** 00:47
I think we've lost finalization

**ajsutton** 00:48
Yep, looks that way.

**nishant0** 00:49
https://altona.beaconcha.in/charts/participation_rate

**prestonvanloon** 00:49
<@!363800010518822915> your nodes are getting orphaned

**prestonvanloon** 00:49
maybe chain split with prysm?

**nishant0** 00:49
that might be the case, let me check my node

**paulhauner** 00:50
My LH node: `slot: 54100, block: 0xcc33…e764`

**nishant0** 00:50
I am getting a lot of blocks with bad signatures

**paulhauner** 00:51
> I am getting a lot of blocks with bad signatures
<@!476250636548308992> I'm also seeing some

**nishant0** 00:51
seems like we are on the same chain then

**nishant0** 00:51
I was also at that head

**ajsutton** 00:52
Yep Teku agrees with that head too, and got a few block rejections for invalid signatures.

**nishant0** 00:53
I got a bad block from 
https://altona.beaconcha.in/validator/211#blocks

**nishant0** 00:53
at slot 54093

**nishant0** 00:53
cc <@!203220829473996800> , any ideas ?

**ajsutton** 00:53
We recently fixed a duties scheduling issue which could cause that.

**ajsutton** 00:53
Given it went in just before the holiday weekend in the US a lot of nodes won't have updated.

**protolambda** 00:53
Hmm, interesting, looking

**protolambda** 00:55
Yea, don't think I'm running that Teku update yet

**nishant0** 00:55
ah k, that might explain it

**paulhauner** 00:55
We just justified

**terence0083** 00:55
I had an internet outage for 10 mins. My nodes have been online for the last epoch. We should see finalization in the next 2 epochs

**protolambda** 00:55
My Paris Teku node also has low peer count, may be related

**nishant0** 00:55
ok great, seems short lived then

**ajsutton** 00:56
There's some fixes gone in this morning to help Teku do better with peers.  We've got more work coming in that area as well.

**protolambda** 00:56
Will update my Teku nodes, thanks <@340345049063882753>

**djrtwo** 01:25
So relatively sure it was teku? And a fix in place? 

Any way to tell from protos logs if the issue you suspect wss it <@340345049063882753>?

**ajsutton** 01:29
My understanding was that <@!363800010518822915> 's nodes went offline due to a network outage which caused the drop in participation and lost finalization.  The invalid blocks are a little hard to pin down but precisely fit the issue we fixed with incorrectly calculating duties.  We could try verifying the signature against each validator pubkey to see which one actually signed it but it does match the behaviour (and invalid blocks have been floating around for a while)

**ajsutton** 01:30
Unfortunately there isn't a definitive log message to identify the bad block produced case - there is for attestation which we think we've fixed and are keeping an eye on - it's not particularly common but when it happens you tend to get a batch of them throughout an epoch.

**ajsutton** 01:31
https://www.symphonious.net/2020/07/06/exploring-ethereum-2-the-curious-case-of-the-invisible-fork/ has some detail on what was going wrong.

**degen_mooner** 01:32
Hey guys not sure if this is the place or time to ask but when how will I be able to become a validator alomst at my 32 eth

**degen_mooner** 01:35
Or maybe someone can point me in the direction I've been searching eth website im not a developer or programmer just a regular ol guy deeply interested in the eth space

**terence0083** 01:40
Correct. Since I'm running 250 validators (~13% of the network), a brief outage from me can cause finality issue. My network was down for about 10 mins : )

**djrtwo** 01:43
Whale

**degen_mooner** 01:51
Ok whatever if your referring to me in not a damn whale bro im in plumbing if eth the least u can do is point people to help them become apart of your community

**djrtwo** 01:52
Was referring to <@363800010518822915>! He has a high percentage of stake on a _testnet_ (no value). Just a joke

**djrtwo** 01:53
Altona is the current testnet. There are 4 clients on it so if you want to get involved, you can run testnet validators with one of those

There will be a larger testnet launched in the next few weeks

**djrtwo** 01:53
Still a lot of work to do but if these go well, we'll be eyeballing a production launch following the next testnet or two

**degen_mooner** 01:53
Ok well im sorry not hip with your lingo I just wanted to see how I can get more hands on

**djrtwo** 01:54
https://altona.beaconcha.in/

**djrtwo** 01:54
Check out the testnet there

**djrtwo** 01:54
I think it was just a misunderstanding given the sequence of messages. Again, my apologies

**degen_mooner** 01:56
Yeah i thought something I said made u think I was phishing for answers lol im really not that tech savvy but I want to support the cause thank u guys and I really appreciate everyone in the room for everything u guys stand for 🙌🙏

**djrtwo** 01:57
The 4 clients on the testnet are
Teku
Prysm
Lighthouse
Nimbus

Give one (or two) a shot!

**degen_mooner** 02:00
Im really not that savvy bro but ill give it a shot im at 25 eth right now soin a couple more days I'll buy the remaining more on the dip its going up right now I have alot of questions but im not sure where to ask them the eth website doesn't make it exactly easy to ask these non tech savvy questions

**djrtwo** 02:00
Each team has a discord and newbie channels there to help you get started

**protolambda** 02:06
Discord links can be found in a pinned message in the <#598292067260825641> channel

**degen_mooner** 02:08
Ok cool ill keep searching thank u and just a side note I don't think its so much people don't understand the tech or want to support but more the average person cannot figure out how to even set up a wallet 🤣 lol i hope this gets more user friendly as time progresses

**agemanning** 02:17
Who is a running a "eth2-node-scraper"? 
Some new updates to lighthouse is going to kick this thing because it doesn't support most RPC protocols.

**sky.cactus** 02:18
<@710305370337312769> ETH2 is only on testnets, where your mainnet ETH that you can buy on exchanges won't be useful.  Also, while I do support users of all skill levels getting involved, be aware that this is an early stage test network and things likely will not be smooth.

**nishant0** 02:23
I think that would be <@604062686623432740> running the node scraper

**agemanning** 02:24
ok, cool thanks <@!476250636548308992>

**degen_mooner** 02:25
<@301186049323958275> hi but after the mainnet launches ill be able to use that eth I bought on exchanges towards eth 2.0 by becoming a validator?

**sky.cactus** 02:30
@marcos99#1085 Yes.

**superphiz** 02:46
Hey <@710305370337312769> , feel free to check out https://reddit.com/r/ethstaker, we spend a lot of time chatting about "getting started" kinds of stuff.

**degen_mooner** 02:50
Ok thank u guys I appreciate it I'll check it out im glad I got a direction now lol

**jonny.derp** 03:57
> Who is a running a "eth2-node-scraper"? 
> Some new updates to lighthouse is going to kick this thing because it doesn't support most RPC protocols.
<@498009160982724610> 

Is that the agent string? fwiw, it's not mine; however, the update is something I need to take a look at.  

I'm curious, do u plan on disconnecting if a peer doesn't support BlockByRange and BlockByRoot?

**arnetheduck** 05:39
<@!498009160982724610> hm having gossip-only support is nice though, for passive ecosystem listeners

**agemanning** 05:47
We (currently) allow peers that don't use BlocksByRange and BlocksByRoot. 

I agree that having gossip-only is nice. Potentially we can allow that. I'm finding in the testnets that there are quite a few peers. Often when we connect to new nodes they already have too many peers. 
If the number of peers we connect to is limited, a slot in the connected peer pool is somewhat a valuable resource. From a client perspective, a peer that supports RPC would be more valuable than one that supports gossip only (greater stability for staying head). 
Without too much thought, I'd imagine that gossip-only peers would often be disconnected in favour or non-gossip-only peers.

**protolambda** 05:49
As lighthouse improves to kick bad peers, I'll improve Rumor to stay on the net, crawl, without working too much extra. Good to create some competition towards more network hardening

**agemanning** 05:50
ahah yeah, `if client == proto { kick } `

**protolambda** 05:55
Lol, should I copy the lighthouse user agent and protocol version? You'll need better detection than that ;)

**agemanning** 05:57
😉

**arnetheduck** 06:13
well - that's a bit the question - are they necessarily bad? ie if they're giving valuable gossip, they're strengthening the network

**arnetheduck** 06:13
otoh, hard to validate gossip unless you have a full block database

**jonny.derp** 12:28
> We (currently) allow peers that don't use BlocksByRange and BlocksByRoot. 
> 
> I agree that having gossip-only is nice. Potentially we can allow that. I'm finding in the testnets that there are quite a few peers. Often when we connect to new nodes they already have too many peers. 
> If the number of peers we connect to is limited, a slot in the connected peer pool is somewhat a valuable resource. From a client perspective, a peer that supports RPC would be more valuable than one that supports gossip only (greater stability for staying head). 
> Without too much thought, I'd imagine that gossip-only peers would often be disconnected in favour or non-gossip-only peers.
<@498009160982724610>

I'm not seeing that many true Altona peers.  A lot of peers on eth2stats are reporting almost 100 peers. I'm wondering if they are counting dead connections or peers on the wrong testnet.

**jonny.derp** 12:29
> otoh, hard to validate gossip unless you have a full block database
<@449019668296892420> 

How's that going to work for light clients then?


### 2020-07-08

**agemanning** 02:34
<@!604062686623432740> - Yeah it seems the count might be out in lighthouse. Have updated a chunk of logic and am testing the new logic

**jonny.derp** 03:11
Fwiw it looks like all the clients seem to have elevated peer counts.  One interesting thing to note is that Prysm & teku (I believe) will disconnect if I have the wrong fork-digest so that makes me think it has nothing to with fork-digest.  <@498009160982724610> ... Random question does the lighthouse peerdb count always match your discv5 service connected peers count?

**djrtwo** 03:12
Altona isnt finalizing

**djrtwo** 03:12
Havent investigated at all

**ajsutton** 03:13
Participation is down - it just justified though.

**ajsutton** 03:13
and finalized.

**djrtwo** 03:13
[attachment: Screenshot_20200707-211313_Chrome.jpg]

**djrtwo** 03:14
Participation rate has been steadily dropping. Might just people just disinterested along with needing to update their clients

Wonder if crashes or running out of mem have dropped off our hobbyist group

**nishant0** 03:15
It looks like a large amount of validators have been added, but those users havent kept their node and validator online

**djrtwo** 03:15
Testnet eth isnt scarce enough 🤣

**nishant0** 03:15
haha

**paulhauner** 03:16
We've had some issues over the last 12 hrs, might be related..

**djrtwo** 03:16
Finality coming in and out is fine for this testnet. Just hard to tell if its a symptom of deeper issues or not

**djrtwo** 03:16
Rightt

**paulhauner** 03:16
Not our nodes, but reports of other nodes.

**djrtwo** 03:16
I can toss you some logs if you still need them

**djrtwo** 03:16
Have a node that has the issue but no vals on that node

**ajsutton** 03:17
Is anyone tracking overall network health metrics like inclusion rate for published attestations, how well gossip is working etc?

**ajsutton** 03:18
Not exactly sure what I'm looking for but there seems to be a lot of things that could be explained by users not running nodes but could also be gossip losing attestations in certain cases or just being more laggy than we expected.

**ajsutton** 03:19
Or any number of other subtle things.

**djrtwo** 03:20
right
<@!203220829473996800>'s e2db (indexed db for altona) would be a wealth of info. Don't think anyone has had a chance to do any data analysis on it, but he'll share credentials if anyone wants to take a stab at it

**ajsutton** 03:23
That could be quite useful actually.  Validator 1268 was missing a lot of attestations and is now doing a lot better since switching from wifi to ethernet cable (could be coincidence).  The attestations were definitely being sent, but I'm not sure if they were attesting to the wrong block or just didn't get included in blocks somehow.

**djrtwo** 03:24
I imagine (hope) he's asleep. Drop <@!203220829473996800> a DM if you or anyone on your team want to dig in

**ajsutton** 03:25
Thanks will do.

**agemanning** 03:52
<@!604062686623432740> - Discv5 doesn't really have a peer count. Its UDP and peers come and go quite rapidly. We cap the number of sessions that get established to 1000. But these are just handshakes and nodes from all networks in the DHT will add to this. 
Our PeerDb are tcp connections with nodes are are live and active.

**jonny.derp** 03:57
> <@!604062686623432740> - Discv5 doesn't really have a peer count. Its UDP and peers come and go quite rapidly. We cap the number of sessions that get established to 1000. But these are just handshakes and nodes from all networks in the DHT will add to this. 
> Our PeerDb are tcp connections with nodes are are live and active.
<@498009160982724610> 

Ok ya. Makes sense hearing you explain it.  I  was thinking of your connected_peers() method in discv5 and (incorrectly) wondering if that peer count was being reported.

https://github.com/sigp/discv5/blob/a653fc1a3bade8ed96bff152e73ee5beb64daf86/src/discv5.rs#L255

**nishant0** 03:59
For us our peer count will show the current active and live peers, so they should be accurate. Is there any reason you think the numbers are inflated ?

**nishant0** 03:59
<@!604062686623432740>

**agemanning** 03:59
Oh yeah. I had that there as a useful tool to see which peers are active in the local routing table. 
Again those peers can be on any network and are unfiltered. We don't report this in lighthouse in any form

**jonny.derp** 04:04
> For us our peer count will show the current active and live peers, so they should be accurate. Is there any reason you think the numbers are inflated ?
<@476250636548308992> 

Ya I've crawled Altona a couple of times in the past day or so and found a lot of enrs that I couldn't contact.  At one point something like 54 peers, but only 25 were contactable.  I only let the crawler run for 5 or 10 minutes, but if there are really nodes with 243 peers...I should be finding a lot more, a lot faster.

**jonny.derp** 04:05
Also, I am unable to connect to the default bootstrap enrs in the Altona repo.  Has anyone else had this problem?

**nishant0** 04:06
I think a few of the bootnodes are down

**nishant0** 04:07
You can try the other bootnodes here:
https://github.com/eth2-clients/eth2-testnets/blob/master/shared/altona/bootstrap_nodes.txt

**jonny.derp** 04:07
> I think a few of the bootnodes are down
<@476250636548308992> 

Yikes...well that's not going to help people trying to join the network

**nishant0** 04:08
the main bootnodes in the altona repo are down, so we have had to use the other bootnodes from Client teams

**nishant0** 04:08
which seems to be running fine for now

**jonny.derp** 04:08
Lol...I had no idea. Thanks for letting me know

**nishant0** 04:09
no prob, anytime

**nishant0** 04:09
I think you should be able to find much more peers through the crawler now

**jonny.derp** 04:10
> I think you should be able to find much more peers through the crawler now
<@476250636548308992> 

Ya def worth another shot. 🤞

**benjaminion** 08:05
> I only let the crawler run for 5 or 10 minutes
<@!604062686623432740> fwiw, last time I restarted my Teku, it took 12 hours to get up to 75 peers, climbing pretty steadily. But it's been chugging along happily with 70-80 peers for 5 days now (those are the lower and upper bounds I'm using here to spare my bandwidth).

**butta** 08:43
finality issues 😦

**arnetheduck** 08:58
I'm running nodes with outgoing connections only - nets me ~30 peers

**djrtwo** 13:19
Nothing like a good inactivity leak

**jonny.derp** 13:58
> I'm running nodes with outgoing connections only - nets me ~30 peers
<@449019668296892420> 

How long have your nodes been up?  Just curious

**arnetheduck** 14:04
I restart them every few hours

**nishant0** 14:59
we are currently at 35 epochs from finality

**nishant0** 14:59
https://altona.beaconcha.in/charts/participation_rate

**nishant0** 14:59
participation is now below 60%

**nishant0** 15:00
seems like the majority of missed blocks/atts are new joiners

**djrtwo** 15:00
Participation rate has still been dropping. Hopefully not a death spiral (non finality making nodes miss more atts/blocks)

**djrtwo** 15:01
Eth2stats metrics dont really imply that

**nishant0** 15:03
unfortunately it will be prolonged as long as those who deposited do not run their nodes

**nishant0** 15:03
from what I can see all the genesis validators seems to be attesting/proposing fine

**terence0083** 15:09
Seeing some inactive validators from this range. cc: <@!361447803194441738>
[attachment: Screen_Shot_2020-07-08_at_8.08.27_AM.png]

**terence0083** 15:12
And quite a few more after index: 533, they are the "quack" ones <@!449019668296892420>

**ppf.** 15:13
quack-validators: https://altona.beaconcha.in/dashboard?validators=113,128,129,142,146,148,149,167,183,184,188,218,229,237,257,258,259,260,261,262,263,264,265,266,267,268,269,270,271,272,273,274,275,276,277,290,328,396,533,534,535,536,537,538,539,540,541,542,543,544,545,546,547,548,549,550,551,552,553,554,555,556,557,558,559,560,561,562,563,564,565,566,567,568,569,570,571,572,573,574,575,576,577,578,579,580,581,582,583,584,585,586,587,588,589,590,591,592,593,594 lots of red

**ppf.** 15:17
but it looks like all validators have problems to attest

**djrtwo** 15:17
not sure the quackers (nimbus) have been through an inactivity leak on testnet before. might be some issues popping up in there

**djrtwo** 15:17
but I know they've also had intermittent attestation issues regardless

**dryajov** 15:18
yes, we've some issues with gossip that we're resolving, but I haven't seen this many red before

**dryajov** 15:18
our issues also pop up after a while of running, and we do restart our nodes rather frequently, every 6h on our infra

**phil.eth** 17:22
my nimbus node was killed due to OOM and teku's ram utilization went up to 6GB. Lighthouse and prsym are doing perfectly fine for me.

**djrtwo** 18:20
Yeah, thought OOMs might happen. Half death spiral

**protolambda** 19:32
https://twitter.com/protolambda/status/1280947676327133184

**raulj** 19:33
It's been really hard to have people not use the funds for Altona, despite warnings that they should be meant for Onyx. Lots of users just want to be on the cutting-edge, but we are in now in contact with the individual and trying to work out a solution

**djrtwo** 19:34
Not a huge deal and hard to prevent with small testnets  and free testnet eth

Glad yall are in touch!

**arnetheduck** 19:35
fwiw it was probably not the finalization delay that caused nimbus oom - but I'd be curious to see how much memory it was using at the time, and what the uptime was

**terence0083** 19:36
It's all good tests end of the day. It means that we (the responsible ones) need to launch more validators to balance them out 😛

**djrtwo** 19:38
I am curious to hear the issue this user ran into. Just offline? Nodes crashed? Issues getting keys setup?

**protolambda** 19:39
<@!363800010518822915> we can try, but part of the 1000 validators are not activated yet. With the little margin we have to reach 2/3 staking power, those will get in, and then completely stall the testnet until the leak

**prestonvanloon** 19:39
They are experiencing a bug with Prysm and DAppNode with alpha.13. There is a fix in alpha.14, which was delayed. We're building the release now and should be available in 30 mins or so

**prestonvanloon** 19:40
I'm not 100% sure what the issue was, <@!476250636548308992> might know

**prestonvanloon** 19:40
It isn't clear why this person sent 1000 deposits without verifying their setup. We funded them thinking they were going to add 1000 deposits to Onyx

**prestonvanloon** 20:18
Alpha.14 is live. DAppNode should pick it up soon. We'll prepare a post mortem for this later today and share here. Expect another update shortly...

**prestonvanloon** 20:25
DAppNode release failed, in contact with DAppNode maintaner <@!437235496071069698>

**djrtwo** 21:05
Thanks for the updates <@399309815517544451>

**prestonvanloon** 21:17
Yep, just waiting on a manual release from Edu

**eduadiez** 21:28
I just published a new release, DAppNode users can update it manually or wait 24hours if they’ve auto-updates for the package enabled

**prestonvanloon** 21:29
Thanks so much, Edu! They are manually updating it now

**eduadiez** 21:29
Thanks for the heads up <@399309815517544451> !

**ryg9705** 21:42
Can we calculate how long it will take for enough validators to be ejected so that Altona starts finalizing again?

**prestonvanloon** 21:42
2 weeks

**ryg9705** 21:45
Good bye that time my dev boards will be done compiling all the clients. I want to try running validators on more exotic architectures eg. NetBSD/ARM, OpenBSD etc.

**prestonvanloon** 23:03
Update: user claims alpha.14 didn’t fix their issue. We still don’t know what their issue is because the only shared it privately with one person on the team who is asleep right now. They claim to be still syncing and the issue is after sync. They have sent me their keystore.

The options are:
- wait and see
- run the validator for them (could end up getting slashed)
- wait until their active validators are eligible for voluntary exit 
- produce slashable conditions for all of their active validators

**prestonvanloon** 23:03
Depending on urgency, we can choose from the above

**ajsutton** 23:05
The point of a testnet is to see what breaks.  We've got a lot of fixes that have gone into Teku to improve our handling of non-finalization which we've backported and tested on Witti but it's actually quite useful to have more users test it out.  I've already put up a PR to tune one setting.

**ajsutton** 23:06
So I wouldn't panic about it - take the time you need to work through the issue with them so Prysm gets whatever fixes wind up being required.  Probably worth getting them to exit a bunch of validators once it's working though so they don't own the whole network.  Or we all register a heap more validators and ramp up the size of Altona.

**nishant0** 23:09
<@399309815517544451> i shared the correct solution with them, so just waiting for them to apply it

**prestonvanloon** 23:40
I think they have signed off for the night


### 2020-07-09

**prestonvanloon** 00:41
We're going with option 2 to resolve this issue quickly. Expect to finalize soon...

**terence0083** 00:59
we just finalized! 🙌

**terence0083** 01:00
great job everyone on surviving this one 😆

**agemanning** 06:34
We're tracking some interesting behaviour on gossipsub. I'm wondering if those using 1.1 have any metrics or data on how their peers are being scored. Like are there a lot of peers being scored poorly or ejected from the mesh on altona?

**nishant0** 06:35
we havent enabled peer scoring so far on our end

**agemanning** 06:35
oh ok cool. Thats good to know

**agemanning** 06:35
thanks

**nishant0** 06:35
what are you seeing right now in lighthouse ?

**dryajov** 06:36
we did start having issues with gossip partway through the day

**dryajov** 06:36
what sort of issues are you running into <@!498009160982724610> ?

**agemanning** 06:36
Not entirely sure its not internal. Sometimes published attestations on subnets aren't being propagated

**agemanning** 06:37
We'll be doing some more digging. Just curious if 1.1 scoring was in play, which could effect things

**dryajov** 06:37
might be unrelated, but I haven't been able to publish an attestation for about 4-5h now...

**agemanning** 06:38
oh right? Lack of peers or just no propagation?

**agemanning** 06:38
We are seeing invalid attestations floating around and we don't propagate them. Could be related

**dryajov** 06:38
no propagation it seems, but need to do more digging, just came back and looking

**nishant0** 06:38
interesting

**nishant0** 06:39
was this also before finality was resolved ?

**dryajov** 06:39
looks like that, but it never recovered after it... but preliminary right now, digging

**agemanning** 06:40
Yeah, we've been seeing a few invalid attestations. Didn't chase them up, had more serious issues to chase 🙂

**agemanning** 06:41
Will report back after some more investigation. Thanks guys!

**ajsutton** 06:50
I’ve seen at least one case of a valid, correct attestation that I know was published and never got included in a block. I’ve been suspicious that there are gossip issues but not sure how to investigate - I know the local node sent it just not sure what the other peers did after that.

**ajsutton** 06:52
And I don’t believe teku has enabled peer scoring in libp2p either. <@425567222635954178> would be able to confirm that.

**tobiwo** 10:45
Is there a good explanation how the delay for activating a validator works? I read in the specs that there e.g. is a constant which is conducted while proving for getting into the queue and getting activated but to be honest, I don't get it with that FAR_FUTURE_EPOCH. From just reading the specs it doesn't make sense to me since 2**64-1 would be a pretty big epoch 😉 . Is the whole process described somewhere. Couldn't find it.

**paulhauner** 10:46
There’s one in the FAQ of Lighthouse docs, that might help?

**tobiwo** 10:46
Will check it. Thanks Paul

**protolambda** 10:51
Copy pasting an older answer from the previous Witti testnet channel:


There are different stages, in the following order:
1. You deposit. Minimum 1 ETH, but need 32 ETH deposited before you can really start to participate.
2. An "Eth1Data" that references your deposit is mature enough to get voted for by proposers. This takes 1024 eth1 blocks. As a safety precaution to avoid eth1 forks.
3. Half of the proposers in a voting period vote for the same data, a root that allows the beacon chain to trust your deposit. This takes 512 to 1024 beacon chain slots. Or worse, if eth1 voters disagree during a full voting period (1024 slots).
4. A churn in deposit processing is applied, to not have crazy large blocks when there are lots of deposits. Only 16 deposits at a time are processed per block. Normally not an issue, but if you make mass-deposits, or if there are lots of people, then it may slow things down a little.
5. Your first deposit creates a validator slot (if it's valid). Once you accumulate 32 ETH worth of deposits, you become "eligible". This accumulation may happen in multiple deposits, but generally you deposit 32 ETH in one go.
6. Eligibility generally means that you get to be activated once the starting epoch of your eligibility is finalized. If many validators are eligible, they will be activated in a FIFO queue (first come, first serve). A churn-rate is applied to not activate too many at a time (consensus security measure). This generally means that queued validators are activated in groups of 4 (the minimum churn limit). Once there are `(2**16)*5=327680` or more active validators, more may be activated at a time (testnets are too small for this)
7. Once dequeued, you are activated, and can participate after 1+4 = 5 more epochs of waiting.

**tobiwo** 10:54
> <@!203220829473996800> & <@!361447803194441738> Perfect. That's what I was looking for!! Thanks guys.

**butta** 13:38
https://i.imgur.com/V5VoIse.gif

**butta** 13:39
tag your validators, can help with finding bugs. The feature is new so might be buggy 😅

**poojaranjan** 14:42
Is there a problem with finality in Altona?

**poojaranjan** 14:42
[attachment: Screen_Shot_2020-07-09_at_10.42.12_AM.png]

**terence0083** 14:44
My validators (256) are currently offline, I'm testing a few things. Not sure if that has brought us down to below 66%

**terence0083** 14:44
They will be up in 30 mins

**poojaranjan** 14:45
okay!

**poojaranjan** 14:47
Also noticed a spike, not sure if this is an error on explorer.

**poojaranjan** 14:47
[attachment: Screen_Shot_2020-07-09_at_10.45.37_AM.png]

**nishant0** 14:52
looks like a explorer error to me

**poojaranjan** 14:58
Okay thanks, I'll inform the team.

**torfbolt** 16:02
Is there already a public deployment of the deposit launchpad somewhere for altona?

**ralexstokes** 16:14
i'm assuming the multiaddrs in this file correspond to the encoded ENRs in the file?

**ralexstokes** 16:14
https://github.com/goerli/altona/blob/master/altona/bootnodes.txt

**ralexstokes** 16:14
also -- it seems that the bootnodes are not reachable -- does anyone have any info on this?

**nishant0** 16:15
<@!539495253418180618> the main bootnodes are down, you can try the ones here:
https://github.com/eth2-clients/eth2-testnets/blob/master/shared/altona/bootstrap_nodes.txt

**ralexstokes** 16:15
thanks! <@!476250636548308992>

**ralexstokes** 16:15
cc <@!544924614703185930>

**grant42** 16:16
👍


### 2020-07-10

**handelaar2** 06:15
What's happening? Where is everybody?
[attachment: 2020-07-10_08-14-25.png]

**nishant0** 06:15
eth2stats went down I think

**nishant0** 06:16
its back up now though

**nishant0** 06:16
so anyone running a eth2stats client will have to restart it

**justinleroux** 15:30
I didn't restart and I'm back up on there - seeing 51/51 nodes.


### 2020-07-17

**torfbolt** 10:40
Altona seems to be running quite smoothly. Is there some list of open points/preconditions that remain before the next testnet?

**torfbolt** 10:41
Something similar to the github issue for Altona?

**donschoe** 12:55
Technically, I don't think there is anything missing for a public testnet launch

**donschoe** 12:56
It's just a couple of operational things that needs to be done I believe.

**donschoe** 12:56
I expect that we can start working on that next week

**djrtwo** 13:13
I'm in conversation with client teams. There is a little bit of stability work going on and other than that the blocker is some UX things (trying to make key management as close to mainnet as possible)

I expect we announce a date monday/tuesday

**collin.myersobolnetwork** 13:20
🌊🏄‍♂️

**superphiz** 13:33
Just a heads up that the cat is out of the bag: https://www.reddit.com/r/ethfinance/comments/hsqjyq/daily_general_discussion_july_17_2020/fycv699

**djrtwo** 13:33
lol
I know I'm on a public forum. It's okay

**donschoe** 14:26
🐈👜

**donschoe** 16:18
I published the altona client metrics: https://ethresear.ch/t/ethereum-2-0-client-metrics-07-2020/7699

**protolambda** 16:22
<@!557201004060213248> Although not as stable yet, Lodestar made some good progress. I'm currently syncing it on Altona, on my 4 year old laptop. Customized to have BLS enabled during sync, eth2stats support, and a few other minor changes. Getting about 5 slots/second (And after BLS optimization, would estimate 10-20  slots/second). Maybe worth benchmarking next?

**djrtwo** 16:23
Great progress everyone :)

**donschoe** 16:26
Yes, great progress. I'll do another one for sure. All teams said they have optimizations in the pipeline, so it's worth repeating it or even make it a regular thing.


### 2020-07-21

**dankrad.eth** 22:26
We did have a substantial number of slashings on Altona: https://altona.beaconcha.in/validators/slashings

**dankrad.eth** 22:27
I wonder if these were analyzed? Are they all related to user error (starting to clients?) or were there some client bugs?

**djrtwo** 22:28
There was an accidental whale that joined. I believe most are his and purposeful

**dankrad.eth** 22:28
One nice thing for the next testnet might be to automatically open a github issue for each slashed validator, to streamline validation

**djrtwo** 22:28
oh wait not the recent ones

**prestonvanloon** 22:28
many of the recent ones have been writing "nimbus" in graffiti

**djrtwo** 22:28
the attestation slashings in the ~2000 val index range were that whale

**djrtwo** 22:29
recent ones are are low indices. Def a client team

**djrtwo** 22:29
<@!570268431522201601> <@!553610810652622860> do you know whats going on here?

**dankrad.eth** 22:29
anyone tracking those down?

**djrtwo** 22:29
we are now 🙂

**dankrad.eth** 22:29
🙂

**djrtwo** 22:30
<@!399309815517544451> we had many ~9 days ago that were in the ~900 range. Was that the accidental whale as well?

**prestonvanloon** 22:30
the whale was in the 2000s

**djrtwo** 22:30
no thats p2p.org

**djrtwo** 22:31
anyone have a contact with them?

**protolambda** 22:31
Nimbus does something fun: if you run both a VC and a BN with default settings, it loads validators into both. Not sure if they also run double, but it's risky


### 2020-07-22

**zahary.** 05:26
We haven't been in contact with that whale yet, but what makes you say that this was probably purposeful?

**djrtwo** 12:04
<@553610810652622860> for nimbus, I'm concerned about the vals that were slashed most recently. They have quack and nimbus version as their graffiti and are in the genesis range

**djrtwo** 12:05
See most recent slashing here

https://altona.beaconcha.in/validators/slashings

**protolambda** 12:06
Hmm, I think some of those are mine actually, I'll check the logs

**djrtwo** 12:06
Some are def "quackers"

**protolambda** 12:07
that's hardcoded into every nimbus. Checking logs now. Think I got assignments right, but might be a restart that messed things up

**zahary.** 12:14
I think these are Proto's indeed. The validator ids of the ones that we run ourselves are in the 550-650 range

**protolambda** 12:16
Ok, checked the assignments, everything in the 128-256 range is mine, and the slashings are all on my nimbus-0 node (the one running no VC, just BN).

**protolambda** 12:17
No double validators involved as far as I am aware. Some bad restart with repeated attestations I think

**protolambda** 12:17
Or hmm, not a restart, the slashings are spread out. Checking slashing attestation slots now

**zahary.** 12:17
This may have resulted from our missing persistent database for slashing protection

**protolambda** 12:18
slashed attestations are also very different

**protolambda** 12:19
so not a restart

**protolambda** 12:19
Maybe some reorg caused it to vote double?

**zahary.** 12:22
Were these nodes constantly online? I see that their block proposing activity is rather sporadic

**protolambda** 12:23
They had trouble staying online, at least until 6 days ago, then I updated the docker image

**protolambda** 12:23
And re-synced the whole chain

**protolambda** 12:23
Maybe that caused problems too?

**zahary.** 12:24
I guess it's possible if they had a somewhat confused worldview regarding the state

**protolambda** 12:24
Nimbus 0 = my singpore node on eth2stats

**protolambda** 12:24
I think it's stuck in some other weird state now, it's not reporting to sync

**protolambda** 12:26
I'll DM you, might be user error, or something else


### 2020-07-24

**ralexstokes** 20:37
have we already deprecated altona net?

**ralexstokes** 20:37
looks like 23 epochs since finality

**jgm** 20:44
Looks like someone abandoned a lot of validators; participation rate down to ~40%

**prestonvanloon** 20:45
Maybe it will be a nice test of finality related ejection

**terence0083** 20:54
Looks like eric connor. He runs 1000 validators and hasn't proposed a block in 2 hours

**prestonvanloon** 21:32
Should we ask Eric to exit his validators or do we want to see finality related ejections?

**terence0083** 21:40
Finality rejection will take weeks though... I'm not sure we'll be able to observe it given Medella is on the horizon. He either can log back in or exit. I'm more interested and worried if he has ran into any prysm bugs. I believe he was using Prysm...

**prestonvanloon** 21:40
btw i'm chatting with him now and he'll turn them back on if needed

**prestonvanloon** 21:41
not a bug, this was desired behavior

**terence0083** 21:41
Cool. Yeah. he probably should turn them back on. He runs like 22% of the network 🐳

**prestonvanloon** 21:41
ok cool, i'll relay thanks


### 2020-07-25

**donschoe** 09:57
> Finality rejection will take weeks though... 
I raised that on Witti because people dropped off the network quicker than it would eject stale validators. Even after the 5-6 weeks of running the network, not a single validator that never attested since genesis was ejected.

So, to emphasize my question again, is this desired behaviour that it takes so long? I believe a validator that is never online for 4 consecutive weeks should be booted right away disregarding whatever it's balance is. the current algorithm is _way too slow_ and it might cause issue if many people fail to fullfill their duties ...

**benjaminion** 10:20
Quick observations. Tracking validator last-seen would add yet more bloat to the state. There isn't currently a field for this; instead the validator's balance is used as a kind of proxy for this. Also note that validators don't necessarily need to be ejected to regain finalilty. Voting is weighted by validators' effective balances, so once the balances of non-voting validators have dropped a bit, finality could be restored. In some circumstances this could happen much more quickly than waiting to eject them. The inactivity leak could be speeded up by reducing `INACTIVITY_PENALTY_QUOTIENT`, but I would urge against.  On the real network (not testnet) I expect we'd only ever see lengthy periods of non-finality (hours or more) in catastrophic circumstances (massive Internet partition; client bug that is so fundamental as to be unfixable - even then people can swtch clients; AWS goes down for days 😬). There's just too much value at stake for people not to maintain their clients and networks (unlike on testnets). Rushing to eject clients in these circumstances may not be the wisest response - any resulting chain split would become permanent and effectively irreparable. The leak is intended to allow time to coordinate responses.

**donschoe** 10:47
> On the real network (not testnet) I expect we'd only ever see lengthy periods of non-finality (hours or more) in catastrophic circumstances 
To be fair, we don't know that yet.... we might need an incentivized testnet.

**donschoe** 10:49
> Rushing to eject clients
I'm not sure if weeks of inactivity can be called _rushing_. I believe the penalty should ramp up faster than it does right now. Do we have any numbers for Witti? Too bad the explorer is down already.

**benjaminion** 10:57
At current params, it should take 3 weeks from last finality for a validator to leak half of its deposit. Note that the total leak increases quadratically with time since last finality, so it accelerates. The result is pretty close to the 4 weeks you suggested.

**donschoe** 12:28
Ok, then we should double check these params because I didn't see any exists after 3 weeks

**donschoe** 12:28
I didn't even see any balances ever dropping below 20

**donschoe** 12:28
Not even close

**benjaminion** 13:12
Agreed, it would be good to check. Unfortunately, I no longer have easy access to a Witti node. The quadratic nature means that in week 1 ~2Eth penalty, week 2 ~4Eth that week, week 3 ~8Eth penalty that week.

**benjaminion** 13:16
Oh, that's exponential, so not growing so fast. But that's the idea.

**donschoe** 13:28
I can see if I can run some numbers next week. I still have a couple Witti nodes


### 2020-07-26

**alex.g.t** 20:52
> altona barely finalising it seems
[attachment: unknown.png]


### 2020-07-27

**econoar** 16:07
hey all, I have a bunch of altona validators that I'm looking to take down but just wanted to check in and see if people are still relying on this. If I take them down, the network will stop finalizing.

**prestonvanloon** 17:43
Hi Eric, let's exit those validators so your departure from Altona is not so volatile. I'll connect with you on DM to help exit everything properly. Thanks!

**djrtwo** 17:44
Incoming! Whale exit test!


### 2020-07-28

**agemanning** 08:30
<@!449019668296892420> Someone is running a funky nimbus node on altona, that doesn't support any RPC protocols. 
On this address: 110.174.142.112:33934 with this peer-id: 16Uiu2HAmVSxdZw2ZdE6xBTwYNwYwu8VgadRvKT9VmaaFPkWyfo97

Know what's going on here?

**agemanning** 08:31
Actually, the identify says it doesn't support protocols, but when asking it for blocks, it returns only a single block

**arnetheduck** 08:32
afair we're not publishing the protocols in the identify thingie - apparently it's optional (ping <@!453997683431178243> )

**agemanning** 08:33
Yeah sure, identify is just a debugging tool. But its responding with a single block, that lazy node....

**arnetheduck** 08:33
single block response sounds curious though

**arnetheduck** 08:33
what are you asking for?

**agemanning** 08:33
64 blocks

**nishant0** 08:33
oh that is interesting

**nishant0** 08:33
we have faced the same issue too...

**arnetheduck** 08:33
range request?

**agemanning** 08:33
yep

**nishant0** 08:33
yeap

**nishant0** 08:34
we would always get 1 block instead of 64

**agemanning** 08:34
yeah, this nimbus node just doesn't want to do db lookups.. it's just chillin

**agemanning** 08:38
I think its a boot-node

**arnetheduck** 08:38
must be our `if node != nimbus` check in action

**arnetheduck** 08:38
let me take a look, we should generally be pretty generous

**agemanning** 08:39
ah yes, of course. I forgot to send `self = nimbus` to it

**cheatfate** 08:52
Returning 1 block when you requesting 64 is absolutely legal according to spec, the only problem that this 1 block should be in range of blocksByRange request. I saw this many times and this behavior is not what `nimbus` can do.

**arnetheduck** 08:56
<@!614867244312166413> well, we don't have any code that intentionally limits to 1 block, but it could very well be a bug

**agemanning** 09:11
It may be legal, but its not friendly 😦

**nishant0** 09:20
while legal it does slowdown sync for new clients as they will assume the other 63 spots were skipped slots rather than the node just returning 1 block. On the plus side this has helped us in assessing peers for scoring who are giving us incorrect block ranges

**arnetheduck** 09:24
otoh there are valid reasons to send less than the requested range as well, which means that leaning peer scoring too much on it might backfire

**nishant0** 09:35
ah true, I guess depends on how often the peer sends us less than the requested range

**arnetheduck** 09:58
well, kind of - ie the way the spec is written, there is no built-in assumption that the slot is empty when the peer doesn't send it - that's simply not something one can base a rule on

**arnetheduck** 09:59
for example, it's fair to measure the number of useful blocks a peer sent as a way to measure their quality, but beyond that, you're venturing into heuristics with corner cases/ non-spec territory

**arnetheduck** 10:01
I'm not saying that it's friendly to not send the blocks (and nimbus should be sending all of them for reasonably sized requests, ie a few epochs - we're investigating), but..

**arnetheduck** 10:02
there are tradeoffs (your own sync status, load on the node, racy situations etc)

**nishant0** 10:15
if a peer consistently sends us less blocks then there are in actuality a range it does make sense to prefer other peers who are reliably able to send the requested blocks over it.


### 2020-08-01

**sproul** 00:19
🚨 We've lost finality 🚨 Did someone turn off a large chunk of validators?

**djrtwo** 01:54
Not sure
Altona not officially moonlit yet, but some stress at this point is okay 

I know a large user was going to transfer keys to a client team but unsure if that happened. Might have just gone offline

**alex.g.t** 04:56
participation at 42% 😦

**alex.g.t** 04:58
it does look like 1000 validators left at the same time
[attachment: unknown.png]


### 2020-08-02

**donschoe** 13:08
honestly, that shouldn't be a problem. they should be slashed in ejected anyways.

**nishant0** 14:05
unfortunately it will take a while

**nishant0** 14:05
can we just exit those validators for now ?

**djrtwo** 14:14
<@557201004060213248> I'll revisit the quadratic leak calculations and tests to ensure that it is leaking as expected. I know there are some questions around this regarding witti

**donschoe** 23:17
I still have Prysm and Lighthouse nodes on Witti.

**donschoe** 23:17
In a calm minute, I'll try to analyse them...


### 2020-08-07

**ajsutton** 08:53
With all the Medalla excitement I hadn't checked my altona node for a while.  It's still chugging along with 12% participation. Brave little lad.

**ajsutton** 08:55
Just brought brought up the 1500 epochs since finalization milestone too.

**ryg9705** 09:33
Have we seen quadratic leak kick in for any of the offline validators?

**donschoe** 14:53
We have yet to analyze this.

**donschoe** 14:53
I still have my Witti validators running


### 2020-08-13

**torfbolt** 19:27
Nice, there's already validators down to 22ETH effective balance 
https://beaconscan.com/altona/statistics

**torfbolt** 19:27
Shouldn't take too much longer to see someone kicked by the inactivity leak


### 2020-08-14

**ryg9705** 06:55
According to the annotated spec by Vitalik it should take about 21 days to leak 50% of your balance which should result in people being ejected.

**ryg9705** 06:55
https://github.com/ethereum/annotated-spec/blob/master/phase0/beacon-chain.md#inactivity-quotient

**jgm** 07:10
I don't see any kind of increasing-over-time penalty going on here.
[attachment: screenshot_2020-08-14-080920.png]

**jgm** 07:10
From https://beaconscan.com/altona/validator/0xb7736b8d7ee63baa9f3d44dc895e59acb735e1ce7d5f787f6d9280ec25ea355d1c588ea84d869721f2f04fcbeaac8c28

**prestonvanloon** 07:18
That graph seems wrong

**prestonvanloon** 07:18
Their balance has dropped 8 or 9 ETH iin last 2 weeks

**prestonvanloon** 07:19
[attachment: image0.png]

**jgm** 07:20
Yes that looks more like it.  I don't have an altona node up to check the raw numbers but that seems to be much better

**donschoe** 08:50
So, Altona is running for 46 days now.

**donschoe** 08:51
~ 7 weeks.

**donschoe** 08:51
What else is affecting this and why is this so far of from the 21 days commented above?

**jgm** 08:57
Possible that we were reaching occasional finality?  Hard to tell witout having a node handy

**donschoe** 08:58
Ok, I just checked, Altona actually has finality

**donschoe** 08:58
Edit, scratch that.

**donschoe** 08:59
The charts stopped on August 1st for some reason

**jgm** 08:59
I'll try to spin up a node, athough not sure if I'll find many peers out there

**donschoe** 09:02
https://beaconscan.com/altona/validator/4218

**donschoe** 09:03
What happened here? -39ETH?

**protolambda** 09:03
Double deposit

**donschoe** 09:04
Are double deposits subject to slashing?

**jgm** 09:07
I am syncing with 9 peers!  Guess old blockchains don't die...

**donschoe** 09:09
Interesting. I have many peers on Prysm but can't find any on Ligthhouse

**ryg9705** 09:24
Why is the validator linked above active when both 32 ETH deposits are marked as invalid?

**protolambda** 09:44
Maybe a problem with etherscan. Don't know if they changed fork versions etc

**jgm** 14:53
My altona node synced.  Details as I see it:
  - current epoch 10,370
  - finalized epoch 7,240
  - time since finalization: just under 14 days

We are at 3,130 epochs in to our quadratic leak, and need to get to around 4,822 epochs before we kick validators (that would be the number if the validators started the leak period with exactly 32 Ether, which in general they didn't).  So we still have ~7.5 days before validators start to exit due to low funds.

**torfbolt** 15:16
<@97774605351010304> would it be a lot of work to get altona.beaconcha.in up again?

**butta** 15:18
i am not sure, <@!471975503859810316> is handling it


### 2020-08-17

**donschoe** 11:37
It would be nice to keep the explorers alive, especially for Altona but also for Medalla even if we decide to launch a new one

**butta** 13:18
<@!645357884300853258> <@!557201004060213248>  we just re-launched <https://altona.beaconcha.in/> , some data might be wrong (e.g validator-income)  but i hope it still helps

**donschoe** 14:47
THanks


### 2020-08-21

**torfbolt** 21:11
Looks like the first validators have been exited from Altona due to inactivity:
https://beaconscan.com/altona/validator/912


### 2020-08-24

**donschoe** 08:56
That's 50 days?

**jgm** 09:04
That was ~21 days from the start of the inactivity leak

**ryg9705** 18:12
Yep looks like everything was behaving according to the spec. 🙂


### 2020-09-18

**djrtwo** 13:03
Im moving <#724994681460490260> to the graveyard channel category

