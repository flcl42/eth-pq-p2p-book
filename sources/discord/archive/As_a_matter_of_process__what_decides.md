# #As_a_matter_of_process__what_decides

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-07

**barnabasbusa** 12:43
Do we wanna do a poll or smth?

**barnabasbusa** 12:43
I don't know what the current load looks like for cl teams right now

**barnabasbusa** 12:43
so kinda hard to judge for me whether we want to put small EIPs in their neck or not

**barnabasbusa** 12:44
but also don't think those that work on focil and heze features are the ones doing still gloas work

**spencer_tb** 12:44
It's annoying that we have to wait for calls, but at the same time it feels fair

Also there is no process now ... so ..

**nero_eth** 13:39
It hasn't been documented and isn't super clear but at least for glamsterdam, we took the client priorities + steel assessment + recommendations by researchers/core devs for ordering them. E.g. it was probably smart to not wait for the last devnet for 8037, whereas and eip like 7976 could wait, even though it was ranked high at clients.
At the same time, things that were simple and ranked highest (eip-7778) where included in devnet-0 without much hesitation.

**nero_eth** 13:40
Not sure we need to define that process better. Maybe it's fine if random individuals just propose eips for devnet scopes. Not sure there's a better way that allows us to still stay a bit flexible.

**spencer_tb** 15:49
Put up a proposal for this: https://github.com/ethereum/EIPs/pull/12452

**lightclient** 16:16
my issue is that adding things to devnets is then we often end up in the sunk cost fallacy of "well we already did a bunch of the work" and that's how we end up with huge unfocused forks

**lightclient** 16:18
originally we were supposed to only focus implementing the headliners. until we had good confidence on those, we just wouldn't officially add any eips to devnets


### 2026-10-08

**nero_eth** 05:36
Yes agree. And it's not just the sunk cost - the time put into coding, reviewing, setting things up, but there's also the cost of actually pulling a thing, e.g. "by now it's less complex to just keep it", which is a clear indication that something was wrongly prioritized.

**barnabasbusa** 07:46
but again with shorter slots we can always just do the logic changes to use the array instead of the value and keep the array at 12s if we deem that the shorter slot is not what we want. With a capability to change the slot time down the line with a single line change in the future

**spencer_tb** 10:30
the aim for me is faster forks, better co-ordination and less burnout (maybe a different first prio aim from others)
i think its fair to have headliner only first (on the assumption that we are testing the most complex features earlier in the process, not a 8037 situation), can agree on that
planning here is where i personally feel like we can benefit, i also think the landscape is constantly changing as ai keeps improving our process should change with it

**jochembrouwer** 20:32
Here is a random idea. EIP spec is leading, we use AI to one-shot the implementation of this EIP on all clients, including EELS for spec+tests. Then we run these tests against all clients. If there are divergences (we can also one-shot with multiple models or run them multiple times) this means that the EIP spec is ambiguous or has uncovered certain edge cases (which AI then likely fills in with "own interpretation" (randomness)), which should then be fed back as feedback to EIP authors/champions.

The divergence "amount" (not entirely sure how to measure this) would give an indication of the work to do on the spec side.
**Note that even if all clients (unlikely) agree on the spec in a one-shot, this does not mean that the spec itself (the EIP) is correct, and should obviously be thorougly analysed to see that this is what we actually want, and does not introduce unwanted side effects (similar to what we are obviously doing now).** This would mean more eyes on the "high level specification" and less (?) "work" (in terms of human time/labour) on the code itself.

We can use this measure to create a rough plan for devnets (which EIPs to add on which devnet). Note that if we can one-shot two EIPs this could obviously mean that combining the two leads to new edge cases or divergences (this itself would be a nice experiment).

I might come back to this text later to correct some details. I think the most important thing is that we check the spec, because clients agreeing on the code does not mean that the spec (EIP) itself is correct 🙂
Would love to hear some thoughts.

