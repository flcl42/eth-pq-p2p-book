# Crossing the MTU Is Not the Goal

## Why do we care?

Ethereum's move toward post-quantum cryptography could grow attestation signatures from roughly 96-byte BLS signatures to around 1 KB with XMSS. Smaller signatures would save bandwidth and forwarding work. However, the goal of getting a signature "below the MTU" suggests that crossing the MTU threshold suddenly makes attestations propagate faster. 

This write-up tests that intuition at the transport level. It focuses on QUIC, which is becoming the default transport in Ethereum networking.


## Expectation: one packet instead of two

The intuitive argument is simple: a complete message just above the MTU requires two packets, while one just below it may fit in a single packet. Fewer packets can mean less overhead and less exposure to loss.

Importantly, application framing, attestation fields, QUIC headers, and UDP/IP overhead all consume space. In reality, the usable budget for the XMSS signature could be significantly smaller than the size of a single MTU.

For simplicity, in this write-up we are just focusing on the total message size, including all overhead, to see if fitting it within the MTU versus slightly exceeding it impacts propagation speed.

## Reality: QUIC packs byte streams, not individual messages

![quic-stream-scheduler](https://notes.ethereum.org/_uploads/H1eYx_pwqzl.svg)

In reality, unsent bytes accumulate in each stream's send buffer. QUIC sees a continuous byte sequence, not application-message boundaries. When it schedules a packet, it can take a slice of one stream and place it in a STREAM frame, then take a slice from a different stream and place it in a second frame. These frames share a QUIC packet carried in a UDP datagram. Adjacent messages from one stream can share the same frame.

A stream also guarantees ordered delivery. The receiver cannot release later bytes until every earlier byte on that stream has arrived. Therefore, a lost packet causes head-of-line blocking and stalls every message queued behind it on the same stream.

## DATAGRAMs

![quic-packet-scheduler](https://notes.ethereum.org/_uploads/H1AZu6v5fl.svg)

Once a message is smaller than the MTU, it can be sent as a QUIC DATAGRAM. The frame cannot be split across packets: it has to fit in the connection's usable payload. One packet may still carry several frames if they fit. QUIC neither retransmits lost DATAGRAMs nor delivers them in order, so a missing packet does not stall the messages behind it. In theory, that makes them less susceptible to head-of-line blocking which implies lower latency than a stream under loss.

Attestations are a good match: a validator needs enough of them, not every one, and gossip will often deliver a dropped copy by another path.

DATAGRAMs still share the connection's congestion control. A loss can shrink the congestion window even though the lost DATAGRAM itself is not retransmitted. This could negatively affect the propagation latency.

## Simulations

The `mtu-broadcast` simulator floods messages through Google QUICHE inside the Shadow network simulator. Each of 1,024 nodes originates one message and forwards every newly seen message to a fixed set of six peers. It is many-to-many propagation, similar to attestations protocol. The runs answer two questions: does getting a message below the MTU make it propagate faster, and once it fits, is it faster as a DATAGRAM than as bytes on a persistent stream?

QUICHE is the reference implementation of BBRv1 and BBRv3, and it also includes CUBIC, the default congestion control in current libp2p QUIC stacks. BBRv2 was skipped: v3 is a small change on top of it.

Stream mode reuses one persistent unidirectional stream per outgoing peer after warm-up. DATAGRAM mode sends one QUIC DATAGRAM per message.

> This is a QUIC transport experiment, not a complete gossipsub simulation.

Supernodes (5% of all nodes) have 1 Gbit/s links in both directions. All other nodes have 50 Mbit/s up and 50 Mbit/s down. Nodes are spread over six regions, with one-way latencies from 15 ms within a region to 250 ms from Asia to South America, plus up to 30% random variation per node pair.

The latencies below are the time from the broadcast until 50% or 95% of nodes have each received 90% of the other nodes' messages.

### Below and above the MTU

QUICHE sends QUIC packets of up to 1,452 bytes here. On its own, a 1,400-byte message fits in one packet, and a 1,500-byte message needs two. Both runs below use CUBIC, a persistent stream, and no configured loss.

| Message size | p50 | p95 |
|---:|---:|---:|
| 1,500 B | 991 ms | 1,731 ms |
| 1,400 B | 945 ms | 1,698 ms |

Shrinking the message from 1,500 to 1,400 bytes, 6.7% smaller, lowers p50 by 4.6% and p95 by 1.9%. The gain is not significant compared to the size reduction, so there is no cliff at the MTU. On a persistent stream, messages are packed back to back, so packet boundaries do not line up with messages anyway. Fewer bytes means less to send, and that is all.

What the smaller size does unlock is DATAGRAMs. The largest DATAGRAM is 1 MTUC, so a 1,500-byte message cannot be sent as one at all.

### Stream versus DATAGRAM

The rest of the runs keep the message at 1,400 bytes and compare the two modes across CUBIC, BBRv1, and BBRv3, at 0% and 1% configured loss. The goal is to answer how much performance we can squeeze from QUIC transport once message becomes below MTU.

p50 / p95, milliseconds:

| Configured loss | Mode | CUBIC | BBRv1 | BBRv3 |
|---:|---|---:|---:|---:|
| 0% | Persistent stream | 945 / 1,698 | 968 / 1,732 | 965 / 1,728 |
| 0% | DATAGRAM | 894 / 1,593 | 933 / 1,675 | 914 / 1,650 |
| 1% | Persistent stream | 1,162 / 2,875 | 1,065 / 1,987 | 1,077 / 1,980 |
| 1% | DATAGRAM | 1,075 / 2,784 | 939 / 1,678 | 922 / 1,660 |

With 0% loss, DATAGRAMs are a few percent faster than a persistent stream, but the difference is not significant. BBR congestion control also does not bring much benefit.

At 1% configured loss, the result depends on the congestion controller.

On CUBIC, loss hurts both modes. Stream p95 rises from 1,698 ms to 2,875 ms, and DATAGRAM p95 from 1,593 ms to 2,784 ms. 

CUBIC treats every loss as a sign that it is sending too fast and cuts its congestion window.

BBR does not suffer as much from packet losses. With BBR a random drop does not shrink congestion window, so BBR keeps sending.

But even with BBRv1 and BBRv3 loss still hurts the QUIC streams. A lost stream packet is still retransmitted and blocks every later message on that stream. BBRv3 stream p95 rises from 1,728 ms to 1,980 ms. 

DATAGRAMs are not retransmitted, so the tail stays flat: BBRv3 DATAGRAM p95 moves from 1,650 ms to 1,660 ms, about where it was with no configured loss.

With no configured loss, BBR was not faster than CUBIC.

## Conclusion

Smaller signatures are still worth pursuing: they reduce bandwidth and forwarding work. However, simulation results do not show a propagation cliff after crossing the MTU.

With 0% packet loss, a DATAGRAM is only a few percent faster than a persistent stream, on CUBIC and on BBR. At 1% loss, CUBIC's congestion window shrinks aggressively resulting in a larger latency: both modes land near a 2.8-second p95 (~ +1.2 seconds to the 0% loss ). 

However BBR keeps its window, and combined with DATAGRAMs, lost packets are not retransmitted. BBR DATAGRAMs basically performed under loss as good as under no loss.

Overall supporting DATAGRAMs is a reasonable optimization once messages fit in one packet and the networking stack supports BBR-like controller. This makes network more robust when networking conditions are bad.

However, in a stable network QUIC streams and default CUBIC congestion controller perform just as good as DATAGRAMs and BBR.