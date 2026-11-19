
# Epidemic Broadcast Trees (Plumtree, SRDS 2007) + HyParView (DSN 2007 / TR-07-13), Leitao, Pereira, Rodrigues

Source: http://www.gsd.inesc-id.pt/~ler/docencia/rcs1617/papers/srds07.pdf ; http://asc.di.fct.unl.pt/~jleitao/pdf/dsn07-leitao.pdf
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(1, 125)].

```text
Epidemic Broadcast Trees 

       Joa~o Leita~o             Jose� Pereira                               Lu�is Rodrigues
  University of Lisbon      University of Minho                           University of Lisbon
jleitao@lasige.di.fc.ul.pt   jop@di.uminho.pt
                                                                             ler@di.fc.ul.pt

                        Abstract                                          primitive; in a second phase, participants engage in gos-
                                                                          sip exchanges in order to mask omissions that may occur
   There is an inherent trade-off between epidemic and de-                during the first phase. This approach has two major draw-
terministic tree-based broadcast primitives. Tree-based ap-               backs. One is that it depends on the availability of IP-
proaches have a small message complexity in steady-state                  multicast, which is not widely deployed in large-scale [9].
but are very fragile in the presence of faults. Gossip, or epi-           To overcome this limitation one could envision to replace
demic, protocols have a higher message complexity but also                IP-multicast by some application-level multicast protocol.
offer much higher resilience.                                             Still, a second drawback persists: the approach requires the
                                                                          use of two distinct protocols and therefore, it may present
   This paper proposes an integrated broadcast scheme that                undesired complexity. Due to these drawbacks, more recent
combines both approaches. We use a low cost scheme to                     work has favored the use of pure gossip approaches [10, 25].
build and maintain broadcast trees embedded on a gossip-
based overlay. The protocol sends the message payload                        In this paper, we propose a novel approach to combine
preferably via tree branches but uses the remaining links of              tree-based and gossip protocols in order to achieve both low
the gossip overlay for fast recovery and expedite tree heal-              message complexity and high reliability. Contrary to previ-
ing. Experimental evaluation presented in the paper shows                 ous work, our approach creates a broadcast tree embedded
that our new strategy has a low overhead and that is able                 on a gossip-based overlay. The broadcast tree in created
to support large number of faults while maintaining a high                and maintained using a low cost algorithm, described in the
reliability.                                                              paper. Broadcast is achieved mainly by using push gossip
                                                                          on the tree branches. However, the remaining links of the
1. Introduction                                                           gossip-based overlay are also used to propagate the message
                                                                          using a lazy-push approach. The lazy-push steps ensure
   Many systems require highly scalable and reliable broad-               high reliability (by guaranteeing that, in face of failures, the
cast primitives. These primitives aim at ensuring that all                protocol falls back to a pure gossip approach) and, addition-
correct participants receive all broadcast messages, even in              ally, also provide a way to quickly heal the broadcast tree.
the presence of network omissions or node failures. Gossip                We have named our protocol push-lazy-push multicast tree,
protocols have emerged as a highly scalable and resilient                 or simply Plumtree. Plumtree has low overhead, given that
approach to implement reliable broadcast. Unfortunately,                  it only requires a gossip-based random overlay for its com-
in steady-state, gossip protocols exhibit an excessive mes-               plete operation, avoiding dependencies from other broad-
sage overhead in order to ensure reliability with high prob-              cast schemes (such as IP-based or application level multi-
ability. On the other hand, tree-based broadcast primitives               cast). Simulation result show that Plumtree is scalable and
have a small message complexity in steady-state, but they                 able to quickly recover from failures as large as 80% of total
are very fragile in the presence of failures, lacking the nat-            nodes of the system.
ural resilience of epidemic protocols.
                                                                             The rest of this paper is organized as follows. In section 2
   Bimodal multicast [2] was one of the first pioneer works               we present a brief survey on pure gossip protocols which are
to combine tree-based and gossip-based primitives. The ap-                the basis for our protocol. Section 3 introduces Plumtree,
proach works as follows: in a first phase, the broadcast mes-             explaining the rationale behind its design and describing its
sages is disseminated using the unreliable IP-Multicast [7]               algorithms in detail. Section 4 presents experimental re-
                                                                          sults obtained through simulation and discuss this results in
   This work was partially supported by project "P-SON: Probabilisti-     some depth. Plumtree is compared with the related work in
cally Structured Overlay Networks" (POS C/EIA/60941/2004).                Section 5 and, finally, Section 6 presents future work and
                                                                          concludes the paper.

                                                                       1

2. Gossip Protocols                                             payload) to random selected peers. If the peers have not
                                                                received the message, they make an explicit pull request.
2.1. Rationale
                                                                   There is also a trade-off between eager push and other
   The basic idea inspiring gossip protocols consists in hav-   strategies. Eager push strategies produce more redundant
ing all nodes contribute with an equal share to the mes-        traffic but they also achieve lower latency than lazy push or
sage dissemination. To achieve this, when a node wishes to      pull strategies, as they require at least an extra round trip
broadcast a message, it selects t nodes at random to which      time to produce a delivery. Naturally, these strategies can
it sends the message (t is a typical configuration parame-      be combined in different hybrid approaches [1, 3]. As its
ter called fanout). Upon receiving a message for the first      name implies, Plumtree combines eager and lazy push.
time, a node repeats this process (selecting t gossip targets
and forwarding the message to them). If a node receives         2.3. Metrics
the same message twice - which is possible, as each node
selects its gossip targets in an independent way (without       In this section we define three metrics to evaluate a gos-
being aware of gossip targets selected by other nodes) - it
simply discards the message. This assumes that each node        sip protocol.
keeps track of which messages it has already seen and deliv-
ered. The problem of purging message histories is out of the    Reliability Gossip reliability is defined as the percentage of
scope of this paper and has been addressed previously [14].
The simple operation model of gossip protocols not only         active nodes that deliver a gossip broadcast. A reliability of
provides high scalability but also a high level of fault tol-
erance, as its intrinsic redundancy is able to mask network     100% means that the protocol was able to deliver a given
omissions and also node failures.
                                                                message to all active nodes or, in other words, that the mes-
   In order to operate exactly as described above, gossip
protocols require each node to maintain information con-        sage resulted in an atomic broadcast as defined in [13].
cerning the entire system membership (to select the tar-
get nodes in each gossip step). Clearly, such solution is       Relative Message Redundancy (RMR) This metric mea-
not scalable, not only due to the large number of nodes
that may constitute the view, but also due to the cost of       sures the messages overhead in a gossip protocol. It is de-
maintaining the complete membership up-to-date. To over-
come this problem, several gossip protocols rely on par-        fined as:
tial views instead of the complete membership informa-
tion [21, 8, 10, 25]. A partial view is a small subset of                        m
the entire system membership that nodes use when select-                                 -1
ing gossip peers. These partial views establish neighboring
associations between nodes, which can be described as a                        n-1
gossip-based overlay network.
                                                                where m is the total number of payload messages ex-
2.2. Gossip Strategies                                          changed during the broadcast procedure and n is the total
                                                                number of nodes that received that broadcast. This metric is
   The following strategies can be used to implement a gos-     only applicable when at least 2 nodes receive the message.
sip protocol:
Eager push approach: Nodes send the message payload to             A RMR value of zero means that there is exactly one
random selected peers as soon as they receive it for the first  payload message exchange for each node in the system,
time.                                                           which is clearly the optimal value. By opposition, high
Pull approach: Periodically, nodes query random selected        values of RMR are indicative of a broadcast strategy that
peers for information about recently received messages. If      promotes a poor network usage. Note that it is possible to
the nodes have new information, they forward it to the          achieve a very low RMR by failing to be reliable. Thus the
querying node. This is a strategy that works best when com-     aim is to combine low RMR values with high reliability.
bined with some unreliable broadcast mechanism (i.e. IP         Furthermore, RMR values are only comparable for proto-
Multicast [7]).                                                 cols that exhibit similar reliability. Finally, note that in pure
Lazy push approach: When a node receives a message for          gossip approaches, RMR is closely related with the protocol
the first time, it sends the message identifier (but not the    fanout, as it tends to fanout-1.

                                                                   Control messages are not considered by this metric, as:
                                                                i) in some applications [18] they are typically much smaller
                                                                than payload messages hence, they are not the main source
                                                                of contribution to the exhaustion of network resources; ii)
                                                                moreover, these messages can be sent using piggyback
                                                                strategies providing a better usage of the network.
                                                                Last Delivery Hop (LDH) The Last Delivery Hop mea-
                                                                sures the number of hops required to deliver a broadcast
                                                                message to all recipients. When the message is gossiped for
                                                                the first time, its hop count is set to 1 and, each time it is
                                                                relayed, the hop count is increased. The last delivery hop is
                                                                the hop count of the last message that is delivered by a gos-
                                                                sip protocol or, in other words, is the maximum number of
                                                                hops that a message must be forwarded in the overlay before

             Figure 1. Plumtree architecture                    3.2. Overview

[...]
```

# (HyParView part)

Source: http://asc.di.fct.unl.pt/~jleitao/pdf/dsn07-leitao.pdf
Retrieved: 2026-11-18. Text extracted with pdftotext -layout (two-column layout: columns are interleaved line by line; read left column then right). Excerpts only, line ranges of the extracted text: [(18, 40), (278, 325)].

```text
Technical reports are available at http://www.di.fc.ul.pt/tech-reports. The files
are stored in PDF, with the report number as filename. Alternatively, reports are
available by post from the above address.


HyParView: a membership protocol for reliable gossip-based
                              broadcast

       Jo~ao Leit~ao             Jos�e Pereira      Lu�is Rodrigues
  University of Lisbon      University of Minho  University of Lisbon
jleitao@lasige.di.fc.ul.pt   jop@di.uminho.pt
                                                     ler@di.fc.ul.pt
                                May 2007

                                                                Abstract

             Gossip, or epidemic, protocols have emerged as a powerful strategy to implement highly
        scalable and resilient reliable broadcast primitives. Due to scalability reasons, each participant
        in a gossip protocol maintains a partial view of the system. The reliability of the gossip
        protocol depends upon some critical properties of these views, such as degree distribution and
        clustering coefficient.

             Several algorithms have been proposed to maintain partial views for gossip protocols. In
[...]
    � High failure rates may have a strong impact on the quality of partial views. Even if the
       membership protocol has healing properties, the reliability of message broadcasts after heavy
       failures may be seriously affected. Therefore, gossip would strongly benefit from membership
       protocols with fast healing properties, which can be achieved by also using TCP as a failure
       detector.

    In the following paragraphs, we show some figures that illustrate these facts.

3.1 On the Fanout Value

The first two plots in Figure 1 show simulation results where we depict the reliability of 50
messages sent by a gossip protocol that uses Cyclon or Scamp as the underlying membership
protocol. The simulations were run with a network of 10.000 nodes (we describe our simulation
model in detail later in Section 5). As it can be observed, in order to obtain reliability figures
above 99%, Cyclon requires a fanout of 5; it requires a fanout of 6 to achieve values near 99, 9%.
Scamp requires a fanout of 6 to reach values of reliability above the 99%. In this run, with a
fanout of 6, there are potentially 20.000 extra messages exchanged than in a scenario that uses
a fanout of 4 (log(10.000) = 4). More than 99% of these 20.000 extra messages are redundant,
which means that less than 200 of these messages will, in fact, contribute to actual deliveries. We
will later show that our approach allows to achieve higher reliability with a fanout value close to
log(n).

3.2 Effect of Failures

The last plot in Figure 1 depicts reliability figures for the 100 messages exchanged after heavy
node failure. In this scenario, we have failed 50% of the system nodes, and measured the effect on

            5

a network of 10.000 nodes using Cyclon and Scamp as the membership protocol. These messages
are sent before Cyclon has the opportunity to execute a cycle of shuffle (note that the Cyclon
period is typically large enough to exchange several thousands of messages), or before the lease
time of Scamp expires. As it can be observed, reliability is lost (as no message is ever delivered
to more than 85% of the nodes, and many messages are delivered to much smaller numbers of
nodes). This long period of unstable behavior may be unacceptable in applications exhibiting high
reliability requirements and high throughput.

4 The HyParView Protocol

4.1 Overview

The HyParView protocol maintains two distinct views at each node: a small active view, of size
log(n) + c, and a larger passive view, of size k(log(n) + c). In all our experiments we have used
c = 1 and k = 6. These parameters imply that, for a network of 10.000 nodes, the active views
are of size 5 and the passive views of size 30.

    The active views of all nodes create an overlay that is used for message dissemination. Links
in the overlay are symmetric. This means that if node q is in the active view of node p then
[...]
```
