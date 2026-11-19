# #binary-trie

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-09-02

**pipermerriam** 17:15
<@!353136597522448385> let me know when you're back.  I'm curious if https://eips.ethereum.org/EIPS/eip-2584 is representative of your latest thoughts on the conversion to a binary trie?  What (if anything) would you want to do on the EIP prior to bringing it up in an ACD call soon

**Deleted User** 20:55
Sorry, I am late to the party but I finally got my head around the binary tree format discussion, and I would like to ask why variant M3 did not make it into the EIP: https://ethresear.ch/t/binary-trie-format/7621/19

**Deleted User** 20:57
I think the concern about M3 was a small implementation detail which is biased towards a specific implementation. But the great thing about M3 is that it is very flat data model friendly, does not require bit-twiddling, does not have extensions (anti-feature), and does not use RLP (also anti-feature for the hash trees)


### 2020-09-03

**gballet** 07:19
Some clarifications here: 
 * 2584 is a proposal for the conversion process, not the format. This EIP has already been discussed on an ACD once and can be discussed again.
 * I am currently working on a draft for the EIP _format_
 * There are three proposals (M1, M2, M3) that are being discussed at https://ethresear.ch/t/binary-trie-format/7621
 * The choice of node format is orthogonal to the conversion method
 * M3, the third proposal, hasn't been abandoned at all
 * I don't think the concern about M3 is a "small implementation detail"
 * None of the methods M1, M2 and M3 require RLP

**Deleted User** 07:21
👍

**Deleted User** 07:21
I would like us to connect and talk about the concern about M3, I would like to understand it better

**gballet** 07:21
I was going to expand, also happy to connect

**gballet** 07:22
To be clear, M3 is also my favorite

**Deleted User** 07:22
what is easier for you, type or talk? 🙂

**Deleted User** 07:23
we can talk this morning if you want, and then put a summary in here

**gballet** 07:23
ok

**gballet** 07:23
I have a call until 11am then I am free

**Deleted User** 07:23
I would like to talk to you anyway 🙂

**Deleted User** 07:23
11am CET time?

**gballet** 07:23
ah yes

**Deleted User** 07:24
Cool, lets do it at 11:15am CET time then


### 2020-10-07

**gballet** 17:33
I've been told binary tries have been mentioned during the last ACD. To be clear, work on it is still ongoing with a prototype (several, actually). I also have a PR draft that I will share here in the next few days. In the mean time, https://ethresear.ch/t/binary-trie-format/7621 is the discussion thread.

**gballet** 17:35
I have also published an article discussing some of the design trade-offs at https://medium.com/@gballet/structure-of-a-binary-state-tree-part-1-48c587836d2f


### 2020-12-17

**0xraino** 16:16
<@!364458974906548225> <@!682078300234973185> 

This is based off shaky memory from the last stateless call.

I believe people were ok with doing regenesis with the hexary trie _if_ our empirical investigations into hexary witnesses show us it's alright and for some reason we couldn't get the binary conversion done before.

I remember a take away from <@!682078300234973185> based on something I said was that we wanted the same trie structure before and after regenesis so the proofs would work. I realized I must've been mistaken because we just need to keep the last pre-regenesis block's hexary state root hash to prove the leaves which can then just be inserted into a post-regenesis binary trie.

_If_ our empirical investigations into hexary witnesses for regenesis show us that it's alright, then we should be good to switch the trie format over along with regenesis right?

**pipermerriam** 16:47
Yes, there is nothing I am aware of that strictly restricts us from having hexary before regenesis and binary after.

**pipermerriam** 16:51
But clients will still have to determine what the new binary trie state root should be so this doesn't eliminate the need for some kind of hexary->binary migration within the protocol.

**pipermerriam** 16:52
Also, binary trie transition is a *big* thing, and regenesis is a *big* thing and we probably shouldn't try to do them at the same time.....

**0xraino** 16:53
That's totally fair, just wanted to walk back what I thought about them _needing_ to happen in a certain order

**pipermerriam** 16:53
And since we know binary trie reduces proof sizes in a significant way, and that regenesis is going to introduce proofs into the core protocol, it seems like the natural order is to do the trie conversion first, then regenesis.....   but I'm happy to debate this

**0xraino** 16:54
Agreed

**pipermerriam** 16:54
No strict requirement that I'm aware of on the ordering of the two things


### 2021-03-24

**pipermerriam** 17:18
This channel seems like we could archive it now that development has been shifted towards Verkle stuff

