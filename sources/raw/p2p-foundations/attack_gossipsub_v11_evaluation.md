
# GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks, Vyzovitis et al., arXiv 2007.02754 (2020-07-06)

Source: https://arxiv.org/abs/2007.02754
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(1, 60), (195, 250), (440, 530), (578, 740), (795, 835)].

```text
                                       GossipSub: Attack-Resilient Message Propagation in
                                                   the Filecoin and ETH2.0 Networks

                                       Dimitris Vyzovitis   Yusef Napora                                                Dirk McCormick

                                             Protocol Labs    Protocol Labs                                                  Protocol Labs
                                          vyzo@protocol.ai  yusef@protocol.ai                                              dirk@protocol.ai

                                        David Dias                                                                      Yiannis Psaras

                                         Protocol Labs                                                                      Protocol Labs
                                       david@protocol.ai                                                                yiannis@protocol.ai

arXiv:2007.02754v1 [cs.NI] 6 Jul 2020  ABSTRACT                                                                         ACM Reference Format:
                                                                                                                        Dimitris Vyzovitis, Yusef Napora, Dirk McCormick, David Dias,
                                       Permissionless blockchain environments necessitate the use                       and Yiannis Psaras. 2020. GossipSub: Attack-Resilient Message Prop-
                                       of a fast and attack-resilient message propagation protocol                      agation in the Filecoin and ETH2.0 Networks. In Proceedings of Pro-
                                       for Block and Transaction messages to keep nodes synchro-                        tocol Labs TechRep (PL-TechRep-2020-002). Protocol Labs, 17 pages.
                                       nised and avoid forks. We present GossipSub, a gossip-based                      https://doi.org/10.1145/nnnnnnn.nnnnnnn
                                       pubsub protocol, which, in contrast to past pubsub protocols,
                                       incorporates resilience against a wide spectrum of attacks.                      1 INTRODUCTION
                                       Firstly, GossipSub's mesh construction implements an eager
                                       push model keeps the fan-out of the pubsub delivery low and                      Blockchain environments require a message layer protocol
                                       balances excessive bandwidth consumption and fast mes-                           to propagate transaction and block messages. Transaction
                                       sage propagation throughout the mesh. Secondly, through                          messages are those that transfer value, normally in the form
                                       gossip dissemination, GossipSub realises a lazy-pull model to                    of tokens or crypto-assets between different nodes in the
                                       reach nodes far-away or outside the mesh. Thirdly, through                       network. Block messages are produced by a subset of nodes,
                                       constant observation, nodes maintain a score profile for the                     the "miner" nodes, to group sets of transactions together,
                                       peers they are connected to, allowing them to choose the                         update the state of the blockchain and keep all nodes in sync.
                                       most well-behaved nodes to include in the mesh. Finally,                         Being up-to-date, or synchronised, with regard to both trans-
                                       and most importantly, a number of tailor-made mitigation                         action and block messages is a very important requirement
                                       strategies designed specifically for these three components                      in blockchain networks and it is the task of the message
                                       make GossipSub resilient against the most challenging Sybil-                     propagation protocol to achieve. In the opposite case, nodes
                                       based attacks. We test GossipSub in a testbed environment                        have differing views of the state of the network, are working
                                       involving more than 5000 VM nodes deployed on AWS and                            on different data-sets and cause the blockchain to fork.
                                       show that it stays immune to all considered attacks. Gos-
                                       sipSub is currently being integrated as the main messaging                          Furthermore, open blockchain networks, such as Bitcoin
                                       layer protocol in the Filecoin and the Ethereum 2.0 (ETH2.0)                     [10], Ethereum [17] and Filecoin [2] are "permissionless" with
                                       blockchains.                                                                     no central control by any entity or organisation to oversee
                                                                                                                        and manage access control (i.e., the identity of nodes joining
                                       Permission to make digital or hard copies of all or part of this work for        the network). The network is an open, unstructured peer-
                                       personal or classroom use is granted without fee provided that copies are not    to-peer (P2P) network and can be joined by any node that
                                       made or distributed for profit or commercial advantage and that copies bear      claims to run the protocol. Malicious nodes can, therefore,
                                       this notice and the full citation on the first page. Copyrights for components   join and try to distort the view of nodes with regards to
                                       of this work owned by others than ACM must be honored. Abstracting with          latest transactions and blocks with the aim of disrupting
                                       credit is permitted. To copy otherwise, or republish, to post on servers or to   the network or stealing monetary value. Malicious activity
                                       redistribute to lists, requires prior specific permission and/or a fee. Request  is most commonly realised through Sybil nodes [11] that
                                       permissions from permissions@acm.org.                                            can carry out a range of attacks, the most prominent of
                                       PL-TechRep-2020-002, July 2020,                                                  which is the eclipse attack [16, 31] i.e., silencing of nodes
                                       � 2020 Association for Computing Machinery.                                      in order to cause packet loss and in turn, blockchain forks.
                                       ACM ISBN 978-x-xxxx-xxxx-x/YY/MM. . . $15.00                                     Given that those networks carry large amounts of monetary
                                       https://doi.org/10.1145/nnnnnnn.nnnnnnn                                          value, potentially in the order of hundreds of millions of
                                                                                                                        dollars, they are very attractive to attackers. Therefore, the
                                                                                                                        messaging layer protocol of a blockchain network has to be

PL-TechRep-2020-002, July 2020,  Dimitris Vyzovitis, Yusef Napora, Dirk McCormick, David Dias, and Yiannis Psaras

resilient against malicious nodes that attack the network by          peers according to their behaviour in the network. Every
dropping or delaying messages.                                        peer keeps a score for every other peer it is connected
                                                                      to and does not share this score with others. Instead, it
[...]
more connections is a staggering 350GBs/month. As the net-         3 ATTACK TYPES IN PERMISSIONLESS
work grows or as more connections are allowed per node,                BLOCKCHAINS
this figure is expected to increase dramatically, making the
Bitcoin network prohibitively expensive to operate.                Given the open, permissionless environment of blockchain
                                                                   networks, a message propagation protocol needs to be re-
   Several studies have investigated both the topology and         sistant against the following list of primitive attacks, all of
the message propagation characteristics of the Bitcoin blockchain  which target delayed message propagation and eventually
[3, 4, 9, 19, 25]. In a recent proposal to tackle the redundancy   forking the blockchain.
of the Bitcoin propagation protocol, the authors in [24] find
that almost 90% of the bandwidth used to propagate transac-           Sybil Attack: This is the most common form of attack in
tion messages carry redundant information. Erlay uses flood-       P2P networks, since creating large numbers of identities is
ing for message propagation between public nodes and two           generally cheap resource-wise, unless cryptographic puzzles
rounds of "set reconciliation" with a smart cross-checking         are included as part of joining the system. In the case of
technique, called "minisketch", between the rest of the nodes      GossipSub, Sybils will attempt to get into the mesh, through
in order to synchronise messages across the network.               a process called grafting, as we will see in the next Section.
                                                                   This is a first step for carrying out all of the following attacks.
   The security of the Bitcoin broadcast protocol has also
been subject to extensive studies [7, 32]. In [16], the authors       Eclipse Attack: This attack can be carried out against
investigate the bootstrap mechanism of the protocol. The           a single victim or the whole network. The objective is to
authors in [25] investigate timing attacks on the Bitcoin          silence the victim by refusing to propagate messages from
network in order to infer its topology.                            it or to distort its view by delaying message propagation
                                                                   towards it.
   Although the Bitcoin network has not been successfully
compromised, the body of work outlined above highlights               Censorship Attack: Sybils seek to establish themselves
the importance of security at the network and messaging            in the mesh and propagate all messages except those pub-
layer of open, permissionless blockchains.                         lished by the target peer. In contrast to the Eclipse Attack,
                                                                   in the Censorship Attack Sybils appear to behave properly
2.4 Prior Art in PubSub                                            from all vantage points, but hairpin-drop the victim's mes-
                                                                   sages. The objective of the attacker is to censor the target and
PubSub systems have been deployed extensively in commer-           prevent its messages from reaching the rest of the network.
cial settings in the past and as such have been designed with      This attack is difficult to detect by monitoring and scoring
several requirements in mind [12], [13], [22]. Such require-       peers, as the Sybils build up score by virtue of propagating
ments include reliable delivery in presence of node churn,         all other messages.
load-balancing amongst message relay nodes, scalability as
networks grow and resource efficiency to avoid excessive              Cold Boot Attack: In this attack, honest and Sybil nodes
duplicate message delivery.                                        join concurrently when the network bootstraps; honest peers
                                                                   attempt to build their mesh, while connecting to both Sybil

GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks     PL-TechRep-2020-002, July 2020,

and honest peers. Since there is no score built up from a          In terms of peer exchange between normal peers, when-
warm, honest-only network to protect the mesh, the Sybils       ever a node is excluded from the mesh, e.g., due to over-
manage to largely take over.                                    subscription (see PRUNE message in Section 4.2), the prun-
                                                                ing peer provides it with a list of alternative nodes, which it
   The attack can take place in two cases: i) when the network  can use to reconnect, re-build or extend its mesh.
bootstraps with Sybils joining at t0, and ii) when new nodes
are joining the network while the network is under attack.      4.1.2 Explicit Peering Agreements. With explicit peering, the
Although the first one is quite unlikely to happen, the second  application can specify a list of peers which nodes should
is likely to occur as the network grows.                        connect to when joining. For every explicit peer, the router
                                                                must establish and maintain a bidirectional (reciprocal) con-
   Flash & Covert Flash Attack: In the Flash attack, Sybils     nection. Explicit peering connections exist outside the mesh,
connect and attack the network at once. In the Covert Flash     which in practice means that every new valid incoming mes-
Attack, Sybils connect to the network but behave properly       sage is forwarded to all of a peer's explicit peers.
for some time in order to build up score. Then, they execute a
coordinated attack whereby they stop propagating messages       4.2 Building the Mesh
altogether in an attempt to completely disrupt the network.
[...]
(or decreasing) and ensure that a large positive or negative        ial environment in order for a node that is under attack to
score is not sticky for the lifetime of the peer. The decay inter-  avoid being silenced. From the Sybils' point of view, it is eas-
val is configurable by the application, with shorter intervals      ier to join the network and attempt to occupy all incoming
resulting in faster decay.                                          connections to the target node by simply opening multiple
                                                                    connections to it. Instead, it is more difficult to attract out-
   The decay factor and interval together determine the ab-         bound connections, which are initiated by the honest node
solute rate of decay for each parameter. For example, a decay       itself. D_out is adjusted during the mesh maintenance so
interval of 1 second and a decay factor of 0.90, will cause a       that it is lower than D_low, but never exceeds D/2.
decrease of 10% every second.
                                                                       Summarising, the mesh maintenance process is run on ev-
6 GOSSIPSUB MITIGATION STRATEGIES                                   ery heartbeat (i.e., every 1 s) to: i) prune peers with negative
                                                                    score from the node's local mesh, ii) choose only peers with
We discuss the mitigation strategies that we have incorpo-          positive scores to graft to, in case of under-subscription, and
rated into GossipSub in decreasing level of effectiveness and       iii) always maintain at least D_out outgoing connections.
complexity, all of which are tailor-made to suit the main
building blocks and features of the protocol. We map mitiga-        Mitigates: Sybil, flash and eclipse attacks, according to which
tion strategies to attacks in Table 1.                              an attacker is spinning up a large number of Sybils to take
                                                                    over the mesh.

6.1 Controlled Mesh Maintenance                                     6.2 Opportunistic Grafting

The GRAFT mechanism of GossipSub creates an attack vec-             In cases of significant rates of churn of honest nodes, or a
tor, as malicious nodes can create multiple Sybil identities        successful take over of a peer's mesh, an honest peer can
and send GRAFT messages to honest peers. As more Sybil              get stuck with a mesh of poorly performing peers. When
nodes attempt GRAFT requests, honest peers go over the              this happens, the router will normally react through mesh
D_high threshold (discussed in Section 4.2). If peers PRUNE         failure penalties (P3a, P4, P6) in Section 5), but this reaction
their connections randomly in order to keep between D_low           time can be slow: the peers selected to replace the negative
and D_high (Fig. 2), they will (statistically) prune honest         scoring peers are chosen at random among the non-negative
peers in favour of malicious ones, especially as the sybil:honest   scoring peers, which may result in multiple rounds of selec-
node ratio increases. The situation results in malicious nodes      tions from a Sybil-poisoned pool before the mesh becomes
controlling most or all of the connections in honest nodes'         healthy again. Furthermore, the population of Sybils may
local meshes.                                                       be so large that the sticky mesh failure penalties completely

GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks  PL-TechRep-2020-002, July 2020,

decay before any good peers are selected, thus making Sybils        of receiving a message through gossip.3
re-eligible for grafting.
                                                                    Mitigates: Enhances the resistance of the protocol against
   In order to recover from these extreme conditions, we have       eclipse attacks, in case of significant number of Sybils.
introduced an "opportunistic grafting" mechanism, according
to which peers periodically check the median score of other         6.5 Backoff on PRUNE
peers in their mesh against a threshold. This threshold is a
preset positive real[/integer], defined based on experimental       According to GossipSub's mesh construction rules, when a
evaluation of a healthy network. If the median score is below       node is oversubscribed, in terms of number of nodes in its
the threshold, the peer opportunistically grafts extra peers        local mesh, it prunes peers to bring its mesh back to normal
with score above the median in the mesh. This improves an           size (below D_high). This functionality is extended to add a
under-performing mesh by introducing good-scoring peers             backoff period before a pruned peer can attempt to re-graft.
that may have been gossiping to honest nodes.                       This action helps preserve the mesh from Sybil nodes that
                                                                    attempt continuous GRAFTs to take over the mesh of the
   Opportunistic grafting is applied periodically with the rec-     node. The recommended duration for the backoff is 1 min.
ommended period being set to 1 min, while the number of
peers that are opportunistically grafted is controlled by the       Mitigates: GRAFT spam attacks and generally keeping ma-
application. For instance, it may be desirable to graft more        licious nodes away from the mesh.
peers if the application has configured a larger mesh than
the default parameters.                                             7 INFRASTRUCTURE SETUP &
                                                                        EVALUATION METHODOLOGY
Mitigates: Successful mesh take-over and therefore, a poisoned-
pool mesh, seen in the Cold-Boot and Covert Flash Attacks.          7.1 The Testground Environment

6.3 Flood Publishing                                                In order to evaluate the performance of GossipSub under
                                                                    realistic conditions, we have built Testground, a platform for
We are introducing "Flood Publishing", according to which           testing, benchmarking, and simulating distributed and peer-
every newly published message is sent to all known peers            to-peer systems at scale. Testground is designed to support
with a positive score that are subscribed to the topic. This        reproducibility of results, it is platform-agnostic, but most
applies regardless of whether the publisher is subscribed to        importantly is able to scale to any number of instances. With
the topic.                                                          Testground tests can run either as executables or docker con-
                                                                    tainers locally, or in Kubernetes-based cloud environments.
   As is the case with flooding more generally, this behaviour      In Testground VMs are instantiated and connected according
reduces message propagation latency at the cost of increased        to configuration files written separately. We provide a de-
bandwidth requirement. However, the fact that in GossipSub          tailed description of our test environment in Section 10.3 and
we use flooding for the publisher node only and not for the         we make all of our test plans and configuration files publicly
whole network strikes the right balance between avoiding            available for reproducibility.4 The codebase for GossipSub is
overloading the network, achieving good propagation la-             approximately 16000 LOC5, with about half of it for event
tency and achieving good protection against eclipse attacks.        tracing and tests.

Mitigates: Flood publishing is very effective in countering            We have run our evaluation using Testground Kubernetes
all identified attacks where Sybils attempt to eclipse or cen-      clusters on AWS and allocate 1.2 vCPUs and 2 GBs of memory
sor a specific target or the whole network in either warm or        per container node.
cold conditions.
                                                                    7.2 Evaluation Methodology
6.4 Adaptive Gossip Dissemination
                                                                    We tested GossipSub in many more attack scenarios than
In order to counter against varying number of Sybils in the         discussed in Section 3, but can only present a subset of them
network, we have decided to dynamically adjust the gossip           due to space limitations. In particular, we present results for
that the protocol emits based on the peer's known connections.      the following three attacks: i) Network-Wide Eclipse Attack,
The parameter controlling the emission of gossip is called          ii) Cold Boot Attack, and iii) Covert Flash Attack. This set of
"gossip factor" and is set to 0.25 (25%) for the purposes of the
present study. This means that in each round every peer is          3Given ossip f act or = 0.25, the probability of a node not receiving a
emitting gossip to 25% of its known peers that are not part of      message through gossip is 0.75r ounds , or 0.42 for the three gossip rounds,
its local mesh. The specific setting of 0.25 for the gossip factor  which leaves us with a probability of 0.58 of receiving a message through
was chosen so that every node has at least 50% probability          gossip. Note that this figure is independent of the Sybil to honest node ratio.
[...]
the comparison against the vast related literature, here we               terms of the number of duplicate message delivery.
want to focus on the mitigation properties of GossipSub in
adversarial environments. As we show in the next Section,                 8 PERFORMANCE EVALUATION
the attacks investigated have such severe impact on protocol              8.1 Network-wide Eclipse Attack
performance that non-security design choices do not actually
affect performance much.                                                  Given GossipSub's mesh construction properties, the Eclipse
                                                                          attack is executed by having a large number of Sybils con-
   We believe that this set of protocols captures the whole               tinuously attempting to graft onto the mesh. They Sybils are
picture for message propagation in open, permissionless                   targeting all nodes in the network and attempt to occupy
blockchains, according to current practices and the most                  as many connections of each node as possible. Once they
popular blockchain networks in operation today.                           do, they drop all messages to and from the nodes they have
                                                                          managed to connect to.
7.3 Evaluation Setup & Metrics
                                                                             The attack takes place in a warm network, where honest
Unless otherwise mentioned, the following settings apply to               nodes join the network and form meshes at t0 = 0sec, while
our test scenarios. We setup 1000 honest nodes (100 publish-              attackers are introduced at t1 = 60sec into the test. We have
ers and 900 full nodes) and 4000 Sybils targeting every honest            confirmed that this is a long-enough interval for honest
node in the network. We assume that Sybils can establish
100 connections each, while honest nodes only up to 20. This              7We have tested the performance of all protocols with message rates up to
brings the Sybil:honest connection ratio to 20:1.6 We have                1000 msgs/sec and confirm that performance follows similar trends.

6We have experimented with smaller as well as bigger connection ratios
and we confirm that performance trends remain as reported here.

GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks                                                                                                         PL-TechRep-2020-002, July 2020,

nodes to setup their local meshes and build a score profile                1.0                                                                                                         1.0
by varying the warm-up time.
                                                                           0.8       1.235s 2.474s  5.587s                                                                             0.8     920ms1.235s
   Our results show that plain GossipSub is completely dev-                                                                                                                                                1.315s
astated by the attack. The system starts losing messages                   0.6                                                                                                         0.6
immediately with the latency of delivered packets reaching
up to 50secs (not presented here for clarity of Fig. 4) and
 10% message loss. The results indicate a successful attack
in taking over the mesh with successful message propagation
happening almost purely through gossip.
CDF                                                                        0.4                                   GossipSub                                                             0.4                      GossipSub
                                                                           0.2                                   Bitcoin                                                               0.2                      GS w/o OppGraft
                                                                                                                    CDF0.0ETH1.0                                                       0.0                      GS gossipFactor = 0.4
                                                                                                                                                                                  CDF1000 2000 3000 4000 5000200 400 600 800 1000 1200
                                                                                0    Message Propagation Latency (ms)                                                                       0  Message Propagation Latency (ms)

                                                                                                    Figure 5: Cold Boot Attack

1.0        4.180s  11.250s                                                 8.2 Cold Boot Attack
0.8 178ms
                                                                           In this attack, honest and Sybil nodes join the network con-
0.6                                                                        currently. In fact, in order to test the worst case scenario, we
                                                                           let Sybil nodes connect first and form meshes between them.
0.4                                                                        Honest peers join 2 min into the test and attempt to build
                                                                           their mesh in a Sybil-dominated network. As a result most of
0.2                                 GossipSub                              the D connections of honest nodes are opened towards Sybil
0.0                                 Bitcoin                                nodes. Sybils dominate the mesh and carry out an eclipse
                                    ETH1.0                                 attack, where they drop both incoming and outgoing mes-
     0  2000 4000 6000 8000 10000                                          sages.
        Message Propagation Latency (ms)
                                                                              Plain GossipSub fails to respond to the attack. It not only
Figure 4: Network-Wide Eclipse Attack                                      delivers messages with prohibitively long delay (up to 17 s
                                                                           and p99 at 10 s) but also fails to propagate 4% of messages.
   In contrast, GossipSub is totally immune to the attack. The             GossipSub achieves 100% message propagation and is only
attackers only manage to occupy a few slots in the mesh,                   slightly affected by the attack with some messages delayed
which does not make any dent to the delivery rate. The max-                for up to 1.2 s as shown Fig. 5 - well within the 6 s window.
imum message propagation latency is at 178ms (see Fig. 4)                  Bitcoin's broadcast protocol increases message propagation
with the p99 at 141 ms.                                                    latency by 100% compared to GossipSub to 2.4 s, but still
                                                                           achieves somewhat acceptable performance, being able to
   These values are identical to the "Baseline Scenario" re-               meet the 6 s deadline of Filecoin and ETH2.0 networks. Note,
sults that we present in Section 10.2, where there are no                  however, that this comes at a severe bandwidth cost: Bit-
attacker nodes. This behaviour indicates that most attacker                coin's broadcast protocol sends an order of magnitude more
nodes do not even make it to the mesh, given that the attack               duplicate messages, 1.8M, compared to GossipSub's 153k. We
happens on a warm network.                                                 argue that this is an enormous cost, which although makes
                                                                           an attack against the network more expensive in terms of
   In particular, selective score-driven peer selection ensures            bandwidth requirement for malicious nodes, it also increases
that nodes are accepting just a few new/low-scoring nodes                  significantly the cost of operating honest nodes.9 ETH1.0's
in the mesh, keeping a portion of their connections grafted                sqrt(N)-based protocol fails to recover from the attack with
to their old, high-scoring peers. Therefore, an army of Sybils             most of its nodes remaining primarily connected to Sybils.
attacking a warm node will only succeed in occupying a                     The protocol is failing to meet the deadline with the CDF
minority of slots in the mesh. In this particular test, malicious          of global propagation latency at almost 6 s again shown in
nodes occupy between 2 and 4 connections on average in                     Fig. 5 (left) and p99 at 4 s.
nodes' local meshes, leaving enough connections to honest
nodes to propagate messages quickly through the network.                      In Fig. 6 we present the state of the mesh throughout
                                                                           the duration of the experiment. Given the experiment setup,
   ETH1.0's sqrt(N)-degree pubsub protocol completely fails                the mesh is initially poisoned as Sybils join the network
to resist the attack and results in total message propagation              before honest nodes and dominate mesh connections. It is
of more than 11s with the p99 at 8s. It turns out that even                remarkable to see that GossipSub manages to recover the
Bitcoin's simple broadcast protocol with 133 total connec-                 mesh within 90 heartbeats, i.e., 1.5 m. Despite the Sybil-
tions per node is also severely affected with a CDF above                  dominance duration, GossipSub manages to neither lose mes-
4s (Fig. 4) and p99 at 3s - roughly three times faster than                sages nor delay message propagation prohibitively.
ETH1.0's sqrt(N), i.e., approximately equal to the fan-out
difference of the two protocols.8                                          9We discuss bandwidth requirements in more detail in Section 10.1.

8Recall that for a network of 1000 nodes, ETH1.0's protocol is forwarding
maintaining  32 connections.

PL-TechRep-2020-002, July 2020,                                                                       Dimitris Vyzovitis, Yusef Napora, Dirk McCormick, David Dias, and Yiannis Psaras

   We present results from a test without opportunistic graft-                                        closer to GossipSub with 230k duplicate messages, against
ing, and also include a test with the gossip factor increased to                                      223k for GossipSub. The performance of GossipSub is re-
0.4 from its default value of 0.25 (Section 6.4). With the default                                    markable managing to recover rapidly from the attack and
settings (i.e., gossipFactor = 0.25 and OppGraft enabled)                                             recover the mesh to a healthy state. The maximum delivery
the p99 is 205 ms, while disabling opportunistic grafting in-                                         latency during recovery tops at about 1 s, similarly to previ-
creases the p99 to 269 ms. The CDF for these cases, as well as                                        ous attacks. The p99 of the global propagation latency for
for the case when we increase the gossipFactor = 0.4 is                                               GossipSub is only 197 ms.
shown in Fig. 5 (right). We see that increased gossip dissemi-
nation reduces the CDF to 920 ms (compared to 1.235 s for                                                       1.0         5.380s
the default option), whereas disabling opportunistic grafting                                                   0.8
increases the CDF to 1.315 s.                                                                                   0.6
                                                                                                                0.4
                                                                                                                0.2     1s          6.240s
                                                                                                                0.0
Mesh Size12
                                                                                                           CDF       0
10

8                                                                                                                                                   GossipSub
                                                                                                                                                    Bitcoin
6                                                                                                                                                   ETH1.0
                                                                                                                        1000 2000 3000 4000 5000 6000
4                                                                                                                       Message Propagation Latency (ms)

2                                Honest Peers

0 Attacker Peers                                                                                                Figure 7: Covert Flash Attack

    10:19:0 10 0 :19:3 10 0 :20:0 10 0 :20:3 10 0 :21:0 10 0 :21:3 10 0 :22:0 10 0 :22:3 10 0 :23:00  8.4 Results Summary

                         Time                                                                         Having investigated the widest possible range of attacks
                                                                                                      for message propagation protocols in blockchain environ-
Figure 6: Mesh Status - Cold Boot Attack                                                              ments, we have not identified a case where the GossipSub
                                                                                                      protocol breaks. Some complex attacks do have an effect
   Clearly, the cold boot attack is a challenging one and re-                                         on performance, but do not manage to be successful. While
quires the whole array of mitigation measures to keep the                                             some parameters of the score function have a clear effect
mesh in a healthy state and meet the propagation latency re-                                          on achieving resiliency (e.g., P3a and P3b ) some others work
quirements of the Filecoin and ETH2.0 blockchain networks.                                            silently on the background to augment the individual peer
                                                                                                      view of the mesh. Flood publishing, opportunistic grafting
8.3 Covert Flash Attack                                                                               and increased gossip propagation enhance the performance
                                                                                                      of the protocol significantly under the most adversarial en-
This attack intends to cover cases where Sybils connect to the                                        vironments. It is this combination of strategies that keep the
network and behave properly for some period of time (2 min                                            protocol resilient against all identified cases.
in our experiment) in order to build up score. Then, they
execute a coordinated network-wide eclipse attack whereby                                                In some attacks, a few of the mitigation strategies are
they stop propagating messages in an attempt to completely                                            enough to keep the protocol in normal operation. In some of
disrupt the network. The attack builds on the previous cold                                           the more complex attacks, the whole arsenal of mitigation
boot attack in that Sybils and honest peers connect to the net-                                       strategies has to be utilised in order to keep the effect of
work concurrently. Initial the mesh is dominated by Sybils,                                           the attacks to acceptable levels. We have tested, but are not
who maintain their status by behaving properly until launch-                                          presenting results that test the resistance of the protocol
ing the attack.                                                                                       against collocated Sybils (through the IP Collocation Factor)
                                                                                                      and SPAM attacks. These are less sophisticated attacks that
   Again, the whole array of defenses build into GossipSub                                            GossipSub can handle comfortably.
need to come into play in order to recover from this ex-
tremely challenging attack.                                                                           9 CONCLUDING REMARKS

   Plain GossipSub fails to respond to the attack, which re-                                          We presented GossipSub, a gossip-based, pubsub messaging
sults in message loss and delivery delays of more than 15 s                                           protocol for message propagation in permissionless blockchain
once the attack is launched. Both Bitcoin's flooding protocol                                         environments. To the best of our knowledge, GossipSub is
and ETH1.0's sqrt(N)-based pubsub protocol fail to meet                                               the first of its kind attack-resistant pubsub protocol that
the 6 s deadline, despite the significant redundancy induced,                                         integrates security measures natively at the protocol layer.
especially in the case of Bitcoin. Bitcoin's protocol results
in 3.2M duplicate messages. ETH1.0's sqrt(N) protocol is

GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks  PL-TechRep-2020-002, July 2020,

Responsiveness to dynamic network conditions caused by
malicious activity has been the driving philosophy behind
[...]
ber of Connections for the Blocks and Transactions
Topics, assuming a rate of 10 new messages per minute          We carry out a sensitivity analysis for the degree of Gossip-
(i.e., 5 per round) for Blocks and 2 messages per second       Sub's D value. As discussed earlier, there is a clear tradeoff
for the Transactions Topic.                                    between the degree of the mesh and the performance of the
                                                               protocol in terms of bandwidth requirements and message
   The green rows in the tables denote bandwidth require-      propagation latency (see Figure 3). In Table 3 we present a
ment for GossipSub honest nodes and the red row is the         subset of the range of D values that we experimented with.
bandwidth requirement for Sybil nodes. We make the follow-
ing observations:                                              10https://www.digitalocean.com/pricing/

GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks             PL-TechRep-2020-002, July 2020,

             GossipSub D-Value Settings                                                        Data Vol. (GB/month)
                                                                                     Tx/sec GossipSub ETH1.0 Bitcoin
                 Lo_D def_D Hi_D            VHi_D
                                              32
D: Degree of Mesh 4  8   16                   24                                     2   124.4  331.7 1378
                                              24
D_low (D -25%)   3   6   12                   48                                     4   248.8  663.5 2757

D_score (D -25%) 3   6   12                                                          8   497.6  1327 5515

D_high (D +50%)  6   12  24                                                          16  995.3  2654 11031

         Table 3: Range of D Values Tested                                           32  1990   5308 22063

                                                                                     64  3981   10616 44126

Lower degree for the mesh (Lo_D=4) results in lower number       Table 5: GB/month for an increasing number of Trans-
of duplicate messages (100k) (approximately half of those        actions for GossipSub (D = 12 connections), Ethereum
for the default D values, 227k), but also higher message         (32 connections for a network of 1k nodes), Bitcoin
propagation latency - 245ms for "Low D", compared to 185ms       (133 connections in total, 125 inbound, 8 outbound)
for the "Default D" value (Table 4). Increasing the degree
of the mesh to Hi_D=16 decreases message propagation la-         10.3 Testground Description
tency (by 25ms) but results in more than 100% increase in
the number of duplicate messages - 480k in case of "High         The Testground runtime builds on a traditional daemon/client
D", compared to 227k for the "Default D". Increasing the D       architecture, communicating over HTTP. This architecture
value further to 32 makes virtually no difference in terms of    is flexible enough to run the daemon within a shared cluster,
                                                                 with many users, developers, and integrations (e.g., GitHub
message propagation latency, but increases the number of         Actions) hitting the same daemon to schedule build and run
                                                                 jobs.
[...]
```
