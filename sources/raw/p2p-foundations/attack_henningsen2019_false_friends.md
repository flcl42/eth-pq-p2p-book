
# Eclipsing Ethereum Peers with False Friends, Henningsen, Teunis, Florian, Scheuermann, arXiv 1908.10141 (2019-08-27)

Source: https://arxiv.org/abs/1908.10141
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(1, 70), (170, 260), (505, 560), (595, 680)].

```text
                                        Eclipsing Ethereum Peers with False Friends

                                        Sebastian Henningsen  Daniel Teunis                                               Martin Florian  Bj�rn Scheuermann

                                                              Weizenbaum-Institute for the Networked Society
                                                                        Humboldt-Universit�t zu Berlin
                                                                                  Berlin, Germany

arXiv:1908.10141v1 [cs.CR] 27 Aug 2019     Abstract--Ethereum is a decentralized Blockchain system that                   v1.8.0, we only need two IP addresses from distinct /24
                                        supports the execution of Turing-complete smart contracts. Al-                    subnets for a successful attack. Additionally, and in contrast
                                        though the security of the Ethereum ecosystem has been studied                    to [6], we do not necessarily require a restart of the victim
                                        in the past, the network layer has been mostly neglected. We                      node since peer churn is high and existing connections will
                                        show that Go Ethereum (Geth), the most widely used Ethereum                       eventually be dropped. Instead of overwriting the complete
                                        implementation, is vulnerable to eclipse attacks, effectively cir-                discovery table with Sybil nodes, we subtly insert adversarial
                                        cumventing recently introduced security enhancements. 1. Our                      nodes with carefully selected node IDs, exploiting the interplay
                                        false friends attack exploits the Kademlia-inspired peer discovery                between peer discovery and connection management.
                                        logic used by Geth and enables a low-resource eclipsing of long-
                                        running, remote victim nodes. An adversary only needs two hosts                      Geth chooses new peers either by directly selecting nodes
                                        in distinct /24 subnets to launch the eclipse, which can then be                  from its discovery table or by starting a Kademlia-style lookup
                                        leveraged to filter the victim's view of the Blockchain. We discuss               to a random target, which yields new node contact information.
                                        fundamental properties of Geth's node discovery logic that enable                 We compromise both mechanisms, in slightly different ways.
                                        the false friends attack, as well as proposed and implemented                     We insert a limited number of Sybil nodes into the victim's
                                        countermeasures.                                                                  discovery table, with an activity pattern that favors these Sybils
                                                                                                                          when new connections are set up. For new contacts resulting
                                                                  I. INTRODUCTION                                         from lookup operations, we pre-compute a large number of
                                                                                                                          node IDs and present tailored choices when queried during a
                                           A dependable and secure network layer is vital for                             lookup, effectively offering "better" (albeit false) peers than
                                        blockchain systems, since they build on the assumption of                         all honest nodes visible to the victim.
                                        equal information at every peer [1], [2]. This assumption is
                                        violated if eclipse attacks are possible. In an eclipse attack, an                   Existing connections have to be terminated before the
                                        adversary monopolizes the connections of a victim, effectively                    available slots can be filled with adversarial nodes. However,
                                        filtering the victim's view of the blockchain. Eclipse attacks                    as we noticed through measurements, peer connections are
                                        enable a variety of follow-up attacks such as double spending                     terminated regularly without additional intervention: 95 % of
                                        and stubborn mining [3].                                                          connections longer than 60 s were shorter than 5.5 d We
                                                                                                                          were, in effect, able to successfully eclipse a live node by
                                           Despite its important role, the network layer has so far                       actively waiting and incrementally injecting adversary nodes
                                        received surprisingly little attention in systems like Bitcoin [2],               into the victim's peer lists3. Our measurements indicate that a
                                        [4] or Ethereum [5], leading to vulnerabilities.                                  targeted false friends attack on a specific Ethereum node can
                                                                                                                          be successfully completed within a few days.
                                           In [6], a low-cost eclipse attack has been proposed that
                                        exploits the Kademlia-inspired [7] peer discovery logic of                           In summary, the contributions of our paper are:
                                        Go Ethereum (Geth), the official reference implementation of
                                        Ethereum2. The attack is mounted after a victim node has                             � The discovery, description and evaluation of the false
                                        been restarted and is based on flooding the node's discovery                            friends attack, an eclipse attack on current Geth versions
                                        table with Sybil [9] nodes. Generating a new node ID, and                               that exploits fundamental properties of Geth's peer dis-
                                        henceforth a new Sybil node, involves only an ECDSA key                                 covery logic
                                        pair generation, which makes the attack lightweight. As an
                                        answer to the discovered attack vector, Geth  v1.8.0 intro-                          � A description and theoretical analysis of Ethereum's net-
                                        duces several countermeasures to increase the difficulty and                            work layer management algorithms, based on an analysis
                                        necessary resources to flood the complete discovery table.                              of the Geth codebase; previously available information is
                                                                                                                                scarce.
                                           However, as we show in this paper, eclipse attacks on Geth
                                        are still possible with very limited effort. We propose the false                    � The discussion of possible and implemented
                                        friends attack that enables the eclipsing of current Ethereum                           countermeasures--both easy fixes to prevent the
                                        nodes. Despite the subnet restrictions implemented in Geth                              presented attack and ideas for tackling the fundamental
                                                                                                                                challenge of securing Ethereum's overlay network.
                                           1We responsibly disclosed the vulnerability to core Ethereum developers,
                                        see Sec. VII for a discussion of implemented countermeasures in Geth v1.9.0          3 Without attacking nodes operated by other network participants, and
                                                                                                                          without risking any harm for the Ethereum network, of course.
                                           2 Other clients might also be vulnerable. We focus on Geth as it is estimated
                                        to be used in roughly 76 % of clients [8].

   The rest of this paper is structured as follows. Section II                 RLPx Transport Layer  Eth, Swarm,
describes the high-level network architecture of Geth and         manages connections                  Whisper
Section III gives a detailed explanation of the Kademlia-
inspired peer discovery. In Section IV we then present the                    DEVp2p Peer Management Start/Recv. Conn.
actual false friends attack, i.e. how we exploit Geth's peer
discovery logic. We present our analytical evaluation and mea-       Node proposals:
surements in Sections V and VI. Section VII discusses possible    ReadRandomNodes,
countermeasures against the presented attack. We conclude
[...]
      It is recommended that the private key can only be             E. FindNode-Requests
      reset manually [...].4
                                                                        Lookups in Ethereum are used to discover new peers.5.
It is easy to generate and use many different identities by          These lookups are performed iteratively by sending so-called
creating ECDSA key pairs.                                            FindNode requests, to which the recipient answers with a
                                                                     neighbors packet containing information about nodes from
C. Buckets and Log-Distance-Metric                                   its discovery table.

   The buckets of Geth's discovery table hold up to k = 16              The most important use of lookups in our scenario is to
nodes each. Exactly as in Kademlia, the nodes in each bucket         populate the so-called lookup-buffer. As already outlined, the
share a common property: the distance, according to some             lookup-buffer is one of two methods by which the DEVp2p
metric, between their node ID and the local node's ID is             subsystem finds new nodes to connect to. When the lookup-
the same. [6], [8] state that Ethereum uses the so-called log-       buffer is empty, Geth populates it by starting a lookup to a
distance metric. We argue that this metric is identical to           random target. That is, it sends a FindNode request to peers
the distance metric used to determine buckets in Kademlia.           that are "close" to the random target. For lookups, Ethereum
The log-distance between two hashes can be defined as                does not use the log-distance metric for sorting the buckets

   4https://github.com/ethereum/devp2p/blob/                            5FindNode requests are also used to populate the discovery table and to
6504d410bc4b8dda2b43941e1cb48c804b90cf22/rlpx.md, accessed 15.04.19  resolve node IDs to IP addresses [6], which is outside the scope of this paper.

              Unsolicited                                            Algorithm 1 Populate Lookup-buffer
                ping/
               Reply to                                                 t  random node ID
                 pong                                                   N0  {16 closest known peers to t}
                                                                        loop
Bump                  Node
to front  yes already in                                                    for oi  N0 do
                                                                                 Fi  {closest peers of oi to t, as returned by oi}
                     bucket?
                                                                            N  N0  i=0 15 Fi
                          no
                                                                            N1  sort(N, t)[0 : 15] // 16 closest to t
                                                                            if N0 = N1 then return N0
                                                                            else

                                                                                 N0  N1

Add to        Bucket                                                 friends attack, with an in-depth analysis of the attack following
bucket                                                               in Section V.
          no  full?
                                                                        To eclipse a victim, its 8 slots for outbound connections as
              yes                                                    well as the 17 slots for inbound ones have to be filled with
                                                                     adversarial nodes. The inbound connections slots can easily be
                             Already in no   Add to                  filled since Geth does not impose any restrictions on inbound
Do nothing yes replace-                     replace-                 connections. Hence, it suffices to start multiple Geth instances
                                            mentList                 on different ports and configure them to repeatedly connect to
                             mentList?                               the victim. Due to the lack of restrictions, one host with one
                                                                     IP address is enough to fill the inbound slots. Note that these
                         Figure 3. How nodes enter buckets.          Geth instances do not need to actively participate in block and
                                                                     transaction distribution.
(cf. Section III-C) but instead uses the plain xor-metric. To
illustrate, let N�1, N�2 be two node IDs and t a (random)               To fill the outbound connection slots, we have to make
target ID. For Ethereum (and likewise Kademlia), N�1 is closer       sure that only adversarial nodes are proposed to the DEVp2p
to t than N�2 iff N�1  t < N�2  t, where  denotes the                peer management via the two mechanisms (cf. Section II).
bitwise xor-operation and the result is taken as the binary          Whereas [6] fills the whole discovery table with Sybil nodes
representation of an unsigned integer. To ease notation, we          to ensure that only these are proposed to the peer management,
define the abbreviation <t as N�1 <t N�2 : (N�1 t < N�2 t).          we leverage properties of the peer selection mechanism to
                                                                     achieve the same result with only one Sybil node per neighbor
   The iterative lookup procedure to populate the lookup-buffer      table bucket. It suffices to have one Sybil node in each bucket
is visualized in Algorithm 1. First, a random target ID t is         of the neighbour table to make sure that only adversarial
chosen. Subsequently, all known peers from the discovery             nodes are returned to the peer management. This effectively
table are sorted according to <t, effectively yielding the 16        circumvents the implemented countermeasures and still needs
peers that are closest to the random target t. In a next step,       very little resources (two IP addresses in distinct /24 subnets).
a FindNode request is sent to each of these 16 peers, asking
them for their respective neighbors that are closest to t. If           In contrast to [1], [6] we do not necessarily require a restart
successful, each queried peer will answer with a neighbors           of the victim node for our attack to be successful, though it
packet containing up to 12 peers (1280 byte). All received           speeds up the attack. In both cases, an adversary has to wait
neighbors are combined, sorted by <t, and again restricted to        until existing connections are terminated for other reasons,
the 16 peers closest to the random target t. This yields the         such as timeouts. Our measurements (discussed in Section VI)
result set of the first round. This process is iterated until the    indicate that connections on the Ethereum network are rather
result set eventually stabilizes. If a result set contains the same  short-lived and a successful attack against a non-restarting
peers as the result set of the previous iteration, the procedure     victim node is therefore possible in a matter of days.
terminates.
                                                                        Our attack is facilitated by the fact that countermeasures 2
                IV. THE FALSE FRIENDS ATTACK                         and 3 from [6] were not implemented in Geth. Countermeasure
                                                                     2, a fixed mapping between the IP address and ECDSA
   After having established the necessary background in the          key would raise the requirements for a false friend attack
previous sections, we now describe the details of our false          to 25 unique IP addresses (one for each connection slot).
                                                                     While moderately increasing the necessary resources for an
                                                                     adversary, the impediment for the network is significant, since
                                                                     multiple Geth instances behind a NAT would be impossible.
                                                                     Countermeasure 3, making the mapping of IDs to buckets in

the neighbour table secret, is a theoretically viable mechanism    the more node IDs we generate, the higher the chances to
to drastically raise the bar for an attacker. However, one would   be smaller than the rest of the returned IDs. In the end, by
lose the benefits of Kademlia in case routing becomes relevant;    choosing the number of pre-computed keys high enough, it is
this might be the reason why the developers chose not to           very likely that all of our 16 closest IDs are closer to the target
implement countermeasure 3.                                        than any ID naturally occurring in the Ethereum network.

A. Taking Over ReadRandomNodes                                             V. ANALYSIS OF THE FALSE FRIENDS ATTACK

[...]
                                                                                                      4 hours
10     4
                                                                                                      2 hours
5
                                                                                                       1 hour

                                                                                                     30 mins.

0                                                                                                    10 mins

    0     50000     100000           150000

       Number of Generated node IDs

Figure 6. Mean duration of node ID generation with different numbers of         Figure 7. Log-scale box plot of attack durations when attacking a recently
parallel threads. The (very small) error bars show the 95% confidence interval  started victim. The plot depicts the median duration as well as the upper and
for 100 runs.                                                                   lower quartile and all outliers outside 1.5 times the interquartile range.

had the latest Geth version from github (v1.8.20) and was                       with a cutoff timeout of 24 h after which the experiment was
connected to the Ethereum main network.                                         restarted. One could argue that also in unsuccessful attempts,
                                                                                the victim would eventually have been eclipsed. The attack
A. Pre-Computing Node IDs                                                       was repeated 50 times, out of which 45 times were successful
                                                                                within the cutoff timeout, whereas 5 attempts did not complete
   The generation of node IDs is essential for placing a node in                in that time. Figure 7 shows the results in a log-scale box plot.
each bucket and to ensure that the lowest ID is returned during                 The box depicts the upper and lower quartile of measured
the lookup-process. Therefore, we measured the calculation                      durations, the median is indicated as a solid line inside the
time for new ECDSA key pairs and the corresponding hashes.                      box. Measurements outside 1.5 times the interquartile range
Our measurements were conducted on a system with an                             are considered as outliers, plotted as dots.
Intel R CoreTM i5-6600K processor with four logical cores.
The results depicted in Figure 6 show that, on average, 35000                      It can be seen that out of the 45 successful attacks 75 %
ECDSA keys and corresponding hashes can be generated                            completed in just over 60 min, indicating that an adversary
per second when using four parallel threads. Generating a                       can eclipse recently restarted nodes within a reasonable time
node ID to enter bucket number 239 (the smallest bucket)                        span. This finding implies that peer churn in the neighbor table
would therefore only take 7.5 s on average. For the real-world                  and in the peer management is high in recently restarted nodes.
implementation of the attack, we pre-computed 5�106 node IDs
to hijack the lookup-buffer. Computing this many IDs takes                      C. Distribution of Connection Durations
roughly 2.5 min using four parallel threads and 11 min with a
single thread. Note that even when attacking different victim                      Since recently restarted nodes exhibit low-duration connec-
nodes this computation has to be performed only once, since                     tions and high churn, the question arises if the same behavior
the target of a lookup is random and does not depend on any                     is true for long-running nodes, i.e., how connection durations
victim-specific information.                                                    are distributed. To this end, we ran a unaltered Geth node
                                                                                for 18.76 d (450 hours) and logged the duration of every
B. Attack Implementation                                                        connection. The results are depicted in Figure 8, showing the
                                                                                cumulative distribution of durations in the trace. To improve
   First, to compare the performance of the attack to [6], we                   the readability of the Figure, we excluded connections with
repeatedly attacked a recently restarted victim. Recall that we                 a duration shorter than 60 s, which were 90.26 % of all
do not necessarily require that the victim is restarted, since                  connections, yielding a total of 361 connections8.
our attack relies on high peer churn. The reliance on churn
implies a delay, as previously established connections must be                     8 We suspect the heterogeneity of the discovery table as the major cause for
terminated before their slots can be occupied by an adversary.                  the abundance of connections shorter than 60 s [8]. Ethereum is embedded
However, the waiting time is small for recently restarted nodes.                in a family of protocols (Section II), all of which use the same ports and
                                                                                message structures. Kim et al. [8] report that only 10 % of node IDs in
   The attack was started immediately after the victim node                     the discovery table correspond to peers speaking the Ethereum protocol, out
became online. No connection slot was yet occupied, but                         of which only 50 % operate on the Ethereum main network. Hence, in the
the neighbor table always contained benign nodes, due to                        majority of situations DEVp2p tries to establish connections to peers which
countermeasures introduced in [6]. We measured the time                         are not useful and immediately discards them again.
[...]
easy to enter even fully filled ones.                                          networks [9] suggest that in a completely trustless setting it is
                                                                               only viable to make the creation of a multitude of adversarial
   Given that most connections on the Ethereum network are                     nodes expensive, not impossible. The implications of this are
rather short-lived, we conducted a proof-of-concept attack                     twofold. First, in the typical blockchain scenario one honest
without restarting the victim. We let the victim node run                      node is sufficient to prevent an eclipse attack. Therefore, the
without any attack activity for 72 hours to populate the                       probability of filling the whole peer list with adversarial nodes
discovery table, mimicking a more realistic network state. In                  must be minimized by means that are robust to a potentially
our experiment the false friends attack was successful after                   substantial population of Sybil nodes. We suggest that a
4.765 d (114.4 hours). 9                                                       promising approach for achieving this is a combination of
                                                                               maintaining a large peer set and using a node selection process
                     VII. COUNTERMEASURES                                      which as closely as possible resembles a uniform draw from
                                                                               the set of all network nodes. For example, Geth's complex
   Several modifications to Geth are conceivable, some quickly                 Kademlia-inspired bucket structure and discovery logic can be
realizable and some more fundamental, to counteract the false                  replaced with a single data structure holding a large number of
friends eclipse. In the following we propose several coun-                     nodes (peer candidates) from which peers are drawn uniformly
termeasures and subsequently describe the ones that where                      at random. Second, nodes that are profitable targets for Eclipse
implemented in Geth.                                                           attacks (high-profile merchants, miners) should not rely on
                                                                               a purely trustless node selection logic. Instead, these nodes
A. Proposed Countermeasures                                                    should statically include known and trusted nodes into their
                                                                               peer list, as seems to be practice in the Bitcoin network [1]. In
   First, we focus on quickly realizable modifications that                    other words, potentially attractive targets might want to invest
would immediately increase the cost of a successful false                      manual effort to choose their friends wisely.

   9In two subsequent experiments, the victim was left with only one benign
connection after 4.875 d and 9.5 d, respectively (i.e., the node was only one
connection away from being fully eclipsed).

B. Implemented Countermeasures                                                Since Geth v1.9.0, inbound connection attempts from the
                                                                           same IP now have to wait 30 s. While this is a first step in
   In response to our responsible disclosure and subsequent                raising the bar for an attacker, we argue that this is not enough.
discussions10 the Ethereum developers implemented several                  Additional subnet restrictions on inbound connections (e.g.,
                                                                           only 2 IPs from the same /24 subnet) are an effective and
low-invasive countermeasures that have been incorporated into              low-invasive way of making an eclipse more difficult.

the 1.9.0-release of Geth. These changes mitigate the immedi-                 4) Unchanged: The lookup-buffer: A major component of
                                                                           our false friends attack is the exploitation of the lookup
ate threat of false friends eclipse attacks and raise the bar for          buffer (cf. section IV-B). With one adversarial node in each
                                                                           bucket (which is still possible) and a sufficiently large number
an attacker by requiring an increased number of Sybil nodes                of pre-computed node IDs, an adversary can still ensure
                                                                           that the lookup-buffer is filled with adversarial nodes. Since
to carry out an attack. Admittedly, we still strongly suggest              ReadRandomNodes cannot be exploited without a signifi-
                                                                           cant resource-investment, a compromised lookup-buffer does
to fade out the structured Kademlia-based discovery for a less             not pose an immediate threat. However, we strongly suggest
                                                                           to enforce subnet restrictions or ignoring the lookup-buffer
structured approach, e.g., the addrman used in Bitcoin.                    completely for peer-selection 11.

    1) Raising the Number of Connections to 50: Pre Geth                                          VIII. RELATED WORK

v1.9.0, each node established a total of 25 connections by                    The literature on security considerations in peer-to-peer
                                                                           networks in general and Kademlia-based networks in particular
default, 8 of which are outbound and 17 are inbound. The                   is vast; in the following we focus on research most closely
                                                                           related to our attack instead of providing a broad overview.
number of outbound connections in Geth is defined as
                                                                           A. Attacks and Countermeasures in Overlay Networks
                      max peers 25
    # of outbound =                   =            = 8.                       Singh et al. [15], Castro et al. [16], and Sit et al. [17] survey
                                  3           3                            eclipse attacks and countermeasures on peer-to-peer overlay
                                                                           networks. Similar to our reasoning, [15], [16] conjecture that
    The total number of connections a Geth node establishes has            Sybil attacks cannot be solved in a purely peer-to-peer fashion.
                                                                           As a remedy, they propose a central trusted certificate authority
been double from 25 to 50, effectively doubling the number                 to bind node IDs to identities which subsequently enables
                                                                           the implementation of countermeasures not possible in purely
of outbound connections as well. Therefore, an adversary                   trustless systems. A decentralized mitigation is proposed and
                                                                           thoroughly analyzed in [18], which is based on purposely
would require more resources to successfully eclipse a victim.             letting lookups diverge, so that an adversary cannot easily
                                                                           eclipse a target by poisoning its logical proximity.
Furthermore, since the false friends eclipse is only successful
                                                                           B. Attacks on Kademlia-based networks
when existing connections to honest nodes are dropped, the
                                                                              The security Kademlia [7] and its inspired implementations
increased limit raises the chances of maintaining a long-lived             have been studied extensively [10], [19]-[21]. Steiner et al.
                                                                           [19] explore the space of possible attacks and implications
connection to an honest node, thwarting the eclipse as long as             whereas subsequent works focus on optimizations of these
                                                                           attacks [10], [21] and circumventing implemented countermea-
these connections are sustained.                                           sures [20]. Most approaches require the ability to arbitrarily
                                                                           choose node IDs. Similar to our false friend attack where
    2) ReadRandomNodes Considers All Nodes: The func-                      we insert carefully selected node IDs into the victim's dis-
                                                                           covery table, [21] present a low-resource approach to poison
tion ReadRandomNodes now selects nodes uniformly at                        routing entries in the KAD network. Given multiple attacking
                                                                           nodes, the ID space is partitioned and routing entries hijacked
random from the set of all nodes in the table, instead of just             by spoofing messages. In Ethereum, message spoofing and
                                                                           arbitrary node ID choice are impossible, making our attack
the bucket heads. An adversary would have to overtake the                  conceptually different, though closely related to previous at-
                                                                           tacks on the KAD network. Most notably, [10] also conjecture
whole table to deterministically ensure that only adversarial              that a purely trustless countermeasure cannot exist, due to the
                                                                           fundamental problem of Sybil identities [9].
[...]
```
