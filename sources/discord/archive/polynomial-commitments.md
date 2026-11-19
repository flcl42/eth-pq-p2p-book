# #polynomial-commitments

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2020-03-31

**.vbuterin** 13:25
Hullo!


### 2020-04-02

**olivier07468** 14:18
Hi, I had some questions around the polynomial commitments of state post of yours.
1. when one creates the accumulator for points (x, P(x)), one must it seems to me, commit to Acc(x) and Acc(x+1) (i.e. P(\omega x)). How does one check that the two commitments are "coheren", i.e. not just some commitment to two unrelated polynomials?

**olivier07468** 14:22
2. Concerning the vast merges "Full state" + "cached stuff": how often should that happen? It seems to require the full state (for instance because one has to interleave the new keys with the existing keys) and must be computationally very expensive.

**olivier07468** 14:27
3. when merging the Full state with a cached update, do verifiers need to know, say, the full list of keys that existed in the full state?

**olivier07468** 14:31
(I will rephrase this: when verifying a merge of sets + ordering as for what happens when merging C1_k and C2_k, does a verifier need to know the keys that are in C1_k and C2_k to compute and interpolate the permutations that are used when creating the accumulator?

**.vbuterin** 17:04
> one must it seems to me, commit to Acc(x) and Acc(x+1)

**.vbuterin** 17:04
Nope!

**.vbuterin** 17:05
You commit to `Acc(x)`

**.vbuterin** 17:05
And then you check the equation by making an _opening_ at `r` and `r+1` for some random `r`

**.vbuterin** 17:06
> 2. Concerning the vast merges "Full state" + "cached stuff": how often should that happen? It seems to require the full state (for instance because one has to interleave the new keys with the existing keys) and must be computationally very expensive.

You want the ratio of size `cache / block` to equal `state / cache`. So you'd want a duration that allows the cache to get to the size that is the geometric average between block and state

**.vbuterin** 17:06
Roughly the sqrt of the blockchain's runtime in blocks

**.vbuterin** 17:06
sqrt(10m) = 3162 ~= 0.6 days

**.vbuterin** 17:06
So I suggested 1 day

**.vbuterin** 17:06
You can also do it with multiple layers of caching, eg. each 4x larger than the previous

**.vbuterin** 17:07
This increases proof generation efficiency, at the cost of requiring reads to read from more caches

**.vbuterin** 17:07
> 3. when merging the Full state with a cached update, do verifiers need to know, say, the full list of keys that existed in the full state?

**.vbuterin** 17:07
yes

**.vbuterin** 17:07
It ideally would not be regular block proposers that compute these crazy updates, it would be some separate class of prover that would get rewards for it

**olivier07468** 17:10
Once a day is for the "cache merges" only, and the crazy merges would happen less frequently?


### 2020-04-04

**.vbuterin** 13:03
In the 3-layer scheme (C1, C2 and S as in my ethresearch post) the crazy merges would happen once a day

**.vbuterin** 13:04
The idea is this

**.vbuterin** 13:04
computing a witness for a block would take time O(C1)

**.vbuterin** 13:04
computing a witness for the state would take time O(S)

**.vbuterin** 13:04
So if we have `size(C1) / size(block) = size(S) / size(C1)`

**.vbuterin** 13:05
And the refresh period is of length `size(C1) / size(block)` blocks

**.vbuterin** 13:06
then if it's possible to compute a witness for a block within the time of one block, then it's impossible to compute the witness for the state in `size(S) / size(C1)` blocks, which is equal to the duration of the refresh period

**.vbuterin** 13:06
That said, `size(C1) / size(block)` could be a lot of overhead, which is why you could have more layers of caching, so eg. `size(C[i+1]) / size(C[i]) = size(C[1]) / size(block) = 4`

**.vbuterin** 13:07
And then the refresh period for `C[i]` would be `4 ** (i+1)` blocks


### 2020-04-13

**olivier07468** 23:26
Do you have statistics or and order of magnitude for the total number of distinct key value pairs that are accessed in total over a typical day ? In a day with heavy activity? and say if the system were under attack ? What about the number of key-value pairs of the whole state?


### 2020-04-21

**.vbuterin** 16:06
Imagine a max of 5000-8000 per block, 1/4 that on average

**.vbuterin** 16:06
As for how much redundancy there is in a day, ask <@456226577798135808> for that


### 2020-07-07

**_drinkcoffee** 06:57
Polynomial Commitments for Witness Compression (Scope Ethereum 1.x): <@!689635476826619924> is delivering a talk tomorrow (actually in about 19 1/2 hour's time) at the Ethereum Engineering Group meet-up: 12:30pm Wednesday July 8, Brisbane, Australia time zone, on Polynomial Commitments. To register for this free online event: https://www.meetup.com/ethereum-engineering/events/270898069/


### 2021-01-20

**mratsim** 12:37
<@!203220829473996800> <@!555483069038198827> I'm interested in implementing Polynomial Commitments (https://github.com/mratsim/constantine/issues/112)

Not sure if this is the proper channel but I think it needs a little animation anyway.

Do you have a minimal testcase that can be used as a Kate Proof-of-Concept?

**protolambda** 13:12
<@!570268431522201601> Generally I followed the python code, and implemented the same test cases to run through them step-by-step to compare computations, input sizes, etc. to make sure I didn't get anything different. It's primarily just a lot of data transforms, and although the python code is readable, it didn't translate straightforward to idiomatic Go, so that took some time. The crypto itself is not too bad after that.
Theory:
- https://dankradfeist.de/ethereum/2020/06/16/kate-polynomial-commitments.html
- FK20: https://github.com/khovratovich/Kate/blob/master/Kate_amortized.pdf
You can find the python code by Dankrad here:
- https://github.com/ethereum/research/tree/master/polynomial_reconstruction
- https://github.com/ethereum/research/tree/master/kzg_data_availability
And Go code (with tests and benchmarks): https://github.com/protolambda/go-kate

**protolambda** 13:15
Also, my go-kate version has build options to switch between Herumi and Kilic BLS. The former is generally faster for G1 work, but the latter for F_r work (all those FFTs!). Herumi uses CGO (syscall overhead due to go-routine safety) and Kilic uses Go assembly (no syscall overhead). Depending on your BLS base, you may want to try different things. And I couldn't get BLST into the mix yet, but maybe you can in Nim.

**mratsim** 13:16
I'll just use my own written from scratch backend for now to understand more.
If we choose to go ahead with it, I'll implement Kate on top of BLST (and maybe Milagro/Miracl).

**protolambda** 13:17
And Go-kate implements both the legacy and new data-recovery approach. The one where it uses the zero-polynomial multiplication tree is the better newer one, original by Dankrad.

**mratsim** 13:17
AFAIK my written from scratch backend is slightly faster than BLST in all cases but slower than Herumi's.

**protolambda** 13:17
Also supporting Geth-uint256 and native Go bignums. Using light wrappers around everything really helps, I suggest you do the same if you want to compare different options

**mratsim** 13:18
MCL is faster than BLST for curve operations but slower for pairings though I didn't test the recent changes he introduced in December.

**protolambda** 13:19
Good luck, let me know if you get stuck somewhere, some of it is just very new and can be confusing

**mratsim** 13:27
Thanks. Implementing crypto is a perpetual state of confusion anyway :p


### 2021-01-21

**mratsim** 12:54
currently watching https://www.youtube.com/watch?v=sOKh7WQgwpw

She nailed the feeling of implementing crypto papers quite well
[attachment: unknown.png]


### 2021-01-25

**mratsim** 17:26
<@!203220829473996800> is that the correct way of bencharking? somehow on my PC (i9-9980XE overclocked and watercooled), FFT is almost 2x slower than on yours
[attachment: unknown.png]

**protolambda** 18:53
Afk, but will look into that. Check which build tag you're using. And G1 or F_r FFT. And there's another special-purpose extension FFT.

**protolambda** 19:18
<@!570268431522201601> So for a F_r FFT scale 15, you're getting 44 ms, using Kilic BLS? With Herumi BLS, I get 79 ms. Using Kilic BLS, I get 26 ms. (on old laptop, `i7-6700HQ @ 8x 3.5GHz`). I'll re-run the latest code and see if anything changed significantly. And will try a different machine.

**mratsim** 19:20
us

**protolambda** 19:20
I would recommend you set the Go bench time param, to run it 10 seconds (that's what I did), instead of the default single second benchmark

**mratsim** 19:20
it didn't seem to change anything

**protolambda** 19:21
And what do you get with herumi BLS?

**mratsim** 19:21
FYI my own implementation is somehow 6 times faster
[attachment: unknown.png]

**mratsim** 19:21
herumi
[attachment: unknown.png]

**protolambda** 19:21
There's another 2x waiting for Go-kate in open PR

**protolambda** 19:22
Kilic BLS + use mont. red. multiplication

**mratsim** 19:23
you can use this to test my code
```
git clone -b kate-poly-commitment https://github.com/mratsim/constantine
nim c -r --debugger:native -d:danger --outdir:build/ --hints:off --warnings:off --verbosity:0 research/kate/fft.nim
```

**mratsim** 19:24
assuming you have the latest Nim stable (1.4.2) or devel

**protolambda** 19:24
So your Herumi BLS benchmarks look slightly better than mine, but you've a better CPU too, no surprise there

**protolambda** 19:24
But surprised about kilic BLS being 2x slower for you

**mratsim** 19:26
yes that's why I want to make sure I didn't forget something silly like compiling the benchmark in release mode

**mratsim** 19:28
how to compile just fft_fr_bench_test.go? I can run it under VTune to find the perf bottlenecks

**protolambda** 19:29
Not sure about vtune, go has its own tooling I used a little for go-kate.

**mratsim** 19:31
VTune works for go, i used it to trace bottlenecks in "addchain" iirc.

**mratsim** 19:31
but I don't know the first thing about compiling go binaries :p

**mratsim** 19:31
I just used go get 😉

**protolambda** 19:33
fyi, just tried on my new pc, and getting 41 ms (fft f_r, scale 15) with kilic BLS. Will boot old laptop and check what's up. Regression maybe? Or just lucky platform choice? Hmm

**protolambda** 19:34
That's on a `AMD Ryzen 9 5950X 16-Core @ 32x 3.4GHz` (core count doesn't matter though, I didn't parallelize it yet)

**protolambda** 19:35
Also, let's move to DM before we spam this channel too much

**protolambda** 20:22
Update for others, after a bunch more benchmarks: my laptop just runs Kilic BLS better than the ryzen PC. Different architecture optimizations, and meanwhile the FFT code by <@!570268431522201601> has great performance on my ryzen.


### 2021-04-28

**g11tech** 14:06
hi guys, i was trying to understand verkel construction scheme at: https://notes.ethereum.org/nrQqhVpQRi6acQckwm1Ryg?view. in f0(omeiga ^ 0bindex) is there a typeo with respect to 0b (my guess is 0x for hex) as I am unable to figure out where 0b comes from
[attachment: unknown.png]

**.vbuterin** 14:06
The 0b means it's in binary

**.vbuterin** 14:07
So those three numbers are 10, 7, 5

**g11tech** 14:09
my other doubt is why are we reshasing the commitment H(C0), H(C1) at the inner nodes, as commitment itself is a hash. is it to map it back to same input size to pair it with a leaf at the same level of same parent?

**.vbuterin** 14:09
A commitment is a a 48-byte object, a value inside a polynomial has to fit into ~31.5 bytes

**g11tech** 14:11
thanks that resolves my confusion. i have another doubt regarding the next section:

**g11tech** 14:13
in this are f0, f1 polynomials at leaves (as we are talking about multi leaf eval) or they are polys from the path talked in the previous sections.
[attachment: unknown.png]

**.vbuterin** 14:14
So the idea of the verkle tree proof is that first you re-express it as a simple polynomial comimtment multi-proof

**.vbuterin** 14:14
For example, if you have a single verkle branch `A -> B -> C -> leaf`  with path 1, 3, 5

**.vbuterin** 14:14
You re-express that as:

```
A(1) = hash(B)
B(3) = hash(C)
C(5) = hash(leaf)
```

**.vbuterin** 14:15
And you're trying to prove all three statements simultaneously

**g11tech** 14:15
so its the commitment of the path that we are building here

**.vbuterin** 14:23
right we're trying to prove the relation at every step of every path

**g11tech** 14:36
and a  "verkel multiproof" is: proof of the path of all the leaves in one go

**g11tech** 14:49
r here is random because contract/account transaction/interactions here from the outsideworld i.e. the inputs is being assumed as random? there seems to be no other source of entropy.
[attachment: unknown.png]

**.vbuterin** 14:49
The source of entropy is the hash of all the data provided by the prover up until that point in the protocol

**g11tech** 15:39
ok understood, this is via Fiat–Shamir_heuristic. But in Fiat–Shamir_heuristic, prover has the incentive to hash a random value/salt with his secret K so as to not reveal his secret K, but here he has incentive to NOT choose a random input (input data is not really a secret here as block will have transaction/data) so as to cancel some remainders in g(X). I wonder if a rainbow attack is possible

**.vbuterin** 16:06
Fiat-shamir does not require the committed data to be private for security

**g11tech** 16:28
got it, but intractable discreet logarithm  would be enough to make this argument that adusting r with inputs to cancel remainders in g(x) would be computationally infeasible? ( just trying to zero down my own understanding of this claim). in practice there would anyway be a proposer chosen at random (implying random state verkel trie for e.g.) in which he would  be building his commitment D, which would anyway add more entropy to the scheme.

**.vbuterin** 17:07
You do need a random oracle assumption for the hash function for fiat shamir to work

**g11tech** 17:09
thank you, this clarifies the fiat shamir reference!


### 2021-05-17

**g11tech** 08:09
hi guys, i have been working on understanding and collating the use of Kate commitment, here is a document  I created putting all things together: https://hackmd.io/yqfI6OPlRZizv9yPaD-8IQ?view, do let know if there is any feedback on the same. thanks!


### 2021-05-29

**g11tech** 18:18
<@!273808422753796097>  any idea/plan when the secret setup will be performed for eth, it could be an altogether independent event, that wouldn't mandate its use in any of the use cases (that can happen at their own pace), but will make it available as an option to be used if any experimental features would want to use them?

**.vbuterin** 18:18
Likely something like half a year to a year from now?

**.vbuterin** 18:19
I think we will only need a fairly small setup for DAS and Verkle; something like size 2**16 should be enough, so it would be doable in browser and we can get lots of participants

**g11tech** 18:21
but why not plan for 2^32, span the whole space, i can see how it can be used for e.g. in the draft EIP 3584

**.vbuterin** 18:21
2**32 setups are much harder to get many participants for; seems riskier to make consensus dependent on them

**.vbuterin** 18:22
I remember participating in a 2**28 setup with my own implementation and it took several days on my laptop

**g11tech** 18:23
how many entropy bits would one need to accumulate for 2**k? of the same order?

**.vbuterin** 18:23
What do you mean by entropy bits?

**.vbuterin** 18:23
Like, how much local randomness each participant has to generate?

**.vbuterin** 18:23
That would be 256 bits in all cases...

**g11tech** 18:23
for `[s]`

**g11tech** 18:24
several days is not a bad tradeoff for setup generation 😛 just an opinion

**.vbuterin** 18:25
the problem is that the participant count will be lower, it would be much harder to get multiple implementations

**.vbuterin** 18:25
I think layer 2 applications that need the big setup can always just make their own

**g11tech** 18:25
understood

**.vbuterin** 18:25
it's easy to prove equivalence between commitments that use different setups so you can still bridge

**.vbuterin** 18:26
I just worry that "trusted setups" as a whole are still viewed suspiciously by many, and so it's worth it to be careful and make sure there's one that anyone who's very suspicious can trivially join themselves by just opening a webpage

**.vbuterin** 18:26
for consensus layer

**g11tech** 18:27
yea many people won't leave their systems running for several days, 2^16 how much do you estimate it will take on a laptop?

**.vbuterin** 18:29
It's 2**16 ECMULs, should be doable in under a minute

**.vbuterin** 18:29
And a few minutes in browser

**g11tech** 18:29
wow, that could definitely work!


### 2021-05-30

**g11tech** 07:08
<@!273808422753796097>  what i meant from entropy was `[s],[s^2],... [s^k]` is a `48*k` size vector and each participant adds entropy into it by their stage of calculations, so the combined entropy space is not just `32` bytes, but `48*k` bytes because every `[s^i]` is sort of random w.r.t. `[s^i-1]` and can be thought of as `stretching` the entropy of `s` on the entire setup vector. this can be used to estimate a bound on minimum number of participants (anyway intuitively more the participants, more safe is the setup)

**g11tech** 07:09
each paricipant only adds a fraction `32` bytes ebtropy at any given time to the setup

**peter.davies** 08:42
The entropy of the random setup is 32 bytes. There are `2**32` possible random setups, one for each value of `s`. Every element of the setup is determined by `s`.

The way the random setup is performed means that each participant adds the full 32 bytes of entropy. This gives us a 1 of N security property. If even one person participates honestly the remaining `N-1` know absolutely nothing about `s` that they aren't supposed to even if they collude.

**g11tech** 08:50
ummm, yes looking at this way if setups are enumerated it can't have entropy `>32` bytes. But i don't think it would be prudent to assume every participant will add `32` byte entropy, but a fraction of it, unless `entropy` is really collected by eeach participant and not just from pseudorandom function. and hence still a minimum participant count could be argued to establish some bounds on entropy

**g11tech** 09:05
`1 of N` security can be restated as the  `entropy` security provided by honest participants

**g11tech** 09:29
or that can tree it up as `verkle`

**.vbuterin** 14:12
> The entropy of the random setup is 32 bytes. There are 2**32 possible random setups, one for each value of s. Every element of the setup is determined by s.

**.vbuterin** 14:13
`2**256`, not `2**32`

**.vbuterin** 14:13
It's not really about entropy, it's about how high an N do you need to be okay with a 1-of-N trust model

**.vbuterin** 14:14
Unfortunately this doesn't work for things that require proofs (eg. zkrollups); you need to have all the data in one commitment to do proofs of algebraic statements about it

**g11tech** 18:08
is there a link to the setup protocol that is being planned?


### 2021-05-31

**.vbuterin** 10:53
The protocol is the same as it always is: each participant takes the previous set of points `(X[1] ... X[n], X2)`, sets `Y[i] = X[i] * s**i` and `Y2 = X2 * s`, and publishes that along with `G2 * s` as a proof. Verify by taking a random linear combination of `Y[2....n]` and that same combination of `X[1...n-1]` and pairing-checking that the two are a factor of `s` apart (without knowing `s`, you use a pairing with `G2 * s`)

**g11tech** 16:00
understood,  and I want to claim  that `1 of the N` security is as strong as the `entropy` of the `s` the participant chooses, (lets say N-1, colluded and they launched a brute force attach on the last, and if the participant's entropy is not good enough, easy to reconstruct the final `s`). so the final security of the model is the entropy  added by honest participants (with the max limit of `32 bytes`), also limited by `1 by N`, whatever is lower (security)

**g11tech** 16:03
what i really want to imply is that, it should put a lower bound on `N` the number of expected honest participants, to lets say get `32` bytes entropy given at any given time each `s`  will only add limited entropy

**g11tech** 16:04
or mix in a high entropy `beacon` with very low co-entropy with the participants.

**g11tech** 16:05
so thats why wanted to know the exact protocol, along with the reason that wanted to see if i could contribute to as one of the implementations for the setup

**peter.davies** 19:16
I think you need some perspective on what we are actually doing here. We are asking participants to generate a private ECDSA key `s`, publish the public keys of `[s, s^2, s^3, ..., s^n]`, and then discard the private key `s`. We then perform BLS signature aggregation to create an aggregated public key (the aggregation is actually considerably more complicated but conceptually the same).
We have a mathematical proof that this is secure relying that:
a) Elliptic Curve Cryptography is not busted. (Technically the security assumption is slightly weaker than the one needed for ECDSA, but we can be confident that all ECC will rapidly ditched by everyone if it is broken).
b) At least one of the participants is honest (i.e generates a truly random private key `s` randomly and then discards it).

**peter.davies** 19:18
Your objection seems to be that you believe that honest people are incapable of generating random cryptographic keys, in which case mass large scale hacking of Ethereum wallets is possible and all of cryptography is broken.

**.vbuterin** 19:19
Right, generating 32 bytes of entropy is pretty trivial, and you only need 1 of N participants to keep their `s` secret for the above scheme to work

**peter.davies** 19:23
Of course the fun part of this is if you distrust everyone else in entire world, you can participate in the protocol and the resulting secret is just as secure as your own private keys.

**g11tech** 20:44
I understand this fine but thanks for explaining anyway. I actually don't have any objection, and neither do I believe that "honest people are *incapable* ..." And if possible wil surely love to participate in the setup protocol.

**g11tech** 20:46
True entropy claim doesn't mean much since `32` bytes entropy is handy but if the number was non trivial, entropy claim would be relevant.

**g11tech** 20:47
But yes it doesn't translate into anything for `32` bytes


### 2021-06-08

**nicolas.alhaddad** 14:36
<@!273808422753796097> The main problem with trusted setup is censorship resistance and byzantine agreement. why not solve the problem with a blockchain just for trusted setups? People/projects/groups can just decide arbitrarily on a block number and compute a trusted setup up to there (anyone can verify this). I am talking about a public bulletin board where people can post their own version of  g^(x^i)  (for kzg commitments) for all i up to the max degree of the polynomial (transaction size is big but who cares). (One would need to protect against sibyl attacks, so make any transaction cost crypto in another currency (proof of burn style)). People would run the miners just because they have incentive in maintaining the trusted setup blockchain (tor like service).


### 2021-06-11

**potuz** 01:08
What are the current implementations of KZG commitments out there? I know of <@203220829473996800>'s in Go, are there others?

**.vbuterin** 01:22
Any elliptic curve fast linear combination implementation is a KZG commitment implementation, no?

**potuz** 02:18
Yeah but I'm really looking for libraries to play with. I understand that most of the implementation details and optimization will be on the library dealing with the elliptic curve operations. But concretely fixing say a BLS implementation I want to see what libraries for KZG commitments are out there. I'm trying to think of ways that I may be useful (if ever) and want to weigh between implementation or specs and I want to give implementation a chance

**m.kalinin** 06:23
https://github.com/benjaminion/c-kzg

**potuz** 06:25
Oh thanks! That's pretty much what I was hoping I didn't need to do... Having it in C is great


### 2021-06-16

**g11tech** 08:06
do you mean a rolling setup with the other blockchains (that consume a setup) following that rolling setup (like till upto  `k` blocks back?) or just one time setup compute at a time, which is same as *participating in setup* where you can publish your contributing `[s^i]` which can be publically verified? just that the publishing board is now brokered by a blockchain => censorship resistance?

**nicolas.alhaddad** 14:15
I am talking about a rolling setup that never ends. The setup is secure as long as you have at least one honest party that deleted their s. The lengthier the trusted setup blockchain the more secure it is. Other projects, or blockchains can choose a block number that they are happy with and compute a trusted setup from the genesis block all the way to that block number.


### 2021-09-16

**zainab6779** 05:36
Hi,
I just wanted to know the formula for which the size of  the stateless client witness can be calculated.


### 2021-09-21

**.vbuterin** 06:50
You first figure out (i) how many **branches**, and (ii) how many **leaves** a witness in a block accesses.  Nodes that are in the same **suffix tree** (where the address and tree index are the same; see here https://notes.ethereum.org/@vbuterin/verkle_tree_eip#Header-values for the functions to calculate the address and tree index of different header/code/storage fields) only require a leaf for each node, and for every unique suffix tree you need a branch.

To convert the (branch count, leaf count) into a witness size, it depends on whether you want the average case or worst case number. In both cases, a leaf is 31 bytes. For average case length, you want:

 ```python
from math import log
def get_average_case_length(branch_count: int, leaf_count: int, tree_size: int) -> int:
    return (
        branch_count * (log(tree_size) - log(branch_count)) / log(256) +
        leaf_count
    ) * 32
```

For worst case length, you want:

```python
def get_worst_case_length(branch_count: int, leaf_count: int, tree_size: int) -> int:
    return (
        branch_count * (log(2**160 / branch_count) - log(branch_count)) / log(256) +
        leaf_count
    ) * 32
```

**.vbuterin** 06:55
Note that the worst case requires an attacker willing to burn 2**80 computational power, split equally among generating `branch_count` almost-160-bit collisions, to produce a worst case witness, so it's quite unrealistic.


### 2021-09-28

**zainab6779** 14:59
Thank you sir


### 2022-02-14

**rabia7933** 06:41
Hi, may I know how to form a polynomial for representing blockchain state?

**mratsim** 10:18
You mean a Verkle Tree?

**mratsim** 10:19
https://blog.ethereum.org/2021/12/02/verkle-tree-structure/
https://ethereum-magicians.org/t/proposed-verkle-tree-scheme-for-ethereum-state/5805


### 2022-07-17

**potuz** 20:21
<@203220829473996800> are the benches in <https://hackmd.io/@protolambda/eip-4844-implementer-notes> still relevant? I'm looking to see if I should implement the bindings to BLST or even KZG itself in Go assembly. The latter seems useless since the bottleneck is in BLS operations anyway, but still I suspect that BLST will do better than killic. It may be even worth it to port BLST to goassembly. We got about a 500% gain for the same sha256 assembly because of the overhead of cgo


### 2022-07-18

**protolambda** 09:41
Optimizations are welcome, but you should chat with <@550420431744794624> or <@862973562243252234> about the current state of BLST bindings development. The cgo overhead is indeed a bottleneck for integration into go-kzg, but there's a chance the BLST authors integrate the necessary KZG functions into their library, so the call overhead is reduced a lot (from 1000s of calls to just a handful). That said, I dislike CGO in general, so research into alternatives is great too.

**protolambda** 09:42
And we're going to use a verification optimization that reduces the verification cost by 10x or so, see https://github.com/ethereum/consensus-specs/pull/2915

**potuz** 11:15
Adding KZG to BLST is not too much effort but it's not clear to me that there would be any substantial gain over just writing the right bindings and using go-kzg or so. Porting BLST to goassembly would be a clear winner at least to Prysm and Geth but that's a large project and already porting hashtree was a pain in the butt


### 2022-09-25

**ja_0001** 23:39
https://github.com/ethereum/verkle-dev-website


### 2022-09-26

**ja_0001** 00:01
Question: When you say fast do you mean vector commitment ? 
Also, is it not Pedersen commitment fast enough ? But is not a KXG !? Both use Lagrange Polynomial. Actually I am incline to believe Pederson is fastest. I am still studying it. Any guideline for the comparison would be absolutely appreciated. Thanks.


### 2022-12-10

**nibnalin** 22:49
could anyone explain https://ethereum-magicians.org/t/eip-4844-shard-blob-transactions/8430/14?u=nibnalin from vitalik? my understanding is that it suggests that given a kzg commitment as public input and an opening as private input it is possible to verify the opening is correct inside a snark without performing a pairing operation? how would this work?
is he actually suggesting that the opening be verified outside the snark in a pairing run outside, generate the opening values and pass them into the snark? if so if there's a large multiopening wouldn't this get inefficient fast?  i suspect there's some PLONK specific trick im missing here


### 2022-12-11

**jsign** 16:46
(warn: i'm not an expert, so i might be corrected)
I think his point is that you should use that proof of equivalence trick to avoid doing inefficient calculations.

You have the `KZG_Commitment` and your `SNARKFriendly_Commitment`:
You need to prove that both commitments commit to the same polynomial first. You do that by generating that random point `hash(KZG_Commitment, SNARKFriendly_Commitment)`, and then showing that both commitments opening result in the same value. To do that, you do the KZG opening in the SC using a new precompile that will be available (so, no SNARK magic here). And, you do the same opening for `SNARKFriendly_Commitment` in your proof.

So.. after that you can claim that both `KZG_Commitment` and `SNARKFriendly_Commitment` are for the same polynomial. Now you can simply use your `SNARKFriendly_Commitment` in your SNARK proof to do whatever you want (no need to use KZG).
Since both are equivalent, then anything you prove to be true in the SNARK related to the polynomial is true for the KZG polynomial (because you proved they're the same polynomial).

This way you never had to do KZG verifications in SNARKs.

**nibnalin** 16:54
ah i see, sounds like generating the `SNARKfriendly_commitment` would be O(degree) extra work (either hashes or group operations, both rather expensive ops) for the prover — i was hoping he had a more efficient idea

**jsign** 17:05
The way I think about is that if you're someone using SNARKs for your application (e.g: zkEVMs), you have the freedom to use whatever polynomial commitment scheme and curves you want. So I see the `SNARKFriendly_Commitment` not really as a cost, but actually as freedom to make your own choices. This idea of proving equivalance simply decouples what was decided at the CL for blobs commitments, with what you want to use in your SNARK.

**jsign** 17:06
So I guess is maybe a tradeoff of making an extra proof of equivalence check (which yes, has a cost), but in return you can do your SNARK in other schemes or PCs you want.

**jsign** 17:08
Also, if in the future KZG is changed to another PC, probably you can use the same idea without breaking your snark (that much?).

**jsign** 17:10
<@329886426676199448> , https://notes.ethereum.org/@vbuterin/proto_danksharding_faq#How-exactly-do-ZK-rollups-work-with-the-KZG-commitment-efficiently

**nibnalin** 17:14
gotcha, this is very helpful, thanks!

**kevaundray** 22:39
Note that KZGCommitments do not require a pairing to be implemented in the snark for you to verify the opening, you would only need to verify the contents of the pairings are correct and then kick the actual pairings operation outside of the snark to the kzg verifier


### 2023-05-05

**kassandra.eth** 12:51
Hey quick question: In actual 4844 spec, we put the blob data segments into the points at the roots of unity right? so data is not encoded into the polynomial like `(1, data-chunk-1), (2, data-chunk-2)...` etc. but `(nth-root-of-unity, data-chunk-n)` is that correct ?

Also, in 4844 do we already use the 2D Extension for the KZG blob commitment or is that only in "full sharding"

Thanks in advance!

**mratsim** 13:04
> Also, in 4844 do we already use the 2D Extension for the KZG blob commitment or is that only in "full sharding"
It's not used yet.

**kassandra.eth** 13:05
And the roots of unity part ? 🙂


### 2023-05-06

**kevaundray** 21:54
You first find a root of unity omega such that omega^n = 1 

You then have (omega^i, data-chunk-i) 

n here is a power of 2 and the number of evaluations of your polynomial — 4096 for 4844


### 2023-05-07

**mratsim** 20:16
I think it would be helpful to have a paragraph or a blog post that disambiguate:
- `verify_kzg_proof_batch`: https://github.com/ethereum/consensus-specs/blob/v1.3.0/specs/deneb/polynomial-commitments.md?plain=1#L394
- `verify_kzg_multiproof`: https://github.com/ethereum/consensus-specs/blob/v1.3.0/specs/_features/sharding/polynomial-commitments.md?plain=1#L365

I assume the first one is related to Batch Opening in KZG10 paper https://www.iacr.org/archive/asiacrypt2010/6477178/6477178.pdf
but somehow Plonk https://eprint.iacr.org/2019/953.pdf mentions an efficient batch opening without refering to the one in the KZG10 paper so there are 2 different batch openings?

The last one is explained in https://dankradfeist.de/ethereum/2021/06/18/pcs-multiproofs.html
but it only mentions Verkle Trees for combining intermediate proofs.
AFAIK we aren't in a verkle tree scenario in the sharding spec (or maybe we are?)
[attachment: image.png]
[attachment: image.png]

**kevaundray** 21:47
I think the sharding documentation has not received as much scrutiny as the 4844 docs, so things there will probably change a lot.

So there is batch verification and batch opening, I usually refer to batch opening as aggregation, but it differs from person to person. I will just call it batch opening.

Batch verification will take N KZG proofs and instead of verifying each proof N times which will cost N pairings. It takes a random linear combination of all of the proofs and verified the combined proof using “1” pairing.

Batch opening has quite a few variations depending on what you are doing. In the plonk paper, we are batching polynomials which have been evaluated at the same point. This is why the denominator is still a linear polynomial. 

The KZG paper seems to be using the same batch opening strategy as halo2 where you are batching over different openings, so the denominator’s degree increases the more evaluation points you want to batch. In particular, it is \prod{x-i} where i is an evaluation point

**kevaundray** 21:48
Plonk also uses batch verification also because there are two opening proofs (for standard plonk)

Verkle tries use a slightly different batch opening algorithm though

**kevaundray** 21:49
(I haven’t read the sharding docs in detail btw, to answer any questions about it with 100% confidence)


### 2023-08-13

**mratsim** 17:54
I've drafted a binary format for trusted setups, available here:

- https://github.com/mratsim/constantine/blob/master/constantine/trusted_setups/README.md

cc <@592004585506340885> , <@427491045308235776> , <@203220829473996800> , <@415109946682769408> 

The goal is to standardize something usable from any language instead of having a specific version for C:
- https://github.com/ethereum/c-kzg-4844/blob/main/src/trusted_setup.txt
Or the spec version that requires json.

**jtraglia** 18:27
Nice 👍 will review tomorrow.


### 2023-08-14

**hsiaowei** 10:55
/cc <@550420431744794624> <@420951281910284289> for the ceremony and format design

**jtraglia** 14:51
I'm still reviewing, but here are some initial remarks. Posting individually in case you want to respond to a specific one.

**jtraglia** 14:51
It would be nice if the version field was terminated with a NUL byte so it could be treated as a string. Maybe steal some bytes from the protocol field & make the version field 8 bytes. This would also allow more version variations, such as "v1.2.3" (and a NUL byte).

**jtraglia** 14:51
Throughout the spec, integers should be explicity specified as unsigned. The sentence with "[0, n)" at the top of the metadata section isn't enough IMO.

**jtraglia** 14:52
The "fields" field should probably be renamed to "fields count"/"num fields"/etc for clarity.

**jtraglia** 14:52
Instances of "see dedicated section" should be more specific, point to the exact section.

**jtraglia** 14:52
I have some minor nits about consistent capitalization of field names & descriptions. Can elaborate later.

**jtraglia** 14:52
There's a missing period in "NUL bytes (0x00) Data" sentence, between ")" and "D".

**jtraglia** 14:53
I agree that things should be represented as little-endian, but I do have some concerns. Can discuss later.

**jtraglia** 14:56
Oh, also the formatting of the list in the "Quick algebra refresher" section is a little off.

**jtraglia** 19:51
After implementing this for c-kzg-4844, I have a few more remarks.

**jtraglia** 19:52
I didn't pick up that the g1 & g2 points were affines. I thought they were `blst_p1` & `blst_p2`.

**jtraglia** 19:53
I think it would be more natural to have the schema above each data, instead of grouped together.

**jtraglia** 19:57
So instead of {header, schema, schema, schema, data, data, data} it would be {header, schema, data, schema, data, schema, data}.

**jtraglia** 19:59
And yes, it is quite fast. For me it took ~400µs to load the trusted setup.

**jtraglia** 20:06
/cc <@862973562243252234> too.

**jtraglia** 21:07
Also, the example for metadata->version is misleading. Not a bad idea using u8's there.

**kevaundray** 21:46
Did a quick skim so can look again after these initial remarks 🙂 

**Montgomery representation**

I don't think we should expose montgomery representation because to me this is an un-necessary abstraction leak*. This was the case in gnark, for example, where it was exposed for performance reasons. Though they have since gotten rid of exposing montgomery in the API: https://github.com/Consensys/gnark-crypto/issues/276

The benefits of exposing montgomery form is performance, though if you don't expose montgomery form, then you no longer need to speak about whether its 32/64 bit limbs and you also don't need to distinguish between possible primes which do not use montgomery form because all of that would be an implementation detail behind the abstraction.

**Standard serialization**

A carry-on point from the previous one, most elliptic curves have a "standard" serialization strategy, do we have reason to not use it?

**Padding**

I don't have a strong opinion about this, just wondering if we should be padding the trusted setup for possible SIMD benefits without benchmarking?

**General beliefs and assumptions**

I'm under the assumption that the trusted setup will only be loaded upon startup, so once you get within a certain loading time, it only makes sense to apply optimizations as long as they do not leak abstractions. Perhaps there's reason to say that we have not achieved that loading time?


### 2023-08-15

**mratsim** 09:36
THe issue with this is that we need precise offsets for parallel loading and this can only be done after parsing the schemas.

**mratsim** 09:38
> A carry-on point from the previous one, most elliptic curves have a "standard" serialization strategy, do we have reason to not use it?

They don't, only BLS12-381 as a standard serialization strategy, BN254 for example does not.

> Montgomery representation

The advantage here is being able to memory-map the trusted setup file and so using zero memory even with a large file.

**mratsim** 09:38
very nice points, thanks

**kevaundray** 16:38
> BN254 for example does not.

Thats not been my experience -- all bn254 libraries that I've interacted with use the same serialization strategy with respects to the curve model

> even with a large file.

The files are not that large for us though right? Not refuting the benefits, just questioning if we need to break the abstraction here due to performance not being good

**mratsim** 17:38
Do you have a spec of BN254 serialization? I'm curious in particular of their compressed encoding and specifying the sign of the y coordinate.

**mratsim** 17:39
Yes in Ethereum KZG specific case, files are small.

But there are needs for much larger trusted setups (zkEVMs).

**kevaundray** 17:52
It was definitely omitted from the paper <https://eprint.iacr.org/2010/354.pdf> Either the proof of concept defined it or perhaps Zcash defined the "standard", I have not looked into the history tbh. Though I'd be surprised to find that most implementations of bn254 do not agree on a serialization format, even if its not explicitly written down somewhere

**kevaundray** 18:00
> But there are needs for much larger trusted setups (zkEVMs).
My understanding is that ZkEVMs are ran on quite beefy machines so perhaps this is not a concern for them? 

I can see the want for a canonical trusted setup format instead of everyone using an ad-hoc version, I'm just a stickler for breaking abstractions especially in the name of performance 😅

**mratsim** 18:03
AFAIK, they don't need to interop.

The one used in the EVM only need to parse big-endian EVM inputs.

But I'm not aware of any over the wire interop, though I didn't check blockchains besides Zcash and Ethereum. Maybe something is available in Cosmos or Polkadot.

**mratsim** 18:07
I agree on the careful breaking abstraction, but Montgomery representation, with little-endian 64-bit limbs is what everyone does internally so ¯\_(ツ)_/¯.

And for the big-endian folks (MIPS is still alive? s390x?) they need conversion anyway.


### 2023-09-11

**nishant0** 16:06
For both the go-kzg and c-kzg libraries is there any plan to allow different sizes of blobs in them ? The reason I am asking is because blob sizes are hardcoded to the values in the mainnet config( 131072 ), however the minimal config has it at 128 bytes. Due to this reason testing 4844 with the minimal config would be impossible, so I was wondering if there is a way around this in either go/c kzg.

**pawandhananjay** 18:30
in ckzg, you can set the FIELD_ELEMENTS_PER_BLOB value in the Makefile. So setting it to 4 would indirectly set the BYTES_PER_BLOB to be 128. There seem to be go options for setting it https://github.com/ethereum/c-kzg-4844/tree/main/bindings/go#minimal

**nishant0** 20:55
Ty, using ckzg with the flag will make building for minimal testing messy but i can give it a try. Would like something similar with go-kzg as that is what we appear to be using primarily

**pawandhananjay** 21:18
we had the same issue. To get around it, we are importing 2 separate libraries in lighthouse, one with mainnet params and one with minimal params. It's messy but kinda works. 
There's some talk about changing ckzg to work with runtime values for FIELD_ELEMENTS_PER_BLOB https://github.com/ethereum/c-kzg-4844/pull/352

**nishant0** 21:23
Ty, i hope we have that in soon. Some runtime toggle would make testing much easier

**potuz** 22:35
I've raised this issue a long ago on the TG channel (cc <@592004585506340885> ). Most of our testing is on minimal configs on e2e. It'd be nice to have this on go-kzg as well, any hope of this?

**jtraglia** 23:52
Yeah I'm pushing to get that runtime toggle PR merged. It will allow both presets to be used without any extra build flags. The blob size will be determined by the trusted setup. If this is something that you'd want, I suggest making a comment on that PR.


### 2023-09-17

**mratsim** 09:09
I've finished adding a fully independent, KZG / EIP-4844 implementation in Constantine:

- https://github.com/mratsim/constantine/blob/7b64f85/constantine/ethereum_eip4844_kzg_polynomial_commitments.nim

It passes all the (big-endian v1.4.0-beta) test vectors.

Next step is adding parallelization and a C API (and Rust and Go).


### 2023-09-18

**0xraino** 15:42
How can the basis of an IPA polynomial commitment be agreed upon without a trusted setup? Couldn't the party proposing the basis generate a `g_1` from a `g_0` so they know the discrete log?

**dragan2836472** 16:09
This article explains deriving generators for pedersen used in verkle tries EIP:
https://hackmd.io/1RcGSMQgT4uREaq1CCx_cg?view


### 2023-11-18

**potuz** 11:23
<@&595685821026271242>


### 2023-12-06

**mratsim** 09:08
Some benches on EIP-4844
[attachment: image.png]

**mratsim** 09:08
Table:
[attachment: image.png]

**mratsim** 09:26
investigating blob_to_kzg_commitment speed, but the raw 4096 speed has this perf characteristic
[attachment: image.png]


### 2023-12-07

**mratsim** 06:44
bench had an initialization bug of the blobs, fixed benches
[attachment: image.png]

**mratsim** 07:16
and another fix on parallel batched blob verification, I was only parallelizing preprocessing, not the verification itself:

https://github.com/mratsim/constantine/pull/304

This is a laptop low-power 8-cores CPU (Ryzen 7840U)
[attachment: image.png]

