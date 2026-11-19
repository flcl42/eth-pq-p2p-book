
# Bandwidth-Efficient Transaction Relay in Bitcoin (Erlay), Naumenko, Maxwell, Wuille, Fedorova, Beschastnikh, arXiv 1905.10518v2

Source: https://arxiv.org/abs/1905.10518
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(1, 125), (140, 240), (400, 460), (560, 590), (730, 775), (840, 852)].

```text
                                       Bandwidth-E icient Transaction Relay in Bitcoin

                                            Gleb Naumenko              Gregory Maxwell                                        Pieter Wuille

                                          naumenko.gs@gmail.com           greg@xiph.org                                  pwuille@blockstream.com
                                       University of British Columbia                                                            Blockstream

                                                                     Alexandra Fedorova                          Ivan Beschastnikh

                                                                               sasha@ece.ubc.ca                     bestchai@cs.ubc.ca
                                                                       University of British Columbia        University of British Columbia

arXiv:1905.10518v2 [cs.CR] 3 Jun 2019  ABSTRACT                                                              tx created     tx relayed                    tx validated
                                                                                                             and signed  to other nodes                 by other nodes
                                       Bitcoin is a top-ranked cryptocurrency that has experienced huge
                                       growth and survived numerous a acks. e protocols making up                 tx     n more blocks       block B    tx included
                                       Bitcoin must therefore accommodate the growth of the network          confirmed     mined that        relayed    in a mined
                                       and ensure security.                                                                              and validated
                                                                                                                         follow block B                   block B
                                          Security of the Bitcoin network depends on connectivity be-
                                       tween the nodes. Higher connectivity yields be er security. In        Figure 1: Lifecycle of a Bitcoin transaction. In this paper
                                       this paper we make two observations: (1) current connectivity         we optimize the protocols for relaying transactions between
                                       in the Bitcoin network is too low for optimal security; (2) at the    nodes in the Bitcoin network (grey box).
                                       same time, increasing connectivity will substantially increase the
                                       bandwidth used by the transaction dissemination protocol, mak-        were increased from the currently used eight outbound connections
                                       ing it prohibitively expensive to operate a Bitcoin node. Half of     to 24, the per-node bandwidth used for relaying transactions would
                                       the total bandwidth needed to operate a Bitcoin node is currently     exceed 50GB/month. is would make it prohibitively expensive
                                       used to just announce transactions. Unlike block relay, transaction   for some users to operate a Bitcoin node. Despite this ine ciency,
                                       dissemination has received li le a ention in prior work.              transaction relay has not received much a ention in scienti c liter-
                                                                                                             ature, in contrast to block relay [2, 12, 48].
                                          We propose a new transaction dissemination protocol, Erlay,
                                       that not only reduces the bandwidth consumption by 40% assum-               e overarching reason why the Bitcoin transaction relay proto-
                                       ing current connectivity, but also keeps the bandwidth use almost     col is ine cient is that it relies on ooding. A Bitcoin transaction
                                       constant as the connectivity increases. In contrast, the existing     corresponds to a transfer of funds between several accounts. Fig. 1
                                       protocol increases the bandwidth consumption linearly with the        overviews the lifecycle of a transaction in the Bitcoin network. To
                                       number of connections. By allowing more connections at a small        be accepted by the network of nodes, a transaction must be rst
                                       cost, Erlay improves the security of the Bitcoin network. And, as we  disseminated, or relayed, throughout the network. en it must be
                                       demonstrate, Erlay also hardens the network against a acks that       validated and included into a block with other valid transactions.
                                       a empt to learn the origin node of a transaction. Erlay is currently  Finally, the block containing the transaction must be relayed to all
                                       being investigated by the Bitcoin community for future use with       the nodes. Every Bitcoin transaction must reach almost all nodes in
                                       the Bitcoin protocol.                                                 the network, and prior work has demonstrated that full coverage
                                                                                                             of the network is important for security [53].
                                       1 INTRODUCTION
                                                                                                                Today, Bitcoin disseminates transactions by ensuring that every
                                       Bitcoin is a peer-to-peer (P2P) electronic cash system [44]. Recent   message received by a node is transmi ed to all of its neighbors.
                                       estimates indicate that there are over 60,000 nodes in the Bitcoin
                                       network 1(as of March 2019). To keep up with the growth in the           is ooding has high fault-tolerance since no single point of fail-
                                       number of nodes and usage of the network, the system must be          ure will halt relay, and it has low latency since nodes learn about
                                       continually optimized while retaining the security guarantees that    transactions as fast as possible [35].
                                       its users have come to expect.
                                                                                                                However, ooding has poor bandwidth e ciency: every node in
                                          Security of the Bitcoin network depends on adequate network        the network learns about the transaction multiple times. Our em-
                                       connectivity. Bitcoin literature has repeatedly recommended in-       pirical measurements demonstrate that transaction announcements
                                       creasing the number of connections between nodes to make the          account for 30-50% of the overall Bitcoin tra c. is ine ciency
                                       network more robust [7, 15]. As we explain in Section 3, certain      is an important scalability limitation: the ine ciency increases as
                                       a acks become less successful if the network is highly connected.     the network becomes more connected, while connectivity of the
                                                                                                             network is desirable to the growth and the security of the network.
                                          Unfortunately, increasing the connectivity of the Bitcoin network
                                       linearly increases the bandwidth consumption of transaction relay--      Prior work has explored two principal approaches to address
                                       the protocol that currently takes up half of the total bandwidth      this ine cient use of bandwidth. e rst is the use of short trans-
                                       required to operate a Bitcoin node. Today, transaction relay alone    action identi ers (to decrease message size) [31]. e second is
                                       consumes as much as 18GB per node per month. If the connectivity      to exclusively use blocks and never transmit individual transac-
                                                                                                             tions [37]. Both approaches are inadequate: short identi ers only
                                       1h ps://luke.dashjr.org/programs/bitcoin/ les/charts/so ware.html

    Private nodes [Max inbound: 0, Max outbound: 8]                       tx Peer 1               Peer 2

                               ...                                        tx valida+on     INV
                                                                                        hash(tx)
                           ...
                                                                                        GETDATA
        Public nodes [Max inbound: 125, Max outbound: 8]                                hash(tx)
Figure 2: Private and public nodes in the Bitcoin network.
                                                                                            tx

                                                                          Figure 3: Transaction exchange between two peers.

reduce the constant factor and do not scale with the connectivity of      network. Once they have joined the network, public and private
the network, while using only blocks creates spikes in block relay        nodes are indistinguishable in their operation: both node types per-
and transaction validation. We discuss these approaches further in        form transaction and block validation, and relay valid transactions
Section 11.                                                               and blocks to their peers.

      e contribution of this paper is Erlay, a new protocol that we             e current version of the Bitcoin transaction relay protocol
designed to optimize Bitcoin's transaction relay while maintaining        propagates messages among nodes using di usion [1], which is a
the existing security guarantees. e main idea behind our protocol         variation on random ooding. Flooding is a protocol where each
is to reduce the amount of information propagated via ooding              node announces every transaction it receives to each of its peers.
and instead use an e cient set reconciliation method [42] for most        Announcements can be sent on either inbound and outbound links.
of the transaction dissemination. In addition, we design the Erlay        With di usion, a peer injects a random delay before announcing a
protocol to withstand DoS, timing, and other a acks.                      received transaction to its peers. is mitigates timing a acks [46]
                                                                          and signi cantly reduces the probability of in- ight collisions (when
   We implemented Erlay in a simulator and as part of the mainline        two nodes simultaneously announce the same transaction over the
Bitcoin node so ware, and evaluated Erlay at scale. Our results           link between them).
show that Erlay makes announcement-related bandwidth negligible
while keeping latency a small fraction of the inter-block interval.             e protocol by which a transaction propagates between two
                                                                          peers is illustrated in Fig. 3. When a Bitcoin node receives a trans-
   In summary, this paper makes the following contributions:              action (peer 1 in Fig. 3), it advertises the transaction to all of its
                                                                          peers except for the node that sent the transaction in the rst place
       � We analyze bandwidth ine ciency of Bitcoin's transaction         and other nodes from which it already received an advertisement.
          relay protocol. We do this by running a node connected to       To advertise a transaction, a node sends a hash of the transaction
          the Bitcoin network as well as by running a simulation of       within an inventory, or INV message. If a node (peer 2 in Fig. 3)
          the Bitcoin network. Our results demonstrate that 88% of        hears about a transaction for the rst time, it will request the full
          the bandwidth used to announce transactions (and around         transaction by sending a GETDATA message to the node that sent
          44% of the overall bandwidth) is redundant.                     it the INV message.

       � We propose a new, bandwidth-e cient, transaction relay              We refer to the transaction-advertising portion of the protocol
          protocol for Bitcoin called Erlay, which is a combination       (all the INV messages) as BTCFlood. Since it relies on ooding, most
          of fast low-fanout ooding and e cient set reconciliation,       transactions are advertised through each link in the network in one
          designed to work under the assumptions of the Bitcoin           direction (except those that are advertised during the block relay
          network.                                                        phase). As a result, a node with n connections will send and receive
                                                                          between n and 2n INV messages for a single transaction (two nodes
       � We demonstrate that the protocol achieves a close to opti-       may announce the same transaction simultaneously to each other).
          mal combination of resource consumption and propagation
          delay, and is robust to a acks. Erlay reduces the bandwidth        Both public and private nodes limit the number of inbound and
          used to announce transactions by 84% immediately, and           outbound connections (Fig. 2). By default a private node has no
          allows the Bitcoin network to achieve higher connectivity       inbound connections and up to 8 outbound connections, while a
          in the future for be er security.                               public node can have 8 outbound connections as well as up to 125
                                                                          inbound connections (but the inbound connection limit can be con-
   Next, we review the background for our work.
                                                                           gured up to around 1,000). us, as the number of private nodes
2 BITCOIN BACKGROUND                                                      in the Bitcoin network grows, the bandwidth and computational
                                                                          requirements to run a public node quickly increase. is is because
For the purpose of connectivity graph and propagation analysis,           private nodes connect to multiple public nodes to ensure that they
there are 2 types of nodes in the Bitcoin network: private nodes          are connected to the network through more than a single peer.
that do not accept inbound connections and public nodes that
do accept inbound connections (see Fig. 2). Public nodes act as a
[...]
                                                                                    0 8 16 24 32
Flooding is ine cient. BTCFlood sends many redundant trans-                                           Connectivity
action announcements. To see why, let us rst consider how many
announcements would be sent if the protocol were e cient. Since,         Figure 4: Analytical cost of relaying transactions via ood-
optimally, each node would receive each announcement exactly             ing for one Bitcoin node during one month.
once, the number of times each announcement is sent should be equal
to the number of nodes.                                                  announcing transactions. Se ing connectivity to 24 in Bitcoin today
                                                                         would cause transaction relay to consume over 15GB/month.
   Next, let us consider how many times an announcement is sent          Higher connectivity o ers more security. In P2P networks,
with BTCFlood. By de nition, each node relays an announcement            higher connectivity improves network security. is was demon-
on each of the links except the one where that announcement orig-        strated by both traditional P2P research [4, 5] and Bitcoin-speci c
inally arrived. In other words, each link sees each announcement         prior work [7, 15, 29, 36, 47].
once, if no two nodes ever send the same announcement to each
other simultaneously, and more than once if they do. erefore, in            Certain a acks become less successful if the network is highly
BTCFlood each announcement is sent at least as many times as the         connected [28, 36, 46]. e eclipse a ack paper [29] has shown that
number of links.                                                         fewer than 13 connections would be detrimental to the security
                                                                         of the network. A recently discovered vulnerability [17] relies on
   If N is the number of nodes in the Bitcoin network, the num-          InvBlock [41]. InvBlock is a technique that prevents a transaction
ber of links is 8N , because each node must make eight outbound          from being propagated by rst announcing it to a node, but then
connections. erefore, the number of redundant announcements              withholding the transaction contents for two minutes. With higher
is at least 8N - N = 7N . Each announcement takes 32 bytes out           connectivity, this a ack is easier to mitigate.
of 300 total bytes needed to relay a single transaction to one node.
( ese 300 bytes include the announcement, the response and the           4 PROTOCOL REQUIREMENTS
full transaction body). erefore, if at least seven out of eight an-
nouncements are redundant (corresponding to 224 bytes), at least         R1: Scale with the number of connections. Our main goal
43% of all announcement tra c is wasteful.                               is to design a transaction dissemination protocol that has good
                                                                         scalability as a function of the number of connections. is way, we
   We validated this analysis experimentally. We con gured a pub-        can make the network more secure without sacri cing performance.
lic Bitcoin node with eight outbound connections and ran it for          R2: Maintain a network topology suited for a decentralized
one week. During this time, our node also received four inbound          environment. Bitcoin's premise of a decentralized environment
connections. We measured the bandwidth dedicated to transac-             puts constraints on the design of its network. Although imposing
tion announcements and other transaction dissemination tra c.            a structure onto a network, e.g., by organizing it into a tree or
A received announcement was considered redundant if it corre-            star topology, or by using DHT-style routing, enables bandwidth-
sponded to an already known transaction. A sent announcement             e cient implementation of ooding, this also introduces the risks
was considered redundant if it was not followed by a transaction         of censorship or partitioning [36]. e topology of the network
request. According to our measurements (taken at multiple nodes          must, therefore, remain unstructured, and routing decisions must
at di erent locations) 10% of the tra c corresponding to received        be made independently by every node based on their local state.
announcements and 95% of the tra c corresponding to the sent             R3: Maintain a reasonable latency. Transaction propagation
announcements was redundant. Overall, 55% of all tra c used by           delays should remain in the ballpark of those experienced with the
our node was redundant.                                                  existing protocol. Low latency is essential to user experience and
Higher connectivity requires more bandwidth. Given that the              enables be er e ciency in block relay [12].
amount of redundant tra c is proportional to the number of links,        R4: Be robust to attacks under the existing threat model. Our
increasing the connectivity of the network (the number of out-           protocol must remain robust under the same threat model as that
bound links per node) linearly increases bandwidth consumption           assumed by the existing protocol. Similarly to Bitcoin, we assume
in BTCFlood.                                                             that an a acker has control over a limited, non-majority, number
                                                                         of nodes in the network, has a limited ability to make other nodes
   We modeled how the bandwidth consumption of disseminating             connect to it, and is otherwise unrestricted in intercepting and
one transaction across the network of 60K nodes increases with           generating tra c for peers that it is connected to.
connectivity. Fig. 4 (whose results we con rmed via simulation)
shows that announcement tra c turns dominant as the network
becomes more connected. With eight connections per node, a
private node may consume 9GB of bandwidth per month just for

                                                                      3

Public     Private                                                         up close to every node, then reconciliation can nish dissemina-
nodes:     nodes:                                                          tion using a small number of rounds. erefore, a key decision in
                                                                           low-fanout ooding is to which peers to relay.
                        Low-fanout
                        flooding                                              Set reconciliation. Set reconciliation was proposed as an alter-
                                                                           native to synchronization in distributed systems [42]. Using set
                       Reconciliation                                      reconciliation a node in a P2P network periodically compares its
                       Round 1                                             local state to the state of its peers, and sends/requests only the
                                                                           necessary information (the state di erence). Set reconciliation may
                       Reconciliation                                      be viewed as an e cient version of batching (accumulating multi-
                       Round 2                                             ple state updates and sending them as a single message). e key
                                                                           challenge in practical reconciliation is for the peers to e ciently
                        ...                                                compute their missing transaction state, and to limit the exchanged
                                                                           transactions to just those that the other peer is missing.
                       Reconciliation
                       Round n                                                Fig. 6 shows how Erlay a empts to nd a sweet spot in terms of
                                                                           bandwidth and latency by combining ooding, which wastes band-
Figure 5: Erlay disseminates transactions using low-fanout                 width but disseminates transactions quickly, and reconciliation,
  ooding as the rst step, and then several rounds of recon-                which takes longer, but does not waste bandwidth.

ciliation to reach all nodes in the network.                               5.1 Low-fanout ooding

Latency    Reconcilation                                                   Flooding is expensive, so we want to use it sparingly and in strategic
to reach                      Erlay                                        locations. For that reason, only well-connected public nodes ood
all nodes                                                                  transactions to other public nodes via outbound connections. Since
                                                                           every private node is directly connected to several public nodes,
                                     Flooding                              this policy ensures that a transaction is quickly propagated to be
                                                                           within one hop from the majority of the nodes in the network. As
           Bandwidth used                                                  a result, only one or two reconciliation rounds are needed for full
                                                                           reachability (R3). According to this, the protocol we propose may
Figure 6: Comparison of reconciliation, ooding, and Erlay                  be viewed as two-tier optimistic replication [51].
in their bandwidth usage and latency to reach all nodes.
                                                                              To meet our scalability goal (R1), we limit the ooding done by
      e transaction relay protocol must not be any more susceptible        public nodes to eight outbound connections even if the total number
to DoS a acks and client deanonymization, and must not leak any            of these connections is higher. is way, increasing connectivity
more information about the network topology [46] than the existing         does not increase transaction dissemination cost proportionally.
protocol.
                                                                                 e decision to relay through outbound connections, but not the
5 ERLAY DESIGN                                                             inbound ones, was made to defend against timing a acks [17, 46].
                                                                           In a timing a ack, an a acker connects to a victim and listens to
Traditionally, P2P networks addressed ine ciency of ooding by              all transactions that a victim might send on that link (the inbound
imposing a structured overlay onto an ad-hoc topology. We re-              connection for the victim). If an a acker learns about a transaction
frained from structured network organizations for security reasons         from multiple nodes (including the victim), the timing of transaction
discussed in Section 4. Instead, our design relies on two common           arrival can be used to guess whether a transaction originated at the
system-building techniques: delay and batching.                            victim: if it did then it will most likely arrive from the victim earlier
                                                                           than from other nodes. BTCFlood introduces a di usion delay to
[...]
                                                                             6

Library implementation. We created Minisketch2, a C++ library                 we enforce every peer to respond to reconciliation requests a er a
with 3305 LOC, which is an optimized implementation of the PinS-              small random delay (in our implementation, a Poisson-distributed
ketch [18] algorithm. We benchmarked the library to verify that               random variable which is on average Tri = 1 seconds), which is
set reconciliation would not create high computational workload               shared across reconciliation requests from all peers, and we rate-
on Bitcoin nodes. Fig. 9 shows the decoding performance on an                 limit reconciliations per peer. is measure would make Erlay
Intel Core i7-7820HQ CPU of our library (Minisketch) as compared              be er than BTCFlood at withstanding timing a acks.
to CPISync [54]3 for varying di erence sizes. Our library has sub-
millisecond performance for di erence sizes of 100 elements or                   Our measure in Erlay has the same idea as in ooding/low-fanout
fewer. As we will show later (Fig. 13) this performance is su -               di usion; however, having the ratio Tii /Toi higher makes timing
ciently fast for the di erences we observe in practice (in simulation         a acks less accurate, because during Tii (the average time before an
and in deployment).                                                           a acker receives a transaction) a transaction would be propagated
                                                                              to more nodes in the network.
   We used this library to build a reference implementation of
Erlay as a part of the Bitcoin Core so ware, which we evaluate in                We chose the interval of 1 seconds because a lower interval
Section 9.                                                                    would make Erlay more susceptible to timing a acks than Bitcoin,
Short identi ers and salting. e size of a transaction ID in the               and a higher interval results in a high latency.
Bitcoin protocol is 32 bytes. To use PinSketch [18], we have to use
shorter, 64 bit, identi ers. Using fewer bits reduces the bandwidth           7 EVALUATION METHODOLOGY
usage by 75% (R2), but it also creates a probability of collisions.
Collisions in transaction relay are an a ack surface, because a               In evaluating Erlay we focus on answering the following three
malicious actor may ood a network with colluding transactions                 questions:
and ll memory pools of the nodes with transactions, which would
then be propagated and con rmed in a very slow manner. us we                       (1) How does Erlay compare to BTCFlood in latency (the time
want to secure the protocol against such a acks (R4).                                   that it takes for the transaction to reach all of the nodes)
                                                                                        and bandwidth (the number of bits used to disseminate a
   While collisions on one side of a communication are easy to                          transaction)?
detect and handle, collisions involving transactions on both sides
may cause a signi cant slowdown. To mitigate this, we use di erent                 (2) How do the two parts of Erlay (low-fanout ooding and
salt (random data added to an input of a hash-function) while                           reconciliation) perform at scale and with varying connec-
hashing transaction IDs into short identi ers.                                          tivity, varying number of nodes, and varying transaction
                                                                                        rates?
      e salt value is enforced by the peer that initiates the connection,
and per Erlay's design, requests reconciliation. Since the peer re-                (3) How do malicious nodes impact Erlay's performance?
questing reconciliation also computes the reconciliation di erence,
the requestor peer would have to deal with short IDs of unknown                  We use measurement results from two sources to answer the
transactions. Since salt is chosen by the requestor, re-using the             questions above. First, we used a simulator to simulate Erlay on a
same salt for di erent reconciliations would allow him to compare             single machine (Section 8). Second, we implemented Erlay in the
salted short IDs of unknown transactions to the IDs received during           mainline Bitcoin client and deployed a network of Erlay clients on
                                                                              the Azure cloud across several data centers (Section 9).
 ooding from other peers at the same time.
Low-fanout di usion delay. Bitcoin ooding mitigates timing                       Simulator design. Our simulation was done with ns3. We mod-
a acks [46] and in- ight collisions by introducing a random de-               i ed an open-source Bitcoin Simulator [26] to support transaction
lay into transaction announcements. For timing a acks Bitcoin                 relay. e original simulator had 9663 LOC; the version we modi ed
assumes that an a acker connects (possibly, multiple times) to                has 9948 LOC.
the node (or takes over a fraction of outbound connections of the
node). In a low-fanout model, this a ack is not feasible, because                Our simulator is based on the INV-GETDATA transaction relay
transactions are ooded through outbound connections only.                     protocol (see Section 2). It is parameterized by the current ratio of
                                                                              public nodes to private nodes in the Bitcoin network and the trans-
   In- ight collisions are also not possible in the case of low-fanout        action rate based on the historical data from the Bitcoin network
relay through only outbound links, because transactions are always            (7 transactions per second on average). We simulate the di erent
announced in the same direction of a link.                                    ratios of faults in the network by introducing Black Hole nodes,
                                                                              which receive transactions but do not relay them.
   In consideration of these arguments as well as to reduce latency,
Erlay has a lower random di usion interval. Instead of usingToi = 2              Our simulator does not account for heterogeneous node re-
seconds for outbound connections and Tii = 5 seconds for inbound,             sources, the block relay phase, the joining and leaving of nodes
Erlay uses Toi = 1 seconds for outbound.                                      during the transaction relay phase (churn), and does not consider
Reconciliation di usion delay. Even though in Erlay timing at-                sophisticated malicious nodes.
tacks by observing low-fanout ooding are not feasible, an a acker
would be able to perform them through reconciliations. To make                      e propagation latency measured for BTCFlood by our sim-
[...]

                                                                                          2

Figure 13: Distribution of the set di erence estimates during                             0 8 16 24 32
reconciliation for di erent transaction rates.                                                            Connectivity

                                                                             Figure 15: Average latency for a single transaction to reach
                                                                             100% nodes in the network with variable connectivity.

8.2 Relay latency                                                            Latency (s)  5.0     Erlay
                                                                                                  BTCFlood
Fig. 14 plots the average latency for a single transaction to reach
all nodes for Erlay and BTCFlood as we vary the total number of                           2.5
nodes. In this set of experiments we kept constant the ratio between
private and public types of nodes at 9 : 1 (this is the ratio in today's                  0.0 10 20 30 40 50 60 70 80 90 100
Bitcoin network). Erlay has a constant latency overhead on top of                                        Nodes reached (%)
BTCFlood that is due to its use of batching. However, this overhead
is just 2.6 seconds and changes at approximately the same rate with          Figure 16: Average latency for a single transaction to reach
the number of nodes as BTCFlood's latency. Erlay's per-transaction           a certain fraction of nodes in the network
latency can be reduced at the cost of higher bandwidth usage. is
is a tunable parameter, subject to design constraints.                       propagation pa ern as BTCFlood with a fairly constant overhead
                                                                             of 2.6 seconds.
   We chose to pay this latency overhead, because this is accept-
able cost to maximize bandwidth e ciency, as we demonstrate in                  Latency under faulty condition We also evaluated Erlay's
Section 10.                                                                  latency in a simple adversarial se ing. For this we simulated a
                                                                             network in which 10% of the public nodes are black holes and
   One of Erlay's goals is to enable higher connectivity. We there-          measured the time for a transaction to reach all nodes. While it is
fore analyzed the latency of Erlay and BTCFlood for di erent con-
nectivities of the network. Figure 15 demonstrates that, as the con-
nectivity increases, latency signi cantly decreases for BTCFlood (at
high bandwidth cost), and only slightly decreases for Erlay without
[...]
 gure also shows that con gurations with other choices of values
                                                                                  As in our simulations, Erlay has a higher latency but lower
5We restricted the network size to constraint the experiment running time      bandwidth cost, con rming our original design intent (Fig. 6).

                                                                           11

10 DISCUSSION                                                                 estimator. Withstanding more sophisticated a acks (e.g., nger-
                                                                              printing propagation traces) is an open question for future research.
Reconciliation-only relay. We believe that a reconciliation-only
transaction relay protocol would be inherently susceptible to tim-               Mining-related attacks. ere is no direct relationship be-
ing a acks that could reveal the source of the transaction. Unlike            tween Erlay and a acks like sel sh mining [21]. By making timing
                                                                              a acks more expensive, Erlay makes it harder to infer the network
 ooding, reconciliation is inherently bi-directional: an inbound              topology. Inferring the topology would allow clustering the net-
connection for one peer is an outbound connection for another                 work by a acking bo lenecks. Clustering the network would then
peer. Delays cannot be applied per-direction but rather per-link.             split mining e orts and introduce many orphan blocks until the net-
                                                                              work clusters recompose. us, Erlay indirectly makes the network
   erefore, BTCFlood's di usion delay cannot be used in reconcilia-           stronger.
tion.
                                                                                 Relevance to other blockchains. Erlay is relevant to most
   Erlay increases latency from 3.15s to 5.75s Erlay increases                other deployed blockchains (e.g., Ethereum, Zcash) because they
the time to relay an uncon rmed transaction across all nodes, which           use ooding for transaction relay. Even though there might be a
is a small fraction of the end-to-end transaction processing (10              di erence in TXID size or number of connected peers, the di erence
minutes).                                                                     that ma ers is transaction rate. As Figures 17 and 18 illustrate, Erlay
                                                                              is theoretically suitable for systems with higher transaction rate.
   We tuned Erlay to maximize bandwidth savings assuming that an
increase in latency from 3.15s to 5.75s is acceptable. It is possible to         On the other hand, since PinSketch has quadratic complexity, us-
tune Erlay to provide the same latency as BTCFlood by reconciling             ing it without modi cations would lead to the high computational
more o en, but this would save 70% of transaction relay bandwidth             cost of reconciliation, and higher hardware requirements. To re-
instead of 84%. If we tuned Erlay to provide the same latency as              duce the computational cost of reconciliation, we suggest applying
BTCFlood, we could increase network connectivity and improve                  bisection from the rst reconciliation step.
the network security without additional bandwidth overhead.
                                                                                 For example, consider a system with a network similar to Bitcoin,
   In practice, there are 2 primary implications of transaction relay         but with a throughput of 700 transactions/s. If Erlay is applied in
latency increase.                                                             the same way as we suggest for Bitcoin, an average reconciliation
                                                                              set di erence would consist of 1,000 elements. According to the
   Block production rate is de ned by block relay latency, which              benchmarks, straightforward reconciliation through Minisketch
is only indirectly de ned by transaction relay latency: if fewer              would take 1,000 ms. At the same time, with bisection recursively
transactions are relayed, it will take longer for blocks to propagate         applied 3 times, 8 chunks consisting of 125 elements would have to
(since missing transactions have to be relayed and validated). Block          be reconciled, and this would take only 20 ms. is result makes
production rate is de ned in this way because to maximize the                 Erlay usable for systems with much higher transaction rate.
security of the network all miners have to work on the latest block
and can avoid generating "orphan" blocks. Because Erlay's latency                We do not propose this measure for Bitcoin, because consid-
among public nodes is be er than BTCFlood (Erlay's di usion                   ering the transaction rate in Bitcoin, the computational cost of
interval is lower), miners' orphan rate will probably be lower with           reconciliation is already low enough.
Erlay. And, because most miners today use an overlay network
(e.g., FIBRE), transaction relay latency increase (3.15s to 5.75s with        11 RELATED WORK
[...]
proposed a solution to achieve an optimal combination of these            [6] Marcin Andrychowicz, Stefan Dziembowski, Daniel Malinowski, and Lukasz
properties [30]. However, the solution was not designed for adver-
sarial se ings.                                                           Mazurek. 2015. On the Malleability of Bitcoin Transactions. In Financial Cryptog-

   Prior work also proposed feedback-based approaches to ood-             raphy and Data Security, Michael Brenner, Nicolas Christin, Benjamin Johnson,
ing [3, 49]. However, we believe that to work e ciently (have a
horizon larger than 1), this work would have unacceptable informa-        and Kurt Rohlo (Eds.). Springer Berlin Heidelberg, Berlin, Heidelberg, 1-18.
tion leakage.
                                                                          [7] Alex Biryukov, Dmitry Khovratovich, and Ivan Pustogarov. 2014. Deanonymisa-
12 CONCLUSIONS
                                                                          tion of Clients in Bitcoin P2P Network. In ACM SIGSAC Conference on Computer
Bitcoin is one of the most widely used P2P applications. Today,
Bitcoin relies on ooding to relay transactions in a network of            and Communications Security (CCS).
[...]
```
