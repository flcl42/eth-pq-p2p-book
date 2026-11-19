# #anchor_s_hash_vs__zero_hash_when_syncing_from_unfinalized

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-03

**nflaig** 12:25
I don't follow why, so the finalized hash means "the CL will never reorg below this" for the EL, or not? in case of lodestar, we cannot reorg to a branch that conflicts our unfinalized checkpoint

**potuz** 12:26
well, consumers of this node may take it as " actually final"

**potuz** 12:26
say the node is a bridge

**potuz** 12:27
it' s a minor point, we could argue that the node operator knows what they' re doing if they start from an unfinalized checkpoint but anyway

**nflaig** 12:28
our flag is literally prefixed with "unsafe"

**tersec** 12:28
At least last I checked, because we ran into this with the light client (which didn't set finalized to nonzero, Nethermind wouldn't sync at all

**tersec** 12:29
this was true at least through Svalbard

**nflaig** 12:29
my claude says the same
[attachment: image.png]

**tersec** 12:29
so it's simply not viable

**tersec** 12:29
good/bad/whatever doesn't matter, it doesn't work

**nflaig** 12:30
I haven't tested it, but our current sync from unfinalized works, we used it extensively during holesky and few early gloas devnets

**tersec** 12:30
specifically it triggers Nethermind to sync?

**nflaig** 12:33
anchor's hash vs. zero hash when syncing from unfinalized

**tersec** 12:34
https://github.com/NethermindEth/nethermind/issues/6338

**nflaig** 12:42
yes per my claude `Nethermind is a blocker: a fresh node never starts syncing while the finalized hash is zero`

**nflaig** 12:43
[attachment: image.png]

**nflaig** 12:44
just reading this, I rather send the anchor's hash to reduce load on ELs as much as possible

