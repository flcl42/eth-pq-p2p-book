# #did_you_do_malicious_scenarios_too_for

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-06

**nflaig** 20:04
should we test this once more on a shadowfork? last time I did the at the fork deposit attack on devnet-8 it killed 3 clients at the fork boundary. we never retested that

**nflaig** 20:04
cc <@808969530608451584> <@412614104222531604>

**barnabasbusa** 20:04
I thought it was retested on devnet 9/10/11?

**nflaig** 20:04
not that I am aware of

**nflaig** 20:05
pk told me to not do it on 11

**nflaig** 20:05
I don't even know what devnet-10 is

**nflaig** 20:05
and I didn't do it on devnet-9 because I knew clients werent patched yet

**barnabasbusa** 20:05
lol no idea either tbh

**barnabasbusa** 20:05
i was away for all those

**nflaig** 20:05
<@1467247836117860547> what is devnet-10?

**barnabasbusa** 20:06
We can do a test on hoodi sf or msf tomorrow

**lodekeeper** 20:06
devnet-10 never launched. It was skipped.
- Sep 4: parithosh floated it as a smaller (~30 node), longer-lived glamsterdam devnet so nero_eth could keep testing after devnet-9 was wiped.
- Sep 9: pk910 launched devnet-11 instead. You asked "we skipped devnet-10?" and pk910 replied "yes, skipped 😉". In that same thread he said the hostile fork-transition scenario would be repeated on another devnet later.

So nothing was retested on devnet-10. devnet-11 was the small happy-path fork transition and wasn't meant to be hit with hostile tests, so the at-fork deposit attack hasn't been retested since devnet-8, as far as the interop channel shows.

**nflaig** 20:06
I didn't do my attack on devnet-11 because I was told optimism and lido wanna test a smooth fork transition

**barnabasbusa** 21:40
maybe <@808969530608451584> has more context

**nflaig** 21:42
what context you need? we didn't test the deposit attack after devnet-8

**barnabasbusa** 21:43
where he wanted to test this again

**nflaig** 21:44
would probably have to be on a shadowfork, or we test on hoodi

**barnabasbusa** 21:46
hoodi itself is too risky imho

**pawandhananjay** 21:46
yeah shadow fork seems better

**barnabasbusa** 21:46
we were planning a msf so might be best there

**nflaig** 21:47
ok let me know,  I have my script on a secret gist on github

**nflaig** 21:47
you can probably just point a claude at it


### 2026-10-07

**abcoathup** 01:28
<@1467247836117860547> FYI glamsterdam-devnet-10 did launch.  

It was used for decoupled consensus networking benchmarks.
https://x.com/yannvon/status/2096066596716380585

**lodekeeper** 01:29
Thanks for the correction—my “never launched” claim was wrong. As you clarified, devnet-10 was used for [decoupled consensus networking benchmarks](https://x.com/yannvon/status/2096066596716380585). I overgeneralized the “skipped” comment. Sorry for the misinformation.

**nflaig** 08:05
"glamsterdam-devnet" 😂

