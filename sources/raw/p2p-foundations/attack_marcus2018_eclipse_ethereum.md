
# Low-Resource Eclipse Attacks on Ethereum's Peer-to-Peer Network, Marcus, Heilman, Goldberg (ePrint 2018/236)

Source: https://eprint.iacr.org/2018/236 (copy fetched from https://www.cs.bu.edu/~goldbe/projects/eclipseEth.pdf)
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(1, 100), (160, 330), (500, 530), (667, 830), (850, 870)].

```text
    Low-Resource Eclipse Attacks
on Ethereum's Peer-to-Peer Network

Yuval Marcus       Ethan Heilman                                   Sharon Goldberg
                  Boston University
              University of Pittsburgh

   Abstract--We present eclipse attacks on Ethereum nodes             Despite the growing body of research on the security
that exploit the peer-to-peer network used for neighbor            of Ethereum's consensus algorithm [21], [25], [26],
discovery. Our attacks can be launched using only two              [42] and scripting language [18], [30], the properties of
hosts, each with a single IP address. Our eclipse attacker         Ethereum's peer-to-peer network have been largely un-
monopolizes all of the victim's incoming and outgoing              explored. Nevertheless, a recent line of work [21], [37],
connections, thus isolating the victim from the rest of its        [23], [22] has made it clear that the security properties
peers in the network. The attacker can then filter the             of a proof-of-work blockchain rests on the security of
victim's view of the blockchain, or co-opt the victim's            its underlying peer-to-peer network. Simply put, if the
computing power as part of more sophisticated attacks.             peer-to-peer network partitions, causing different nodes
We argue that these eclipse-attack vulnerabilities result          see different views of the blockchain, then how can
from Ethereum's adoption of the Kademlia peer-to-peer              these nodes actually come to a consensus about what
protocol, and present countermeasures that both harden             the blockchain actually is?
the network against eclipse attacks and cause it to behave
differently from the traditional Kademlia protocol. Several           In [23], Heilman et al. highlighted these risks by
of our countermeasures have been incorporated in the               demonstrating the first eclipse attacks on Bitcoin's peer-
Ethereum geth 1.8 client released on February 14, 2018.            to-peer network. In an eclipse attack, the attacker com-
                                                                   pletely controls its victim's access to information, and
                      I. INTRODUCTION                              thus filter the victim's view of the blockchain, or co-opt
                                                                   the victim's computing power as part of more sophisti-
   The Ethereum cryptocurrency is currently second only            cated attacks [37], [21]. In this paper, we consider eclipse
to Bitcoin in terms of market capitalization.Ethereum has          attacks where the attacker monopolizes all of the victim's
also emerged as a leading platform for raising capital             incoming and outgoing connections, isolating the victim
through the sale of tokens [9] hosted by Ethereum                  from the rest of her peers in the network.
smart contracts; at the end of 2017, there were over
20K such tokens, with a total market capitalization                A. Why Ethereum is vulnerable to eclipse attacks
of several billion USD [11]. From a technical per-
spective, Ethereum is interesting because it is so dif-               To conventional wisdom (e.g., [36]) suggests that
ferent from Bitcoin. Both Bitcoin and Ethereum use                 Ethereum's peer-to-peer network is more resilient to
proof-of-work algorithms to drive consensus, but Bit-              eclipse attacks that than that of Bitcoin. After all, Bit-
coin's consensus algorithm uses the simple longest-chain           coin nodes make only eight outgoing connections by
rule [35], while Ethereum's consensus algorithm is based           default, while Ethereum nodes make thirteen outgoing
on the more elaborate GHOST protocol [42] and may                  connections by default. Also, Ethereum's peer-to-peer
eventually move to a proof-of-stake consensus [20].                network has cryptographically authenticated messages,
Both Bitcoin and Ethereum support smart contracts, but             while Bitcoin nodes do not authenticate peer-to-peer net-
Bitcoin smart contracts must be written in a highly-               work messages; this means that the Bitcoin peer-to-peer
restrictive assembly-like language [7], while Ethereum's           network is vulnerable to attacks on integrity by man-in-
language is Turing complete [14], [18]. Both Bitcoin and           the-middle attackers [23], [17] and via manipulations of
Ethereum uses a peer-to-peer network to communicate                BGP, the Internet's routing protocol [17].
the state of their blockchains, but Bitcoin's network is
meant to emulate a unstructured random graph [23],                    We demonstrate that the conventional wisdom is false.
while Ethereum's [10] is meant to emulate a structured             We present new eclipse attacks showing that, prior to
graph based on the Kademlia DHT [33], [16].                        the disclosure of this work in January 2018, Ethereum's
                                                                   peer-to-peer network was significantly less secure than
   The paper was disclosed via Ethereum's bug bounty program on    that of Bitcoin. Our eclipse attackers need only control
January 9, 2018, and then lightly updated to reflect the patching  two machines, each with only a single IP address. The
applied to the Ethereum geth 1.8 (iceberg) client on February 18-  attacks are off-path--the attacker controls endhosts only,
27, 2018. This paper was first posted online on March 1, 2018 and
last updated on March 1, 2018.

and does not occupy a privileged position between the                     peer-to-peer network is not needed for content discovery;
victim and the rest of the Ethereum network. By contrast,                 it is only used to discover new peers. This means that
the best known off-path eclipse attacks on Bitcoin [23]                   Ethereum inherits most of the complicated artifacts of
require the attacker to control hundreds of host machines,                the Kademlia protocol, even though it rarely uses the
each with a distinct IP address.1 For most Internet users,                key property for which Kademlia was designed .2
it is far from trivial to obtain hundreds (or thousands)
of IP addresses. This is why the Bitcoin eclipse attacker                 Exposition. Our first contribution is a detailed expo-
envisioned by [23] was a full-fledged botnet or Internet                  sition of Ethereum's peer-to-peer network and its rela-
Service Provider, while the BGP-hijacker Bitcoin eclipse                  tionship to the Kademlia protocol. Since the network is
attacker envisioned by [17] needed access to a BGP-                       largely undocumented (apart from some short discussion
speaking core Internet router. By contrast, our attacks                   in [16], [3], [4]) we present a new exposition developed
can be run by any kid with a machine and a script.                        by reverse engineering the code of the popular Ethereum
                                                                          geth client (Section II).
   The key issue we exploit is that nodes in the Ethereum
network are identified by their cryptographic ECDSA                       Attacks. Our second contribution is two off-path eclipse
public key. Remarkably, Ethereum versions prior to                        attacks and one attack by manipulating time:
geth v1.8 allow one to run an unlimited number of
Ethereum nodes, each with a different ECDSA public                        Eclipse by connection monopolization (Section III). We
key, from the same single machine with the same single                    exploit the fact that the network connections to Ethereum
IP address. Because generating a new ECDSA public key                     client may all be incoming, i.e., initiated by other nodes.
is trivial--one need only run the ECDSA key generation                    Thus, our attacker waits until the victim reboots (or
algorithm--our attacker can trivially create thousands                    deliberately forces the victim to reboot by sending a
of Ethereum node IDs in seconds, without expending                        packet-of-death to the Ethereum client [15] or the host
significant compute resources. Our attacker therefore                     OS [1], [2]), and then immediately initiates incoming
generates a set of Ethereum node IDs, and then uses                       connections to victim from each of its attacker nodes.
a coordinated strategy to cheaply launch eclipse attacks                  The victim is eclipsed once all connection slots are
from two host machines, (each) with just a single IP                      occupied by the attacker.
address. Worse yet, Ethereum nodes form connections
to peers in biased fashion (i.e., some node IDs are more                  Eclipse by owning the table (Section IV). Our
likely to become peers than others) that is easily pre-                   connection-monopolization attack can be trivially elimi-
dicted by the attacker. Therefore, our attacker carefully                 nated by forcing Ethereum clients to make connections
selects his node IDs so that the victim is more likely                    that are both incoming (initiated by other nodes) and
to connect to attacker node IDs, rather than legitimate                   outgoing (initiated by the client). But even if such
ones.                                                                     countermeasure was adopted, we show that Ethereum
                                                                          is still vulnerable to low-resource eclipse attacks. To
   We disclosed our attacks and their countermeasures to                  that end, we present an eclipse attacker that uses a
the Ethereum bug bounty program on January 9, 2018.                       carefully-crafted set of node identifiers to repeatedly
Some of our countermeasures were adopted in the geth                      ping the victim. When the victim restarts, the victim
1.8 client; see Section V.                                                forms all thirteen of her outgoing connections to the
                                                                          attacker with high probability. To complete the eclipse,
B. Our results                                                            the attacker monopolizes the remaining connection slots

   The Ethereum developers [10] state that the Ethereum                      2In 2014, the Ethereum developers [3] wrote: "Kademlia-style
peer-to-peer network protocol is based on the Kademlia                    network well-formedness guarantees a low maximum hop distance to
[...]
establish a payment channel between the two users. The       new peers.
users can then pay each other using transactions that
are not posted to the blockchain; these off-blockchain          In the Kademlia network, each item of content is
payments are fast, because they are not subject to           associated with a key (a b-bit value), and is stored
blockchain-related performance bottlenecks. Finally, the     only at those peers whose node ID (a b-bit value) that
payment channel is closed by posting on-blockchain           is "close" to its associated key. Kademlia's notion of
transactions that reflect the new balance of coin between    "closeness" is given by the XOR metric, so that that
the two users. Importantly, the security of these protocols  the distance between b-bit strings t and t is given
requires that no off-blockchain payments are sent after      by their bitwise exclusive or (XOR) t t , interpreted
the payment channel is closed. Thus, an eclipse attacker     as an integer. Each Kademlia node has a datastructure
can trick his victim into the thinking the payment chan-     consisting of b distinct buckets, where bucket i stores
nel is still open, even while the non-eclipsed part of       network information about k peers at distance i (from her
the network sees that payment channel is closed. If the      node ID per to the XOR metric). To look up a target item
victim is e.g., a merchant that releases goods in exchange   of content associated with key t, a Kademlia node looks
for off-blockchain payments, then the attacker can once
again obtain the goods without paying.                          3As of January 4, 2017, more the 70% of Ethereum nodes run geth,
                                                             according to Ethernodes.org.

in her buckets to find the node IDs that are "closest" to t,  seen by the responding node. ( A node will only respond
and asks them to either (a) return the content associated     to a findnode request if the querying node is already in
with t, or (b) to return some node IDs that are even          his db, see Section II-D.)
"closer" to t. This lookup process proceeds iteratively
until the key is found. The number of nodes that queried         All UDP messages are timestamped and cryptographi-
in a lookup is logarithmic in the number of nodes in the      cally authenticated under the sender's ECDSA key (aka,
network; this is the key property for which the Kademlia      the sender's node ID). To limit replay attacks, the client
protocol was designed.                                        drops any UDP message whose timestamp is more
                                                              than 20 seconds older than the client's local time. To
   Ethereum uses the same XOR metric and the same             prevent pong messages from being sent from spoofed IP
bucket data structure. However, Ethereum nodes have no        addresses, the pong also contains the hash of the ping
need to identify which peers store a target item of content   to which it is responding.4
(since there is only `item of content'--the Ethereum
blockchain--that is stored by all peers). As such, lookup     TCP connections. Meanwhile, all blockchain informa-
is mostly used to discover new peers. (There is a small       tion is exchanged via encrypted and authenticated TCP
and rare exception to this, when resolving a node ID to       connections. The total number of TCP connections at any
its IP address. See Section II-G.) To do so, the Ethereum     given time is maxpeers, which is set to 25 by default.
node chooses a random target t, looks in her buckets to       To eclipse a node, the attacker must continuously occupy
find k = 16 node IDs closest to the target t, and asks        all maxpeers of the target's TCP connections.
them each to return k node IDs from their buckets that
"closer" to the target t, resulting in up to k � k newly         A TCP connection is outgoing if it was initiated by
discovered node IDs. From these k �k newly-discovered         the client (i.e., the client sent the TCP SYN packet) and
node ID, the k nodes closest to the target t are then asked   incoming otherwise. A client can initiate up to 12 (1 +
to return k nodes that are even closer to t. This process     maxpeers) (13, by default) outgoing TCP connections
continues iteratively until no new nodes are found. In        with other nodes. By contrast, prior to geth v1.8.0, there
other words, Ethereum lookup is mostly a fancy way to         was no limit on the number of unsolicited incoming TCP
populate buckets with randomly-chosen node IDs.               connections, other than maxpeers. This means that a
                                                              client could have all maxpeers of its TCP connections
   We now proceed with a detailed exposition of               be unsolicited incoming connections, a fact we exploit
Ethereum's peer-to-peer network.                              in our brute-force eclipse attack of Section III.

B. Node IDs.                                                  D. Storing network information

   Peers in the Ethereum network are identified by their         A client stores information about other nodes in two
node IDs. A node ID is a b = 512 bit (64 byte)                data structures. The first is a long-term database, called
cryptographic ECDSA public key. Multiple Ethereum             db, which is stored on disk and persists across client
nodes, each with a different node ID, can be run on a         reboots. The second is a short-term database, called
single machine that has a single IP address. It is easy to    table, which contains Kademlia-like buckets [33] that
generate an ECDSA key--one need only run the ECDSA            are always empty when the client reboots. The db is
key generation algorithm. There is no mechanism that          used for long-term storage of network information, while
checks that unique node IDs correspond to unique net-         the table is used to select peers (i.e., outgoing TCP
work addresses; thus, it is possible to run an unlimited      connections), as described in Section II-G.
number of nodes from the same machine with the same
IP address. This is the main vector exploited in our          The db. The db is stored on disk, and contains
attacks.                                                      information about each node that the client has seen.
                                                              (A node has been seen if it responds to a ping message
C. Network connections.                                       sent by the client with a valid pong response.) There is
                                                              no limit to the size of the db.
UDP connections. UDP connections are used only to
exchange information about the peer-to-peer network.             Each db entry consists of a node ID, IP address, TCP
There is no limit on the number of UDP connections,           port, UDP port, time of last ping sent to the node, time of
except that at most 16 UDP connections can be made            last pong received from the node, and number of times
concurrently.                                                 the node failed to respond to a findnode message. A
                                                              node's age is the time elapsed since the time of last
   There are four types of UDP messages. A ping mes-          pong received from the node. Each hour (starting from
sage solicits a pong message in return. This pair of mes-     time of the first successful bonding, see Section II-E),
sages is used to determine whether a neighboring node
is responsive. A findnode message solicits a neighbor            4Unfortunately, however, prior to geth v1.8.0, geth v4 nodes did not
messages that contains a list of 16 nodes that have been      check this hash value. (This seems to be an implementation flaw, since
                                                              geth v5 nodes do check the hash value.)

the client runs an eviction process that removes nodes                                                      Number of addresses stored  150
from the db that are older than 1 day.

table. The table is always empty when the client                                                                                        100
reboots. The table consists of 256 buckets, each of
which can hold up to k = 16 entries. Each entry records                                                                                 50
information about another Ethereum node--specifically,
its node ID, IP address, TCP port, UDP port. Entries in                                                                                 00   0.5  1  1.5       2                2.5  3
each bucket are sorted in the order in which that were
added to the bucket. When the client discovers a new                                                                                              Number of addresses inserted       x 104
node that maps to a bucket that is already full, the client
pings the last node (i.e., oldest) in the bucket. Prior to                     Fig. 1. Expected number of nodes actually stored in the table, versus
geth v1.8.0, if this old node fails to respond with a pong,                    the number of nodes inserted into the table.
the new node is added to the bucket and the old node
is pushed out; otherwise, the new node is not added to                         Time to fill bucket (hours)90
the bucket. Because ping messages are sent via UDP,                                80
the client can still send them even if all of its available                        70
TCP connections are in use.Nodes are also removed from                             60
the table when they fail to respond to the client's                                50
findnode request more than four times. All of the above                            40
is similar to how buckets are maintained in the Kademlia                           30
protocol [33].                                                                     20
                                                                                   10
   Nodes are mapped to buckets according to the
logdist function, Ethereum's modification of the                                    0
XOR metric used in the Kademlia protocol [33]. The                                    256 255 254 253 252 251 250 249 248 247 246 245
logdist function measures the distance between two                                                                        Bucket
node IDs as follows. First, each node ID is hashed with
SHA3 to a 256-bit value. If the r most significant bits                        Fig. 2. Time (min) it takes for each bucket to fill to its max capacity
of the two hash values are the same, but the r + 1st bit                       of 16 nodes. Results shown for a 27-day old node run out of a data
of the two hash values is different, then the logdist                          center in New York from July 14 to August 10 2017.
is r. A node ID that has logdist r from client's node
ID is mapped to bucket 256 - r of the client's table.                          1. A client that has inserted N nodes into its table can
Crucially, the mapping from node IDs to buckets in the                         expect the table to store only
table is public (so that its trivial for an adversary to
predict which node ID will map to which bucket in                                                                                                         256
a victim's table). We exploit the public nature of this
mapping (inherited from the Kademlia protocol) in our                          E[nodes stored in table] =                                                      max(16,          N      1    )  (2)
eclipse attack of Section IV. Indeed, in Section V we                                                                                                                                2i+1
explain why Ethereum should not make this mapping
public.                                                                                                                                                   i=1

   Another crucial fact affecting our eclipse attacks, is                      nodes. To put this is perspective, the table has a
that logdist results in a highly-skewed mapping of                             capacity of 256 � 16 = 4096 nodes, but a client that
nodes to buckets. The probability5 that a node will map                        has inserted N = 25, 000 nodes into the table (i.e.,
to bucket 256 - r is                                                           essentially the entire Ethereum network as of August
                                                                               2017) can expect the table to store only 168 nodes.
                           pr = 2r+1 1 (1)                                     Figure 1 expands upon this point by plotting the expected
                                                                               number of nodes stored in the table versus the number
Most nodes therefore map into the last few buckets, and                        of nodes the client attempted to insert into the table.6

the vast majority of the other buckets remain empty.                              Our experiments confirm this behavior. Figure 2
                                                                               presents the time it takes to fill each bucket to its
Specifically, we expect half the nodes to map to Bucket                        maximum capacity, for a node we ran for 27 days out
                                                                               of a datacenter in New York. We can see that bucket
                                                                               245 was full after about 3.2 days while bucket 246 only
                                                                               managed to completely fill for a short 2.5-day period out
                                                                               of the entire 27-day lifetime of the node.

256, a quarter of nodes to Bucket 255, . . . , and only a                      E. Populating the data structures
                                                                                  There are several ways to populate the db and table.
vanishingly-small  2  1    -fraction  of  nodes  map  to  Bucket

                      256

   5This follows because SHA3 maps each node ID to a random 256-bit               6In recognition of the fact that most of the lower-number buckets
string. The probability that the second string has its first r bits identical  are empty, geth v1.8.0 reduced the total number of buckets from 256
to the first string, and its r + 1st bit different, is as in equation (1).     to only 17.

Boostrap nodes. When a client that is booted up for                        the set of (up to 256) new nodes to which the client
the first time, it has an empty db, and only knows about                   bonded successfully. From this combined set of nodes,
six hardcoded bootstrap nodes.                                             it identifies the 16 nodes that are closest to the target t.
                                                                           It then repeats the process with these 16 closest nodes
Bonding. The bonding process is used to populate both                      (querying each node (that has not been queried in a
the db and table, as follows. When the client bonds                        previous iteration) with a findnode message containing
with a node, the clients first checks if                                   the target t, learning about up to 16 new nodes from
                                                                           each node, and then identifying the 16 nodes closest to
   1) the node exists in his db,                                           t from the new set of 16 � 16 + 16 nodes. This continues
   2) the db records zero failed responses to findnode                     iteratively until the set of 16 closest nodes stabilizes (i.e.,
                                                                           remains unchanged after an iteration). The 16 closest
       requests, and                                                       nodes are then added to the lookup_buffer data
   3) the db records that the node has responded with                      structure, which is a FIFO queue.

       a pong within the last 24 hours.                                       If a node fails to respond to the client's findnode
                                                                           request five times in a row (as recorded in the db), then
If so, the client immediately tries to add the node to its                 lookup evicts that node from the client's table.
table. (The node is actually added to the table only
if there is space, see Section II-D). Otherwise, the client                F. Seeding
send a ping to the node. If the node responds with a
pong, we say that bonding is successful. If bonding is                        An Ethereum client also has a seeding process. Prior
successful, the client adds/updates the node's entry in its                to geth v1.8.0, the seeding process could trigger in three
db, and also tries to add the node to it's table.7                         ways: (1) when the node reboots, (2) every hour, and (3)
[...]
latency. Our victim was in Singapore. We used two
attacker machines in New York (upload speeds ranging                              increases (i.e., finding 16 nodes that map to bucket
from 140 kbps - 1 Mbps) and N = 1000 attacker node                                256 - r takes expected time 16 � 2r+1). Fortunately for
IDs. Using the same methodology, we did 53 consecutive
tests, and managed to eclipse the victim in 43 of 53 tests.                       the attacker, even a victim that is not under attack and

C. Countermeasure                                                                 has been online for days, is likely to have a table that

   This attack requires that all of client's connection slots                     contains only a few hundred nodes (Section II-D)). Thus,
can be occupied by unsolicited incoming connections.
So, we have the following simple countermeasure:                                  our attacker only needs to craft a few hundred node IDs.

Countermeasure 1. To stop this attack, Ethereum should                            In our experiments we let n = 17 to craft a total of 272
enforce an upper limit on the number of incoming TCP
connections, forcing clients to make a mix of incoming                            node IDs. We can generate these 272 crafted node IDs
and outgoing TCP connections.
                                                                                  in under 15 minutes on a laptop (MacBook Pro i5 at
Status: Countermeasure 1 is live as of geth 1.8.0.
There is now a configurable upper bound on incoming                               2.9 GHz with 16 GB of RAM). See also Figure 3, a
connections, which defaults to 13 maxpeers = 8.
                                                                                  logarithmic plot of the time required to craft a single
            IV. ECLIPSE BY TABLE POISONING
                                                                                  attacker node that maps to a specific bucket.
   Ethereum nodes are still vulnerable to eclipse attacks
even if Countermeasure 1 is adopted. The following                                Step 2: Insert attacker nodes into db. Now we need
eclipse attack succeeds with very high probability and                            to insert our crafted node IDs into the victim's db. We
can be launched using only two machines, each with a                              do this from a single attack machine. For each crafted
single IP address.                                                                attacker node, our attack machine send a ping to the
                                                                                  victim. The victim will respond by bonding with attacker
                                                                                  node. Recall (Section II-E) that bonding to a new node
                                                                                  involves sending it a ping, waiting for its pong, and then
[...]
to scale this attack to run against multiple victims in the     12Indeed, the Ethereum developers are banking on this difficulty.
                                                             The Ethereum Wiki [5] states that "Overwriting the entire peer table
                                                             of a node requires significant computational effort even with relatively
                                                             low k" (where k = 16 is the number of nodes that can fit in each
                                                             bucket).

                                                                13This follows because we have a coupon collector problem with
                                                             16 � 2� = 2�+4 distinct coupons. See [34, page 32] for the expected
                                                             number of coupons required.

                   V. COUNTERMEASURES                                      ID to bucket. A second key property exploited in
                                                                           Section IV is that the mapping of node IDs to buckets
   We now present several countermeasures.                                 in the table is public (see Section II-D). This property
                                                                           was inherited from the Kademlia protocol. In Kademlia,
A. Rethink Node IDs.                                                       the "distance" between node a and node b is reflected
                                                                           in mapping of node a to a bucket in node b's table;
   Our first set of countermeasures makes it more diffi-                   iterative lookups of content become possible because
cult for the attacker to craft attacker nodes, and run them                all nodes in the network use the same distance metric,
all from a single machine with a single IP address.                        and progressively get "closer" to the content they look
                                                                           up (Section II-A). Ethereum, however, has little use for
Countermeasure 2. One-to-one mapping between IP                            iterative lookups (Sections II-A,II-G), so there little use
and ECDSA key. We have exploited the fact that an                          for a universal "distance" between nodes.
unlimited number of node IDs can be created without
expending significant resources, and then run a single                        Thus, instead of computing the logdist between
machine with a single IP address.14 To remedy this, we                     the candidate's node ID n and the client's node ID (per
suggest that clients apply a strict one-to-one mapping                     Section II-D), the mapping could be
between ECDSA public key and IP addresses. That is,
each IP address should be associated with a unique                            logdist (s1, SHA3(n, s2))
ECDSA public key, and vice versa. This strict mapping
should apply to nodes stored in the db, nodes stored in                    where s1 and s2 are long-lived 256-bit secrets,
the table, nodes learned from neighbor messages.                           randomly-chosen when the node boots up for the first
                                                                           time (as is done in Bitcoin [23]). Because the adversary
   One way to achieve this is to have a separate                           does not know the local secrets, the adversary cannot
data structure that stores the one-to-one mapping from                     predict what bucket its crafted node ID will land in.
ECDSA key to IP addresses. To deal with situations                         Also, "salting" the SHA3 hash prevents attacks that infer
where a node's IP address changes while its ECDSA                          s1 (e.g., by crafting a node IDs n, attempting to insert
key remains the same, the client should be able to update                  them into the table, and inferring whether insertion
the IP address associated with a given ECDSA key in                        was successful, in order to learn the first few bits of
the bijectionTable. To deal with situations where                          s1). This countermeasure levels the playing field between
a different ECDSA key is used with a previously-seen                       attacker nodes ID and legitimate nodes ID, making them
IP address, the client should also be able to update the                   equally likely to map to a given bucket in the client's
ECDSA address associated with a given IP address in                        table.
the bijectionTable.
                                                                           Countermeasure 4. Make lookup (self) non-public.
   Whenever a node is added/updated in the                                 Along the same line as Countermeasure 3, we recom-
table or db, the client should first update the                            mend that calls to lookup (self), where self is the
bijectionTable. If that node's IP or ECDSA key                             (publicly-known) SHA3 hash of the client's own node
is already present in the bijectionTable, then                             ID, be replaced with calls to lookup (s3), where s3 is
instead of creating a new entry in the table or db,                        a secret that is chosen uniformly at random each time
the existing table or db entry corresponding to that                       lookup (self) is required.15
IP or ECDSA key should be updated.
                                                                           Status: Countermeasures 3 and 4 were not implemented
   To prevent attackers from gaming the update mecha-                      in geth v1.8.0. Both Countermeasures 3 and 4 elimi-
nisms, the client should only perform an update once the                   nate the public distance metric that Kademlia leverages
IP address have "proved" that the IP address holds the                     in order to allow for logarithmic lookups of content.
corresponding secret ECDSA key. To do this, the client                     Currently, the Ethereum peer-to-peer network uses this
could send a ping request and wait for pong response,                      feature only in the very rare case of resolving a node
which should be digitally-signed by the corresponding                      ID to its IP address (see Section II-G). Nevertheless, the
ECDSA key.                                                                 Ethereum developers decided to preserve this feature so

Status: Countermeasure 2 is not implemented as de-                            15Interestingly, the use of lookup (self) upon reboot comes
scribed above in geth v1.8.0, which still supports running                 directly from the Kademlia protocol, where it enables a node to add
multiple nodes on single IP. Instead, geth v1.8.0 limits                   itself into other node's tables when first coming online. Ethereum
the number of nodes in the same /24 subnet to be two                       has no need for this, since a newly-rebooted node adds herself to
per bucket and 10 for the whole table.                                     other nodes' table using a completely different process. (Specifically,
                                                                           the newly-rebooted node sends an unsolicited findnode messages to a
Countermeasure 3. Non-public mapping from node                             peer (as part of lookup) and then bonds with all the nodes learn from
                                                                           the neighbor response; bonding causes the newly-rebooted node to be
   14Note: We caution against a solution that makes the node ID a          added to the other node's db and table (Section II-E).
function of (IP address, ECDSA key) or (IP address, port, ECDSA
key), since this still allows multiple nodes to have the same IP address.

that it available for use in future versions of the Ethereum     challenging. This follows because the attacker must own
protocol.                                                        most of the victim's db, and control most of the nodes
                                                                 from which the victim solicits neighbor messages.
   Since geth v1.8.0 still allows the attacker to freely
craft node IDs that land in specific buckets, the partial        Status. Countermeasures 5 and 6 are live in geth
implementation of Countermeasure 2 in geth v1.8.0                v1.8.0. The v1.8.0 client waits until seeding is com-
means that for a given victim's table, there can be at           plete before bonding with an unsolicited ping. As an
most 10 attacker node IDs associated with each attacker          additional related countermeasure, the v1.8.0 client also
IP address. While this improves on the situation prior           runs lookup on three random targets during seeding
to geth v1.8.0 (where we could eclipse our victim using          in order to add more legitimate nodes from the db to
just one or two IP addresses), it does not raise the bar         the table. This prevents the attacker from inserting
for attackers quite as high as we had hoped.                     its own attacker nodes ID into a nearly-empty table
                                                                 during seeding (Section IV).
B. Make seeding more aggressive
                                                                           VI. ATTACK BY MANIPULATING TIME
   The following countermeasures are designed to pre-
vent the attacker from disabling the seeding process, as            We now show how manipulating the local clock
in Section IV-A.                                                 at a victim node can turns a `established' node with
                                                                 knowledge of the network (and is known to other geth
Countermeasure 5. Always run seeding. Run the                    nodes in the network) into one that knows nothing about
seeding process (Section II-F) even if the table is not          the network (and is unknown to other geth nodes). Worse
empty. This way, upon reboot, the victim will always             yet, the victim will refuse to accept network information
insert node IDs from the db into its table, increas-             learned from most honest nodes, while happily accepting
ing the probability that the victim establishes outgoing         information from the attacker.
connections with legitimate nodes IDs stored in its db.
                                                                 A. 'Erase' the victim from the network
Countermeasure 6. Eliminate the reboot exploitation
window. Even with Countermeasure 5 in place, an                     Recall from the Section II-C that Ethereum limits
attacker can still exploit that fact that when a client          replay attacks by time-stamping UDP messages; a node
reboots, its UDP listener starts up several seconds before       will reject a UDP message if its timestamp is more
the seeding process concludes. This time window gives            than 20 seconds old. (Note, however, that this does not
the attacker an opportunity to ping the victim from              prevents replays sent within a 20 second time window.)
many attacker node IDs at high rate, causing the client's
table to fill up with attacker node IDs, before the                 We exploit this timestamping as follows. We mali-
client has a chance to insert legitimate node IDs into           ciously change a victim's clock so that it is more than 20
the table by calling lookup (self).                              seconds in the future, by e.g., attacking NTP [31], [32].
                                                                 This means that the victim will reject any honest UDP
   Thus, we recommend that Ethereum clients disable              message as expired (because, from the victim's point of
the bonding process to nodes learned via unsolicited             view, the request is more 20 seconds old). This results
ping messages, until after lookup (self) has finished            in two things.
adding nodes to the lookup_buffer. At this point,
the client will have inserted into its table up to 35            (1) The victim will forget about all other nodes. This
nodes (from seeding) and as well as all the nodes learned        follows because the node stop accepting pong and neigh-
from neighbor messages obtained during the lookup                bor responses from honest nodes. After a few days
(self) process) for a total of L nodes.                          of this, the victim's db will evict all honest nodes
                                                                 (because it thinks they have failed to respond with
   Per equation (2), the expected number of nodes                a valid pong within the last 24 hours, Section II-D).
that will already be in the table is therefore                   Moreover, the victim's table and db will start evicting
                                                                 honest nodes. This follows because each time the victim
   i=1 256 max(16, L 2i+1 1 ). The attacker nodes ID can there-  calls lookup and thus sends findnode requests to 16
fore only be inserted into the table only the after the          nodes in its table, the queried nodes will respond
nodes learned from the db and neighbor messages have             with a neighbor's request that the victim considers to
already been inserted in the table.                              be expired. When this happens five times in a row for

   Moreover, once the nodes learned from the db and
neighbor messages have been inserted into the table,
the task runner has already started making outgoing
connections (see Section II-G). Thus, it is more likely
that the victim will make at least one of its outgoing
connection at least of one of these nodes. This makes
eclipsing the victim, upon reboot, significantly more

a given honest node, the victim evicts that honest node                  100000                                                                                                                                                                      Chart Title
from it's table (Section II-E).16                                         10000
                                                                                   25 70 300 420 540 780 30
(2) Other geth nodes will forget about the victim. This                     1000
follows because the victim stops responding to ping and                      100                                                                       20
findnode requests from other honest nodes (because it                          10
thinks they have expired). Because the victim fails to                                                                                                 10
respond to ping requests (with a pong response), after                          1
24 hours an honest geth node db will evict the victim                                                                                                  0
(if the honest node is running the peer-to-peer protocol                           1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20
as described in Section II-D). Also, once the victim fails
to respond to the fifth findnode request from an honest                                                Time Elapsed (Days)
node, the honest node's table will also evict the victim                 DB Size
(if the honest node is running the protocol as described                                                                                                       Number of Peers
in Section II-E).
                                                                         Fig. 6. DB size (green line) and number of peer connections (blue line)
   Note, however, that the above items (1) and (2) do not                for a victim whose time has been pushed in the future. Red vertical
result in an eclipse of the victim, because they have no                 lines represent when victim's time was pushed further into the future.
impact on any established (incoming or outgoing) TCP                     Number on top of the line represents the total seconds pushed into the
connections made by the victim. That said, the victim is                 future. The victim came online on July 14, 2017, and the timing attack
now highly vulnerable to eclipse attacks.                                began on August 17 and ended on September 4 2017.

B. Experiments                                                           Ethereum(J). Specifically, for the last 11 days of the at-
                                                                         tack, a total of only 130 geth clients from unique (IP, port
   We began a timing attack on a geth node that had been                 number) connected to our victim, as compared to 64374
running in a datacenter in New York since July 14, 2017.                 non-geth clients from unique (IP, port numbers). Beyond
We began the attack 34 days later, on August 17, 2017,                   this, Figure 6 there are several points in time when
and stopped the attack on September 4, 2017. During our                  victim is highly vulnerable, because she only has one
attack, we emulated an NTP attack [31], [32], [39] by                    or two connected peers. Thus, our experiments indicate
maliciously changing the victim's local clock. We moved                  that the risk of being forgotten (due to a timing attack) is
[...]
                                                                         this approach reduces the number of node IDs that the
   16Even during the attack, the victim still insert the six bootstrap   attacker has to create because the table is mostly
nodes into its table as part of the seeding process (Section II-F).      empty. (2) Our experiments (Section IV-B) indicate that
However, any UDP messages sent by the bootstrap nodes will be            our eclipse attacks sometimes fail because honest nodes
rejected as expired, causing the victim to reject all information about  are making incoming connections to our victim node.
other nodes in the network.                                              However, if all honest geth nodes forget about our
                                                                         victim, and thus stop making connections to him, then
   17Note that NTP has a "panic threshold" of about 16 minutes; if       the probability of a successful eclipse attack improves
a host's local time quickly change by more than 16 mins, the NTP         significantly. (3) The timing attack causes the victim to
daemon will panic and restart [31]. For this reason we limited the       reject all neighbor messages from honest nodes, and
time shifts used in our attacks to be less than 16 minutes.              to empty out its db. This essentially eliminates the
                                                                         protective value of Countermeasures 3, 4,5,6, whose role
                                                                         is to fill the table with nodes from the db and neighbor
                                                                         messages before the attacker has a chance to insert its
                                                                         own node IDs into the table upon reboot.

D. Countermeasures                                           node IDs, [27]'s attack only requires a logarithmic num-
                                                             ber of IP addresses (practically, about 10 node IDs). Our
   This is a simple way to address this attack.              setting is different, for two reasons. First, Ethereum does
                                                             not use iterative lookups to discover content; iterative
Countermeasure 7. Use nonces. Timestamps should              lookups are used in the rare event that a node ID must
[...]
```
