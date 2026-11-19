# Selected ethereum/devp2p discv5 issues/PRs (fetched 2026-11-18 via gh api)


## #141 Step back to FindNeighbors instead of FINDNODE (closed, zilm13, 2020-03-05, closed 2020-10-07)
https://github.com/ethereum/devp2p/issues/141

Hi, @fjl

I made some research with simulation including case in neighbors lookup [we were talking about](https://github.com/ethereum/devp2p/issues/130#issuecomment-562229042): in reply to query `FINDNODE(d)` return nodes not only from `d`, but, for example, from buckets with smaller index, if there are less than 16 ENRs in `d` bucket.

Research is here:
https://hackmd.io/@zilm/BykU7RRGL
Simulator made in Kotlin is here:
https://github.com/zilm13/discv5/tree/161315190a647552aec64e800c13e92aa89a5282

My findings is that returning nodes from <= buckets doesn't work: while being better than current *V5* method with young nodes, it becomes worse in a mature network, where most nodes have top buckets full. So I think that it's not a good idea. 

But my research shows that overall V5's `FINDNODE` method always uses more traffic and is slower than V4's `FindNeighbors`. Traffic is not an issue for Discovery as protocol usage is negligible compared to blocks and other, but lookup time is an issue, especially when we are going to use it in topics search. So, I think it's better to step back here and use method with peerId/hash input.

But, if we stick with `FINDNODE`, you should add to specification some changes you already did in *Geth*:
- limit number of `FINDNODE` requests to 3 per every node lookup
- ask developers to verify distances for every node in `NODES` reply

It will help other developers to implement *V5* better.


> **fjl** 2020-03-05: Thank you for this very comprehensive report. I think your report shows that the idea to use the bucket index in FINDNODE is not the best choice. We knew it's not optimal, but your text shows we should definitely improve it. I don't want to switch back to the discovery v4 semantics because it is much easier to attack the FindNeighbors message.  One thing I couldn't figure out is whether you are limiting the `FindNodesStrict` strategy to three requests per node. It [doesn't look like it in the code](https://github.com/zilm13/discv5/blob/161315190a647552aec64e800c13e92aa89a5282/src/main/kotlin/org/ethereum/discv5/core/Node.kt#L49). Maybe we should simulate that too.  Something else that mi

> **zilm13** 2020-03-06: > I don't want to switch back to the discovery v4 semantics because it is much easier to attack the FindNeighbors message.  The issue is that current V5 semantics could be attacked in the same way. So, what ideas do you have?  > One thing I couldn't figure out is whether you are limiting the FindNodesStrict strategy to three requests per node  I've not limited it, because I did simulator from spec, not from *Geth* code. I checked your code later. And, the set of nodes called *Old network* provides the similar outcome you get with such limit, because the worse node in that network have 3 top buckets full, and you always have more than 16 nodes in any table. Yeah, there is a small chance

> **fjl** 2020-03-07: > The issue is that current V5 semantics could be attacked in the same way. So, what ideas do you have?  If the FINDNODE message contains the lookup target directly (like in discv4), an attacker node can return nodes which are very close to the target and make the lookup terminate early with a chosen result. This attack is not possible with the current FINDNODE message in discv5.

> **fjl** 2020-03-07: (sorry pressed wrong button)

> **zilm13** 2020-03-08: @fjl oh, it's another point I'd like to change. In   > The lookup initiator starts by picking α closest nodes to the target it knows of from the local table. The initiator then sends FINDNODE requests to those nodes. α is an implementation-defined concurrency parameter, typically 3. As NEIGHBORS responses are received, the initiator resends FINDNODE to nodes it has learned about from previous queries. Of the k nodes the initiator has heard of closest to the target, it picks α that it has not yet queried and sends FINDNODE to them. The lookup terminates when the initiator has queried and gotten responses from the k closest nodes it has seen. >  > To improve the resilience of lookups again

> **fjl** 2020-03-08: What do you want me to write in the spec? I am trying to make the spec understandable even for people without a lot of knowledge of Kademlia. That's why I think its good to explain the simple lookup first.

> **zilm13** 2020-03-08: No, no, I just ask why to allow joint search from first paragraph (which came from Kademlia), as it's very vulnerable. We could require developers to use 3 disjoint paths instead. So not *may*, but require in second paragraph. As original method is vulnerable.  And I got your idea about not sharing nodeId as protection. I think it's still vulnerable. You could return peers with uniform distribution (something alike of course), so few will be 100% hit on the next step etc. I will try to simulate this on Monday, to see whether it's viable.  update: I guess it will be something like 5\*16 (where 5 is number of hops) or 6\*16 real network nodes compared to 16 in *V4* for the same attack. And

> **fjl** 2020-03-09: Let's try to think about it in another way: the lookup algorithm can have these abstract properties:   - *correctness*: does it find the closest nodes at all? does it terminate? - *performance*: how many hops does it take to terminate? - *total size*: how many unique nodes, including intermediate nodes, did the lookup visit?  One thing to realize is that for discovery this last property (*total size*) is more important than performance. We use lookup for these three things:  1. As a way to walk the DHT in a randomized way. The goal here is to visit many unique nodes. 2. To find our own neighbors for bucket refresh. 3. To find the newest ENR of a specific other node for the 'resolve

> **fjl** 2020-03-09: I totally agree about the spec changes you requested so far:  - There needs to be a limit for FINDNODE requests to a specific node during lookup. - Implementations must verify NODES distance. - Implementations "should" (not "may") do lookup over disjoint paths or something like it.  I will add these changes in the next spec update.   I don't want to change the FINDNODE parameter/semantics yet. We can always add another version in a future protocol update. Right now I'm happy you are researching this topic. We still have some time left to do experiments before the discv5 network is really launched, and topics are not implemented yet. I want to try and make the topics work before chang

> **fjl** 2020-03-09: Maybe it would help with the traffic to add a kind of multi-distance version of FINDNODE, like  `FINDNODE [d1, d2, ...]` where the server fills the response buffer with nodes at d1, then d2, ... up to the response limit.

> **zilm13** 2020-03-10: @fjl how about let's call it between us  *Find Neighbors Near The Distance(d)* so we get best from both worlds. Function returns k (16) nodes, we don't need any additional requests. And we don't disclose search hash.  **update:** But it if we decide that we don't need any nodes except d, d+1, d-1 (because everything else is too far), your last suggestion looks cleaner. Sounds reasonable

> **fjl** 2020-03-11: I proposed the multi-distance request because response validation is still possible with that. For  `FIND-NODES-NEAR [d]` no validation is possible on the client side.

> **zilm13** 2020-03-11: @fjl yeah, I like it, we get 1 query and it has clear interface


## #115 discv5: lookup by distance question (closed, jannikluhn, 2019-09-05, closed 2019-10-22)
https://github.com/ethereum/devp2p/issues/115

How does the recursive lookup with distances instead of a target node id work? The spec still describes it with a target node id:

> The lookup initiator starts by picking α closest nodes to the target it knows of.

In particular, if the node with ID `N` has chosen to refresh bucket for log distance `log2(d)` and sends a `FindNode` message to node `M` what log distance do they ask for? I guess the naive way would be `log2(abs(distance(N, M) - d))`, but I have the feeling that something is off there mathematically. 

Also:

> If a round of FINDNODE queries fails to return a node any closer than the closest already seen

What does "closer" in the stopping condition refer to now? Closest distance to the center of the bucket we've chosen? Or do we pick a random point in the bucket and use that as the reference?

> **fjl** 2019-09-18: Related issue where we previously discussed this: #79 

> **fjl** 2019-09-18: > I guess the naive way would be log2(abs(distance(N, M) - d)), but I have the feeling that something is off there mathematically.  Your intuition is right and we considered this a lot. We ended up with the current FINDNODE definition because it's easy to implement on the 'server' side (just return some nodes in the given k-bucket) and the response is easy to verify by the caller (just check if all results are at the requested distance from the callee). But it's obviously imperfect. To make lookups converge, the client may need to request nodes at multiple distances.  In Go, I use `log2(distance(target, dest))` for FINDNODE calls on node ID `dest` in a lookup for `target`. If this doesn'

> **fjl** 2019-09-18: > What does "closer" in the stopping condition refer to now? Closest distance to the center of the bucket we've chosen? Or do we pick a random point in the bucket and use that as the reference?  It still means that you should stop when no nodes closer to the ones you already know have been found.


## #226 discv5: protocol version v5.2 (open, fjl, 2023-03-31)
https://github.com/ethereum/devp2p/issues/226

This is a tracking issue for the next discv5 protocol version.

Development of Discovery v5.2 will happen in the [discv5-v5.2 branch](https://github.com/ethereum/devp2p/pull/227). To contribute, please send PRs to that branch instead of the main branch.

### Spec changes

Here is the list of spec changes expected for the new protocol version:

- [x] Update the protocol version number.
- [x] Remove description of topic index and related messages. These will be brought back later (likely in v5.3), but should be removed for now, since they are not part of the actively-used protocol.
- [ ] Add spec text to define handling of protocol version upgrades.
   - It's not yet clear how the upgrade will work. The protocol version will increase, and some implementations might reject packets with a mismatching `version` even though the spec doesn't say they should. 
   - We could add spec text to the effect that protocol versions higher than the local version should be dealt with by responding with the local version (unless the packet can't be decoded).
   - Might be best to handle this upgrade with an ENR key. I claim dibs on key `d5`.
- [x] Add the NAT hole punching protocol messages. #225 #207
- [ ] Notification packet type.
  - Specifically, for the NAT hole punching scheme, there is a need to introduce a new packet type that does not trigger a handshake in case the packet cannot be decrypted. The new type can also be used for response messages like NODES, TALKRESP, etc.
- [ ] Define/explain the packet types (message packet, handshake packet, whoareyou packet etc.) better.
- [ ] Add more text around attack countermeasures #161
   - The plan is to add this as an informational section, as a recommendation for implementers.
- [ ] Change `id-nonce` handling in handshake packets. #164
- [ ] Find a way to integrate Portal Network's use of the discv5 wire protocol in the spec. #192 #229
   - There might not be any spec changes resulting from this, I just want to make sure Portal Network can work with v5.2 as-is without depending on spec/implementation mods.
   - https://github.com/ethereum/devp2p/issues/261
- [ ] Add a Changelog section to discv5.md.

### Implementations

*collect information about v5.2 implementation status here*

### Interop testing

- [x] enable discv5 tests in [hive devp2p simulator](https://github.com/ethereum/hive/tree/master/simulators/devp2p)
  - [ ] ensure geth passes tests on there at least
  - [ ] probably should also work for portal clients
- [ ] add tests for protocol version upgrade
- [ ] add tests for NAT hole punching messages



> **fjl** 2023-03-31: If implementers feel like it, we could also explore adding support for `ed25519` node identities in v5.2. It'd be great to have an alternative identity system just to test the pipeline of shipping new ones, in case it has to be done quickly someday.

> **haxxpop** 2023-03-31: Why not v5.1? Is the version number 5.1 used?

> **fjl** 2023-03-31: Yes, v5.1 is the current protocol version.

> **uink45** 2023-05-23: Hey @fjl, we are currently in the process of implementing [Discv5 (v5.1) in C#](https://github.com/Pier-Two/Lantern.Discv5) and wanted to know if the components (advertisement, and message types) related to topics should be left out for now.

> **fjl** 2023-05-23: Yes, they should be left out. The topic advertisement mechanism is not ready yet and I have removed it in v5.2

> **divagant-martian** 2023-05-27: @fjl https://github.com/ethereum/devp2p/pull/231 should probably included in the task list


## #207 discv5: NAT traversal via Rendezvous protocol [WIP] (open, pipermerriam, 2022-05-05)
https://github.com/ethereum/devp2p/issues/207

This issue proposes a mechanism for NAT traversal via UDP hole punching.

This issue borrows from https://github.com/ethereum/portal-network-specs/issues/144 which in-turn borrows from https://blog.ipfs.io/2022-01-20-libp2p-hole-punching/

### Participants

This mechanism involves communication between three nodes:

- Initiator: a node that is behind a NAT, trying to establish a session with the "receiver" node
- Receiver: a node that is behind a NAT
- Rendezvous: a node that is able to communicate with both "initiator" and "receiver"

### Detecting whether you are behind a NAT

Borrowed from: https://twurst.com/articles/stun-without-trust.html#org92b7214

A node in the network should maintain a set `E` which contains all of the `(ip_address, port)` values for outbound packets that have been sent by this node.

When receiving a packet, a node should check whether the packet's `(ip_address, port)` are contained in the set `E`.

- If a node receives a packet such that the `(ip_address, port)` are not in `E` then the node is **not** behind a NAT
- If a node does not receive any packets with `(ip_address, port)` values that are not in `E` within a reasonable amount of time, then the node should assume that they are behind a NAT.

> We suggest 2 minutes as a reasonable amount of time before determining that the node is behind a NAT.

> For practical purposes, an LRU cache should be used to constrain the overall size of the set `E`

### Signalling whether you are behind a NAT

We define a new field in the ENR with the key `"nat"`.

- If the node does not know whether it is behind a NAT, this key should be omitted from the ENR
- If the node is **not** behind a NAT, the value of this key should be set to `0`
- If the node wishes to signal that it **is** behind a NAT, the value of this key should be set to `1`

### Traversing the NAT

We define two new message types:

- RELAYREQUEST
- RELAYRESPONSE

```
# RELAYREQUEST
relay_request := SSZContainer(from_node_id: uint256, to_node_id: uint256)

# RELAYRESPONSE
relay_response := SSZContainer(response: uint8)
```

The rendezvous protocol works as follows:

1. The "initiator" node learns about the "receiver" node through a FINDNODES/FOUNDNODES interaction with the "rendezvous" node.
2. The "initiator sends a RELAYREQUEST to the "rendevous" node with payload: `{from_node_enr: initiator_enr, to_node_id: receiver_node_id}`
3. The "rendezvous" node, upon receiving the RELAYREQUEST from the "initiator" node,  sends the same RELAYREQUEST message to the "receiver" node.
4. The "receiver" node, upon receiving the RELAYREQUEST from the "rendezvous" node, responds with a RELAYRESPONSE with the payload `{response: 1}` to signal that they have accepted this request.  They may alternately respond with `{response: 0}` if they wish to reject the request.  The "receiver" node will also send a PING message to the "initiator" node (this triggers the receiver's NAT to allow and route incoming packets from the initiator's ip/port).
5. The "rendezvous" node, upon receiving the RELAYRESPONSE from the "receiver" node, accepting the request, will then send the same RELAYRESPONSE message to the "initiator".
6. The "initiator" node, upon receiving the RELAYRESPONSE accepting the connection, should then send a PING message to the "receiver" node. (this triggers the initiator's NAT to allow and route incoming pckets from the receiver's ip/port)

TODO: diagram message flow... define edge cases like timeouts and how nodes should behave.

TODO- finish definition of the protocol and convert this to a PR towards the spec so that people can comment on individual lines.

> **emhane** 2022-07-08: So this means the PING from the "receiver" to the "initiator" is dropped but places the entry in the "receiver's" state table for the "initiator's" PING to the "receiver" to be successful as long as it comes in less than 30 seconds, the timeout of a UDP state table entry in many routers, i.e. the time it takes for the RELAYRESPONSE to reach the "initiator" should be less than 30 seconds? The WHOAREYOU challenge of the "receiver" sent in response then uses the state table entry that the "initiator's" PING places in its state table to finalise the hole punching? 

> **AgeManning** 2022-07-12: Nice!  A few thoughts: 1. I'm a big fan of SSZ, we use it everywhere (in eth2 and lighthouse land) except discv5. Discv5 uses RLP still. I would suggest we stick to one or the other to avoid extra dependencies. Either use RLP here, or shift other other encodings in discv5 to SSZ. 2. In the `relay_response` is there are reason its a uint8 vs a bool? Do we have more than two responses?  @emhane - I agree. Typically the round-trip type for requests in discv5 is small, not longer than a few seconds usually, so hoping via an intermediary should be < 30s. I think the initial PING sent by the `receiver` sets up its IP/port mapping allowing future packets from the `initiator`.  This will proba

> **emhane** 2022-07-25: What if the body of the RELAYREQUEST is changed to ```from_node_enr: Enr, to_node_id: NodeId```? Sending the enr of the initiator in the body will supply the receiver with the information it needs to send the PING request to the initiator in step 4.

> **sambacha** 2022-09-15: Why not consider wireguard for this?

> **pipermerriam** 2022-09-15: > What if the body of the RELAYREQUEST is changed to `from_node_enr: Enr, to_node_id: NodeId`? Sending the enr of the initiator in the body will supply the receiver with the information it needs to send the PING request to the initiator in step 4.  Yes, this seems appropriate.  I now see that without this, the "receiver" node will not necessarily have enough information to send the PING to the initiator, which would mean they would end up needing to do a lookup for them in the network to find their ENR.  :+1:   

> **emhane** 2022-10-02: I have implemented your protocol outline @pipermerriam with the changes in @AgeManning 's comment above. Furthermore I changed - [`{response: 2}`](https://github.com/emhane/discv5/blob/5c7662934f79191c7916a1a18f695efeee9a12d3/src/rpc.rs#L19-L21) is in the body of the `RELAYRESPONSE` assembled by the `rendezvous` node in case the request to the `receiver` fails. This means a `RELAYREQUEST` is always responded, or the `initiator` knows the `rendezvous` it chose is faulty. - The [`nat` field contains the IP address](https://github.com/emhane/discv5/blob/5c7662934f79191c7916a1a18f695efeee9a12d3/src/discv5.rs#L649-L652) and the `nat` field exists 'exclusive or' the `ip` field (this is @AgeManni

> **emhane** 2022-10-03: I'm changing the `to_node_id` into `to_node_enr` in my implementation because otherwise a node has to store the enr of a peer that is potentially behind a NAT so that it knows where to send the hole-punch-ping upon a RELAYRESPONSE with body `{response: 1}`. This struct to store these ENRs of peers potentially behind a NAT has no obvious capacity limit. It is better if the hole-punch-ping is stateless. The RELAYREQUEST is still small in size in comparison to a NODES response.


## #199 discv5 topic discovery: efficiency vs resilience tradeoff (closed, kaiserd, 2022-03-02, closed 2022-03-14)
https://github.com/ethereum/devp2p/issues/199

[Discv5 topic discovery](https://github.com/ethereum/devp2p/blob/master/discv5/discv5-theory.md) uses `topic radius` as a compromise between efficiency and resilience against eclipse attacks.
I was wondering if topic providers could gain both query efficiency and resilience by placing advertisements at several nodes in ranges of increasing size.
Maybe it would be sufficient to do this without estimating an optimal radius.
Topic providers could start these advertisements in parallel.

Further, topic providers could additionally advertise respective topics as extra fields in their ENRs. This corresponds to advertising topics at radius $2^256$ basically for free, adding additional resilience.


> **fjl** 2022-03-03: Hi,  the topic system is still in the design phase, and a lot of research has happened since the text that's in the spec now was written. In our current research prototype, the concept of 'topic radius' has been removed. I'm in the last stages of completing the prototype and will update the spec soon.  If you are in interested, you can check out our research at  - https://github.com/harnen/service-discovery-paper - https://github.com/datahop/p2p-service-discovery

> **kaiserd** 2022-03-03: Thank you very much :)! I will read the documents you provided and come back.

> **kaiserd** 2022-03-13: The topic tables proposed in the paper are very similar to what I suggested. So, the problem I described is already covered :). Thank you :). [Waku v2](https://wakunetwork.com/) could be mentioned as one of the applications benefiting from the enhanced discv5 proposed in the paper; this could further strengthen the motivation. I will write a PR with things that came to my mind while reading the paper (and a few typo fixes etc); maybe this is helpful.  One more question @fjl regarding discovery efficiency: What is your suggestion for integrating resource restricted devices (e.g. Browser apps, mobile devices) into the discovery process? Do you envision them being part of discv5 maintaini

> **fjl** 2022-03-14: Regarding the paper, we are still working on it.  When you ask about browsers, what do you have in mind specifically? Browsers cannot participate in discv5 because they cannot speak the UDP protocol. Browsers usually don't have anything to offer to the network, they can only leech, and if they would advertise services, the service availability would be short-lived. For these reasons, I am not interested in adding browser support in this system.  It's a bit different with mobile devices. I think it is possible to run discv5 directly on mobile phones, the protocol is not that resource-hungry.  One thing that I'm interested in adding is explicit support for NAT traversal. Right now, nodes

> **kaiserd** 2022-03-14: Yes. Thank you. The issue is covered by the new research :).  Regarding browsers, I was thinking about [portal](https://github.com/ethereum/portal-network-specs/issues/71), and [this](https://github.com/acolytec3/ultralight-browser-client)  discv5 browser implementation.  Yes, I did some NAT related stuff some time ago :). I will have a look and put this as an open issue in our roadmap. (most of the things (not NAT related) I worked on are on internal University gitlab instances though 😅).  I opened a [PR](https://github.com/harnen/service-discovery-paper/pull/5) with some comments on the paper's git repo. As I said there, I could add an estimation of the cost (in expected overlay ho


## #122 discv5: decide on proof-of-work for node identities (open, fjl, 2019-10-22)
https://github.com/ethereum/devp2p/issues/122

This issue attempts to collect our options regarding proof-of-work on node identities.
This isn't a complete solution just yet, more a place where we can dump thoughts and
collect research.

First, let's describe what the problem is:

discv5 is a Kademlia-inspired system. As such, it relies on the XOR distance measure to
establish routing tables, forming an overlay network. All known structured overlay
networks are known to be susceptible to attacks (such as the eclipse attack) based on
attacker-chosen node IDs. Proof-of-work is one solution to this problem. If generating a
new node identity required a certain amount of computational work, attackers would have a
harder time creating chosen node IDs to influence routing tables.

Another solution is to design an overlay network that doesn't use node IDs for routing, or
using an unstructured network topology. If such a design exists, and fulfills the
requirements we have for node discovery, I'd strongly prefer to use it instead of adding
proof-of-work. Unfortunately I don't know of any overlay design with those properties.

### How much work?

Creating a new node identity is a one time process for most users, but a repeated task for
the attacker. The kind of attacker we want to rule out is one using many cheap cloud
servers. These are typically memory-constrained. If creating a new node required 4GB of
memory, it'd be harder to parallelize this operation at the cost of raising the barrier of
entry into the network. We are less concerned with CPU time consumption of the
proof-of-work function. Computation times up to ten seconds are no issue for most people,
especially for a one-time task.

### Suitable proof-of-work functions

Since all network participants should verify the proof-of-work value if provided, the
function chosen must be asymmetric, i.e. verification should take very little effort. We
also need to consider that the chosen function must be simple to implement in multiple
programming languages. It'd be best to choose something that's already available.

There aren't a lot of functions to choose from here, so we might as well look at all the
current options:

- Ethash. This is widely implemented across languages already. A huge downside with ethash
  is the verification time. We're already struggling with ethash verification performance
  for Ethereum block validation on smaller devices.
- Equihash. This function is used for zcash and several other currencies. One issue here
  was that I couldn't find many implementations.
- Cuckoo Cycle. This one is used by grin, and also in bitcoin's peer-to-peer networking
  layer. It's really simple to implement the algorithm and verification is essentially
  free. One downside with this function is the proof size. Cuckoo cycle proofs are L * 4
  bytes, where L is typically > 20. This makes it unsuitable for inclusion in ENR (see
  below).

### Implementation Ideas

In discv5, node IDs are derived from node records using an 'identity scheme'. This is good
because any piece of metadata can be attached to the node and relayed in discovery, or
even across multiple discovery systems. This additional metadata can also be used to
derive the overlay node ID.

There are multiple ways to integrate proof-of-work into ENR, depending on how much
flexibility we want. If the proof-of-work value would influence the node ID directly, we'd
need to define a new identity scheme for it. We could also leave the identity scheme as-is
and add an attribute containing a value related to the ID created by any scheme. I am
strongly leaning toward the latter approach, since it allows us to keep improving the PoW
while keeping the ID stable.

If we were to choose Cuckoo Cycle, an additional complication would be transmitting the
proof value in the discovery protocol. I [did research this a bit](https://gist.github.com/fjl/8bbba84de9f1b8a995ef440f8a48d619): to make this work,
we'd add an ENR attribute containing an 8-byte PoW nonce. This attribute would simply
signal support for proof-of-work. To actually create the proof, we'd basically try random
nonces until a cuckoo cycle is found for the `sha256(node-id || nonce)` input value. The
proof would have to be transmitted in a new protocol message or during the handshake.


> **djrtwo** 2019-10-23: I'm worried that although you can now model the cost of eclipsing a node as non-zero, this cost will still likely be relatively insubstantial to an attacker if we keep the cost low enough for normal nodes (and even resource constrained devices).  It also seems that we would need to keep the PoW fixed rather than dynamically adjusting (like in a PoW consensus) to ensure that an attacker can't make it costly for honest nodes to participate. [It is also unclear at first glance how you would actually do a dynamic PoW in this context..]  How do you plan on choosing a suitable value for the difficulty of the PoW?  This problem is fundamental to DHTs, right? Are there any other novel solution

> **fjl** 2019-10-23: > It also seems that we would need to keep the PoW fixed rather than dynamically adjusting (like in a PoW consensus) to ensure that an attacker can't make it costly for honest nodes to participate. [It is also unclear at first glance how you would actually do a dynamic PoW in this context..] >  > How do you plan on choosing a suitable value for the difficulty of the PoW?  Yes, the idea here is to keep a static PoW target. There is no way to attack that in the same way the blockchain 'difficulty' could be attacked. We'd basically decide on the amount of resources creating a node ID should take and put these parameters into the software. Changing it would be a software update.  > This pr

> **fjl** 2019-10-23: Actually, let's go on that tangent right now. Most ideas in discv5 (basic wire protocol, ENR, liveness check logic, topic queues) are universal and not specifically tied to the Kademlia structure. Topic ad distribution is, but only in that it builds on the idea of XOR distance, and we're actually still unsure about how to do the distribution right.  If we'd break routing, essentially removing Kademlia from the protocol, we'd need something to replace it. That something needs to have:  - size-bounded local storage of a subset of the network - an algorithm to enumerate the entire network, and defined subsets of the network - critically: a structure that doesn't depend on node IDs or IP a

> **dryajov** 2019-12-04: cc @dryajov

> **tfalencar** 2020-02-04: Has there been a decision on this topic? I think the PoW solution is not very future proof, since as soon as at least one ASIC exists for the algorithm chosen, keys for the network can be sold in bulks cheaply enough that undermines the purpose of this mechanism. So in the end all that is left is a false sense of security, yet with all the downsides of the approach: I.e. low end devices unable to join etc. Or do I miss anything? 

> **fjl** 2020-02-04: No decision has been made so far. I don't like PoW either.

> **fjl** 2020-02-07: Simple idea to try from @zsfelfoldi:  If we change the node distance calculation to be based on the hash of the node's IP address, it would be much harder to generate chosen IDs. We can actually pull this off with discv5 because the protocol verifies IP addresses (i.e. they can't be spoofed) and we can detect our own global IP address using the PING/PONG source address field.  There are some downsides to this idea: if routing is completely dependent on IP address distribution, we have to deal with odd cases like many nodes being behind the same NAT address. There would also be logic specific to IPv6 to avoid mining on an address suffix.

> **tfalencar** 2020-02-09: That's an interesting idea. One concern I have is that it would mean if a client is changing IP's frequently (which is common since most home ISP's do not provide static IP's by default), would that mean severe down-time for home users every time their IP changes (since the client needs to restart the whole peer discovery and reputation building from scratch) ?   One solution would be, after a first connection with a (new) peer, make it so that all his peers would accept subsequent incoming connections from new IP's, as long as the hash of that IP is signed with the same formerly provided public-key (say, during handshake). Makes sense?  So:  First connection -  > new peer registered if


## #254 DiscV5: New HDWallet based identity scheme. (open, pipermerriam, 2024-03-21)
https://github.com/ethereum/devp2p/issues/254

### HD-Identity scheme

The idea is to introduce a new identity scheme for the Discovery V5 network.  This new identity scheme would be based on the [BIP32](https://bips.xyz/32) Hierarchical Deterministic Wallet scheme.

The identity would be a combination of the parent key and the derivation path for the child key, with the child-key being the `node-id` exposed to the network.

### Motivation

In the Portal Network, we have two use cases for this.

First, is for our bridge infrastructure.  These nodes are responsible for injecting content into the network.  We want them to be able to operate in the network using ephemeral node-ids that are use for a brief period of time (minutes/hours) after which they cycle to a new location in the network.  It would be useful for us to be able to link all of these nodes together in our network monitoring infrastructure so that we can know that they are all effectively the same machine as we gather metrics and information about the size and shape of our network.

Second, is for *large* nodes.  The way Portal is constructed, it is ineffective for a node to store significantly above average amounts of data.  For this reason, we want to architect our clients so that above certain thresholds, a node will "split" itself into multiple identities on the network.  A single client that concurrently operates multiple node-ids on the network.  It would be ideal to be able to cryptographicaly link these node-ids together in our monitoring infrastructure so that we can get an accurate picture of the network size.



@fjl is this something you'd be willing to entertain adding to the protocol?

> **fjl** 2024-03-22: It sounds like you want this as an ENR identity scheme? So there would be another entry for the derivation path in the ENR, and it would be used to derive the node ID. It would definitely work...  However I am curious about the motivation. You mention the 'monitoring infrastructure' two times. If this is just to tie 'logical nodes' together for analysis purposes, you wouldn't actually need an identity scheme. You are free to announce the base key and derivation path in the ENR in addition to the `secp256k1` key used for the node ID. That would still allow observers of the network to figure out which nodes are related (and verify the derivation...) but it'd be less changes to the protocol i


## #156 discv5: TALKREQ/TALKRESP to allow extending the protocol (closed, pipermerriam, 2020-07-29, closed 2020-07-29)
https://github.com/ethereum/devp2p/issues/156

From @fjl in the research discord:


> In the stable spec release, due next week, I  will add the `TALKREQ/TALKRESP` messages.
> The idea behind those is allowing you to install basic message handlers behind a protocol name, in discovery
> The request is `TALKREQ [ req-id, protocol, data ]`
> You could use this mechanism for your data DHT experiment
e.g. you could add a handler for your "chaindata" protocol (or whatever you want to call it) and serve the requests this way. If you announce the capability to serve data this way in ENR, it should be pretty easy to build an extra routing table for your data DHT.
> Does that sound like a good starting point?
> The `TALKREQ` thing is a very flexible extension point, I think. The intended use for this is 'agreeing to talk', which is why it's called `TALKREQ`. But since it's a totally free-form extension point, it could also be used for experiments.
```

A brief search yielded no information about a `TALKREQ/TALKRESP` set of messages.  Their usage and implementation looks relatively intuitive.  Is this still planned/wanted.  If so I can take a stab at opening a PR to add these message types.

> **fjl** 2020-07-29: Hey, sorry, life got in the way and I didn't have the time to finish up the spec yet. I did define those messages in my local branch for the update, just pushed it to #157.

> **pipermerriam** 2020-07-29: No need to apologize at all.  I just recently started hammering on our python implementation of the spec and wanted to keep track of this.  :heart: 


## #83 discv5: transport pre-negotiation packet (LETSTALK) (closed, FrankSzendzielarz, 2019-04-12, closed 2020-10-07)
https://github.com/ethereum/devp2p/issues/83

This is more of a discussion starter / idea than a concrete proposal:

Although it's not yet documented, the discv5 spec seems to be evolving towards encrypted aes-gcm based communication, rather than obfuscation and recoverable signatures....

Assuming we get there, the following idea:

0) The discv5 protocol now involves a quick handshake of secrets and keys from ENRs, before any kind of Kademlia communication can happen
1) Aes-gcm allows parallel communication
2) Can the same shared secrets and cypher ('channel') be re-used for TCP?
3) Because it is aes-gcm, large messages can be streamed.
4) This would allow ETH (etc) protocol to work without handshake.

Regarding libp2p - other implementations that want to use libp2p for flexibility and interoperability could do so (eg: polkadot) - and they could be able to communicate with nodes that use such a mechanism as proposed above (???). Eth 2.0 will use discovery v5 anyway in all likelihood.

However, for implementations that want to deliver a single performance optimized method of networking that employs a common udp+tcp handshake, the discovery 'channel' (pardon the pun) and this aes-gcm encrypted communication would be all that was needed, as long as the transport was reliable. Which particular transport outside of TCP could in future be determined by ENR (eg: ETH = tcp 30303, http 80 etc)

Thoughts?


> **fjl** 2019-08-15: If needed, we can add a protocol message like `LETSTALK` to help with establishing communication through another transport protocol. This kind of message can relay key material or initialization data for a new connection.   Regarding the secrets, I think the outputs of the handshake should NOT be reused in any way. It's fragile enough as-is.

> **fjl** 2019-11-22: The need for this is now becoming more urgent since @zsfelfoldi wants to add pre-negotiation to les.   Here's the use case: when a client finds a server, it needs to establish a TCP connnection and run the handshake only to find out that the provided service is too expensive or not enough capacity is available. Discovery should be able help with this issue by providing enough information to make an informed connectivity decision.  With the LETSTALK packet from the previous comment, pre-negotiation would look as follows:  ``` A -> B   LETSTALK [<req-id>, "les"] A <- B   LETSTALKRESPONSE [<req-id>, <server-info>] ```  

> **fjl** 2019-11-22: We might need a better name for this new packet pair, and a clearer definition of its semantics.


## #229 discv5: sub-protocol data transmission (open, fjl, 2023-04-01)
https://github.com/ethereum/devp2p/issues/229

This is a proposal for a discv5 protocol extension that supports transferring
arbitrary sub-protocol data over an encrypted connection.

### Motivation

The motivation for this protocol is putting Portal Network's uTP connections on a
more solid foundation. At this time, [uTP transfers in the Portal Network](https://github.com/ethereum/portal-network-specs/blob/master/discv5-utp.md) use
discv5 TALKREQ messages as a uTP packet enclosure. There are some downsides to that.

- The discv5 packet frame + TALKREQ message add overhead of ~90 bytes per packet, and
  processing of message packets is relatively expensive. The discv5 wire protocol is
  not designed for high-throughput data transfer connections. It is designed to
  efficiently perform short request/response exchanges with many different nodes. It
  is for this reason that every message packet sent must carry enough information to
  start a handshake.

- TALKREQ is a request message and requires a response. discv5 messaging and the
  handshake are based on the assumption that every request message triggers at least
  one response. TALKREQ is defined to have exactly one TALKRESP response, and for
  good reason: talk exchanges are intended as an upgrade path into another wire
  protocol (like the [HTTP/1.1 Upgrade header](https://developer.mozilla.org/en-US/docs/Web/HTTP/Protocol_upgrade_mechanism) and there is no guarantee on the
  ordering of responses. Allowing multiple responses [is being discussed](https://github.com/ethereum/devp2p/issues/192), but
  would create additional complexity in implementation APIs. If no TALKRESP response
  is observed, it is undecidable whether the recipient of TALKREQ has failed to
  receive the request, has decided not to respond, or the response got lost. Leaving
  out the response also breaks security assumptions in the handshake if TALKREQ is
  the initial message in a discv5 session (key confirmation does not occur).

### Proposal

#### Session Table

Implementations should keep a *sub-protocol session table*, containing session
records. Sessions are identified by the IP address of the remote node and the
`ingress-id` value. Inactive sessions are removed from the table as
they time out. Suitable session timeouts depend on the sub-protocol.

A session record contains:

- `ip`, the IP address of the remote node
- `ingress-id`, used to locate the session
- `ingress-key`, used for decrypting received packets
- `egress-id`, used as the session ID value in sent packets
- `egress-key` and `nonce-counter`, used for encrypting sent packets
- the sub-protocol that initiated the session

#### Establishing a Session

It is expected that sessions will be established through an existing encrypted and
authenticated channel, such as discv5 TALKREQ/TALKRESP. **There is no in-band way to
create a session.**

We assume that the implementation provides a procedure `newsession` which derives
keys and creates a new entry in the table. Keys and ID values are created as follows.

    newsession(initiator-secret, recipient-secret, protocol-name)
        initiator-secret :: bytes16
        recipient-secret :: bytes16
        protocol-name :: bytes

        ikm    = initiator-secret || recipient-secret
        salt   = ""
        info   = "discv5 sub-protocol session" || protocol-name
        length = 48
        kdata  = HKDF(salt, ikm, info, length)

        initiator-key = kdata[0:16]
        recipient-key = kdata[16:32]
        initiator-id = kdata[32:40]
        recipient-id = kdata[40:48]

        When called on the initiator side:
          egress-id, egress-key = recipient-id, recipient-key
          ingress-id, ingress-key = initiator-id, initiator-key

        When called on the recipient side:
          egress-id, egress-key = initiator-id, initiator-key
          ingress-id, ingress-key = recipient-id, recipient-key

In order to establish a sub-protocol session, the initiator creates its
`initiator-secret` using a secure random number generator. It sends an appropriate
TALKREQ message containing `initiator-secret` and any other information necessary for
requesting a sub-protocol connection.

If the recipient agrees with the creation of the connection, it generates the
`recipient-secret` and calls `newsession()` to create a session. It then sends an
affirmative TALKRESP message containing the `recipient-key`, and possibly other
sub-protocol specific data.

When the initiator receives TALKRESP containing the `recipient-secret`, it also calls
`newsession()` to create and store the session. At this point the session is established
packets can be sent in both directions.

Note that the first sub-protocol packet must be sent by the session initiator, since
the session recipient doesn't know if and when the TALKRESP message will arrive. This
limitation can be inconvenient for sub-protocols using a request/response scheme
where data is to be served by the session recipient immediately after establishment.
The first sub-protocol packet can have an empty payload in this case, but it really
must be sent to confirm validity of the session.

The listing below shows an example packet exchange where node `A` is the initiator
and node `B` is the recipient.

    A -> B  TALKREQ (... initiator-secret ...)
    A <- B  TALKRESP (... recipient-secret ...)
    A -> B  sub-protocol packet
    A <- B  sub-protocol packet
    A <- B  sub-protocol packet
    ...

#### Packets

Sub-protocol packets have a simple structure with total overhead of 36 bytes,
including the GCM tag (which is a part of `ciphertext`).

    packet = session-id || nonce || ciphertext
      session-id :: uint64
      nonce      :: uint96
      ciphertext :: bytes

To send a sub-protocol packet for an existing session, the `session-id` of the packet
is assigned from the `egress-id` of the session. `nonce` is selected by incrementing
the session's `nonce-counter` value. It is recommended to also fill a part of the
`nonce` using a secure random number generator. Now the ciphertext is created:

    ciphertext = aesgcm_encrypt(egress-key, nonce, payload, egress-id)

When the node receives a UDP packet, it first checks that the packet data has a
length of at least 20 bytes. It then performs a lookup into the *sub-protocol session
table* by interpreting the first 8 bytes of the packets as a `session-id`. This value
is used to look for an active session with a matching `ingress-id` and IP address
value.

If there is no matching session, the packet is considered off-protocol and is
submitted for processing as a regular discv5 packet.

If a session exists, the node performs AES/GCM decryption/authentication. Packets
failing this step are discarded. If authentication succeeds, the session's idle timer
is extended and the decrypted plaintext is dispatched to the sub-protocol
implementation.

#### Security Considerations

This section explores some of the design choices from a security point-of-view.

- The key agreement scheme assumes an existing encrypted and authenticated
  communication channel. As such, key material is passed directly between
  participants. Any breach of session keys for this channel is also a breach of
  sub-protocol session keys.

- Both parties contribute key material used for session identifiers and keys. This is
  done to ensure that plain-text packet data cannot be predetermined or assigned with
  malicious intent by the initiator or recipient. It's also convenient because only a
  single value needs to be communicated across during session establishment.

- Sessions can be created with little overhead. Implementations should place limits
  on the number of concurrent sessions that can be created. It is good practice to
  have a limit on the total number of active sessions, because an attacker could use
  a large number of nodes to work around address-based limits.

- Since `session-id` values are transmitted plain-text, an observer in a privileged
  network position will be able to determine which packets belong to a single session.

- The protocol does not provide any ordering or transfer reliability guarantees.
  Sub-protocols are expected to provide such guarantees if needed.


> **pipermerriam** 2023-04-01: Rough/loose internal plan from portal network side is to do a POC implementation of UTP on top of this protocol change so that we can get some hands-on experience with the ergonomics.  The only "concern" that I have is the plain-text `session-id` and the possibility of network level packet filtering, however, such filtering would only end up applying to a single session and its likely that we would do something like use a new session for each UTP stream... so I'm not really sure that it would even be very effective/feasible for someone to try and do this kind of filtering.  Do you have any additional thoughts here?  I assume that the overhead of making the packets fully opaque adds unwante

> **fjl** 2023-04-01: Nice that you are considering to implement it! I personally haven't tried to implement it yet...  I think it's not possible to apply filtering to this protocol, for a single session or at all, because:  - Session IDs used by the are random numbers that can't be guessed ahead of time. - Session/stream tagging is very common in all kinds of protocols. It's not like we're the only protocol that sends UDP packets where the first field is a number identifying the data stream. - Everything else in the packet is random data. We have a dedicated obfuscation mechanism in discv5 because the packet frame has multiple identifying features, i.e. specific byte offsets that will always have the same 

> **emhane** 2023-04-06: Why divide up the receiving and sending with two encryption keys? It doesn't clearly state here where the sub-protocol session management should be done. I think it should be done by the app running discv5 and packets should be passed directly through to the app as the tuple (src-addr, encrypted-packet), and down to the discv5 socket as (dst-addr, encrypted-packet). This means that encryption is a black box to discv5 and the app can tell discv5 to blacklist certain malicious peers if it so wishes based on failure to match a session or whatnot. What I think belongs to discv5 protocol of this is - the packet decoding and encoding at socket level as (connection-id, nonce, encrypted-data), to e

> **fjl** 2023-04-06: Just to clarify: the proposal is not intended to be a part of the discv5 wire protocol spec. It is just intended to show how sub-protocol sessions/multiplexing can be done at all, because doing this safely isn't entirely trivial.  The extent of discv5 integration here is: discv5 is the transport for session establishment, and both protocols can run on the same port.

> **fjl** 2023-04-06: > Why divide up the receiving and sending with two encryption keys?  It is a common practice to do that. Having a separate write key on each side avoids issues where the nonce could be reused, among other things. TLS does this too. You can read more about it in [this StackExchange answer](https://crypto.stackexchange.com/questions/2878/separate-read-and-write-keys-in-tls-key-material). The discv5 wire protocol also uses a separate write key for each side.

> **fjl** 2023-04-14: I have created a working prototype implementation over at https://github.com/fjl/discv5-streams/tree/main/session.

> **emhane** 2023-05-14: I've been implementing this crypto so rust and go can interface. Under heading **Packets**, it's 22 bytes right? the tag is u16?

> **fjl** 2023-05-14: GCM tag size used in the Go code is 16 bytes (i.e. u128).  The packet header is 20 bytes (8 bytes `session-id`, 12 bytes `nonce`). 

> **fjl** 2023-05-14: We could go with a smaller `session-id`. 4 bytes is probably sufficient. But let's try interop with ID size 8 bytes for now.

> **emhane** 2023-05-15: > GCM tag size used in the Go code is 16 bytes (i.e. u128). >  > The packet header is 20 bytes (8 bytes `session-id`, 12 bytes `nonce`).  in rust too it's 16 bytes, my bad, got confused at the end yesterday with the aes-gcm crate's own type for unsigned ints. nice, yeah let's interop with 8 bytes id.

> **emhane** 2023-05-15: [utp accounts for the unordered arrival of udp packets](https://github.com/jacobkaufmann/utp/blob/a2f61be75727c8880b36054c1f762d5ceded6bc2/src/recv.rs#L69-L97) and we can make utp transmit an event to a session manager when a `seq_num` [has already been seen](https://github.com/jacobkaufmann/utp/blob/a2f61be75727c8880b36054c1f762d5ceded6bc2/src/recv.rs#LL50C15-L50C15) so the session is failed, I'm expecting the code looks somewhat similar in go. so the nonce counter is purely to make sure that the packet is unique so the cipher can't be broken with analysis, correct?

> **fjl** 2023-05-15: Yes, the nonce of the outer packet frame is for encryption/authentication purposes only. 
