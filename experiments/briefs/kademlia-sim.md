# Brief: experiments/kademlia-sim

Build `experiments/kademlia-sim/`: a small simulator of a Kademlia-style node discovery network as used by Ethereum
(discv4 / discv5: 256-bit node IDs, XOR distance, k-buckets with k = 16, lookup concurrency alpha = 3), so that the book
can show how lookups converge, how routing tables look, and how Sybil and eclipse attacks work.

## Parts

1. **Distance and buckets.** Functions for XOR distance and log-distance; build a routing table (256 buckets of size k,
   least-recently-seen eviction policy that prefers old live nodes) for a node in a network of N random IDs. Show the
   bucket occupancy: how many buckets are non-empty, how full each is, for N = 1,000 / 10,000 / 100,000. Explain the
   result (about log2(N) buckets are in use; near buckets are almost empty).
2. **Iterative lookup.** Implement the lookup both ways: discv4 style (ask a node for the k closest nodes to a target
   ID) and discv5 style (ask a node for nodes at given log-distances from ITSELF; the asker computes which distances to
   request). Measure for each N: number of query rounds, number of FINDNODE messages, share of lookups that find the
   true k closest nodes. Sweep k in {4, 8, 16, 32} and alpha in {1, 3, 6}; include node churn (a share of table entries
   are dead and time out).
3. **Sybil and eclipse.** (a) An attacker controls a fraction f of all node IDs chosen at random: what share of lookup
   results and of a victim's table is attacker-controlled? (b) The attacker instead generates IDs close to a victim
   (cheap: IDs are hashes of public keys the attacker can mine): how many attacker IDs are needed to fill the victim's
   nearest buckets, and what share of the victim's outgoing connection candidates (random lookups, as Ethereum clients
   do for peer selection) are attacker nodes? (c) Show the effect of the countermeasures that Ethereum clients adopted
   after the 2018 eclipse-attack papers, in simplified form: limits on nodes per IP subnet per bucket and per table, not
   evicting live old nodes, and seeding from several lookups to random targets. Model IP addresses simply (the attacker
   has few /24 subnets, honest nodes are spread). If `sources/notes/el-networking.md` or
   `sources/notes/p2p-foundations-attacks-alternatives.md` exist, read their eclipse-attack sections first so the
   countermeasures match what clients really did.
4. A tiny **walk-through mode**: for a 6-bit ID space and about 20 nodes, print one lookup step by step in readable text
   (who is asked, what they answer, how the candidate list changes), suitable for copying into the book as a worked
   example.

## Deliver

Code, self-tests, and the README with real result tables and precise plain-English interpretation.
