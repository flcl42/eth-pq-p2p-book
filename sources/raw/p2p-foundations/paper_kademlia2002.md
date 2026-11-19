
# Kademlia: A Peer-to-peer Information System Based on the XOR Metric, Maymounkov & Mazieres, IPTPS 2002

Source: https://www.scs.stanford.edu/~dm/home/papers/kpos.pdf
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(1, 135)].

```text
Kademlia: A Peer-to-peer Information System
            Based on the XOR Metric

                Petar Maymounkov and David Mazie`res
                        {petar,dm}@cs.nyu.edu

                 http://kademlia.scs.cs.nyu.edu

Abstract                                                            we validate with measurements of existing peer-to-
                                                                    peer systems).
We describe a peer-to-peer system which has prov-
able consistency and performance in a fault-prone                      Kademlia takes the basic approach of many peer-
environment. Our system routes queries and locates                  to-peer systems. Keys are opaque, 160-bit quantities
nodes using a novel XOR-based metric topology that                  (e.g., the SHA-1 hash of some larger data). Partici-
simplifies the algorithm and facilitates our proof.                 pating computers each have a node ID in the 160-bit
The topology has the property that every message                    key space. key,value pairs are stored on nodes with
exchanged conveys or reinforces useful contact in-                  IDs "close" to the key for some notion of closeness.
formation. The system exploits this information to                  Finally, a node-ID-based routing algorithm lets any-
send parallel, asynchronous query messages that tol-                one locate servers near a destination key.
erate node failures without imposing timeout delays
on users.                                                              Many of Kademlia's benefits result from its use of
                                                                    a novel XOR metric for distance between points in
1 Introduction                                                      the key space. XOR is symmetric, allowing Kadem-
                                                                    lia participants to receive lookup queries from pre-
This paper describes Kademlia, a peer-to-peer                       cisely the same distribution of nodes contained in
 key,value storage and lookup system. Kadem-                        their routing tables. Without this property, systems
lia has a number of desirable features not simulta-                 such as Chord [5] do not learn useful routing infor-
neously offered by any previous peer-to-peer sys-                   mation from queries they receive. Worse yet, be-
tem. It minimizes the number of configuration mes-                  cause of the asymmetry of Chord's metric, Chord
sages nodes must send to learn about each other.                    routing tables are rigid. Each entry in a Chord node's
Configuration information spreads automatically as                  finger table must store the precise node proceeding
a side-effect of key lookups. Nodes have enough                     an interval in the ID space; any node actually in the
knowledge and flexibility to route queries through                  interval will be greater than some keys in the inter-
low-latency paths. Kademlia uses parallel, asyn-                    val, and thus very far from the key. Kademlia, in
chronous queries to avoid timeout delays from failed                contrast, can send a query to any node within an in-
nodes. The algorithm with which nodes record each                   terval, allowing it to select routes based on latency or
other's existence resists certain basic denial of ser-              even send parallel asynchronous queries.
vice attacks. Finally, several important properties of
Kademlia can be formally proven using only weak                        To locate nodes near a particular ID, Kademlia
assumptions on uptime distributions (assumptions                    uses a single routing algorithm from start to finish.
                                                                    In contrast, other systems use one algorithm to get
This research was partially supported by National Science Foun-     near the target ID and another for the last few hops.
dation grants CCR 0093361 and CCR 9800085.                          Of existing systems, Kademlia most resembles Pas-
                                                                    try's [1] first phase, which (though not described this
                                                                    way by the authors) successively finds nodes roughly
                                                                    half as far from the target ID by Kademlia's XOR
                                                                    metric. In a second phase, however, Pastry switches

                                                                 1

distance metrics to the numeric difference between 1
IDs. It also uses the second, numeric difference met- 0.8
ric in replication. Unfortunately, nodes close by the
second metric can be quite far by the first, creating 0.6
discontinuities at particular node ID values, reduc-
ing performance, and frustrating attempts at formal 0.4
analysis of worst-case behavior.

                                                                                                        0.2

2 System description                                        0                                                0  500  1000  1500  2000  2500

Each Kademlia node has a 160-bit node ID. Node              Figure 1: Probability of remaining online another
IDs are constructed as in Chord, but to simplify this       hour as a function of uptime. The x axis represents
paper we assume machines just choose a random,              minutes. The y axis shows the the fraction of nodes
160-bit identifier when joining the system. Every           that stayed online at least x minutes that also stayed
message a node transmits includes its node ID, per-         online at least x + 60 minutes.
mitting the recipient to record the sender's existence
if necessary.                                               these lists k-buckets. Each k-bucket is kept sorted by
                                                            time last seen--least-recently seen node at the head,
   Keys, too, are 160-bit identifiers. To publish and       most-recently seen at the tail. For small values of i,
find key,value pairs, Kademlia relies on a notion of        the k-buckets will generally be empty (as no appro-
distance between two identifiers. Given two 160-bit         priate nodes will exist). For large values of i, the lists
identifiers, x and y, Kademlia defines the distance         can grow up to size k, where k is a system-wide repli-
between them as their bitwise exclusive or (XOR)            cation parameter. k is chosen such that any given k
interpreted as an integer, d(x, y) = x  y.                  nodes are very unlikely to fail within an hour of each
                                                            other (for example k = 20).
   We first note that XOR is a valid, albeit non-
Euclidean, metric. It is obvious that that d(x, x) = 0,        When a Kademlia node receives any message (re-
d(x, y) > 0 if x = y, and x, y : d(x, y) = d(y, x).         quest or reply) from another node, it updates the
XOR also offers the triangle property: d(x, y) +            appropriate k-bucket for the sender's node ID. If
d(y, z)  d(x, z). The triangle property follows             the sending node already exists in the recipient's k-
from the fact that d(x, z) = d(x, y)  d(y, z) and           bucket, the recipient moves it to the tail of the list.
a  0, b  0 : a + b  a  b.                                   If the node is not already in the appropriate k-bucket
                                                            and the bucket has fewer than k entries, then the re-
   Like Chord's clockwise circle metric, XOR is uni-        cipient just inserts the new sender at the tail of the
directional. For any given point x and distance  >          list. If the appropriate k-bucket is full, however, then
0, there is exactly one point y such that d(x, y) =         the recipient pings the k-bucket's least-recently seen
. Unidirectionality ensures that all lookups for the        node to decide what to do. If the least-recently seen
same key converge along the same path, regardless           node fails to respond, it is evicted from the k-bucket
of the originating node. Thus, caching key,value            and the new sender inserted at the tail. Otherwise,
pairs along the lookup path alleviates hot spots. Like      if the least-recently seen node responds, it is moved
Pastry and unlike Chord, the XOR topology is also           to the tail of the list, and the new sender's contact is
symmetric (d(x, y) = d(y, x) for all x and y).              discarded.

2.1 Node state                                                 k-buckets effectively implement a least-recently
                                                            seen eviction policy, except that live nodes are never
Kademlia nodes store contact information about              removed from the list. This preference for old con-
each other to route query messages. For each                tacts is driven by our analysis of Gnutella trace data
0  i < 160, every node keeps a list of                      collected by Saroiu et. al. [4]. Figure 1 shows the
 IP address, UDP port, Node ID triples for nodes of
distance between 2i and 2i+1 from itself. We call

                                                         2

percentage of Gnutella nodes that stay online another       nodes it has chosen.  is a system-wide concurrency
hour as a function of current uptime. The longer            parameter, such as 3.
a node has been up, the more likely it is to remain
up another hour. By keeping the oldest live contacts           In the recursive step, the initiator resends the
around, k-buckets maximize the probability that the         FIND NODE to nodes it has learned about from pre-
nodes they contain will remain online.                      vious RPCs. (This recursion can begin before all
                                                             of the previous RPCs have returned). Of the k
   A second benefit of k-buckets is that they pro-          nodes the initiator has heard of closest to the tar-
vide resistance to certain DoS attacks. One cannot          get, it picks  that it has not yet queried and re-
flush nodes' routing state by flooding the system with      sends the FIND NODE RPC to them.1 Nodes that
new nodes. Kademlia nodes will only insert the new          fail to respond quickly are removed from consider-
nodes in the k-buckets when old nodes leave the sys-        ation until and unless they do respond. If a round
tem.                                                        of FIND NODEs fails to return a node any closer
                                                            than the closest already seen, the initiator resends
2.2 Kademlia protocol                                       the FIND NODE to all of the k closest nodes it has
                                                            not already queried. The lookup terminates when the
The Kademlia protocol consists of four RPCs: PING,          initiator has queried and gotten responses from the k
STORE, FIND NODE, and FIND VALUE. The PING                  closest nodes it has seen. When  = 1 the lookup al-
RPC probes a node to see if it is online. STORE in-         gorithm resembles Chord's in terms of message cost
structs a node to store a key, value pair for later         and the latency of detecting failed nodes. However,
retrieval.                                                  Kademlia can route for lower latency because it has
                                                            the flexibility of choosing any one of k nodes to for-
   FIND NODE takes a 160-bit ID as an argu-                 ward a request to.
ment. The recipient of a the RPC returns
 IP address, UDP port, Node ID triples for the k               Most operations are implemented in terms of the
nodes it knows about closest to the target ID. These        above lookup procedure. To store a key,value pair,
triples can come from a single k-bucket, or they may        a participant locates the k closest nodes to the key
come from multiple k-buckets if the closest k-bucket        and sends them STORE RPCs. Additionally, each
is not full. In any case, the RPC recipient must return     node re-publishes the key,value pairs that it has ev-
k items (unless there are fewer than k nodes in all its     ery hour.2 This ensures persistence (as we show in
[...]
```
