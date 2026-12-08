jtraglia | 2026-12-03 22:04:54 UTC | #1

This EIP replaces the Boneh-Lynn-Shacham (BLS) signature scheme with the eXtended Merkle Signature Scheme (XMSS) for consensus signatures. XMSS is a hash-based signature scheme that is believed to be post-quantum secure. Because XMSS has no native aggregation, scalable transparent argument of knowledge (STARK) proofs replace aggregate signatures. Before the fork, validators and builders submit their XMSS keys through EIP-8483 post-quantum material registration. At the fork, those that registered switch to their XMSS keys, and those that did not are exited.

https://eips.ethereum.org/EIPS/eip-8530

-------------------------

douglasborthwick-cry | 2026-12-03 17:18:53 UTC | #2

Question on deposits after the fork. The Rationale says that without deposit signatures anyone who sees the first deposit for a new key could front-run it, and that EIP-8205 preregistrations prevent this. In the `pq` spec, though, preregistration is still optional: `process_deposit_request` only checks a deposit when a preregistration exists, so a 1 ETH deposit with the attacker's withdrawal credentials creates the validator, and the key holder's deposit is applied as a top-up (`apply_pending_deposit`). Today the BLS deposit signature means only the key holder can do this, which is why EIP-8205 says solo stakers and exchanges "gain no benefit" from preregistering. After the fork, every staker who skips it is exposed to anyone who sees their deposit before it is included. Is preregistration meant to stay optional for new validator keys, or should a deposit for a new key without an active preregistration be rejected? I can see the cost of the second option: if such deposits were discarded the way EIP-8205 discards mismatched ones, a forgotten preregistration would lose the funds.

-------------------------

Zealynx | 2026-12-03 19:20:51 UTC | #3

In the `pq` branch (66f143e), `process_parent_execution_payload` checks `hash_tree_root(requests) == parent_bid.execution_requests_root` against the PQ `ExecutionRequests` only. `upgrade_to_pq` keeps `latest_execution_payload_bid`, so in the first PQ block that root still commits to `eip8483.ExecutionRequests`, which pq/fork.md itself says "differs from the PQ type even for identical content". So the first PQ block can't build on a full pre-fork parent, only on it as empty, and that payload drops out. The eip8483 spec handles its own boundary with a branch on `compute_epoch_at_slot(parent_bid.slot) < EIP8483_FORK_EPOCH`, pq has none.

Even with that branch back, the last pre-fork payload's requests are applied after `upgrade_to_pq` has read the registrations, and pq no longer processes 8483 registrations. A registration in that payload doesn't count and its validator is exited at the fork. The EIP says the EL system contracts are unchanged, but pq's `get_execution_requests` rejects the 8483 request types, so those queues have to stop somewhere. EIP-8483 kept the inhibitor system call for this. Is the plan to send it some slots before `PQ_FORK_EPOCH`?

-------------------------

MconnectDAO | 2026-12-04 04:29:06 UTC | #4

EIP 8530 is an important step toward quantum resistance, but Ethereum should avoid relying on one post quantum signature scheme alone. XMSS may work as a transition path, but its stateful nature and lack of native aggregation create operational challenges.

Ethereum should also evaluate stateless post quantum signature options, such as lattice based schemes, alongside STARK based aggregation. A hybrid transition period, where BLS and post quantum signatures coexist, may reduce migration risk.

Separately, protocol governance should use threshold approvals rather than a single admin key. For example, 20 of 100 approvals for routine actions, higher thresholds for upgrades, and timelocks for treasury or critical changes. This does not replace consensus signatures, but it adds a strong governance safety layer.

The main questions are: how will validators safely migrate keys, what happens to validators that fail to register, and how will the first post quantum fork block handle pre fork execution requests and registrations? @jtraglia

-------------------------

jtraglia | 2026-12-04 13:03:18 UTC | #5

Yes, after the PQ migration fork, validators/builders must preregister otherwise an attacker could front-run their initial deposit. I haven't thought much about making it mandatory. I suppose if [EIP-8365](https://eips.ethereum.org/EIPS/eip-8365) is included in a previous fork, it would be possible to create a new withdrawal to the deposit's execution address if there is a mismatch. We will think more about this.

-------------------------

jtraglia | 2026-12-04 13:05:50 UTC | #6

Thanks, we identified the same issue yesterday during a review. [This commit](https://github.com/ethereum/consensus-specs/commit/0ee8a0e2f0025047b0874dc333d20f95f58a6f15) should fix it.

-------------------------

douglasborthwick-cry | 2026-12-04 13:12:49 UTC | #7

@jtraglia thanks for the answer. A related point on pre-fork offenses. Security Considerations says slashings of messages signed before the fork are not accepted after it, and that unregistered validators become withdrawable only after a long delay, to keep their stake in the protocol long enough to coordinate a social slashing. In `compute_validators` on the `pq` branch (`ce96e033f0`), only unregistered validators get that delay: a registered validator keeps its `exit_epoch` and `withdrawable_epoch`. A validator that signs conflicting messages shortly before the fork and has registered can therefore request an exit after the fork and become withdrawable `MIN_VALIDATOR_WITHDRAWABILITY_DELAY` epochs (about 27 hours) after its exit epoch, well before the `UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY` of 2**14 epochs (about 73 days) unless the exit queue is long. Registering is open to an offender like anyone else, so the delay holds validators that did not register but not one that did. Would it make sense to give every validator the same floor, so that none becomes withdrawable before `PQ_FORK_EPOCH + UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY` unless it was already due sooner? The same floor would presumably also need to apply to partial withdrawals, since a compounding validator can withdraw its balance above 32 ETH without exiting.

-------------------------

jtraglia | 2026-12-04 13:14:35 UTC | #8

[quote="MconnectDAO, post:4, topic:30592"]
Ethereum should also evaluate stateless post quantum signature options, such as lattice based schemes, alongside STARK based aggregation.

[/quote]

No. We will not use a lattice-based signature scheme in the consensus layer. We did consider using a hybrid approach with leanSPHINCS (a stateless hash-based signature scheme) and leanXMSS (a stateful hash-based signature scheme) but leanSPHINCS aggregates (with STARK proofs) were slower to produce & larger than leanXMSS. Dealing with a stateful signature scheme will be manageable.

[quote="MconnectDAO, post:4, topic:30592"]
Separately, protocol governance should use threshold approvals rather than a single admin key.

[/quote]

I have no idea what you're talking about.

-------------------------

jtraglia | 2026-12-04 13:22:51 UTC | #9

[quote="douglasborthwick-cry, post:7, topic:30592"]
Would it make sense to give every validator the same floor, so that none becomes withdrawable before `PQ_FORK_EPOCH + UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY` unless it was already due sooner? The same floor would presumably also need to apply to partial withdrawals, since a compounding validator can withdraw its balance above 32 ETH without exiting.

[/quote]

Hmm this is an interesting idea. Maybe. Let me think more about it.

-------------------------

chugarchugarr | 2026-12-04 15:28:39 UTC | #10

Following the deposit discussion, I noticed a separate boundary in the legacy deposit migration.

In apply_pending_deposit, a legacy deposit for an unknown validator creates an immediately exited validator using the deposit’s withdrawal credentials, without verifying the deposit signature. Subsequent deposits resolving to the same derived public key are then applied as top-ups.

Immediate exit prevents the derived identity from participating in consensus, but does not independently establish the correct refund destination. Mandatory XMSS preregistration would address new validator initialization without necessarily covering this legacy path.

I think the refund handling should distinguish deposits belonging to an existing validator with established withdrawal credentials from deposits that have never established validator ownership. For the latter, refund authorization should remain deposit-specific rather than being inherited from the first refund-only record created for that key. This should also be checked against the corresponding builder deposit path and pending deposits carried across the fork.

If an explicit refund mechanism is introduced as suggested above, it could resolve both the preregistration rejection case and this legacy migration boundary without changing the proposed signing architecture.

-------------------------

Zealynx | 2026-12-04 20:05:44 UTC | #11

@jtraglia thanks, 0ee8a0e fixes the first half, the first PQ block can now build on a full pre-fork parent. The second half is still there, and the commit says why: the registrations in that payload are carried but not processed "since the upgrade has already used them". upgrade_to_pq only sees pre.validator_pq_registrations, and the last pre-fork payload's requests are applied by the first PQ block, after the upgrade ran. So a validator whose registration lands in that payload takes the legacy key, is exited at the fork and waits UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY, and a builder in the same spot becomes withdrawable.

Closing that needs the EL to stop taking registrations before the last pre-fork slot, which is the inhibitor question from #3, or the first PQ block applying a pre-fork parent's registrations to validators still on their legacy key and undoing their exit.

-------------------------

MconnectDAO | 2026-12-05 07:22:49 UTC | #12

Thanks for the clarification. I understand that leanSPHINCS was slower and produced larger STARK proofs, so leanXMSS is the preferred direction.

On governance, I meant that any privileged upgrade, parameter change, or emergency action should require threshold approval rather than relying on one administrative key. Could you clarify which governance surface you see as relevant here, if any?

-------------------------

Nicknameff | 2026-12-05 17:55:42 UTC | #13

**Contingency Planning and Slashing Recovery in the Event of a BLS Failure**

First of all, I would like to express my sincere appreciation and support for the Ethereum Foundation and core developers for responding so swiftly to emerging cryptographic threats and mobilizing their resources to accelerate the PQAI transition.

However, I believe a fundamental source of fear in the Ethereum community is the lack of a clearly articulated contingency plan should the transition take longer than expected or existing cryptography become compromised much sooner than anticipated.

**1. The loss of reliable attribution following a BLS failure**

EIP-8530 states under "Pre-Fork Offenses" that offenses remain attributable because their evidence can still be verified against historical BLS public keys.

This is reasonable under the assumption that BLS remains cryptographically secure throughout the transition.

However, what happens if this assumption fails before the transition is complete?

Once BLS signatures become forgeable, cryptographic verifiability no longer guarantees reliable attribution. An attacker could produce valid signatures on behalf of innocent validators, potentially even for past epochs.

While evidence reliably recorded before the compromise may remain trustworthy, BLS signatures alone should no longer constitute sufficient evidence of validator misconduct once their authenticity can no longer be established.

In such circumstances, penalizing innocent validators would effectively transfer the consequences of a failure in protocol-mandated cryptography to those who faithfully followed the protocol.

A failure of protocol-mandated cryptography should not be treated as validator misconduct.

**2. A socially agreed recovery cutoff and evidence standards**

Could we establish a complementary emergency recovery policy in advance?

If BLS becomes fundamentally compromised, the Ethereum community could determine a recovery cutoff through social consensus and restore all slashing losses based solely on BLS evidence that can no longer be considered reliable.

This might allow some malicious validators to escape punishment. However, I believe this is preferable to allowing innocent validators to suffer irreversible losses due to a failure of protocol-mandated cryptography.

The procedures for identifying the last trustworthy checkpoint and determining the admissibility of historical BLS evidence should also be established in advance.

Since the exact moment of a cryptographic compromise may be impossible to determine, these criteria should be agreed upon and tested before an emergency occurs, rather than improvised under crisis conditions.

**3. Utilizing existing withdrawal delays for emergency recovery**

Building on the withdrawal-delay proposal in post #7, could these delays serve not only as a mechanism for preserving accountability, but also as a safety window for protecting innocent validators?

A pre-established emergency mechanism could temporarily suspend new staking deposits, validator exits, withdrawals, and BLS-based slashing penalties while the community investigates the incident and agrees on an appropriate recovery cutoff.

Since validator balances and penalties are recorded on-chain, targeted balance restoration may be possible without a full execution-layer rollback, provided a trustworthy consensus state and legitimate withdrawal ownership can be established.

Are core developers actively considering such a consensus-layer contingency and recovery mechanism alongside EIP-8530 and the accelerated PQAI transition?

Without a credible commitment to protecting innocent stakers in this worst-case scenario, I believe even the most ambitious PQAI roadmap may not be sufficient to restore confidence.

Importantly, having comprehensive emergency response and recovery protocols designed, agreed upon, and tested before a crisis occurs would itself be a powerful way to strengthen trust in Ethereum.

Confidence comes not only from knowing that Ethereum is working to prevent a crisis, but also from knowing that it is prepared to respond and recover if prevention fails.

We need not only an accelerated transition roadmap, but also a credible, pre-established contingency and recovery plan.

-------------------------

ja7ad | 2026-12-06 05:51:30 UTC | #14

Beyond the migration and slashing issues already discussed, I have several technical questions:

1. How is XMSS one-time key reuse prevented under validator failover, backup restoration, concurrent signing, and chain reorganisations? Assigning leaves to specific slots does not inherently eliminate this risk.

2. How are consensus liveness and finality affected when native BLS aggregation is replaced by computationally intensive proof generation, particularly under heterogeneous hardware capabilities, network congestion, and Byzantine behaviour?

3. Has the combined impact of proof generation costs, fewer aggregators, and their predetermined selection been evaluated in terms of decentralisation, targeted attacks, and correlated failures?

4. What is the effective post-quantum security level of the entire construction, considering both leanXMSS security and recursive STARK soundness in the quantum random oracle model?

5. Has a joint redesign of the consensus and signature aggregation mechanisms been considered, rather than modifying the existing consensus architecture to accommodate the limitations of post-quantum signatures?

More fundamentally, is there a formal analysis demonstrating that the proposed changes preserve consensus safety and liveness under realistic computational constraints and adversarial network conditions?

-------------------------

