potuz | 2025-01-07 18:16:20 UTC | #1

# Faster block/blob propagation in Ethereum

Acknowledgements to @n1shantd, @ppopth and Ben Berger for discussions and feedback on this writeup and @dankrad for many useful discussions. 

## Abstract
We propose a change on the way we broadcast and transfer blocks and blobs in the P2P network, by using random linear network coding. We show that we can theoretically distribute the block consuming 5% of the bandwidth and with 57% of the number of network hops (thus half the latency per message) of the time it takes on the current gossipsub implementation. We provide specific benchmarks to the computational overhead. 

## Introduction

The current [gossipsub](https://github.com/libp2p/specs) mechanism for distribution of blocks roughly works as follows. The proposer picks a random subset (called its *Mesh*) of `D=8` peers among all of its peers and broadcasts its block to them. Each peer receiving a block performs some very fast preliminary validation: mostly signature verification, but most importantly not including state transition nor execution of transactions. After this fast validation, the peer rebroadcasts its block to another `D` peers. There are two immediate consequences from such a design:
- Each hop adds at least the following delay: one full block transfer from one peer to the next one (including both network ping latency, essentially bandwidth independent, plus transfer of the full block, bound by bandwidth). 
- Peers broadcast unnecessarily a full block to other peers that have already received the full block. 

We propose to use [random linear network coding](https://ieeexplore.ieee.org/document/1228459) (RLNC) at the broadcast level. With this coding, the proposer would split the block in `N` chunks (eg. `N=10` for all simulations below) and instead of sending a full block to ~8 peers, it will send a single chunk to ~40 peers (not one of the original chunks, but rather a random linear combination of them, see below for privacy considerations). Peers still need to download a full block, or rather `N` chunks, but they can get them in parallel from different peers. After they have received these `N` chunks that each is a random linear combination of the original chunks composing the original block, peers need to solve a linear system of equations to recover the full block. 

A proof of concept [implementation](https://github.com/potuz/rlnc_poc) highlights the following numbers
- Proposing a block takes extra 26ms that are CPU bound and can be fully parallelized to less than 2ms on a modern laptop (Apple M4 Pro)
- Verifying each chunk takes 2.6ms. 
- Decoding the full block takes 1.4ms. 
- With `10` chunks and `D=40`, each node sends half the data than with current gossipsub and the network broadcasts a 100KB block in half the time with benefits increasing with block size.  

## The protocol
For an in-depth introduction to network coding we refer the reader [op. cit.](https://ieeexplore.ieee.org/document/1228459) and [this textbook](https://www.amazon.com/Network-Coding-Introduction-Tracey-Ho/dp/052187310X). We here mention minimal implementation details for the proof of concepts benchmarks cited above. In the case of block propagation (~110KB), latency or number of network hops dominate the propagation time, while in the case of large messages like blobs in full DAS, bandwidth dominates the propagation time.

We consider a finite field $\mathbb{F}_p$ of prime characteristic. In the example above we choose the Ristretto scalar base field as implemented by [the curve25519-dalek](https://doc.dalek.rs/curve25519_dalek/) rust crate. The proposer takes a block, which is an opaque byte slice, and interprets it as a vector of elements in $\mathbb{F}_p$. A typical ethereum block is about $B = 110KB$ at the time of writing, given that each Ristretto scalar takes a little less than 32 bytes to encode, a block takes about $B/32 = 3520$ elements of $\mathbb{F}_p$. Dividing into `N=10` chunks, each chunk can be viewed as a vector in $\mathbb{F}_p^{M}$, where $M \sim 352$. The block is thus viewed as $N$ vectors $v_i \in \mathbb{F}^M_p$, $i=1,...,N$. The proposer chooses a subset of $D\sim 40$ peers at random. To each such peer it will send one vector of $\mathbb{F}_p^M$ together with some extra information to validate the messages and prevent DOS on the network. We explain the proposer 

### The Proposer
We will use Pedersen commitments to the Ristretto elliptic curve $E$ as implemented by the above mentioned rust crate. We assume that we have already chosen at random a trusted setup of enough elements $G_j \in E$, $j = 1, ..., K$ with $K \gg M$. We choose a standard basis $\{e_j\}_{j=1}^M$ for $\mathbb{F}_p^M$. So each vector $v_i$ can be written uniquely as 

$v_i = \sum_{j=1}^M a_{ij} e_j,$

for some scalars $a_{ij} \in \mathbb{F}_p$. To each vector $v_i$ we have a Pedersen commitment

$ C_i = \sum_{j=1}^M a_{ij}G_j \in E. $

Finally for each peer in the subset of size $D \sim 40$ the proposer chooses uniformly random a collection of scalars $b_i$, $i=1, ...,N$ and sends the following information to the peer
1. The vector $v = \sum_{i=1}^N b_i v_i \in \mathbb{F}_p^M$. This is of size $32M$ bytes and it's the content of the message. 
2. The $N$ commitments $C_i$, $i=1,...,N$. This is $32N$ bytes. 
3. The $N$ coefficients $b_i$, $i=1, ...,N$. This is $32N$ bytes. 
4. A BLS signature to the hash of the $N$ commitments $C_1 || C_2 || ... || C_N$, this is $96$ bytes. 

A *signed message* is the collection of elements 1--4 above. We see that there are $64N \sim 640$ extra bytes sent on each message as a sidecar. 

### Receiving Peers

When a peer receives a message as in the previous section, the verification goes as follows
- It verifies that the signature is valid for the proposer and the hash of the receiving commitments. 
- It writes the receiving vector $v = \sum_{j=1}^M a_j e_j$ and then computes the Pedersen commitment $C = \sum_{j=1}^M a_j G_j$. 
- The received coefficients $b_i$ are a claim that $v = \sum_{i=1}^N b_i v_i$. The peer computes $C'= \sum_{i=1}^N b_i C_i$, and then verifies that $C = C'$. 

Peers keep track of the messages that they have received, say they are the vectors $w_i$, $i = 1,...,L$ for $L < N$. They generate a subspace $W \subset \mathbb{F}_p^M$. When they receive $v$, they first check that if this vector is in $W$. If it is, then they discard it as this vector is already a linear combination of the previous ones. The key of the protocol is that this is very unlikely to happen (for the numbers above the probability of this happening is much less than $2^{-256}$). As a corollary of this, when the node has received $N$ messages, then it knows that it can recover the original $v_i$, and thus the block, from the messages $w_i$, $i=1,...,N$. 

Notice also that there is only one signature verification that is needed, all incoming messages have the same commitments $C_i$ and the same signature over the same set of commitments, thus the peer may cache the result of the first valid verification. 

### Sending Peers

Peers can send chunks to other peers as soon as they receive one chunk. Suppose a node holds $w_i$, $i=1,...,L$ with $L \leq N$ as in the previous section. A node also keeps track of the scalar coefficients they received, thus they know the chunks they hold satisfy
$ w_i = \sum_{j=1}^N b_{ij} v_j \quad \forall i,$
for some scalars $b_{ij} \in \mathbb{F}_p$ they save in their internal state. Finally, nodes also keep the full commitments $C_i$ and the signature from the proposer that they have validated when they validated the first chunk they received. 

The procedure by which a node sends a message is as follows. 
- They choose randomly $L$ scalars $\alpha_i \in \mathbb{F}_p$, $i=1,...,L$. 
- They form the chunk $w = \sum_{i=1}^L \alpha_i w_i$. 
- They form the $N$ scalars $a_j$, $i=1,...,N$ by 
$ a_j = \sum_{i=1}^L \alpha_i b_{ij}, \quad \forall j=1,...,N. $

The message they send consists of the chunk $w$, the coefficients $a_j$ and the commitments $C_i$ with the signature from the proposer. 

## Benchmarks

The protocol has some components that are in common with gossipsub, for example the proposer needs to make one BLS signature and the verifier has to check one BLS signature. We record here the benchmarks of the operations that need to be carried in addition to the usual gossipsub operations. These are the CPU *overhead* that the protocol has on nodes. Benchmarks have been carried on a Macbook M4 Pro laptop and on an Intel i7-8550U CPU @ 1.80GHz. 

Parameters for these benchmarks were $N=10$ for the number of chunks and the total block size was considered to be 118.75KB. All benchmarks are single threaded and all can be parallelized 

### Proposer
The proposer needs to perform $N$ Pedersen commitments. This was benchmarked to be 

| Timing | Model |
| ------ | ----- |
| [25.588 ms 25.646 ms 25.715 ms] | Apple |
| [46.7ms 47.640 ms 48.667 ms] | Intel |

### Nodes
A receiving node needs to compute 1 Pedersen commitment per chunk and perform a corresponding linear combination of the commitments supplied by the proposer. The timing for these were as follows

| Timing | Model |
| ------ | ----- | 
| [2.6817 ms 2.6983 ms 2.7193 ms] | Apple | 
| [4.9479 ms 5.1023 ms 5.2832 ms] | Intel | 

When sending a new chunk, the node needs to perform a linear combination of the chunks it has available. Timing for these were as follows

| Timing | Model | 
| ------ | ----- |
| [246.67 µs 247.85 µs 249.46 µs] | Apple |
| [616.97 µs 627.94 µs 640.59 µs] | Intel | 

When decoding the full block after receiving $N$ chunks, the node needs to solve a linear system of equations. Timings were as follows

| Timing | Model | 
| ------ | ----- | 
| [2.5280 ms 2.5328 ms 2.5382 ms] | Apple | 
| [5.1208 ms 5.1421 ms 5.1705 ms] | Intel | 

### Overall CPU overhead. 
The overall overhead for the proposer on the Apple M4 is 26ms single threaded while for the receiving nodes it is 29.6ms single threaded. Both processes are fully parallelizable. In the case of the proposer, it can compute each commitment in parallel, and in the case of the receiving node these are naturally parallel events since the node is receiving the chunks in parallel from different peers. Running these process in parallel on the Apple M4 leads to 2.6ms in the proposer side and 2.7ms in the receiving peer. For real life applications it is reasonable to consider these overheads as zero compared to the network latencies involved. 

### Optimizations
Some premature optimizations that were not implemented consist on inverting the linear system as the chunks come, although the proof of concept cited above does keep the incoming coefficient matrix in Echelon form. Most importantly, the random coefficients for messages do not need to be in such a large field as the Ristretto field. A small prime field like $\mathbb{F}_{257}$ suffices. However, since the Pedersen commitments take place in the Ristretto curve, we are forced to perform the scalar operations in the larger field. The implementation of these benchmarks chooses small coefficients for the linear combinations, and these coefficients grow on each hop. By controlling and choosing the random coefficients correctly, we may be able to bound the coefficients of the linear system (and thus the bandwidth overhead in sending the blocks) to be encoded with say 4 bytes instead of 32. 

The simplest way to perform such optimization would be to work over an elliptic curve defined over $\mathbb{F}_q$ with $q = p^r$ for some small prime $p$. This way the coefficients can be chosen over the subfield $\mathbb{F}_p \subset \mathbb{F}_q$. 

**Privacy considerations** the implementation in the PoC linked above considers that each node, including the proposer, picks small coefficients to compound its linear transformation. This allows a peer receiving a chunk with small coefficients to recognize the proposer of the block. Either the optimization above is employed to keep all coefficients small by performing an algorithm like Bareiss' expansions or we should allow the proposer to choose random coefficients from the field $\mathbb{F}_p$. 

## Simulations

We performed simulations of block propagation under some simplifying assumptions as follows. 
- We choose a random network modeled as a directed graph with 10000 nodes and each node having $D$ peers to send messages to. $D$ is called the *Mesh size* in this note and was chosen varying on a large range from 3 to 80. 
- Peers where chosen randomly and uniformly on the full node set. 
- Each connection was chosen with the same bandwidth of $X$ MBps (this is typically assumed to be $X=20$ in Ethereum but we can leave this number as a parameter)
- Each network hop, incurs in an extra constant latency of $L$ milliseconds (this is typically measured as $L=70$ but we can leave this number as a parameter)
- The message size is assumed to be $B$ KB in total size. 
- For the simulation with RLNC, we used $N=10$ chunks to divide the block. 
- Each time a node would send a message to a peer that would drop it because of being redundant (for example the peer already had the full block), we record the size of the message as *wasted bandwidth*. 

### Gossipsub

We used the number of peers to send messages $D=6$. We obtain that the network takes 7 hops in average to propagate the full block to 99% of the network, leading to a total propagation time of 
$ T_{\mathrm{gossipsub, D=6}} = 7 \cdot (L + B/X), $
in milliseconds. 

![gossipsub-total-theorical](upload://4whrD5Qp6y0ssxMKO8GdIw21K3L.png)

With $D=8$ the result is similar 
$T_{\mathrm{gossipsub, D=8}} = 6 \cdot (L + B/X), $
The wasted bandwidth is $94,060 \cdot B$ for $D=6$ and $100,297 \cdot B$ for $D=8$.  

For low values of $B$, like the current Ethereum blocks, latency dominates the propagation, while for larger values, for example propagating blobs after peer-DAS, bandwidth becomes the main factor. 

### RLNC

#### Single chunk per peer
With random linear network coding we can use different strategies. We simulated a system in which each node will only send a single chunk to all of the peers in their mesh of size $D$, this way we guarantee that the latency incurred is the same as in gossipsub: a single latency cost of $L$ milliseconds per hop. This requires the mesh size to be considerably larger than $N$, the number of chunks. Notice that for a gossipsub mesh size of $D_{gossipsub}$ (for example $8$ in current Ethereum), we would need to set $D_{RLNC} = D_{gossipsub} \cdot N$ to consume the same bandwidth per node, this would be $80$ with the current values. 

With a much more conservative value of half this bandwidth, that is $D=40$ we obtain 
$T_{RLNC, D=40} = 4 \cdot \left(L + \frac{B}{10 X} \right), $
with a wasted bandwidth of $29,917\cdot B$. Assuming the same bandwidth as today we obtain with $D=80$ we get the impressive 
$T_{RLNC, D=80} = 3 \cdot \left(L + \frac{B}{10 X} \right), $
with a wasted bandwidth of $28,124\cdot B$, which is 28% of the corresponding wasted bandwidth in gossipsub.

#### Differences

For the same bandwidth sent per node, we see that the propagation time differs both by dividing the latency in two (there are 3 hops vs 6) and by propagating the block faster consuming a tenth of the bandwidth per unit of time. In addition the wasted bandwidth by superfluous messages gets slashed to 28% of the gossipsub wasted messages. Similar results are obtained for propagation time and wasted bandwidth but reducing the bandwidth sent per node by a half.

In the lower block size end, latency is dominant and the 3 hops vs 6 on gossipsub make most of the difference, in the higher block size end, bandwidth performance is dominant. For much larger blocksizes CPU overhead in RLNC gets worse, but given the order of magnitude of the transmission times, these are negligible. 

![rlnc-gossipsub](upload://ntTmq5iwA5qk6EEUzuuDwf19nP9.png)

#### Multiple chunks per peer
In the single chunk per peer approach in production, nodes with higher bandwidth could choose to broadcast to more peers. At the node level this can be implemented by simply broadcasting to all the current peers and node operators would simply chose the number of peers via a configuration flag. Another approach is to allow nodes to send multiple chunks to a single peer, sequentially. The results of these simulations are exactly the same as the above, but with much lower $D$ as expected. For example with $D=6$, which would never broadcast a full block in the case of a single chunk sent per peer. The simulation takes 10 hops to broadcast the full block. With $D=10$ the number of hops is reduced to 9. 

## Conclusions, omissions and further work

Our results show that one expects considerable improvement in both block propagation time and bandwidth usage per node if we were to use RLNC over the current routing protocol. These benefits become more apparent the larger the block/blob size or the shorter the latency cost per hop. Implementation of this protocol requires substantial changes to the current architecture and it may entail a new pubsub mechanism altogether. In order to justify this we may want to implement the full networking stack to simulate under [Shadow](https://shadow.github.io/). An alternative would be to implement Reed-Solomon erasure coding and routing, similar to what we do with Peer-DAS. It should be simple to extend the above simulations to this situation, but [op. cit](https://ieeexplore.ieee.org/document/1228459) already includes many such comparisons.

-------------------------

MarcoPolo | 2025-01-07 17:51:29 UTC | #3

This is very cool. I really like the combination of Pedersen commitments and RLNC. I'll try to port this to go-libp2p soon to play with it.

A couple of questions, forgive me if they are obvious:
- How hard is it to generate an fake valid chunk/vector? In other words, if I wanted to send a peer a vector $v$ that results in a valid commitment, but is not actually generated from the source data, how hard would that be?
- Perhaps relatedly, how hard is it to have two different source blocks that have the same $N$ commitments? Does the hash of the $N$ commitments serve as a unique fingerprint to the data as a typical cryptographic hash does?

Thanks for sharing.

One more note: some of the Math formatting seems to not have rendered correctly in the post.

-------------------------

potuz | 2025-01-07 18:13:45 UTC | #4

Hi! great to see someone from libp2p here. We'll have a Go version of the poc shortly (currently clogged with other work) and hopefully we'll be able to put on Shadow/Devnets soon. But indeed it may be better if the chunking/committing part of the broadcast is actually handled by libp2p instead of clients directly. I haven't thought much about implementation details. 

> How hard is it to generate an fake valid chunk/vector?

This is computationally hard in principle if we believe that computing logarithms is hard. That is, you can't really find an invalid chunk that results in a valid commitment. 

> Perhaps relatedly, how hard is it to have two different source blocks that have the same 
N commitments? 

Same as above. 

> Does the hash of the  N commitments serve as a unique fingerprint to the data as a typical cryptographic hash does?

Yes, correct, so in order to have two conflicting blocks you'd need to find two blocks whose commitments hash to the same thing. You could grind either the commitments or the block. 

Notice that other data has to be added to the hash eventually, for blocks for example, we will probably need to add the slot number and even the parent block root for example. 

> some of the Math formatting seems to not have rendered correctly in the post.

Thanks for this, most probably I just copied/pasted from Hackmd and ethresear.ch does not support same Latex, will go over this.

-------------------------

Nashatyrev | 2025-01-09 15:53:14 UTC | #5

Wow, great write up! Thank you!

> chosen at random a trusted setup of enough elements

Is it correct that these generators are just randomly selected to be global constants and don't require setup ceremony? If yes, then the 'trusted setup' term sounds a bit confusing to me because is usually seen in the context of 'ceremony'

> A *signed message* is the collection of elements 1–4 above.

We may think of a dedicated 'message header' which would contain common data for all chunks. It could be commitments vector (element 2), signature (element 4), and probably other data like block slot, hash etc. The header might be included just with the first chunk sent for a specific message to a specific peer. All other chunks would need only header reference. 

>If it is, then they discard it as this vector is already a linear combination of the previous ones. The key of the protocol is that this is very unlikely to happen (for the numbers above the probability of this happening is much less than 2^{-256}2−2562^{-256}

Not sure, but it seems that in a real protocol there would be more 'duplicates' (linear combinations) as first few chunks revealed by a publisher to the network would result in a prevailing number of their distinct  linear combinations flying around. 

> further work

For me it looks like having this coding+commitment combination opens really cool perspective of developing a pubsub protocol which would approach maximal potential effectiveness. 

This kind of protocol may also benefit from unreliable messaging (ether bare UDP or datagram feature inside QUIC) if it would be possible to fit a single chunk into packet size. 

I was developing quite similar approach but haven't managed to come up with the right coding+commitment scheme combination. I have a libp2p protocol implementation for that (abstracted from coding and commitment) and did some simulations with it, so I could probably adopt it to your approach and make some tests.

-------------------------

potuz | 2025-01-09 17:22:49 UTC | #6

> Is it correct that these generators...

Yes this is correct, I don't really know the terminology but yes, this needs to be some collection of randomly picked elements whose logarithms are not known and they are constant. 

> We may think of a dedicated ‘message header’...

Yes indeed, for blocks you need the slot for sure and perhaps the parent root depending on design.

> ...as first few chunks revealed by a publisher to the network would result in a prevailing number of their distinct linear combinations flying around.

Not really, even the proposer will send a different random linear combination of chunks to each one of its peers (or D many of them). There are still design decisions to be made like whether nodes send 1 chunk to 40 peers or send 2 chunks to 20 and so forth. Nodes may send a single message to their peers or send a new random linear combination every time that they receive a new valid message. At any rate, the probability of getting a linearly dependent chunk is almost zero unless you already have received the full block. This is the real power of RLNC. 

> so I could probably adopt it to your approach and make some tests.

This would be amazing! We're working on having this implemented in Prysm to test on Shadow and I think Lighthouse will test too, it shouldn't take long to see if it's viable for blocks. I'm confident it's great for blobs, but the gains for blocks is not so obvious as it depends on latency.

-------------------------

Nashatyrev | 2025-01-10 10:04:24 UTC | #7

[quote]
this needs to be some collection of randomly picked elements whose logarithms are not known and they are constant.
[/quote]

So it could potentially be generated with something like `hash_to_curve` function:  `G[i] = hash_to_curve("setup-domain-$i")`? 

[quote]
There are still design decisions to be made like whether nodes send 1 chunk to 40 peers or send 2 chunks to 20 and so forth.
[/quote]

I have a [write-up](https://hackmd.io/@nashatyrev/rkXUsFD5a) where I try to come up with an optimal theoretical pubsub strategy. According to reasonings there every node needs to try sending distinct chunks to distinct peers to achieve the maximum effect. But of course in practice it may differ. 

[quote]
Not really, even the proposer will send a different random linear combination of chunks to each one of its peers
[/quote]

Right, a proposer would send independent chunks. But let's assume we have 0 latency (for simplicity) and some specific dissemination strategy when different chunks (random linear combinations) are transmitted to different nodes. When the proposer is transmitting  let's say the chunk #5 (to a node-5), the chunk #0 would be already known to 16 nodes, chunk #1 would be known to 8 nodes, etc. Because when a node receives its first chunk it would better forward this single chunk than wait for one or more others. Thus you would likely have prevailing number of chunks #0, #1, and random linear combination of #0 and #1 at some point.

But I think that would definitely depend on the specific dissemination strategy and would be clearly identifiable by a simulation.

-------------------------

potuz | 2025-01-10 12:20:47 UTC | #8

> the chunk #0 would be already known to 16 nodes, chunk #1 would be known to 8 nodes, etc. Because when a node receives its first chunk it would better forward this single chunk than wait for one or more others.

So this is part of the design decisions. This specific strategy is the one employed in the simulations and it's already accounted for the dramatic reduction on wasted bandwidth. In fact the simulation was brutal in order to not incur twice in latency nodes simply send one message and never again. I think in real life production nodes will pick a new random linear combination to send to peers every time they import a new chunk, and probably make D be smaller then. We'll tweak this when we have the Shadow simulation ready.

-------------------------

potuz | 2025-01-13 18:33:00 UTC | #9

I've been told that there are quite a few patents regarding RLNC, [this one for example](https://patentcenter.uspto.gov/applications/13267764) covers distributed data storage, not exactly this application but there's many there in [Google Patents](https://patents.google.com). Patent laws is not my area of expertise, someone else would have to look at this.

-------------------------

chrmatt | 2025-01-16 17:13:38 UTC | #10

Great article! One I thing I don't follow is how the Pedersen commitments are used. It seems one can only fully verify the validity after receiving enough junks to reconstruct the message? In that case, one can just verify the proposer signature directly without the need for commitments? I think what is desirable is that a peer can verify whether a single chunk is valid (and thus forward or not) without waiting for other chunks. Another challenge is that receiver may not be able to reconstruct the original message if too many invalid chunks are received. I also don't see how the Pedersen commitment prevents this.

As a shameless self-promotion, I also recommend looking at this academic paper from some time ago that is based on the same idea: [Asymptotically Optimal Message Dissemination
 with Applications to Blockchains](https://eprint.iacr.org/2022/1723.pdf). It works with Merkle trees instead of Pedersen commitments, which could be more efficient and more robust.

-------------------------

potuz | 2025-01-16 18:38:27 UTC | #11

The Pedersen commitments are used to verify that a single chunk is valid before forwarding any linear combination obtained from it.  The reason being that the receiver is computing the Pedersen commitment to the supposed linear combination and checking that it coincides with the expected linear combination of the proposer signed Pedersen commitments. I don't think Merkle proofs would work here, we need any Hash function that is additive.

-------------------------

chrmatt | 2025-01-16 19:35:07 UTC | #12

I think verification of a single chunk is missing from the protocol description? This should be part of the "Sending Peers" section I think, but I don't see how this verification works there.

As a related question, why do the sending peers form a new chunk via a linear combination instead of just re-sending the chunk they've received?

The protocol in the paper I've cited above roughly works as follows: The proposer generates chunks of the original message, a Merkle-tree hash of all the chunks, and for each chunk, a Merkle proof that this chunk is one of the original ones. It then sends different chunks to different peers, together with the Merkle hash and the proof for this particular chunk. When a party receives a chunk, that party can verify the Merkle proof to check that this chunk indeed is one of the original ones. In that case, it forwards the chunk to its peers. Whenever sufficiently many chunks have been received, the original message can be recovered.

-------------------------

zincoshine | 2025-01-17 15:11:58 UTC | #13

[quote="potuz, post:1, topic:21370"]
We propose to use [random linear network coding ](https://ieeexplore.ieee.org/document/1228459) (RLNC) at the broadcast level. With this coding, the proposer would split the block in `N` chunks (eg. `N=10` for all simulations below) and instead of sending a full block to ~8 peers, it will send a single chunk to ~40 peers (not one of the original chunks, but rather a random linear combination of them, see below for privacy considerations). Peers still need to download a full block, or rather `N` chunks, but they can get them in parallel from different peers. After they have received these `N` chunks that each is a random linear combination of the original chunks composing the original block, peers need to solve a linear system of equations to recover the full block.
[/quote]

Am I correct in assuming that this method is a variant of Rateless IBLT (https://dl.acm.org/doi/pdf/10.1145/3651890.3672219)? Would we achieve more improvement both of these are implemented together?

-------------------------

potuz | 2025-01-17 17:23:38 UTC | #14

Honeslty I do not see how this is a variant. Both share randomness,  redundancy and encoding as methods to improve reliability in data transfer. But they seem to solve different problems. If anything perhaps IBLT could be used as you suggest in parallel to RLNC, as a replacement to RS encoding for example for blobs. I don't know of the topic to say anything on the matter.

-------------------------

potuz | 2025-01-17 17:12:28 UTC | #15

[quote="chrmatt, post:12, topic:21370"]
I  think verification of a single chunk is missing from the protocol description? This should be part of the “Sending Peers” section I think, but I don’t see how this verification works there.
[/quote]

The verification is in this snippet of the doc

![fo|690x174](upload://eQz9m1uYmPbA3XUwoGWBrPz9X4B.jpeg)

-------------------------

chrmatt | 2025-01-17 18:18:59 UTC | #16

[quote="potuz, post:15, topic:21370"]
The verification is in this snippet of the doc
[/quote]

Ah, yes, sorry. I misread "When a peer receives a message as in the previous section" to mean that this is done after receiving the full message, i.e., enough chunks...

But if this and the re-sending is done for every individual chunk, this means in particular that when a peer receive the first chunk, it will just send (a multiple of) this chunk to its peers. Hence, it is in the same subspace as the original chunk. So this will be discarded by all peers who have received the same chunk, which has much higher probability than the claimed $2^{-256}$.

-------------------------

potuz | 2025-01-19 21:47:46 UTC | #17

As discussed above there are design decisions to make as to when/how peers resubmit messages. However, notice that the proposer sends also random chunks to each peer so any rebroadcast is anyway highly probably a new message to any other peer on the first rebroadcast. By the time there is a second hop there are high chances that those nodes already have a two dimensional space. As Anton noted above, this has to be benchmarked and studied to check the best rebroadcasting tactics.

-------------------------

jtremback | 2025-01-23 21:19:14 UTC | #18

[quote="potuz, post:11, topic:21370"]
The Pedersen commitments are used to verify that a single chunk is valid before forwarding any linear combination obtained from it.
[/quote]

What is the underlying reason for doing this? Is it just to keep nodes from gossiping crap?

-------------------------

potuz | 2025-01-24 13:01:33 UTC | #19

Yes, otherwise nodes could make nodes decode the wrong block and only after downloading all chunks and decoding the node would be able to find out that the data was bogus. Even worse, a single chunk could cause this so the node wouldn't be able to even know which peer was malicious. Also since nodes rebroadcast chunks, a single malicious operator could exponentiate it's DOS attack on the network.

-------------------------

MedardDuffy | 2025-01-28 15:14:13 UTC | #21

It is great to see our RLNC work highlighted! RLNC is indeed optimal for gossip in terms of propagation speed, as detailed in this paper: S. Deb, M. Médard and C. Choute, "Algebraic gossip: a network coding approach to optimal multiple rumor mongering," in *IEEE Transactions on Information Theory* , vol. 52, no. 6, pp. 2486-2507, June 2006. 

Early this year, my co-authored book, *Network Coding for Engineers*, will be published by IEEE Press. It provides a detailed explanation of RLNC along with clear implementation examples. I hope the community interested in this technology finds it useful.

-------------------------

MedardDuffy | 2025-01-28 15:22:15 UTC | #22

It is not rateless IBLT, which is an end-to-end coded hash. RLNC, like pretty much all codes, IBLT included, provides a hash.

-------------------------

CPerezz | 2025-01-28 23:19:30 UTC | #23

Thanks so much for this nice post! It was a pleasant and interesting read! And definitely a really nice proposal!

[quote="potuz, post:1, topic:21370"]
A small prime field like $\mathbb{F_{2^{257}}}$
[/quote]
How is this a small field? Is almost the order of the scalar one of Ristretto or 25519 already ($2^{255}-19$).

I wonder if in general you have explored other commitment schemes. If the SRS (trusted setup) is a must-have, then seems only KZG is the other viable option.
- I wonder if this could be done differently to avoid using EC-based stuff in the networking layer(considering there are plans to migrate to PQ primitives). I'm thinking about [Ajtai commitments](https://dl.acm.org/doi/10.1145/237814.237838) mostly. But there could be other things worth exploring. Just need to be sure I understand all the properties that this requires to a commitment scheme.
- Also, worth considering using on the "Don't care about PQ case" something like: https://eprint.iacr.org/2020/009. This allows us to have curves that have extremely tiny fields, yet give us 128-bit security. Thus, enabling us to have all the benefits of small fields with the properties like hash-to-curve etc.. 


As for RLNC this is definitely a really nice option for gossiping! 

[quote="potuz, post:1, topic:21370"]
The simulation takes 10 hops to broadcast the full block. With D=10D=10D=10 the number of hops is reduced to 9.
[/quote]
I think it's also important to highlight this metric. RLNC saves us bandwidth undeniably. And it definitely seems to improve converging times. ie. time it takes to the majority of the network to be in sync on latest state sent.
Do you envision any possible improvements in that part? Is already RLNC addressing this problem too? Hence we just ignore this?

-------------------------

potuz | 2025-01-29 12:52:30 UTC | #24

[quote="CPerezz, post:23, topic:21370"]
How is this a small field? Is almost the order of the scalar one of Ristretto or 25519 already (2^{255}-192255−192^{255}-19).
[/quote]

Apologies, I meant that if we had a field with a small prime characteristic (in the above case 2) then we could have the coefficients be in F_{p^k} and the commitments in F_{p^r} with k << r. This way the commitments are still secure while the coefficients that go over the wire are smaller. For p = 2 I think k = 8 works fine, while still we can use r=256 for secure commitments. 

I haven't considered any other commitment schemes yet and I'm happy and open to look for any of them. The abstract properties I'd like to have are
- Coefficients need to be small (1 byte is enough)
- Commitments can be larger but the smaller the better while maintaining security (I suspect it's hard to do better than 32 bytes here

[quote="CPerezz, post:23, topic:21370"]
Do you envision any possible improvements in that part? I
[/quote]
Yes, we are about to start benching a Prysm implementation, we think we can get big improvements in throughput.

-------------------------

MedardDuffy | 2025-01-29 19:45:19 UTC | #25

This is a great point, which we have researched. Here are the most relevant papers:
For theory
V. Abdrashitov and Médard, M., “Durable Network Coded Distributed Storage," Allerton 2015
V. Abdrashitov and Médard, M., “Staying Alive - Network Coding for Data Persistence in Volatile Networks," invited paper, Asilomar 2016
For demonstration
F.H.P. Fitzek, Toth, T., Szabados, A., Pedersen, M.V., Lucani, D.E., Sipos, M., Charaf, H., and Médard, M., “Implementation and Performance Evaluation of Distributed Cloud Storage Solutions using Random Linear Network Coding," IEEE CoCoNet 2014
We are concerned about the time when the degrees of freedom dip below what is needed for the coded data to be recoverable, which is $m$. The dofs are given by $m$, see equation (3) and the discussion at the start of II.B. We are thus concerned (taking $W^t$ as the measure rather than $M_t$ directly, as per (4)) with the case where the rank of  $W^t$  becomes $m-1$. We parametrize the rank for a $k$ as in (12), so we are worried for the rank $(c-k)s_c = m-1$ where $c$ is the number of nodes, $s_c$ is the storage per node for $c$ nodes. So, we have, ignoring integrality issues, $k =c- \frac{m-1}{s_c}$. This is the case where one node fails at a time and a new node only connects to a single node to obtain new information, chosen at random (note that it would be much more robust if we connected to more than one, but then we have a messy system like in (9)). 

The hitting time for getting to $m-1$ dofs (failure) is then $\frac{\left(c- \frac{m-1}{s_c} \right)(c-1) s_c}{m-1}$. Ignoring the -1 for $c$ and $m$, this is approximately $\frac{c^2 s_c}{m}- c $, which is basically $\frac{c^2 s_c}{m}$.

-------------------------

asn | 2025-01-30 11:12:54 UTC | #26

@MedardDuffy Thanks for all the resources!

I'm curious on whether there is literature on reducing the overhead of RLNC messages? Some concrete questions on that front:
- Is it possible to avoid sending the full list of random coefficients?  For instance, the first node could send a small seed that generates the list of coefficients, but that gets messy quickly when messages need to be re-forwarded and the coefficients must compound.
- Is there research on more efficiently authenticating the source of RLNC messages? The proposal in this post suggests using N homomorphic commitments and a signature that connects them. Is there literature on more efficient constructions?

-------------------------

vbuterin | 2025-01-30 23:51:00 UTC | #27

It feels like a lot of needless complexity to introduce a whole new commitment scheme (pedersen) and a whole new erasure coding algorithm (RLNC), when we already have a perfectly good structure that is being used in Ethereum that satisfies those properties: KZG blob encoding.

KZG blob encoding already creates a very natural built-in way to encode a blob into a (nearly) arbitrary number of chunks, such that a (nearly) arbitrary fraction of them can suffice to reconstruct the original data. We should just reuse that mechanism, and make an effort to also put the block data into blobs (because that allows the block data itself to be verified with DAS, which will allow us to have extremely light clients once we can ZK-EVM prove everything else).

There may be slight efficiency advantages toward hyper-optimizing a different code for each different use case, but those gains intuitively seem like they would be much smaller than the downsides of having 2x the code complexity. We have been trying to fight against ethereum's growing code complexity and embrace more of an ethos of minimalism for a long time, and this seems like a really natural place to do this.

Additionally, using KZG to split the data for broadcast gives us a lot of potential future synergies with various DAS strategies. For example, suppose that a node receives only samples 0...15 of a blob. That node could immediately confirm all DAS queries to all peerDAS nodes that it listens to that are within that range. This could allow nodes to get DAS confirmations ~1 network latency hop faster, allowing for shorter slot times.

-------------------------

potuz | 2025-01-31 13:25:56 UTC | #28

You are right in saying that we could use KZG + RS for blocks as well, however, there are well documented advantages for RLNC over RS as a distribution mechanism, some already cited above by @MedardDuffy, but also in this particular case of Ethereum, using a much faster commitment scheme as Pedersen over Ristretto or similar is much more performant than KZG. 

Complexity-wise, well, yes, any mechanism that changes the signature (the proposer needs to sign over a header that now includes the commitments) ends up piling complexity. However, this complexity will also be there if we were to use coding on blocks. You can take a look at the full implementation on Prysm here https://github.com/prysmaticlabs/prysm/pull/14813 and you will see that most of the complexity is dealing with the signature change, the RLNC part is a rather simple module of matrix multiplication. I stress that most of the changes in having to deal with the signature verification at the chunk level instead of the block level will have to be carried for KZG+RS anyway. The reason we don't have this problem with blobs is because of @fradamt's idea of including a Merkle proof of inclusion and bootstrapping the block signature verification, something we cannot do when we are trying to gossip block chunks themselves. 

Moreover, a switch over to RLNC will actually simplify a lot the most vulnerable part of client development: the outer p2p libraries: things like "mesh", heartbeats and keeping track of messages ids become irrelevant (since there are no two equal messages in the network) and all of that code complexity in the layer that is directly exposed to DOS attacks is gone. I have not yet dealt with this part. We rather added an interface to allow go libp2p to send a random message to random peers, so our PoC for benchmark still has a bunch of unnecessary bloat coming directly from gossipsub which hopefully in next iterations we will be able to remove. 

If anything, it seems that we could potentially be even bolder and explore other coding mechanisms for DAS itself, compatible with RLNC, and ditch RS entirely.

Edit complementing this reply: Since most of the complexity is in the signature verification being based per-chunk instead of per-block, I think I can take my branch and replace it with RS+KZG and do actual benchmarks of the three methods: gossipsub, RLNC+Pedersen, RS+KZG... I just need someone to fund the big machine to run Shadow :slight_smile:

-------------------------

MedardDuffy | 2025-01-31 17:30:58 UTC | #29

@asn thank you for the great question. The random coefficients are quite small in overhead, say of the order of 1%. Think of working over a finite field $\mathbb{F}_q$ if working over a prime field or $\mathbb{F}_{2^n}$ for a binary extension field. The data shred is itself a vector, say an element of $\mathbb{F}_{2^n}^m$. If we work over bytes, which means that $n=8$ and your shred is 1kB, and you are combining k shreds, say 10 shreds, then your overhead is $\frac{k}{m}$, so around 1%. The coefficients are changed with recoding, they do not accumulate as you recode. 

It is also the case that one can use a random seed for the generation. We have done so in implementations to bring network coding into TCP at the kernel level
J. K. Sundararajan, D. Shah, M. Medard, M. Mitzenmacher and J. Barros, "Network Coding Meets TCP," *IEEE INFOCOM 2009* , Rio de Janeiro, Brazil, 2009, pp. 280-288,
J. K. Sundararajan, D. Shah, M. Medard, M. Mitzenmacher and J. Barros, "Network Coding Meets TCP," *IEEE INFOCOM 2009* , Rio de Janeiro, Brazil, 2009, pp. 280-288
which can be also done in user space over a UDP socket
M. Kim *et al* ., "Congestion control for coded transport layers," *2014 IEEE International Conference on Communications (ICC)* , Sydney, NSW, Australia, 2014, pp. 1228-1234
or in Quic
F. Michel, A. Cohen, D. Malak, Q. De Coninck, M. Médard and O. Bonaventure, "FlEC: Enhancing QUIC With Application-Tailored Reliability Mechanisms," in *IEEE/ACM Transactions on Networking* , vol. 31, no. 2, pp. 606-619, April 2023.

-------------------------

MedardDuffy | 2025-02-01 19:13:19 UTC | #30

On the topic of efficient homomorphism, we have developed code-homomorphic encryption, which maps to Different-Hellman. It is treated in our book and also published in 
M. Kim *et al* ., "On counteracting Byzantine attacks in network coded peer-to-peer networks," in *IEEE Journal on Selected Areas in Communications* , vol. 28, no. 5, pp. 692-702, June 2010
which also shows other mechanisms for verification, including simple polynomial hashes, 
as well as algebraic watchdog approaches.

-------------------------

kladkogex | 2025-02-02 13:54:20 UTC | #31

Great work!


Would be nice to added a section on security analysis. What happens if some nodes are Byzantine and deliberately corrupt messages.  Does one require some kind of a verification algorithm for block pieces?

-------------------------

potuz | 2025-02-02 23:10:19 UTC | #32

The system does verify the integrity of the messages, see this reply https://ethresear.ch/t/faster-block-blob-propagation-in-ethereum/21370/15?u=potuz

-------------------------

potuz | 2025-02-02 23:15:51 UTC | #33

I've been thinking about this more, specially given the scary patent situation with RLNC. Reed-Solomon + KZG does have some benefits in that perhaps you don't need to send all commitments, you can probably commit to the commitment vector, sign over this. The proposer also attaches a proof of the value of this committed vector for each chunk. So in this case the overhead in the header is just on commitment  and one proof, so there's no linear term in the number of chunks. The tradeoff is that the proposer needs to prepare N KZG proofs, but I think trading off CPU over bandwidth when this can be parallelized, and is mostly computed by the builder, is probably acceptable. 

I'll modify my branch to use this approach and bench against RLNC.

-------------------------

MedardDuffy | 2025-02-03 17:25:58 UTC | #34

For Byzantine detection with RLNC, beyond the reference I provided above which compares all of the following approaches and compares thei overheads in different attack scenarios, here are detailed references for each approach

1/ Approach 1: detection after decoding 

T. Ho, Leong, B., Koetter, R., Médard, M., and Effros, E., “Byzantine Modification Detection in Multicast Networks with Random Network Coding," Special Issue on Information-theoretic Security of the IEEE Transactions on Information Theory, Volume 54, Issue 6, June 2008, pp. 2798-2803


2/ Approach 2: homomorphic detection

F. Zhao, Kalker, T., Médard, M., and Han, K., “Signatures for Content Distribution with Network Coding,” ISIT (5 pages), July 2007

3/ Approach 3: error-correction (note - one does not need to use outer RS, can use RLNC instead, can explain further, but requires a longer post)

S. Jaggi, Langberg M., Katti S., Ho T., Katabi D., Médard, M., and Effros, E., “Resilient Network Coding in the Presence of Byzantine Adversaries," Special Issue on Information-theoretic Security of the IEEE Transactions on Information Theory, Volume 54, Issue 6, June 2008, pp. 2596 - 2603

4/ Approach 4:  algebraic watchdog (here is for wireless, general principle is the same)

M. Kim, Médard, M., and Barros, J., “Algebraic Watchdog: Mitigating Misbehavior in Wireless Network Coding," IEEE Journal of Selected Areas in Communications, vol. 29, no. 10, December 2011.

-------------------------

Nashatyrev | 2025-02-19 15:15:23 UTC | #35

Here is another potentially interesting idea for a better protocol based on RLNC:
- E.g. a node is publishing a message and have started chunks broadcasting
- A new message appears for publishing 
- The node may start broadcasting linear combinations of chunks from both messages (which could be verifiable exactly the same way)

The upside of this approach is even lower number of duplicates and faster delivery of the second message. 
The downside is potentially slower delivery of the first message. 

Not sure how it could improve our block/blob use case though.

-------------------------

Nashatyrev | 2025-04-18 12:30:30 UTC | #36

Here is some simplified simulation to compare RS and RLNC potential performance for pubsub: https://github.com/Nashatyrev/potuz-pubsub/blob/c1591e8d9fe56726b578aedef8f75b9adf1dcb3b/src/main/notebook/Writeup.ipynb

-------------------------

MedardDuffy | 2025-04-22 13:50:37 UTC | #37

Super interesting work, thank you! One can also do some analysis. For a single hop, one can show the benefit of RLNC over RS (actually over a larger family of codes that subsumes RS) 
S. Acedanski, S. Deb, Médard, M., and Koetter, R., “How Good is Random Linear Coding Based Distributed Networked Storage?” invited paper, First Workshop on Network Coding, Theory, and Applications, Session 3, Paper 1 (6 pages), April 2005
and also over more sophisticated regenerating codes when there are dynamics
V. Abdrashitov and Médard, M., “Staying Alive - Network Coding for Data Persistence in Volatile Networks," invited paper, Asilomar 2016.

-------------------------

potuz | 2025-05-17 01:02:09 UTC | #38

Here is an update on the testing status of this project. First and foremost, I can't stress enough the amount of time, energy and even money that was put forth by the [@EthPandaOps](https://x.com/EthPandaOps) team. They dedicated over a week of several back and forth to set up a devnet to measure this. 

Here's a short summary of the results. 

- We tested with very large block sizes, up to 6MB blocks (created with [spamoor](https://github.com/ethpandaops/ethereum-package)).
- There were 1000 nodes each carrying 1000 validator keys, distributed geographically. 
- Block broadcast was delayed 2 seconds to set a common baseline for broadcasting. 
- Block arrival was measured at 145 sentry nodes. 
- No blobs were sent during the experiment (Prysm's implementation does not support them)

The RLNC implementation had the following parameters:
- Blocks were divided in 10 chunks. 
- Each node submitted 40 chunks to their peers.

### Computational overhead
Results were not as expected at first, but the RLNC implementation on Prysm was a proof of concept that was not optimized. We had not accounted for the fact that the computational overhead of creating the commitments becomes dominant in these large block ranges. Without parallelization benchmarks of producing blocks of 6MB, 2MB and 200KB on a Ryzen 3600 are:

```
goos: linux
goarch: amd64
cpu: AMD Ryzen 5 3600 6-Core Processor
BenchmarkChunkMSM_6MB-12              1 2692349646 ns/op
BenchmarkChunkMSM_2MB-12              2  727631407 ns/op
BenchmarkChunkMSM_200KB-12           14   72044668 ns/op
```
Thus, in the large block scenario, the RLNC branch was broadcasting blocks no earlier than almost 3 seconds into the slot, which gives almost an entire second difference with the gossipsub blocks of the baseline. 

### Different mesh size
Besides the computational overhead that was not parallelized, the other issue is that the RLNC devnet had an effective mesh size of half the gossipsub devnet, as nodes broadcasted 40 chunks, totaling 4 blocks, instead of the 8 chunks broadcast by the gossipsub devnet. This effectively shows that the RLNC devnet was using much less of the available bandwidth. 

### Results

In the regime of up to 2MB the results are shown in the following graph:
![2mb](upload://5WUn0bk8m5LGz6iLahW6tbwUik6.jpeg)
Which shows that RLNC without any optimizations and broadcasting half of the data, results in a big improvement, given that gossipsub takes 46% more time to broadcast the blocks in the limit. 

In the regime of very large blocks the results are shown in the following graph:
![6mb](upload://jyQlBWlBUIy2oarrDCnswlqVZdN.jpeg)
Which shows that the constant computational overhead is dominant. The RLNC devnet showed also instability in this range since blocks were being broadcat close to the attestation deadline. 

### What we learned

The results show a strong improvement in the block size range of up to 2MB (ten times the current average) but the data is not really compatible with real life applications. Since we produced this data the following improvement have been made to the Prysm implementation
- We parallelized the commitment computation, reducing it to less than 300ms in the 6MB block range and less than 10ms in the 200KB range. 
- We made the number of chunks and the mesh-size user-configurable so that these tests can be repeated without recompilation of the client and with just a configuration change in the validators. 
- We should gather data also in the 100KB--200KB block size range, since these are the sizes that are more common in Ethereum mainnet. The very large block range would give some insight into blob propagation, where the cryptographic CPU overhead of RLNC would be compared against KZG or RS computations that are absent in block propagation.

-------------------------

benaadams | 2025-05-18 15:27:32 UTC | #39

Does the analysis tangentially give any additional insight into what the max blocksize (bytes) should be under the current implementation, given recommended bandwidth?

Other than the 10MB it is set in EIP-7934 https://eips.ethereum.org/EIPS/eip-7934

-------------------------

fradamt | 2025-05-19 11:00:56 UTC | #40

It would also be interesting to compare with RS without any heavy cryptography, e.g. the proposer just commits to chunks by their hash/root

-------------------------

potuz | 2025-05-19 11:11:49 UTC | #41

Yeah will eventually work on it in the design I mentioned above but it's still an invasive change as it changes the signature scheme on the block. I would prefer to make the measurements on RLNC more accurate first though. To get the right mesh parameters. I sincerely doubt RS comes close: the crypto part of RLNC can be heavily parallelized and also made cheap using simpler fields. RS will still need the polynomial interpolation. The benefits on broadcasting should easily offset the benefits of the cheaper crypto. In this experiment at the higher limit blocks were leaving 1 second later! And for current block sizes the crypto part im dryer m doesn't even appear in the flame

-------------------------

chrmatt | 2025-05-19 19:26:25 UTC | #42

Why would the RS approach require changing the block signature scheme? Can't we just sign the block as currently, RS encode the full block, and use some commitment/hash of the individual chunks to tie them together? The block signature can then be verified after reconstructing the block.

-------------------------

potuz | 2025-05-19 20:33:18 UTC | #43

Because each individual chunk needs to come signed to not dos nodes. As I noted above there's only one signature that is needed (to the commitment of all of them) but this signature needs to come in chunks, therefore you change the current signature scheme, which is what makes deep CL changes.

-------------------------

MarcoPolo | 2025-05-19 20:38:02 UTC | #44

Exciting work! Thanks for testing this :rocket: 

A couple of questions:
- What are the network specs of the machines?
- Could you link the code that distributes the RLNC chunks to the mesh?
- How does parallelization speed up the commitment computation?

-------------------------

potuz | 2025-05-19 22:36:02 UTC | #45

I'll defer the first question to @parithosh, all I remember from them is `s-8vcpu-16gb-amd` for spec. The branch that was tested is https://github.com/OffchainLabs/prysm/pull/14813 without the last commits for parallelization. The call to distribute the chunks starts [in this line](https://github.com/OffchainLabs/prysm/blob/ce48bcd0fc780fb0c654602c89e1d0d90ae0440e/beacon-chain/rpc/prysm/v1alpha1/validator/proposer.go#L422). 

The last bench I can find parallelized is
```
cpu: Intel(R) Core(TM) i9-14900
BenchmarkChunkMSM_6MB-32               1        1383648871 ns/op        317930016 B/op    197009 allocs/op
BenchmarkChunkMSM_2MB-32               3         355434164 ns/op        106150704 B/op     65944 allocs/op
BenchmarkChunkMSM_200KB-32            33          34271750 ns/op        10362574 B/op       6798 allocs/op

Paralellized:
BenchmarkChunkMSM_6MB-32               4         267416300 ns/op        317934364 B/op    197033 allocs/op
BenchmarkChunkMSM_2MB-32              14          82303238 ns/op        106154188 B/op     65969 allocs/op
BenchmarkChunkMSM_200KB-32           139           8521646 ns/op        10363791 B/op       6823 allocs/op
```
But this is a fast machine.

EDIT: I want to stress that anyway if this goes into production, we most probably want to use a curve defined over F_2 instead of  Ristretto.

-------------------------

arajasek | 2025-06-19 16:45:17 UTC | #46

Hey, this is great to see! I work with a team called Optimum , we're building RLNC-based technology for Web3 -- our first product is a general-purpose gossip library built on Gossipsub.

We integrated our library with **Shadow**, and ran the same Ethereum mainnet-like experiments as @ppopth did in the "Doubling the blob count" experiments (thank you for the great work there, was very easy to build on). We've seen similarly positive results -- the time for **99% of nodes** to receive a message is generally about **twice as fast**. Note that this is *without* tuning parameters, I suspect we can get significantly better results by playing around with various numbers.

We also ran this on some real-world infra, and got similar results. It seems to scale with larger messages _really_ well, we haven't found its breaking point yet because my desktop runs out of  memory before that :smile:.

A few points of difference to note:

* We're using $\mathbb{F}_{256}$ to represent both coefficients and elements
* We aren't yet handling the possibility of bad chunks (assuming honest behaviour of all nodes). We have a few ideas of how we can do this, the Pedersen commitment idea is really neat! 
* Unlike the approach here, we modified the Gossipsub protocol itself to work with chunks. I think this is important, because that way you have full control over how chunks are propagated. I'm not sure how the approach in this thread works:
  *  Does a node always forward a chunk it receives to its mesh peers (in addition to potentially creating a new chunk at the application level that is published separately?)
  * Is gossip (`IHAVE`/`IWANT`/`IDONTWANT`) emitted for each chunk?
* Modifying Gossipsub to be aware of chunks also allows you to do some nice optimizations. As an example, when sending `IWANT` control messages, nodes can specify how many more chunks they need (which the receiving node may or may not respect).

I was wondering what (if anything) we could do that would be useful for your efforts. I'm happy to run more simulations on Shadow if there's any other numbers you'd like to see captured (currently limited by my 256 GiB RAM desktop, but we're looking into a bigger machine). Also happy to talk through any open questions, or write any code that would be useful. Very excited to see RLNC being experimented with!

-------------------------

cskiraly | 2025-07-01 07:30:40 UTC | #47

Hi @arajasek, nice to see you join the discussion here!

[quote="arajasek, post:46, topic:21370"]
We integrated our library with **Shadow**, and ran the same Ethereum mainnet-like experiments as @ppopth did in the “Doubling the blob count” experiments (thank you for the great work there, was very easy to build on).
[/quote]
Note that Shadow does not account for CPU time. Depending on how you have integrated your code, this can be quite a difference compared to runs on testbeds. We are investigating how to get around this (it was part of Shadow to some extent, but removed to favor reproducibility).

> Unlike the approach here, we modified the Gossipsub protocol itself to work with chunks. I think this is important, because that way you have full control over how chunks are propagated. I’m not sure how the approach in this thread works ...

There have been various studies on doing large message propagation over GossipSub with chunking. In the [FullDAS work](https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529) (where the simulation part also uses nim-libp2p + Shadow), I've used a naive approach in the implementation, simply using small messages and handling anything related to the large message context at a higher level in the stack. But the linked post also contains proposals for structured message IDs, bitmap based IHAVE/IWANT, etc.

It would be really interesting to see what modifications you did in your version.

-------------------------

potuz | 2025-07-04 23:21:28 UTC | #48

[quote="arajasek, post:46, topic:21370"]
We aren’t yet handling the possibility of bad chunks (assuming honest behaviour of all nodes). We have a few ideas of how we can do this, the Pedersen commitment idea is really neat!
[/quote]
But this is the whole point of the problem! we can't use these small fields like F_{256} because we can't have commitments that are compatible. We can't assume that all nodes are honest. Notice that a single malicious node can inject arbitrarily high number of bad chunks that will propagate on the chain poisoning every single message that their peers send. 

We haven't figured out yet a good way of using a small field for scalars while at the same time have a good homomorphic signature or hashing that makes this viable for something like blobs. 

For blocks and payloads, Ristretto is good enough anyway.

-------------------------

jonasbostoen | 2025-07-08 16:10:06 UTC | #49

After some experimentation with different fields & crates, I was able to get significant speedups using BLS12-381 scalars with the [`blstrs`](https://docs.rs/blstrs/latest/blstrs/) crate, on everything but committing to small blocks.

Opened a draft showcase PR here with the results: https://github.com/potuz/rlnc_poc/pull/1

-------------------------

MedardDuffy | 2025-07-29 14:04:06 UTC | #50

We have a way to deal with bad blocks currently. I mentioned earlier the references on dealing with Byzantine nodes that introduce bad blocks (see my post from Feb 3). I would recommend NOT using Pedersen commitments because of modularity, as neat as I find it from a pure technical perspective. What you are doing is tying together the representation with the validation, which is fine, but it closes doors. For example, you start with a binary extension field, then you decide to do homomorphic and need to go to a large prime... Not impossible, but not super happy, either. The approach we use does not tie the two together.

-------------------------

MedardDuffy | 2025-07-29 14:07:31 UTC | #51

We are now managing the possibilities of bad chunks at Optimum

-------------------------

potuz | 2025-07-29 20:21:00 UTC | #52

Well, we haven't figured out a better way yet than the Pedersen commitments. And yes, we need to go to a large prime, a binary field does not work and we do not know how to make it work with smaller fields. The literature we've seen on the topic (including the ones in your message in Feb 3) do not seem to work for our application on Ethereum L1. The only one that would perhaps work is to have homomorphic signatures, but that is impracticable on the running chain.

-------------------------

chrmatt | 2025-07-31 14:34:39 UTC | #54

If you know a better way to deal with malicious nodes, it would be useful to point out a specific method that you think works in this setting. We can then discuss it.

To be concrete, I briefly looked at the paper "Resilient Network Coding in the Presence of Byzantine Adversaries". The paper shows among other results that if an adversary can inject $z$ packages per time and the network capacity is $C$, then the code achieves a rate of $C - 2z$. This means it is assumed that a receiver obtains more honest packages than malicious ones. This does not seem applicable in the blockchain setting, where honest nodes try to minimize their network traffic (instead of exhausting the network capacity) and adversaries can spam the network. Note that the Pedersen commitment approach does not suffer from this (but instead assumes a computationally bounded adversary).

-------------------------

raulk | 2025-08-06 12:39:09 UTC | #55

In general, any mechanism we settle on to propagate blocks faster should aim to: (a) saturate all mesh paths in parallel, (b) utilize all available bandwidth, (c) maximize efficiency by transmitting unique information, (d) ensure we only handle authenticated chunks. 

At a network level, we should favour packets sized below path MTU to prevent IP fragmentation. Because we now deal with smaller propagation units and built-in data erasure coding redundancy, we can use QUIC (unreliable) datagrams with larger fanouts experimenting with various routing strategies (e.g. chaotic/random, latency-centric, etc.) to enable burstier parallel transmission (up to the bandwidth limits in [EIP-7870](https://eips.ethereum.org/EIPS/eip-7870)). We can also leverage QUIC session resumption to "warm up" connections with a large set of peers ahead of time, to later dispatch packets rapidly with 0-RTT under a reestablished secure channel.

Unfortunately, using large fields with RLNC to enable commitments narrows down the parameter space significantly, to the extent that none of the above is possible due to coefficient overhead.

There are other directions in the design space I'm keen to explore. Here are a few that seem conceptually promising and worthwhile. 

1. **Rateless/fountain codes like RaptorQ ([RFC6330](https://datatracker.ietf.org/doc/html/rfc6330)) with source-authenticated packets** carrying signatures over the index + packet. The key problem is knowing when producers should stop seeding packets. We have a built-in feedback loop: attestation arrival. Valid attestations indicate peers successfully reconstructed the original payload, and can assist others in converging. We could set dynamic % thresholds over the expected attestations on subscribed subnets. Though CL clients attest at different times, [efforts exist](https://github.com/ethereum/consensus-specs/pull/4452) to normalize this to "as soon as a valid block is seen".

2. **Traditional/systematic Reed-Solomon with source-authenticated packets,** opportunistically piggybacking **availability bitmaps for pair-wise set reconciliation**. This prevents duplicate transfers at the cost of bitmap overhead (reducible with RLE/Roaring compression). The main challenge is parameter optimization, concretely balancing RS redundancy, bitmap overhead, peer parallelism, and set reconciliation behavior.

3. **[Rateless IBLTs](https://arxiv.org/abs/2402.02668) for mempool-aware block propagation.** This reconciles incoming blocks against local mempool contents, transmitting only missing transactions. Given [~60% public transactions in blocks](https://dune.com/dataalways/private-order-flow), this method could achieve 1.35x communication overhead *relative to private/missing transactions* (40%), potentially reducing block propagation bandwidth considerably. A peer could likely reuse the local symbol set across all its peers, though we need extra research on parallelization across peers. That said, there is a privacy consideration. While devp2p announces txs that may be dropped later, this algorithm could reveal current mempool state, which adversaries could theoretically exploit. However, the bandwidth and latency improvements may justify this tradeoff.

We're working on prototyping (1) and (2) in the p2p networking team at the EF -- we'll have more to share in the coming weeks!

-------------------------

MedardDuffy | 2025-08-10 14:32:53 UTC | #56

Indeed, end-to-end error correction is wasteful and should only be undertaken in the special case where only the sink nodes are capable of decoding. 

As a side note, the fact that errors should be decoded locally to achieve capacity is at the core of network equivalence:

R. Koetter, M. Effros and M. Médard, "A Theory of Network Equivalence— Part I: Point-to-Point Channels," in IEEE Transactions on Information Theory, vol. 57, no. 2, pp. 972-995, Feb. 2011 

This is yet another example of why errors and erasures are so altogether different - propagating erasures is not wasteful. 

Returning to the matter at hand, that of managing Byzantine errors in Gossip, as I mentioned before it is generally judicious to maintain modularity - tying the protocol to a specific representation of the data is not necessary and can hinder future upgrades, like deciding to go for larger prime fields rather than remaining in binary extension fields. 

What we propose to do leverages the power of a code to be a hash, to verify correctness, but is agnostic as to the method for doing so. It immediately detects, flags and manages an error. We have internally nicknamed this algorithm the Rugby Protocol. For my fellow past or present ruggers reading this, it will be very natural. 

The idea is the following. Rugby is played by two teams, each of which must stay on their side. The side is defined by the line of scrimmage, which is defined by the player who has the ball (or the position of the player who kicked the ball). In regular rugby, if you are offside, then you need to raise your hand and get onside, so behind the line of scrimmage for the ball. During that time, you take yourself out the game, cannot play and cannot interfere. Failure to do so opens you up to getting beat up by the opposing team, on whose side you have trespassed.

Let us now play a game called Byzantine Rugby. In Byzantine Rugby, you might have gone offside because somebody put in an extra ball in the game, so you were offside by no fault of your own. You still need to get onside, but to be allowed back onside, you need to explain who had the ball that you took to be the new line of scrimmage. It is that person who misled you and you need to prove that you were indeed misled, you cannot simply accuse. You therefore need to point to the source of the confusion. That person might also have misled, so will in turn need to explain the confusion. 

That is detailed in Section V of the following paper detailing the Byzantine fault tolerance of the OptimumP2P approach:

https://arxiv.org/pdf/2508.04833.

-------------------------

MedardDuffy | 2025-08-10 14:57:49 UTC | #57

1/ The coefficient overhead when implemented correctly for RLNC is only a few percent. There are multiple references to this effect:

J. K. Sundararajan, D. Shah, M. Médard, S. Jakubczak, M. Mitzenmacher and J. Barros, "Network Coding Meets TCP: Theory and Implementation," in Proceedings of the IEEE, vol. 99, no. 3, pp. 490-512, March 2011

J. Heide, M. V. Pedersen, F. H. P. Fitzek and M. Medard, "On Code Parameters and Coding Vector Representation for Practical RLNC," 2011 IEEE International Conference on Communications (ICC), Kyoto, Japan, 2011

J. Krigslund, J. Hansen, D. E. Lucani, F. H. P. Fitzek and M. Medard, "Network Coded Software Defined Networking: Design and Implementation," Proceedings of European Wireless 2015; 21th European Wireless Conference, Budapest, Hungary, 2015


2/ Regarding using RS or Raptor, those do not scale. The throughput will go to 0 exponentially with the depth of the network. With RLNC it remains constant with the depth. 

This is the topic of  Myth #6 in 

M. Medard, F. H. P. Fitzek, M. -J. Montpetit and C. Rosenberg, "Network coding mythbusting: why it is not about butterflies anymore," in IEEE Communications Magazine, vol. 52, no. 7, pp. 177-183, July 2014

Basically, RS or Raptor with have throughput that goes to 0 with the size of the network, while RLNC will maintain a constant throughput. 

Section 1.5 of our book Network Coding for Engineers gives a high level understanding, with more nuanced exposition in Chapter 5 of that book.

-------------------------

arantxazapico | 2026-02-06 15:15:21 UTC | #58

We have just published a [blog-post](https://ethresear.ch/t/linearly-homomorphic-signatures-for-rlnc/24072) explaining how to use the linearly-homomorphic signature scheme of [BFKW](https://eprint.iacr.org/2008/316) to overcame the commitments propagation issue.

-------------------------

