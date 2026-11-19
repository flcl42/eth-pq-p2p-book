---
title: PQ Networking
tags: Networking, PQ
description: View the slide with "Slide Mode".
---

# PQ Networking

Kamil Salakhiev 
=

---

<style>
.two-column-layout {
  column-count: 2; /* Set column number */
  column-gap: 20px;
  max-width: 100%;
  overflow: hidden;
}

/* Media query for mobile devices */
@media (max-width: 768px) {
  .two-column-layout {
    column-count: 1; /* Switch to single column on small screens */
    column-gap: 0;   /* Optional: Set gap to 0 for single column */
  }
}

.markdown-body, .ui-infobar {
    max-width: unset !important;
}

.two-column-layout ul, 
.two-column-layout ol {
  margin: 0;
  padding-left: 20px;
}

.two-column-layout strong {
  font-weight: bold;
}

.two-column-layout em {
  font-style: italic;
}
    
.two-column-layout h1,
.two-column-layout h2,
.two-column-layout h3,
.two-column-layout h4,
.two-column-layout h5,
.two-column-layout h6 {
    margin-top: 0;    
}
</style>

## Assumptions — topology


<div style="display:flex;gap:45px;align-items:center;text-align:left;">
<div style="flex:1;min-width:0;">
<div style="font-size:70px;line-height:1.1;font-weight:600;">131,072</div>
<div style="font-size:26px;margin:12px 0 26px;">validators voting every slot (2¹⁷)</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:24px 18px;">
<div style="border-top:1px solid #93a1a1;padding-top:12px;"><div style="font-size:36px;font-weight:600;white-space:nowrap;">64?</div><div style="font-size:24px;line-height:1.35;margin-top:8px;">committees</div></div>
<div style="border-top:1px solid #93a1a1;padding-top:12px;"><div style="font-size:36px;font-weight:600;white-space:nowrap;">1,024–4,096</div><div style="font-size:24px;line-height:1.35;margin-top:8px;">committee size</div></div>
</div>
</div>
<div style="flex:1;min-width:0;">
<div style="display:grid;grid-template-columns:1fr 45px 1fr;gap:20px 8px;align-items:center;text-align:center;font-size:25px;">
<div style="font-size:23px;">Committees</div><div></div><div style="font-size:23px;">Subnets</div>
<div style="border:2px solid #93a1a1;padding:18px 5px;">Committee 1</div><div style="font-size:36px;">→</div><div style="border:2px solid #93a1a1;padding:18px 5px;">Subnet 1</div>
<div style="border:2px solid #93a1a1;padding:18px 5px;">Committee 2</div><div style="font-size:36px;">→</div><div style="border:2px solid #93a1a1;padding:18px 5px;">Subnet 2</div>
<div style="border:2px solid #93a1a1;padding:18px 5px;">Committee …</div><div style="font-size:36px;">→</div><div style="border:2px solid #93a1a1;padding:18px 5px;">Subnet …</div>
</div>
</div>
</div>

---

## Assumptions — sizes & rates

<div style="font-size:28px;margin:0 0 30px;">Message sizes and aggregation performance.</div>
<div style="display:flex;gap:70px;text-align:left;align-items:flex-start;">
<div style="flex:1;">
<div style="border-bottom:1px solid #93a1a1;padding:18px 0;"><div style="font-size:48px;font-weight:600;line-height:1.2;">~1 MTU</div><div style="font-size:26px;margin-top:12px;">signature size</div></div>
<div style="border-bottom:1px solid #93a1a1;padding:18px 0;"><div style="font-size:48px;font-weight:600;line-height:1.2;">~250 KB</div><div style="font-size:26px;margin-top:12px;">aggregation size</div></div>
<div style="border-bottom:1px solid #93a1a1;padding:18px 0;"><div style="font-size:48px;font-weight:600;line-height:1.2;">1,000 <span style="font-size:30px;">sigs / s</span></div><div style="font-size:26px;margin-top:12px;">signature aggregation rate</div></div>
</div>
<div style="flex:1.2;">
<div style="font-size:34px;font-weight:600;margin:16px 0 14px;">Proof aggregation</div>
<table style="width:100%;font-size:30px;border-collapse:collapse;"><thead><tr><th style="font-size:24px;font-weight:400;padding:14px 0;">Merge</th><th style="font-size:24px;font-weight:400;padding:14px 0;">Time</th></tr></thead><tbody>
<tr><td style="padding:17px 0;border-bottom:1px solid #93a1a1;">2 → 1</td><td style="padding:17px 0;border-bottom:1px solid #93a1a1;">0.3 s<div style="height:7px;background:#657b83;width:25%;margin-top:12px;"></div></td></tr>
<tr><td style="padding:17px 0;border-bottom:1px solid #93a1a1;">4 → 1</td><td style="padding:17px 0;border-bottom:1px solid #93a1a1;">0.6 s<div style="height:7px;background:#657b83;width:50%;margin-top:12px;"></div></td></tr>
<tr><td style="padding:17px 0;border-bottom:1px solid #93a1a1;">8 → 1</td><td style="padding:17px 0;border-bottom:1px solid #93a1a1;">1.2 s<div style="height:7px;background:#657b83;width:100%;margin-top:12px;"></div></td></tr>
</tbody></table>
</div>
</div>


---

## Pipeline

<div style="display:flex;align-items:stretch;gap:10px;text-align:left;margin-top:55px;">
<div style="flex:1;min-width:0;border-top:3px solid #657b83;padding:20px 8px;">
<div style="font-size:24px;color:#657b83;margin-bottom:24px;">01</div>
<h3 style="font-family:inherit;font-size:28px;text-transform:none;word-break:normal;overflow-wrap:normal;letter-spacing:-0.5px;min-height:105px;line-height:1.25;margin:0 0 24px;">Attestations<br>broadcast</h3>
<p style="font-size:26px;line-height:1.4;min-height:110px;margin:0 0 18px;"><strong>Attestation data + XMSS signatures</strong></p>
<p style="font-size:26px;line-height:1.4;margin:0;">Validators gossip within their committee subnet.</p>
</div>
<div style="display:flex;align-items:center;font-size:42px;color:#657b83;">→</div>
<div style="flex:1;min-width:0;border-top:3px solid #657b83;padding:20px 8px;">
<div style="font-size:24px;color:#657b83;margin-bottom:24px;">02</div>
<h3 style="font-family:inherit;font-size:28px;text-transform:none;word-break:normal;overflow-wrap:normal;letter-spacing:-0.5px;min-height:105px;line-height:1.25;margin:0 0 24px;">Signature proofs<br>broadcast</h3>
<p style="font-size:26px;line-height:1.4;min-height:110px;margin:0 0 18px;"><strong>Signature aggregators</strong></p>
<p style="font-size:26px;line-height:1.4;margin:0;">Produce proofs and advertise to the bottom tree layer.</p>
</div>
<div style="display:flex;align-items:center;font-size:42px;color:#657b83;">→</div>
<div style="flex:1;min-width:0;border-top:3px solid #657b83;padding:20px 8px;">
<div style="font-size:24px;color:#657b83;margin-bottom:24px;">03</div>
<h3 style="font-family:inherit;font-size:28px;text-transform:none;word-break:normal;overflow-wrap:normal;letter-spacing:-0.5px;min-height:105px;line-height:1.25;margin:0 0 24px;">Recursive proofs<br>broadcast</h3>
<p style="font-size:26px;line-height:1.4;min-height:110px;margin:0 0 18px;"><strong>Proof aggregator groups</strong></p>
<p style="font-size:26px;line-height:1.4;margin:0;">Merge proofs and pass results up the aggregation tree.</p>
</div>
<div style="display:flex;align-items:center;font-size:42px;color:#657b83;">→</div>
<div style="flex:1;min-width:0;border-top:3px solid #657b83;padding:20px 8px;">
<div style="font-size:24px;color:#657b83;margin-bottom:24px;">04</div>
<h3 style="font-family:inherit;font-size:28px;text-transform:none;word-break:normal;overflow-wrap:normal;letter-spacing:-0.5px;min-height:105px;line-height:1.25;margin:0 0 24px;">Final proof<br>broadcast</h3>
<p style="font-size:26px;line-height:1.4;min-height:110px;margin:0 0 18px;"><strong>Root of the tree</strong></p>
<p style="font-size:26px;line-height:1.4;margin:0;">Produces the final aggregated proof for broadcast.</p>
</div>
</div>

---

## Attestations + QUIC streams

<ul style="font-size:30px;line-height:1.4;text-align:left;"><li style="margin-bottom:16px;"><strong>QUIC packs bytes, not messages.</strong> Application-message boundaries need not align with packet boundaries.</li><li style="margin-bottom:16px;"><strong>Smaller messages can still straddle packets.</strong> Crossing a boundary does not automatically add an RTT.</li><li style="margin-bottom:16px;"><strong>Loss stalls ordered delivery on the same stream.</strong> Missing earlier bytes delay later messages; other streams can progress.</li></ul>
<div style="font-size:23px;text-align:left;margin-top:24px;">Example: three 800 B messages → two packets with 1,200 B usable capacity</div>
<div style="display:flex;gap:28px;margin-top:16px;font-size:24px;text-align:center;">
<div style="flex:1;"><div style="display:flex;"><div style="flex:2;background:#d3e6e8;padding:18px 0;">A · 800 B</div><div style="flex:1;background:#dce0df;padding:18px 0;">B · 400 B</div></div><div style="font-size:22px;margin-top:10px;">Packet 1</div></div>
<div style="flex:1;"><div style="display:flex;"><div style="flex:1;background:#dce0df;padding:18px 0;">B · 400 B</div><div style="flex:2;background:#eadcba;padding:18px 0;">C · 800 B</div></div><div style="font-size:22px;margin-top:10px;">Packet 2</div></div>
</div>

---

## Attestations + QUIC datagrams

<ul style="font-size:28px;line-height:1.4;text-align:left;"><li style="margin-bottom:12px;"><strong>Unreliable, without stream ordering.</strong> Lost DATAGRAMs are not retransmitted by QUIC; later messages do not wait for missing stream bytes.</li><li style="margin-bottom:12px;"><strong>The complete encoded message must fit.</strong> QUIC cannot fragment a DATAGRAM; oversized messages need application handling or a fallback.</li><li style="margin-bottom:12px;"><strong>Sub-MTU signature ≠ sub-MTU attestation.</strong> Include attestation fields, framing, and IP / UDP / QUIC overhead in the budget.</li><li style="margin-bottom:12px;"><strong>Still congestion-controlled.</strong> Gossip redundancy may tolerate dropped copies; delivery and recovery need validation.</li></ul>

---

## Experiments — message size

<div style="font-size:25px;line-height:1.4;text-align:left;margin:28px 0;">1024 nodes simulation</div>
<table style="width:100%;font-size:30px;"><thead><tr><th>Message size</th><th>p50 milestone</th><th>p95 milestone</th></tr></thead><tbody><tr><td>1,500 B</td><td>991 ms</td><td>1,731 ms</td></tr><tr><td>1,400 B</td><td>945 ms</td><td>1,698 ms</td></tr></tbody></table>
<div style="font-size:30px;font-weight:600;margin-top:32px;text-align:left;">6.7% fewer bytes → 4.6% lower p50 / 1.9% lower p95</div>
<div style="font-size:24px;line-height:1.4;margin-top:24px;text-align:left;">Milestones: time until 50% / 95% of nodes each receive 90% of other nodes’ messages.<br>No observed latency cliff between these two sizes in this setup.</div>

---

## Experiments — loss

<div style="font-size:26px;line-height:1.4;margin:18px 0;text-align:left;">1,400 B messages · same setup · p95 coverage milestones (ms)</div>
<table style="width:100%;font-size:27px;"><thead><tr><th rowspan="2">Controller</th><th colspan="2">0% configured loss</th><th colspan="2">1% configured loss</th></tr><tr><th>Stream</th><th>DATAGRAM</th><th>Stream</th><th>DATAGRAM</th></tr></thead><tbody><tr><td style="padding:12px 8px;">CUBIC</td><td style="padding:12px 8px;">1,698</td><td style="padding:12px 8px;">1,593</td><td style="padding:12px 8px;">2,875</td><td style="padding:12px 8px;">2,784</td></tr><tr><td style="padding:12px 8px;">BBRv1</td><td style="padding:12px 8px;">1,732</td><td style="padding:12px 8px;">1,675</td><td style="padding:12px 8px;">1,987</td><td style="padding:12px 8px;">1,678</td></tr><tr><td style="padding:12px 8px;">BBRv3</td><td style="padding:12px 8px;">1,728</td><td style="padding:12px 8px;">1,650</td><td style="padding:12px 8px;">1,980</td><td style="padding:12px 8px;">1,660</td></tr></tbody></table>
<div style="font-size:22px;line-height:1.4;text-align:left;">p95: time until 95% of nodes each receive 90% of other nodes’ messages.</div>

---

## Proof aggregation — options

<div style="font-size:32px;text-align:left;margin:30px 0;">Who performs aggregation?</div>
<ol style="font-size:32px;line-height:1.4;text-align:left;">
<li style="margin-bottom:28px;"><strong>Builders</strong><br>Self-aggregate signatures while building blocks.</li>
<li style="margin-bottom:28px;"><strong>Aggregation rewards</strong><br>Reward the producer whose high-coverage aggregate proof is selected.</li>
<li style="margin-bottom:28px;"><strong>Permissionless aggregation</strong><br>Altruistic peers advertise aggregation capacity through ENR.</li>
</ol>

---

## Option 1: Proof aggregation — fast path

<div style="font-size:28px;text-align:left;margin-top:12px;"><strong>Who performs aggregation?</strong> One option: builders.</div>
<div style="display:flex;align-items:center;gap:18px;margin:20px 0 20px;font-size:26px;"><div style="flex:1;border:2px solid #93a1a1;padding:16px 12px;min-height:70px;display:flex;align-items:center;justify-content:center;line-height:1.3;">All subnets</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:16px 12px;min-height:70px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Builder<br>self-aggregation</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:16px 12px;min-height:70px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Proposer<br>selects bid</div></div>
<ul style="font-size:26px;line-height:1.35;text-align:left;margin-top:0;"><li style="margin-bottom:8px;">Builders subscribe to <strong>all subnets</strong> and aggregate signatures from the previous slot themselves.</li><li style="margin-bottom:8px;">Multiple instances / nodes can <strong>parallelize aggregation</strong>.</li><li style="margin-bottom:8px;">Proposed rule: prioritize next-slot bids from builders that <strong>successfully aggregated the previous slot’s signatures</strong>.</li></ul>

---

## Option 1: Proof aggregation — slow path

<div style="font-size:28px;text-align:left;margin-top:12px;">Fallback: maintain the current committee-aggregator model.</div>
<div style="display:flex;align-items:center;gap:18px;margin:20px 0 20px;font-size:26px;"><div style="flex:1;border:2px solid #93a1a1;padding:16px 12px;min-height:70px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Committee<br>aggregators</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:16px 12px;min-height:70px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Per-subnet<br>proofs</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:16px 12px;min-height:70px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Builder<br>N → 1</div></div>
<ul style="font-size:26px;line-height:1.35;text-align:left;margin-top:0;"><li style="margin-bottom:8px;"><strong>~16 aggregators per committee</strong> announce signatures to the <code style="font-size:27px;">beacon_aggregation</code> topic.</li><li style="margin-bottom:8px;">Builders request proofs per subnet and perform <strong>N → 1 aggregation</strong> (e.g. 64 → 1 in the current setup).</li><li style="margin-bottom:8px;">This path is <strong>significantly slower</strong>, but the chain continues finalizing.</li></ul>

---

## Option 1: Builder incentives

<div style="font-size:30px;text-align:left;margin-top:28px;"><strong>The incentive mismatch:</strong> MEV value vs. signature coverage.</div>
<div style="display:flex;align-items:center;gap:18px;margin:30px 0 32px;font-size:28px;"><div style="flex:1;border:2px solid #93a1a1;padding:22px 12px;min-height:80px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Maximize<br>MEV</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:22px 12px;min-height:80px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Highest-value<br>bid</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:22px 12px;min-height:80px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Proposer<br>selects bid</div></div>
<ul style="font-size:30px;line-height:1.4;text-align:left;"><li style="margin-bottom:18px;">Builders aim to create the <strong>block with the highest MEV</strong>.</li><li style="margin-bottom:18px;">Proposers select bids by value, <strong>not by the number of signatures proved</strong> in the proposed block.</li><li style="margin-bottom:18px;">Delegating aggregation to builders does not, by itself, motivate them to <strong>maximize signature coverage</strong>.</li></ul>

<!-- ---

## Option 2: Aggregation rewards

<div style="font-size:30px;text-align:left;margin-top:28px;">Alternative: reward aggregation directly.</div>
<div style="display:flex;align-items:center;gap:18px;margin:30px 0 32px;font-size:28px;"><div style="flex:1;border:2px solid #93a1a1;padding:22px 12px;min-height:80px;display:flex;align-items:center;justify-content:center;line-height:1.3;">All attestation<br>subnets</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:22px 12px;min-height:80px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Aggregators<br>produce proofs</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:22px 12px;min-height:80px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Selected proof<br>earns reward</div></div>
<ul style="font-size:28px;line-height:1.4;text-align:left;"><li style="margin-bottom:12px;">Aggregators subscribe to <strong>all attestation subnets</strong> and advertise proofs as soon as they have them.</li><li style="margin-bottom:12px;">The aim is an aggregate that <strong>proves as many previous-slot signatures as possible</strong>.</li><li style="margin-bottom:12px;">The producer receives a <strong>reward if its aggregate proof is selected</strong>.</li></ul> -->

---

## Option 2: Aggregator attribution

<div style="font-size:30px;text-align:left;margin-top:28px;">Attach the <strong>aggregator identifier</strong> to every proof.</div>
<div style="display:flex;align-items:center;gap:18px;margin:30px 0 32px;font-size:28px;"><div style="flex:1;border:2px solid #93a1a1;padding:22px 12px;min-height:80px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Each proof tagged<br>with producer ID</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:22px 12px;min-height:80px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Final proof<br>carries all IDs</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:22px 12px;min-height:80px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Reward every<br>participant</div></div>
<ul style="font-size:28px;line-height:1.4;text-align:left;"><li style="margin-bottom:12px;">Whoever produces an <strong>intermediate or final proof</strong> attaches its identifier (e.g. its <strong>Ethereum address</strong> or <strong> secret identifier of account that can claim the reward</strong>).</li><li style="margin-bottom:12px;">Identifiers are carried forward as proofs are merged, so the final proof shows <strong>who participated</strong> in producing it.</li><li style="margin-bottom:12px;">Rewards can then go to <strong>all contributing aggregators</strong>, not only the final producer.</li></ul>


---

## Option 2: Private and Public aggregation

<div style="font-size:28px;text-align:left;margin-top:12px;">Two aggregation flows, <strong>one global proof</strong> per round.</div>
<div style="display:flex;gap:28px;margin:18px 0 16px;text-align:left;">
<div style="flex:1;border:2px solid #93a1a1;padding:16px 24px;"><div style="font-size:28px;font-weight:600;border-bottom:1px solid #93a1a1;padding-bottom:8px;margin-bottom:10px;">Private aggregation</div><ul style="font-size:24px;line-height:1.35;margin:0;"><li><strong>Sophisticated</strong> aggregators</li><li>Signatures from <strong>all subnets</strong></li><li><strong>One proof</strong> covering them</li></ul></div>
<div style="flex:1;border:2px solid #93a1a1;padding:16px 24px;"><div style="font-size:28px;font-weight:600;border-bottom:1px solid #93a1a1;padding-bottom:8px;margin-bottom:10px;">Public aggregation</div><ul style="font-size:24px;line-height:1.35;margin:0;"><li><strong>Less sophisticated</strong> aggregators</li><li>Join <strong>aggregation subnets</strong></li><li>Subnets form a <strong>tree</strong></li></ul></div>
</div>
<div style="font-size:24px;text-align:left;">Both announce on the <strong>global topic</strong>; the proposer takes the proof covering the <strong>most attestations</strong>.</div>

---

## Option 2: Private aggregation

<div style="font-size:28px;text-align:left;margin-top:12px;">A <strong>sophisticated aggregator</strong> covers the whole round on its own.</div>
<div style="display:flex;align-items:center;gap:18px;margin:20px 0 20px;font-size:26px;"><div style="flex:1;border:2px solid #93a1a1;padding:16px 12px;min-height:70px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Listen to all<br>attestation subnets</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:16px 12px;min-height:70px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Aggregate into<br>one proof</div><div style="font-size:38px;">→</div><div style="flex:1;border:2px solid #93a1a1;padding:16px 12px;min-height:70px;display:flex;align-items:center;justify-content:center;line-height:1.3;">Gossip proof<br>to all subnets</div></div>
<ul style="font-size:26px;line-height:1.35;text-align:left;margin-top:0;"><li style="margin-bottom:8px;">Collects signatures from <strong>multiple attestation subnets</strong>, with no coordination with other aggregators.</li><li style="margin-bottom:8px;">Builds a <strong>single leanVM proof</strong> covering all of them, tagged with its identifier.</li><li style="margin-bottom:8px;">The proof is <strong>gossiped to all subnets</strong> and announced on the global topic for the next proposer.</li><li style="margin-bottom:8px;">Trade-off: <strong>fewest hops</strong>, but requires <strong>heavy proving hardware</strong>.</li></ul>

---

## Option 2: Public aggregation

<div style="font-size:30px;text-align:left;margin:28px 0 36px;"> Anyone can aggregate by joining one of the aggregation subnets.</div>
<div style="display:flex;gap:48px;align-items:center;text-align:left;">
<div style="flex:0.8;border:2px solid #93a1a1;padding:30px;font-family:monospace;line-height:1.8;">
<div style="font-size:25px;border-bottom:1px solid #93a1a1;padding-bottom:16px;margin-bottom:20px;">ENR · aggregation capacity</div>
<div style="font-size:32px;"><strong>sagc</strong>: &lt;count&gt;</div>
<div style="font-size:32px;"><strong>pagc</strong>: &lt;count&gt;</div>
</div>
<div style="flex:1.2;">
<div style="border-top:1px solid #93a1a1;padding:20px 0;">
<div style="font-size:30px;font-weight:600;">sagc · signature aggregation</div>
<div style="font-size:28px;line-height:1.4;margin-top:12px;">Number of subnets the peer is willing to serve as a signature aggregator.</div>
</div>
<div style="border-top:1px solid #93a1a1;padding:20px 0;">
<div style="font-size:30px;font-weight:600;">pagc · proof aggregation</div>
<div style="font-size:28px;line-height:1.4;margin-top:12px;">Number of subnets the peer is willing to serve as a proof aggregator.</div>
</div>
</div>
</div>
<div style="font-size:26px;text-align:left;line-height:1.4;margin-top:32px;">Peers advertise aggregation capabilities through ENR entries,<br>similar to <code style="font-size:25px;">cgc</code> in PeerDAS.</div>

---

## Public aggregation: Proof broadcast

<div style="font-size:28px;text-align:left;margin:24px 0 30px;">Subnets form the leaves; aggregation subnets form the rest of the tree.</div>
<div style="display:flex;gap:40px;align-items:center;">
<div style="flex:1.5;min-width:0;text-align:center;"><div style="width:200px;margin:auto;border:2px solid #93a1a1;padding:12px 4px;font-size:25px;line-height:1.25;">Aggregation<br>subnet<div style="font-size:16px;letter-spacing:8px;margin-top:8px;">● ● ●</div></div><div style="height:26px;width:0;border-left:2px solid #657b83;margin:auto;"></div><div style="width:50%;height:26px;border-top:2px solid #657b83;border-left:2px solid #657b83;border-right:2px solid #657b83;margin:auto;"></div><div style="display:flex;"><div style="width:50%;"><div style="width:84%;margin:auto;border:2px solid #93a1a1;padding:12px 4px;font-size:25px;line-height:1.25;">Aggregation<br>subnet<div style="font-size:16px;letter-spacing:8px;margin-top:8px;">● ● ●</div></div><div style="height:26px;width:0;border-left:2px solid #657b83;margin:auto;"></div><div style="width:50%;height:26px;border-top:2px solid #657b83;border-left:2px solid #657b83;border-right:2px solid #657b83;margin:auto;"></div><div style="display:flex;justify-content:space-around;"><div style="width:45%;border:2px solid #93a1a1;padding:14px 0;font-size:23px;">Subnet 1</div><div style="width:45%;border:2px solid #93a1a1;padding:14px 0;font-size:23px;">Subnet 2</div></div></div><div style="width:50%;"><div style="width:84%;margin:auto;border:2px solid #93a1a1;padding:12px 4px;font-size:25px;line-height:1.25;">Aggregation<br>subnet<div style="font-size:16px;letter-spacing:8px;margin-top:8px;">● ● ●</div></div><div style="height:26px;width:0;border-left:2px solid #657b83;margin:auto;"></div><div style="width:50%;height:26px;border-top:2px solid #657b83;border-left:2px solid #657b83;border-right:2px solid #657b83;margin:auto;"></div><div style="display:flex;justify-content:space-around;"><div style="width:45%;border:2px solid #93a1a1;padding:14px 0;font-size:23px;">Subnet …</div><div style="width:45%;border:2px solid #93a1a1;padding:14px 0;font-size:23px;">Subnet …</div></div></div></div><div style="font-size:20px;margin-top:16px;">● = proof aggregator</div></div>
<div style="flex:1;text-align:left;"><div style="border-top:1px solid #93a1a1;padding:12px 0;"><div style="font-size:25px;font-weight:600;margin-bottom:10px;">Aggregation subnets</div><div style="font-size:24px;line-height:1.35;">Groups of proof aggregators. A peer can join multiple aggregation subnets.</div></div><div style="border-top:1px solid #93a1a1;padding:12px 0;"><div style="font-size:25px;font-weight:600;margin-bottom:10px;">Leaf subnets → bottom layer</div><div style="font-size:24px;line-height:1.35;">Leaf subnet aggregators advertise proofs to the bottom aggregation layer.</div></div><div style="border-top:1px solid #93a1a1;padding:12px 0;"><div style="font-size:25px;font-weight:600;margin-bottom:10px;">Root aggregation subnet</div><div style="font-size:24px;line-height:1.35;">Combines proofs into the final aggregate.</div></div></div>
</div>

---

## Open questions

<ol style="font-size:27px;line-height:1.35;text-align:left;margin-top:20px;">
<li style="margin-bottom:16px;"><strong>Do we need an AATC</strong> (Attestation Aggregation Timeliness Committee)?<div style="font-size:21px;color:#657b83;margin-top:6px;line-height:1.3;">The AATC attests that the global proof was published in time for every potential proposer to include it in the next block. Without it, a proposer can <strong>withhold the proof and delay finality</strong>; with it, a proposer that omits the proof <strong>is slashed</strong>.</div></li>
<li style="margin-bottom:16px;">How should <strong>aggregators be incentivized</strong>?</li>
<li style="margin-bottom:16px;">How do we incentivize <strong>proposers to include the best proof</strong>: the one covering the <strong>most attestations</strong> from the <strong>most recent round</strong>?</li>
<li style="margin-bottom:16px;"><strong>Private vs public aggregation</strong>: support one flow, or both?</li>
</ol>

---

## Thanks!


