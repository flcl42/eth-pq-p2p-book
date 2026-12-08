leolara | 2026-11-23 11:18:08 UTC | #1

Thanks to @alexanderlhicks for inspiring this post.

In the [previous update](https://ethresear.ch/t/etheorem-update-the-complete-executable-consensus-specs-written-in-lean-4/26063) we showed the Etheorem consensus specs in Lean 4, Fulu, Gloas and Heze, passing the pyspec vectors. We write the three forks with one package, EthCLLib, which we started in June 2026. That post showed how the specs look. This one is about the framework under them: what it gives to the people who write a fork, what it gives to the people who prove things about it, and where we want to take it.

## What EthCLLib gives

**Forks as a diff.** A fork declares its parent in one line, `fork Gloas from Fulu`, and writes only what changes. With `inherit`, containers, functions and constants come from the parent. An inherited function re-elaborates inside the child fork, so its calls resolve to the child's own containers, constants and overrides. Constants live in one tier per fork. One container declaration gives the mainnet and the minimal presets, with their SSZ instances.

```lean
-- Gloas/Fork.lean: the parent, in one line
fork Gloas from Fulu

-- Gloas/Constants.lean: constants from the parent, and one of the fork's own
inherit slotsPerEpoch slotsPerHistoricalRoot epochsPerHistoricalVector
forkabbrev ptcSize : Nat := Preset.ptcSize

-- Gloas/Transition.lean: block steps that EIP-7732 leaves unchanged
inherit processRandao
inherit processEth1Data
inherit verifyBlockSignature
```

A declaration with the same name is an override. Fulu sizes the attestation bits with preset constants, and Gloas rewrites the container with a progressive bitlist:

```lean
-- Fulu
forkcontainer Attestation where
  aggregationBits : Bitlist (Const.maxValidatorsPerCommittee * Const.maxCommitteesPerSlot)
  data            : AttestationData
  signature       : BLSSignature
  committeeBits   : Bitvector Const.maxCommitteesPerSlot

-- Gloas
forkcontainer Attestation where
  aggregationBits : ProgressiveBitlist
  data            : AttestationData
  signature       : BLSSignature
  committeeBits   : Bitvector Const.maxCommitteesPerSlot
```

Every function that Gloas inherits and that reads an attestation reads the Gloas one.

**Generic spec bodies.** A spec body is generic over:

* the preset, mainnet or minimal,
* the configuration values,
* the hash function,
* the BLS and KZG backend,
* the effect monad, with its state and its errors,
* the Merkle cache of the state,
* the finite map of the fork-choice store.

Each use of the spec picks its own instances. The test runner and the proofs pick these:

| Parameter | Test runner | Proofs |
|---|---|---|
| Effect monad | `EStateM` | `StateT State (Except _)` |
| Hash function | SHA-256 over FFI | pure-Lean SHA-256, reducible in the kernel |
| Merkle cache | cached tree | uncached |
| Fork-choice map | `hashMap` | `treeMap` |
| BLS and KZG | blst and KZG over FFI | symbolic |

The proofs need instances that reduce in the Lean kernel. With the symbolic backend a signature check is assumed true, so the theorems say nothing that depends on BLS security.

The author writes `state_section` once at the top of a section. The macro opens it with the parameters, and every `forkdef` inside is generic over them:

```lean
state_section
--   variable [Preset] [HasherTag]
--   variable [Config] [CryptoBackend]
--   variable {StateTransition : Type → Type}
--   variable [Monad StateTransition]
--   variable [MonadStateOf State StateTransition]
--   variable [MonadExceptOf StateTransitionError StateTransition]
```

The instances are plain definitions. The two hashers, for example:

```lean
-- the runner: SHA-256 over FFI
@[reducible] def fastHasherTag : HasherTag := { H := Sha256, hasher := inferInstance }
-- the proofs: pure-Lean SHA-256, reducible in the kernel
@[reducible] def pureHasherTag : HasherTag := { H := Sha256Spec, hasher := inferInstance }
```

and the BLS backend of the proofs:

```lean
@[reducible] def symbolic : CryptoBackend where
  verify _ _ _                    := true
  fastAggregateVerify _ _ _       := true
  ethFastAggregateVerify _ _ _    := true
  aggregatePubkeys _              := ⟨Array.replicate 48 0⟩
  kzgVerifyCellProofBatch _ _ _ _ := true
```

**Every state transition is monadic.** Every function of the spec that reads or changes the state is a step of type `StateTransition α`, a program in a state monad with errors. This goes from `stateTransition` at the top down to each `process_*` function. The monad carries the state. So a function is the list of its steps in the pyspec order, and nobody passes the state by hand. `process_epoch` in the pyspec:

```python
def process_epoch(state: BeaconState) -> None:
    process_justification_and_finalization(state)
    process_inactivity_updates(state)
    process_rewards_and_penalties(state)
    process_registry_updates(state)
    process_slashings(state)
    process_eth1_data_reset(state)
    process_pending_deposits(state)
    process_pending_consolidations(state)
    process_effective_balance_updates(state)
    process_slashings_reset(state)
    process_randao_mixes_reset(state)
    process_historical_summaries_update(state)
    process_participation_flag_updates(state)
    process_sync_committee_updates(state)
    process_proposer_lookahead(state)
```

and in Etheorem:

```lean
forkdef processEpoch : StateTransition Unit := do
  processJustificationAndFinalization
  processInactivityUpdates
  processRewardsAndPenalties
  processRegistryUpdates
  processSlashings
  processEth1DataReset
  processPendingDeposits
  processPendingConsolidations
  processEffectiveBalanceUpdates
  processSlashingsReset
  processRandaoMixesReset
  processHistoricalSummariesUpdate
  processParticipationFlagUpdates
  processSyncCommitteeUpdates
  processProposerLookahead
```

Fork choice is a second machine with the same shape. A handler is a `StoreTransition α` over the store, and `onBlock` runs the whole state transition inside it:

```lean
forkdef onBlock (signedBlock : SignedBeaconBlock) (columns : Array DataColumnSidecar) :
    StoreTransition Unit := do
  let store ← get
  let block := signedBlock.message
  …
  assert (currentSlot ≥ block.slot)
  …
  let postState ← runNestedStateTransition parentState (stateTransition signedBlock)
  …
```

The state transition is written once and serves both machines. When it rejects inside `onBlock`, its error arrives in the store as `.transition e` and the handler rejects too.

The monad also shapes the proofs. In the proofs it is `StateT State (Except _)`, and two equations describe any run:

```lean
theorem run_bind (x : StateT σ (Except ε) α) (f : α → StateT σ (Except ε) β) (s : σ) :
    (x >>= f).run s = (x.run s) >>= fun p => (f p.1).run p.2 := rfl

theorem run_pure (a : α) (s : σ) :
    (pure a : StateT σ (Except ε) α).run s = .ok (a, s) := rfl
```

With them, the fifteen lines of `processEpoch` become a chain of fifteen equations, one per substep. A property of the epoch can then be built from properties of each substep, and a reject stops the chain where the pyspec would raise.

**Typed errors.** A rejection goes through the monad with a typed error: `assert`, `outOfBounds`, `arithmetic` and `listFull`, plus `missingKey` and `decodeFailure` on the store side. The conformance runner reads the constructor to decide if a vector expects that rejection. Two more constructors keep the scope visible. `todo` marks a branch that is not written yet, and a vector that reaches it fails the run. `outOfScope` marks a branch we decided not to model, and the runner reports it as skipped.

```lean
inductive StateTransitionError where
  | assert (descr : String)          -- a spec assertion failed
  | todo (what : String)             -- a branch not written yet, reported xfail
  | outOfScope (what : String)       -- a branch we do not model, reported skip
  | outOfBounds (idx bound : Nat)    -- an index past the end
  | arithmetic (descr : String)      -- a uint64 overflow, underflow or zero divisor
  | listFull (field : String)        -- an SSZ list over its limit
```

In a fork body, an `assert` reads like the pyspec one and rejects with `.assert`. `assertH` also returns the proposition it checked, and the next line uses it to index without a runtime check:

```lean
forkdef processVoluntaryExit (sve : SignedVoluntaryExit) : StateTransition Unit := do
  let state ← get
  let ve := sve.message
  let hb ← assertH (ve.validatorIndex.toNat < (sszGet state validators).size)
  let validator := (sszGet state validators)[ve.validatorIndex.toNat]'hb.down

  assert (isActiveValidator validator (currentEpochOf state))
  assert (hasNotInitiatedExit validator)
  assert (currentEpochOf state ≥ ve.epoch)
  assert (passedShardCommitteePeriod validator (currentEpochOf state))
  assert (getPendingBalanceToWithdraw state ve.validatorIndex == 0)
  -- signature verification and exit initiation follow
```

**Arithmetic that follows the pyspec integers.** The pyspec has two kinds of integer. `Uint64` and its subclasses (`Gwei`, `Slot`, `Epoch`...) compute each operation and raise when the result leaves `[0, 2^64)` or the divisor is zero. Python `int` comes from `len`, `range` or a literal. It is unbounded and signed. The spec text says that a transition that overflows or underflows a `uint64` is invalid.

Lean's `UInt64` and `Nat` are total by design, with modular and floored results, and the spec asks for a rejection. So EthCLLib models each pyspec kind with its own type:

| pyspec | EthCLLib | Behavior |
|---|---|---|
| `Uint64` and its subclasses | `CLUint64` | `+ - * / %` give `Checked CLUint64`, a fault outside the range or on a zero divisor |
| `int` | `CLInt` | unbounded and signed, floor division as in Python, a fault on a zero divisor |
| an exception | `Checked α` | a value or a typed fault, lifted into the transition error |

The contract is one rule. For every modeled function and every input, the Lean function rejects when the pyspec function raises, and when neither fails the results are equal. A fork body writes the same expression as the pyspec, and `←` marks where a computation can fail:

```python
reward_numerator = base_reward * weight * unslashed_participating_increments
rewards[index] += reward_numerator // (active_increments * WEIGHT_DENOMINATOR)
```

```lean
let rewardNumerator ← baseReward * weight * unslashedIncrements
let previousReward ← sszGetIdx rewards index
let rewardDelta ← rewardNumerator / (activeIncrements * Const.weightDenominator)
let updatedReward ← previousReward + rewardDelta
```

Each operation is checked on its own, as in Python. If `baseReward * weight` passes 2^64, the product fails, even when the final quotient would fit. `CLUint64` has no wrapping operators, so a fork body cannot write a wrapping addition. The other half of the rule, where to bind, we check with review and with behavior tests at the edges of the range. The upstream vectors focus on assertions, so these edge tests are our own.

For the proofs, every operator comes with laws: when it succeeds and what it returns. A theorem about a function with arithmetic states its overflow conditions as hypotheses. They are conditions of the spec itself.

The full contract, table by table, is in [SPEC_ARITHMETIC.md](https://github.com/etheorem/etheorem/blob/d370c426ce77ee95c9d18cdfa396c7a559ed936f/packages/EthCLSpecs/docs/SPEC_ARITHMETIC.md).

**Each proof tied to its function.** A theorem is stated over a fork's own declarations, with the proof instances. A `@[characterizes ...]` tag names the spec function it describes. The coverage table in the README is generated from those tags. Today it counts 19 spec functions characterized and 58 touched, of 625 in the three forks. It is early. The [proof ledger](https://github.com/etheorem/etheorem/blob/d370c426ce77ee95c9d18cdfa396c7a559ed936f/packages/EthCLSpecs/docs/PROOF_LEDGER.md) lists the next candidates. We write the proofs with AI assistance. The Lean kernel checks every theorem the same way, and `#print axioms` lists what each one rests on.

An example from Gloas. The tag links the theorem to the spec function, and the statement says when a builder can cover its bid:

```lean
@[characterizes EthCLSpecs.Gloas.canBuilderCoverBid]
theorem canBuilderCoverBid_iff [Preset] [HasherTag] :
    ∀ (state : BeaconState) (builderIndex : BuilderIndex) (bidAmount : Gwei),
      canBuilderCoverBid (pureState state) builderIndex bidAmount = true ↔
        let builderBalance := state.builders[builderIndex.toNat]!.balance
        let minBalance :=
          Gloas.Const.minDepositAmountG +
          getPendingBalanceToWithdrawForBuilder (pureState state) builderIndex
        minBalance ≤ builderBalance ∧ bidAmount ≤ builderBalance - minBalance
```

The function returns `true` exactly when the builder balance covers the minimum, the deposit amount plus what is pending to withdraw, and the bid fits in what remains.

The framework itself is elaborators and a monad. Its correctness claim is that the forks written with it pass the upstream vectors, and the framework carries no proof.

## Next: the EIP as a unit

consensus-specs develops EIPs as features, in `specs/_features/`, each one written on top of a fork before it is scheduled. In EthCLLib the unit is still the fork. Gloas is Fulu plus ePBS and EIP-8282, and Heze is Gloas plus FOCIL.

We want the same unit in Lean, with proofs attached. An EIP would be its own set of overrides and new declarations, applied on top of a fork independently of the other EIPs scheduled with it. A fork would be a list of EIPs. Then the properties of one EIP can be stated and proved on their own, before anyone decides which fork includes it.

Two problems are open. The first is proof transfer. Inheritance in EthCLLib works by symbol, so today a property proved about a function is proved again in each fork that re-elaborates it. When an EIP moves between forks, we want its proofs to move with it. The second is composition: two EIPs that override the same function, when they commute, and how to order them when they do not.

## Feedback welcome

The code is at [github.com/etheorem/etheorem](https://github.com/etheorem/etheorem). Three files document the framework: the [Spec-Authoring Model](https://github.com/etheorem/etheorem/blob/d370c426ce77ee95c9d18cdfa396c7a559ed936f/packages/EthCLSpecs/docs/SPEC_AUTHORING_MODEL.md), the [Framework Architecture](https://github.com/etheorem/etheorem/blob/d370c426ce77ee95c9d18cdfa396c7a559ed936f/packages/EthCLSpecs/docs/FRAMEWORK_ARCHITECTURE.md) and the [Specs Architecture](https://github.com/etheorem/etheorem/blob/d370c426ce77ee95c9d18cdfa396c7a559ed936f/packages/EthCLSpecs/docs/SPECS_ARCHITECTURE.md).

Two questions for the readers. If you work on an EIP, which one would you like to see written and proved as a unit first? And if you know prior work on moving proofs between versions of a spec, we would be happy to read it.

Leo Lara

-------------------------

leolara | 2026-11-24 09:01:52 UTC | #3

thanks for your feedback. What we thought is to add a mandatory `override` marker to avoid this scenario. But, we didn't do that yet, so yes, it could be more robust in this way.

We also would like to don't have to explicitly write `inherit` for each thing that from from the previous fork. Currently, there is a inherit line for each thing that is inherited.

-------------------------

