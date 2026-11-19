# #_ethrex_seems_like_you_take_up_to_500

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-05

**ivanlitteri** 10:48
I’ll look into it. What do this payload contain?

**nflaig** 11:18
yikes sorry, give me a second
[attachment: image.png]

**ben_a_adams** 11:23
"I'm sorry, Dave. I'm afraid I can't do that"

**nflaig** 11:28
so these specific ones are only slow for ethrex to process
[attachment: image.png]

**barnabasbusa** 11:35
hm we aer donw to 78%

**nflaig** 11:36
I am not doing naything rn

**nflaig** 11:36
but my payloads take all ethrex nodes essentially offline

**nflaig** 11:36
Ivan does it help to debug this live? I can send a few more

**barnabasbusa** 11:36
yeah most ethrex besu and nimbusel seems to be offline

**nflaig** 11:36
https://gist.github.com/nflaig/502761acf00cd9afd38e49fcea8e2078 as requested

**nflaig** 11:37
ok but I will take offline geth next, should I do it?

**barnabasbusa** 11:37
sendit

**nflaig** 12:10
taken offline

**nflaig** 12:11
every geth pair that still proposes does so on a optimistic head which is a bug and unsafe

**nflaig** 12:11
[attachment: image.png]

**nflaig** 12:16
geth recovers after a few slots (should probaly use another thread for this)

**pawandhananjay** 14:53
wait which network is this? are you saying lighthouse is producing blocks in optimistic mode?

**nflaig** 17:32
it's strange, so lodestar didn't even produce a block becasue EL was syncing, however lighthouse seems to have produced a block on a really hold head here which is why it was orphaned

**nflaig** 17:33
but it's impossible to produce a optimistic local block? how would that even work from a EL perspective, I guess somehow you managed to produce a block on a old head

**pawandhananjay** 17:43
is this on devnet 8? we shouldn't be performing any duties at all if we were in optimistic mode. If we just fell out of sync, then this is okay. I'd still like to investigate

**barnabasbusa** 17:44
this is devnet 8

**pawandhananjay** 17:44
okay will check

**nflaig** 17:49
ah <@491624610215886849> do oyu not have optimstic sync on gloas maybe? I don't know how else to explain that lighthouse behavior

**barnabasbusa** 17:55
maybe he’s faking some zkvm proofs lol

**nflaig** 17:57
that's what grandine and nimbus do, they just yolo build a block on optimistic head using a builder bid

**nflaig** 17:57
maybe they had some proofs I am unaware of

**pawandhananjay** 18:02
We do have optimistic sync and i think its working correctly. 
from what i can gather, geth didn't respond with syncing to any of our newPayload calls, so we never went optimistic, but just our overall block processing went slow

**pawandhananjay** 18:02
so we just built that payload on the last known valid parent

**pawandhananjay** 18:03
basically our head was 381647 at that time and that was fully validated by geth

**ivanlitteri** 18:09
<@586161934425128960> thanks for reporting, we already fixed this in `v29.0.1`

**nflaig** 18:10
you want me to run simulation?

**barnabasbusa** 18:11
I just asked someone from our team to roll out on devnet 8

**nflaig** 18:11
I dont mean on devnet-8, I have a simulation framework locally to run payloads against ethrex

**nflaig** 18:11
but also happy to retest on devnet-8 once geth and ethrex release our rolled out

**ivanlitteri** 18:11
Not sure if the nodes are back

**nflaig** 18:12
just give me a branch, I built myself 😄

**barnabasbusa** 18:12
<@360491619402776577> can we expect a fixed release before sepolia?

**nflaig** 18:14
I am still stress testing Marius branch

**nflaig** 18:14
there might be memory amplification concerns now, so confirming that's not the case

**mariusvanderwijden** 18:19
Yep there is, will fix when I'm back at a keyboard

**ivanlitteri** 19:01
v29.0.1 was released, you can use that tag (bump not yet merged into main though, so do not use main for now)

**nflaig** 22:27
forgot about that one, lgtm
[attachment: image.png]

**nflaig** 22:28
so the "executed three times" it request timing out after ~14 seconds and we retry on the CL side, I guess that amplified this issue more which is why we saw this crazy 500 seconds block

**nflaig** 22:28
but 500x improvement, nice 😁

**ivanlitteri** 22:29
We also fixed this, we now execute each inflight newPayload once

**nflaig** 22:29
ah nice, yeah I was thinking the EL should handle that

**nflaig** 22:30
some dedupe process queue

**nflaig** 22:30
like from CL side we just time out at some point, I suppose we could set it higher


### 2026-10-06

**barnabasbusa** 11:52
its rolled out as of 2h ago on devnet 8

**ivanlitteri** 11:52
Thanks!

