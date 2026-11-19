
# S/Kademlia: A Practicable Approach Towards Secure Key-Based Routing, Baumgart & Mies, 2007

Source: https://telematics.tm.kit.edu/publications/Files/267/SKademlia_2007.pdf
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(1, 30), (160, 210), (340, 372)].

```text
S/Kademlia: A Practicable Approach Towards Secure Key-Based Routing

                                  Ingmar Baumgart and Sebastian Mies
                                           Institute of Telematics

                                        Universita�t Karlsruhe (TH)
                                      D-76128 Karlsruhe, Germany
                                  Email: {baumgart, mies}@tm.uka.de

                        Abstract                               Kademlia networks and propose several practicable coun-
                                                               termeasures.
   Security is a common problem in completely decentral-
ized peer-to-peer systems. Although several suggestions ex-       The rest of this paper is organized as follows: In section
ist on how to create a secure key-based routing protocol,      2 we provide some background on structured peer-to-peer
a practicable approach is still unattended. In this paper      networks and give an introduction to the Kademlia proto-
we introduce a secure key-based routing protocol based on      col. In section 3 we present an overview of common attacks
Kademlia that has a high resilience against common attacks     against Kademlia. The detailed design of our security ex-
by using parallel lookups over multiple disjoint paths, lim-   tensions to Kademlia is described in section 4. In section
iting free nodeId generation with crypto puzzles and intro-    5 we evaluate our design by simulation. Finally, section 6
ducing a reliable sibling broadcast. The latter is needed to   covers related work and section 7 concludes.
store data in a safe replicated way. We evaluate the security
of our proposed extensions to the Kademlia protocol ana-       2 Background
lytically and simulate the effects of multiple disjoint paths
on lookup success under the influence of adversarial nodes.       In this section we provide some background on struc-
                                                               tured peer-to-peer systems and describe some properties of
1. Introduction                                                the Kademlia protocol. A common service which is pro-
                                                               vided by all structured peer-to-peer networks is the key-
   For a long time structured peer-to-peer networks like       based routing layer (KBR) [6]. This layer provides efficient
Chord [18] or Pastry [14] have only raised interest in the     routing to identifiers called keys from a large identifier space
research community but were not largely used in real net-      (typically n-bit integers modulo 2n with n = 128 or 160).
[...]
                                                                  P := H(H(spubl ))            P := H(NodeID  X)
   � Strong signature: The strong signature signs the full
      content of a message. This ensures integrity of the              ?                            ?
      message and resilience against Man-in-the-Middle at-          Q                            Q
      tacks. Replay attacks can be prevented with nonces             QQ                           QQ
      inside the RPC messages.                                            Q                            Q
                                                                  No Preceeding QQ             No Preceeding QQ
   Those two signature types can authenticate nodes and           QQ c1 bits in P zero?        QQ c2 bits in P zero? 
ensure integrity of messages. We now need to impede the           QQ                           QQ 
Sybil and Eclipse attack. This is done by either using a            Q                            Q
crypto puzzle or a signature from a central certificate au-         Q Yes                        Q Yes
thority, so we need to combine the signature types above
with one of the following:                                        '?                           $' ?                                    $
                                                                                                                                       %
   � Supervised signature: If a signature's public key addi-           NodeID := H(spubl)                        dynamic cryptopuzzle
      tionally is signed by a trustworthy certificate authority,             generated.                          (NodeID, X) solved.
      this signature is called supervised signature. This sig-                                 %&
      nature is needed to impede a Sybil attack in the net-       &
      work's bootstrapping phase where only a few nodes
      exist in the network. A network size estimation can be      Figure 3. Static (left) and dynamic (right)
      used to decide if this signature is needed.                 crypto puzzles for nodeId generation

   � Crypto puzzle signature: In the absence of a trustwor-          If a node receives a signed message it can now first
      thy authority we need to impede the Eclipse and Sybil       validate its signature and then check if the crypto puzzles
      attack with a crypto puzzle. In [3] the use of crypto       were solved. Both operations have O(1) complexity for a
      puzzles for nodeId generation is rejected because they      constant public key size while crypto puzzle creation has
      cannot be used to entirely prevent an attack. But in        O(2c1 + 2c2 ) complexity.
      our opinion they are the most effective approach for
      distributed nodeId generation in an completely decen-       4.2. Reliable sibling broadcast
      tralised environment without trustworthy authority and
      should therefore be used to make an attack as hard as          Siblings are nodes which are responsible for a certain
      possible in such networks.                                  key-value pair that needs to be stored in a DHT. In the case
                                                                  of Kademlia those key-value pairs are replicated over the
      For this reason we introduce two crypto puzzles as          k closest nodes (we remember: k is the bucket size). In
      shown in figure 3. A static puzzle that impedes that        this paper we want to consider this number of nodes inde-
      the nodeId can be chosen freely and a dynamic puz-          pendently from the bucket size k and introduce the num-
      zle that ensures that it is complex to generate a huge      ber of siblings as a parameter s. This makes sense because
      amount of nodeIds. H denotes a cryptographically se-        the bucket size usually defines the redundancy of overlay
      cure hash function,  is the XOR operation, and the          connectivity and not the number of replicas that need to be
      ci denote crypto puzzle complexity. It is obvious that      stored by the DHT.
      an increase of c1 decreases the space of possible pub-
      lic keys therefore the size of the public key must be          A common security problem is the reliability of sibling
      increased subsequently. c1 is considered as a constant.     information which arises when replicated information needs
      Once the nodeId has been generated it stays fixed for       to be stored in the DHT which uses a majority decision to
      a certain value. c2 can be modified or extended over        compensate for adversarial nodes. Since Kademlia's origi-
      time when computational resources become cheaper.           nal protocol converges to a list of siblings, it is complicated
                                                                  to analyze and prove the coherency of sibling information.
                                                                  For this reason we introduce a sibling list of size  � s per
                                                                  node, which ensures that each node knows at least s siblings
                                                                  to a ID within the nodes' siblings range with high probabil-
                                                                  ity. We now have to determine  and prove that the con-
[...]
   We simulate adversarial nodes with the following as-                               that hit an adversarial node and the lookup is only consid-
sumptions: An adversarial node returns data that compro-                              ered successful, if one path is free of any adversarial nodes.
mises the network in a worst case scenario. So in the case
of a FIND NODE RPC the worst behaviour would only re-                                 5.2. Simulation procedure
turn other collaborating nodes which are closer to the target
nodeId. The adversarial also harvest other existing valid                                To keep the simulation efficient we first create a static
nodeIds in order to map them to a false transport addresses.                          Kademlia overlay network with N nodes that is fully stabi-
This is the worst case since other reactions like an empty                            lized. Then we continue by processing N node lookups and
                                                                                      evaluate the fraction of successful queries. This process is
                                                                                      repeated with increasing adversarial nodes by 5% until 90%
                                                                                      of the nodes are adversarial. Since we do not evaluate churn

all simulations are done with a parameter of  = 1 and            Chord, CAN and Pastry. They state that an important step
we assume that the network stays in a stable state after the     to defend these attacks is detection by defining verifiable
bootstrapping phase, but under the influence of adversarial      system invariants. For example nodes can detect incorrect
nodes.                                                           lookup routing by verifying that the lookup gets "closer" to
                                                                 the destination key.
5.3. Results
                                                                    Srivatsa and Liu [17] investigate three security threats in
   We simulated two setups with a network size of N =            DHT-based P2P systems. First they present an attack on
10000 nodes, s = 16 siblings using d  {1, 2, 4, 8} dis-          the routing scheme, in which a single adversarial node can
joint paths. In Figure 4 we show the fraction of success-        block all lookup requests in the absence of alternate paths.
ful lookups dependant on the number of adversarial nodes         Therefore they highlight the importance of several alternate
for a fixed bucket size of k = 16. For d = 1 the lookup          optimal paths in conjunction with the feasibility to detect
process is similar to a standard Kademlia lookup. The fig-       incorrect lookup results. Furthermore they present an at-
ure clearly shows that by increasing the number of paral-        tack on the data placement scheme and show that replica-
lel disjoint paths d the fraction of successful lookups can      tion alone is not sufficient to tolerate attacks by adversar-
be considerably improved. In this case the communication         ial nodes, but has to be combined with cryptographic tech-
overhead increases linearly with d. We also see that with        niques to be effective. Finally they show that the nodeId
k = 16 there is enough redundancy in the k-buckets to ac-        selection process has to be restricted to prevent adversarial
tually create d disjoint paths.                                  nodes from corrupting specific data items.

   In the second setup we adapted k = 2 � d to the num-             Awerbuch and Scheideler [1] present a theoretical DHT
[...]
```
