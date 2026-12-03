URL: https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/acdt/2026-11-30_105
Fetched: 2026-12-02 (forkcast 495d23a)

# ACDT #105, 2026-11-30 (ethereum/pm #2320) - light check

Call issue: https://github.com/ethereum/pm/issues/2320 (agenda item: 'Proposal for a unified EL/CL network specification repository [network-specs](https://github.com/fjl/network-specs/) @fjl'). No statement on EIP-8411, EIP-8334, Waggle, SEACAST or PQ vote broadcast; excerpts are about the process/forum for networking spec changes and EL PQ-tx propagation (tangential).

Transcript lines are verbatim from transcript_corrected.vtt (machine transcript; names and terms are often mis-heard). Each line is one VTT cue: `cue-start-time Speaker-label: text`. Each passage is under its own heading; lines between passages are omitted. Chat lines are verbatim from chat.txt (`time<TAB>name:<TAB>text`; multi-line messages joined with ` / `; emoji reactions omitted).

## Transcript excerpts (transcript_corrected.vtt)

### 00:31:05-00:31:57 Felix: networking iterating fast; semantic changes via proposal process

```text
00:31:05 Felix (Geth): Yeah, we can absolutely edit this in the future. I mean, for me, it's also a bit of a restart. Sorry to harm so much time on the call, but I think this is probably really important. I mean, obviously, I think that, but… so…
00:31:16 Felix (Geth): Thing is that, I feel like, in general, we're trying to move more toward a model where
00:31:23 Felix (Geth): the networking is… because now networking is iterating very fast, also, with these proposals for, like, P3 Ethereum that… I just feel like we have the opportunity here to, like, revamp the specs a little bit in the long term. Just for the start, I wanted to keep it how it is.
00:31:38 Felix (Geth): and really, like, try to fit it into this new structure that I'm proposing.
00:31:44 Felix (Geth): But at the same time, not make any semantic changes to the spec. We can absolutely make semantic changes to the networking spec as much as we want, but they should go through some kind of proposal process by opening an issue and discussing it there, and so on.
00:31:57 Felix (Geth): I just… I just don't want to bundle this with this change. I just want to make a clean transition with the existing content.
```

### 00:37:30-00:37:54 venue: networking call / ETH R&D networking channel

```text
00:37:30 Mikhail Kalinin: Yeah, what's the best venue to discuss this? Maybe a networking call?
00:37:36 danceratopz: I think… I think Felix is going to drop a question in the networking channel in ETH R&D, and then you can decide there where to call, but is… otherwise, is there a working call this week?
00:37:47 danceratopz: Maybe it's good to call it out right now. Thank you, Mikh.
00:37:50 Felix (Geth): And we will definitely find each other in call, yeah.
00:37:54 danceratopz: Oh, okay.
```

### 00:56:31-00:57:02 lightclient: segregated witness as networking choice

```text
00:56:31 lightclient: To me, the segregated witness is more of, like, a networking choice, which is why I didn't really include much of it in the actual PR.
00:56:39 lightclient: But I do think that, like, overall, going ahead and supporting segregated witness is good in terms of it gets us a little bit closer to supporting aggregation in the future, and it also opens up for a lot of optimizations on the peer-to-peer. So we can start doing things like propagating all of the transactions in a pool.
00:56:55 lightclient: As we do normally, and then propagating only the block data without the witness.
00:57:00 lightclient: And then at the…
00:57:02 lightclient: if the clients don't have the witnesses available, they can go and just fetch them for the network. So I think that that could already start giving us, like, more optimization in terms of, like, bandwidth utilization.
```

## Chat excerpts (chat.txt)

```text
00:24:52	Barnabas:	I dislike the aspect of not including CL networking here
00:25:07	Barnabas:	I’d prefer to rather move the networking of CL into this repo and away from consensus spec repo
00:25:10	Csaba:	Replying to "I dislike the aspect..." / It is not the networking that is not included
00:25:46	Csaba:	Replying to "I dislike the aspect..." / It is the way CL is using networking primitives which does not clearly belong here
00:26:19	Mikhail Kalinin:	Replying to "I’d prefer to rather..." / some of the CL networking is application specific, it's gonna be difficult to maintain it outside of the CL
00:30:53	Mikhail Kalinin:	I have some discussion points, not sure if we want to dive into it now, maybe networking call would be a better venue for that
00:35:24	Csaba:	Versioning between networking spec and consensus spec should still be coupled. There are API reqs between the two.
00:55:40	Barnabas:	how are these 4 designs compare when it comes to bandwidth usage per node?
00:56:07	Stefan Starflinger:	Replying to "how are these 4 designs compare when it comes to bandwidth usage per node?" / yeah no big diff
00:56:14	Stefan Starflinger:	Replying to "how are these 4 designs compare when it comes to bandwidth usage per node?" / signature is the biggest size
00:56:52	Justin Florentine:	Replying to "how are these 4 desi..." / they seem similar bandwidthwise, but do differ in latency
00:57:41	Stefan Starflinger:	Replying to "how are these 4 designs compare when it comes to bandwidth usage per node?" / I think thats what aggreagation is for later
01:04:05	Csaba:	It is quite important what is being hashed, because the signature does not travel, but the proofs should bind (I’m speaking of 8288)
```

## MACHINE SUMMARY (forkcast notes.json / tldr.json / key_decisions.json; machine-made, not verified, may overstate or misattribute)

- tldr.json highlights/frames_transaction_envelope [00:56:29]: Segregated witness discussed: beneficial for aggregation path and bandwidth, but adds complexity; not required for devnet-3
- tldr.json highlights/unified_networking_spec [00:19:57]: Felix (Geth) proposing unified EL+CL networking spec repo (ethereum/network-specs); merges devp2p and CL networking specs with version-based (not fork-based) organization
- tldr.json highlights/unified_networking_spec [00:32:52]: No objections to moving repo to Ethereum GitHub org; Felix to post thread in ETH R&D networking channel
- tldr.json action_items [00:33:07]: Post thread in ETH R&D networking channel; move repo to ethereum/network-specs | Felix (Geth)
- notes.json section "Unified EL/CL Network Specification Repository" [00:19:22]: Felix proposed merging EL (devp2p) and CL networking specs into a single ethereum/network-specs repo; no objections to moving it to the Ethereum GitHub org.
    - Felix (Geth) presented the prototype [network-specs](https://github.com/fjl/network-specs/) repository, merging the devp2p EL specs and CL networking specs (currently in consensus-specs p2p-interface.md).
    - Key design choices:
      - Specs are versioned sequentially rather than by fork name, enabling tracking of multiple future protocol versions in parallel.
      - CL gossip/response validation functions remain in consensus-specs; networking-specs links to them. The split: networking defines message transport, consensus-specs defines state-dependent validation.
      - Legacy spec versions are kept alongside the latest version with version-number suffixes.
    - Planned next steps: move repo to `ethereum/network-specs`, deprecate the devp2p repository, migrate issues, and make corresponding changes in consensus-specs (removing p2p-interface.md).
    - Barnabas expressed concern about not fully including CL networking; Felix clarified that application-specific CL validation logic is better maintained in consensus-specs.
    - Potuz noted the CL side historically kept P2P validation checks lax and up to implementers; the executable spec changed that dynamic. Felix agreed this can be revisited semantically after the structural migration.
    - Dustin raised concern about maintaining clear fork-based separation so clients can trivially identify which specs apply to pre-/post-fork operation.
      - Discussion deferred to async (networking channel on ETH R&D Discord or a networking call).
    - No objections raised to moving the repo into the Ethereum GitHub organization.
    - Felix will create a thread in the ETH R&D networking Discord channel for feedback.
- notes.json "Frames Design: Proof Frame vs Claims/Signature List" [00:44:01]: - Bandwidth usage across all four designs is comparable; signature size dominates.

