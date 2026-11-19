# #Zkboost_mock_mode

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-06

**han0110** 08:49
yeah unfortunately mock mode is not available.. Because the verify is ran in CL now and can't be skipped, so asking for mock mode in zkboost is same as asking to forge a valid proof, which is not possible if the proof system is sound.

The mock mode still exists in zkboost repo only for its own testing, in that mode it submit the same valid proof every time, so the public values will be mismatch so still invalid to CL, so I removed that from the `ethereum-package`

A mitigation is to override the guest vk with some mock guest, which takes same input/output but verifies nothing, but this still takes several dozen of seconds to prove on CPU, but GPU in this case is fast enough to produce >2 proofs in 9 seconds.

**taulepton_** 10:08
Could we add a standard for mock proofs that the CL verifier aligns with? So we can add a model on CL —zkvm-mock that instantiates a verifier that follows the mock verification standard

**han0110** 10:13
I think skipping the public values check will be the approach with minimum changes on CL side, so zkboost submit the same valid proofs for all blocks of configured zkVMs, and CL can still verify the proof with the default vk, but the public values will be mismatch. Does that sounds reasonable?

**taulepton_** 10:21
Why will be public values be mismatch? Can’t we set the standard for public values to be correct but proof data some constant reference string?

**manunlp** 10:42
It's exactly the strategy I'm implementing in Prysm right now.
There is a public value mismatch, but for the POC I only log it and I don't fail the whole verification for that.

That way, it allows CL dev to work on a POC without needing a GPU for proving.

**manunlp** 10:44
for info mock mode has been removed from the kurto ETH package. Re-adding it on my branch

**han0110** 11:09
right we can do "correct public values + mock proof", what I said is "mock public values + correct proof", I think both are easy to do in zkboost. In the former case we can mock the proof size as before btw so probably more flexible.

**han0110** 11:11
If we agree on one of the approach above, I'd also update my PR https://github.com/ethpandaops/ethereum-package/pull/1492 to bring that back.

**taulepton_** 11:17
I think current public values + custom reference string proof data makes more sense. What are others thoughts?

**taulepton_** 11:19
The public input is fundamental to block <-> public input binding and I do not think this should be mocked as it has implications across different stages of the import pipeline. In the other hand proof data is an opaque byte string and has no semantic meaning to the CL. Hence my preference to mock proof data and provide valid public input

**han0110** 11:30
Yeah this makes sense to me, so the e2e flow can be tested.

Should we just concat the public values ssz bytes with the mock proof (random bytes)? Or should we have an additional ssz container for it so it’s easier to impl? (I’d prefer the latter)

**taulepton_** 11:30
Hmm aren’t they separate fields?

**taulepton_** 11:31
I need to double check but not sure why we would need a different container type?

**han0110** 11:43
I think currently they are opaque bytes in the envelope https://github.com/eth-act/lighthouse/blob/optional-proofs/consensus/types/src/execution/execution_proof/envelope.rs#L16, and the ere lib verifies the proof and returns the public values for checking.

**taulepton_** 13:39
ok I think I understand this proposal now - are you suggesting something like `proof_data: bytes!(dummy_proof+{ssz_public_inputs})` where `dummy_proof` is the reference string and sssz_public_inputs are the proof specific inputs?

**han0110** 13:41
yes, just wondering how the `proof_data` should be like so CL can extract the `ssz_public_inputs` easily

**taulepton_** 13:47
Do you mean the proof verifier?

**han0110** 13:49
yep, the mock verifier

**taulepton_** 14:02
yep makes sense to me - I think your proposal or some constant reference string followed by the ssz encoded public inputs makes sense

**taulepton_** 14:02
I think we should standardise around that

**taulepton_** 14:03
That also allows us to send invalid proofs etc by modifying the public inputs and proof data

**han0110** 15:44
Is it possible to define an additional ssz container so the encoding is less ambiguous? for example:

```rust
#[derive(SszEncode, SszDecode)]
struct MockProof {
    pub public_values: ProgressiveList<u8>,
    pub proof: ProgressiveList<u8>,
}
```

and I'd imagine the CL will do:

```rust
fn verify_execution_proof(
    &self,
    proof_type: u8,
    proof_data: &[u8],
) -> Result<Vec<u8>> {
    let public_values = if self.mock_proof {
        if let Ok(mock_proof) = MockProof::from_ssz_bytes(proof_data) {
            // use public_values from mock proof
            mock_proof.public_values.into_inner()
        } else {
            // fallback to real proof
            self.ere_verifiers[&proof_type].verify(proof_data)?.to_vec()
        }
    } else {
        // default to real proof
        self.ere_verifiers[&proof_type].verify(proof_data)?.to_vec()
    };
    Ok(public_values)
}
```

**taulepton_** 16:20
Yes I think we can use the MockProof type. Could you explain why you think we should have both real and mock proofs in the same verifier handled. IMO I think we should have different verifiers that implement ProofEngineT trait, one for real proofs and one for mock proofs. Or do you think there’s value in being able to verify both real and mock with the mock verifier?


### 2026-10-07

**han0110** 01:02
> Or do you think there’s value in being able to verify both real and mock with the mock verifier?
Yes, I think it'd be easier to configure in `ethereum-package`, so for example I only have 1 gpu I can have 1 mock prover and 1 gpu prover configured in `zkboost`, and in CL I only need to enable the mock verifier flag, then it'd be able to verify either mock proof or real proof. Just a naive thought, no strong opinion about how to enable the mock verifier in CL (can also enable through the proof engine json).

**han0110** 07:48
Updated and released `zkboost` to send `MockProof` ([def](https://github.com/eth-act/zkboost/blob/master/crates/types/src/execution_proof.rs#L41-L47)), and also updated https://github.com/ethpandaops/ethereum-package/pull/1492 to bring back mock zkvm backend, the `.github/tests/zkboost.yaml` should be runnable without gpu now.

**taulepton_** 09:27
Very nice work. cc <@531934490826768418> we have re-introduced mock mode in zkboost using a standard for the proof_data bytes string defined by <@466102668138512394> above. Please see the Han's explanation above - it makes a lot of sense to me but also keen to hear your feedback

**taulepton_** 09:40
I'm a little caught up with speccing work but added to the backlog to add support for this pattern in eth-act/lighthouse


### 2026-10-08

**taulepton_** 19:43
<@688748669268132001> see https://github.com/eth-act/zkboost/blob/b83a23f91809dd4674327c194279229eb2a37e8d/crates/types/src/execution_proof.rs#L41-L47 and discussion above with Han


### 2026-10-09

**manunlp** 12:11
Thanks. Using it currently.

**taulepton_** 12:33
Does it work well?

