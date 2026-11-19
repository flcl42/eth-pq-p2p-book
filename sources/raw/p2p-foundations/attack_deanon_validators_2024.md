
# Deanonymizing Ethereum Validators: The P2P Network Has a Privacy Issue, Heimbach, Vonlanthen, Villacis, Kiffer, Wattenhofer, arXiv 2409.04366v2 (2025-02-01)

Source: https://arxiv.org/abs/2409.04366
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(1, 60), (76, 160), (224, 300), (300, 400), (685, 760), (826, 930)].

```text
                                       Deanonymizing Ethereum Validators: The P2P Network Has a Privacy Issue

                                       Lioba Heimbach     Yann Vonlanthen                                         Juan Villacis
                                          ETH Zurich         ETH Zurich                                       University of Bern
                                                                                                            juan.villacis@unibe.ch
                                        hlioba@ethz.ch  yvonlanthen@ethz.ch

arXiv:2409.04366v2 [cs.CR] 1 Feb 2025        Lucianna Kiffer                                                 Roger Wattenhofer
                                            IMDEA Networks                                                       ETH Zurich
                                       lucianna.kiffer@imdea.org
                                                                                                            wattenhofer@ethz.ch

                                                               Abstract                                     solely on observing attestation (i.e., consensus layer vote)
                                                                                                            messages received from peers (i.e., nodes with established
                                       Many blockchain networks aim to preserve the anonymity of            TCP connections). By analyzing messages from a peer p, we
                                       validators in the peer-to-peer (P2P) network, ensuring that          can infer whether a validator v is hosted on this peer.
                                       no adversary can link a validator's identifier to the IP address
                                       of a peer due to associated privacy and security concerns.              Concretely, the main vulnerability stems from the current
                                       This work demonstrates that the Ethereum P2P network does            broadcast implementation, in which nodes are only responsi-
                                       not offer this anonymity. We present a methodology that en-          ble for propagating a pre-determined subset of all attestations.
                                       ables any node in the network to identify validators hosted          Thus, when a peer p sends an attestation created by validator
                                       on connected peers and empirically verify the feasibility of         v that falls outside their broadcasting responsibility, we can
                                       our proposed method. Using data collected from four nodes            infer that the attestation was produced by p itself. If we ob-
                                       over three days, we locate more than 15% of Ethereum val-            serve this behavior repeatedly, we demonstrate that with high
                                       idators in the P2P network. The insights gained from our             confidence the attesting validator v is connected to the peer p.
                                       deanonymization technique provide valuable information on
                                       the distribution of validators across peers, their geographic           The Ethereum P2P network's privacy issue poses a major
                                       locations, and hosting organizations. We further discuss the         security risk, allowing attackers to identify nodes associated
                                       implications and risks associated with the lack of anonymity         with validators set to create new blocks. This could lead to
                                       in the P2P network and propose methods to help validators            (D)DoS attacks, halting chain progress, or more targeted at-
                                       protect their privacy. The Ethereum Foundation has awarded           tacks on nodes associated with validators handling high value
                                       us a bug bounty, acknowledging the impact of our results.            blocks, letting a subsequent malicious validator scoop these
                                                                                                            profits. We hope our work highlights this lack of privacy and
                                       1 Introduction                                                       informs future privacy-enhancing solutions.

                                       Ethereum is a blockchain that emphasizes decentralization,           Contributions. We summarize our main contributions:
                                       aiming to keep its consensus mechanism accessible to many            � We propose a simple and low-cost technique for a node
                                       participants, which contributes significantly to the complexity
                                       of its protocol. In particular, Ethereum faces challenges in           in the network to deanonymize its peers, i.e., infer which
                                       scaling its consensus protocol while remaining accessible to           validators they host.
                                       smaller participants. The large number of validators involved        � We perform a measurement study to demonstrate the fea-
                                       in the consensus process and their extensive message ex-               sibility of the deanonymization. Using four nodes in just
                                       changes lead to unprecedented complications. To address this           three days, we can locate more than 15% of validators in
                                       challenge, innovative scaling solutions for the peer-to-peer           the P2P network.
                                       (P2P) network have been proposed and implemented [77].               � We outline the implication of the lack of anonymity in
                                                                                                              Ethereum's P2P network (e.g., fairness, liveness and safety
                                          Our work demonstrates the impact of these scaling solu-             concerns) and discuss possible mitigations.
                                       tions on the privacy and security of the Ethereum P2P network        � Finally, we expose novel security risks in the P2P network,
                                       and blockchain. We outline how to deanonymize validators in            highlighting how validators concentrate on certain peers
                                       the P2P network by mapping a validator's identifier to the IP          (e.g., we locate over 19,000 validators on a single peer) and
                                       address of the machine it is hosted on. Our technique relies           how they are spread globally and across organizations (i.e.,
                                                                                                              cloud service and internet service providers). We also dis-
                                           *These authors contributed equally to this work.                   cover that operators for different staking pools run multiple
                                                                                                              pools' validators on the same machine, creating undesirable
                                                                                                              dependencies.

                                                                                                         1

Responsible Disclosure

[...]

The Ethereum blockchain operates as a Proof-of-Stake                               Figure 1: The graph  depicts the peering connections main-
blockchain, and consists of the consensus layer (also called                       tained by nodes. Agg depicts the subgraph along which ag-
the Beacon chain) and the execution layer. Individuals can                         gregations and blocks are propagated. It contains the same
pay 32 ETH to become a validator, i.e., a participant in the                       vertices as  with fewer edges. S0 to S63 depict the subnets
consensus algorithm. The 32 ETH represent a validator's                            and their associated subgraphs where attestations are prop-
stake and can be confiscated in case of inactivity or malicious                    agated. By default, nodes randomly select two subnets to
behavior. An individual can either run their own validator(s),                     participate in.
i.e., solo/home stake or stake through a staking pool. Staking
pools allow participants to pool resources to partake in the                       a node can host any number of validators, as these two enti-
consensus algorithm with arbitrarily sized amounts of stake.1                      ties are kept separate, in part for security reasons (see Sec-
                                                                                   tion 9). Moreover, a node might not host any validators, e.g.,
   The consensus algorithm is divided into epochs, with each                       researchers who simply want to read the blockchain state.
epoch lasting 32 slots [28]. A slot lasts 12 seconds, resulting
in an epoch duration of 6 minutes and 24 seconds. A slot                           2.2 Scaling Attestation Dispersal in Ethereum
corresponds to one new block appended to the blockchain.
Among other validity rules, each block must be created (or                         The Ethereum P2P network protocol facilitates the exchange
proposed) by the corresponding validator assigned to it and                        of messages - most importantly blocks, attestations, and at-
have sufficient attestations of its correctness from the group                     testation aggregations - among peers, which is required for
(or commitee) of validators assigned to it. We give an overview                    the blockchain to progress.
of relevant details below.
                                                                                      Given the sheer scale of Ethereum's validator set, with
Validators. Three main duties fall on validators [27]. First,                      more than one million active validators [7], it is not feasible
during each slot one validator is selected to propose a new                        for every validator to vote (i.e., broadcast an attestation) in
block. Second, during each epoch, each validator is assigned                       every slot or to broadcast each attestation to all nodes in the
to a committee in one slot to make an attestation. Finally, with                   network. This is particularly important since Ethereum strives
some probability, a validator is chosen as an aggregator for                       to enable solo stakers to run their own nodes, necessitating low
a slot they are attesting, i.e., they are tasked with collecting                   hardware and network requirements. Thus, voting is divided
attestations and publishing an aggregate. Validators are iden-                     along multiple dimensions.
tified by an ID, linked to a private/public key pair. The logical                  Time Division Across Slots. Each validator is tasked with
entity described is hosted on a validator client, a separate                       attesting only once per epoch in a randomly assigned slot,
entity with access to one or multiple validator private keys.                      which means, on average, once every 32 slots. As a result,
                                                                                   only a fraction of validators vote in each slot. In turn, to
Nodes. A validator client interacts with the rest of the network                   achieve deterministic safety, block finalization occurs at the
through a consensus node, also referred to as node through-                        epoch level through a finality gadget [15]. This approach
out. A node manages its own identity, consisting of a pub-                         trades off latency to reduce message complexity.
lic/private key pair, linked to an IP address and port number.                     Network Division Across Committees. Validators' attes-
This information is shared through Ethereum Node Records                           tations are further divided into 64 committees [24]. Within
(ENR), which are propagated across the network. Importantly,

    1Note that the staking pool is responsible for fully operating the valida-
tor(s), unlike in Proof-of-Work mining pools.

                                                                                2

each committee, a set of validators (16 on average) is as-                        data, clustering, etc.) are used for the verification of results.
signed as aggregators. These aggregators collect and com-                            Deanonymization is deemed successful if the probabil-
bine attestations into a single aggregated BLS signature [26].
Consequently, a node does not need to hear every individual                       ity that a given validator resides at a particular IP address
attestation to stay synchronized but can rely on these aggrega-                   is significantly higher than that expected from random as-
tions. This division of attestations into committees is mirrored                  signment. The feasibility of deanonymizing a large portion
in the network layer, which is also divided into 64 attestation                   of Ethereum's validators within the P2P network presents
subnets (also called topics) and an additional subnet for at-                     significant security concerns, enabling various types of at-
testation aggregates (see Figure 1) [25]. Each committee is                       tacks. These threats include those detailed in the following, as
assigned to one of these 64 subnets, and the corresponding                        well as others, such as undermining assumptions critical for
attestations are broadcast only within the respective subnet.                     Danksharding [63] (a new Ethereum upgrade) and compromis-
                                                                                  ing censorship resistance. Notably, even imperfect knowledge
Gossip Protocol. A further network optimization to reduce                         in these scenarios can inflict substantial harm on the network.
message complexity is that messages are shared using a prob-
abilistic broadcast implementation called GossipSub [76].                         3.1 Taking-Out Preceding Block Proposers
When a validator signs an attestation, the consensus node to
which it is connected publishes the attestation to the corre-                     Ethereum block rewards comprise both consensus layer re-
sponding subnet by sending it to a subset of peers that are part                  wards and execution layer rewards. The consensus layer re-
of this subnet, these are called the node's fanout for this sub-                  wards are constant and independent of the transactions in-
net. Note that the sending consensus node itself does not need                    cluded in a block. In contrast, execution layer rewards consist
to be subscribed to this subnet, as committee assignments for                     of transaction fees paid for (preferential) block inclusion. On
validators change every epoch.                                                    average, execution layer rewards are over three times higher
                                                                                  than consensus layer rewards and can surpass them by several
   To ensure stability within a subnet, each node statically sub-                 orders of magnitude due to the presence of MEV (Maximal
scribes to two topics by default, performing backbone duties,                     Extractable Value) in the Ethereum blockchain [41]. MEV
which can be considered static subscriptions. Additionally, if                    is any value that can be extracted by the block builder by
nodes need to receive messages from non-subscribed subnets                        including, excluding, and reordering transactions in a block.
(e.g., for an upcoming aggregation duty), they can request
a dynamic subscription. Within a subscribed subnet, nodes                            This disparity poses a risk to the consensus layer, as previ-
choose a subset of peers that are also in the subnet to share                     ous works [19, 67] have shown. Specifically, the consensus
messages with. The choice of this subset is based on peer-                        layer is vulnerable to time-bandit attacks, where it can be
performance.2 Nodes forward all messages they hear about                          rational for a block proposer to fork the blockchain and ex-
within a subnet to these best-performing peers. These connec-                     tract the MEV from earlier blocks for personal gain. The
tions make up the subgraphs of Figure 1.                                          traditional time-bandit attack involves forking out the block
                                                                                  created by the previous proposer, which is more challenging
3 Threat Model                                                                    in Ethereum's PoS system than in PoW [48].

In this work, we consider the P2P network of the Ethereum                            Critically, attackers can exploit the lack of privacy in the
consensus layer, where consensus messages are broadcast.                          P2P network to enhance time-bandit attacks and bypass the
This system's main goal is reliable, efficient and low latency                    need to fork out the previous proposer's block.
[...]
they are made more feasible by the deanonymization tech-                 Thus, in this scenario, we receive all attestations for the V
niques discussed in the following.                                    validators of the peer and can distinguish them as the only
                                                                      attestations we do not receive from the two backbones of the
4 Deanonymization Methodology                                         peer. Thus, linking validators to peers in this scenario is trivial.
                                                                      In practice, however, network message data is not perfect.
To ensure that their attack is as successful as possible, an
attacker would aim to locate all validators running on a peer         Imperfect Information in Practice. To showcase this, we
they are connected to, and thereby link validator IDs to their IP     turn to the example peer in Figure 2. On this peer, we will
address. We show that focusing on attestation messages and            identify four validators associated with the peer;4 their respec-
their dissemination suffices for our deanonymization attack.          tive attestations are highlighted in red, blue, yellow, and green,
                                                                      while the remaining attestations are shown in pink. Notice
4.1 Ideal Approach                                                    that the attestations from these four validators, who have con-
                                                                      secutive identifiers, appear equally distributed across subnets.
Given the background on Ethereum node behavior, we can                In contrast, the vast majority of attestations come from the
describe how an ideal peer (a peer who gives us perfect infor-
mation) would behave. We will guide the description with an           3We use the terms subscribed to and backbone in interchangeably.
example of a real peer we connected to in our experiments             4Using our heuristics introduced in the following subsection.

                                                                   4

two subnets where the peer acts as a backbone (subnets 12                             C3 We receive at least every tenth attestation we expect for
and 13 for the sample peer in Figure 2). Thus, we can locate                               the validator v from the peer.
validators on our peers by observing how the attestations be-
longing to a validator, which we receive from the peer, are                           C4 The number of attestations we receive for the validator v
distributed across subnets. Additionally, and this is where the                            from the peer p exceeds the mean number of attestations
imperfect information comes into play, the validators hosted                               per validator from peer p by one standard deviation.
on the peer are occasionally tasked with being aggregators in
a subnet approximately every 30 epochs per validator. During                            By participating in all subnets w.h.p. we are added to sev-
these times, they temporarily become a backbone (see the                             eral fanouts of our peer. 6
smaller pink horizontal strips) for these subnets and receive
attestations from multiple validators belonging to the subnet.                          Condition 1 ensures that the proportion of attestations we
                                                                                     receive from p's fanouts for a validator v is at least 90% the
   In practice, five main factors impact the level of information                    expected value. We choose 90% conservatively to analyze
we receive from a peer. First, nodes may run at non-default                          only those peers from which we receive most attestations
parameters, such as in more than two backbones, increasing                           across all subnets.7
the number of messages we receive from the peer. Second,
we may not receive all attestations that a peer generates due                           Condition 2 excludes any validators that are in all back-
to network reasons (e.g., disconnections or dropped network                          bones as we would get no non-backbone attestations. Con-
packets), or dynamic membership in a peer's fanouts which is                         dition 3 ensures that we analyze the peers for which we are
out of our control (a peer chooses whether to include us in a                        in several fanouts, removing those that would require a more
fanout or not). Third, due to dynamic subscriptions or delayed                       careful analysis (we leave these peers unlabeled).8 Lastly,
information, we may receive some backbone attestations from                          condition 4 disregards peers that are participating in rare,
a peer and not label them as such (see Figure 2). Fourth, a                          non-default behavior such as broadcasting attestations in all
validator client might use multiple nodes to propagate their                         subnets without advertising their subscriptions.
messages or use different nodes for separate tasks [57]. Fi-
nally, fifth, we only get propagated attestations from peers if                         The above conditions represent conservative heuristics such
they give us a good peer score, thus we have to participate in                       that we analyze only peers for which our connections were
attestation propagation. Us announcing a subset of attestations                      stable enough, for long enough, to ensure we have sufficient
to our peers first in each backbone results in fewer attestations                    data. In Appendix A, we provide a detailed explanation of all
from each peer. This should be rare if they are the original                         heuristics and robustness testing for each parameter choice.
signer of the attestations, and thus we make the following
assumption to guide the development of our heuristics.                               5 Data Collection

Assumption. A peer will be the first to tell us about their                          We provide an in-detail explanation of how we collect data to
attestation most of the time.                                                        both run our heuristic deanonymization approach and validate
                                                                                     its results.
4.2 Heuristic Approach
                                                                                     5.1 Ethereum Network-Layer Logging
To handle imperfect information, we develop a heuristics
                                                                                     We log all Ethereum network-layer messages by writing
deanonymization approach to filter peers and narrow down                             our own listening node implementation based on the Prysm
on validator IDs as follows: we consider a validator v to be                         client [66] (the most wide-spread consensus layer client for
hosted5 on a peer p, if all of the following conditions hold:                        Ethereum [1]). We call our modified consensus node RAIN-
                                                                                     BOW throughout, as RAINBOW acts as a Prysm, taking peer
C1 The proportion of non-backbone attestations for valida-                           input and breaking it down into the "colors" of the validators.

tor v exceed  0.9 � 64 64-nsub(p) ,                                                     RAINBOW connects to up to 1,000 peers, and statically
                                                                                     subscribes to all subnets. These modifications allow us to
    where nsub(p) is the average number of subnets the peer                          deanonymize a larger set of nodes given that we have a higher
     is subscribed over the connection's duration.                                   peer count and observe attestations from all subnets. Other
C2 The peer is not subscribed to all 64 subnets.                                     than that, it behaves as any Prysm node would, but logs three
                                                                                     main sources of data. First and foremost, all attestations, their
    5As pointed out in Section 4.1 a validator client might use multiple nodes       origin, and their origin subnet are logged. Second, this data is
to propagate their messages. Thus, to put it differently, the node is associated     enriched by logging all advertised static subscriptions of our
with the validator and we will use the terms interchangeably throughout. We
also observe such behavior, i.e., validators associated with multiple nodes, as          6We discuss this likelihood further in Appendix A.
we will outline in Section 7. However, this behavior is rare and likely only             7In robustness-testing we find that if we lower this to 30% we find an
[...]
we will outline in Section 7. However, this behavior is rare and likely only             7In robustness-testing we find that if we lower this to 30% we find an
used by node operators of large staking pools given that running a consensus         additional 10K validators overall, accounting for less than 4% new validators.
node is expensive. Further, our methodology in theory allows us to locate all            8We use a conservative bound of at least one-tenth of messages across
consensus nodes associated with a validator.                                         all subnets, though consistent attestations in just one fanout may already be
                                                                                     enough to link validators.

                                                                                  5

                                by node ID                         by IP           each day, with a cumulative 20,240 IPs (28,998 IDs) found in
                                                                                   the three days of crawls.
number of unique nodes  8200
                                                                                      Additionally, each hour we send an in-protocol ping mes-
                        8000                                                       sage to all ENRs discovered in the previous crawl to distin-
                                                                                   guish nodes that are reachable in the network (i.e., are not
                        7800                                                       behind a NAT or firewall and thus can accept incoming con-
                                                                                   nections from our RAINBOW nodes), we show this in Figure
                        7600                                                       3.10 We discover an average of 8.1K unique IPs (8.4K node
                                                                                   IDs) that are reachable (at some point) each day, with a to-
                        7400                                                       tal of 8,941 IPs (9,468 IDs) of reachable nodes found in the
                                                                                   three-day measurement period.
                        May-07  12:00       May-08  12:00  May-09  12:00
                                                                   2024-May-09        Thus, we can lower-bound the number of reachable on-
                                                                                   line nodes in the network during our measurement period
Figure 3: Reachable Beacon network nodes discovered in our                         as 8,941. Our RAINBOW nodes are able to maintain suffi-
crawls over our measurement period.                                                ciently long connections with approximately half of these
                                                                                   (see Section 6.1).
peers. Finally, we save precise connection data for all nodes
we interact with.                                                                  5.3 Validator Entity Labeling

   Three instances of RAINBOW are run alongside a Geth                             To validate and verify our deanonymization, we perform a
execution client on AWS r5a.4xlarge machines, in the us-                           validator clustering, i.e., grouping Ethereum validators by the
east-1 (referred to as VA throughout), eu-central-1 (referred                      entity they belong to (e.g., staking pools). We then investigate
to as FR throughout), and ap-northeast-2 (referred to as SO                        whether the sets of validators located on the same machine are
throughout) data centers respectively. Additionally, we run                        consistent with the validator clustering - validators located
one node on a bare-bones server in Zurich (referred to as ZH                       on a peer belong to the same entity.
throughout). The data collection spans three days from (May
7, 2024 00:00 UTC to May 10, 2024 00:00 UTC). About                                   We take the pubkey_mapping dataset from
700 GB of compressed data is collected and loaded into SQL                         mevboost.pics [78], which provides labels for validators,
databases for further processing.                                                  and make the following amendments:

   Due to the gossiping nature of the network layer, the same                         � We monitor the Beacon chain deposit contract on the
attestations are often received from multiple sources. In this                           Ethereum blockchain to collect the deposit address(es) -
work, we only consider the attestation that we receive first.                            the address(es) used to deposit the 32 ETH required for
                                                                                         validator activation. For the top 15 entities, we identify
5.2 Ethereum Network Coverage                                                            deposit addresses used over 100 times and attribute any
                                                                                         validator funded by these addresses to the corresponding
To understand our coverage of the Ethereum Beacon network,                               entity.
we gather measurements of all nodes in the network via our
own crawler implementation.                                                           � We apply a similar approach to the fee recipient ad-
                                                                                         dress(es), which are used by validators to receive ex-
   Similarly to the execution network of Ethereum (detailed                              ecution layer rewards. For the top 15 entities, we gather
in [47] and [35]), a node in the Beacon network keeps a peer                             fee recipient addresses used over 100 times. Any valida-
table of nodes they have heard about, which they reference                               tor exclusively using one such address is then attributed
when they need to make more peer connections. The peer                                   to the corresponding entity.
table is based on the Kademlia hash table [56] where each
node stores ENRs9 into buckets containing nodes whose ids                             � Finally, we remove any labels for validators that were
(a 256-bit unique identifier computed from the ENR) has                                  assigned multiple labels in the data set.
an XOR distance of i from itself for 0  i < 256. Nodes
periodically update their peer tables using the discv5 peer                        6 RAINBOW Nodes Analysis
discovery protocol [33]. We leverage the discovery protocol
messages to enumerate a node's peer table, and repeat this for                     We begin by reviewing the number of peers we connect to,
all nodes we hear about in the network.                                            followed by an analysis of our deanonymization results for

   We run our crawler starting at 00:00 UTC on May 7, 8,                              10We note that the in-protocol ping messages use the node's ENR value,
and 9, and record all discovered ENRs for nodes running on                         and some nodes do not respond if the ENR used is not up-to-date. Since
the main Beacon network. We discover an average of 16.5K                           the ENR changes if any of the values encoded change (e.g., a change in
unique IPs (20K unique node IDs) running on the mainnet                            subnet subscriptions), ENRs change with some frequency. The gradual drop
                                                                                   of responses over time we see in Figure 3 can be explained by both general
    9An ENR record encodes various information about a node including              network churn and ENRs learned in the previous crawl becoming outdated.
its network public key, IP, TCP/UDP ports, protocols supported and their
versions, among others.

                                                                                6

                                        peers                                                              FR         SO             VA      ZH

FR         seen  with established connections       with long connections         number of peers  700
SO                                                                                                 600
VA        7,656                              6,975                     1,017                       500
ZH        7,816                              7,122                     1,142                       400
         10,213                              9,821                     2,207                       300
overall   9,578                              7,784                     1,942

         11,219                            10,785                      4,372

Table 1: Number of unique peers seen, with connections and                                         May-07      12:00  May-08  12:00  May-09  12:00
with long connections (i.e., >32 epochs) by each RAINBOW                                                                                     2024-May-09
node and overall. We consider a unique peer to be a unique
IP port combination. VA and ZH RAINBOW nodes saw and                              Figure 4: Number of peers each of our RAINBOW nodes is
had more (long) connections than those in FR and SO.                              connected to over time. On average, the VA node is connected
                                                                                  to 645 peers, ZH is connected to 537 peers, FR is connected
the validators on these peers.                                                    to 369 peers, and SO is connected to 338 peers.

6.1 Peering Overview                                                              drops around the same time, but immediately goes back up in
                                                                                  contrast to the FR and SO RAINBOW nodes where the peer
Over the three-day data collection period, our four rainbow                       count never fully recovers. We are unsure of the cause of these
nodes attempted connections to 11,219 unique peers and suc-                       drops, this may be an artifact from AWS. However, while
cessfully established connections with 10,785 (see Table 1).                      these drops in peer count potentially impact the number of
Finally, they held sufficiently long connections with 4,372                       peers we can deanonymize, they do not impact our accuracy.
unique peers over the four rainbow nodes, representing ap-
proximately half of the reachable network (see Section 5.2)                          Lastly, we explore the unique peers we connected to for the
[...]
on a peer (i.e., IP port combination) from multiple RAIN-                               machine. With the exception of the ZH node, half of the
BOW nodes. In total, we deanonymized validators from more                               validators deanonymized on a RAINBOW node have also been
than one RAINBOW node for 794 peers. For 762 (95.96%)                                   deanonymized by at least one other RAINBOW node.
of these peers, we located the exact same set of validators on
the machine from all RAINBOW nodes that were connected                                  8.1 Geographical Distribution
to the peer. Further, on average the overlap of the validator
sets is 99.20%. Thus, our deanonymization appears robust                                We continue by analyzing the geographical distribution of
- we locate the same validator set on a peer from different                             the peers we deanonymize. This not only gives insight into
geographically distributed RAINBOW nodes.                                               the network but can also help us understand the differences
                                                                                        between the efficacy of our RAINBOW nodes.
8 Insights
                                                                                           On a continent basis, 46.79% of the peers we deanonymize
We conclude our analysis by drawing insights from our                                   are located in Europe, 38.05% in North America, 9.95% in
deanonymization. Due to ethical reasons, we are careful to                              Asia, 4.16% in Oceania, 0.77% in South America, and 0.27%
obfuscate any exact details - we never reveal which validators                          in Africa. In Figure 8a, we show the number of peers on
                                                                                        which we deanonymized validators by RAINBOW node as
                                                                                        well as overall per country for the top ten countries. We
                                                                                        deanonymized the largest number of peers in the United States

                                                                                    11

                                            overall                         FR                          SO                    VA                           ZH

                      number of peers  100

                                       50

                                       0                   Hetzner  OVH         Amazon   Verizon           AT&T  netcup  TeraSwitch Charter Korea Tele.
                                                Comcast                                                 SO
                                                                                        (a) peers
                                                  overall
                                                                            FR                                                VA                           ZH

number of validators  30000

                      20000

                      10000

                                       0                   OVH      Google      BSE     TeraSwitch      Nessus DigitalOcean Korea Tele. Hetzner      AT&T
                                                 Amazon

                                                                                        (b) validators

Figure 9: Number of peers deanonymized (see Figure 9a) and validators located (see Figure 9b) by top ten organizations. Note
that while half of the deanonymized peers are run on cloud services, we locate 90% of validators on cloud services.

making up 33.03% of the peers. This is more than double                                             1.0
the number of peers we deanonymize in the next two biggest
countries. This is similar to the overall geographical distri-                                      0.8
bution of peers in the network, where the United States and
Germany make up the biggest proportions. Additionally, we                                   cdf     0.6
also observe a geographical bias of our RAINBOW nodes in
terms of the peers on which they deanonymize. Most notably,                                         0.4
the VA RAINBOW node deanonymizes more peers in the
United States than the ZH RAINBOW node. Similarly, the ZH                                                        200     400      600  800           1000
node deanonymizes more peers in most European countries
in comparison to the VA node.                                                                                         number of validators per peer

   In Figure 8b we further provide insights regarding the num-                              Figure 10: Cumulative distribution function (cdf) of the num-
ber of validators deanonymized by each RAINBOW node per                                     ber of validators hosted per peer. We only locate a single
country. We start by highlighting the most striking difference                              validator on 27% of peers, while there at least 100 validators
to the previous figure: most validators we locate are hosted in                             located on around 11% of peers. The vertical lines indicate
the Netherlands (i.e., 12.71%), while the United States only                                100, 250, 300, 350, 400, 500, and 1,000.
comes in fourth place. Note that a difference in the figures
is expected given a non-uniform distribution of validators                                     There is a large shift in these figures when we turn from
across machines. In general, we observe that there is a larger                              peers (see Figure 9a) to validators (see Figure 9b). For one,
proportion of validators in Europe as opposed to peers with                                 eight out of the ten largest organizations are cloud providers
validators. In particular, 70.90% of the validators we locate                               and all of the biggest seven are cloud providers. We locate
are in Europe, 12.48% are in North America, 11.46% are in                                   the largest number of validators in Amazon data centers, i.e.,
Asia, 5.08% are in Oceania, 0.05% are in Africa and 0.03%                                   19.07%. Surprisingly, the ZH node deanonymizes by far the
are in South America. Additionally, we again notice the same                                largest proportion of validators in Amazon data centers even
geographical bias, i.e., the SO node's high relative proportion                             though it is the only RAINBOW node not run from an
of deanonymizations in Australia and South Korea.                                           Amazon data center. Finally, we highlight that around 90%
                                                                                            of the validators are run through cloud providers, with the
   We further repeat the preceding analysis for organizations                               other 10% belonging to residential ISPs.
[...]
   In Figure 12 we examine the distribution of validators in                   outline in the previous section, not only do node operators
large liquid staking services in greater detail. The histogram                 run validators for different staking pools but we even find
shows the number of validators hosted by peers from the top                    that they run them from the same nodes. This shows that
                                                                               staking pools are not always independent from each other,

                                                                           13

e.g., whenever such a node goes offline, validators from                          nodes, to either (i) increase the hardware requirements for a
both protocols go offline. Similarly, we find that some peers                     DoS attack, or (ii) increase the time to deanonymization by
host thousands of validators. Our insights gained from the                        capping the amount of attestation sent by any node.
deanonymization raise questions regarding the decentraliza-
tion and resilience of the Ethereum consensus layer.                                 Solutions based on adding more nodes do not tackle the
                                                                                  root cause of the issue (likely just increasing the complexity
9 Mitigations                                                                     of deanonymization) and almost universally lead to higher
                                                                                  message complexity. Furthermore, they also result in larger
We now discuss mitigations against our proposed                                   operating costs, that are especially difficult to bear for solo
deanonymization technique presented in Section 4.                                 stakers, thus going against the ethos of Ethereum.

9.1 Providing Anonymity                                                           Private Peering Agreements. Out of the box, the Lighthouse
                                                                                  and Prysm Ethereum clients provide the capacity to perform
We begin by discussing techniques that enhance anonymity                          private peering agreements - a set of trusted peers can be
within the P2P network. Before delving into the details, it is                    defined who function as additional relays for gossip mes-
important to note that the current max effective balance for a                    sages. This functionality is meant for increased performance
validator is 32 ETH, which results in many redundant valida-                      and reliability, however, it also makes it harder to uniquely
tors being run and controlled by the same entity. However, in                     map validators to one IP. To be precise, through our pre-
the upcoming Pectra hardfork [65], the max effective balance                      sented deanonymization methodology, we could still deter-
is set to increase to 2048 ETH [62]. This change will allow                       mine the set of validators and the set of nodes that are part of
entities to consolidate up to 64 validators into a single entity.                 the peering agreement, but not which validator is hosted by
Consequently, the next hard fork has the potential to signifi-                    which node. Thus, a private peering agreement can provide
cantly reduce the number of attestations propagated through                       k-anonymity20 As a result, it would be necessary to target the
the P2P network. This reduction allows for the following ap-                      k peers in the peering agreement during an attack. This miti-
proaches that slightly increase the number of P2P messages                        gation comes with two main caveats: First, k has to be chosen
to preserve anonymity. Importantly, with such an increase in                      large enough to make DoS attacks prohibitively costly. Sec-
P2P messages, the reductions in signature verification (i.e.,                     ond, while peering agreements can be established off-band,
one per validator per attestation) remain preserved.                              finding trustworthy peers may again be a prohibitive cost for
                                                                                  small participants, with the introduction of such complexities
Additional Subnets. Taking over backbone duty for more                            potentially contributing to centralization. Based on our results
than two subnets is a rather straightforward way to miti-                         presented in Section 8, 50% of nodes hosting validators host
gate the uncovered flaws. Indeed, our methodology fails at                        less than four. Nonetheless, private peering agreements can at
deanonymizing nodes subscribed to 64 subnets. Raising the                         least mitigate against the threat of network-wide disruptions
number of subnets, however, is in direct contrast to the very                     (as outlined in Section 3). The positive effect of such a mitiga-
reason behind the existence of subnets: the reduction of the                      tion can be seen today in validators who make use of service
message complexity, from  nnodes � nvalidators � nmeshPeers, by                   providers at the gossip layer (see Section 7).
a factor of  totalSubnets avgSubscribedSubnets . However, as outlined previ-
ously, the number of messages in the P2P network is expected                      Anonymous Gossiping. Established protocols like Dande-
to decrease with the upcoming hard fork, and thus approaches                      lion [12, 29] and Tor [23] have been considered in the past in
that (slightly) increase the average number of subscribed sub-                    the context of Ethereum [10, 46, 70]. The core idea of Dan-
nets should be tolerable.                                                         delion is to first propagate messages along a path of a single
                                                                                  node (the stem phase), before releasing a message (the fluff
Additional Nodes. Validator clients can connect to multiple                       phase). This comes at a significant latency cost and is deemed
nodes to defend against our deanonymization. This can be                          incompatible with the economic incentives of publishing mes-
done through validator clients that support multiple connec-                      sages quickly [10].
tions (see e.g., the Vouch validator client [57]).
                                                                                  9.2 Defending Against DoS
   Validators have three main tasks to perform: broadcasting
attestations, aggregating attestations, and proposing blocks                      Both main threats outlined in Section 3 can be exercised by
(see Section 2). Our methodology solely relies on attestations,                   employing DoS. A (partial) mitigation could thus consist
but, as discussed in Section 3 the most straightforward impli-                    of defending against DoS attacks. We consider this defense
cations of the deanonymization stem from hindering block                          independently, as it is typically orthogonal to anonymity.
proposals. Thus, a simple mitigation is to run two nodes,
one for propagating and aggregating attestations, and another                     Network Layer Defenses. The creators of libp2p provide
where block proposals are broadcast. Alternatively, an entity                     a list of implemented mitigations [52], including limiting
might decide to propagate their attestations through multiple
                                                                                     20In this context, a node is said to be k-anonymous if it cannot be distin-
                                                                                  guished from k-1 other nodes.

                                                                              14

maintained connections, rate-limiting incoming connections,                works focus on traffic correlation [59], timing attacks [71],
and automatically adjusting the firewall. Nonetheless, manual              and learning-based attacks [60]. In comparison, our work
intervention may still be necessary, as these measures are not             exploits the performance improvements introduced in Gossip-
expected to fully prevent an attack.                                       Sub, making our deanonymization attack more effective.

   Giuliari et al. [37] present a list of traditional defense strate-         For cryptocurrencies specifically, deanonymization attacks
gies, such as IP-based filtering, cloud-based DoS protection,              have primarily taken advantage of network timing informa-
overprovisioning, and VPNs. The authors argue that none of                 tion, e.g., by showing the possibility of tracking the source of
these are satisfactory for consensus algorithms in a blockchain            transaction data to the peer first to distribute the transaction in
setting. For Ethereum specifically, these concerns are even                the Bitcoin [8, 9, 30] and its Lightning Network [69], as well
more insurmountable, due to (i) Ethereum's prohibitively                   as the Ethereum network [17,72]. Gossip protocols to prevent
large network size (see Section 5.2) and (ii) the compara-                 such deanonymization attacks have also been proposed, such
tively lower assumed economic power and hardware speci-                    as the family of Dandelion protocols [12, 29]. We highlight
fications of solo stakers. Giuliari et al. [37] instead propose            that the aforementioned timing-based deanonymization at-
a defense based on source authentication and rate limiting.                tacks require a connection to a large portion of the network to
While promising, source authentication represents a shift for              be sure of the originating source of messages for each address.
Ethereum, and would thus require significant changes.                      Our attack, in contrast, takes advantage of protocol-level de-
                                                                           tails that can be run from a single node to any number of
Secret Leader Election. Another way to combat DoS attacks                  its peers. The danger of the potential deanonymization of
is for leaders (block producers) to remain anonymous until                 validators has been a topic of discussion on Ethereum for
they perform their duties. This is the goal of secret leader               many years. However, to the best of our knowledge, apart
election protocols [13]. This approach does not conflict with              from a meta-data-related technique [44, 68], no concrete
any other assumptions needed, and might thus be the most                   deanonymization methodologies have been proposed.
promising approach. Multiple proposals have already been
discussed in the context of Ethereum [16, 45], but none have                  There is also a broader history of network-layer attacks
yet progressed beyond the design stage.                                    in cryptocurrency networks including Eclipsing [40, 42, 55],
                                                                           network-partitioning [73, 74], and routing manipulations such
Distributed Validator Technology (DVT). By splitting the                   as BGP-Hijacking [3] and its prevention [2] and miner-pool
private key of a validator into multiple shares, using DVT                 networks routing attacks [75]. Protocol-level details have
a validator can run from multiple clients and create signa-                also been utilized to infer peering relationships, such as the
tures even if some clients are unavailable [32]. The resilience            structure of transaction messages and their broadcast behavior
gained may also help validators create blocks even when                    in the Bitcoin [22, 58, 61] and Ethereum [51] networks, and
experiencing a DoS attack.                                                 peer discovery messages in the Monero network [18].

10 Related Work                                                            Gossip Networks. GossipSub was introduced in 2020 [76].
                                                                           An improved version (v.1.1) has been introduced a year
Network Measurements and Attacks. The measurements                         later [77]. We are not the first to present a weakness of Gossip-
[...]
```
