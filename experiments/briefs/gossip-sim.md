# Brief: experiments/gossip-sim

Build `experiments/gossip-sim/`: a discrete-event simulator that compares ways of spreading ONE message through a
peer-to-peer network, so that the book can show with numbers why Ethereum uses a gossip mesh, what it costs, and why
erasure-coded / network-coded broadcast is proposed for large messages.

## Model (keep it simple and explicit; event queue with timestamps)

- N nodes (default 10,000; `--quick` 2,000) placed in a few regions with a latency table as in the guide; each node has
  about 100 random bidirectional peers; each node has an upload bandwidth (mix of home nodes at 20 Mbit/s and
  data-centre nodes at 1 Gbit/s, ratio as a parameter) and sends messages one after another through a per-node upload
  queue, so a large message takes size/bandwidth seconds to leave the node, plus link latency. A fixed per-hop
  validation delay (parameter, default 2 ms for small messages, 20 ms for a block).
- Message sizes to study: 1 kB (an attestation), 100 kB (a typical block), 1 MB and 2 MB (a large block or blob data).

## Strategies to implement

1. `flood` - forward the full message to every peer on first receipt.
2. `mesh` - gossipsub-style eager push: each node has a mesh of D peers (bidirectional, default D = 8, bounds 6-12);
   forward to mesh peers on first receipt. Add the lazy path: at heartbeats (every 0.7 s) a node announces message ids
   to a few non-mesh peers, who request the message if they still lack it.
3. `mesh+idontwant` - as 2, plus: on first receipt of a message above a size threshold, a node immediately tells its
   mesh peers "I don't want this"; a peer that has not yet started sending that message to it cancels the send
   (gossipsub v1.2 IDONTWANT).
4. `announce-pull` - nodes send only a small announcement to mesh peers; a receiver requests the full message from the
   first announcer (with a timeout and retry from another announcer). This is the "lazy" extreme, used for
   execution-layer transactions and proposed for gossipsub v2.
5. `sqrt-push` - push in full to sqrt(number of peers) peers, announce to the rest (the execution-layer transaction rule).
6. `rs-chunks` - the publisher splits the message into k chunks and extends them with a Reed-Solomon code to n = 2k
   chunks (model chunk indices only, not real coding); nodes forward chunks they receive to their mesh peers, spreading
   different indices to different peers; a node that holds any k distinct chunks can rebuild all n and continue to send
   chunks its peers lack; a chunk that arrives twice is a duplicate.
7. `rlnc` - random linear network coding: every transmitted chunk is a fresh random combination, so it is useful to the
   receiver unless the receiver already has full rank (model innovation probabilistically or with real GF(2^8) rank
   tracking on small coefficient vectors - choose and justify); nodes can re-code and forward before they have decoded;
   a node stops receiving once it has k independent chunks and tells its peers to stop.

If `sources/_clones/ethp2p/specs/` exists, read specs 002-004 there (and `sources/notes/ethp2p.md` if present) to align
vocabulary and the stopping rules with the real ethp2p design. You do not have to reproduce it exactly, but say in the
README where your model differs.

## Metrics per run (average over several seeds)

- time until 50 %, 95 %, 99 % and 100 % of nodes have the full message;
- mean and 95th-percentile number of duplicate full copies (or duplicate / non-innovative chunks, in bytes) per node;
- total bytes uploaded divided by (N x message size) - the amplification factor;
- control-message count;
- a robustness run where 20 % of nodes silently drop everything.

## Sweeps to run and record

- strategy x message size;
- mesh degree D in {4, 6, 8, 12} for `mesh`;
- chunk count k in {8, 16, 32, 64} for the coded strategies;
- share of home nodes.

## Deliver

The simulator, self-tests, and the README with real result tables and precise plain-English interpretation: what the
trade-off between duplicates and latency is, where each strategy wins, why bandwidth-limited uploads make duplicates
expensive for large messages, what happens under 20 % faulty nodes.
