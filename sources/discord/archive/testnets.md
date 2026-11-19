# #testnets

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2019-07-22

**mratsim** 14:02
<@203220829473996800> Is that normal that we have reference to make with no Makefile in the pyspec directory? https://github.com/ethereum/eth2.0-specs/tree/v0.8.1/test_libs/pyspec#building

**mratsim** 14:03
I suppose that was superceded by setup.py

**protolambda** 14:25
<@570268431522201601> the makefile is in the root of the repo.

**protolambda** 14:30
The makefile + spec building from markdown is a bit clunky, but there for code to be always in sync with the spec. With the Go-lang executable spec, I am refactoring it to deal with different phase + precomputation + different implementation types (light/full/etc). Lots of work, and probably to verbose for the spec (doing my best to keep it elegant/minimal). Don't want be stuck with that make file + python spec code for mainnet scale testnets 🙃

**mratsim** 15:50
I just used the virtualenv way


### 2019-07-24

**mratsim** 07:09
Are the SSZ tests using actual BLS signatures now?

**protolambda** 07:21
No, because in some cases, BLS signatures may not be valid anyway. E.g. top up deposits.

**mratsim** 14:53
Can we add comment/annotation on "fake signature" when they're fake with the python yaml generator?

**protolambda** 14:53
You have the same issue as sigma prime I presume, with internal BLS representation?

**protolambda** 14:54
The thing is, deposit top up signatures are not checked. So signature does not have to be valid in all cases. But does need to propagate somehow. Not being able to handle invalid signatures could be a problem.

**mratsim** 14:58
It's not the BLS representation actually, it's the deserialization, but we will tweak it

**paulhauner** 23:56
My preference is for:
- Always provide valid BLS values for all structs except deposit
- Provide a valid and invalid BLS value for deposit

The current scenario encourages people to simply turn off BLS to parse the tests, leaving them unaware that they _should_ be able to accept an invalid deposit


### 2019-07-25

**protolambda** 00:47
there already is an `invalid_sig_top_up` case, with a valid post state.

**protolambda** 00:47
to cover exactly that

**protolambda** 00:48
the real problem is yes/no for SSZ tests I think

**paulhauner** 00:48
Yeah agreed

**paulhauner** 00:48
It's good that test is there, but we didn't know it because we had BLS turned off

**protolambda** 00:49
Ah, haha. New tests are the most interesting ones. Will try to make a diff list of them for release notes next time

**sproul** 00:50
<@361447803194441738>  We did know that test was there though, or at least I remember getting it to pass on v0.6.3, with BLS signature checking turned on

**paulhauner** 00:51
<@602753420033785856>  however we'd fail that test if we didn't use `fake_crypto`

**sproul** 00:53
No? We pass it even without `fake_crypto`, because the deposit checking code only checks the sig for new deposits, and we do that correctly: https://github.com/sigp/lighthouse/blob/b5af73d056e896c6ed8d1033c9e9cbc562cf6ec8/eth2/state_processing/src/per_block_processing.rs#L400-L408

**sproul** 00:56
^disregard the above, I'd  forgotten about this issue: https://github.com/sigp/lighthouse/issues/384

**protolambda** 01:00
I wonder if it would  be wise to change the spec to only allow zeroed signature fields for top ups. The deposit contract will be more expensive though (needs to enforce zeroes for 2nd+ deposits). And also just don't want to introduce complexity there.

**protolambda** 01:01
As an implementer, with such one-time signature thing, you may just want to define the field as a bare `bytes96`, and only convert it to a signature when you need it.

**protolambda** 01:01
<@602753420033785856> <@361447803194441738>

**protolambda** 01:01
for deposits only, that is

**paulhauner** 01:01
yeah agreed

**paulhauner** 01:01
we were planning a "MaybeInvalidSignature" or something

**paulhauner** 01:02
which is basically that, but nicely goes into/from a real sig

**protolambda** 01:02
Just 96 bytes, and parse during the non-top-up  case would work

**protolambda** 01:03
Unless your ssz somehow depends on a signature type, instead of stripping the last field

**paulhauner** 01:03
We also need to be able to parse invalid signatures for non-top-up deposits too

**protolambda** 01:04
you can just leave it in its 96 byte container then?

**paulhauner** 01:04
yeah, that's our plan

**protolambda** 01:04
cool, sounds like the fix is ready to implement. 👍


### 2019-08-15

**arnetheduck** 11:07
we're playing around with the startup, and an alternative idea (compared to https://github.com/ethereum/eth2.0-pm/issues/60#issuecomment-521593844) we're looking at is deterministic key generation from eth1 -> eth2: use a seed phrase to generate a hierarchy of eth1 keys with the index in the derivation path, then map the bits of the eth1 key to the bits of an eth2 key - this makes the process deterministic and provides a convenient mapping of keys from eth1 to eth2 so the whole process is controlled - thoughts? https://github.com/status-im/thundercloud/blob/master/start.js#L153

**carlbeek** 11:21
Interesting idea. My concern is that every client then needs to write (or find an implementation in their language for) Eth1 HD wallets while still needing to define the mapping from eth1 -> eth2 keys.  (Said mapping is basically all there is to  https://github.com/ethereum/eth2.0-pm/issues/60#issuecomment-521593844 .) Also, because there will very likely be a new HD wallet standard in Eth2  (see https://github.com/ethereum/eth2.0-specs/pull/1361 ) it seems like the wrong place to be putting effort into. I am open to suggestions though.

**arnetheduck** 13:04
not necessarily, it's a one-off tool that generates all keys and can serialize them to file or whatever, that everyone can use

**carlbeek** 13:21
Ah, I see. Yeah that would work. 👍 

I still prefer https://github.com/ethereum/eth2.0-pm/issues/60#issuecomment-521593844 on the grounds of simplicity though.

What are the benefits of using the BIP39,32,44 method <@449019668296892420> ?

**m.kalinin** 13:25
You should consider that subgroup used in eth1 (secp256k1) and subgroups built from BLS curves have different orders. It means that key created for eth1 could be an invalid key for eth2. You may apply a modulo operation to eth1 key in order to get valid eth2 key (as eth1 order is higher than for eth2) but it makes derived key modulo biased.

**carlbeek** 13:28
Yup absolutely. mod is the simplest map I can think of between the two groups. Modulo bias shouldn't be a problem for testing purposes here.

My proposal is basically:
```
privkey = int(hash(index)) % curve_order
```

Not safe but fast and simple.

**arnetheduck** 13:58
ah, nice. bipXX, not really critical except you can create different "namespaces" with the mnemonics that are easy to pass to one another. I guess an alternative is using the same method for eth1 & eht2 keys as in the ticket, and selecting the ones that are valid for both chains.


### 2019-08-16

**djrtwo** 19:48
Based on discussion in a previous issue <@550420431744794624> and I put together a doc to aid in coordinated testnet starts _without_ an eth1 chain -- https://github.com/ethereum/eth2.0-pm/tree/master/interop/mocked_start


### 2019-08-18

**arnetheduck** 18:29
nice! nit: the key format in the test vectors file is a bit weird

**djrtwo** 21:22
ah, you're right. didn't review the test format or the 10000 val pubkey/privkey output  :/
Will fix that up.


### 2019-08-19

**djrtwo** 17:05
About to merge this mocked eth1data standard. had a handful of 👍 on the prior issue. 
It's not consensus critical but allows us  to test the mechanism a bit better in production without processing new deposits
https://github.com/ethereum/eth2.0-pm/pull/72


### 2019-08-20

**bitfalls** 08:54
But if there's no option under which Eth2 will be running without Eth1, and given the various edge cases that can happen with deposits (fractional deposits which require ignoring subsequent deposit data and only increase balance of the first one, selfdestructs that deposit into the contract, overdepositing...) wouldn't it make more sense to have a primitive starter that actually _can_ track these changes and react to them from the get go rather than tack it on after the "no new deposits" start has been ironed out? A simple ganache script like the one in Thundercloud is IMO more than enough to cover all the cases, simulate delayed and fractional transactions, and more. I'm all for starting simple, but if there's no way a car will ever have rectangular wheels in production, why do unit testing for rectangular wheels at all?

**djrtwo** 22:37
There is also no option in which the interop network spec will be used in production, but we need to make compromises in our initial testing.

I know based on conversations and initial survey feedback that adding a standard mocked eth1 server to progress eth1_data and deposits in our initial testnets during September is out of the question. This small mocked standard is an effort to that eth1 data updates at all, but is not strictly required during these interop tests. We could also put junk in eth1 data votes to ensure no new data is reached. 

That said, I'd love to spec a standard for mocked eth1 chain that can provide continual fake block + deposit data. This is certainly a crucial component to be able to test this in a near production fashion.

Further down the line, I'd like to have our public eth2 testnets link to a public eth1 testnet to fully test the connection


### 2019-08-29

**arnetheduck** 12:40
did anyone implement https://github.com/ethereum/eth2.0-pm/blob/master/interop/mocked_start/keygen.py already btw?


### 2019-08-30

**paulhauner** 03:16
I just got the tests passing with Milagro <@449019668296892420>

**paulhauner** 03:18
I didn't bother parsing that YAML file, I just copy-pasta'd the values

**djrtwo** 03:18
Ah shit, I'm supposed to fix those non-standard tests
on my tomrrow list

**paulhauner** 03:19
hahah yeah that test file is indeed non-standard

**djrtwo** 03:20
yep.. 🙃

**arnetheduck** 06:00
oh nice <@361447803194441738> , got some rust code to show off? those pythonistas know nothing of bounded integers 😉

**paulhauner** 06:02
Indeed! I used BigInts to make life easier 😄

**paulhauner** 06:02
https://github.com/sigp/lighthouse/blob/9ffb6d0fe141f7919f7122f47d7b6a4c1b3a600a/eth2/utils/eth2_interop_keypairs/src/lib.rs

**paulhauner** 06:03
i wrote it a little awkardly (swapping around endianness) just to make troubleshooting easier

**mpetrunic** 08:38
Can someone help me clarify validator publishing attestation? Currently, spec says validator should produce Attestation object (https://github.com/ethereum/eth2.0-specs/blob/v0.8.3/specs/validator/0_beacon-chain-validator.md#construct-attestation) while API spec says publish attestation APi should receive IndexedAttestation https://github.com/ethereum/eth2.0-APIs/blob/master/apis/validator/beacon-node-oapi.yaml#L245

Are we suppose to, in Validator, just fetch IndexedAttestation add signature and in API implementation convert it to Attestation object?

**mratsim** 10:27
Anyone running the tests in Appveyor CI, how did you deal with the tests path hitting the default max character limits?

Say:

```
fatal: cannot create directory at 'json_tests_v0.8.3/general/phase0/bls/sign_msg/small/sign_msg_0x263dbd792f5b1be47ed85f8938c0f29586af0d3ac7b977f21c278fe1462040e3_0x0000000000000000000000000000000000000000000000000000000000000000_0x0000000000000000': Filename too long
```


### 2019-08-31

**mpetrunic** 19:20
Did anyone implement validator using this API: https://app.swaggerhub.com/apis/spble/beacon_node_api_for_validator/0.2.0#/MinimalSet/post_validator_attestation

**mpetrunic** 19:21
I was looking trough implementations and if I understand correctly, most of you receives AttestationData from beacon node and send back Attestation object

**mpetrunic** 19:21
I'm triying to implement using this API but not really sure how to convert received IndexedAttestation to Attestation in beacon node


### 2019-09-01

**paulhauner** 00:23
Yeah I don’t think IndexedAttestation is correct

**paulhauner** 00:23
I think it arose from some miscommunication that can probably be attributed to me

**paulhauner** 00:23
I’m all for replacing IndexedAttestation with Attestation

**paulhauner** 00:25
Personally, I prefer get an Attestation and send back an attestation (not using AttestationData from node to validator)

**terencechain** 00:26
Just checked our implementations, our `get` is returning `AttestationData` and `post` is accepting `Attestation`

**terencechain** 00:28
The trade off here is validator has to keep track of it's index for using `AttestationData` so it knows how to construct its aggregation bit field

**terencechain** 00:28
I'm happy with using `Attestation` both ways, I dont feel too strongly about either

**paulhauner** 00:30
Yeah I don't feel to strongly either.

I was thinking that if we had `Attestation` both ways and the validator always just added their signature to the aggregate, then the node could possibly send a pre-aggregated `Attestation` (one with some aggregation bits set to true).

**paulhauner** 00:31
I'm just not sure on the BLS specifics of sending an empty (0) signature and having the validator add on top of it

**terencechain** 00:33
Yea I agree.  Returning `Attestation` feels more scalable. We dont want validators to worry about aggregating signatures down the line 👍

**paulhauner** 00:34
I think <@535705896224030720> had it on his todo list to update that minimal validator swagger

**paulhauner** 00:34
sorry that it caught you out <@545555441518772225>

**djrtwo** 00:38
To keep the validator thin on logic and still remove the indexed dependency, the validator could send back the attestationdata, a signature, and their index. The (smarter) node could then construct the full attestation from the pieces and broadcast

**paulhauner** 00:39
Wouldn't the validator logic be even thinner if it was just `Attestation`both ways?

**djrtwo** 00:40
The validator has to know their index within the attestation.

**djrtwo** 00:40
Aah i see with the custody bit already set

**djrtwo** 00:40
I mean aggregation bit

**paulhauner** 00:40
yeah, the request for an attestation would need to specify `custody_bit`, then the node could return the `Attestation` with the bitfields already configured

**paulhauner** 00:41
It also means that the validator client (after signing) ends up with a fully-self contained attestation that could be broadcast to multiple nodes easily

**paulhauner** 00:42
`get_attestation_from_node(epoch, validator_index, custody_bit)` -- something like that

**djrtwo** 00:42
Increases size of transfer by 1024 bytes both ways in worst case (4096 validators in committee)

**djrtwo** 00:43
True. Good point

**paulhauner** 00:43
True

**paulhauner** 00:43
It's a local RPC though, 1kb is probably fine IMO

**djrtwo** 00:45
Yeah, think so too. The advantage of having fully constructed an attestation to do whatever you want with is the winning point i think

**djrtwo** 00:46
Heading to dinner. Talk soon

**terencechain** 00:46
Yea this also keeps the validator logic at a very minimal, just retrieve, sign and submit

**terencechain** 00:46
Talk to ya later!

**paulhauner** 00:46
Bon appetit!

**spble** 01:39
Yeah agreed with the above.
We chose to use `IndexedAttestation` in the RPC spec because we didn't want the validator to have to calculate the size of the committee bit fields, but in retrospect this doesn't make much sense. I am working on an update to this spec, which will include sending/receiving just an `Attestation`, rather than an `IndexedAttestation`, and this will be reflected in our implementation soon.

**mpetrunic** 05:09
I hate timezones, started and missed the party 😂 
I like sending attestation back and forth.
Would be nice in future to raise those issues as we encounter them and not just silently diverge from agreed API 😛

**spble** 05:29
Definitely. It was only a couple of days ago that we resolved this conversation ourselves, which is why we hadn't raised it yet. I will submit a PR on the eth2.0-APIs repo soon, alongisde our updated API spec.


### 2019-09-02

**paulhauner** 01:17
I'm not sure how we should hash `voting_period` here:

https://github.com/ethereum/eth2.0-pm/tree/master/interop/mocked_eth1data

perhaps it's `hash(int_to_bytes(voting_period, length=32))`?

**djrtwo** 01:49
Yeah, that'll do

**paulhauner** 06:46
thanks 🙂 pr: https://github.com/ethereum/eth2.0-pm/pull/77


### 2019-09-05

**spble** 05:26
Low priority, but just in reply to the `Attestation` vs `IndexedAttestation` discussion before, I have pushed a PR to the eth2.0-apis validator API spec that makes these changes:
https://github.com/ethereum/eth2.0-APIs/pull/4


### 2019-09-07

**prestonvanloon** 01:43
<@570268431522201601> did you find a solution for filename too long? https://discordapp.com/channels/595666850260713488/595701053161209866/616942063207972864

**prestonvanloon** 01:47
also hitting this problem

**prestonvanloon** 01:55
I filed an issue here: https://github.com/ethereum/eth2.0-spec-tests/issues/15

**terencechain** 15:24
```
go get -tags preset_minimal github.com/protolambda/zcli
# github.com/protolambda/zcli/util
go/src/github.com/protolambda/zcli/util/util.go:121:9: assignment mismatch: 2 variables but 1 values
```

**terencechain** 15:24
<@203220829473996800> ^

**terencechain** 15:25
anyone else seeing the same issue when go get znrt ?

**terencechain** 15:27
Works for Preston. Looks like it's my problem

**prestonvanloon** 15:28
`go get` works for me, didn't try the cli though
```
go version go1.12.9 linux/amd64
```

**protolambda** 15:32
<@363800010518822915> it looks like you're using zcli with an older ZSSZ version

**protolambda** 15:33
Run the go get with -u to get that updated

**terencechain** 15:33
Ah. yes. It's working now. Thank you!


### 2019-09-11

**trent_vanepps** 03:06
super amazing to see interop come to life from remote.. <@291925846556540928> I heard it mentioned the core team consulted with the Cosmos folks about a "Game of Stakes" type incentivised testnet > is that in the works and if so when will more details be released

**djrtwo** 03:25
Public and potentially incentivized testnets are beung discussed, but not set in the strategy wrt incentivized testnets. Now that things are getting closer we'll revisit it. Will share when we have our ideas layed out

**djrtwo** 03:29
Sorry that was kind of a non-answer. We're eager to get people playing with and breaking things but only beginning to enter that phase. Will keep you updated!

**trent_vanepps** 18:33
that works as a "yes, more details to come" answer for now

**trent_vanepps** 18:33
thanks!


### 2019-09-20

**arnetheduck** 03:22
https://github.com/status-im/nim-beacon-chain/blob/interop/multinet/run_prysm.sh - prysm build & launch script added, thanks <@399309815517544451> !

**arnetheduck** 06:43
https://github.com/status-im/nim-beacon-chain/blob/interop/multinet/run_lodestar.sh - lodestar added, thanks <@322222239850168331> ! this script is preliminary, it might need some minor adjustments still

**arnetheduck** 06:48
I'm not really an expert at build systems or shell scripts, so patches welcome - I'll keep tweaking the scripts, but with a `USE_MULTITAIL=1 ./run_all.sh` I can get a network up and running pretty quickly and everything with native binaries so it's easy to debug (minus lodestar, but we'll get there soon :))

**arnetheduck** 06:54
I don't have scripts for:
* artemis - one was floated, but it was pretty complex and I heard there  were improvements coming to the build process - when that has stabilized, happy to get it going (<@604062686623432740> )
* shasper - ping <@242032644232183808> 
* harmony - ping <@425572898787426305>

**jonny.derp** 06:55
I'll write one for Artemis tomorrow (if not tomorrow very, very soon) .  I don't want to burden you with a bunch of weird dependencies so lemme try to streamline it for you.

**arnetheduck** 06:55
the scripts are really meant to be an easy starting point to test with a specific client.. they conveniently print the start commands, how to setup validators etc for each client - once they've run once and built the client it's meant to be easy to launch the client from command line "manually"

**arnetheduck** 06:57
yeah. I tried to balance what's system deps and whats build deps for the client.. generally, the scripts assume basic language support installed by the package manager of your OS while more.. er.. unique build aspects are mostly covered by the scripts

**arnetheduck** 07:00
generally looking at the scripts, I think it might make sense to launch clients with ssz state instead of num_validators/genesis_time - this way a state generator can be used once, and then the state is passed to every client the same way. in the scripts I use the nimbus state gen, but any could be used really (I vaguely remember that `zcli` might have the option).

**arnetheduck** 07:02
if we want to launch from an arbitrary state, it might make sense to adjust that to include (state, block) - that should be enough to launch from non-genesis blocks as well (you can't generate the genesis block for a non-genesis state, so there's a bit of an inconvenience to bootstrap without a block)

**arnetheduck** 07:03
potentially the block could be synced from other clients, but  I have a feeling that might be messy - haven't implemented yet though, so not sure

**protolambda** 07:04
Zcli can generate interop testing keys, split key list files, and ingest them to create a genesis state with 👍

**jonny.derp** 07:14
<@449019668296892420>  I used zcli to generate a single genesis.ssz state and validator keys when running the 7 node interop script.  We have since migrated to jvm libp2p so I don't have everything working 100%, but this script essentially does what you are talking about.  It isn't 100% generic though bc of some hardcoded paths, but it might be useful to look at and adapt (or maybe not).  https://github.com/PegaSysEng/artemis/blob/a42b9b74477cdb811ee03b6c9f709ae30d716c04/scripts/interop.sh

**jonny.derp** 07:15
^ edited...had the wrong link

**jonny.derp** 07:17
to get it to work originally, I had to run all lodestar validators.  also, there might have been an issue with my nimbus config.  😜

**arnetheduck** 07:37
👍 most clients support variations of `start_validator_num, end_validator_num` or `start_validator_num,validator_count ` or custom keyfiles - every client is different here though in terms of how it loads keys and how it numbers validators (start/end vs start/number - I prefer the latter as it's unabigous in terms of open/closed range)

**arnetheduck** 07:39
no strong opinion on how it should pick which validators to run, but I guess in some distant future it'll be keyfiles. I'll check out `zcli` and how it splits up keys and see if that's easy to launch with, for now the scripts take `(start/number)` and convert to whatever the client needs

**arnetheduck** 07:40
<@604062686623432740> that's a good start, though the other scripts include instructions for cloning and building.. I like that because I can quickly look at the source in case there's something funny

**sorpaas** 07:41
We don't have script yet. Will try to get it done soon.

**m.kalinin** 07:41
<@449019668296892420> I have this script on a list. Would like to merge interop branch first and do some cleanups, it will, also, make sense to publish jvm-libp2p artefacts in order to avoid its local building. The letter thing now make sense to Artemis too 😉 

As I said before, I don't see a problem to start from any arbitrary state without a block if this state is considered as a finalized one. Actually, it would be better to implement a PoC cause I might miss something here.

**arnetheduck** 07:42
<@425572898787426305> yep - curious to hear how it goes - the problem we discussed was that we ideally want to have the full block contents of that block also, and not just header (for example to get the attestations right for fork choice)

**m.kalinin** 07:44
If this is finalized checkpoint you probably don't need to bootstrap the fork choice.

**arnetheduck** 07:46
that's a good point. if the header thing works, we can get the root and eventually download the block as well - I know that for us, it would be a bit of a mess that way because we don't really work with headers for now (only roots or full blocks, and we probably wouldn't want to implement header handling just for this reason)

**m.kalinin** 07:52
We don't work with them either. And I agree that it would be an overkill if we segregate headers only to bootstrap chain start with less data. Need to think more about headers, whether we need them segregated or not.

**arnetheduck** 07:55
notably, we've removed the header requests from the Req/Resp protocol, for similar reasons (simplicity/no real usecases identified)

**jonny.derp** 08:01
<@449019668296892420> ya understood about need install instructions.  the point of sharing it was to show how I ran the 7 clients on bare metal. it sounded like there was some overlap between what u r doing and that script I wrote. all good, disregard if it isn't helpful.

**jonny.derp** 08:02
I'll make an easy to use artemis as soon as I can


### 2019-09-23

**prestonvanloon** 23:52
<@203220829473996800> is there a flag or option to process blocks w/o signature verification?

**prestonvanloon** 23:52
in zcli


### 2019-09-24

**protolambda** 00:05
No, only state root verification. However, you can compile (or run from source) zcli with BLS disabled, add a build tag: BLS_OFF (iirc). See zrnt readme

**protolambda** 00:06
Edit: build tag is lowercase, it's in the zrnt readme


### 2019-09-25

**prestonvanloon** 03:26
so i tried this
```
go get -u -tags preset_minimal,bls_off github.com/protolambda/zcli
```

**prestonvanloon** 03:26
and i still get block transition failures
```
failed block transition to block failed_beacon_block_2879.ssz
block signature invalid
```

**prestonvanloon** 03:27
the signature isn't invalid, it's just not using the deterministic keys

**prestonvanloon** 03:31
actually, i think it fails to update / build zcli
```
➜  /tmp go get -u -tags preset_minimal -tags bls_off github.com/protolambda/zcli
package github.com/protolambda/zrnt/presets/generated: build constraints exclude all Go files in /home/preston/go/src/github.com/protolambda/zrnt/presets/generated
```

**prestonvanloon** 03:31
i am not sure if thats a warning or error or what

**prestonvanloon** 03:31
only happens when `-tags bls_off`

**protolambda** 03:32
It shouldn't give any invalid sig errors when BLS is off. Are you sure it replaced the previous installation? Otherwise just run from source (git clone, then "go run -tags preset_minimal,bls_off . sub_command blablabla")

**prestonvanloon** 03:32
i am not sure

**prestonvanloon** 03:33
i deleted zcli and then ran that command above and it appears not to have created the binary

**protolambda** 03:33
When no preset is specified it can't find a preset file in the presets package, and you get that error

**prestonvanloon** 03:34
trying from source

**prestonvanloon** 03:35
```
➜  zcli git:(master) go run -tags preset_minimal -tags bls_off transition blocks --pre /tmp/beacon_state_2876.ssz --post /dev/null /tmp/failed_beacon_block_2879.ssz
package transition: unknown import path "transition": cannot find module providing package transition
```

**protolambda** 03:35
No, fix the tags format. Not two times

**prestonvanloon** 03:35
```
go run -tags preset_minimal,bls_off transition blocks --pre /tmp/beacon_state_2876.ssz --post /dev/null /tmp/failed_beacon_block_2879.ssz
cmd/go: -tags space-separated list contains comma
```

**protolambda** 03:36
Space separated

**prestonvanloon** 03:36
when i do `-tags "preset_minimal bls_off"` same result as bove about the package transition

**prestonvanloon** 03:36
```
➜  zcli git:(master) go run -tags "preset_minimal bls_off" transition blocks --pre /tmp/beacon_state_2876.ssz --post /dev/null /tmp/failed_beacon_block_2879.ssz
package transition: unknown import path "transition": cannot find module providing package transition
```

**protolambda** 03:37
See my command, add a dot to run the package in your working dir

**prestonvanloon** 03:37
ah

**prestonvanloon** 03:37
the elusive dot

**prestonvanloon** 03:37
ty

**prestonvanloon** 03:37
working now

**protolambda** 03:38
<a:shuffleparrot:393575966972313600>


### 2019-09-30

**arnetheduck** 19:32
a bit of multinet updates: we've got prysmatic building and connecting fine, and I think sharing blocks - but still no finalization. I haven't had time to investigate. I'm also getting really close with lodestar. lighthouse and trinity are both finalizating nicely. 🎊

**arnetheduck** 19:34
in case anyone wants to compare ssz notes, we've got `ncli` here: https://github.com/status-im/nim-beacon-chain/tree/interop/ncli - there's a little readme to get it built and running - it's very easy. I have to say, the code to run a state transition, cli and all, is pretty neat: https://github.com/status-im/nim-beacon-chain/blob/interop/ncli/ncli_transition.nim 🙂


### 2019-10-01

**protolambda** 02:31
<@449019668296892420> Oh wow, ncli almost writes itself, nice design 👍


### 2019-10-02

**arnetheduck** 04:38
re https://github.com/ethereum/eth2.0-metrics/blob/master/metrics.md#interop-metrics - does anyone have a graphana dashboard you'd be willing to export as a starting point that covers these metrics?

**paulhauner** 04:38
sorry, ours still isn't at the standard

**gregthegreek** 04:39
lol i just opened an issue for this on our repo...

**gregthegreek** 04:39
I'm working towards one right now

**m.kalinin** 08:23
We have partial implementation of those metrics and node exposes endpoint to read them. But we didn't experiment with grafana that much yet.


### 2019-10-07

**jonny.derp** 21:56
<@449019668296892420> should i be working with Nimbus. master branch when testing my run_artemis script?


### 2019-10-08

**bada06317** 03:51
[attachment: unknown.png]

**bada06317** 03:52
root$ make testnet0
Building: p2pd
nim c -d:release --lineTrace:on -d:chronicles_log_level=DEBUG -d:const_preset=minimal -d:network_type=rlpx -d:SECONDS_PER_SLOT=30 -d:SHARD_COUNT=16 -d:SLOTS_PER_EPOCH=16 -d:DEFAULT_NETWORK=testnet0  --verbosity:0 --hints:off --warnings:off -d:usePcreHeader --passL:"-lpcre" -o:build/testnet0_node beacon_chain/beacon_node
../vendor/nim-eth/eth/p2p/rlpx.nim(776, 13) template/generic instantiation from here
../vendor/nim-eth/eth/p2p/rlpx.nim(696, 62) template/generic instantiation from here
../vendor/nim-eth/eth/p2p/rlpx.nim(668, 22) Error: attempting to call undeclared routine: 'reason='
Makefile:74: recipe for target 'testnet0' failed
make: *** [testnet0] Error 1

**protolambda** 09:03
<@456226577798135808> <@570268431522201601>

**arnetheduck** 13:58
<@604062686623432740> nah, go with the `interop` branch - `testnet0` is our legacy devp2p testnet which is no longer maintained, so you want to clone the repo, then run `make`, then run `cd multinet; ./make_genesis.sh; ./run_nimbus.sh`. we'll be rebooting `testnet0` into a slightly more long-running testnet shortly

**arnetheduck** 13:58
the best instructions are in https://github.com/status-im/nim-beacon-chain/tree/interop/multinet

**arnetheduck** 13:58
(for run_artemis script)

**jonny.derp** 13:59
<@449019668296892420> ah ok thanks.  I was on master.  things seemed to work OK, but I will switch to Interop. thanks my dude. have fun in osaka

**arnetheduck** 14:01
yeah, there's a signature bug on master though which would leave you with a different genesis state tree root - you don't want to be debugging that 😉

**jonny.derp** 14:03
lol OK cool.  thanks again


### 2019-10-16

**trent_vanepps** 17:19
near protocol is starting an incentivised testnet

https://nearprotocol.com/stakewars/

**prestonvanloon** 18:11
cool, signed up 😂

**trent_vanepps** 19:15
will hopefully be informative


### 2019-10-23

**mratsim** 13:12
Congrats 😛 <@399309815517544451> <@498009160982724610> https://www.trustnodes.com/2019/10/23/ethereum-2-0-dev-says-will-attempt-cross-client-testnet-this-week

**prestonvanloon** 13:13
Lol

**prestonvanloon** 13:13
Yay

**agemanning** 13:22
Haha, my quote seems to be taken out of context

**gregthegreek** 13:23
Rumor has it stable phase 0 tomorrow!!

**prestonvanloon** 13:24
Mainnet tmrw

**agemanning** 13:25
Well, looks like we have to testnet now Preston...

**prestonvanloon** 13:25
I think it will work

**prestonvanloon** 13:26
Optimistic

**agemanning** 13:26
No doubt, mainnet ready tomorrow :).

**agemanning** 13:26
I'll reach out when im back home, fly back tomorrow :)

**prestonvanloon** 13:27
Ok great!

**gregthegreek** 13:27
Wait deposit contract is live !?!

**prestonvanloon** 13:27
No man

**prestonvanloon** 13:27
It’s on Goerli

**djrtwo** 13:27
eth2 call in ~24.5 hours

**agemanning** 13:28
I'll be on a plane :(

**arnetheduck** 19:05
I suspect we'll have lots of deposit contracts live soon 🙂

**mpetrunic** 19:07
What about faucets? Isn't it a bit insecure to hand out 32 ethers? Should we do some faucet that will pay for deposit if you give him tx data?

**jgm** 20:25
I'm thinking that it may be better to bring up another POA-type Ethereum test network just for handling deposit data; no worries about distributing Ether as the network can be shut down afterwards.

There are a few other options that could be considered if people wnat to stay on Goerli, but they depend on how much people care about allowing multiple deposits to take place easily.

**terencechain** 21:19
<@545555441518772225> we have a facet running on Goerli, anyone can request 3.2GoETH from our test net participate page

**terencechain** 21:19
Another thing to point out is we are using a demo testnet config that lowers deposit requirement and increases ejection threshold. The Eth1 follow distance is set to 16 from 1024

**mpetrunic** 21:20
<@363800010518822915> I know 🙂 But eventually, I think,  stable testnet should mimick mainnet params instead of custom configuration, right?

**terencechain** 21:22
Yea I agree. Those configs make it easier to bootstrap initially but we should move towards mainnet configs

**terencechain** 21:22
Luckily it's really easy to change them

**terencechain** 21:22
Happy to hear what others think


### 2019-10-24

**paulhauner** 23:47
PSA: uncovered test case causing some interop issues

https://github.com/ethereum/eth2.0-specs/issues/1445

**gregthegreek** 23:49
I mean as I said before I have access to a substantial amount of goërli

**gregthegreek** 23:50
We could just spin a new goërli though


### 2019-10-25

**zahary.** 06:40
<@363800010518822915>, you've mentioned that you are already applying the upcoming spec simplifications (crosslinks removal, etc). Would we need to do that as well in order to join one of your testnets?

**terencechain** 14:44
<@553610810652622860> nope you dont, the work is on an experimental branch and it's not going to be applied to the testnet until a formal release (0.8.5?)

**zahary.** 14:50
ok, thanks. how about the 0.8.4 network spec? do you guys already have the chunked responses for the sync requests?

**terencechain** 15:00
yep we should already have that in

**nishant0** 15:07
hey <@553610810652622860> we have been updated with the 0.8.4 network spec for a while, and it is currently running in our testnet.

**nishant0** 15:07
so chunked respones are fine

**terencechain** 15:10
my next set of goals  to get remove shard/crosslink and naive aggregations strategy into a staging test net so we can experiment things there as well


### 2019-10-27

**zahary.** 00:14
In the last implementers call I promised to write down some ideas regarding simplifying the initial interop tests in testnets backed by a deposit contract

I've made a PR with a proposal for this here:
https://github.com/ethereum/eth2.0-pm/pull/93

... but it would be easier to go straight for the md file here:
https://github.com/ethereum/eth2.0-pm/blob/d22b82381e284471580a7699d6e8a0175d969bf9/interop/deposit_contract_testnets/README.md

**paulhauner** 07:54
Nice <@553610810652622860>!


### 2019-11-01

**paulhauner** 01:29
Hey, we're playing around on Goerli and could use some gETH if someone can spare some?

We're at `0x5df53F6133b9AB5C3BdBD043E75eD82191F7932c`

Feel free to reach out on telegram if you want to confirm my identity 🙂

**jonny.derp** 02:15
^ <@322222239850168331>

**djrtwo** 02:26
Yeah, call the whale

**prestonvanloon** 02:38
We have some too, happy to share

**prestonvanloon** 02:38
I’ll ping on tg

**arnetheduck** 11:52
gregthewhale

**gregthegreek** 14:22
Vwoop vwoooop flying in

**gregthegreek** 14:25
How many ethers do we want

**gregthegreek** 14:25
<@361447803194441738>


### 2019-11-03

**paulhauner** 20:16
We already got loaded up, so we're good for now thanks <@322222239850168331>!

**gregthegreek** 20:47
np


### 2019-11-06

**paulhauner** 01:19
I've been doing a deep dive into eth1 linking over the past weeks and noticed several things we need to be wary of:

1. The current implementation of `get_eth1_vote` will raise an exception in the best case scenario. Basically, you can't just choose a vote using the current state; at some point you'll need access to an earlier state (see: https://github.com/ethereum/eth2.0-specs/issues/1464)
2. There's some no-op code in `get_eth1_vote`, but no actual bug related to it (see: https://github.com/ethereum/eth2.0-specs/pull/1463)
3. It's not trivial to decide what to do if eth1 data gets corrupted (see: https://github.com/ethereum/eth2.0-specs/issues/1431)
4. There's some room for interpretation around how you should choose the `new_eth1_data` and `all_eth1_data` (see "clarification" in https://github.com/ethereum/eth2.0-specs/issues/1439)

Additionally, something I've noticed but haven't raised an issue for is that for testnets, if you don't deploy your deposit contract `ETH1_FOLLOW_DISTANCE * 2` (~8hrs on mainnet spec) _before_ eth2 genesis occurs, you will face a scenario where you have to cast eth1 votes where `deposit_root` and `deposit_count` on `Eth1Data` _should_ be `None`, because the deposit contract wasn't yet deployed in those blocks. AFAIK the expected behaviour in this case is undefined because it doesn't affect mainnet (only testnets).

**gregthegreek** 04:00
I'm making a metamask plugin to allow users to sign using BLS & I'm thinking about baking in some deposit logic

**gregthegreek** 04:00
Would that even be useful for anyone

**ralexstokes** 14:56
<@361447803194441738> have you thought about shrinking `ETH1_FOLLOW_DISTANCE` on these testnets? if the testnet is trusted to not fork then should be fine -- agree this is a annoying though

**nishant0** 15:03
For our testnet thats the approach we have taken , shrinking it down from 1024 to 16 for the 
`ETH1_FOLLOW_DISTANCE` . This leads to difficulties in block proposals for the first 32 slots because
you cant get a valid ETH1Data since the contract didn't exist at that point, but after that it is fine

**nishant0** 15:09
Also for 3) I am not sure if there is a solution that doesn't require ETH 1 to utilise ETH2's finality gadget. Otherwise there is always a risk of a very large re-org potentially corrupting our deposit tree

**paulhauner** 22:32
<@539495253418180618> I agree we should shrink the `ETH1_FOLLOW_DISTANCE` for testnets. It's nice from the perspective of eth1->eth2 lag too (things happen faster).

**paulhauner** 23:08
<@476250636548308992> what do you do when the block you want to enshrine does not contain the full `Eth1Data`?

The two viable candidates I see are:

1. Vote on the `Eth1Data` at the block that deployed the deposit contract (the deposit count and root are constants, you just need the block hash).
2. Just vote random as you can possibly vote in valid `Eth1Data` if `seconds(ETH1_FOLLOW_DISTANCE) < seconds(SLOTS_PER_ETH1_VOTING_PERIOD - 1)` (this allows at least two proposers to vote on the same, valid `Eth1Data`).

(1) requires that the deposit contract deployment block is a known value (i.e., a constant), but this is useful information that makes collecting logs more efficient for the client (i.e., no need to query for logs in blocks prior to deposit contract deployment).

(1) seems a lot more stable as (2) involves a degree of crossing your fingers and hoping it works out. However, doing (2) seems significantly simpler and more consistent with https://github.com/ethereum/eth2.0-specs/issues/1431.

I'm leaning towards (2), since we're definitely not going to see this problem in mainnet and it's basically an edge-case that results from a bad testnet setup.


### 2019-11-07

**nishant0** 02:00
Yeah 1) requires knowledge of when the deposit contract was deployed, which would be a hassle since now you would have to provide both the deposit contract address and the eth1 block number/hash for any testnet . And since it will not be an issue in the mainnet,  2) makes more sense to pursue

**nishant0** 10:53
Just to clarify <@361447803194441738> 
what do you mean by a random vote ?
Would the eth1 Block hash and the deposit root be a junk 
32 byte value ?


### 2019-11-12

**terencechain** 00:40
Any particular reason to use 6s slot for minimal. Only rationale I find is faster for testing purpose.

**terencechain** 00:40
The downside of 6s slot is that's going to complicate production monitoring and we are advocating against it

**terencechain** 00:40
If there's no strong use case or reasoning, can we change it back to 12s?

**prestonvanloon** 00:41
+1 ^ would like to see a minimal testnet with the same time parameters as mainnet. Curious about the testing use case for shorter slot times in minimal conifg

**protolambda** 00:50
I think a lower test block time does help to create a safety margin. Maybe we do not need 50% margin though

**paulhauner** 04:36
<@476250636548308992>, I think all three fields might as well be random data.

**paulhauner** 04:37
(that's how we've implemented it)

**paulhauner** 04:45
basically, the objective is to _not_ form a majority

**paulhauner** 04:48
https://github.com/sigp/lighthouse/blob/f2f0c038aacc75a0325f1788bcc760301b10b1d9/beacon_node/beacon_chain/src/eth1_chain.rs#L254-L275

**nishant0** 04:51
ah k

**nishant0** 04:51
yeap that makes sense

**nishant0** 04:52
as long as each proposer has a different eth1Data we will not be able to form a majority

**paulhauner** 05:03
yep!

**prestonvanloon** 06:01
<@203220829473996800> what is a safety margin in phase 0?

**protolambda** 12:02
Meant to say that if processing is not possible  within 12s - margin, then surviving during a more stressful chain load is difficult. Also remember what Jacek said during interop: running on 99% resources (any kind) will make you, as a node, fall over and get into a death spiral with the slightest spike in workload.

**prestonvanloon** 16:27
Yes but wouldn’t that be discovered in benchmarking and tests?

**prestonvanloon** 16:28
We have some (not much) monitoring on the block / attestation rates which are affected by a change in slot times

**prestonvanloon** 16:29
I suppose it’s not that big of a change as long as we do cross client with mainnet slot times before launch

**djrtwo** 16:48
I would suggest parametrizing slot time in your monitoring tools. It is very likely that we run testnets with even shorter slot times to induce forking and other interseting behaviors on testnets. I also expect private chains and other environments to use different slot times and being able to reuse the tooling for these will be useful

**prestonvanloon** 17:01
how to parameterize yaml 🤣

**prestonvanloon** 17:01
all good, we'll figure it out


### 2019-11-13

**paulhauner** 01:51
Seeing as our testnet deposit contracts are likely to have an `owner` address for refunds, perhaps we could configure these two lines (link below) to permit `owner` to provide zero eth but still be assigned `MIN_DEPOSIT_AMOUNT` in the deposit log. That is, allow free deposits for the `owner` on testnet deposit contracts.

https://github.com/ethereum/eth2.0-specs/blob/03fb0979485a204890053ae0b5dcbbe06c7f1f5c/deposit_contract/contracts/validator_registration.v.py#L75-L76

**jgm** 07:13
<@361447803194441738> I'd be wary of making changes to the deposit function's logic. In this case, you'd have to tweak deposit data to provide a false value of Ether and that could cause knock-on problems. And if you have a drain function you can obtain the Ether back very simply anyway with a separate call so nothing is lost

**mpetrunic** 07:15
pretty sure we have enough test ether to not need refunding though 😄

**paulhauner** 07:22
To be clear, I’m only taking about testnet contracts. I certainly wouldn’t suggest this for mainnet.

It seems a trivial to change to me. There’s no actual need for the Eth to be in the contract.

**jgm** 07:27
It's useful for testing deposit tooling, though.  Leaving the `deposit()` function as will be on mainnet makes the testing more real-world, and given it's just gETH I don't see the problem of using it (and returning it if required with a drain)

**paulhauner** 07:50
I think you’re taking about real-world testing and I’m talking about edge-case testing

**paulhauner** 07:55
We already have several deposit contracts deployed that we use for testing. Making these as far-out as we can is very useful for unit testing.

**jgm** 07:57
Yeah, I'm very much thinking about the tooling and real-world usage


### 2019-11-20

**terencechain** 20:14
`TARGET_AGGREGATORS_PER_COMMITTEE` is set to 16. Can we use a lower value for minimal config?


### 2019-11-25

**paulhauner** 19:54
I've found that lowering `SECONDS_PER_DAY` is useful for reducing the lag between eth1 genesis and eth2 genesis (usually 1-2 days).

It seems so wrong, but it feels so right.

**paulhauner** 19:55
I was thinking it would be nice if this constant was dedicated to that lag instead of being generic about the seconds in a day. E.g., `MIN_GENESIS_DELAY_PERIOD` or something like that.

**paulhauner** 19:56
This way it would continue to feel so right, but wouldn't seem so wrong.

**djrtwo** 19:57
Just pretend genesis is on Jupiter
https://spaceplace.nasa.gov/days/en/

**paulhauner** 19:58
I like it! I was thinking more about 15 mins or something... perhaps there's an astroid somewhere we can target instead?

**djrtwo** 19:59
good thinking

**djrtwo** 20:00
> I was thinking it would be nice if this constant was dedicated to that lag instead of being generic about the seconds in a day. E.g., MIN_GENESIS_DELAY_PERIOD or something like that.

I agree  with this


### 2019-11-26

**paulhauner** 21:23
In my journeys I discovered that `SECONDS_PER_DAY` must be eq/gt `SECONDS_PER_ETH1_BLOCK * ETH1_FOLLOW_DISTANCE * 2` otherwise `new_eth1.data.len() > all_eth1_data.len()`. The Python impl raises an assertion in this case.


### 2019-12-05

**mratsim** 15:15
So this is what I was talking about when testing multithreaded applications: http://www.cs.umd.edu/projects/PL/multithreadedtc/overview.html

For fork choice you have a set of invariants and you interleave the inputs (SSZ attestations) in many ways (just before or just after a clock tick) and check that those invariants hold

**mratsim** 15:15
Looking into the strength reduction part I mentionned

**mratsim** 15:18
Ah yes here is the paper: https://users.soe.ucsc.edu/~cormac/papers/popl05.pdf
And the write-up is here (use Ctrl+F loom): https://tokio.rs/blog/2019-10-scheduler/, repo https://github.com/tokio-rs/loom


### 2019-12-06

**arnetheduck** 09:21
for the testnet, instead of draining the goerli eth2 deposit with an explicit call, an easy alternative we've been thinking of is simply returning the ETH to the tx origin in the registration call (so that the goeth is not lost when testnet is restarted).. anyone doing that?\

**paulhauner** 09:21
you need to get them to pull the eth back out

**paulhauner** 09:22
those things where you iterate through a list of people and send them money usually end up running out of gas

**paulhauner** 09:22
(if i'm understanding correctly)

**paulhauner** 09:23
or do you mean they get a refund immediately after they deposit?

**paulhauner** 09:26
or you can do a multi-call, queue based refund thing to avoid the gas problem

**jgm** 09:26
<@449019668296892420> it also depends on the method being used to give them the Goerli Ether.  If it's through your own web UI as part of setting up the validator (a la prysm) then sending them back the funds may be less useful than being able to drain them and return them to your own contract than leave them with whomever is running the validator

**arnetheduck** 09:37
> or do you mean they get a refund immediately after they deposit?

this - the deposit call itself could be modified to return.. perhaps..

**paulhauner** 09:51
this does sound helpful

**paulhauner** 09:52
it would allow people to spam validators a little more

**protolambda** 09:57
At that point, maybe just make it cheaper/free? Or do you mean to directly forward the testnet eth to the contract creator instead?

**jgm** 10:04
<@203220829473996800> if a return of Ether is wanted then either a drain or a transfer back to sender would be preferable, in my mind, as the former does not touch `deposit()` and the latter is a one-line addition at the end of it.  Changes in the "value" of Ether sent to the deposit contract requires changes to existing code so is more likely to create a scenario where conditions in the final deployed contract do not match those in the contracts deployed for testing

**arnetheduck** 11:32
what we've done for now is add a function to get your goeth back, but it's kind of onerous to have to call that at  the end of a testnet run.. hence..


### 2019-12-09

**paulhauner** 12:53
We just pushed our public testnet docs/posts:

- Blog post: https://lighthouse.sigmaprime.io/update-19.html
- Onboarding: https://lighthouse-book.sigmaprime.io/become-a-validator.html
- Release: https://github.com/sigp/lighthouse/releases/tag/v0.1.0

It's mainnet with 16k validators, we're still working out some stalls and slow speeds in syncing, but making progress.

**arnetheduck** 14:46
congrats!

**m.kalinin** 15:13
that's amazing! will it be possible to track progress of that network via etherscan?

**raulj** 20:35
Congrats <@361447803194441738> ! Those numbers are awesome! Cant wait to interop with you guys soon


### 2019-12-10

**terencechain** 14:44
What's the status on https://github.com/ethereum/eth2.0-APIs/pull/3? Looks like the comments were addressed and can be merged

**terencechain** 14:45
I wanna create a PR to build on Paul's existing work. Mainly to propose the additional APIs Prysm has created with feedback from etherscan and bitfly

**djrtwo** 17:02
merging

**terencechain** 17:06
thank you


### 2020-01-15

**mratsim** 10:05
Regarding tests, both BLS and SSZ_generic have been removed from the suite. AFAIK BLS will be added back as integration tests. Were SSZ_generic tests being deleted instead of moved a mistake?

**djrtwo** 14:32
Those both seem like a mistake 😥
Investigation this morning


### 2020-01-16

**djrtwo** 20:17
Fix here -- https://github.com/ethereum/eth2.0-specs/pull/1575

but might make a couple more changes to have the tests reflect the new/utilized API (e.g. get rid of `AggregatePubkeys` test and add `FastAggregateVerify` tests)


### 2020-01-17

**nuclearjoker** 08:49
Where can one get 32 Goerli ETH ?

**ralexstokes** 15:48
<@322222239850168331>

**gregthegreek** 15:53
dm me address


### 2020-01-22

**arnetheduck** 15:52
relevant to previous API discussions, openrpc is being proposed for eth1: https://github.com/ethereum/EIPs/issues/1902


### 2020-01-23

**gregthegreek** 00:01
How many validators are in the prylsbs queue

**gregthegreek** 00:01
Also how fast to I get the goerli eth back?

**gregthegreek** 00:02
<@399309815517544451>

**prestonvanloon** 00:02
4259 in queue

**gregthegreek** 00:02
Hmm

**gregthegreek** 00:02
How many are we getting in per epoch?

**prestonvanloon** 00:02
i can give you the goerli eth back right away

**prestonvanloon** 00:02
4

**gregthegreek** 00:02
Ugh that's slow

**prestonvanloon** 00:02
welcome to mainnet

**gregthegreek** 00:03
I'm down to fully deploy 500k for fun

**gregthegreek** 00:03
See what happens

**gregthegreek** 00:03
Lol

**prestonvanloon** 00:03
back up the queue 9 months? lol

**gregthegreek** 00:03
How many keys can you manage per instance

**gregthegreek** 00:03
I'll take them on and off line

**prestonvanloon** 00:03
not sure, the most we have tried is about 40k

**gregthegreek** 00:04
Try and break it

**prestonvanloon** 00:07
that would be interesting, but we'd need an accelerated configuration

**prestonvanloon** 00:07
we have a few optimizations and changes we'd like to introduce before spending cycles on a large load test like 500k validators

**gregthegreek** 00:16
Lol fair

**gregthegreek** 00:17
Any amount you want to see

**gregthegreek** 00:17
I wanna test some things so this is a pretty good use case

**gregthegreek** 00:20
You asked on Twitter, hence why I'm asking

**arnetheduck** 13:01
sounds like a dos vector

**gregthegreek** 14:51
Well- time to see what i can do <@!449019668296892420>

**gregthegreek** 14:52
😉

**arnetheduck** 14:52
From you, I can believe that it'll be fun to watch 🤣

**nuclearjoker** 15:01
I dunno why this popped into my mind when reading the chat: GregTheDuck

**nuclearjoker** 15:01
Wait 500k is quite an amazing feat

**nuclearjoker** 15:04
So questions I have:
- Running discovery?
- How many IP Addresses (I figured 63k per Ip Address); because they all need to be listening on separate ports right?
- How RAM is required alone to host and maintain a single process/listening daemon. I am assuming one instance == 1 ip address.
- Will 1Gbps connection be enough?

**nuclearjoker** 15:07
Oh and since I am just on the sidelines, I can help with a tip: There are ways to get free AWS credits for much cheaper ... if you have not registred for AWS activate before: https://www.producthunt.com/ship/aws / https://www.producthunt.com/founder-club

**nuclearjoker** 15:09
63k listening daemons per Ip Address == ~8 nodes (assuming infinite RAM).

**arnetheduck** 15:17
just make it ipv6-first and we can have more nodes than atoms

**arnetheduck** 15:17
or planets or stars or whatever it was

**dryajov** 15:17
atoms

**nuclearjoker** 15:44
Haha well ports per address would stay the same on ipv6

**nuclearjoker** 15:45
But yeah hear what you are saying, multi addresses per host; curious about the node layout still :-)

**nuclearjoker** 15:48
Oh right and if you fork a parent process and handover the listening connection you'll save a ton of RAM

**gregthegreek** 16:17
I mean i have a pretty good setup on  premise

**gregthegreek** 16:18
also im probably going to run all the validator keys on one machine

**gregthegreek** 16:18
i think prysmatic can handle up to 40k validator keys

**gregthegreek** 16:18
I'll have to sink like 8gb into it but shouldn't be aproblem

**gregthegreek** 16:18
we run a variety of testnet nodes  for different chains so Ive got the bandwidth

**gregthegreek** 16:19
And to answer the main question, the one validator client will do the necesary polling fo rthe validator keys to ensure it finds the correct duties

**gregthegreek** 16:20
so 1 ip

**nuclearjoker** 16:28
👍


### 2020-01-24

**gregthegreek** 00:08
I'm creatinga  very nice utility function for deposits and participating in testnets

**gregthegreek** 00:08
If all client teams could send me their preferred key format for loading into a validator that would be aswesome

**gregthegreek** 00:09
and if you dont have a key format! Prysmatic uses a .json with the following format:
```
{
  "keys": [{
     "validator_key": "base64encoded BLS secret key",
   }, {
     "validator_key": "base64encoded BLS secret key",
   }]
}
```

**gregthegreek** 00:10
This works well, it lets you load as many keys into a validator. But if you have another methods just let me know the format and I'll add support for it

**bobcat6146** 00:28
Prysm format is pretty good

**bobcat6146** 00:29
And it is simple, all key files in one folder

**nishant0** 00:41
Small caveat, the above format is solely for testing as it makes reading keys much faster . For normal validators we are using the web3 secret storage format. 
https://github.com/ethereum/wiki/wiki/Web3-Secret-Storage-Definition

**nishant0** 00:42
We will be looking to update it to the new keystore standard soon

**jgm** 00:55
And if you want to try out the new keystore and associated standards you can use ethdo https://github.com/wealdtech/ethdo to create wallets and keys.  Having validators able to read this format would allow for interoperability between validator implementations

**gregthegreek** 01:01
<@!476250636548308992> waaait

**gregthegreek** 01:01
so are you saying i can or cannot boot up my validators with that format?

**gregthegreek** 01:01
It'll work in the testnet right?

**gregthegreek** 01:03
<@!144468805697929216> briefly reading it doesn't really have support for multiple keys

**jgm** 01:05
In what way does it not?

**jgm** 01:06
Each account is named in the format 'wallet/address', so you can create as many keys as you like in whichever wallets you like.

**jgm** 01:07
(and prysm testnet will work with that unencrypted key format for now, I'd imagine it'll stay around for a while at least)

**nishant0** 01:10
<@322222239850168331> oh it will work fine :) , just that it is only ever used for testing by us. So you can spin up multiple validators quickly with it. Just that you shouldnt ever run it with actual money behind it

**paulhauner** 01:10
We're migrating over to EIP-2335 for production. Presently we store a file for each validator that contains the ssz bytes for:

```rust
Keypair {
  secret,
  public
}
```

**gregthegreek** 01:11
<@!476250636548308992> oh lol ya

**gregthegreek** 01:11
<@!361447803194441738> cool thats what we use - Is there a fast way of attaching batch amount of keys?

**gregthegreek** 01:12
Or do i need to manually do something like `--key address,address,..,...`

**paulhauner** 01:12
We have a `~/.lighthouse/validators` that has a directory for each validator (named their public key). When the VC boots it'll just open all validators in that directory.

**gregthegreek** 01:13
dope

**paulhauner** 01:13
`lighthouse account validator new random 1337` will make 1337 random keys in that directory

**gregthegreek** 01:14
so something like
```
validators
├── v1
│   └── key
└── v2
    └── key
```

**paulhauner** 01:14
`lighthouse account validator new insecure 0 1337` will create those "deterministic" keypairs that are just based upon their validator index. That command will create all validator for the range `0..1337`.

**gregthegreek** 01:15
mm im going to be creating my own keypairs because i want to recover the 1m Goerli eth

**gregthegreek** 01:15
lol

**paulhauner** 01:15
```
validators
├── 0xa070ce5b65a96afb5e4315e8fa118a0e0eca472197f23634736851b9d7d3334874392098389889e1607ad9bc3ae194e8
│   ├── eth1_deposit_data.rlp
│   ├── voting_keypair
│   └── withdrawal_keypair
└── 0xaae1fbec9ba9798b75908f7bff7c66c2a8041be2eaba44272f349038dbcfcca16f527be1d407e3917fdd5696120c75ef
    ├── eth1_deposit_data.rlp
    ├── voting_keypair
    └── withdrawal_keypair
```

**gregthegreek** 01:16
oh interesting

**gregthegreek** 01:20
if i don't supply the deposit data will it bug out?

**gregthegreek** 01:20
I'll be doing the deposits myself

**paulhauner** 01:21
Nope, the val client doesn't care about the deposit data. Feel free to omit 🙂

**gregthegreek** 01:21
kk

**gregthegreek** 01:21
I'll have that support shortly

**gregthegreek** 01:21
merci

**protolambda** 01:22
not sure if it's too much extra work, but being able to convert from one format to the other is also valuable

**gregthegreek** 01:25
im generating the prysmatic json from the eip standard

**gregthegreek** 01:25
should be trivial

**prestonvanloon** 01:26
we can add the eip standard. AFAIK, <@!144468805697929216> already wrote a library that supports it

**gregthegreek** 01:26
tbh tho- for testing the json file is really nice

**protolambda** 01:26
cool, if you've some sort of hub model, where everything can be converted to the standard, then we can convert between the other formats too.

**gregthegreek** 01:26
10/10 design decision as long as yu don't commit the keys

**arnetheduck** 07:59
what format are the other chains using? ie since bls is getting standardised, I'd expect they'll come up with some serialization format as well? we're doing something similar to lighthouse, just dumping a bunch of files with keys in them in a folder and reading from there

**bobcat6146** 17:41
<@!203220829473996800> pls don't do key conversion. pls use same format. the reason is not extra work, the reason is running multi-client and avoid slashing.

**bobcat6146** 17:43
same format of key store is one helpful factor to avoid slashing. pls read my slashing prevention suggestion on prysm github {{4640}} https://github.com/prysmaticlabs/prysm/issues/4640

**bobcat6146** 17:44
<@!322222239850168331> <@!361447803194441738>

**gregthegreek** 17:47
I think we're talking about two different things

**protolambda** 17:47
I agree that ideally we have one standard format. That said, I am not sure how quick clients are to adopt something like that, so a basic conversion as temporary solution helps

**gregthegreek** 17:48
I'm trying to effectively "hack" lol

**gregthegreek** 17:48
but mass scale testing this format makes it really convenient for me (the prysm json format)

**jgm** 17:48
There are standards for most bits that are at least proposed; file locations and names are still pending but I've written an EIP for that just haven't published them.  But yeah, will take a while for people to converge on something


### 2020-02-04

**ralexstokes** 00:58
from scanning the above it sounds like no one is here yet -- but i'm curious if anyone has implemented this yet? https://eips.ethereum.org/EIPS/eip-2335

**prestonvanloon** 01:00
<@!539495253418180618> at the bottom of that link it has links to 3 implementations

**ralexstokes** 01:02
i'm wondering if this is how those w/ public testnets are currently handling BLS key material?

**ralexstokes** 01:02
it sounds like we are all planning to but no one has gotten there yet

**prestonvanloon** 01:02
it's not our default keystore as far as i know, we have support for from https://github.com/prysmaticlabs/prysm/pull/4687

**ralexstokes** 01:03
cool thanks

**prestonvanloon** 01:03
any time

**paulhauner** 01:03
we have it in a PR here: https://github.com/sigp/lighthouse/pull/777

**paulhauner** 01:03
our plan is to use it as default

**djrtwo** 01:04
Chainsafe implemented it -- https://github.com/ChainSafe/bls-keystore

**djrtwo** 01:04
and I think there is a rust impl floating around

**djrtwo** 01:04
ah, thanks paul

**prestonvanloon** 01:04
Likewise on the default bit. If it's not the new default for Prysm then it will eventually be. I haven't looked into it much yet

**ralexstokes** 01:05
sweet -- yeah im just trying to get a sense of how quickly we should implement it for trinity -- if its the de facto thing across all the client testnets then it makes sense to not have our stand-in

**djrtwo** 01:07
in a vacuum, it's certainly "sooner the better", but I would prioritize trinity making/joining testnets over conforming keystores if I had to pick

**paulhauner** 08:25
at the moment we just have a file that's the SSZ encoding of `(secret, public)`

**paulhauner** 08:25
does the trick for testnets

**bobcat6146** 13:56
Once key file unified, how is it going to be used? Still provide password in validator command line / store private key in a file - a big no no ? Or sign the key file with private key when key file is deployed to a device? Sign key file against CPU serial number, like Microsoft does in Windows activation, can prevent hacker steal key files and put them on another computer, lunch slashing attack.

**ralexstokes** 21:51
<@!387720149345763329> there will likely be a bunch of different strategies around protecting private keys -- using EIP 2335 standard will be helpful if we wish to write private keys to disk but you could imagine fancier setups w/ secure hardware where the exact format is less importnat

**ralexstokes** 21:52
one thing that immediately comes to mind is that if you are e.g. controlling a bunch of validators in a testnet (or really mainnet) you don't want to have to sit and enter all of the passwords for each private key individually

**bobcat6146** 22:24
<@!539495253418180618> in prysm validator, people use one password for all their key files. that is very convenient and OK for single person staking. for individual, two to three different passwords are max, otherwise crazy.

**ralexstokes** 22:26
agreed

**ralexstokes** 22:26
i guess nothing is stopping you from using a few passwords across many key files

**bobcat6146** 22:27
I can use one password for a batch, and deploy that batch into one machine, hopefully they can be activated on that machine and restricted to be used only on that machine due to CPU id bound. then i can use 2nd password, generate 2nd batch of key files, do mass deposit for 2nd batch, deploy the batch to another machine on 2nd site.

**ralexstokes** 22:27
just depends on your threat model 🙂

**bobcat6146** 22:27
right

**bobcat6146** 23:34
based on the operational procedures described above, it'd be nice to have this feature: when generating key files, able to specify a file name prefix such as "batch1_", "batch2", albeit one can rename them manually later.

**bobcat6146** 23:39
another feature is to have multiple --datadir for key files location. that way one can separate batch generated key files into different folders, such as batch1-keyfiles-folder, batch2-keyfiles-folder, instead of put all files in one folder and rely solely on file name prefix.

**bobcat6146** 23:47
besides, in 2 sites fail over operation, during fail over switch, let say from site 1 to site 2, in a machine of site 2, one can create a folder named site1-KeyFiles-Folder,  deploy the site 1 key files into that folder, then add --datadir=site1-KeyFiles-Folder to validator command line, which should already have --datadir=site2-keyFiles-Folder.


### 2020-03-06

**raulj** 17:12
First ever attester slashing detected on our prylabs network:
https://beacon.etherscan.io/slot/408311
[attachment: Screen_Shot_2020-03-06_at_11.06.08_AM.png]

**Deleted User** 19:59
Nice1 Now we can have a probability for slashing events 🤔


### 2020-03-07

**m.kalinin** 17:23
Nice catch! <:prysm:595688759572299806>


### 2020-03-08

**claudebard** 14:47
how to get pryslab goerli coins aside from prylabs.net/participate ?

**kiwi.eth** 14:48
From me, I'm a goerli whale 🐳

**kiwi.eth** 14:48
Whats your goerli eth address <@!369511190302425088> , feel free to join the prysm discord too

**claudebard** 14:49
not sure if im already in prysm discord, too many groups 🙂

**claudebard** 14:53
thanks <@!118185622543269890>


### 2020-03-16

**donschoe** 10:33
Any thoughts on reducing the number of configuration files required to bootstrap a new testnet to `1` for everyone's convenience?

https://github.com/ethereum/eth2.0-specs/issues/1662

**djrtwo** 13:07
Looks good to me.

I could see the argument for defining two files -- one for the core consensus, one for network settings
A bit torn on which I prefer. I like the idea of bootnodes being updated in a separate place from core items such as `SLOTS_PER_EPOCH`, but some of the core consensus params do affect things like ENRs/finding peers (e.g. `GENESIS_FORK_VERSION`)


### 2020-03-19

**donschoe** 13:04
https://dev.to/q9/how-to-run-your-own-beacon-chain-e70

**arnetheduck** 21:52
neat, <@!557201004060213248> - if you're looking into launching clients and multi-client testnets, https://github.com/eth2-clients/multinet contains scripts to build & launch them - it might be a little out of date - it was made october last year during the toronto event, but nonetheless..


### 2020-03-20

**donschoe** 10:03
Thanks for the pointer. I'll address this on the next eth2 call if possible, would be good to get back to a point where all clients work together again.

**djrtwo** 15:03
Yup. Time to bring it in.

Something I want to discuss on the call is the state of the aggregation, split subnets, discovery peers of subnets, etc.
Other than getting to `v0.11`, I think this is where the most corners are still being cut and where behavior is still going to diverge.


### 2020-03-23

**donschoe** 10:06
Does PegaSys/Teku have a Discord?

**benjaminion** 10:09
> Does PegaSys/Teku have a Discord?
<@!557201004060213248> Sorry, no. I can only offer you our Gitter at this time: https://gitter.im/PegaSysEng/teku

**donschoe** 10:10
That works 🙂

**donschoe** 10:10
Thanks


### 2020-03-26

**ralexstokes** 00:51
are people re-using key pairs for discv5 identities and libp2p identities?

**ralexstokes** 00:51
wondering how various clients are handling this... asked Age and he said lighthouse is reusing the key pair for the moment, trinity is using the same one but i think there are merits to having flexibility of different key pairs

**ralexstokes** 00:52
also -- what does everyone like for coordinating testnets? everyone using `docker compose` + manual orchestration? or some other tool(s)???

**ralexstokes** 00:53
you could theoretically use `k8s`

**paulhauner** 00:58
We have a bunch of VPS that have SSH access and a bunch of scripts that orchestrate testnet deployment. After the testnet is deployed we're updating them by hand. I originally used scripts for updating and managing them after deployment but I dropped it cause I found it more interesting to see exactly what was happening on each box.

**paulhauner** 00:58
This works fine for our current setup of 12 nodes, but it won't scale.

**paulhauner** 01:00
For adding hundreds of nodes to the network, I was thinking of using Amazon ECS.

**paulhauner** 01:01
We have this docker-compose environment that goes from nothing to `n` deposited validators and  bn+vc+geth containers. I had intended to use this for large-scale testing.

https://github.com/sigp/lighthouse-docker

**raulj** 01:02
We've been using k8s for everything at Prylabs for almost 9 months now, including all of our testnet releases, canaries, orchestration, etc.

**ajsutton** 01:03
We've got an ansible setup for Teku that can spin up EC2 instances and deploy Teku or update things.  It's fairly basic at the moment but still quite useful.

**paulhauner** 01:07
I think it's probably sensible that teams manage their own infrastructure for multi-client testnets as opposed to unifying them. If we unify I fear we will centralize our efforts on one platform and then end up developing production infrastructure for only one cloud platform/orchestration tool.

**ajsutton** 01:09
+1  With besu we've wound up with a bunch of solutions and aids for various different deployment approaches so will likely do the same for Teku eventually.  We're just planning an overhaul of our config and CLI so don't want to have to rework all those integrations to adapt to the changes.

**raulj** 01:10
Agree with Paul here, ideally we shouldn't have to worry about this - we could have some basic orchestration script to spin up multiple nodes from various clients for testing perhaps through docker compose, but for the real multiclient deployment, every team should manage their own infra

**donschoe** 12:20
Agreed. This will also help maturing the tooling around each client.

**ralexstokes** 14:43
also will chime in that i agree w/ paul that the more varieties of the infra the better 🙂

**ralexstokes** 14:44
i was listening to a podcast on a staking-as-a-service company and apparently the majority of the live PoS networks all run validators in aws `us-east-1`

**paulhauner** 14:47
IIRC that's one of the cheapest zones. I imagine it would be quite difficult to convince people otherwise!

**jgm** 16:57
That would be a choice for customers of staking services to make, then: lower cost for higher risk


### 2020-04-06

**jgm** 08:27
For the multi-client testnet is the plan to go for a full 32 Ether deposit?

**donschoe** 08:35
Probably not, we will certainly have a couple of testnets that might get stuck or fail otherwise before having persistent, long-term, multi-client testnets. Therefore, we would not want to burn too much testnet ether.

**jgm** 08:37
You could add a `withdraw()` that returned funds to the creator of the contract, if needs be

**jgm** 08:38
And if you consider that https://github.com/ethereum/eth2.0-specs/pull/1635 could have been picked up by a large testnet with 32 Ether deposits but no chance with 3.2 Ether deposits, I'd hope that for the sake of a few worthless test Ether the multiclient testnet chain is run with mainnet parameters

**donschoe** 08:41
I'm no disagreeing. Ideally, we have a testnet at some point that has exactly the same parameters as mainnet.

**donschoe** 08:42
I'm just saying, we progressively need to get there. So first testnets can have a lower deposit to ease more fundamental tasks of cross-client testing.

**donschoe** 08:42
There will be probably more than one MCT 🧪 🕸️

**jgm** 08:49
> 
> There will be probably more than one MCT 🧪 🕸️

Not sure about the assumption the first x multi-client testnets will be failures.  I'd be more inclined to assume they will each be the final testnet (the current prysm testnet went through large periods without finality for one reason or another, but the chain survived)

**donschoe** 08:53
Then we just have different definitions of MCT. I count every testnet that is validated by multiple clients in that category. So, to comment on your initial question, we will probably do a 32 ETH deposit.

**protolambda** 12:13
We could also consider putting a simple 10x multiplier in the testnet contract itself, to have 3.2 eth deposits, but do 32 eth deposit logs + testnet on 32 eth validators

**jgm** 12:46
> We could also consider putting a simple 10x multiplier in the testnet contract itself, to have 3.2 eth deposits, but do 32 eth deposit logs + testnet on 32 eth validators

A bit troublesome for the signature verification

**protolambda** 12:51
Ah, good point there, clients may not have the eth1 and eth2 values separated so well

**protolambda** 13:00
What are the main concerns for a bigger faucet size on Goerli <@557201004060213248> ? Risk of spam? Leaking Eth into other test dApps?

**donschoe** 13:36
We can create a 32 ETH faucet on Görli, that's no problem. It would need to be authenticated or somehow provided by ETH2 clients that want to encourage users to validate using their clients.

**protolambda** 19:04
Maybe we can setup a discord or telegram bot to send Görli Eth? Or we just make a list of prefilled private goerli keys, and hand those out in discord etc?


### 2020-04-07

**macfarla** 03:32
Metrics - looking at fleshing out the metrics in Teku. Just checking this spec is still the definitive list to follow https://github.com/ethereum/eth2.0-metrics/blob/master/metrics.md


### 2020-04-17

**donschoe** 08:04
The authenticated Görli faucet now allows for higher _drips_. Users who wish to do testnet validator deposits can get up to 37.5 ETH per 9 days.

https://faucet.goerli.mudit.blog/

**donschoe** 08:08
https://twitter.com/Mudit__Gupta/status/1251055540542660608


### 2020-04-27

**donschoe** 13:41
We have a multi-client testnet up and running with both Prysm and Lighthouse validators. 

The config is on the Schlesi Github if you want to try connecting a beacon node or spin up a validator: https://github.com/goerli/schlesi

**donschoe** 13:41
It requires some patching though, but we are getting there eventually.

**terencechain** 15:38
We are gathering feedback on multi client requirements, please comment/feedback:

**terencechain** 15:38
https://github.com/goerli/schlesi/issues/2

**jonny.derp** 18:52
<@!557201004060213248> is 9925efd6 the expected fork-digest for schlesi?  I see a lot of peers on the incorrect fork.  Is this a known issue?

**donschoe** 23:51
I just reorganized some nodes. Can you check again?

**jonny.derp** 23:52
Ya finishing dinner...gimme a few and I'll check

**donschoe** 23:52
Networking is a mess. I wish there was a way to wire nodes persistently without the need for ENR

**jonny.derp** 23:56
By that do u mean specify peers/bootnodes?

**jonny.derp** 23:59
or just in general it being an inconvenience dealing with ENRs?


### 2020-04-28

**jonny.derp** 00:07
> I just reorganized some nodes. Can you check again?
<@!557201004060213248> 

ok so i pulled down the latest changes and there are definitely still a lot of nodes on the wrong fork.  I can see some overlap between peers being discovered in topaz and schlesi...

**jonny.derp** 00:08
i think some of the peers are appearing in both testnets.  lemme see if i can prove it.  I am pretty sure i have seen: 16Uiu2HAkvLCWwVEfF365ZWXB6siDL1mUpcd1XQ1nSXAHmvM5W7wn in both topaz and schlesi

**jonny.derp** 00:29
i have a little tool to crawl these testnets.  i added fork_digest.  i see a lot of peers with the topaz fork-digest
[attachment: schlesi-peers.txt]

**jonny.derp** 00:31
i'm also seeing schlesi-peers on topaz
[attachment: topaz-peers.txt]

**nishant0** 00:34
Thats interesting...

**jonny.derp** 00:34
i can definitely see how this could easily happen, but it is annoying in some respects if we don't want to cross pollinate peers.

**nishant0** 00:35
Would explain the wierd fork digests i had been seeing

**nishant0** 00:35
In topaz

**jonny.derp** 00:35
ya, i started seeing peers in topaz today that i could have sworn i saw in schlesi

**ajsutton** 00:36
I thought discv5 was supposed to share one big distributed state of peers for lots of things, then pick the ones you care about via ENR (hence the eth2 field).

**jonny.derp** 00:36
ya

**jonny.derp** 00:36
but im wondering what the big advantage is

**jonny.derp** 00:36
it would be nice if we could choose to not save/share peers originating a different genesis

**nishant0** 00:37
I guess it was although i dont think the above happening was fully intentional lol

**nishant0** 00:38
The prysm nodes might still be connected to the topaz bootnode

**nishant0** 00:38
Which would explain the cross pollination

**ajsutton** 00:38
It only takes one node to connect the networks and you're pretty permanently cross pollinated I'd expect.

**jonny.derp** 00:39
it's possible that they are caching the ENRs, then when the testnet is switched...loading the ENRs from the othertestnet and sharing htem

**jonny.derp** 00:39
> It only takes one node to connect the networks and you're pretty permanently cross pollinated I'd expect.
<@!340345049063882753> 

exactly...it's like a virus

**ajsutton** 00:39
It's a good real world test to be able to find good peers among a sea of utter rubbish though.  That's exactly what discovery on ETH1 is like.

**jonny.derp** 00:40
we just want to make sure that we aren't counting peers with the wrong fork_digest towards the max_peer count

**nishant0** 00:43
Yeap, its pretty much permanent now . Topaz and schlesi nodes will have each other's enrs now

**nishant0** 00:44
> we just want to make sure that we aren't counting peers with the wrong fork_digest towards the max_peer count

We only count peers with which we can succesfully performing a handshake with. So off the top of my head there are roughly 300 peers in topaz

**nishant0** 00:44
Not too sure about schlesi

**jonny.derp** 00:46
you can handshake with peers using a different fork_digest, right?

**nishant0** 00:48
A peer with a different digest could open a tcp stream with us and perform a handshake with us. But once we receive their status request, we would disconnect with them due to the different fork digests

**donschoe** 08:52
> i think some of the peers are appearing in both testnets.  lemme see if i can prove it.  I am pretty sure i have seen: 16Uiu2HAkvLCWwVEfF365ZWXB6siDL1mUpcd1XQ1nSXAHmvM5W7wn in both topaz and schlesi
<@!604062686623432740> I'm not running any topaz nodes and I don't think anyone shares my private networking keys. So this might be a bug?

**donschoe** 08:53
is there anything we can do to prevent that?

**donschoe** 08:54
> or just in general it being an inconvenience dealing with ENRs?
<@!604062686623432740> Yes, it's a complete mess. There is no way to tell the node which IP to put in the ENR and for some reason it sometimes decides to revert back to the private IP which keeps messing with my bootnodes.

**donschoe** 08:55
It would be nice if the ENR at least kept previous known IP addresses and peers could check wether they are available or not

**donschoe** 08:55
Or have some logic in the peers to always prefer public IPs over private IPs

**donschoe** 08:56
For me as a node operator, it's a constant pain. I keep rewiring nodes manually even though this should be the most basic task of each client - to figure out where the peers are

**donschoe** 08:56
And I blame ENR that I cannot simply tell my node that the IP address of that node with this ENR is different than what the ENR tells them

**donschoe** 08:57
I seriously don't see any advantage of ENR. ETH1 worked without ENR for 5 years, all you need to connect two peers was pubkey, ip, and port.

**deme1744** 09:53
So I noticed that two of the bootnodes here https://github.com/goerli/schlesi/blob/master/prysm/bootstrap_nodes.txt have local addresses. Is that intentional (like for testing from local ranges?)?

**donschoe** 10:44
I'm unable to force the client to use the public IP <@!510413979080720385> - see <#646778960830660623> for discussion

**deme1744** 13:18
<@!557201004060213248> fyi, I can confirm that the updated ENRs work.

**donschoe** 13:59
thanks

**jonny.derp** 15:12
> 
> <@!604062686623432740> I'm not running any topaz nodes and I don't think anyone shares my private networking keys. So this might be a bug?
It's not a bug.  I was just surprised that this happened already.

**donschoe** 15:14
Ah yes, I checked my node's configurations and they do indeed talk to the default prysm bootnode. So this might be the reason why they get populated.

**donschoe** 15:15
It would be nice to have some kind of abstraction for networks in Prysm. Currently it's designed to serve only one chain.

**jonny.derp** 15:16
> <@!604062686623432740> Yes, it's a complete mess. There is no way to tell the node which IP to put in the ENR and for some reason it sometimes decides to revert back to the private IP which keeps messing with my bootnodes.


I understand.   In lighthouse (for example) you should be able to specify the ip-address to begin with with the --listen-address flag.  If you are worried about the enr switching to a private ip then you can set the --enr-update flag to false.

**jonny.derp** 15:18
> Ah yes, I checked my node's configurations and they do indeed talk to the default prysm bootnode. So this might be the reason why they get populated.
<@!557201004060213248> 


Ah...so even if you specify your own bootnode it still tries to connect to the deafult one?

**donschoe** 15:45
yes. I would have to add the no-default-config flag probably

**donschoe** 15:46
Lighthouse allows to pin ENR to a specific IP and freeze it to prevent ENR upgrades

**donschoe** 15:46
that's pretty handy


### 2020-04-29

**jonny.derp** 21:53
<@!476250636548308992> I was poking around topaz earlier today and noticed some enr seq no's that were pretty high and seemed to be changing every epoch.  Is prysm updating it's ENR when a validator is assigned to a new committee instead of only when a persistent committee membership expires?
[attachment: topaz-enr-no.png]


### 2020-04-30

**nishant0** 01:01
<@!604062686623432740> Hey that is correct

**nishant0** 01:03
I was under the impression that we did have to update our attestation bitfield
for whichever particular committees we subscribed to

**nishant0** 01:06
Realised I may not be fully correct:
Spec: 
```
Maintain advertisement of the randomly selected subnets in their node's ENR attnets entry by setting the randomly selected subnet_id bits to True (e.g. ENR["attnets"][subnet_id] = True) for all persistent attestation subnets
```
It doesn't specifically say anything about aggregators subscribing to particular subnets and updating their ENR

**jonny.derp** 01:11
I hear ya.  I talked to <@!291925846556540928> about possibly clarifying this in the spec and he was considering adding a note.  Something like:

"Note: Short lived beacon committee assignments should not translate into updating attnets field in the ENR"

**nishant0** 01:25
Yeah that would be useful to clarify, also what would be nice would be to clarify the role of metadata. If you read the spec, it isn't immediately obvious that metadata is meant to encapsulate the subnet bitfield from an enr

**jonny.derp** 01:41
<@!476250636548308992> <@!291925846556540928> FYI: I just created an issue to discuss further if needed

https://github.com/ethereum/eth2.0-specs/issues/1774

**nishant0** 01:42
Great, thanks

**jonny.derp** 01:44
👍

**butta** 09:51
https://schlesi.beaconcha.in/

**donschoe** 17:35
I would like to propose some informal testnet beers on Zoom 🍻  to discuss deposits and make fun about Schlesi's bad finality but I can't wrap my head around what timezone would be the best to target. You guys are literally everywhere on the globe. 🌏 🌎 🌍 🌑

**jgm** 17:36
Early afternoon UK time generally works for most people, except for the awkward ones on the west coast

**terencechain** 17:38
we (westcoast folks) can wake up early for this 🙂

**protolambda** 17:41
Just bought imported beer from Berlin today, perfect timing

**donschoe** 17:41
So what about 1:00 pm UTC tomorrow? No Agenda, just chat about whatever is interesting.


### 2020-05-01

**ajsutton** 03:23
Teku's networking has mostly been updated to v0.11.1 standard (few loose ends to deal with but enough to pull blocks). It worked with both the Topaz and Schlesi testnet.  🎉

**ajsutton** 03:24
Sadly on both testnets it considered block 64 invalid. 😦 I smell an epoch processing bug (apparently not exactly the same as the one Prysm had).

**nishant0** 03:25
Oh no 😦 , do you have an idea of what the bug is ?

**ajsutton** 03:25
Interestingly though, when trying to run the transition with zcli for Schlesi it fails with "panic: empty committee" reading in even the original genesis state.

**ajsutton** 03:25
lcli and teku both are fine with the genesis and lcli proceses the block that teku rejects fine.

**ajsutton** 03:25
Beyond that, I'm just starting to dig into what the difference might be.

**nishant0** 03:26
I think zcli does some pre-state verification, which is why it fails. As far as i know the other clients don't do that

**nishant0** 03:26
do you have the block + pre-state for where it fails ? i could help debug on prysm's side

**ajsutton** 03:27
I do, let me find somewhere to make it available.

**ajsutton** 03:30
https://github.com/ajsutton/eth2-states/tree/master/schlesi-64-invalid has Teku's pre state and the block we were trying to update (pre state should have matched what everyone else had)

**nishant0** 03:30
great, thanks

**nishant0** 03:30
if you could put teku's post-state it would be helpful. I could diff it too

**ajsutton** 03:31
We don't yet capture the state when we reject the block, but I'm about to change that.

**nishant0** 03:33
no prob, sounds good

**ajsutton** 03:37
<@!476250636548308992> Just to confirm, was the epoch processing different between Prysm and Lighthouse at the first or second epoch? ie did lighthouse reject block 32 or 64?

**nishant0** 03:37
It rejected it in the second epoch

**paulhauner** 03:37
64 🙂

**paulhauner** 03:37
Good old 64

**djrtwo** 03:37
Psa! If you have a consensus bug, this almost certainly means a hole in our testing!! Plz report to spec repo when you find it :)

**ajsutton** 03:37
Good, I had the first epoch in mind and was worried we had two bugs. 🙂

**djrtwo** 03:38
Slot 64 is brutal.

**nishant0** 03:38
64 is where all the good stuff happens lol

**paulhauner** 03:38
Can help by getting a post state too, but sounds like <@476250636548308992> has you covered

**ajsutton** 03:39
Thanks.  I suspect lcli's output is the state I should have.  So once I finish brutally hacking in some post state capture I should be able to see the diff and go from there.

**ajsutton** 03:45
https://github.com/ajsutton/eth2-states/tree/master/schlesi-64-invalid now has the resulting state from both teku and lcli.  Looks like four validators have differing balances, which isn't overly surprising.

**paulhauner** 03:45
Ah yes, slot 64 balances

**nishant0** 03:46
[attachment: post-state.tar.gz]

**nishant0** 03:46
Thats prysm's post state if its helpful ^

**nishant0** 03:47
interesting, looks like another rewards bug then

**ajsutton** 03:47
That matches lcli so that helps confirm Teku is to blame. 🙂

**nishant0** 03:47
schlesi had only 4 validators at chainstart

**paulhauner** 03:47
> That matches lcli so that helps confirm Teku is to blame. 🙂
<@340345049063882753>  you never know!

**djrtwo** 03:47
Total in registry? Thats actually pretty cool

**nishant0** 03:47
Yeap

**ajsutton** 03:47
I think we all knew from the very start of this adventure... 🙂

**paulhauner** 03:49
> I think we all knew from the very start of this adventure... 🙂
<@340345049063882753>  I believe in you Teku! 🦾

**ajsutton** 03:50
It just feels wrong tracking down interop bugs like this without a view out over a beautiful Canadian lake...

**ajsutton** 03:52
Can lcli process slots without a block?

**paulhauner** 03:52
No, it doesn't support that at the moment

**paulhauner** 03:52
I could add it in pretty quick if it would be helpful

**paulhauner** 03:53
You can also pull SSZ states from the HTTP API via curl

**ajsutton** 03:53
It reduces the search space a bit but I'm reasonably confident it will be our epoch processing not the block processing so probably not all that useful.

**paulhauner** 03:53
cool, let me check it out now!

**paulhauner** 04:02
testing it now:

https://github.com/sigp/lighthouse/pull/1095

**paulhauner** 04:03
I've passed the states on to the fuzzing team too 🙂

**paulhauner** 04:08
Here's that state skipped to slot 64
[attachment: output.ssz]

**paulhauner** 04:08
`lcli skip-slots ~/Downloads/pre.ssz 1` (skipped one slot, i assume that's what you're after)

**ajsutton** 04:08
Awesome, thanks.

**ajsutton** 04:10
Excellent, that confirms the block made no difference.

**ajsutton** 04:42
Looks like we're awarding exactly half the reward we should have.

**ajsutton** 04:50
Bingo found it.  We're doing an `=` instead of a `+=` as part of `get_attestation_deltas`.  Hard to spot in the java translation's verbosity.

**ajsutton** 05:04
And we're off:

**ajsutton** 05:04
```2020-05-01 15:03:54.405+10:00 | TimeTickChannel-0 | INFO  | teku-event-log | Slot Event *** Current slot: 27319, Head block: 65, Justified epoch: 0, Finalized epoch: 0, Finalized root: 0xc9cb..db82
2020-05-01 15:04:00.372+10:00 | TimeTickChannel-0 | INFO  | teku-event-log | Sync Event *** Current slot: 27320, Head block: 109, Connected peers: 2
2020-05-01 15:04:13.355+10:00 | TimeTickChannel-0 | INFO  | teku-event-log | Sync Event *** Current slot: 27321, Head block: 160, Connected peers: 2```

**nishant0** 05:05
Awesome 🎉

**ajsutton** 05:05
I'm quite surprised the reference tests didn't catch that.

**paulhauner** 05:06
> Bingo found it.  We're doing an `=` instead of a `+=` as part of `get_attestation_deltas`.  Hard to spot in the java translation's verbosity.
<@!340345049063882753> The spec had a very similar problem too. `=` instead of `+=`.

**ajsutton** 05:06
oh, so maybe we implemented it very precisely and didn't spot the fix then.

**paulhauner** 05:06
https://github.com/ethereum/eth2.0-specs/pull/1680

**paulhauner** 05:06
Looks like it

**ajsutton** 05:08
Yep, exactly that line.

**djrtwo** 05:46
Agreed. Not happy with rewards ref tests. We have a refactor in the queue with much more granular testing along with modifed granular vectors

Ill actually post tomorrow the expected new format for test vectors to make sure its not imposing any unexpected negative requirements on how clients implement the rewards functions

**djrtwo** 05:46
Good work everyone! Glad we are onto some of the fun stuff :)

**djrtwo** 05:49
And agreed <@340345049063882753>, we'll need to find a good lake eventually  to do some real debugging

**ajsutton** 06:20
I *think* we're there:

**ajsutton** 06:20
`2020-05-01 16:19:28.373+10:00 | TimeTickChannel-0 | INFO  | teku-event-log | Slot Event *** Current slot: 27697, Head block: 27318, Justified epoch: 851, Finalized epoch: 850, Finalized root: 0x7175..b66b`

**ajsutton** 06:21
Though it's been sitting without blocks for suspiciously long.  I can't remember where the chain explorer was, but suspect we might not have made the leap from syncing finalized stuff to hot blocks.

**ajsutton** 06:21
I know we have some tickets around that.

**ajsutton** 06:25
Yep, looks like we failed to make that leap.  Not overly surprising given the networking is still in the process of being updated.

**donschoe** 10:29
<@!340345049063882753> is that schlesi? here's the explorer: https://schlesi.beaconcha.in/

**protolambda** 10:53
<@!340345049063882753> For zcli, please run `zcli version` to see exactly what version and config you are on

**donschoe** 12:32
My teku node still won't peer 😦

**djrtwo** 13:08
Its 1pm utc. Was that beer time?

**jonny.derp** 14:22
<@557201004060213248> i didn't think you were allowed to work on labor day

**protolambda** 14:33
> So what about 1:00 pm UTC tomorrow? No Agenda, just chat about whatever is interesting.
Is this still on?

**protolambda** 14:34
<@!557201004060213248>

**donschoe** 14:47
nobody responded and I was distracted by the Teku progress lol 🙂

**djrtwo** 14:47
there were so many beer emojis last night!

**djrtwo** 14:47
ha

**djrtwo** 14:48
teku peering?

**donschoe** 14:48
We can do it iright now 🙂

**donschoe** 14:48
Let me prepare a host

**donschoe** 14:50
https://us04web.zoom.us/j/79207719964?pwd=UUZFV25aZkR4SkZHeUh2OUJtR3VYdz09

**donschoe** 14:50
I'll be hanging out here for ~40 min 🙂

**donschoe** 15:17
> I *think* we're there:
<@!340345049063882753> is this code in any branch yet? I tried master but it didn't seem to connect to neither local nor bootstrap nodes...

**mbaxter5749** 15:53
<@!557201004060213248> - you may need to pull in this changeset: https://github.com/PegaSysEng/teku/pull/1701 .  Without it, we can't connect to prysm nodes

**mbaxter5749** 15:55
Otherwise, I think we should be able to sync from master with `--network=schlesi`

**mbaxter5749** 15:56
We don't yet have snappy compression over gossip, so we won't get propagated blocks, but I think we should be able to sync historical blocks

**mbaxter5749** 15:59
Yeah, when I test from ajsutton/skip-checking-genesis I'm pulling down blocks

**ajsutton** 21:10
Yep Meredith is right. All my other changes I think had been merged but that one was waiting review. And I’m reasonably confident the reason we didn’t quite make it to head is the lack of gossip (because we aren’t doing snappy there yet). We basically didn’t know about hot blocks (also no ping rpc support yet).

**ajsutton** 21:12
There is a —network schlesi Option now to make connecting easier. I’ve been using —eth1-enabled=false as well to save needing an eth1 node since I’m not yet running validators.


### 2020-05-02

**donschoe** 11:32
Cool that works.

**donschoe** 11:32
I'm syncing a Teku node on Schlesi right now.

**donschoe** 11:34
Getting this during sync though https://github.com/PegaSysEng/teku/issues/1712

**protolambda** 11:35
Might be related to recent pr 1707 (fork-choice race condition) <@557201004060213248>

**ajsutton** 22:22
<@!557201004060213248> Yep, I saw that one yesterday and it seems to be quite new.  I'll investigate early next week.  Teku is also printing a *ton* of errors from the networking layer, mostly because jvm-libp2p is treating any protocol violation from a peer as an error, some because disconnected peers aren't being handled quite right at various layers yet.  Now that we've got basic v0.11.1 networking compatibility I'm going to focus on hunting down all those errors to try and make things more sane.

**ajsutton** 22:22
Both forkchoice and networking have undergone massive changes recently (and still not quite done) so not particularly surprised there are some teething issues.


### 2020-05-03

**paulhauner** 23:41
> Getting this during sync though https://github.com/PegaSysEng/teku/issues/1712
<@!340345049063882753> I remember fighting this bug for a while, I can't remeber what the issue was though. Happy to help out if you get stuck, might come back to me if I get immersed in it again.


### 2020-05-04

**terencechain** 01:36
Same here. For Prysm. It had to do with "miss" listen / account for all attestations at the end of initial syncing. Because of that, when a node first syncs to head, it'll think the latest correct head is not viable due to check point missmatch

**ajsutton** 01:39
Well good to know we’re following all the cool kids. 🙂 It’s a public holiday in Australia today so trying to spend some quality time with the family (as opposed to just spending time arguing about getting school work done). But we’ll definitely check the code and ask questions as we dig into it.

**cem_ozer** 19:03
We had it due to a concurrency issue between on block handler and process head method. Basically our ProtoArray implementation and our Store was not in sync. It's fixed now, and sync should be running smoothly. Although after sync we still have this bug to wrestle with: https://github.com/PegaSysEng/teku/issues/1713, we're getting there 🙂


### 2020-05-07

**jonny.derp** 12:52
<@476250636548308992> we should start to see persistent committee membership evenly spread across all 64 subnets on topaz, right?

**nishant0** 12:55
Yeap we should

**nishant0** 12:56
although it will be a bit slow, most users don't update their nodes that often

**nishant0** 12:56
and we don't have a release tagged with that change yet, so most of the users will be
running the old images

**jonny.derp** 12:57
Ok makes sense.  I was going to ask how good they were about updating nodes

**nishant0** 12:58
Are you seeing any persistent committees in topaz now, using your network tool ?

**jonny.derp** 13:01
I looked yesterday.  I saw one node subscribed to 13 and the rest in 0-5.  That being said I am only able to consistently discover 200 nodes.

**nishant0** 13:02
ok , it seems like users are slow to update. It should be more obvious in the next few days

**jonny.derp** 13:03
Cool deal.  I'll let you know what I see

**jonny.derp** 16:15
Does anyone know what testnet this fork_digest belongs to? 

`28e2f490`

I noticed it while crawling topaz yesterday.  The fork digests i see are:

`f071c66c` - topaz
`9925efd6` - schlesi

**protolambda** 16:47
Probably the fork digest I mistakenly created by running prysm with topaz eth1 contract, but schlesi network. Got the wrong genesis state, and had fork digest problems

**protolambda** 16:47
See interop channel in prysm discord

**jonny.derp** 16:48
gotcha...thanks.  I just wanted to make sure it wasn't another testnet i hadn't heard of


### 2020-05-10

**ajsutton** 22:44
Not sure if we have people building eth2 block explorer type products here, but one thing that would be really awesome is a deposit tracker.  The time between sending a deposit transaction and the validator actually being active is really scary.  It would be great to have something that tracks the very tip of ETH1 (not trailing 1024 blocks behind like most nodes do) that tracks the whole process from getting into an eth1 block, being follow distance behind, the beacon chain eth1 data progressing far enough to make it available for inclusion, actually being included in an eth2 block, entering activation queue and finally being active.

**ajsutton** 22:44
I think some clients can give insight into part of that but as far as I know none track from the very tip of the eth1 chain and it's those first few hours of waiting that are the most nervous.

**prestonvanloon** 22:45
I am pretty sure etherscan does this

**prestonvanloon** 22:45
Prysm will inform the user that the deposit has been seen, but not eligible for inclusion yet

**ajsutton** 22:46
ah so it does.  Nice.  Do we have etherscan for schlesi yet?

**prestonvanloon** 22:47
I don't think so, they are only tracking Topaz as far as I know

**kiwi.eth** 22:53
Etherscan has this https://beacon.etherscan.io/eth1deposits

**kiwi.eth** 22:53
https://goerli.etherscan.io/tx/0x7f9c8aabf43ee9e0e14e732ea7570a479d1aaf54c35b60469523de200fdfb4d3  they even reference the public key on the goerli deposit

**ajsutton** 22:54
Yeah that's pretty much exactly what I had in mind.  Would love to see it track schlesi. 🙂

**terencechain** 22:56
cc <@!534580969991176194>


### 2020-05-11

**protolambda** 07:02
<@340345049063882753> I've some code to analyze deposit processing, and replicate validator set, here: https://github.com/protolambda/eth2-deposit-watch
With some modification it could maybe stay in sync with the eth1 head, and be presented as a website. Maybe I'll do that later if I find some time between testing


### 2020-05-13

**philipplgh** 09:31
Hey guys just wanted to show a CLI faucet I'm working on (feedback appreciated):
https://twitter.com/philipplgh/status/1260489441971515393

**philipplgh** 09:32
everything is open source: https://github.com/PhilippLgh/serverless-faucet and if someone wants to use this, or setup their own I'm more than happy to assist


### 2020-05-18

**edson.eth** 07:00
Just a heads up. Someone I was talking to who was trying the testnet was playing with the generator and didn't notice he overwrote his validator set keys. He didn't create a backup for his keys before this.

**nishant0** 07:01
which generator would that be ?

**edson.eth** 09:04
Not sure, I can ask him

**edson.eth** 09:12
I'll post the relevant parts of the conversation

**edson.eth** 09:13
[attachment: Screen_Shot_2020-05-18_at_4.08.50_AM.png]

**edson.eth** 09:18
[attachment: Screen_Shot_2020-05-18_at_4.18.06_AM.png]

**nishant0** 09:20
ah k, yeah its not possible to overwrite keys with our validator

**nishant0** 09:20
also he might not have overwritten but is probably pointing to the wrong data directory

**edson.eth** 09:23
Oh, thanks


### 2020-05-21

**.vbuterin** 15:18
Do any of the testnet block explorers have a node geolocation map?

**nishant0** 15:19
https://eth2stats.io/topaz-testnet/map

**nishant0** 15:19
Although this is self-reported

**.vbuterin** 15:25
thanks!

**prestonvanloon** 15:32
Johnny did a crawl of Topaz and collected some geolocation stats https://twitter.com/JonnyRhea/status/1263151048199372801?s=20


### 2020-05-22

**donschoe** 12:43
https://github.com/ethereum/eth2.0-specs/issues/1839

**djrtwo** 12:43
so I think most clients use deposit logs instead of state reads

**djrtwo** 12:43
they reconstruct the deposit root and deposits locally from the logs

**donschoe** 12:45
ok that explains why I didn't run into that issue before

**nishant0** 12:47
Yeah it avoids the need for an archival eth1 node

**donschoe** 12:49
ok, will revert back to the teku team

**donschoe** 12:49
thanks for the input

**djrtwo** 12:50
thanks <@!557201004060213248>!

**djrtwo** 12:50
could be worth a note in the spec...

**donschoe** 20:38
is it possible to have finalization with less than 2/3 of validators?

**protolambda** 20:39
no

**protolambda** 20:39
unless the inactive ones leak out, which happens slowly

**donschoe** 20:41
interesting. so I have indeed 2 invalid deposits on witti

**protolambda** 20:42
Probably other people who didn't configure their tools correctly. Or might be you. How many deposits did you start with?

**donschoe** 20:42
6

**donschoe** 20:43
2 lh, 2 prysm, 2 teku

**protolambda** 20:43
I'll run some verification code on the history of your deposit contract, see how bad it is

**protolambda** 20:43
That's incredibly low. If you need help with automated deposits, just ask around. 6 deposits is more amazing if it works than > 100.

**donschoe** 20:44
yeah on purpose

**donschoe** 20:44
and no thanks, it's not about automation

**protolambda** 20:53
For me they are all valid if I use the correct fork version from your config <@!557201004060213248> https://gist.github.com/protolambda/bc9cdfd7a010deb083940dbd670decf8

**paulhauner** 20:55
my geth node has had an "impossible reorg" so i need to resync it

**paulhauner** 20:55
will try and get to this today, but i have personal arrangements already

**paulhauner** 20:56
i think its a problem with the eth1 blocks syncing too slow

**donschoe** 20:56
so why do I have finality with 4/8 validators?

**paulhauner** 20:56
i have a PR already open for this but i need to update it for master

**protolambda** 20:57
<@!557201004060213248> If genesis was early, and triggered at 6 validators, the others are delayed and may not be participating yet.

**donschoe** 20:57
ok

**protolambda** 20:57
I'm not familiar with your config choice though, will try and check the config now

**protolambda** 21:00
MIN_GENESIS_ACTIVE_VALIDATOR_COUNT = 6, so yes, that probably happened

**protolambda** 21:01
when the deposits are processed, and finality is reached on them, the others get activated. And then it should stop finalizing

**protolambda** 21:03
Also, we're basically testing the minimum case, instead of the maximum case. I think it's much more valuable to push clients to their limits, than stall on small validator count issues. Even if not the cause of this problem, the resulting testnet is just not as useful

**donschoe** 22:28
are you suggesting I'm wasting my time?

**donschoe** 22:29
If running three clients at genesis with the minimum case does not work, how do you intend to test the maximum case? Your comments are not helpful at all.

**protolambda** 22:36
Well, let me know how I can be more helpful if you need me. I was trying, but get that Friday night is not a great time for any of us. And sorry if you get me wrong. What I'm trying to say is that the "regular" case is more than 6 validators, which I'm more confident in. And if we have the time to debug something, I would try and go higher in count, not lower.


### 2020-06-05

**jonny.derp** 23:55
I have some new plots for witti and topaz.  I'd definitely appreciate any feedback you all might have:

https://twitter.com/JonnyRhea/status/1269050893577736192?s=19


### 2020-06-06

**jonny.derp** 03:38
[attachment: Screenshot_20200605-221829.png]
[attachment: Screenshot_20200605-221757.png]


### 2020-06-07

**nishant0** 13:33
very cool, would be interested to know how easily identifiable validators are by their IP , do you have any
data on that ?


### 2020-06-08

**jonny.derp** 16:41
> very cool, would be interested to know how easily identifiable validators are by their IP , do you have any
> data on that ?
<@476250636548308992> 

I don't really have anything ready to share at this point


### 2020-06-10

**donschoe** 09:08
For the Onyx launch it will happen two days after we have 16k deposits, does it?

**donschoe** 09:08
So we still have a bit time to prepare?

**donschoe** 09:09
I'll be definitely running all clients at genesis to see what happens 😄

**nishant0** 10:45
yeap, we have a bit of time 🙂


### 2020-06-18

**primat8179** 08:25
Hello, everyone! Is the next network specification planned after 0.12.1?

**zahary.** 10:29
<@!557201004060213248>, is the plan for Altona to have a properly detected genesis event by monitoring the deposit contract? And all the teams should just make regular deposits on chain?

**donschoe** 10:43
Yes

**donschoe** 12:31
which of the metrics is eth2stats client using for memory?

**donschoe** 12:31
`process_virtual_memory_bytes`?

**kiwi.eth** 16:16
https://github.com/Alethio/eth2stats-client/blob/master/watcher/metrics/metrics.go#L86

**kiwi.eth** 16:17
Looks like `process_resident_memory_bytes`


### 2020-06-22

**zahary.** 10:08
<@!557201004060213248>, would you recommend for the teams to wait for some kind of confirmation before making any deposits to the Altona's deposit contract? Since we have `MIN_GENESIS_ACTIVE_VALIDATOR_COUNT` and `MIN_GENESIS_TIME` specified, technically I don't see a problem if we submit our deposits today (Nimbus)

**donschoe** 10:15
My plan for today is checking in with all the teams to see where they are at. Last week I was asked for having more time.

**donschoe** 10:16
Also, I might redeploy the contract. So best course of actions right now is getting a coffee while I gather data 🙂

**zahary.** 10:18
Alright, but I guess nobody would mind if I make some test transactions later today just to verify that the contract monitoring works as expected?

**jgm** 10:21
<@!553610810652622860> just a thought: you may want to create your own test contract with a `drain()` so you can retrieve the Ether, in that case.

**zahary.** 10:26
sure, I know, but testing the precise deployed version doesn't hurt as well


### 2020-07-03

**sz3289** 08:34
Anyone know if etherscan.io has API for testnets?

**jgm** 08:40
https://beacon.etherscan.io for onyx
https://altona.beaconcha.in for altona

**jgm** 09:58
I've added some subgraphs to thegraph.com for some deposit contracts (specifically topaz, onyx and altona).  This allows for external tools to obtain deposit data (I'm using it in `ethereal` to check if there is already a deposit for a given public key, for example).

Usage is pretty painless.  A simple example:

```
$ curl -s --data '{"query": "{deposits(where:{index:\"217\"}){index validatorPubKey amount withdrawalCredentials signature}}"}'   https://api.thegraph.com/subgraphs/name/attestantio/eth2deposits-altona| jq .
{
  "data": {
    "deposits": [
      {
        "amount": "32000000000",
        "index": "217",
        "signature": "0xa0c9fbe39247866ca7ea1e60fbea0e59df81ebab9708b0b00c10a81c7c3607b74dd5be8a726b36e9dc350732941a2cbb0993fc0df63354b8173e3601fd7bae169b95e22a9c467da550bdd542cc1dc9759dcb9a8b78f96037ac6edaff38712d36",
        "validatorPubKey": "0x864c1d93f84ba7fd40a96ce590cafe9320a2495c8678625619268d61cdeb7be6f096d3980b416c5913a2daeb05f9a6d6",
        "withdrawalCredentials": "0x006d88730be93e7bbd894363ae9b5d03a16f0edf4d30d3e969b3efda66f9f3a4"
      }
    ]
  }
}
```

Change `altona` to `onyx` or `topaz` as you wish.


### 2020-07-04

**jongcapitalisk** 15:14
I'm trying to use Web3.js https://github.com/ethereum/web3.js to connect to any Ethereum node to get some data without running my own node. Is this possible? I tried some random nodes but none of them work. I keep getting an error `Error: connection not open on send` are there any general purpose demo nodes I can use to test? What IP/port should I use?

**jongcapitalisk** 15:15
Having to sync 500GB of blockchain history just to do some quick checks is overkill for me

**jongcapitalisk** 15:17
I just want to connect to some random testnet node, get the latest block (for example) and print the result

**jongcapitalisk** 15:20
Or is it possible to run some kind of light node which receives new blocks/transactions but doesn't hold onto the history?

**benjaminion** 15:37
<@!520281592522997761>  Infura has a free tier that is perfect for this use case. See https://infura.io

**benjaminion** 15:39
(You are in the Eth2 section here, mind you. Web3js will not work with Eth2, so I am assuming that you want access to an Eth1 node.)


### 2020-07-08

**jongcapitalisk** 00:23
<@!573787335796326400> Thanks I'll look into it


### 2020-07-21

**djrtwo** 03:05
After discussions with client teams, the next multi-client testnet (mainnet config including min validator numbers) will have a min genesis time of aug 4 (likely 1 or 2pm utc)
We'll also be showcasing "Launchpad" on this net, the educational deposit interface aimed at hobbyists.

I expect the deposit contract and config to be made public in next couple of days.

Note,  "min genesis time" is approximately the time the network will start _if_ min validator deposits are made prior to 48 hours before that time. Otherwise, the time will be triggered by meeting the min validator count whenever it does.

**Deleted User** 07:39
Does this testnet have a name? (asking for a friend)

**alex.g.t** 07:41
let <@557201004060213248> name it :p

**donschoe** 09:00
Our lovely Argentinian Ethereum community suggested _Medalla._ Let's do it?

**Deleted User** 09:10
`meh-dah-shah` for the argentinian spanish speakers. 🇦🇷

**Deleted User** 09:16
IPA: `me - ða - ʝa`

**worthalter** 12:06
We proposed the Medalla name based on the Medalla Milagrosa subway station in Buenos Aires. This is the first testnet that gives genesis validators a digital medal 🎖️ and.... we don’t notice this everyday but the idea of launching a PoS blockchain with thousands of validators using 4 different client implementations is quite miraculous as a coordination game 😛

**worthalter** 12:06
[attachment: image0.png]

**Deleted User** 12:54
Esta bien. Faltaba mas castellano en el mundo del cripto. Un abrazo a los hermanos argentinos.

**nolan.ross** 17:44
👀    https://i.imgur.com/JC5GRpE.mp4

**nanexcool** 18:15
This is amazing 😍

**prestonvanloon** 18:18
wow!

**philcares** 20:27
Me gustaria Milagrosa mas 😄


### 2020-07-22

**evanvanness** 05:33
i'm a line D maximalist and think line E is not the real subte

**donschoe** 09:39
is anyone from etherscan in here?

**jgm** 09:46
<@!534580969991176194> ^^

**donschoe** 10:55
is anyone here from rocket pool?

**donschoe** 10:59
and blockaction?

**protolambda** 11:02
Blockaction: https://discord.gg/ySPauhP

**_0xuser** 11:04
> is anyone here from rocket pool?
<@!557201004060213248> <@!405158743920345128> <@!332037095482720256>

**mariapaulafn** 11:07
Hey sorry for being a party pooper - I'm an Argentinian too and could the name NOT be part of a Parisian Catholic Legend? Medalla Milagrosa, the station, is named after this legend based in Paris. the main church is actually in Paris. 
And why does the name have to be a catholic one? Ethereum should not represent religion imho. 
Independencia (freedom) is a station too - and it means Independence, there's so many other stations to pick that are not religious or not representative of Argentinian stuff. (Yes just popped by to say this because i didnt feel i should post it on Twitter)

**mariapaulafn** 11:09
I get it you gave it a special meaning, but religious imagery representation on Ethereum?

**_0xuser** 11:09
<@!483338031143845888> Medalla is fine. Someone is always going to be "offended" no matter the name you pick.

**mariapaulafn** 11:10
its not about offending. its not representative of Argentina

**_0xuser** 11:11
It was just about picking  a name

**nocto4741** 11:11
The idea is not to represent argentina, it's just the name of a metro station, nothing more, nothing less.

**mariapaulafn** 11:11
you want to pay an homage to my country, that makes me happy, but do it right - why the need to porrtray religious imagery, religion brings rifts

**mariapaulafn** 11:12
but thanks for explaining, i came to offer perspective - seems people are not open to it, thats fine

**poojaranjan** 11:13
> and blockaction?
<@!557201004060213248> 👀

**protolambda** 11:19
<@483338031143845888> I appreciate your feedback. Everyone here has their opinion, don't take the words of a few as many. There's zero intention to make the name religious or political. It just happened to be something in the subway theme to correspond with a medal, I think. We'll think how we can improve it. The medal idea is particularly nice with the NFT work of other community members. Maybe <@411952680244740096> can comment

**mariapaulafn** 11:20
hey, <@!203220829473996800> i read his explanation, its super cool and witty, but the station refers to a catholic legend - medalla means literally medal but its not a station either, medalla milagrosa is, so i thought i could offer some historical/religious background before you label Ethereum as Catholic out of naivety 🙂

**paulhauner** 11:21
Well said <@203220829473996800>. I’m struggling to find English articles on “Medalla Milagrosa”, <@483338031143845888> could you please confirm this is an accurate translation?


https://en.m.wikipedia.org/wiki/Miraculous_Medal

**mariapaulafn** 11:21
Correct <@!361447803194441738>

**mariapaulafn** 11:28
As a lot of Argentinians, my family is Catholic. At the same time, I feel religion is something from the past and that Ethereum unites people with a new kind of lingua franca, tech. Contrary to any religions. So "its just a station" actually, if people wonder why the name, wont stand imho. Anyways, just my two cents, names matter a lot and this is a huge milestone.

**protolambda** 11:33
The "medal" is also (intentional or not?) referencing Olympic testnet. Maybe we can think of some other name that builds on that?

**paulhauner** 11:33
No resistance to a name change on my end. The effort to make the change is trivial on the Lighthouse side.

**jgm** 11:35
Could we just drop the Milagrosa part?

**mariapaulafn** 11:36
This is where I was confused, someone told me and I thought "this is just a word", if you name after subway stations then Medalla is not a station

**paulhauner** 11:37
> Could we just drop the Milagrosa part?
<@144468805697929216>  I support this purely so I don’t need to handle the whitespace 😅

**jgm** 11:39
Could have been worse, could have chosen "Chalfont & Latimer"

**nocto4741** 11:39
> We proposed the Medalla name based on the Medalla Milagrosa subway station in Buenos Aires. This is the first testnet that gives genesis validators a digital medal 🎖️ and.... we don’t notice this everyday but the idea of launching a PoS blockchain with thousands of validators using 4 different client implementations is quite miraculous as a coordination game 😛
<@!411952680244740096> I always thought it was  just Medalla.

**Deleted User** 11:39
Or just rekindle the meaning of the "medalla" name to be "it just means _medal_ in spanish"

**mariapaulafn** 11:39
> The "medal" is also (intentional or not?) referencing Olympic testnet. Maybe we can think of some other name that builds on that?
<@!203220829473996800> /s Berlin has an actual Olympiastadion station lol

**mariapaulafn** 11:40
jk please dont use that it was built by the uncool germans

**paulhauner** 11:43
Germans were pretty cool last time I checked... Have you seen their clubs?

**mariapaulafn** 11:45
> Germans were pretty cool last time I checked... Have you seen their clubs?
<@!361447803194441738> yes i have of course, the olympiastadion was built by the ones that started wars as propaganda

**protolambda** 11:45
What do others think about names related to Olympic, if we were to change it? Like Pyrgos (other end of railway to Olympia in Greece) or Alfeios (nearby river)

**paulhauner** 11:45
Oh yeah right, the Nazis. Did some Googling.

**Deleted User** 11:47
At least they didn't choose a _chilean_ subway name. We got some colorful characters there.

**Deleted User** 11:47
Believe me, I am an expert on unfortunate naming.

**Deleted User** 11:47
Ask <@!361447803194441738>

**jgm** 11:48
Most subway names will have history of some sort or another.  One reason I like Medalla is that it is, by itself, generic.

**jgm** 11:48
We could be trendy and get a GPT-3 generated name.

**mariapaulafn** 11:49
I don't feel great about coming here and annoying people, but im happy to contribute by checking historicals - in times of political unrest you sorta need to do this, people are rethinking history right now, its important Ethereum represents peace! 
I like Medalla alone, but that'd mean ditching the subway station name convention

**Deleted User** 11:49
Reminds me of this <@!144468805697929216> https://thedailywtf.com/articles/The-Automated-Curse-Generator

**Deleted User** 11:50
This guy was using japanese sounding random words. TLDR, lots of "sh*t" and "f*k*" over there.

**protolambda** 11:54
/s We rename it to "corona de laurel" 🙈

**paulhauner** 11:55
> Reminds me of this <@!144468805697929216> https://thedailywtf.com/articles/The-Automated-Curse-Generator
<@456226577798135808>  I’m down with “flargleblum”. Sounds like something from Hitchikers Guide. 😅

**Deleted User** 11:56
Here, metro de santiago, pick one http://www.orangesmile.com/common/img_metro_maps/santiago-map-metro-1.png

**mariapaulafn** 11:56
Grecia --> greece --> olympia

**donschoe** 11:56
> Could have been worse, could have chosen "Chalfont & Latimer"
<@!144468805697929216> 😆 😆 😆

**protolambda** 11:58
pronunciation is also a concern. I can spell the greek alphabet in a matter of seconds, but completely butcher it

**donschoe** 11:58
Whatever the name would be, we have to pick one _now_. I'd suggest dropping the subway and religious reference and just call it _medalla_.

**Deleted User** 11:59
+100

**donschoe** 11:59
Also, on that note, many will just call it "official" testnet or something, so the string used to name it will probably just play a role for client configurations

**Deleted User** 12:00
Is called `medalla`, because `medal`

**paulhauner** 12:00
> Also, on that note, many will just call it "official" testnet or something, so the string used to name it will probably just play a role for client configurations
<@557201004060213248>  yeah all our stuff is already just “medalla”. I only saw the rest of it a few hours after I did the naming.

**Deleted User** 12:03
At least we had this discussion here, so if anybody comes here to tell us about "medalla milagrosa", we just acknowledge and send the screenshots of the chat 😃

**donschoe** 12:11
https://github.com/goerli/medalla/pull/27

**donschoe** 12:12
will leave this open in case someone wants to veto

**butta** 12:14
at least we have a story to tell now about the testnet name

**butta** 12:15
> 👀    https://i.imgur.com/JC5GRpE.mp4
the poap doesn't have the Milagrasa part, we are set 😛

**torfbolt** 12:21
Actually all the Berlin based testnet names are abbreviations too, eg Görli for "Görlitzer Bahnhof". There's no station officially called Witti or Schlesi, so I think Medalla fits quite well into the scheme

**donschoe** 12:28
<@!97774605351010304> do you have that for all clients?

**butta** 12:28
yes

**butta** 12:29
if <@!323241195147100160>  wants to leak , he can

**butta** 12:29
(he designed them)

**worthalter** 13:09
Drop milagrosa and we just do medalla please thank you

**worthalter** 13:10
We even registered medalla.eth (it has the NFT of each client on it already) a couple weeks ago, milagrosa wasn’t part of the plan.

**worthalter** 13:11
I didn’t know what the medalla milagrosa was until this week - I’m not religious. We never intended to make it a religious thing at all. It’s just a funny name of an utterly funny station if you been there. Also it’s the third worst ranking subway station of Buenos Aires (google maps user ratings) out of like over a hundred.

**worthalter** 13:18
> i'm a line D maximalist and think line E is not the real subte
<@350513362423250945>  
There was a subtle pun on using an station name of the E line which is such an obscure line that most people never traveled in. Thanks Evan for triggering it 😂 argentinians will freak out like: “out of all the stations you had to use one of the E line”. The E line could disappear altogether and nobody would notice... aligned with the ephemeral existence of the medalla.testnet

**donschoe** 13:47
Done

**donschoe** 13:49
https://github.com/goerli/medalla#why-do-you-call-it-medalla

**torfbolt** 15:03
There's still lots of "Medalla Milagrosa" mentions in the repo though..

**philcares** 15:18
If "Schlesisches Tor" is Schlesi and "Wittenbergplatz" is Witti, why not call Medalle "Medi" 😄

**philcares** 15:18
"The Medi testnet" sounds nice^^

**philcares** 15:19
short, easy, generic

**torfbolt** 16:57
Sounds like an ambulance service 🚑

**torfbolt** 16:57
😉

**ajsutton** 19:56
> <@!557201004060213248>  yeah all our stuff is already just “medalla”. I only saw the rest of it a few hours after I did the naming.
<@!361447803194441738> I knew about the two word name and just called it "medalla" in Teku anyway because I just wasn't going to deal with the support queries a space would involve.

**worthalter** 20:52
Pragmatism over all

**Deleted User** 21:11
<@!645357884300853258> https://github.com/goerli/medalla/pull/29/files

**donschoe** 21:31
coindesk announced already .... 

https://www.coindesk.com/ethereum-2-0-developers-announce-final-testnet-before-network-launch?amp=1

**donschoe** 21:32
I guess this is the way now 😂

**halfinney.** 21:32
I am surprised it took so long for them 😂

**terencechain** 21:42
Preston is the official eth2 model

**djrtwo** 21:44
Lol

**djrtwo** 21:44
I "leaked" it here monday. Dropping a blogpost about it tmw


### 2020-07-23

**jgm** 09:17
Will medalla be mainnet config?

**ajsutton** 09:25
Mostly, the min genesis time, deposit contract and most importantly genesis fork version constants are different.

**donschoe** 09:41
Yes, it's the minimum possible derivation of mainnet.

**jgm** 09:42
Thanks

**donschoe** 09:42
There is a diff to mainnet here: https://gist.github.com/q9f/941b2621214d05ef8759abde30e4f9ef

**donschoe** 18:58
we might want to double down on that issue https://github.com/ethereum/eth2.0-deposit-cli/issues/52

**terencechain** 19:04
I'll try it myself now

**donschoe** 19:27
do we have any other tools that allow key generation that maybe do not require python?

**jgm** 19:28
ethdo (requires go, and you'd have to compile it yourself on osx)

**raulj** 19:39
Hi <@!557201004060213248> do you want hierarchical key generation? should the keys be in the EIP-2335 keystore format?

**raulj** 19:39
Would recommend ethdo. We are still finishing up our accounts revamp in Prysm and it isn't 100% ready yet

**protolambda** 19:42
https://github.com/protolambda/eth2-val-tools
NOT recommended for mainnet. But very convenient for testnets

**donschoe** 19:42
I'm reviewing the deposit-cli and it does not install on ArchLinux and I saw that it also fails on MacOS, that's why I'm asking.

**jgm** 19:44
ethdo has pre-compiled linux binaries https://github.com/wealdtech/ethdo/releases


### 2020-07-24

**ajsutton** 04:33
For the record, deposit-cli installed and worked fine on MacOS once I used a virtualenv so it wasn't trying to install to a system folder. I assume I could have also installed it with `sudo` but that didn't seem like a great idea. My experience registering a validator with LaunchPad was very good overall and I'm really keen to see an instance up and running for Medalla.

**raulj** 04:38
Hey guys, the launchpad site is shaping up very nicely. However, didn't have a very positive experience once I had to reach the page that asked the user to install python 3.7 + and the deposit util. Will there be one-click binaries we can just download and run instead? From our experience with operating the Onyx testnet, this will turn-off a huge amount of users, likely over half of the people trying the launchpad, if there are no simple binaries to run

**raulj** 04:38
Some of our teammates also had issues with the installation steps

**hsiaowei** 07:59
(Sorry I’m afk today, quickly replying here)

There is a `venv` quick start command:
`make venv_deposit` for the virtualenv users.

I think the idea of installing from source code was for making sure the source is legit (from GitHub though) <@550420431744794624> ? But I agreed with <@311971895828283393> that it’s not the best for user experience... 

<@340345049063882753> I also saw the `sudo` solution and also don’t think it’s good for installing a crypto tool with sudo. 😢

Three solutions I see:
1. Convert it to binaries 
2. Use virtualenv, but it requires user to know some venv troubleshooting knowledge if they stuck
3. Add sudo to the script 😓

**ajsutton** 08:09
Personally I'd say have a binary option available for users who are happy to trust it, and that then gives some leeway to have the compile from source instructions a little more complex using venv.

**mpetrunic** 09:31
> Personally I'd say have a binary option available for users who are happy to trust it
How about signing binaries and providing checksum instead of trusting blindly 😅

**carlbeek** 09:32
Signing the binaries only works if the user trusts the PK. Eg. Prysm's signing is cool, but it has the same chicken and egg problem with the PK

**mpetrunic** 09:33
I think most users trust PK used for signing geth binaries (from build server)

**ajsutton** 11:12
Most users are happy to trust a binary download yes. Some will actually check the signature (more should) and a very few will actually verify the signature against a known good source (rather than happily accepting a hackers signature). But the real point is that users can make that choice themselves.

**djrtwo** 12:43
I'm a bit torn here.
being able to get something running on the command line is almost the bare minimum requirement we're willing to accept for technical competency for running a validator
some % drop-off there isn't necessarily a bad thing

**donschoe** 13:23
it's not about running something on the command-line but rather untangling python's not so optimal way of managing dependencies and installing binaries.

**donschoe** 13:24
I will personally rather use the tooling provided by the clients than the python deposit helper, this does not necessarily mean, I don't know how to use the command line

**donschoe** 13:25
downloading a binary seems the best option here, you still would have to use the command line. you can even add a checksum check to the launchpad instructions

**donschoe** 13:26
and tell users to abort in case it fails

**donschoe** 13:28
maybe it alao openly lists alternatives such as the prysm or lighthouse launchpads

**donschoe** 13:28
or points to furrher documentation for "advanced" users

**donschoe** 13:29
so in case people have issues the the cli, they can be assisted in finding alternatives

**butta** 15:24
we just launched https://beaconcha.in/poap 
and linked the discord channels for all clients in the table at the bottom so new users can enter the community more easily 😇

**terencechain** 15:34
Nice! What do we use to prevent the same validator uses all 5 graffitis?

**butta** 15:53
nothing, it’s gamable, there are generally no incentives on a testnet :/

**josephdelong6462** 15:56
Maybe filter graffiti coming from the same validator? Not perfect but it will prevent the obvious attack

**djrtwo** 15:57
yeah, the script should def just use the 0th graffiti from a given validator

**djrtwo** 15:57
don't want to double count vals anyway. could end up with more poaps than vals if so!

**butta** 16:12
> Maybe filter graffiti coming from the same validator? Not perfect but it will prevent the obvious attack
we have some ideas but i don't it's wise to share them here 😄

**philcares** 17:17
> The tokens will be distributed via a mechanism called a merkle drop. This is like an airdrop, but badges are only distributed to those who actively claim them reducing state bloat and chain congestion.
> 
> This is like an airdrop, but badges are only distributed to those who actively claim them, reducing state bloat and chain congestion.

You have that twice in your explanation text. <@!97774605351010304>

**butta** 17:23
ah ty


### 2020-07-25

**ryg9705** 08:38
Anyone has some spare GöETH for 0x9139D8bDEe55EF9dB8239160192280963aAFE9Ef? Want to fund the last of my 10 new validators, but can't trick the existing faucets into giving me more GöETH anymore.

**donschoe** 09:50
yes

**ryg9705** 11:59
> yes
<@!557201004060213248> Thanks. Will keep some for Medalla and run 10 validators there as well. If possible one of each client. 🙂

**donschoe** 12:27
perfect 🙂


### 2020-07-27

**hsiaowei** 15:08
Re: deposit-cli binaries

**deposit-cli v0.2.1 pre-pre-release**

Hey! If you have time and machines with Windows or non-Ubuntu Linux distribution, ...
I'd be very grateful if you can help test if the deposit-cli binaries work for you: https://drive.google.com/drive/folders/1oJ0VVJKblSzf5kRbRw-5bzBZdlO39hS9?usp=sharing

* MacOS 64-bit: eth2deposit-cli-0.2.1-darwin-amd64.tar.gz
* Linux 64-bit: eth2deposit-cli-0.2.1-linux-amd64.tar.gz
* Windows 64-bit: eth2deposit-cli-0.2.1-windows-amd64.zip
---
How to execute it:

MacOS or Linux
```sh
./deposit --num_validators=1 --chain=medalla
```

Windows
```sh
deposit --num_validators=1 --chain=medalla
```

p.s. known issue:
- `AppleDouble encoded`: please run `deposit` file instead of `_deposit`
- I'll add network (chain) option to the cli (now default to `mainnet`)

**terencechain** 15:15
<@!415109946682769408> verified it works on mac os 10.15.3

**butta** 15:16
<@!363800010518822915>  did you enter the keystore on the launchpad?

**butta** 15:16
https://discordapp.com/channels/595666850260713488/736377302446768179/737326637603094548
getting `invalid key`

**hsiaowei** 15:19
<@!97774605351010304> Hey! Have you set `--chain=medalla`?

**butta** 15:20
ah, don't think so, thx

**benjaminion** 16:40
<@!415109946682769408> I tested the deposit binary on Windows and all went well 😀 I created 64 deposits, and it was kind of slow, but got there eventually.
(I can't say the same for registering the resulting deposits via the Launchpad, unfortunately - trying to send 64 deposits turned into a kind of Metamask hell - I have 64 MM popups now, and I have no idea what's going on!)

**benjaminion** 17:21
Finally got there after 40 minutes of clicking on Metamask 😂 Not critical, but the final Transactions page is showing 9 out of my 64 Txs as not yet confirmed, although they all show as confirmed according to Alethio and Etherscan.

**benjaminion** 17:24
Oh no! I tried reloading the final page that links through to the different clients (I wanted to see if the presentation order is randomised 😀) and it dumped me right back to the start. There seems to be no way back there without making another deposit. How can I find out what the Teku link says?

**terencechain** 17:31
https://medalla.launchpad.ethereum.org/teku

**terencechain** 17:31
Appending the client name after will get you there

**hsiaowei** 18:05
> deposit-cli v0.2.1 pre-pre release binaries

Replace the Google drive with GH issue: https://github.com/ethereum/eth2.0-deposit-cli/issues/67

**d33psp33d** 20:38
Hi All

**d33psp33d** 20:39
Per https://medalla.launchpad.ethereum.org/generate-keys Instruction #4 4. Generate deposit keys using the Ethereum Foundation deposit tool
$ sh deposit.sh   returns 'sh' is not recognized as an internal or external command,
operable program or batch file. on windows 10 using anaconda, and python3.7.
my pip ver is pip 20.1.1
my python version is Python 3.7.4
my terminal is anaconda 3

**protolambda** 20:55
sh is a shell utility used in linux. For windows you will need something else

**d33psp33d** 20:57
This is the instructions given when you click the windows option from instruction #2 `Choose your current OS so we can tailor the instructions for you.`

**protolambda** 21:01
I'm not sure, I haven't used windows for ages, but `sh` may still be available from within mingw64 (installed with git for windows) I think. There are probably other options too though. Someone from the deposit launchpad may know. <@!415109946682769408>

**d33psp33d** 21:02
I have git installed. I tried running the cmd from windows cmd, python anaconda terminal, and git terminal.

**protolambda** 21:07
maybe just run `./deposit.sh` (from within the directory that contains the script)

**d33psp33d** 21:14
Doesn't seem to be generating validators or keys when I do that. It simply attempts to open the files with git bash I think, it closes the window instantly.

**protolambda** 21:15
If you run it without arguments, it should wait for user input. Maybe it's just exiting early with no inputs. I'm sorry, not familiar with windows. Someone else may be able to help

**djrtwo** 21:16
<@!737402544955064360> There's been a lot of feedback on windows being tough to use. I expect some better instructions and issues fixed in the next few days

Really sorry it's been a headache today

**d33psp33d** 21:19
<@!291925846556540928> Many thanks, will circle back. <@!203220829473996800> many thanks for all your suggestions! When I ran it without arguments, it opened the open file utility, where you select which program you want to open it with. I selected git.


### 2020-07-28

**jc6763** 05:49
Try these binaries https://github.com/ethereum/eth2.0-deposit-cli/issues/67#issue-666482444 Also let’s try to use specific testnet channels like <#736377302446768179>

**jc6763** 05:59
Anyone want to pin a msg describing the different testnets and their specific channels?

**donschoe** 07:56
It's all in the readme. https://github.com/goerli/medalla

**0xmarian** 12:25
> Try these binaries https://github.com/ethereum/eth2.0-deposit-cli/issues/67#issue-666482444 Also let’s try to use specific testnet channels like <#736377302446768179>
<@!527027407228502037> Linux 5.7.9-1-MANJARO x86_64 20.0.3 Lysia 👍
[attachment: unknown.png]


### 2020-07-29

**edsonalcala** 07:27
Has anybody got any resource to run Beacon and validator clients in Raspberry devices?

**edsonalcala** 07:27
I'm getting ready
[attachment: Image_from_iOS.jpg]

**ryg9705** 07:36
<@!323945712674930688> I'm running lighthouse on my aarch64 dev boards as it's the easiest to install on non-amd64 architecutre. Just takes about an hour to compile but you can then just copy the binary to your other devices. Teku was also pretty easy to build. Prysm is a bit difficult, because you first need to get bazel to work on aarch64.

**ryg9705** 07:37
Lighthouse and Teku is pretty much just like installing on any other device.

**edsonalcala** 07:51
nice !!

**nishant0** 07:56
<@!134118181710200833> you can alternatively just use our compiled binaries 
https://github.com/prysmaticlabs/prysm/releases/download/v1.0.0-alpha.16/beacon-chain-v1.0.0-alpha.16-linux-arm64
it would save you the having to build both bazel and prysm

**nishant0** 07:57
all arm64 binaries for our  validator/slasher can be found here:
https://github.com/prysmaticlabs/prysm/releases/tag/v1.0.0-alpha.16

**ryg9705** 08:11
<@!476250636548308992> Perfect. Do you also have aarch64 Docker images on Google Container Registry? I also have a small bare metal kubernetes cluster that I would like to run them on.

**nishant0** 08:17
Ah unfotunately we do not have arm64 docker images yet

**nishant0** 08:17
there are some blockers to having that for now

**nishant0** 08:18
<@!399309815517544451> knows best about this

**prestonvanloon** 14:21
We don't provide arm64 docker images and don't have a plan to provide them at this time <@!134118181710200833>. Are you running a bare metal k8s on raspberry pi? That's really cool! I think the best approach could this could be a really simple docker image that calls `./prysm.sh beacon-chain`, you can set the environment variable USE_PRYSM_VERSION to pin to a specific version. Or you could prepare the docker image with the compiled arm64 binaries. Let me know what you think

**ryg9705** 18:42
<@!399309815517544451> I have 5 Rock64's and a handful of ODROID boards in my cluster. Surprisingly easy to set up. Just need to use MetalLB as load balancer. I think copying the compiled binares into a docker images is the best approach. Thanks for that suggestion!

**prestonvanloon** 18:42
Any time!


### 2020-07-30

**donschoe** 13:55
can we have a launchpad channel?

**trent_vanepps** 14:35
+1 to <@557201004060213248>

**trent_vanepps** 14:37
where is the launchpad github repo?

**trent_vanepps** 14:38
or rather, the hosted site

**_0xuser** 15:02
<@420951281910284289> https://github.com/ethereum/eth2.0-deposit
https://medalla.launchpad.ethereum.org/

**protolambda** 15:26
<@!557201004060213248> The main purpose of the discord is to provide a platform for devs and researchers to talk about their work. If we start a launchpad channel, maybe it should just be the key-management channel if it is technical. For tech-support for regular users, and collecting feedback, I think it is better to have a different channel or discord server. I will ask the people building the launchpad if they are working on something already, and/or maybe other community members will lead this support effort.

**torfbolt** 15:47
There is already an "ethstaker" discord server, which as far as I understand is meant to provide user support

**djrtwo** 15:48
I chatted with the ethstaker folks yesterday, and they are very happy to host general validator community support there 
https://invite.gg/ethstaker

I think the ethstaker discord in addition to the client specific discords will be the best places to direct the (what will be an increasingly large) validator conversation

**butta** 16:56
> There is already an "ethstaker" discord server, which as far as I understand is meant to provide user support
<@645357884300853258>  we will try, but for the feedback we still need the launchpad devs to join. We can create a launchpad channel there

**torfbolt** 17:03
Makes sense, there will be not only user support, but also technical questions & discussions


### 2020-07-31

**donschoe** 08:33
I'm not suggesting to make that a tech support discord, but rather a place to discuss the work that needs to be done working towards mainnet launch.

**donschoe** 08:33
Will just use the existing channels


### 2020-08-19

**notmcd** 07:50
Is an incentivized large scale testnet planned before the mainnet realease? Attack nets are maybe fine for finding some form of bugs, but they don't attract massive community involvement. Could also avoid the problem of a low participation rate that Medalla is currently having.


### 2020-09-28

**donschoe** 08:40
is it possible to recover a deposit with invalid signature?

**nishant0** 08:41
If the signature is invalid, the deposit is pretty much burned

**donschoe** 08:41
ok that's not good xD

**nishant0** 08:41
yeah lol

**arnetheduck** 09:12
time to start cataloguing the ways you can lose your funds?

**nishant0** 10:21
probably useful for potential stakers, things that immediately come to mind:
- Bad deposit signature
- Bad withdrawal hash
- Double signing attestation/blocks
- Lose access to validating/withdrawal keys ( although this maybe too obvious).

**jgm** 10:30
Could also add sending to incorrect contract address, depending on where you want to draw the line.

There are areas that aren't losing funds, but losing access to funds with no benefit.  For example:
  - sending multiple deposits >32 Ether to the same validator pubkey
  - sending <32 Ether to a validator pubkey
  - exiting a validator


### 2020-09-30

**donschoe** 08:49
Would there be any interest at the Eth2 client teams to have a call on release management and different strategies to ship stabilized code? I could prepare something and we can rule out common issues and assist working towards more stable mainnet releases.

**jgm** 12:21
`ethereal` v2.3.23 has support for zinken, and https://thegraph.com/explorer/subgraph/attestantio/eth2deposits-zinken is live

**djrtwo** 20:20
<@557201004060213248> good idea! Happy to help where possible


### 2020-10-01

**zahary.** 10:46
I've always imagined that we'll be shipping regular OS packages. Some additional things to consider is how the upgrade procedure can ensure that the validators will experience zero downtime and also how to support roll-back to a previous release in case some problems are encountered.

Auto-update will be a contentious topic I imagine


### 2020-10-14

**jemenger** 22:56
I wrote an article about checksumming a dapp like the Launchpad. This is not released widely yet so please give me some feedback, especially if you think this won't work very well. https://jpitts.medium.com/how-to-checksum-a-dapp-e865d952310c

**protolambda** 23:02
If you can link to a gist with the actual contents between the pipes in the final command, that would be nice for context. To read what the summary actually looks like, instead of just straight from input URL to output checksum

**jemenger** 23:04
Oh that is a good one!

**protolambda** 23:05
Also, if the summary contains relative paths, it may be reproducible with a local clone.

**protolambda** 23:06
Nice start on this though 👍

**jemenger** 23:06
Thx, y will definitely keep trying to get to that, reproducing the result from git commit is ideal.


### 2020-10-15

**jemenger** 03:06
Here is the gist demonstrating the component commands (between the pipes): https://gist.github.com/jpitts/73acca4969fcb3ddd8a62d2666d116ed


### 2020-10-22

**proofofjk** 14:13
Hey, are there people interested in launching a new testnet? I saw that it's expected for Medalla to start reaching finality from November 3rd, but it's been just a huge setback for us to wait to test some of our products.

**jgm** 14:25
Launching a new testnet isn't hard, but probably not worth doing until the 1.0 spec is in place as it'll just be abandoned and we'll have another bit-net to have to look after

**proofofjk** 14:27
Any ETA on when the 1.0 spec would be in place?

**jgm** 14:36
Hard to tell.  There is this https://github.com/ethereum/eth2.0-specs/milestone/5 linked from https://github.com/ethereum/eth2.0-pm/projects/1#column-10551129 but there has been very little movement on it in the past month

**proofofjk** 15:36
We might be getting our own private one going. We want to get real people testing out our platform, but without Medalla going, can't really put it to the test 😦

**jgm** 15:55
If you're after them joining you with their own beacon nodes things are a fair bit more difficult (you'll need a custom config).  If it's just showing off a UI with you having complete control of the beacon nodes you could fire up a testnet.


### 2020-10-23

**donschoe** 08:42
> We might be getting our own private one going. We want to get real people testing out our platform, but without Medalla going, can't really put it to the test 😦
~~What about using Zinken?~~ Edit, D'oh!


### 2020-10-26

**proofofjk** 12:41
We ended up spinning up our own private testnet Fishnet for now 🐠 
Thank you guys for the suggestions! Also, if anyone needs a private testnet to play around with, please let me know. We're happy to have a few more fishes on our Fishnet 🙂


### 2020-10-28

**notmcd** 22:01
> Is an incentivized large scale testnet planned before the mainnet realease? Attack nets are maybe fine for finding some form of bugs, but they don't attract massive community involvement. Could also avoid the problem of a low participation rate that Medalla is currently having.
<@694794553248448573>

**ajsutton** 22:06
An incentivised testnet would be one that uses real money.  But that *is* mainnet.

**notmcd** 22:12
Why?

**notmcd** 22:13
Other projects have or had incentivized testnets and their main net benefited from it


### 2020-10-29

**donschoe** 09:35
In a way, mainnet is the incentivized testnet.

**superphiz** 13:16
I've been committed to this worldview since the moment I heard it.

**pieterastra** 13:20
ETH2 phase 0 is a testnet in all but name - no smart contracts, no withdrawals, just a large scale incentivized test for the PoS beacon chain

**alex.eth** 13:30
I think that's good... actually adding the word "testnet" to it wouldn't be appropriate since real value is at stake.

**pieterastra** 20:23
Yes, that could rub people the wrong way.
And phase 0 is still a big step and technological achievement in its own right


### 2020-10-30

**donschoe** 15:26
> I think that's good... actually adding the word "testnet" to it wouldn't be appropriate since real value is at stake.
I proposed the term "mainnet candidate" in the past to emphasize this is the real thing but could still be discarded in case it goes horribly wrong.

**arnetheduck** 16:17
"discarded"?

**Deleted User** 18:13
What is meant by the word "discarded"? Can ETH2 be also discarded - after it is live in production for like 6 months (and everyone switched to it)?


### 2020-11-11

**notmcd** 10:35
what's the issue with nimbus nodes sometimes not proposing blocks on toledo?

**arnetheduck** 11:56
some of the nodes are running an out-of-date version that's missing a fix for an issue that was introduced while optimizing eth1 mainnet monitoring


### 2020-11-12

**ppf.** 11:38
btw it is super easy to compare client-versions on toledo since its permissioned and graffiti include version-numbers. just use the dashboard and search for the versions.


### 2020-12-04

**potuz** 09:30
Was there data from the medalla-data-challenge showing differences in block proposal rewards across clients?

**potuz** 09:31
Per proposed block and normalized by `bsse-reward`


### 2020-12-08

**sky.cactus** 10:12
What is the easiest ETH2 client to get up and running on a local private testnet?

**sky.cactus** 10:13
Or a public testnet I suppose, if ETH on such testnets is readily available.

**jgm** 10:33
Pyrmont is the current testnet, easy enough to get going. The deposit contract is in goerli so you need ETH on there (I can send you some of you don't have any)

**jgm** 10:34
Private network, prysm has an interop mode that can be spun up easily but it's more for beacon node and validator client testing than a general net

**sky.cactus** 10:38
I can probably make goerli work.  What ETH2 client is easiest to get up and running on Windows (ideally without a dev environment)?

**jgm** 11:24
Haven't used Windows myself, but I believe that lighthouse comes as a single binary so that would be pretty easy.

**sky.cactus** 11:45
Bleh, appears that Lighthouse only works if you have WSL, so doesn't meet my "no dev env needed" requirement.

**sky.cactus** 11:49
Bleh, it appears that all 4 require dev environments.  😢

**jgm** 11:50
No docker or similar available to you?

**sky.cactus** 11:50
This isn't for me, it is for training purposes.

**sky.cactus** 11:50
Minimizing dependencies will make training go *way* smoother, so I was hoping to find an ETH2 client that didn't require any sort of dev environment (just a base Windows installation).

**jgm** 11:52
Sorry, in that case out of my area of expertise.

**sky.cactus** 11:52
Appreciate the help none the less, you at least pointed me in the right direction.  🙂

**nishant0** 12:59
<@!301186049323958275> If you need native windows binaries, we do have them 
https://github.com/prysmaticlabs/prysm/releases/download/v1.0.4/beacon-chain-v1.0.4-windows-amd64.exe


### 2020-12-09

**sky.cactus** 08:44
<@!476250636548308992> Double click and run, no environmental setup necessary?

**nishant0** 08:45
You will need the eth1 node to start off the beacon node

**nishant0** 08:45
double click and run would be possible otherwise


### 2021-03-09

**donschoe** 09:31
I want to discuss Prater on Thursday, just FYI https://github.com/eth2-clients/eth2-testnets/pull/40


### 2021-03-11

**potuz** 12:24
I suppose these may be ignored because of the watch window, but still wanted to test, and the transactions go fine to the deposit contract https://goerli.etherscan.io/tx/0x3b3892394377ad56644cb9cf80ac008d4ae103962380859dff98848bbe3a56b2


### 2021-03-12

**potuz** 00:14
<@203220829473996800> did you just deposit?

**protolambda** 01:36
Not me

**potuz** 11:39
Could have sworn it was you, it was an account with over 18K deposits to a contract, I assumed it was pyrmont, but a few pages down it is a different one. Some pool then


### 2021-03-15

**donschoe** 08:50
I start handing out keys for Prater today

**donschoe** 09:39
DM if you believe you should have a genesis key


### 2021-03-16

**ppf.** 14:55
I do not understand the preloaded genesis-state, will we be able to read deposits from the görli chain?

**protolambda** 15:02
Yes, you will be able to read deposits from goerli (after genesis). Everything will be the same, except that the first 210k validators don't have actual deposits.


### 2021-03-17

**nishant0** 03:45
I dont think it would be that simple at least with an unmodified deposit contract. If we end up pre-loading deposits into the genesis state, there is no way to add in new deposits into goerli without some out of band logic to account for the preloaded deposits.
ex:
https://goerli.etherscan.io/address/0xff50ed3d0ec03ac01d4c79aad74928bff48a7b2b#code

in the currently deployed contract on goerli, new deposits would have an index starting from 0 , which would clash with the current validator set.

**ajsutton** 03:49
The deposit index doesn't necessarily match the validator index though.  You might have invalid or partial deposits for instance. So the next deposit index to expect is 0 and the next validator index to assign will be 210k + 1.

**ajsutton** 03:50
It's unusual to have it that way around - the common case is the next deposit index being greater than the next validator index.

**nishant0** 03:58
I am not sure if it will be that simple in this case, especially in the context of eth1 voting and processing new deposits, will have to look more and see if there are issues with determining the correct deposit root with new deposits.

**ajsutton** 04:00
Yeah it's definitely a new case we're hitting.  Theoretically I'm pretty sure it should work.  Whether it does in practice I'm less sure. 🙂

**nishant0** 04:03
Yeah that is always the worry haha , lets see how it goes after the first voting period

**donschoe** 10:45
What's the difference of "PreGenesis Local ENR" and L"ocal ENR" in Teku? I'm setting up Prater bootnodes.

**protolambda** 11:33
Pre genesis the validator root isn't known yet, so it defaults to a zeroed root, and results in a different fork digest which nodes will have in the ENR until the genesis state is known.

**protolambda** 11:33
So I think that's the difference in Teku, correct me if I'm wrong

**protolambda** 11:35
Validator root is listed in the PR I made to the Prater doc. In case you need it anywhere. My eth2-bootnode tool accepts it to compute fork digest with for example

**ajsutton** 20:56
Yep, that's right.  Either ENR should work fine but since the genesis one is known may as well use the "Local ENR".  I *think* after the first startup only the "Local ENR" is shown but I could be wrong on that.


### 2021-03-18

**donschoe** 08:58
Ok

**donschoe** 08:59
Bootnodes are now available in testnet repository

**butta** 20:06
finality issues on pyrmont 😦

**raulj** 20:06
maintenance going on

**butta** 20:06
ahh

**raulj** 20:07
but we are only 16% of the network though

**potuz** 21:11
yeah but pyrmont has been hovering at 85 for a long time, or even less, so just one client down stops finalization

**raulj** 21:11
sorry guys, we have some really important things we're workin on fixing

**jgm** 21:20
That's okay, prater is where it's at 😆

**ajsutton** 21:27
I mean, technically Prater isn't finalizing currently either... 😄


### 2021-03-22

**potuz** 10:23
Ah no, stupid me, it was <@144468805697929216>

**jgm** 10:36
What what?

**protolambda** 12:21
About deposits/keys: I think we still have 1k (out of 210k) genesis keys left to distribute for tomorrow. If anyone likes to experiment with more keys, let me know.

**jgm** 12:25
I can take them if no-one else wants them.

**potuz** 13:03
There are three deposits now on the deposit contract, the second one seems from your address, I thought it was proto originally

**butta** 21:17
https://prater.beaconcha.in/

**butta** 21:17
genesis data not correct yet but the rest should be


### 2021-03-23

**donschoe** 09:00
> _genesis data not correct yet_

how dare you!

**donschoe** 09:14
`genesisIn=4h46m17s542ms879us374ns`

**donschoe** 09:14
😄

**ppf.** 11:04
[attachment: unknown.png]

**protolambda** 11:42
Opened a channel for the new testnet: <#823882674446794752>


### 2021-06-30

**yash2021** 05:32
does anyone know how to get some goerli coins? I tried prysm discord but I'm not able to request there.

**tqpcharlie** 15:56
https://faucet.goerli.mudit.blog/


### 2021-08-07

**leakyrelu** 05:15
where can I get rinkeby eth

**leakyrelu** 05:16
the official faucet doesnt work for me lol it keeps saying URL not supported

**frian** 05:16
I like to use this one 
https://www.rinkeby.io/#faucet

**leakyrelu** 05:16
yep that one doesnt work for me

**leakyrelu** 05:16
URL doesnt link to supported services

**frian** 05:16
I just make a quick Twitter post, copy the URL to the Twitter post and input it into the textbox

**leakyrelu** 05:16
not sure why

**leakyrelu** 05:16
ohh

**leakyrelu** 05:17
ok ill go do that

**frian** 05:17
does it still not work?

**frian** 05:17
okay for sure

**leakyrelu** 05:17
didnt know opensea didnt support kovan

**leakyrelu** 05:18
yep, that worked thanks


### 2021-08-18

**djrtwo** 22:06
We're going to deprecate <#778633028451696680> and <#823882674446794752> channels and condense just into <#595701053161209866> as part of the server cleanup

**djrtwo** 22:06
and a reminder! Pyrmont fork is happening at 12PM UTC *tomorrow* August 19th


### 2021-08-19

**philcares** 11:52
Has Pyrmont forked successfully?

**ryg9705** 11:54
1 Epoch to go

**ryg9705** 12:00
Fun fact if you Google Image Search "Fork" first page will contain an Ethereum Logo. At least for my location.

**ajsutton** 12:01
Pyrmont just ticked over.  We think the explorer may have failed but the chain is progressing well so far.

**ajsutton** 12:30
Head's up, there's a plan to test slashing validators on Pyrmont. Don't panic. 🙂

**potuz** 15:04
Is anyone looking at sync committee participation? Perhaps <@144468805697929216> ?

**jgm** 15:07
pyrmont is trickier than the devnets due to the lack of knowledge about which clients are at which validator indices, and of course who has and hasn't upgraded, but I'll see what I can do.

**potuz** 15:12
Oh but just knowing if there's an overall participation would be something. I'm told that eth1 voting is being pretty mixed too

**potuz** 15:13
Also I think on pyrmont you can either restrict measurements to the first 100K indices or ... Bah the second option is too bad

**potuz** 15:22
but it seems to be 100% in the sense that it agrees with attestation participation

**potuz** 15:23
so the clients are doing a good job: people running the clients are participating well. It's a pity that it's hard to test this one since the committee will change only in 27 hours

**jgm** 15:29
If you compile `ethdo` from master then there it will dump basic info on a per-block basis, e.g.:
```
$ ethdo block info --verbose  | egrep -a -A 2 'Sync aggregate'
Sync aggregate: 452/512
  Contributions: ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✕✓✕✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✕ ✓✓✓✓✕✓✕✓ ✕✕✓✕✓✓✓✓ ✓✓✓✓✓✓✓✓ ✕✓✓✓✓✓✕✓ ✓✓✓✓✓✕✓✓ ✓✕✓✓✓✓✕✓ ✓✓✓✓✓✓✓✕ ✓✓✓✓✕✓✓✓ ✓✓✓✓✕✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✕✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✕✓✓✕✓ ✓✓✓✓✓✓✕✓ ✓✓✓✓✓✓✕✓ ✓✓✓✕✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓✓✓✕✓ ✓✓✕✕✕✓✕✓ ✓✓✓✓✓✓✓✕ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✕✓✓ ✓✓✓✓✓✓✓✓ ✓✓✕✕✓✓✕✕ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✕✓✓ ✓✓✓✓✓✓✓✓ ✓✓✕✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✓✕✓✕✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✕✓✕✓✕✓ ✓✓✓✓✓✓✕✓ ✕✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✕✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✕ ✓✓✕✓✓✓✕✓ ✓✓✓✕✓✓✓✓ ✕✓✓✓✓✕✓✕ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✕✓✓✕✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✕ ✓✓✓✓✓✕✕✓ ✓✕✓✓✕✓✓✓ ✓✓✓✓✓✓✓✓
  Contributing validators: 36638 62908 91018 21416 4589 20442 65761 14282 14024 84380 10484 120361 4002 65365 27906 89441 32949 85385 51039 821 85727 14098 26242 7005 97738 7771 2731 40113 3154 71043 19145 90909 119241 97917 3263 43441 61747 28167 20361 32711 49815 81407 66000 6100 86058 26972 45949 83048 46475 72542 48931 29922 62218 105637 78849 51097 26506 78353 58645 37678 5724 55079 34659 70676 61674 112098 68480 24428 10584 48229 99624 59994 19682 47601 53298 75319 12724 71109 30022 35818 84017 60616 53586 32886 5177 66955 66594 25331 19143 77810 19071 91750 44136 53477 28523 43849 78500 58322 33468 37754 76974 35044 44266 604 83564 4565 97495 28753 12515 57356 33765 23596 98957 76351 33212 63973 54995 98660 69882 25659 10051 20132 35212 85355 18788 6857 34279 59111 14614 51423 92805 96395 126836 6103 37197 37508 9701 61515 77595 7256 11398 94120 90736 70398 44424 38518 125987 23704 53168 83575 620 45242 95616 47840 99009 88972 399 122688 35616 21604 9256 90397 33900 80577 24367 88368 25649 59294 83103 21318 22700 68056 70935 89148 99487 90716 19470 125885 97262 53039 60741 56176 98211 97046 98251 93967 73561 62660 11311 78445 77121 3651 97613 100422 7032 49976 4120 84076 9030 112726 78638 25028 77239 87998 21535 8380 77178 85239 92238 92370 33484 86669 97087 41704 11792 46815 5024 10004 12340 73230 29100 83123 1385 60209 64258 66053 49273 19192 119203 43472 52201 12088 96138 4507 117891 33180 97695 25281 37051 84297 35505 119564 88978 86270 60248 59830 79564 49541 33182 54948 73722 48951 96646 57120 93973 10795 83306 121840 57716 53558 43851 49001 30228 82183 86560 12770 59450 89071 58482 51692 20322 93435 36387 36705 56943 85880 17992 47510 8953 30775 76832 119014 28018 85057 70560 7343 95448 10691 24363 11694 8270 68273 29526 19508 40667 76134 98991 22327 34246 59400 20539 88738 33564 20848 78514 14610 91602 88575 10292 75891 3789 39602 51861 15401 98605 50071 47083 117890 3848 18145 25607 89324 26057 66939 13940 43986 49457 39897 14333 71258 26585 21442 53974 29587 83433 87122 35118 97796 78737 72415 52856 7722 54357 48130 118005 72422 77985 10097 6805 26011 72944 92247 97200 75591 43156 9725 79201 23680 71420 34084 64614 40476 77527 98966 57060 10015 94620 82808 34945 56277 57616 29520 69553 44218 48685 69599 112657 38433 26740 82801 48373 86370 120279 94922 63758 32934 51769 39819 90566 49508 37047 71134 31135 58197 34489 43332 4054 50305 2024 43611 31952 28410 45284 61626 122706 26256 98907 18687 121781 70441 17182 88610 49368 97602 28314 3620 2170 66597 98762 17745 44398 44198 33702 65454 37155 4116 21546 43687 33012 16914 64086 57428 8332 40618 66746 11914 21605 96758 90259 22423 73954 78603 64165 3119 95887 74824 97969 83227 90122 83183 118192 94761
```

**protolambda** 15:41
The block explorer has the sync aggregate bitfield info as well, although not direclty the validator indices. And it counts the bits to provide quick participation info (also for each block in the block list page)


### 2021-08-20

**ajsutton** 00:36
I've updated https://slots.symphonious.net to also include an Upgrade Scheduler to make picking upgrade epochs easier.

**ajsutton** 00:38
Based on that I'd suggest setting the altair fork epoch for Prater to 36660 which is 2021-09-02 12:12:00Z. About 24 minutes later than Pyrmont but given we've seen the upgrade go smoothly once hopefully the Aussies can still make it to be about the same time as last night. 🙂

If we're going to do a two week turn around though we likely need to agree on the fork epoch prior to next week's call so releases can go out.

**potuz** 16:03
<@!97774605351010304>  <@!514429265001971732>  thought this message fits here cause people here are following the testnets through the explorer: something's really odd on pyrmont's validator tab https://pyrmont.beaconcha.in/validators. I have 10 genesis validators called `potuz-leaking-{0--9}`  that have never attested. They appear in that tab to have a "last attestation" a few months ago. For example validator index     81603  appears to have attested in block 1,046,852. What makes it worse is that the balances oughta be off: validator 101277 appears as active and with lower balance, this is impossible: my validators have to be the lowest ranking validators on pyrmont, or at least never have that difference with another validator. Unfortunately I don't have now a beacon running on pyrmont to check this, but since the balances seem to be way off I wander about other metrics

**potuz** 16:12
perhaps what's more worrisome is that the validators that appear as active and with lower balance than mine seem to have had a strong leak casually yesterday on the fork day: 
https://pyrmont.beaconcha.in/validator/102552

**potuz** 16:13
perhaps they were slashed and the explorer is not showing it?
[attachment: fo.jpg]

**potuz** 16:25
Oh wait, perhaps they are in the sync committee and are being penalized?

**potuz** 16:25
That's the only explanation I can think, that'd show also that penalties for missing a sync committee assignments are stiffer

**ppf.** 16:26
hm yeah that is def a bug, that it shows a "last attestation"

**potuz** 16:26
Yeah that sure, but the fact that worries me more is the change in balance at the fork

**potuz** 16:27
You get those balances from prysm endpoint, so if those are real I'd like to know how

**ppf.** 16:27
i can check

**ppf.** 16:29
right now we still index data via prysm (using the prysm-api, not their impl of the standard-api), we will switch to LH soon though, just for some time

**ppf.** 16:30
the plan is to completely switch over to standard-api, but it takes some time since we have quite some features now that are tied to how things work right now 😄

**ppf.** 16:32
```
$ curl -s "prysm-prater-1:3500/eth/v1alpha1/validators/balances?indices=81603" | jq
{
  "epoch": "33773",
  "balances": [
    {
      "publicKey": "kHPKgsjLWabWxW1igKO9r3lZy1s/8cakwfs84nmsybB4gbWPVftWX1cg7cPBEgNh",
      "index": "81603",
      "balance": "32764536703",
      "status": "ACTIVE"
    }
  ],
  "nextPageToken": "",
  "totalSize": 1
}
```

**potuz** 16:32
Yeah but I don't see any reason for prysm v1alpha api to report wrong balances. So if they are right and those validators are indeed in the sync committee that will surprise a few (at least me, and I had computed those numbers :) )

**ppf.** 16:33
ahhh sorry wrong node haha

**ppf.** 16:34
too much nodes 😅

**potuz** 16:34
https://pyrmont.beaconcha.in/validator/81603

**potuz** 16:34
ahh that's prater 🙂

**ppf.** 16:34
```
$ curl -s "prysm-pyrmont-1:3500/eth/v1alpha1/validators/balances?indices=81603" | jq
{
  "epoch": "61917",
  "balances": [
    {
      "publicKey": "h6bby4nNsKcdbSh7i6WzpTzfHKYNlJ6QZs97uMsbIYlS9dTZy6UKAHvs1ilcM62e",
      "index": "81603",
      "balance": "30491868583",
      "status": "ACTIVE"
    }
  ],
  "nextPageToken": "",
  "totalSize": 1
}
```

**potuz** 16:35
alright that matches

**ppf.** 16:35
i will ask LH now

**potuz** 16:35
I'm interested in https://pyrmont.beaconcha.in/validator/101277

**potuz** 16:35
mostly want to know if it was in the first sync committee

**ppf.** 16:35
```
      "index": "101277",
      "balance": "30455601069",
```

**potuz** 16:35
ah we probably didn't change since the first two are repeated

**potuz** 16:36
ok, those balances match the site

**potuz** 16:36
if the latter index was/is in the sync committee that'd explain it perhaps, but still is shocking

**ppf.** 16:36
yeah we need to show which validators are in the committee

**ppf.** 16:37
one sec i try to find the endpoints in the api

**potuz** 16:37
there's still the issue of the "last attestation" but that I suppose is a bug in the dbase

**ppf.** 16:38
yeah there must be some issue with something, cant think of it on top of my head

**ppf.** 16:44
hm, i am getting `"code": 405, "message": "METHOD_NOT_ALLOWED",` from lighthouse for `/eth/v1/states/1981399/sync_committees`

**potuz** 16:49
how about `/eth/v1/states/1981399/committees` ?

**ppf.** 16:51
same

**potuz** 16:56
alright, anyway I'll go with the theory that these validators are in the sync committee and are leaking. The penalty is 10 times stiffer than being merely offline regularly. So for a validator that was essentially offline since launch (as these were) it makes sense than in just a day they'll leak more than the difference with my own validators

**potuz** 16:57
This validator in particular was activated in epoch 639 and attested until epoch 670, so that's just a few hours, and was active just 2 days after genesis

**potuz** 16:57
so with one day of leaking at the committee she's leaked more than the difference to my genesis leaking vals

**potuz** 16:57
it's alright now I guess

**ppf.** 16:57
i will try to get deep knowledge about why which validator got what reward/penalty onto our explorer, right now its not optimal

**ppf.** 16:58
will get to you if I do not understand something 😄

**ppf.** 16:59
but first i want to mark rpl-validators and show some of their metrics

**potuz** 16:59
jim or proto here may have tooling already to confirm the above. Sorry to raise an alarm, didn't think about the sync committee penalty before

**ppf.** 17:00
its fine! super nice that you look into these things and call out people about it

**ppf.** 17:10
yes your validator is part of a sync_committee

**potuz** 17:15
oh no that I hope is not

**potuz** 17:15
I think you meant 101277 right?

**ppf.** 17:15
right

**potuz** 17:15
ah perfect! confirmed then

**ppf.** 17:16
i used a invalid endpoint

**ppf.** 17:16
thats why I got the error

**potuz** 17:16
what's the right one?

**ppf.** 17:16
`/eth/v1/beacon/states/1981300/sync_committees`

**ppf.** 17:19
will put this onto my todo-list before other things, showing the committees (historic up to the upcoming)

**jgm** 22:25
FYI there is an 'altair' branch of `chaind` that gathers sync committee information as well as other altair-related bits and pieces (e.g. timeliness for attestations).

**jgm** 23:09
And you can also pull `ethdo` from master and run `ethdo synccommittee members` to obtain the current sync committee.


### 2021-08-22

**djrtwo** 23:55
Theres been a bit of chatter about this in other channels but wanted to bring it up here for confirmation

Pyrmont is going well, we plan on doing some continued scenario testing this week

Next up us Prater. I propose September 2nd at ~12pm UTC

After a loose show of emoji support, I can make a config proposal

CC: <@&836981489430036500> <@&595681771690000403> <@&595683849225240704> <@&595681804422479873> <@&595683609080365088> <@777935002263617576> and anyone else with a horse in this race

**ajsutton** 23:57
+1 I mentioned this above but forgot to follow up with anyone but: I'd suggest setting the altair fork epoch for Prater to 36660 which is 2021-09-02 12:12:00Z. About 24 minutes later than Pyrmont but given we've seen the upgrade go smoothly once hopefully the Aussies can still make it to be about the same time as for the Pyrmont upgrade

https://slots.symphonious.net has been updated with an upgrade scheduler to make the selection easier. 🙂


### 2021-08-23

**sauliusgrigaitis** 07:39
Grandine will not be ready on Sep 2nd as the refactoring to run each hardfork in a separate runtime is taking more than we expected. We control only ~2% of validators on Prater, so I suggest to hardfork on Sep 2nd and we will catch up later.

**herbfruit** 11:29
Is there an official target or rough estimate for pyrmont deprecation?

**djrtwo** 15:25
Prater config up for review
https://github.com/eth2-clients/eth2-networks/pull/58

**djrtwo** 21:34
Note, Pyrmont is undergoing various scenario tests. The most notable is that most teams ahve turned off 50% of their validators for a few days

**djrtwo** 21:35
additionally, we are doing some individual node sync tests, and making sure we hit a good spread of operations

**djrtwo** 21:38
If you have performed some scenario testing, please note the test and the results here
https://github.com/eth2-clients/eth2-networks/issues/59


### 2021-08-24

**butta** 07:40
added HF countdown to <https://prater.beaconcha.in/>
~~(only visible on desktop atm)~~

**djrtwo** 14:24
Merging the prater config change in a few hours
https://github.com/eth2-clients/eth2-networks/pull/58

if you plan on reviewing, now is the time

**potuz** 16:52
Seems that Adrian knows when my classes start 😦 I am missing all the tests 😢

**kao5234** 17:07
Hi there, could anyone send me some ETH on **Ropsten** network please
0xD0C3818512003fee8508a4975E0620331b79c2C4
I couldn't use the faucet website, it doesn't send anything out for a while

**ajsutton** 21:05
Excellent- that sounds like an excuse to make it earlier next time. 🙂

**djrtwo** 21:38
merged! testnet fork party in 8.5 days

**tqpcharlie** 21:56
sent!


### 2021-09-01

**thomas510** 10:21
Hey, can someone send some Ropsten Eth ? Faucets dont seem to work 0x5dD7AFAdB8056F77cfa6Fc0650C9F78A0e53D754


### 2021-09-03

**ajsutton** 04:19
We're updating our pyrmont and prater nodes.  Both networks may lose finalization briefly.

**ajsutton** 04:24
And we're back.


### 2021-09-07

**parithosh** 14:18
Migrating prater nodes to new playbooks, there will be some brief downtime.


### 2021-09-27

**Deleted User** 03:17
Hey guys, can't get the faucet working womdering if anyone could donate some rinkeyby testeth pretty please 

0x61421954c6af1284f39648759603eA0EEEf9d47f

**Deleted User** 03:18
Trying to test a multi-sig configuration


### 2021-10-07

**ran4124** 16:19
Hey guys, i am unable to find Eth for the rinkeyby testnet network, can someone recommend a solution?

**skidz8500** 16:19
Did you try faucet? https://faucet.rinkeby.io/

**ran4124** 16:20
yea, i tried all 5 i found, all i was able to get is 0.01 which does not give me enough to deploy contracts

**skidz8500** 16:21
But did you follow the instructions for faucet and make a tweet with the ETH address you want the Rinkeby ETH dpeosited to?

**ran4124** 16:22
yea i posted the address on my twitter, and pasted the link into the faucet websie

**ran4124** 16:22
idea?

**skidz8500** 16:24
The minimum is 3. How long ago did you submit the request?

**ran4124** 16:24
an hour ago

**ran4124** 16:24
i need to wait the 7 hours?

**skidz8500** 16:24
I can send you some, what's your address?

**skidz8500** 16:25
No, that's the time limit before you can request again.

**ran4124** 16:25
0x738EaB407602469cd8fE84Ce22Eb95882d098B7c

**ran4124** 16:25
thank you so much!

**ran4124** 16:25
oh got it

**skidz8500** 16:26
Sent you 3 Rinkeby ETH

**ran4124** 16:26
i just saw! thank you so much1

**ran4124** 16:26
Appreciate it 🙂

**skidz8500** 16:28
I wonder if faucet is broken, doesn't seem to be operating correctly.

**skidz8500** 16:28
And no worries.

**skidz8500** 16:29
Hmm, getting "insufficient funds for gas * price + value" error on faucet.

**skidz8500** 16:38
At least, that was my understanding. Could be wrong on that.


### 2021-10-09

**skidz8500** 03:13
Faucet is working today, FYI


### 2021-10-10

**swinecoder** 16:40
do any of the testnets have the london hard fork feature?

**_shemnon** 18:04
All of them - https://github.com/ethereum/execution-specs/blob/master/network-upgrades/mainnet-upgrades/london.md#upgrade-schedule

**corwin** 21:04
Hello, would anyone be able to send me Rinkeby Eth?

**corwin** 21:05
I've tried 15 different faucets and nothing is working 😦


### 2021-10-11

**Deleted User** 16:22
Hi,
Does anybody have some Rinkeby ETH to send ?
0x3822E552D3A8Db427d5A70429dc0E480B8D66665
thx in advance


### 2021-10-16

**Deleted User** 11:51
I sent a request to the faucet, it showed up in the list but I didn't get tokens.. 0x9bDb39b4fe37bC37E77CfB8823EC841927Ad360A if someone has some. just need enough for a couple of transactions


### 2021-10-22

**0xdozer** 01:39
sent a request awhile ago to https://faucet.rinkeby.io/, but haven't received any rinkeby eth yet.  is it working for anyone else?  just slow?  is there a better way to get rinkeby eth?

**jeffhout0211** 01:40
<@870102610101829642>  yes there’s a better way to get rinkeby eth

**Deleted User** 01:42
i got 600 Rinkeby testnet ETH lying around, ask me if anyone needs it

**0xdozer** 01:43
would love some 🙂 0x616E4114EdA52DaDaa7Ad61D60880Aa0D111ed6a

**Deleted User** 01:44
sent

**0xdozer** 01:45
thank you!!  🙏


### 2021-10-23

**idealfox** 04:54
0x94F7bd6368697076cF3Cb328F8Fd112cc008e270

**idealfox** 04:54
would also appreciate some

**Deleted User** 04:56
sent

**idealfox** 04:56
thanks a bunch!

**velorum6** 15:57
would appreciate to receive some! seems that the faucets are not working properly :S 0x4B7b6D3dC60aDBFD35271bcdFaCc5fca5E3a2107


### 2021-10-24

**jacknelson** 18:58
bruh

**jacknelson** 18:58
<@&595685821026271242>

**jacknelson** 18:59
modddddddddddddddddddddddddd


### 2021-10-26

**technowl4883** 22:34
Can i have some rinkeby ? Faucets not working.. 0xb5EDBd2bB34Fd81d10780b268b55916010779972


### 2021-10-28

**robin_blocks** 11:20
Me too please: 0xF70A845E5D68634c1dAb50330Dc400F72E82593d

**technowl4883** 13:41
Someone please send some rinkeby?


### 2021-10-29

**0xdozer** 03:32
can i have some rinkeby eth too please?  thanks! 
0x616E4114EdA52DaDaa7Ad61D60880Aa0D111ed6a

**kampungtech** 15:56
Hi, the faucet was not working. Any could send me some rinkeby ETH ?
Here is my address: 0x322c3Eafbe33db974d545f6F472D66a9C24a9164
Thank you

**Deleted User** 16:02
sent

**Deleted User** 16:03
sent

**Deleted User** 16:03
sent

**Deleted User** 16:04
sent

**Deleted User** 16:05
sent

**kampungtech** 16:05
Thank you very much

**Deleted User** 16:05
20 rinkeby ETH to all. sorry was away from discord

**kampungtech** 16:07
May I know how could you got that much rETH ? Are you running node to get block rewards?

**Deleted User** 16:07
ah, i was just spam claiming when the faucet was working. this was long ago

**Deleted User** 16:07
every 3 days, religiously

**Deleted User** 16:08
you can call it stealing

**kampungtech** 16:08
Ahh, I see. Haha

**velorum6** 16:18
Thanks!!


### 2021-11-02

**paulhauner** 23:19
Sigma Prime/Lighthouse are going to be moving some Prymont and Prater validators to new infrastructure over this week and next. Expect some periodic outages. I don't expect us to prevent finality, but it's possible.

**ajsutton** 23:29
Weren't we going to shutdown Pyrmont?

**paulhauner** 23:29
Oh, I hadn't heard about that. I'm happy with that. One less Grafana dashboard 😅

**paulhauner** 23:30
Have people started shutting down their Pyrmont nodes?

**ajsutton** 23:31
I don't think anyone's actually done anything to shut it down (we haven't) but I thought we were going to test altair on it then kill it in favour of prater.

**ajsutton** 23:32
We're definitely recommending people stop using it and ethstaker's bot won't make deposits for pyrmont anymore (only prater)

**paulhauner** 23:33
Oh yeah cool, we have also been recommending Prater over Pyrmont. I was aware there's been a rising tide of "lets kill pyrmont" but I wasn't aware if that tide had reached a critical point.

**paulhauner** 23:35
Perhaps we can discuss on this weeks eth2 call?

**ajsutton** 23:37
Yeah seems like a good plan.

**ajsutton** 23:38
It's possible my memory of conversations is just coloured by my desire to kill Pyrmont...


### 2021-11-03

**ralexstokes** 09:11
i'd support moving our pyrmont "position" to "unsupported, it just does what it does now"

**ralexstokes** 09:11
users can run or not but it frees up everyone to release resources etc

**potuz** 11:25
EF and teams hold tons of validators on Pyrmont, I suggest before clients "stop supporting"  it, that they exercise a massive exit queue, just to see if something breaks down. If it doesn't immediately and it seems that it's going to continue finalizing (I don't know if it is) then it's fine to simply turn those off.

**blazedup123** 16:40
Hey everyone
I am helping in the creation of a new Ethereum casino and we need to run the beta version on testnet, but we can't find non-stingy testnet faucets
would anyone be willing to spare 50 or 100 testnet Ethers?
it would be of great help

**ajsutton** 21:46
I'm mostly interested in shutting down the nodes we run to save money, but I think even just one client team stopping their nodes breaks finality on pyrmont these days.  I guess it could be fun to exit them all then shut down...


### 2021-11-04

**ralexstokes** 10:05
yeah i think having some exits execute and seeing what happens is a great idea

**ralexstokes** 10:05
but yeah i think we should all generally move towards shutting pyrmont down

**prestonvanloon** 17:19
prylabs is exiting in pyrmont now (started about an hour ago)


### 2021-11-05

**cyruskhambattaphd** 01:37
Hey hey I'm new to running an ETH testnet. I'm super happy to be here and am learning a ton. Could anyone here send me 32 goerli per chance?


### 2021-11-08

**ajsutton** 00:25
Going to start max exits of Teku validators from Pyrmont.


### 2021-11-09

**djrtwo** 00:08
woo

**ajsutton** 00:44
All exits sent - still waiting for 1381 validators to even manage to get the exit into a block.

**ajsutton** 00:46
Will take until at least epoch 88660 to get them all exited (plus however much longer these last 1381 validators add)

**ajsutton** 00:52
Actually one interesting thing is that different clients clearly have different sized operation pools for voluntary exits as we're getting a mix of blocks full of exits and blocks with none. Not sure if that's because some nodes just ignored them entirely or if they just overflowed the operation pool and all the ones they had have already been included.


### 2021-11-10

**parithosh** 10:41
I'm having some issues with the EF prater nodes, giving them some love and care now. That should bring back participation rates on prater.

**parithosh** 11:49
EF nodes should be healthy again, I'll monitor for a bit but I already see fewer missed proposals + participation increasing.

**jgm** 11:57
Sailed quite close to 1/3 of validators down there, may be worth spreading them around a bit more so that there is less chance of lack of finality with a single set of validators down.

**parithosh** 12:03
Agreed, I'll work on that and getting better monitoring up this week.

**potuz** 13:40
Is there something going on with the EF nodes on Prater? they are a bunch loosing ETH and missing sporadically attestations for the last 4 days

**prestonvanloon** 14:35
Pyrmont is struggling and we are getting alerts. Is this intentional testing or teams turning down their nodes without exiting?

**parithosh** 14:43
Most of the EF nodes should be healthy now, i think 1-2 are still getting there (probably 2000-3000 keys, so ~1% of prater). We still seem to be missing like 8% compared to yesterday, is someone else having issues too?

**prestonvanloon** 14:45
[attachment: Screenshot_from_2021-11-10_08-36-10.png]

**prestonvanloon** 14:45
it seems someone turned all of their stuff off a few days ago

**prestonvanloon** 14:46
talking about pyrmont

**prestonvanloon** 14:46
we didn't outline a sunset plan so i suppose we are just turning it down

**prestonvanloon** 20:26
pyrmont finalizing now

**ajsutton** 23:24
Yeah I've seen pyrmont bouncing around in participation a fair bit.  All our validators are running but scheduled to exit (you Prysm folk got into the queue first so we'll be waiting a while).  As more of our validators exit a greater percentage of the network will be unmaintained nodes so it will stop finalizing eventually but that doesn't explain these sudden drops.

**paulhauner** 23:30
We've also been moving our Pyrmont validators to new infrastructure, that's a potential reason for issues. However, that big drop was the middle of the night for us so it's unlikely we had validators intentionally down then.


### 2021-11-11

**ajsutton** 00:16
I am considering moving all our Pyrmont validators onto one box but not likely to get to that today.

**ajsutton** 00:18
I'm also tempted to slash some of the validators that are pending exit since that's an odd little corner case that doesn't get tested often.  Possibly also save up a slashing condition for a validator that has exited but isn't yet withdrawable and one that is withdrawable already (I don't think that's valid but interesting to see if we can break block production for some clients)


### 2021-11-16

**kampungtech** 09:31
Anyone can spare some goerli testnet ETH ?
Here is my address: 0x322c3Eafbe33db974d545f6F472D66a9C24a9164

**ajsutton** 10:38
About 16 hours ago participation on prater suddenly jumped from 80% to 95%.  Not sure what happened but it's a pretty amazing participation rate for a testnet.

**potuz** 13:51
Probably rocketpool testers?

**ajsutton** 20:29
Unless they'd previously registered validators and all coordinated to turn them on at the same time that seems unlikely.  The participation just jumped up 15% in a single epoch.


### 2021-11-17

**abcoathup** 09:44
You can get 5 Goerli ETH a day from: https://faucet.paradigm.xyz/

**kampungtech** 14:55
It works, thanks 🙂


### 2021-11-25

**twpony** 04:14
When I open https://faucet.rinkeby.io/,   it show "Faucet offline". Is there something wrong with the website?  Or is it my personal problem?

**twpony** 04:16
It works,  I just got 1 ether. Thanks.

**Deleted User** 04:16
[attachment: unknown.gif]

**twpony** 05:38
Do you have any advice? thanks

**parithosh** 11:02
Has everyone already turned off their Pyrmont validators? Is it safe for the EF to turn theirs off as well or are there still scenario's people want to see?

**jgm** 11:07
Dunno who is/isn't using pyrmont, but my node is fully connected with 128 peers so there are quite a few nodes out there still operating.

**parithosh** 15:45
thanks! I guess i'll leave them running for now

**jgm** 15:53
Probably unrelated, but looks like prater just dropped down to sub-80% participation.

**jgm** 15:59
Back again; probably just someone rebooting a node.


### 2021-12-06

**parithosh** 11:11
Expected downtime for some EF nodes, participation should still stay at ~85%

**jgm** 11:12
Which network(s)?

**parithosh** 11:14
Ah sorry, forgot to mention that - It would be on Prater


### 2021-12-13

**parithosh** 22:18
The participation drop in prater would be my fault. I wanted to just wipe and redeploy certain teku nodes but ended up wiping a lot more by forgetting the `--limit` parameter. Its been corrected and participation rates should tick back up.


### 2021-12-16

**kanewallmann** 11:25
May I please have some? 0x41fC2db7505A87eF440d1d3E2541343081af8CE7


### 2021-12-17

**jgm** 22:59
Looks like some EF prater nodes have been offline for a while now, e.g. https://prater.beaconcha.in/validator/29939 are we likely to see them back <@!199561711278227457> ?

**parithosh** 23:23
hmm that's weird, I didn't get alerted it was down. Ill look into it, thanks for the ping 🙂


### 2021-12-19

**blazedup123** 14:25
Can someone loan me 50-100 ropsten eth for testing a casino bankroll? I'll send it back in 2 days along with a thank you present


### 2021-12-20

**poojaranjan** 19:52
The Merge testnet with Protolambda & Parithosh 
https://youtu.be/qGY1e6E9cvk


### 2021-12-23

**alchemyfinance** 06:03
how do i do by
```Run your chosen execution engine, e.g: docker-compose --env-file <testnet-name>.vars -f docker-compose.geth.yml up -d
```
in cli

**alchemyfinance** 06:03
use ```run``` or ```npm```

**parithosh** 10:42
that question would be appropriate for the merge > testing channel. But the command to run is shown in the `e.g`. You need to use `docker-compose --env-file kintsugi.vars -f docker-compose.geth.yml up -d` to run geth.


### 2021-12-25

**yorickdowne** 13:16
Has there been discussion of what happens to the PoA testnets - Goerli, Kovan, Rinkeby? I’m assuming they’ll be sunset in favor of Sepolia.


### 2022-01-03

**ajsutton** 23:55
Big drop in the participation rate on prater so it's not finalizing.  Someone doing maintenance on a lot of nodes?

**ajsutton** 23:56
Looks like it's recovering again.  Lasted just long enough to set off our alarms...


### 2022-01-05

**parithosh** 20:59
Prater isn't finalizing again. On of the EF nodes was down and it took a bunch of VMs with it - Its back up and nodes are syncing(mainly prysm). 

My teku nodes that have been up all the time show this in its logs,
```
20:44:05.027 ERROR - Validator   *** Failed to produce attestation  Slot: 2075618 Validator: 82563ac tech.pegasys.teku.core.signatures.SlashableConditionException: Refusing to sign attestation at slot 2075618 with source epoch 64814 and target epoch 64863 because it may violate a slashing condition (See log file for full stack trace)
```

My nimbus nodes also show this:
```
WRN 2022-01-05 20:55:25.951+00:00 Slashing protection activated for attestation topics="beacval" tid=1 file=validator_duties.nim:682 validator=a16a2144a88480532be04c252eb9ab1fe1617d102bdac8b7a324a3a4c210d7c99858a64b4d783315b372a23ac1bd4d45 badVoteDetails="(kind: SurroundVote, existingAttestationRoot: af2a5cffb0f69c9dd54a2950c7a2a6a296c085933a106528d9175529a86b5bb2, sourceExisting: 64815, targetExisting: 64816, sourceSlashable: 64814, targetSlashable: 64864)"
```

Lighthouse:
```
Jan 05 20:57:04.122 CRIT Not signing slashable attestation       error: InvalidAttestation(NewSurroundsPrev { prev: SignedAttestation { source_epoch: Epoch(64815), target_epoch: Epoch(64816), signing_root: SigningRoot(0x170bec9b4722a9ded11d77e58e61b677f7dbdf296e077bb00a0f081a16650629) } }), attestation: AttestationData { slot: Slot(2075685), index: 40, beacon_block_root: 0x1b0feb588318ba60015a3e28c0b8788dc956f23d9ab505aa1ddbc326072a6e59, source: Checkpoint { epoch: Epoch(64814), root: 0x4eb6694370650015a5f1f27880703b6f3406eb5ceeb806a45203114670f1a544 }, target: Checkpoint { epoch: Epoch(64865), root: 0xd5023052f2361bf341f485f20266846b3aa7f5754ec120ac8ee137000867506e }
```

Does anyone have an idea what's going on?

**.paulharris** 21:00
we're getting similar - refusing to sign attestations because they may violate slashing conditions

**.paulharris** 21:00
oh teku was above.. ignore me - but yes...

**parithosh** 21:04
I'm guessing you also have an issue with source_epoch 64814?

**ajsutton** 21:15
Yep, we're getting:
```
Refusing to sign attestation:  source epoch (64814) is unsafe, target epoch (64867) is safe.  Previously signed source epoch 64815, target epoch 64816
```

Interestingly some of our validators are still attesting - there's a mix even on the same beacon node.  So it looks like at some point epoch 64815 justified and then somehow the justified checkpoint went back to 64814. I don't think that should be possible but certainly seems to have happened.

**ajsutton** 21:15
Going looking for actual evidence of that now.

**raulj** 21:16
Prysm users seeing the same <@!340345049063882753>

**raulj** 21:16
validator clients are refusing to sign attestations

**jgm** 21:33
I agree that this appears to be what happened.

**jgm** 21:42
From some local logs I see the following (using our teku node):

```
2022-01-05T15:42:29Z: GET /eth/v1/validator/attestation_data?slot=2074112&committee_index=0 returns {"data":{"slot":"2074112","index":"0","beacon_block_root":"0x817835d6d3a9aab19fca591f2cd9affda11dbb9f1907fa9d8f6bc62b9d326161","source":{"epoch":"64815","root":"0xaa7c1d7ecf9ec2285298c9f7277eb384d725256ab36ec0f36ef50763c8372671"},"target":{"epoch":"64816","root":"0x817835d6d3a9aab19fca591f2cd9affda11dbb9f1907fa9d8f6bc62b9d326161"}}}

2022-01-05T15:42:39Z: GET /eth/v1/validator/attestation_data?slot=2074113&committee_index=0 returns {"data":{"slot":"2074113","index":"0","beacon_block_root":"0x6fab1a8d12cb9499c774886fef3cd394c0a214bde5cd84bb7f414909efaa7072","source":{"epoch":"64814","root":"0x4eb6694370650015a5f1f27880703b6f3406eb5ceeb806a45203114670f1a544"},"target":{"epoch":"64816","root":"0x6872b11b326f865813876c5d33d2f7c334103644ffb3f5835d8c71ade7424e3d"}}}
```

So source epoch was 64815 at slot 2074112 and 64814 at slot 2074113.  I see basically the same for lighthouse (prysm started throwing "syncing" messages back, not sure if it is related or not).

**jgm** 21:46
(The good news is if we only have 1/32 of the validators proposing a source epoch 64815 we should be able to get prater back online by bringing some of the offline validators back.)

**jgm** 21:54
Another interesting point is that block 2074112 has a parent of 2074084, which is a distance of 28.


### 2022-01-06

**butta** 07:27
Prater back alive 🙏  
Any insights on what caused problems?

**pieterastra** 08:27
I'm interested in that too, as well the chance and impact of such a scenario happening on mainnet

**potuz** 14:51
The block root the explorer is showing for 2074112 is `0x6872b11b326f865813876c5d33d2f7c334103644ffb3f5835d8c71ade7424e3d`  and it doesn't find the block that your node was voting for there

**potuz** 14:51
~~Would you happen to have that block?~~ got it from Nishant


### 2022-01-10

**Deleted User** 09:11
hey im sorry, been away for a long time. sent you 20 rinkeby ETH


### 2022-01-11

**probablynoam** 18:10
Hey everyone! Is there any updated guidance on the future of the existing testnets? I believe Kovan is getting sunset with OE's deprecation and Erigon not prioritizing support. There's also the new PoS testnets (Kintsugi) that are used to develop the Merge. Does anyone know if the following will remain as PoA or be converted from PoW to PoS? Will any of them be sunset (I heard Ropsten might be w/ Sepolia)?
- Rinkeby (PoA)
- Ropsten (PoW)
- Goerli (PoA)


### 2022-01-21

**0xigor** 13:48
I have the same question


### 2022-01-25

**paulhauner** 02:18
Sigma Prime will be exiting their Pyrmont nodes in the coming day. I don't suspect this is of consequence to anyone.

**kommstar** 16:17
<@!716869875540295691> <@!724622408056700979> https://github.com/ethereum/pm/issues/460#issuecomment-1021082753

**kommstar** 16:37
<@!301186049323958275> how does EF and co handle chaos testing for testnets? Would it make sense to have some sort of network that is kind of in flux with regard to key metrics that make the blockchain viable?

**sky.cactus** 20:30
I'm not intimately familiar with the testing strategies employed generally.  Someone in this channel probably can explain it though.


### 2022-01-27

**parithosh** 10:43
Currently there are a few internal testing networks that do a decent amount of chaos testing. We don't yet have a public testnet that's chaotic/non-finalizing. I'll bring it up in todays CL call, I think it'd be valuable to have one for tooling, infra providers to test their setups on.


### 2022-02-01

**Deleted User** 18:36
Can anyone spare some Rinkeby eth? Would need about 2 Ether.. 0xdF9529E6db8f5e4c5192a9D1A70D415B6D1cc3d7


### 2022-02-02

**Deleted User** 07:56
^^^ <@&595685821026271242>


### 2022-02-03

**zdravsvujte** 14:59
Hello! Can anyone provide me 33 ethers in Kintsugi please? I want to go through validator setup and keep it running but Kintsugi faucet (https://faucet.kintsugi.themerge.dev/) not working properly - it reports me that 10.4 ethers were sent but I got nothing... 0x53cc3EEcC8d78AaEf23075B74929648775F2314c


### 2022-02-04

**xtian4898** 23:19
Hi guys! It looks like the Rinkeby faucet isn't working (at least for me). Can anyone send a few ETH <:erigon2:850018277064966174> : 0x7Fce075bAecfe96975442ecf10E9ffcbcC5D3759


### 2022-02-05

**protolambda** 02:39
<@!351940045940457473> try https://faucet.paradigm.xyz/

**xtian4898** 02:45
Thanks <@!203220829473996800> awesome


### 2022-02-07

**paulhauner** 06:16
Would anyone object to Lighthouse removing the `--network pyrmont` flag? It removes a `BeaconState` from the binary, removing it offers a tangible improvement.

Anyone who *really* likes Pyrmont can just revert the commit and build as usual.

**paulhauner** 06:17
here's the PR: https://github.com/sigp/lighthouse/pull/2543


### 2022-02-08

**omprakas** 16:40
Rinkeby Testnet?

**omprakas** 17:03
Thanks it's usefull for Mee to


### 2022-02-11

**timhc22** 13:26
https://twitter.com/peter_szilagyi/status/1484548996169408512?s=20&t=6vZLoetkcKkwiK68Sw_1fQ

People are thinking that Rinkeby is getting shut down, would anyone be able to give some clarity on which networks are being discontinued and which aren't? Thanks

**abcoathup** 21:19
https://twitter.com/TimBeiko/status/1489714157138034688


### 2022-02-16

**timhc22** 15:45
Amazing thanks


### 2022-02-21

**xtian4898** 05:03
Hi! Not to sound greedy, but I'm doing a workshop where we'll be spending a little bit of whole-number Ropsten ETH. Anyone feeling generous? I'm a bit low: 0xd35d1377D8b0c6169C118A3615dB7CFa9a4A4faA


### 2022-03-08

**tharda** 14:22
hey there 🙂 I am trying to activate a validator in the kintsugi network
I am using the instructions here: https://hackmd.io/dFzKxB3ISWO8juUqPpJFfw
I have used the tool to successfully perform the deposit, but now I dont know how to generate the validator keys from the mnemonics


### 2022-03-11

**yorickdowne** 16:07
Rinkeby hasn't been producing blocks for ~30 mins and Chainlink is in the middle of a node operator "olympics" on it. Some attention to what's going on with it, would be amazing.

**yorickdowne** 16:21
Pari's on it, thanks!


### 2022-03-13

**kraftverk_** 08:45
is there any faucet for kiln except: https://faucet.kiln.themerge.dev/ ?


### 2022-03-18

**parithosh** 16:02
Yea here's another one: https://faucet.kiln.ethdevops.io/

there should be 2-3 more community run ones soon


### 2022-04-01

**kelvinc4754** 18:52
I'm doing a project test and need a lot of goreli. Can I buy some


### 2022-04-03

**x5_452** 08:13
any other Kiln faucets available? I'd like to spin up a test validator


### 2022-04-06

**parithosh** 18:03
I've been updating some of the EF Prater nodes and rebooting hosts, the turbulence seen on Prater can be attributed to that. I'm about halfway done and will do the rest in the morning, so expect some turbulence then as well 🙂


### 2022-04-11

**denverparaflyer** 14:56
Anyone have any idea why I have some validators stuck in waiting for activation for days now? https://prater.beaconcha.in/validator/818e1a267b0a282e5c55c76230c2cc13daf9b3cec1fa98ce40feaccde78b5e63ff2368867fe98a13b2d66f75688f7596#deposits. "currently waiting to be voted into the activation queue."

**denverparaflyer** 14:58
Never seen it ^ take this long before 🤔


### 2022-04-14

**potuz** 00:54
There have been a lot of deposits to Prater lately

**denverparaflyer** 04:27
Or the indexer for prater bc explorer is stuck?

**ajsutton** 04:29
Nope, there's been a lot of deposits and so the activation queue is long.

**denverparaflyer** 04:30
How long can it take?

**ajsutton** 04:33
It depends how many deposits are ahead of you.  There are at most 4 validators activated per epoch so about 900 per day.  There were 10,000 deposits sent about a week ago and it's been working through that list since.  They'll take another 2.5 days or so to go through, then it starts on whatever deposits have come through in the mean time.
There's another batch of 5,000 deposits that have been sent today as well but haven't been added to the beacon chain yet (due to the follow distance).

**ajsutton** 04:33
The client teams are trying to significantly increase the number of validators on prater so that it isn't too much smaller than mainnet and remains a useful testing ground, but that means pushing quite a lot of deposits.

**denverparaflyer** 04:34
Ahh I see, thanks for the heads up and I appreciate the detailed response! 🍻

**denverparaflyer** 04:36
I'm happy to spin up some more validators on my Goerli nodes if I can find some GoETH

**ajsutton** 04:37
Running them is no problem, just got to push the deposits through. Unfortunately the MainNet activation queue is constantly full at the moment as well (and crazy long) so the best we can do is keep pace with it's growth rather than catching up.


### 2022-04-16

**lllostafa** 08:43
hello guys , what happen to the Merge test explorer ???


### 2022-05-05

**parithosh** 19:59
Does anyone have experience running ethstats?
I'm trying to run it such that ~35 nodes send data to it and a couple dozen people are viewing it. But it seems to keep crashing on me with this:
```
<--- Last few GCs --->

[17:0x55ed42b09b80]    20548 ms: Mark-sweep 744.2 (783.4) -> 594.2 (632.3) MB, 241.3 / 0.0 ms  (+ 7.8 ms in 1 steps since start of marking, biggest step 7.8 ms, walltime since start of marking 2852 ms) allocation failure GC in old space requested


<--- JS stacktrace --->

==== JS stack trace =========================================

Security context: 0x1d6e72c25e91 <JSObject>
    1: range [/eth-netstats/node_modules/lodash/index.js:~11497] [pc=0x3b257c627bf6](this=0x3ada9ae43941 <JSFunction lodash (sfi = 0x3aa70387ce39)>,start=14735282,end=235510465,step=1)
    2: arguments adaptor frame: 2->3
    4: getHistoryRequestRange [/eth-netstats/lib/history.js:648] [bytecode=0x3d40c4e4b471 offset=120](this=0x336e2e343b71 <History map = 0x282aa6ab3bb9>)
    6: /* anonymous */...

FATAL ERROR: invalid table size Allocation failed - JavaScript heap out of memory
```

I've tried increasing the heap with `"NODE_OPTIONS=--max-old-space-size=4096"` (also tried higher values like 20000 and so on) and that doesn't seem to help. My JS knowledge is quite fuzzy, anyone got any ideas as to what the culprit may be? Or who I could potentially ask for help? 😄


### 2022-05-10

**lispczz** 03:13
https://stats.goerli.net/ goerli is down?


### 2022-05-11

**faraz3920** 01:59
hello what is the best way to run a small eth2 network locally on VMs for testing.

**faraz3920** 01:59
fully self contained.


### 2022-05-25

**0xblacktemplar** 05:54
hey, I am currently trying to setup a kiln validator but I always get in the summary of the launchpad Validators: 0. I am using the staking-deposit-cli with the command `docker run -it --rm -v $(pwd)/validator_keys:/app/validator_keys ethereum/staking-deposit-cli new-mnemonic --chain=kiln --eth1_withdrawal_address 0x... --num_validators 1` I also specified 1 validator on the "Generate Keys" page. Also when I click continue on the summary page I get Confirm deposits (0) NO PENDING DEPOSITS.

Any idea what is going on/what I am doing wrong?
[attachment: unknown.png]
[attachment: unknown.png]


### 2022-05-27

**ajsutton** 01:12
Prater not finalizing will be because we're mucking with our nodes. Should be back online in 5-10 mins.

**ballestar** 17:59
Hey! Is there consensus that Goerli will act like Ropsten post-merge? If so, will it be easier to get test eth than how it is currently?


### 2022-05-28

**sky.cactus** 07:58
Goerli and Ropsten are being deprecated with The Merge I believe (Ropsten is for sure, I think Goerli is as well).  Rinkeby and Sepolia will be the maintained public testnets going forward.

**potuz** 08:14
if Goerli is deprecated, what will be the testnet with a mainnet-sized beaconchain? We're already lagging behind on Prater.

**jgm** 08:15
Sepolia

**potuz** 08:16
is it going to have a cooked pre-deposited contract like Prater?

**jgm** 08:16
Yep

**ballestar** 14:21
Is there any writing supporting that? I've read rinkeby, ropsten, and kovan are being deprecated; with goerli and sepolia to be maintained in the future

**sky.cactus** 15:20
Ah, sorry.  I think I got Rinkeby and Goerli mixed up.  Looks like Goerli and Sepolia are the future, Ropsten and Rinkeby are being deprecated.

**potuz** 15:32
Ah that sounds more reasonable, I suppose Prater will continue being the open one and validators on sepolia will be more concentrated in dev teams/EF?


### 2022-05-29

**lightclient** 12:56
Is there a script for programmatically submitting thousands of new testnet validators? Launch pad needs each individual tx signed, would rather send the funds to a tmp address and load that mnemonic and deposit data into a script

**jgm** 12:58
You could script something with `ethdo` and `ethereal`

**lightclient** 12:59
definitely, just thought there would already be a script sitting around 🙂

**jgm** 13:00
Haven't used it in ages though so may need tweaking
[attachment: multideposit.sh]

**lightclient** 13:01
oh nice, thank you

**potuz** 13:02
There are a few, I've been using this since rayonism <https://github.com/protolambda/mergenet-tutorial/pull/28>

**parithosh** 19:52
I use a set of two scripts to make a lot of deposits: It uses `eth2-val-tools` and `ethereal`.  Works quite well for me 😄

https://parithosh.com/2021/06/09/2021-09-06-eth2-deposits/

**parithosh** 19:54
Yea exactly, Goerli + Sepolia will be around long term. Goerli/Prater is open for everyone, Sepolia will have a really small validator set to ensure good functioning.


### 2022-05-30

**izz.y** 12:30
Prater not finalizing

EDIT: finalizing now (35 mins later)

EDIT#2: still wobbly actually

**0xblacktemplar** 17:14
This seems to be an issue with the docker version of the deposit-cli. When I directly download the binary it works.

This are the steps I did using docker:
1. Clone the repository: `git clone https://github.com/ethereum/staking-deposit-cli.git`
2. build the docker image: `make build_docker`
3. run the docker image: `docker run -it --rm -v $(pwd)/validator_keys:/app/validator_keys ethereum/staking-deposit-cli new-mnemonic --chain=kiln --eth1_withdrawal_address=xxx --num_validators=1 --mnemonic_language=english`


### 2022-05-31

**lightclient** 17:58
i'm having trouble getting nimbus to recognize my validator keys -- running with this config:

```
nimbus-v22.5.2-insecure \
  --non-interactive \
  --network=prater \
  --data-dir=/chain/nimbus \
  --validators-dir=/chain/nimbus/validators \
  --secrets-dir=/chain/nimbus/secrets \
  --web3-url=http://localhost:8545 \
  --graffiti="hello world" \
  --rpc:on \
  --metrics \
  --metrics-address=127.0.0.1 \
  --validator-monitor-auto
```

**lightclient** 17:59
any idea? not seeing any `Local validator attached` in the logs


### 2022-06-01

**parithosh** 07:44
How did you generate your keys? Usually there's an import step for some tools

**tharda** 14:46
hey there! I dont know if this is the best place but, I am trying to install the consensus clients in a Raspberry PI using this guide: https://ethereum-on-arm-documentation.readthedocs.io/en/latest/kiln/kiln-testnet.html#, however I cannot get the correct login

**tharda** 14:55
I can login as ubuntu user but I cannot find the ethereum user


### 2022-06-02

**tharda** 10:52
hey, so found the problem, I was not plugging any external SSD
now, id there a way to install the img without using an external SSD? my microsd card is already 256GB

**manunlp** 14:29
Hi,

I'm trying to add validators on the Ropsten testnet.

Here is what I've done so far:
I added two keys using  https://ropsten.launchpad.ethereum.org/.
Pubkeys are:
- b12b7817992475dc5fb80bf9f0a9c7df714a2c281fe4aad76e08537e67d87490e03bc475cadb0dde8095a49d7b4d2bb1
- b1ee598a2b5cfb64bd2b7cb920d110ccd79dde919f9299351e17c95a3154ae7a4760885335ed1b2b7bc93b1bfbd9e0ff

Deposits transactions are visible here: https://ropsten.etherscan.io/tx/0x41bf11070c3a7d4a3dfc6356b0ad8026d921096d150a79a1bb8f7eaadde35db7 https://ropsten.etherscan.io/tx/0x745c34d3f71f647ba4a31fb0417ca7944eb9b81df9fdbd834b9f782c87446efe

Neither of these 2 validators are visible on beaconchai.ai nor on beaconscan.

When I try to get validator status by directly calling my Prysm beacon node, I get that:

```
curl ropsten-prysm-beacon-0-rpc.ethereum-common:3500/eth/v1/beacon/states/head/validators/0xb1ee598a2b5cfb64bd2b7cb920d110ccd79dde919f9299351e17c95a3154ae7a4760885335ed1b2b7bc93b1bfbd9e0ff

{"message":"Could not find validator","code":404}
```

And everything is OK when I try to get validator status of a validator registered at genesis (example `0x8000627ec510b47af72626645658f10a0c235f2b338f73dba5d80977f994c2e146b71fc68ffdd3fcc30f9aead8b41a5b`)

Additional information: I do not see any new validator added after genesis (but maybe I missed something)

Did I do something wrong?

**stevencook** 18:35
<@531934490826768418> i see your validator in my deposit_cache on lighthouse

**stevencook** 18:35
```
    {
      "deposit_data": {
        "pubkey": "0xb1ee598a2b5cfb64bd2b7cb920d110ccd79dde919f9299351e17c95a3154ae7a4760885335ed1b2b7bc93b1bfbd9e0ff",
        "withdrawal_credentials": "0x0023fc278b831322efcaf233498514290c85ddfa39c824521c95a7e0e461ecba",
        "amount": "32000000000",
        "signature": "0xb69c4f7b8b0ebd0fc396cce455e38c18266c56a1a261dda7eee35ea8d0750690bf268855f8df53134721a0ccb545bd820c3d76dd1451589f47d1647e64eb18cc1fe837ee029dfad6759f3c2c723a01f6b3870bdc3f59599711aeeee9e7565dad"
      },
      "block_number": 12325010,
      "index": 354,
      "signature_is_valid": true
    },
```

**stevencook** 18:37
Unfortunately we are waiting for the active validators to come to consensus about what the right reference block and deposit count is. Each voting period lasts 2048 *slots (~6.5 hours) and the one that completed about 30 minutes ago didn't come to agreement (> 50%) yet
```
votes  percent  block_hash_value
1012   49.41    0xb12db16e819f03f4d605e8d59eb166c50a56cb6f1c2af4ac5fa95825d1597556[354]
746    36.42    0xeefb1f70bf7bed6394ed7d6f812f422aa37bf7680e1b75fa551d40e849f10a87[0]
232    11.32    0xfd9f44982d0ccb0d07f45bdfabf4f299baba0b144c51402ef738d54e4e42b06a[354]
50     2.441    empty[0]

Cycle is 100% Complete. There are 0 blocks remaining.
```

**stevencook** 18:37
we were only 13 votes shy...

**stevencook** 18:38
current 2048 slot cycle isn't looking good either:
```
calculating vote stats for blocks 22528 to 22689

votes  percent  block_hash_value
87     53.70    0xeefb1f70bf7bed6394ed7d6f812f422aa37bf7680e1b75fa551d40e849f10a87[0]
73     45.06    0xd7aaabc249376d6ccb85a4ca7397e057064e1fb8331d5b4aaae0a8fac39f0d34[355]
2      1.234    empty[0]

Cycle is 7% Complete. There are 1886 blocks remaining. The cycle will end at 05:55 PM.
```
although at least there is consensus, i guess?

**stevencook** 20:23
```
votes  percent  block_hash_value
345    50.00    0xd7aaabc249376d6ccb85a4ca7397e057064e1fb8331d5b4aaae0a8fac39f0d34[355]
312    45.21    0xeefb1f70bf7bed6394ed7d6f812f422aa37bf7680e1b75fa551d40e849f10a87[0]
27     3.913    0x737c4bde28aaaa6456b07570a57439de57aa98dae63ba073dbb6ceb02d497943[354]
6      .8695    empty[0]
```

**stevencook** 20:59
```
votes  percent  block_hash_value
428    50.83    0xd7aaabc249376d6ccb85a4ca7397e057064e1fb8331d5b4aaae0a8fac39f0d34[355]
363    43.11    0xeefb1f70bf7bed6394ed7d6f812f422aa37bf7680e1b75fa551d40e849f10a87[0]
39     4.631    0x737c4bde28aaaa6456b07570a57439de57aa98dae63ba073dbb6ceb02d497943[354]
11     1.306    empty[0]
```
improving odds now


### 2022-06-03

**ajsutton** 04:56
Prater not finalizing is just me updating Teku nodes and messing up the ansible config slightly. They're coming back online now.

**atris.** 12:23
Any update on the Ropsten ttd?

**manunlp** 12:46
It's working right now, thanks!

**ryanleeschneider** 17:43
https://blog.ethereum.org/2022/06/03/ropsten-merge-ttd/


### 2022-06-06

**anishagnihotri** 16:20
Previously wrong channel: it seems Ropsten hasn't mined a block in ~20m?

**jgm** 16:21
Some hashpower was turned on and then looks like turned off again.


### 2022-06-08

**hodldwon** 12:51
Tim mentioned on Bankless that rinkeby is not moving to POS before the mainnet merge, but instead the three others… any reason why not rinkeby too?

**ralexstokes** 14:08
rinkeby is geth only so would be a lot of extra coordination for not as much value

**ralexstokes** 14:09
i think the maintainers were already looking for a reason to deprecrate it anyway in favor of say sepolia and this was a good time to do so

**hodldwon** 14:32
Awesome, thanks for the answer 🙏


### 2022-06-10

**parithosh** 17:14
Sepolia is gonna be one of the two long running Ethereum testnets. To ensure we won't ever have supply issues on it, I suggest we use the beacon chain genesis to inflate its supply. More info here: https://github.com/eth-clients/merge-testnets/pull/14#issuecomment-1152570001

Since the genesis config hasn't been included in any client yet, I'd love feedback. It's also using a fork of a tool, so please do parse the state independently to verify its okay. If its deemed too risky an attempt - we just revert back to a regular beaconchain which wont inflate the supply much.


### 2022-06-12

**potuz** 23:54
The genesis time in the readme is different than in the yaml file. Prysm has an open PR for a June 19th genesis while the readme points to June 20th. Cc <@363800010518822915>


### 2022-06-13

**terencechain** 00:46
Yep. It looks like Alex already pointed out

**Deleted User** 05:52
I found an issue on kiln testnet to get `sync_committee_bits` from beacon block rpc the same wrong result returned using lighthouse or lodestar beacon node. https://github.com/ChainSafe/lodestar/issues/4149

**parithosh** 08:11
Genesis = min genesis time + genesis delay. Genesis delay is 86400 (1 day) so it should be correct afaik.

**potuz** 09:38
Oh so the genesis in the readme is not a config value. Yeah I suppose it's fine but given both Alex and me were confused by this, probably better to keep min genesis time which is a configuration value?

**parithosh** 11:08
Ah sure, Fair enough. In the end you just have to pass the config to the client and it understands it, afaik you don't explicitly specify the genesis time as a cli flag right?

**terencechain** 13:33
No we don't

**ralexstokes** 15:41
yeah i just got confused but this is the way all the software expects so lets do it this way


### 2022-06-15

**ajsutton** 00:00
<@199561711278227457> Was it intentional that the Sepolia bootnode is the same as the ropsten one? It seems to be just a bootnode so doesn't have eth2 in the ENR and isn't network specific so it will work, just wanted to check so you aren't running a separate sepolia bootnode that will never get used. 🙂

**parithosh** 03:29
Yea it's a generic bootnode that we reuse for networks. I haven't setup the EF one yet (will do so later today) and will update client  team bootnodes as well once they're up.


### 2022-06-16

**ajsutton** 01:02
We're having "fun" with our prater nodes again.  I'm guessing it will stop finalizing (probably already has). They will come back up soon.

**ajsutton** 01:02
The fun is purely ansible related, no issues with Teku.

**ralexstokes** 17:34
if anyone would like an enode for peering on sepolia, dm me and i'll send over


### 2022-06-17

**paulhauner** 03:09
Fun fact: Sepolia genesis state root is `0xfb9a` and the genesis block root is `0xfb9b` 🌈


### 2022-06-20

**ralexstokes** 14:05
anyone know if there is a sepolia.beaconcha.in up yet?

**jgm** 14:12
Looks like <@&595683609080365088>  validators aren't joining the sepolia party.

**nishant0** 14:13
we had some config issues in genesis, so that might have caused some issues. We are currently looking at it now

**ralexstokes** 14:17
i am seeing some missed slots (more than i'd like)

**jgm** 14:20
They are only the prysm ones, as far as I'm aware.

**jgm** 15:01
Do we know who is running validators 1550-1569?  They don't appear to be active.

**ralexstokes** 15:11
everyone is in blocks of 100 for now

**ralexstokes** 15:11
lets go check

**ralexstokes** 15:11
oh i lied

**ralexstokes** 15:11
EF Security: 1500-1549

**ralexstokes** 15:12
oh wait, that's even outside the block listed

**prestonvanloon** 15:12
prysm is online now and stable

**jgm** 15:12
Yes, they are post-genesis validators.  But they are still permissioned, so someone should know who they are <@199561711278227457> perhaps?

**prestonvanloon** 15:12
we were pointing to an old genesis.ssz file and only realized a few moments before genesis

**jgm** 15:14
Yep looking good.

**parithosh** 15:18
1550-1569 would be the redundant validators we plan on withdrawing to inflate the supply. I forgot to start them up on the ef infra and I'll do so soon.

**jgm** 20:52
<@543900561460822016> not seeing any sync committee contributions from your validators.  What beacon client(s) are you running?

**lightclient** 21:24
interesting - i’m running nimbus

**lightclient** 21:26
```
nimbus-v22.5.2[176440]: NOT 2022-06-20 23:25:26.077+02:00 Sync committee message sent topics="beacval" message="(slot: 2227, beacon_block_root: \"55679b88\", validator_index: 1110, signature: \"b699fa5a\")" validator=af917d08 delay=-1s922m
s866us679ns
```

**lightclient** 21:26
i see this in my logs? any idea how to further debug?

**jgm** 21:32
Looking at that block:

```
$ ethdo block info --blockid=2227 --verbose
Slot: 2227
Epoch: 69
Timestamp: 2022-06-20 21:25:24 +0000 UTC
Block root: 0x55679b8895825c1602f9afb3925ae7f4090e5bc496a48b291cae72bf40acc8ed
Body root: 0xaf2e2edd7cef258dc3b592095377e38bd9cc96dc7c6b2b9301d4cff0a8590234
Parent root: 0x36ac449d087f4e92e4f63ddb6e2076cdb001dc8ba42c07b008d6b16d9ddf2cb2
State root: 0x8bf67f9dd56fcc7181cceb8a8aa291aaf14dded8c6e5cba719febae143c72dea
Graffiti: Nimbus/v22.5.2-eb6b7a-stateofus
Ethereum 1 deposit count: 0
Ethereum 1 deposit root: 0xd70a234731285c6804c2a4f56711ddb8c82c99740f207854891028af34e27e5e
Ethereum 1 block hash: 0x500a311931357724db96b9aec1626834bae4843a0b3a75ddb2c27f3abcb5e2b6
Sync aggregate: 480/512
  Contributions: ✓✓✕✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✕✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✕✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✕✓✓✓ ✓✓✓✕✓✓✓✓ ✓✓✓✓✓✓✓✕ ✓✕✓✕✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✕✓✓✕✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✕✓✓✓ ✓✕✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✕✓✓✓✕ ✓✓✓✓✓✓✓✕ ✓✓✓✓✓✓✓✓ ✓✓✓✓✕✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✕✓✓ ✕✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✕✓✓✓✓✓ ✓✓✓✓✓✓✓✕ ✓✓✓✓✓✓✕✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✕✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✕ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✕✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✕✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✕
  Contributing validators: 720 422 1334 757 974 1249 967 1498 307 255 18 756 1099 1455 338 1451 903 886 874 363 634 328 888 798 1331 12 1011 21 1207 446 416 1418 500 1009 1253 793 1293 177 162 1265 502 1071 103 799 1426 388 969 1043 979 435 753 1098 1368 1039 1055 313 1302 1345 856 1366 1566 178 270 559 505 1500 1250 1091 997 889 503 827 1434 524 56 519 439 222 350 187 900 858 78 1317 1252 819 567 1390 1410 1214 872 320 258 63 955 1478 1013 741 487 85 661 535 84 322 684 1048 1382 993 1519 662 828 38 936 1329 11 628 625 1346 493 1216 566 653 965 1308 1090 938 236 944 1285 104 1563 839 1051 43 1026 369 1003 1492 558 1384 670 310 1240 1256 650 608 352 880 735 730 1224 399 939 1220 580 672 93 914 633 379 300 1297 1452 37 578 134 561 596 234 216 507 748 194 3 26 676 1412 831 873 960 891 705 904 589 1219 857 1062 932 887 927 298 173 122 1525 582 323 643 1504 1557 68 1392 734 100 1066 1239 977 1544 1234 1299 950 196 1321 1506 135 583 482 30 411 1257 376 273 164 818 1047 1489 1503 1085 213 1010 1212 1356 74 481 667 285 474 918 688 299 942 406 731 1538 318 166 321 721 280 673 970 987 172 882 278 1351 971 812 1259 713 1014 431 1052 1079 577 72 1543 185 641 691 465 155 1388 17 727 463 926 133 935 1284 1291 865 528 1054 875 1444 1294 1325 228 1096 341 204 1531 332 1221 351 1032 1027 1211 778 645 282 963 1551 656 692 477 207 1002 992 221 419 678 924 994 449 722 0 1509 339 230 1083 1264 728 1279 1456 593 468 548 1363 1567 189 1326 797 902 549 659 614 460 1080 1007 1201 1437 447 1357 334 348 22 1447 1406 53 101 303 309 999 679 203 1058 113 592 368 237 34 1081 644 848 949 837 1049 397 87 696 1217 686 443 760 699 1463 169 1370 1290 1475 1549 600 402 180 1269 39 418 452 603 983 526 261 353 1441 698 304 527 46 896 1497 1479 664 612 263 907 814 820 347 153 921 1457 445 150 31 685 1097 788 973 398 48 157 1405 429 1084 959 62 863 13 1320 224 1306 755 726 1236 1462 853 571 1422 948 108 562 1343 1324 841 128 1371 1494 1496 744 898 1454 1232 283 291 1402 437 497 1424 1053 1403 241 847 953 522 345 1063 1395 395 745 248 1364 1029 499 624 219 28 811 521 1025
...
```
The ones missing are all in the 1100-1199 range.

The block root looks okay, so not sure why they aren't getting through to the other nodes.  Do you know the most recent block you proposed?

**lightclient** 21:35
not sure if it's the _latest_ but i think i proposed in slot 2219

**lightclient** 21:35
actually 2260 seems to be my latest

**jgm** 21:39
```
$ ethdo block info --blockid=2260 --verbose
Slot: 2260
Epoch: 70
Timestamp: 2022-06-20 21:32:00 +0000 UTC
Block root: 0x22e326de26de78ae147bbe893087ccfce4159acac76795b700c579c6d3b46fb5
Body root: 0xe6a76dfff421e5504eab60b4c88d1eff59cca6812bee44eb9c6f948a8f02321e
Parent root: 0xbcef9bf5816faf584dc0ae00b6dcc43265a0808cfa66d8b7c65c25125b6c5ea2
State root: 0x72c032fed5ccd6b35fe5e695e866611e9ff19dec69c414fde5c404dd0bac790b
Graffiti: hello world
Ethereum 1 deposit count: 0
Ethereum 1 deposit root: 0xd70a234731285c6804c2a4f56711ddb8c82c99740f207854891028af34e27e5e
Ethereum 1 block hash: 0x500a311931357724db96b9aec1626834bae4843a0b3a75ddb2c27f3abcb5e2b6
Sync aggregate: 480/512
  Contributions: ✓✓✕✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✕✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✕✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✕✓✓✓ ✓✓✓✕✓✓✓✓ ✓✓✓✓✓✓✓✕ ✓✕✓✕✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✕✓✓✕✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✕✓✓
✓ ✓✕✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✕✓✓✓✕ ✓✓✓✓✓✓✓✕ ✓✓✓✓✓✓✓✓ ✓✓✓✓✕✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✕✓✓ ✕✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✕✓✓✓✓✓ ✓✓✓✓✓✓✓✕ ✓✓✓✓✓✓✕✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✕✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✕ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓
✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✕✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✕✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✕✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✓ ✓✓✓✓✓✓✓✕
  Contributing validators: 720 422 1334 757 974 1249 967 1498 307 255 18 756 1099 1455 338 1451 903 886 874 363 634 328 888 798 1331 12 1011 21 1207 446 416 1418 500 1009 1253 793 1293 177 162 1265 502 1071 103 799 1426 388 969 1043 979 435 753 1098 1368 1039 1055 313 1302 1345 856 1366 1566 178 270 559 505 1500 1250 1091 997 889 503 827 1434 524 56 519 439 222 350 187 900 858 78 1317 1252 819 567 1390 1410 1214 872 320 258 63 955 1478 1013 741 487 85 661 535 84 322 684 1048 1382 993 1519 662 828 38 936 1329 11 628 625 1346 493 1216 566 653 965 1308 1090 938 236 944 1285 104 1563 839 1051 43 1026 369 1003 1492 558 1384 670 310 1240 1256 650 608 352 880 735 730 1224 399 939 1220 580 672 93 914 633 379 300 1297 1452 37 578 134 561 596 234 216 507 748 194 3 26 676 1412 831 873 960 891 705 904 589 1219 857 1062 932 887 927 298 173 122 1525 582 323 643 1504 1557 68 1392 734 100 1066 1239 977 1544 1234 1299 950 196 1321 1506 135 583 482 30 411 1257 376 273 164 818 1047 1489 1503 1085 213 1010 1212 1356 74 481 667 285 474 918 688 299 942 406 731 1538 318 166 321 721 280 673 970 987 172 882 278 1351 971 812 1259 713 1014 431 1052 1079 577 72 1543 185 641 691 465 155 1388 17 727 463 926 133 935 1284 1291 865 528 1054 875 1444 1294 1325 228 1096 341 204 1531 332 1221 351 1032 1027 1211 778 645 282 963 1551 656 692 477 207 1002 992 221 419 678 924 994 449 722 0 1509 339 230 1083 1264 728 1279 1456 593 468 548 1363 1567 189 1326 797 902 549 659 614 460 1080 1007 1201 1437 447 1357 334 348 22 1447 1406 53 101 303 309 999 679 203 1058 113 592 368 237 34 1081 644 848 949 837 1049 397 87 696 1217 686 443 760 699 1463 169 1370 1290 1475 1549 600 402 180 1269 39 418 452 603 983 526 261 353 1441 698 304 527 46 896 1497 1479 664 612 263 907 814 820 347 153 921 1457 445 150 31 685 1097 788 973 398 48 157 1405 429 1084 959 62 863 13 1320 224 1306 755 726 1236 1462 853 571 1422 948 108 562 1343 1324 841 128 1371 1494 1496 744 898 1454 1232 283 291 1402 437 497 1424 1053 1403 241 847 953 522 345 1063 1395 395 745 248 1364 1029 499 624 219 28 811 521 1025
```

So your contributions aren't even being put in your own blocks, which sounds pretty weird.  <@&595681804422479873>  any ideas?


### 2022-06-21

**arnetheduck** 08:27
I guess it could happen if the "best" sync contribution differs from the one the client produced in the previous slot - we'd need to take a look at the sync committee message from 2259 that <@543900561460822016> produced

**lightclient** 08:34
lmk if i can do anything to help

**arnetheduck** 08:35
`grep " Sync committee message sent.*2259"`

**lightclient** 08:39
attached
[attachment: message.txt]

**parithosh** 13:36
I have the `--Xmetrics-block-timing-tracking-enabled` flag enabled on teku, I do see that there's a higher than normal number of late arrival of blocks. Would that be related in any way to the sync committee messages issue we see?

e.g:
```
13:23:44.295 WARN  - Late Block Import *** Block: 6f086ebd1d70d0d675d92759bfaf633fb54c45570d67a50ef32439b28cbb2c7e (7018) proposer 1166 arrival 8285ms, pre-state_retrieved +3ms, processed +6ms, transaction_prepared +0ms, transaction_committed +1ms, completed +0ms
13:24:08.328 WARN  - Late Block Import *** Block: 9024fb14028aac4138493126e2b849eb30d0214ff7ddbca4df37e0c2e911a523 (7020) proposer 1137 arrival 8318ms, pre-state_retrieved +3ms, processed +6ms, transaction_prepared +0ms, transaction_committed +0ms, completed +1ms
13:25:20.290 WARN  - Late Block Import *** Block: cf0a2e9b1f00e91c57b22a6724de2c837b618be78b8250642215f52642e31976 (7026) proposer 1126 arrival 8281ms, pre-state_retrieved +3ms, processed +5ms, transaction_prepared +0ms, transaction_committed +0ms, completed +1ms
```

^ 3 late slots within 10 slots. This isn't a regular thing, I see it sporadically in the logs, yet to find a pattern/link anywhere.

**parithosh** 13:48
^ Ah well, I guess the most obvious pattern is that they all belong to the same trache. Proposer 1126,1137 & 1166 are all validator keys run by <@543900561460822016>

**lightclient** 14:11
[attachment: unknown.png]

**jgm** 14:20
<@543900561460822016> curious as to your setup.  Are you running on particularly low-powered hardware, or have constricted bandwidth?  Would be interesting to understand what's going on here.

**lightclient** 14:23
<@144468805697929216> dm'd u


### 2022-06-22

**parithosh** 16:18
We're going to be migrating most of the EF prater stack soon, expect keys to go offline and potential non-finality for a short duration.

**parithosh** 18:15
they should be back up now 😄


### 2022-06-26

**_tonysun** 01:12
Is anyone aware that Goerli network is down?

**jgm** 23:02
We appear to have some new validators on sepolia that aren't attesting, in the 1573-1778 range.  <@199561711278227457> any idea who these belong to?

And it appears that a subset of the <@&688101493978562687> validators have been offline for a few days now (200-219, 280-299).

**funnygiulio** 23:22
mine seems to be good

**jgm** 23:23
Are you running the validators 200-219 and/or 280-299?

**funnygiulio** 23:25
no it does not seem to

**funnygiulio** 23:26
i am honestly not sure which ids are mine 🙂

**funnygiulio** 23:26
but most of them are >300 and they run on one machine

**jgm** 23:28
Ah, I was reading the table incorrectly.  The downed validators 200-219 and 280-299 are owned by <@&836981603216654336>

**jgm** 23:38
(Related: it would be great if <@199561711278227457> you could keep https://github.com/eth-clients/merge-testnets/tree/main/sepolia up to date when new validators are assigned to make it easier to know who to talk to when validators go offline.)


### 2022-06-27

**parithosh** 14:05
Yup, I'll update the README to show the new validators


### 2022-06-28

**ryanleeschneider** 19:21
Is finding peers on Sepolia extremely slow for others as well?  I started some new nodes and several minutes later they still have mostly between 0 and 4 peers.

**daniellehrner** 19:25
I guess most clients don’t yet have the DNS configuration for Sepolia added, as it’s fairly new.  Just today I added it to Besu and could do a snap sync in just a few minutes, with a steady number of peers.


### 2022-07-19

**ajsutton** 10:34
Doing some maintenance on Teku's prater validators so they're currently offline.  They'll come back all nice and shiny and merge ready soon (I hope).

**ajsutton** 10:34
And if there are 50,000 slashings that's probably my fault.

**ajsutton** 11:07
And we're back.


### 2022-08-01

**paulhauner** 02:57
I accidentally committed to the master branch on `eth-clients/goerli`: https://github.com/eth-clients/goerli/commit/24760cd4b46c4f2274cf333375bfbf6133f44401

Apologies, I clicked the wrong button in the Github UI. I doubt this is a controversial change anyway.

**potuz** 10:56
Should be easy to protect the master branch and require a PR, who has rights to it? The other day I almost did the same with Aditya's repo


### 2022-08-25

**parithosh** 13:49
Goerli seems a bit wonky rn, anyone performing updates or something?

**ryanleeschneider** 16:59
wonky in what way?

**ryanleeschneider** 17:02
I do see two large-ish reorgs around the time you posted (timestamps below in UTC):

```
Aug 25 13:13:52 ip-10-0-65-20 teku[12613]: 2022-08-25 13:13:52.287 INFO  - Slot Event  *** Slot: 3743769, Block: 62f11e6492c33f027a8dbaf5a8ed4a3f94167b762530350b1a9f0f381c179149, Justified: 116990, Finalized: 116989, Peers: 51
Aug 25 13:14:04 ip-10-0-65-20 teku[12613]: 2022-08-25 13:14:04.312 INFO  - Slot Event  *** Slot: 3743770, Block:                                                        ... empty, Justified: 116990, Finalized: 116989, Peers: 51
Aug 25 13:14:05 ip-10-0-65-20 geth[12614]: INFO [08-25|13:14:05.285] Imported new potential chain segment     blocks=1   txs=170  mgas=29.988  elapsed=100.321ms    mgasps=298.924   number=7,469,671 hash=c13cff..2c94f0 dirty=1023.7
1MiB
Aug 25 13:14:05 ip-10-0-65-20 teku[12613]: 2022-08-25 13:14:05.945 INFO  - Reorg Event *** New Head: c5668fac5ab0345605b1fdc6ffffb332237a4e4b161861ba53f1e5cca14d1a3f (3743770), Previous Head: 62f11e6492c33f027a8dbaf5a8ed4a3f94167b
762530350b1a9f0f381c179149 (3743769), Common Ancestor: 70ce9fee922a1651b861a5f620590b85387fb4d11ec9f1d618fa709ac6586417 (3743739)
Aug 25 13:14:06 ip-10-0-65-20 geth[12614]: INFO [08-25|13:14:06.014] Chain reorg detected                     number=7,469,669 hash=883204..8708c3 drop=19 dropfrom=ba8d3d..2f019d add=2  addfrom=c13cff..2c94f0
Aug 25 13:14:06 ip-10-0-65-20 geth[12614]: INFO [08-25|13:14:06.038] Chain head was updated                   number=7,469,671 hash=c13cff..2c94f0 root=503309..25a1f0 elapsed=87.452701ms
```

**ryanleeschneider** 17:02
and:

```
Aug 25 13:15:16 ip-10-0-65-20 teku[12613]: 2022-08-25 13:15:16.365 INFO  - Slot Event  *** Slot: 3743776, Block:                                                        ... empty, Justified: 116991, Finalized: 116989, Peers: 52
Aug 25 13:15:24 ip-10-0-65-20 geth[12614]: INFO [08-25|13:15:24.611] Imported new potential chain segment     blocks=1   txs=58   mgas=11.992  elapsed=162.187ms    mgasps=73.941    number=7,469,690 hash=e9eee0..1a178c dirty=1023.5
2MiB
Aug 25 13:15:28 ip-10-0-65-20 teku[12613]: 2022-08-25 13:15:28.480 INFO  - Reorg Event *** New Head: 386918327bd950fb61cfbdfb06e519edf071517891520672b60062b96b160731 (3743777), Previous Head: 3d1a8ba8ddc58a627132409a031ed3a436bcce
d01fb24f3886757cd6002989a3 (3743775), Common Ancestor: 70ce9fee922a1651b861a5f620590b85387fb4d11ec9f1d618fa709ac6586417 (3743739)
Aug 25 13:15:28 ip-10-0-65-20 teku[12613]: 2022-08-25 13:15:28.546 INFO  - Slot Event  *** Slot: 3743777, Block: 386918327bd950fb61cfbdfb06e519edf071517891520672b60062b96b160731, Justified: 116991, Finalized: 116989, Peers: 50
Aug 25 13:15:28 ip-10-0-65-20 geth[12614]: INFO [08-25|13:15:28.646] Chain reorg detected                     number=7,469,669 hash=883204..8708c3 drop=7  dropfrom=321c49..22ca2d add=21 addfrom=e9eee0..1a178c
Aug 25 13:15:28 ip-10-0-65-20 geth[12614]: INFO [08-25|13:15:28.819] Chain head was updated                   number=7,469,690 hash=e9eee0..1a178c root=bbb3ee..d548fc elapsed=250.046984ms
Aug 25 13:15:36 ip-10-0-65-20 geth[12614]: INFO [08-25|13:15:36.217] Imported new potential chain segment     blocks=1   txs=34   mgas=6.715   elapsed=42.371ms     mgasps=158.478   number=7,469,691 hash=e7ebdd..c3c7c6 dirty=1023.2
6MiB
Aug 25 13:15:36 ip-10-0-65-20 geth[12614]: INFO [08-25|13:15:36.487] Chain head was updated                   number=7,469,691 hash=e7ebdd..c3c7c6 root=39451b..e4e62b elapsed=2.791818ms
```


### 2022-08-26

**parithosh** 09:00
Yea, I meant the reduced participation rates and subsequent reorgs. Seems like the lighthouse team already responded to the participation rates concern and we seem to be stable again.


### 2022-09-09

**parithosh** 12:43
I'm running a round of updates on goerli, expect some fluctuating participation rates

**potuz** 16:21
We're causing disruption in Goerli for about 2 hours. Apologies.

**potuz** 18:29
Things should be back to normal now


### 2022-09-20

**prestonvanloon** 17:10
Hi, is Ropsten still supported or can we turn down our validators?


### 2022-09-22

**duncans** 17:50
the .de Goerli PoW faucet is failing for me (throwing the proxy ip warning that i dont know how to fix). Is any kind soul able to send 32E to 0x3a6AfdDC259dBC64Fd29Fa24885b18cb1b39421E ?

**duncans** 17:51
Trying to practice setting up a home solo validator


### 2022-09-28

**0xdozer** 01:56
what's the best way to get goerli testnet eth these days?  have used the paradigm/alchemy faucets but looking to get a bit more (10s of ETH)


### 2022-09-29

**terencechain** 12:57
Hi <@199561711278227457> ,  what tools are used to generate genesis states for test nets? We are wondering if we're at a point now that we can delete "start from deposits" code and just always assume a genesis state in the db. This would open up a lot of cleanup opportunities.

**parithosh** 13:15
I'm mainly using proto's `eth2-testnet-genesis` tool ( https://github.com/protolambda/eth2-testnet-genesis). I just tested lighthouse with its `merge` state and it worked flawlessly, so it recognized the validators and didn't need to start deposit processing. I guess you're talking about prysm using the same approach?

command used to generate the merge state:
`eth2-testnet-genesis --config config.yaml --mnemonics menmonics.yaml --eth1-config genesis.json --tranches-dir /output --state-output /output`

tagging <@892053833121923094> in case the change affects hive

**__kasey__** 13:19
Do you have docs or scripts you can share that you use when you run through the process? We have an e2e framework that starts pre-genesis, which we'll need to update to use this approach before we remove any of the pre-genesis code.

**parithosh** 13:20
sure, I can send them across

**__kasey__** 13:22
that would be wonderful, thank you!

**__kasey__** 13:32
I just saw this https://github.com/prysmaticlabs/prysm/issues/11508 👍


### 2022-10-04

**__kasey__** 12:51
Gentle reminder to for this, doesn't need to be super cleaned up, rough notes or a script that I need to edit would be really helpful.

**parithosh** 12:52
Hey! sorry about that, i'll write this up now! 😄

**__kasey__** 12:56
Awesome, no worries 🙂

**parithosh** 12:57
Steps:
- You'd need to 0 all the fork blocks, so its ready at genesis (both on EL and CL fronts) 
- Set TTD as 0 in both EL and CL genesis configs
- Make sure the deposit contract is present in the EL genesis state
- Create the CL genesis with the following command:
```
eth2-testnet-genesis merge --config=/cl-config.yaml --mnemonics=/mnemonics.yaml --eth1-config=/el-config.json --tranches-dir=/tranches (output to store pubkeys) --state-output=/genesis.ssz (output merged genesis state)
```

This genesis.ssz should then work, you'll have a testnet that starts from a merged state (Tested on lighthouse, lodestar and teku).

WIP PR to upgrade kurtosis to support merged genesis as a default: https://github.com/kurtosis-tech/eth2-merge-kurtosis-module/pull/137

I'll make a similar PR in the genesis-generator, so we can have PoW genesis only as an optional flag

**parithosh** 12:57
example result, pulled it from a kurtosis run
[attachment: merge_genesis.tar.gz]

**__kasey__** 13:00
awesome, thank you. do you have examples for the configs? (`cl-config.yaml`, `mnemonics.yaml`, `el-config.json`)

**parithosh** 13:04
Yup, its in the tar file i uploaded 😄

`el-config.json = genesis.json`
`cl-config.yaml = config.yaml`

**__kasey__** 13:08
derp, thanks 🙂


### 2022-11-01

**lightclient** 15:46
what is the new testnet meeting link

**lightclient** 15:46
<@199561711278227457>

**parithosh** 15:48
https://chainsafe-io.zoom.us/j/89813607840?pwd=TjFDZHBreElwdWZhVjYvYjg3RHEzUT09


### 2022-11-03

**lightclient** 15:31
Should we begin the deprecation process of Goerli?

**ralexstokes** 15:31
i think instead we start a push to migrate ppl to sepolia

**ralexstokes** 15:32
don't need to touch goerli substantially immediately

**timbeiko** 15:32
having pushed people to move to goerli this past year, I'd like to see "one last thing" we do to keep things manageable for the next year-ish as we transition

**lightclient** 15:32
i think we need a commitment that goerli's time is limit and big projects need to begin looking at migrating -- my understanding is a lot of ppl test on goerli bc it has the deployments for uniswap, opensea, etc already

**sky.cactus** 15:32
I wouldn't call it deprecation, just "don't fix the goETH supply issue".

**lightclient** 15:33
i think it needs to be deprecation because the "don't fix the goETH supply issue" will just accelerate it's path toward a paid testnet

**lightclient** 15:33
if infura and validators spin down, goerli is effectively dead - so we should make a commitment that that is coming at some point in the future

**timbeiko** 15:35
I think if we want to shut down Goerli, we need both broad infra support for Sepolia (it's starting, but not quite on par with Goerli yet) as well as a reliable validator testnet

**sky.cactus** 15:35
Paid testnet != dysfunctional/offline/not-working testnet.

**ralexstokes** 15:35
it sounds like we are getting rolling ephemeral staking testnets

**ralexstokes** 15:35
to micah's point, we could move most testing to sepolia, have ephemeral staking testnets and *still* have a "paid"  testnet simply bc we didn't do anything to goerli

**ralexstokes** 15:36
there _is_ space for an incentivized testnet

**timbeiko** 15:36
I think if we want to make Goerli an incentivized testnet, it should be an explcit commitment to the extent "we" can make one

**sky.cactus** 15:37
Why do you think that is necessary?

**timbeiko** 15:37
A lot of testnet infra exists with the assumption GoETH is free

**sky.cactus** 15:37
I'm still struggling to understand why the current situation is a problem.

**timbeiko** 15:37
e.g. faucets

**timbeiko** 15:37
if it becomes paid, you basically lose all that

**sky.cactus** 15:37
What is the sad user story here?

**ralexstokes** 15:38
ppl want to use goerli for testing and cant

**timbeiko** 15:38
I also think making it paid means all the bots/faucet drainers of the past year "win"

**ralexstokes** 15:38
there simply is not liquid goETH available

**timbeiko** 15:38
so we're rewarding everyone who was "smart enough" to drain all the faucets, making the experience worse for literally everyone else

**sky.cactus** 15:39
I *think* my argument against your position (though maybe not since I'm not totally clear on your position) is that we shouldn't care so much about people who are building stuff that depends on Infura to work.  We should be focusing our efforts on supporting dapp developers who run their own software, and encourage their users to do the same.

**ralexstokes** 15:39
that seems like a bit of a sunk cost fallacy, assuming we have upgrade paths like i mentioned above to new testnets

**ralexstokes** 15:39
(re tim's last message)

**timbeiko** 15:39
I think GoETH being valuable will also make Goerli stickier

**timbeiko** 15:39
then people have a vested interest in keeping it around - that might be OK if we _want_ an incentivized testnet. It doesn't feel like that's something core devs ever wanted though (as we didn't create one), so I'm more uneasy with Goerli morphing into that than if, say, we created an incentivized testnet from scratch

**timbeiko** 15:40
I don't understand how Infura relates to this 🤔 ?

**sky.cactus** 15:40
I *think* you are saying that "existing infrastructure uses goerli", which I'm interpreting to mean "centralized stuff like Infura".

**sky.cactus** 15:41
Anyone who is building actually censorship resistant software should have zero problem moving to Sepolia.

**timbeiko** 15:41
ha, right fair

**sky.cactus** 15:42
The only reason one would want to stay on Goerli is because either you need to integrate with a bunch of stuff that is on Goerli (network effects are strong), or because your software relies on centralized infrastructure that only supports Goerli.  For the latter case, I don't care to support those people.  For the former case, I think we *want* to give weak incentives to start migrating to Sepolia specifically because strong network effects make the process slow.

**parithosh** 15:43
In our current paradigm, Goerli is our only public way to test being a validator before doing it on mainnet. Plenty of staking providers use it as a form of staging before mainnet. 

We have plans for ephermeral testnets, etc - but we don't know if they work. So our current only option is to keep goerli alive as a service we provide to the staking community. They can't migrate away at all, dapp devs can and probably should.

**parithosh** 15:44
We could probably drop some sep.ETH to dapps that we can identify on goerli, to make it easier for them to move? We have much lower supply constraints anyway

**parithosh** 15:47
Even if we deprecate goerli and have sepolia as the only testnet, we'd still need to solve the problem of having a really large beaconchain in order to ensure we don't deploy things that can't work at mainnet size. So either we'd need another testnet or we can find a way to keep goerli around.

**ajsutton** 21:11
One other factor here is that we haven't been able to add validators to goerli fast enough to keep up with mainnet which reduces its usefulness as a testnet for consensus client devs testing as well.  Periodically starting new testnets for validators to test on, with as many validators as we care to shove into the genesis state, would make it much easier to keep up with mainnet validator count.

**ajsutton** 21:12
Which is Pari's last point now I read it properly. 🙂

**ajsutton** 21:13
I guess we lack the history aspect of the long chain but that doesn't matter as much in my mind. Large world state does make a difference for ELs but that will grow on Sepolia as dapps move over and time progresses.

**potuz** 22:19
The one thing we lose with launching new testnets for CL teams is the non trivial topology of the network. I'd suspect that Goerli is more useful with less validators than a testnet with twice as many validators concentrated in 4 clusters

**ajsutton** 22:30
True, I'd say both large validator set and distributed are very useful. Goerli is well behind mainnet on both counts these days though.

**ajsutton** 22:30
That said, distribution would be a lot worse if dapps weren't running on the testnet since you basically wouldn't have any non-validating nodes.


### 2022-11-04

**m.kalinin** 06:39
My argument on the historical data access was to be able to test historical data expiry (EIP-4444). Someone may want to check archival node capability with expired blocks data distributed out of the protocol. On the mainnet this kind of tests could take huge amount of time. Although, I guess Sepolia after it has been running for more than 1 year may also serve this goal well

**yorickdowne** 16:50
We're discussing <https://notes.ethereum.org/@mario-havel/stakers-testnet> over on ethstaker Discord. Seeing an ephemeral staking testnet sooner rather than later would be a-ma-zing. For this reason constant reset has my vote. "if testnet ETH runs out" can be handled with a sufficiently large genesis faucet fund that can handle Nx queue depth for the lifetime of the network. No need to be stingy here. 10x or 100x or even 1000x is reasonable, for each faucet. All state resets anyway. "If network doesn't reach finality" can be handled with a sufficiently large genesis validator set. If genesis validator set >= max queue depth / 0.3, we're good. We likely want a size that rivals mainnet anyway. 500k or 1mil validators in the genesis set feels reasonable, so the testnet can also be used to reason about main. In 4 weeks, even if every single validator that is added is abandoned, not enough can be added to cause non-finality.

What can the ethstaker crew do to make this easier on client teams and get this sooner? What's the MVP? What is must-do for client teams, and what could be delegated to a community effort?

**remyroy** 19:34
Some of my notes on that ephemeral testnet proposal: <https://twitter.com/remy_roy/status/1588613245321072643>


### 2022-11-05

**jimmygchen** 09:52
What's everyones' view on client teams rolling out new network configs ( when needed) for this new staker-testnet client option, rather than building a rollback mechanism? I think some of the ideas proposed could help with extending the lifetime of this testnet, so the reset doesn't happen to often and introduce too much overhead

**jimmygchen** 09:53
potential downside (or not) i see is validators running older versions of the clients would stay on the old testnet until it dies, and updating the client version would force them to join the new testnet

**yorickdowne** 09:56
As long as that decreases, not increases, load on the client teams. I'd be a bit worried that we are tying up resources with "here's your quarterly testnet reset"

**ajsutton** 11:02
Adding the config to clients is really simple so I wouldn't worry about that. But generally client teams run the majority of validators and the setup of the boxes to run that is quite time consuming. We can automate it further but that will take a fair bit of effort too.

**yorickdowne** 11:13
That's relative to running a new testnet, regardless of whether it's ephemeral, is that right?

**yorickdowne** 11:18
ethstaker may be able to help with initial setup. I have ansible runbooks that initial-configure the host and then run an ethereum node in docker, any client combination

**ajsutton** 21:20
Yes. We also have a lot of automation including spinning up new hosts etc but there’s always something involved that winds up taking a bunch of time. It would probably get more streamlined if we did it more often though.


### 2022-11-10

**tmiychao** 13:13
What do you mean by network configs vs rollback mechanism? 
Network config should be as close to mainnet as possible but if there are some consensus options configurable in clients, I agree to consider tweaking faster leakage of validators, etc.

**tmiychao** 13:18
If you mean to generate a new config file for each ephemeral network life, I like the idea as well. The whole thing could be run by an external script which just monitors the node, generates config and throws database when needed. The problem is it might not be that stable and in case when only genesis validators run this script, the rest of the active network might fork and go on. Having lifetime of the network defined within client would kill all nodes at certain epoch. 
Proper implementation in client is still needed. Adding a preconfigured network option can be combined with a function for maximum lifetime and the rollback mechanism could just abuse the fork choice (not sure if that is trivially possible)

**javimaravillas** 19:32
Can you share what you have? I'm trying to work on this

**yorickdowne** 20:00
<https://github.com/CryptoManufaktur-io/backend-ansible> ... it's not terribly well documented. site.yml does initial config and node.yml deploys eth-docker on it. Some of the runbooks can be removed like the email setup and unattended-upgrades, unless you want to keep it.


### 2022-11-11

**jimmygchen** 14:23
what i meant was adding a dedicated network profile built in to each client, e.g. so when users start the clients with `--stakers-testnet`, it points to its current network config file (e.g. network ID 55555). 
When it's time for the network to reset, client teams could update just the network ID & chain ID for this network configuration (e.g. to 66666), so that running the new version of clients with `--stakers-testnet` would point to the new testnet (66666). 
Users running old versions of the client would still be on the old testnet (55555). The old testnet then dies naturally once everyone stop running the old client version. This could be useful for practicing the staking setup, but less useful for multi-version interop testing.. (still possible to do so via providing the config file via the command). I guess the benefit is that it doesn't require any rollback mechanism to be built into client code, and only requires client to add a new network configuration, and update once in a while.

**jimmygchen** 14:24
(sorry for the late response - was on a long-haul flight)

**tmiychao** 17:14
Got it, thanks for elaborating on this! It sounds a bit like a hard fork to me, since only those who update will participate in the new network. But compared to a normal hardfork, there is no way for people to update in advance and old network will just continue as a fork. Another trade off is an overhead for client devs who have to update network periodically and for genesis validators/infrastructure providers to update at certain time. Coordination mechanism in client itself would make it much smoother. Maybe there could be a compromise of manual updates + checks in the client software


### 2022-11-29

**tmiychao** 14:13
Just to share an update, here is an overview of the ephemeral testnet project: https://github.com/taxmeifyoucan/ephemeral-testnet
For dedicated discussion, join our matrix channel https://matrix.to/#/#staker-testnet:matrix.org


### 2022-12-21

**parithosh** 12:08
We're migrating some EF goerli instances, expect some downtime


### 2022-12-25

**donschoe** 11:53
Shall we move this channel up to general moving forward?


### 2023-01-03

**protolambda** 16:43
Shall we move this channel up to general


### 2023-01-09

**sambacha** 21:47
Hello, whom can hook me up with a large amount of Sepolia Eth ? We want to setup a validator cluster for SecureRpc Relay testing

**lightclient** 21:52
sepolia is gated, so you can’t stake with sep eth

**sambacha** 21:53
wat am i to do then :(((((

**sambacha** 21:53
we want support this yes , whom must i appeal to yes

**lightclient** 21:55
probably <@199561711278227457>

**sambacha** 21:55
i shall christen our graffiti with the name of your handle ser

**sambacha** 21:56
Danke

**parithosh** 22:06
You'd have to follow the instructions and post here: https://github.com/eth-clients/sepolia/issues/12

But the existing validator set has decided that its a bad idea to make the validator set in sepolia bigger unless there are really good reasons to do so as each new entity makes it harder to co-ordinate upgrades. If there's a strong reason to host validators, we can help you host more validators on Goerli or show you how to setup your own private testnets. Additionally there's an upcoming ephermeral testnet idea that a lot of community members are working on, perhaps that could also be a good fit.

**sambacha** 22:07
We need Sepolia

**sambacha** 22:07
i give you my phone number to text me no problem i am always available habibi

**parithosh** 22:07
Is there some specific reason you need to run validators on sepolia?

**sambacha** 22:08
Yes we have a few issues on Goerli

**sambacha** 22:08
i am mere pleb ser i will return with engineers notes as to why tomorrow if this ok

**parithosh** 22:08
Of course 🙂

**sambacha** 22:08
We do not need help hosting :))))))))

**sambacha** 22:09
i should ask if you need help hosting

**sambacha** 22:10
No cloud service provider usage , all organic spare no expense

**sambacha** 22:10
Thank you for answering so quickly <@199561711278227457> and thanks <@543900561460822016> for pointing me towards them much obliged 🫡


### 2023-01-12

**cosmic_zarathustra** 07:54
Hey guys I am trying to run a node on goerli testnet for providing an RPC endpoint for my axelar node. I have used the following documentation: https://docs.axelar.dev/validator/external-chains/ethereum and the official eth docs. I am stuck with the following error on the execution and consensus clients:

geth:
```
Jan 12 07:25:51 eth-testnet-node1 geth[3561]: WARN [01-12|07:25:51.228] Beacon client online, but never received consensus updates. Please ensure your beacon client is operational to follow the chain!
```

prysm:
```
[2023-01-12 07:54:16]  INFO initial-sync: Processing block batch of size 62 starting from  0x53bc8bf9... 1152/4750171 - estimated time remaining 60h14m10s blocksPerSecond=21.9 peers=26
[2023-01-12 07:54:18]  INFO powchain: Ready for The Merge latestDifficulty=1 network=prater terminalDifficulty=10790000
[2023-01-12 07:54:19]  INFO initial-sync: Processing block batch of size 62 starting from  0xa6972412... 1216/4750171 - estimated time remaining 60h5m53s blocksPerSecond=21.9 peers=26
[2023-01-12 07:54:22]  INFO initial-sync: Processing block batch of size 62 starting from  0x46e6c7d3... 1280/4750171 - estimated time remaining 60h14m4s blocksPerSecond=21.9 peers=24
[2023-01-12 07:54:25]  INFO initial-sync: Processing block batch of size 63 starting from  0xd7c1ab67... 1344/4750172 - estimated time remaining 60h22m17s blocksPerSecond=21.9 peers=25
[2023-01-12 07:54:28]  INFO initial-sync: Processing block batch of size 60 starting from  0x9d648893... 1408/4750172 - estimated time remaining 60h30m33s blocksPerSecond=21.8 peers=24
```


### 2023-01-13

**jimmygchen** 00:20
<@499732156377989130>  it's not really an error, the beacon node is just syncing, and is doing it from the beginning of chain, so it's going to take a long time. if you want faster sync, you should take a look at checkpoint sync https://docs.prylabs.network/docs/prysm-usage/checkpoint-sync

**sambacha** 03:05
I have question

**sambacha** 03:05
Why must developers rely on the largesse of VCs for test net ether?

**sambacha** 03:05
a16z just launched a test net faucet, paradigm also operates one as well

**sambacha** 03:06
Why are testnets now effectively gatekeeped by VCs?

**sambacha** 03:07
This seems undesirable for a variety of reasons, namely privacy being one. Also what are the incentives for such funds operating the faucets?

**sambacha** 03:08
Its notable that both of the aforementioned VC funds also have been increasing their footprint in the developer community by providing various open source software tools and libraries

**sambacha** 03:08
🤔

**sambacha** 03:09
<:sus:903291789711114290> <:scam:776234015292129301>

**timbeiko** 03:37
They mostly write code for faucets, and people fund them. I’ve funded (and am happy to keep funding!) non-VC faucets. Ideally they should have a mechanism to avoid being drained by bots.

**cosmic_zarathustra** 04:57
Thanks for the resolution, I will look into checkpoint sync since it's taking a long time.

**cosmic_zarathustra** 06:14
I tried running prysm with checkpoint sync flags. It seems to be syncing, but occasionally throws out this log shown below. Is this app hash issue corruption of the blockchain, or a rejected block or something?

```
[2023-01-13 06:11:32] ERROR sync: Could not get reconstruct full bellatrix block from blinded body error=block hash field in execution header 0xaf44827ee7df6b816c575d6af04793a81c64e0e10cc4235618962c53bfd29623 does not match execution block hash 0x0000000000000000000000000000000000000000000000000000000000000000 handler=beacon_blocks_by_root
[2023-01-13 06:11:32] ERROR sync: Could not get reconstruct full bellatrix block from blinded body error=block hash field in execution header 0xaf44827ee7df6b816c575d6af04793a81c64e0e10cc4235618962c53bfd29623 does not match execution block hash 0x0000000000000000000000000000000000000000000000000000000000000000 handler=beacon_blocks_by_root
[2023-01-13 06:11:32] ERROR sync: Could not get reconstruct full bellatrix block from blinded body error=block hash field in execution header 0xaf44827ee7df6b816c575d6af04793a81c64e0e10cc4235618962c53bfd29623 does not match execution block hash 0x0000000000000000000000000000000000000000000000000000000000000000 handler=beacon_blocks_by_root
```

**sambacha** 11:20
why cant the test net validators do this themselves?

**sambacha** 11:20
Thanks for responding

**parithosh** 11:34
The ethstaker community might be a good place for you to get some support for this (https://discord.gg/nerC3bZg). Off the top of my head, i guess you switched from syncing to checkpoint sync with some state still leftover?

**cosmic_zarathustra** 11:42
yeah, you are right

**timbeiko** 15:04
Oh, they totally can! We even discussed giving testnet validators a "boost" on withdrawals but ultimately dropped the idea. 

But yes, on Goerli anyone could stake to get more GoETH. On Sepolia, the validator set is closed, but is controlled by client and infra teams, so these folks can also help eventually set up faucets.


### 2023-01-14

**sambacha** 01:08
this in practice is more difficult than it needs to be


### 2023-01-16

**pandapip1** 14:51
How about this: add a 10% interest rate per month on Gorli eth (i.e. multiply everybody's eth balance by `1.00000043521` every block).

This could be done by storing a "multiplier" as part of the block data every block. The `BALANCE` opcode would return the actual balance times the multiplier. Likewise with the `CALLVALUE` and `SELFBALANCE` opcodes, and all the corresponding RPC endpoints. The `CALL`, `CALLCODE`, `CREATE`, and `CREATE2` have their value *divided* by the multiplier, and likewise with EOA transactions. The cost of gas is also divided by the multiplier.

**pandapip1** 14:53
Similar logic would be added to the gorli beacon chain

**jgm** 15:56
Last time we talked about this I thought that the general idea was to move to:
  - testnet with stable validator set for dapp and general execution layer testing: sepolia
  - testnet with open validator set for validator testing: successor to goerli, reset every ~ 6 months

Has this changed?

**parithosh** 15:58
Nope, that's still the general idea as far as I know. Mario, pk910, Remy et all are working a lot on the re-genesis/ephermeral testnet idea.

**lightclient** 17:39
i think the problem is more that client teams don't want a testnet-specific fork, not the actual method of inflating the goerli supply

**pandapip1** 18:29
How about having the multiplier default to 1 if the parameter is missing from the block data? This way, no fork is needed (and if we wanted to make real ETH inflationary or even more deflationary, we can).

**lightclient** 20:50
this was discussed and CL teams were generally okay with this, but ultimately was decided to just deprecate testnets instead

**timbeiko** 22:28
the argument against it is that for any value that's meaningful on a testnet (i.e. a 2x multiplier), then you can have someone crash the network "relatively quick"

**timbeiko** 22:28
perhaps if someone came up with a number that's high enough to provide good user funding but low enough as to not cause the testnet to blow up by compounding withdrawals, then CL teams could be convinced?


### 2023-01-18

**pandapip1** 04:45
Withdrawls here wouldn't be affected, as they would effectively scale with the supply

**arwer13** 10:56
Hello! I've got a question about withdrawals-devnet-3
It has block gas limit `0x400000 (=4,194,304)`. Why so?
It causes that e. g. some of Aragon contracts cannot be deployed (they require 5m+ gas per tx)
Could it be changed in future devenets? Would it be different in the first withdrawals public testnet?

**mariusvanderwijden** 10:58
Yeah probably an oversight, we will make sure to increase the gas limit in future devnets

**mariusvanderwijden** 10:58
The gas limit should be slowly increasing though

**mariusvanderwijden** 10:58
So you might be able to deploy soon

**mariusvanderwijden** 10:59
cc <@412614104222531604> <@199561711278227457>

**barnabasbusa** 10:59
Checking

**mariusvanderwijden** 11:00
Hmm, my latest block has gas limit 20347473

**parithosh** 11:02
We can mod the genesis generator tool directly so we start at a higher limit next time, but id have also guessed its higher by now

**mariusvanderwijden** 11:06
Yep at 30M now, the nodes voted it up

**mariusvanderwijden** 11:06
I actually like that we're exercising this part of the code, so we should maybe start with a 25M gas limit in the genesis tool

**barnabasbusa** 11:09
should we do 25 or 30M for the next one ?

**jgm** 11:15
25M for genesis makes sense.

**barnabasbusa** 11:17
OK, will adjust to 25M for genesis then

**parithosh** 11:17
Yea, we'll mod the genesis tool. Thanks for catching that oversight!

**arwer13** 12:07
Thanks!

**parithosh** 12:11
let us know if you want some ether to test stuff in the current devnet, we can send it across.

**barnabasbusa** 12:16
https://github.com/ethpandaops/ethereum-genesis-generator/releases/tag/v1.0.11

**arwer13** 13:07
Okay, thank you. Still have enough.


### 2023-01-19

**barnabasbusa** 08:36
https://discord.com/channels/595666850260713488/892088344438255616/1065276361721270283 next devnet to launch in a week time, with the increased gas limit. Thanks for the feedback.

**protolambda** 12:42
<@557201004060213248> how do I pronounce "holesovice"? Can we shorten it? I liked how cute and unique the Goerli name is

**protolambda** 12:43
Hmm, looks like we may need to go ask via matrix instead of discord

**barnabasbusa** 12:45
Hole-so-vi-ce

**barnabasbusa** 12:45
https://forvo.com/word/hole%C5%A1ovice/

**barnabasbusa** 12:46
or maybe can be just called "Hole"

**donschoe** 12:50
Since Goerli is also just a cute abbreviation, I'm fine calling it just Holli 🙂

**donschoe** 12:51
I started opening a platform for genesis participation https://github.com/eth-clients/holesovice/issues/3

**protolambda** 13:25
I like “Holi”, it’s cute and sounds like how some people say Hola! And AI Image generation comes up with festival of colors from India.

**donschoe** 15:03
Btw I only have 7 million Goerli Ether left. An era is coming to an end soon(ish).

**samlafer** 23:28
Are any of the withdrawal devnets available for public? Or did you have to be whitelisted ?


### 2023-01-20

**potuz** 02:12
If you get devnet eth you can do whatever you want with it, so you can deposit and become a validator if you want.

**potuz** 02:12
There aren't public faucets other than begging pari, Barnabas or Marius that are rich for it

**potuz** 02:13
I take that back. There's s very public faucet looking for the right keywords in this Discord server 🙂

**samlafer** 02:15
Sorry my phrasing probably confused me. I meant the recent devnets created to test the capella withdrawal capabilities (changing withdrawal credentials, getting partial rewards to EL, etc)

**samlafer** 02:15
Like are those devnets themselves public? Or are they created only internally between EF members to test functionality

**potuz** 02:16
Yeah those, you can run a non validating node, the information is public. What's not available is official support from clients. If you want to run validators you will need to ask for devnet eth and cook up deposits

**potuz** 02:17
I'm assuming <@412614104222531604> embedded a deposit contract in the last devnet genesis though

**samlafer** 02:28
Ah I see! Thanks a bunch. We would love to be able to test certain withdrawal functionalities at Eigenlayer. <@412614104222531604> any chance Santa faucet could point our way?

**samlafer** 02:30
Actually just found this https://withdrawal-devnet-3.ethpandaops.io/
Seems there's also a faucet https://faucet.withdrawal-devnet-3.ethpandaops.io/ but not sure it's working..
[attachment: image.png]

**parithosh** 04:53
It should be up, but might need a restart of the faucet key didn't get rotated properly. One of us will take a look. But yea, there's an embedded deposit contract at genesis, so once you have eth you can do everything 😄

**barnabasbusa** 06:58
Did the faucet work?

**barnabasbusa** 07:15
if it didn't pls try again now

**sambacha** 09:55
How can interested projects get involved?

**donschoe** 15:17
The link is literally one row above the quoted message.

**jgm** 15:23
To be fair, that one talks about September genesis.

**samlafer** 16:01
thank you, just worked 🙏

**barnabasbusa** 16:07
if, for whatever reason, you need more than 50ETH let me know.

**barnabasbusa** 16:08
also pls keep in mind, its a devnet, and will be very short lived. Planning to launch the next one already next week wednesdayish

**donschoe** 17:30
Holi or Holli testnet?

**pietjepuk** 21:34
I'd prefer Holli (to make pronunciation clearer)


### 2023-01-24

**soulrater** 10:37
I have a question regarding EIP 4337. Can the aggregator be async? Can it be setup to wait and receive userops before? Is that best practice?


### 2023-01-26

**samlafer** 03:10
Does anyone know off the top of their head why the genesis beacon state for prater is much larger (28MB for the ssz file I think?) compared to the one for mainnet (5MBish iirc)?

**sambacha** 04:26
it is not, i think you mean below, thanks

**ajsutton** 04:38
Because the prater genesis state was generated with a ton of validators already in it - far more than MainNet started with.

**samlafer** 05:29
Ah I thought it might come from Randao or some other params I don’t yet understand. What’s the point of starting prayer with so many validators and not have it copy mainnet then? So that it’s merge can happen faster.. or.. to stress test bls aggregation early on.. or..?

**ajsutton** 05:40
Just to scale up to MainNet size from when it started.

**parithosh** 06:25
And to do so without having to spend goerli Ether 😄

**jgm** 08:45
And to reach a larger number of validators more quickly (if I remember correctly, prater started around a time where the activation queue was full and there were concerns that if we deposited organically we would never catch up with mainnet).


### 2023-01-31

**barnabasbusa** 10:25
Heads up guys, zhejiang public testnet launching tomorrow at 15:00 UTC: https://zhejiang.ethpandaops.io


### 2023-02-15

**gweigod_** 00:38
Curious if anyone knows the hardware requirements to support/run an empty-state 100 validator devnet? 

Assuming the 100 validators are on one machine, supported by a couple beacon chain + execution layer nodes. Appreciate any thoughts, thx!

**parithosh** 13:37
its quite lightweight to run small devnets. even 2 core 4gb machines should be able to handle it.
You can also run the devnets locally all on one machines, ive had 3 testnets each with 10 nodes and 64 validators running on my laptop at the same time. Ran it using kurtosis.

**gweigod_** 18:49
thanks for the clarity! that's good news, but ya something is wrong with my devnet setup then. 

Currently I run `out of memory` over a timespan of a few days of the devnet running - on a single EC2 instance with **32GB of RAM**. I've bumped my instance up to** 64GB of RAM** now, hasn't `OOM`'ed yet but looks like its on that trajectory

**gweigod_** 18:50
I'm running 100 validators, 1 beacon node, and 1 execution client on the one instance. Memory slowly and continuously runs out so I'm guessing as my devnet runs/produces blocks it's storing the chain in-memory?

Is this a known flag to enable/disable, or any suggestions on what's wrong? Thanks

**parithosh** 20:01
uhh hard to say without knowing more about the setup. but 32gb of ram is plenty for any el/cl. There's no flag to enable/disable that causes this - which client are you using?

**gweigod_** 22:14
ah fair, I'm currently using geth for EL and prysm for CL

**gweigod_** 22:15
please let me know if there's anything I can measure or flags to enable that may help debug the cause, or feel free to ask whatever about the current setup

**barnabasbusa** 22:17
I'm not sure what kind of private devnet you are trying to run, but have you check out our configs? https://github.com/ethpandaops/withdrawals-testnet/tree/master/withdrawal-devnet-7/inventory/group_vars Here we have all the params we are running the different devnets with, and you might be able to use some of them.

**gweigod_** 22:23
currently I'm doing a devnet that starts pre-merge running clique/poa, closed validator set (working of the model used for sepolia) that goes through the merge. 

It runs through the merge fine and switches to PoS but after running for a few days it crashes

I haven't seen these devnet configs yet - awesome thank you, I'll try using these params to run the clients and see if that helps

**barnabasbusa** 22:23
all clients now support merged state genesis. any reason you wanna go through the merge?

**gweigod_** 22:25
not at this point (was fun originally to experiment and learn), as long as I can have a closed validator set from merged state genesis then starting post-merge would be ideal

**barnabasbusa** 22:26
i'd recommend using our latest version of https://github.com/ethpandaops/ethereum-genesis-generator

**barnabasbusa** 22:26
should get you up and running in no time.

**barnabasbusa** 22:27
are you trying to also configure shanghai fork on your devnet? if so, that would be rather difficult to trigger with the merge and poa network.

**barnabasbusa** 22:28
we have done it a few times already just in the beginning of december but it was a major pain in the ass with the timing

**gweigod_** 22:28
ah this looks useful, I'll dig into this today 🙏 - hopefully it fixes whatever resource issues I'm running into with my setup

**gweigod_** 22:30
I'm not trying to config for the shanghai fork yet, but will eventually. Ideal setup is to get a stable PoS impl with a private validator set and clean EL genesis state (that I seed with some custom `alloc`)

I figure it'll be easier to add in the support for the shanghai fork testing after I get to that first step ^

**gweigod_** 22:31
hah nice, yea the timing is "fun" lol. But I'm going to switch my setup to your links here so I start post-Merge


### 2023-02-22

**notnotstorm** 05:48
hi. does anyone still have snapshots or nodes of ropsten or kovan? Im trying to assemble some public datasets of previous testnets. I tried tried syncing some nodes to these networks but it appears they are fully empty/deactivated at this point (rinkeby still has peers). any leads here would be much appreciated

**yperbasis** 11:45
You can try Erigon v2.31.0 or earlier. It might still have Ropsten snapshots on bittorrent.

**notnotstorm** 16:38
I did this yesterday for ropsten and it downloaded the torrents successfully. is there any way for erigon to replay the chain from just this torrent data without connecting to any peers/CL?

**sambacha** 18:13
Hello, SecureRpc Relay is testing its new Relay codebase on Goerli and Mainnet , you can access it at api.securerpc.com/v3 — will have a post detailing it along with codebase this week

**gweigod_** 20:52
should get you up and running in no time


### 2023-02-23

**yperbasis** 09:42
Yes, Erigon replays all blocks in the snapshot, starting from genesis.

**robocopsgonemad** 12:28
ugh, someone made a bridge to sell goerli eth for mainnet eth:  https://testnetbridge.com/

**sambacha** 12:54
What do you expect , i brought the issue up with test net faucets being captured by VCs

**sambacha** 12:55
Also there is some project doing an airdrop i think based on test net  usage (airdrop will be on mainnet )

**jgm** 13:15
We need to push for dapp development to move to sepolia.  Possibly state that goerli is deprecated, and give it a shutdown timeline.

**notnotstorm** 19:55
when I start erigon it downloads the torrent data successfully, but then refuses to start the sync without connecting to CL peers. and since it finds no peers it gets stuck

someone on the erigon issue tracker suggested I use nimbus as the external CL for this process https://github.com/ledgerwatch/erigon/issues/6933#issuecomment-1441121050

do you know if there are any erigon config settings that would allow me to sync just from the torrent data without using external CL? I have looked through the cli help and the docs but could not find anything


### 2023-02-24

**yperbasis** 11:51
Try running erigon with `--externalcl`. I'm not sure about historical behaviour of that particular version, but perhaps with the flag it executes all snapshot blocks even w/o an actual CL.


### 2023-02-25

**0x_osprey** 19:47
anyone want to drain the liquidity here and donate to protocol guild or equivalent?
[attachment: image.png]

**0x_osprey** 23:58
If you're a large goerli eth holder interested in a charitable initiative I'm doing with Endaoment.org - please DM me 🙂


### 2023-02-27

**0x_osprey** 17:28
https://twitter.com/endaomentdotorg/status/1629923192230821889?s=20 DM if anyone is interested


### 2023-02-28

**jordydutch** 18:39
Is there any possibility to get 32 Goerli ETH for testing? 😅

**timbeiko** 19:17
I think EthStaker has a faucet in their discord, <@832362294688088094>. You can also check out https://notes.ethereum.org/@MarioHavel/testnet-specs

**jordydutch** 19:17
Awesome, thanks!


### 2023-03-02

**paulhauner** 01:01
We're finally shutting down our Ropsten nodes. We're 10k of the 22k active validators, so things will be rocky there for a while. Thanks for your service, Ropsten 🫡

**paulhauner** 01:02
It was finalizing again, as of a few weeks ago. There's probably some inactivity leak data there if someone cares to study it.

**zhvyr** 23:17
hey guys
couldn't find the answer elsewhere so forgive me asking

is there any difference between shapella and holesky?

**zhvyr** 23:18
if goerli is being "upgraded" to shapella as stated in the linked tweet is that same as goerli being deprecated?

https://twitter.com/terencechain/status/1631397911652372481?t=j5jbv5-7qLwG2L77bEwcSQ&s=19

**zhvyr** 23:19
tyia

**abcoathup** 23:25
Shapella is the Shanghai (execution layer) + Capella (consensus layer) upgrade that includes withdrawals.  Sepolia testnet was upgraded this week, Goerli testnet is being upgraded on March 14 with mainnet being upgraded after that: https://blog.ethereum.org/2023/02/21/sepolia-shapella-announcement

Holešovice testnet is a replacement for Goerli testnet expected later this year, with permissionless staking.
https://github.com/eth-clients/holesky

Goerli testnet is deprecated as of January, with support for 12 months: https://github.com/eth-clients/goerli

**zhvyr** 23:36
tysm ser


### 2023-03-09

**shanefontaine** 21:00
hey all 👋 

Can anyone point me to any references or discussions around how the `chainId` for Zhejiang and/or Sepolia were chosen? More broadly, is there a standardized way of thinking about what `chainId`s will be for future testenets?

**parithosh** 21:35
There isn't always a discussion around chain ids. Sometimes we choose the postal code of the area the network is named after. But other times it's taken at random (after checking chainlist if the number is free)

**shanefontaine** 22:45
Thanks! Out of curiosity, would you ever imagine an the `chainId` of a future testnet would not be an easy-to-read number (i.e. will it always just be a handful of digits)? Or might IDs eventually (in the short-med term) become huge hashes that fill the full `uint256` size?

I have seen discussions around this when EIP-1344 was being defined, but I'm mostly just curious about ETH testnets as opposed to the standards definition.

<https://ethereum-magicians.org/t/eip-1344-add-chain-id-opcode/1131/91>


### 2023-03-10

**sambacha** 11:59
why?

**sambacha** 11:59
Fwiw metamask puts a limit on chainId value not exceeding max safe int

**shanefontaine** 14:12
Gotcha. That’s great to know. Thanks!

**jgm** 16:31
Because it is very hard to obtain goerli ETH, and we need to start building out the expectation that testnets aren't forever.

**jochembrouwer** 17:43
Note, I just crashed EthereumJS client on Zhejiang

**jochembrouwer** 17:50
Or well it will not want to import the canonical chain

**jochembrouwer** 17:50
The test case here was to send a normal tx but now with a data field with size > `MAX_INITCODE_SIZE`. We always checked this data field, so also for non-create txs


### 2023-03-19

**sambacha** 14:50
its not that difficult anymore


### 2023-04-11

**yorickdowne** 12:06
Also, Görli is already on LTS, Holešovice aka Holešky will replace it. Tentative Sept 15th for Holešky genesis and end of the year for Görli EOL as far as client teams and EF are concerned

**yorickdowne** 12:07
Sepolia is a great place for dApp testing. Holešky will be good for validator testing.


### 2023-04-12

**atris.** 11:15
does anyone have a sepolia node that i could peer with? having trouble finding any peers with erigon in snapsync mode


### 2023-04-21

**jimmygchen** 07:52
<@688748669268132001> I'm looking at late block re-orgs on goerli in the last week, it looks like most of the orphan blocks at slot 0 had Lodestar graffiti, (35 out of 40)  🤔 are you aware of any known issues that might have caused these to be orphaned?

**jimmygchen** 07:54
These are the slots (all are first slot of epochs): 
```
orphaned slot=5461568, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5461472, graffiti_text="Goerli Tiaki @q9f Lodestar"
orphaned slot=5460256, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5457728, graffiti_text="Goerli Wezen @q9f Lodestar"
orphaned slot=5457344, graffiti_text="Goerli Tiaki @q9f Lodestar"
orphaned slot=5456896, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5456544, graffiti_text="Goerli Wezen @q9f Lodestar"
orphaned slot=5455392, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5453568, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5450016, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5448864, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5447776, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5447008, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5446912, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5445824, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5445248, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5445120, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5441472, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5441312, graffiti_text="teku-geth"
orphaned slot=5440512, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5435168, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5434720, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5430112, graffiti_text="Lodestar-v1.7.2/2a727af"
orphaned slot=5427936, graffiti_text="Lodestar-v1.7.2/2a727af"
...<and more>
```

**dapplion** 11:49
Will forward to the team to investigate

**plasmapower** 17:28
Any idea why calling `eth_maxPriorityFeePerGas` on Goerli is returning 6 wei right now? This seems to be happening across multiple RPC providers and a local geth node, but transactions with a 6 wei tip aren't going through.

**lightclient** 18:55
do you have a pending tx hash you can point to?

**plasmapower** 19:12
This was from the Arbitrum batch poster which is now running at a minimum 0.05 gwei tip, so unfortunately it isn't pending any more.

**plasmapower** 19:13
A pending tx from the time was 0xfd15d13e32c838316faea6ceffbbde809cd5ba7e9cdcf255d9e2d4b130a6d3af

**plasmapower** 19:17
should txs be going through with a 6 wei tip? it's possible there was something else going on, but increasing the tip definitely seemed to fix it


### 2023-04-25

**parithosh** 09:21
EF Goerli nodes will be going offline for a migration. Expect a short-ish period of non-finality on Goerli.

**barnabasbusa** 09:21
Let goerli burnnnnn


### 2023-05-05

**protolambda** 09:47
Goerli is having a 1100-1200 gwei basefee for a while now. Anyone know what's up?

**jgm** 10:14
There are a bunch of contracts similar to https://goerli.etherscan.io/address/0xaa1603822b43e592e33b58d34b4423e1bcd8b4dc that seems to be receiving a lot of transactions.

**protolambda** 14:07
Seeing around 1000 gwei on goerli for 7 hours now. Who even has this much goerli ETH to burn on spam? Like `1000*(7*60*60/12)*15e6/1e9=31500` goerli ETH burned, in 7 hours of 1000 gwei base-fee.
[attachment: image.png]


### 2023-05-08

**barnabasbusa** 08:50
well, goerli just got even worse, with gas prices hitting almost 7500 gwei now.

**barnabasbusa** 08:51
[attachment: Screenshot_2023-05-08_at_10.51.15.png]

**jgm** 09:07
Top 10 transaction destinations with gas usage over past 24 hours:
```
                    f_to                    |    f_gas
--------------------------------------------+-------------
 \x1231deb6f5749ef6ce6943a275a1d3e7486f4eae | 23869738303
 \xe87d317eb8dcc9afe24d9f63d6c760e52bc18a40 | 23185973041
 \xd9e10c6b1bd26de4e2749ce8afe8dd64294bcbf5 |  5810901292
 \xaa1603822b43e592e33b58d34b4423e1bcd8b4dc |  5724651700
 \x9051dc48d27dab53dbab9e844f8e48c469603938 |  5630482048
 \x41e5e6045f91b61aacc99edca0967d518fb44cfb |  5011401022
 \xfad6367e97217cc51b4cd838cc086831f81d38c2 |  4848442900
 \x889cd829ce211c92b31fdfe1d75299482839ea2b |  4841572773
 \x4648a43b2c14da09fdf82b161150d3f634f40491 |  3983171424
 \xb93cba7013f4557cdfb590fd152d24ef4063485f |  3880638204
```

**ajsutton** 19:53
I believe it's because Linear's challenge has gone pretty crazy: https://community.linea.build/t/linea-voyage-begins-today/5351

**ajsutton** 19:53
They did a very poor job of making it clear that the challenge wouldn't be used to allocate any potential future token so bots are going nuts and driving the base fee through the roof.

**protolambda** 20:03
Every now and then even at 10,000 gwei. And basefee goes up exactly when the botting towards linea contract `0xe97fd3...` turns on (sometimes it seems to be temporarily down, definitely not organic behavior). (not tagging the hop bridge `0x1231de...` in my metrics, but part of the same linea bridge challenge).
[attachment: image.png]

**timbeiko** 20:14
<@841775421024239688> <@573787335796326400> <@684730957063913483> can you try and pass the message back within ConsenSys 😅 ?


### 2023-05-10

**sambacha** 08:27
Hi comrades

**sambacha** 08:27
We make our relay codebase public finally : https://github.com/manifoldfinance/mev-freelay

**sambacha** 08:28
I dont know where to post this so please don’t punish me for posting incorrect channel i beg of u 🫂

**sambacha** 08:29
if you find bugs DM me we pay you dont hack us we good boys yes

**robocopsgonemad** 15:46
I don't see a beaconchain initial state for 4844-devnet-5 anywhere. did anyone publish that or are we expecting everyone to fully sync on their own?

**robocopsgonemad** 18:06
I don t see a beaconchain initial state


### 2023-05-17

**jimmygchen** 06:38
Hi <@199561711278227457><@131476523050860545> <@84562395988508672> 
it's Jimmy from the Lighthouse team, could someone grant me access to the EF devops testing devnet please? (`jimmygchen` on github)
https://github.com/ethpandaops/testing-devnet/blob/294e716576e38a19b89d7671d8ad4961561c91ca/ansible/inventories/testing-devnet/group_vars/lighthouse.yaml#L2-L11


### 2023-06-26

**gandalf_the_dust_wizard** 07:07
Hi all, I'm Gandalf from the RockX team and I'm hoping to have a conversation with a couple of different people groups. First, in relation to Holesky testnet, I'm hoping to understand more around managing the costs to run 100k validators at genesis. We'd like to be involved, but are unclear about how other teams are expecting to manage such a high cost? Can anyone give me some insight? Maybe I missed something about cost mitigation or incentives in the first call?

The second topic is around Sepolia Testnet, faucets and validators. I was speaking with <@397809066115727383> on the topic and he suggested, my best bet is to reach out to client teams. I don't want to tag all the teams in this post, but if anyone could help me bring this to their awareness I would really appreciate it. We have a faucet set up already to provide ETH and need to develop a sustainable solution to keep providing ETH to developers (currently ~210,000 requests funded). <@543900561460822016> was super generous and provided us with a large amount recently. But we expect to run out later this year and would like to work with teams to come up with a beneficial arrangement for all!

**jgm** 07:09
Regarding the second item, do you have any idea of the amount of ETH you require, preferably in terms of amount per month?

**parithosh** 07:37
1) Napkin math: You could get away with 5-10k validators per 4 core/16gb/150gb ssd machine(only really fine on testnets and to keep costs lower). This should be roughly 100-150$/mo on some cheaper cloud providers. Alternatively you can buy 1 NUC at a standalone cost of ~500-1k if you have the bandwidth and location for it(definitely the cost effective option if you have the expertise for it). You'd need 15-20 of these for good measure to manage 100k keys. Its currently pure altruism, there's no incentive to run validators. For most teams, its a way to test at scale. Often client teams will deploy alpha versions on testnets to gather data before a more public beta. Similar goes for staking providers and dvts. Additionally, the testnet will undergo upgrades before mainnet, so its an easy way to know directly if your client/product/etc might face issues during the mainnet upgrade. If the cost/validator count is not something that makes sense for your setup, you can always run fewer validators and still help keep the testnet up and running.

2)  Would you be able to provide some details on what sybil mechanism you're using? Knowing your needs in terms of eth/month would definitely help a well 🙂

**parithosh** 07:37
On a similar note, please do join the Holesky planning call on the 29th of June: https://github.com/ethereum/pm/issues/814

**parithosh** 07:39
We've currently managed about ~half of our required commitments for validators, it'd be great if missing client teams/projects would comment here before the thursday call: https://github.com/eth-clients/holesky/issues


### 2023-06-27

**gandalf_the_dust_wizard** 06:13
Apologies, I got caught up in meetings yesterday. Thanks for your response both <@144468805697929216> and <@199561711278227457>! Of course this is just an estimate based on our past usage, but anywhere from **5k-10k per month** would be enough to make our faucet sustainable. 

And in answer to <@199561711278227457> question around sybil mechanism, these are the following condition that we've put in place to prevent faucet abuse:

- Google reCAPTCHA verification - prevent bot attack
 - Login requirement (get a rockX account) -get 0.05 ETH/day
 - Twitter account requirement (need to have a twitter account to share a post) - get 0.10 ETH/day
 - Discord account requirement - get 0.05 ETH, 1 time only
 - Make a successful API call requirement - get 0.20 ETH, 1 time only

**Total eth claimable per day is 0.5 per user**
*Note: Twitter account and Discord account are bound to the user's RockX account*

**gandalf_the_dust_wizard** 06:14
Thanks so much for expanding on that napkin math, It was really helpful for our team's internal discussions. I'll definitely be joining the Holesky Planning call on the 29th.

**jgm** 06:52
Please can you DM me a sepolia address and I'll send you some funds.


### 2023-06-28

**jgm** 09:24
Regarding https://github.com/eth-clients/holesky/issues/11 and client teams running validators on holesky: waiting to hear back from <@&595683609080365088> <@&688090867927482525> <@&688101493978562687> as to if they want to run validators on this network or not.  Next call is tomorrow so a response either way would be very useful; thanks.

**mariusvanderwijden** 09:33
I don't think geth wants to run any validators

**parithosh** 09:36
context: geth team usually gets access to the EF devops validators/nodes and uses that on all testnets for whatever they need

**nishant0** 09:40
added a comment on our end

**yperbasis** 09:50
Is it possible to commit to a smaller amount initially (say 5k) and then increase that to 100k a few months later? The reason is that at the moment Erigon lacks devops capacity. We've hired a devops who's starting in September, but it'll take him some time to get up to speed.

**parithosh** 10:57
Yeah of course, feel free to drop that in as a comment to let us plan around it

**yperbasis** 10:58
super


### 2023-06-29

**philngo** 11:22
Posting here also. Holesky Coordination Call #1 in about ~1hr

Agenda: https://github.com/ethereum/pm/issues/814
Zoom: https://chainsafe-io.zoom.us/j/81069694201?pwd=UkdIL2wxL3VSZ1YzOWxZUGVBTERWUT09

**gandalf_the_dust_wizard** 12:06
A very big Thank you to <@144468805697929216> who has single-handedly solved our entire faucet supply issues. 🙏 <:foundation:898330948750426172>  This was a lot more than I was expecting or hoping to achieve so soon.


### 2023-07-01

**snowbandit7** 01:20
<@686695036733227017> hi! i'm trying to use ephemery testnet for some client testing, but the faucet seems to be configured for an older chain ID - https://faucet.bordel.wtf/

**tmiychao** 08:44
Thanks for trying it out. The faucet works correctly now, please check check it out and you can also let us know directly in the Ephemery chat https://matrix.to/#/#staker-testnet:matrix.org


### 2023-07-03

**gandalf_the_dust_wizard** 06:13
Hey guys, another quick question. Apologies if this is obvious, but in the last Holesky call there was talk about allocations and requests. As we are planning on running a faucet on Holesky, should we be requesting an allocation of tokens? 

*FYI we have committed to running a portion of validators from genesis*

**jochembrouwer** 12:19
Another quick question: is the validator set permissioned or do we "just" have a beacon chain deposit contract such that we can join later?

**jochembrouwer** 12:19
Nvm in the spec


### 2023-07-06

**gandalf_the_dust_wizard** 07:09
<@199561711278227457> is this something you could help me understand?

**barnabasbusa** 07:10
feel free to request tokens.


### 2023-07-07

**gandalf_the_dust_wizard** 11:16
Ok Thanks, where and how?

**barnabasbusa** 11:17
https://github.com/eth-clients/holesky/issues/1

**gandalf_the_dust_wizard** 11:18
Thanks!


### 2023-07-14

**mohasdev** 22:59
Hello, i have a question about testnet . Is it allowed to run fuzz test in order to find vulnerabilities on public testnet network or does i have to make a private network ?


### 2023-07-17

**barnabasbusa** 12:14
feel free to fuzz! The more fuzzing the better!

**mohasdev** 12:17
hi Barnabas, thank you for your answer 🙂


### 2023-07-27

**ryanleeschneider** 19:08
I would ask that if you do end up doing anything that destabilizes a testnet or you think might destabilize one please announce it here as a courtesy.

**mohasdev** 19:23
Yes if that the case i'll report here before doing it .


### 2023-07-28

**0x_osprey** 21:03
is this you? 👀 https://twitter.com/0xMert_/status/1685022023137861632

**mohasdev** 22:29
Hi, no not me. I didn't started fuzzing in testnet , if i do something wrong i gonna say it .


### 2023-08-14

**gandalf_the_dust_wizard** 07:37
Quick question to make sure I'm not missing anything, I noticed that RockX is listed as a Genesis validator for Holesky (https://github.com/eth-clients/holesky/issues/24), do we need to create a PR to list the keys like this: (https://github.com/eth-clients/holesky/pull/20) If so, by when?

**barnabasbusa** 08:15
https://github.com/eth-clients/holesky/issues/24#issuecomment-1676887541

**mohasdev** 10:29
Hi everyone, is there any fuzzers for the devp2p ? I dont found anything on github .


### 2023-08-18

**gandalf_the_dust_wizard** 13:11
We've submitted our PR with the keys. https://github.com/eth-clients/holesky/pull/44 Do I need to ping anyone, or it's all good and will be seen by the relevant people?


### 2023-08-21

**wallawallawallawalla** 15:09
WHile not a testnet, but a devnet, does anyone here use Ganache?

**leeederek** 20:17
I've only used Hardhat before. What are you trying to accomplish with Ganache specifically?

**wallawallawallawalla** 20:29
I am Ganache. Lol.

**wallawallawallawalla** 20:30
(by that, I mean I wrote about 95% of it)

I'm just trying to get a feel if people use it directly.


### 2023-08-22

**pi118** 00:53
friend.tech

**barnabasbusa** 18:26
Attention client teams. Holesky genesis PR (https://github.com/eth-clients/holesky/pull/57) has been merged. Please prepare a client release with baked in chain info/bootnode info at your earliest convenience.


### 2023-08-23

**jochembrouwer** 17:55
One question, is the network ID the same as the chain ID?

**jochembrouwer** 18:03
Can someone also verify these forkHashes:

```
paris 0x01d65a8c
shanghai 0x445efa46
cancun 0x104c16da
```

**mariusvanderwijden** 18:12
No, the chainid and network id can be different

**mariusvanderwijden** 18:13
(at least historically)

**jochembrouwer** 18:39
Nvm, was meant for Holesky, but I somehow read over it at the repo


### 2023-08-26

**natx223** 06:12
Please does anyone have any Goerli testnet eth, I've tried faucets but i need a min mainnet eth amount, I don't have any ATM. This is my address: 0x636C1dA3D16fEdE002E4769120423F10a3936e9b


### 2023-08-29

**timbeiko** 00:18
<@933144315557978163> sent you a bit

**yperbasis** 12:16
<@412614104222531604> Why is Holesky Dencun timestamp set to May 2033?

**barnabasbusa** 12:16
we just just an arbitrary number

**barnabasbusa** 12:17
it should be overwritten once we have dencun announced for holesky of course

**yperbasis** 12:24
It's better to set it to nil initially (at least that's true for Erigon). Otherwise we'll have to use `--override.cancun` later.

**barnabasbusa** 13:46
https://github.com/eth-clients/holesky/pull/68

**barnabasbusa** 13:53
I have reached out to all EL teams, as potentially they need to make a new release. 
Also bootnodes will need to be restarted. Once I have approval of all the EL teams, I'll merge it. Thanks for reaching out. I thought all ELs would have no problem overriding this variable with an update.


### 2023-09-07

**barnabasbusa** 10:21
Can I get a status update and an ETA from client teams that haven't made a release with the holesky flag support?

CL:
lodestar: ✅  - v1.11.0+
lighthouse: ✅  - v4.4.1+
teku: ✅  - 23.9.0+ 
nimbus: ✅  - 23.9.0+
prysm: ✅ - v4.1.0-alpha.0+

EL: 
besu: ✅ - 23.7.2+
nethermind: ✅  - v1.20.2+
erigon: ✅  - v2.49.1+
geth: ✅  - v1.13.0+
reth: ❓- coming soon ™️
ethereumjs: ❓

**barnabasbusa** 10:38
<@399309815517544451> <@583892532644151312> <@508125616940515329>  ^

**prestonvanloon** 11:47
We have support in our develop branch and we are planning a pre-release cut this week

**yperbasis** 12:21
We'll have a release today or tomorrow

**yperbasis** 15:08
https://github.com/ledgerwatch/erigon/releases/tag/v2.49.0


### 2023-09-08

**.funnyking** 08:20
<@583892532644151312> <@583892532644151312>

**monkins** 10:21
yes in unit tests:
https://github.com/monkins1010/Verus-Ethereum-contracts/blob/main/test/deployed.js
The only issue I have (which probably easily remedied) is trying to launch it with truffle test. i made a `launchGanche.js` that spawns the `ganache-cli` with parameters from a script in the package.json then runs `truffle test` but I was having issues with it shutting down correctly after the tests are done so now I just use a terminal window and start `ganache` in there, is there an easier way?

**monkins** 10:26
ahh
[attachment: image.png]

**monkins** 11:26
I suppose this ok  for my development machine, but testers on cli will prob want to 
```bash
#!/bin/bash
source .env
ganache-cli -l 1500000000 ---account "$PRIVATE_KEY, 100000000000000000000" -p 8545 > "ganache.log" 2>&1 &
ganache_pid=$!
sleep 3
truffle test
kill $ganache_pid```


### 2023-09-12

**yperbasis** 11:18
<@412614104222531604> Better use Erigon's latest patch release v2.49.1 for Holesky

**barnabasbusa** 11:22
ok fixed


### 2023-09-13

**seamonkey82** 22:42
LET'S GO!
https://seamonkey.tech/holesky/holesky.yml


### 2023-09-14

**seamonkey82** 16:22
Holesky client pairs pre-genesis:
https://seamonkey.tech/holesky/2023-09-14%2012-11-15%20-%20Holesky%20Client%20Pairs%20Pre-Genesis.mkv
If you happen to see any behavior that doesn't look quite right, please let me know!


### 2023-09-15

**seamonkey82** 11:53
Holesky client pairs stream:
https://www.twitch.tv/seamonkey1982
I'm at work, so chat won't be actively monitored.

**seamonkey82** 14:32
https://tenor.com/view/protonm-proton-rocket-proton-rocket-crash-rocket-explode-explosion-gif-25370627


### 2023-09-19

**controlcthenv** 01:45
Wen holesky, can devs do something. Everyday I check and still no finalization

**abcoathup** 02:00
September 28 is possible date for relaunch: https://github.com/eth-clients/holesky/pull/73

**yokem55** 15:54
There are a few of us still plugging along trying to keep Holesky Classic going. We get maybe 1 or 2 blocks in per epoch. It's not great. Even if you are totally online, you mabye get 10-15% of your attestations in, so we are still bleeding out, just not as fast as the folks who are completely down.  But, we *should* get to finality sometime early next week when most of the folks who are down get ejected. And then we'll probably shut down to move on to the real deal.

**willwhite123** 16:11
Hi there, Will here from Republic Crypto. We've been running a reasonable volume of goerli validators (~110) for a while after purchasing tokens via LayerZero. I'd like to have myself and my team run validators in Holesky indefinitely at scale to support and also enhance our infrastructure and operational capacity. Please let me know anything I do to help with rollout and if nothing needed for now, how I can get access to tokens in Holesky to run thousands of validators indefinitely.


### 2023-09-20

**wjmelements** 19:55
Is it too late to join in the Holesky relaunch as a validator?


### 2023-09-21

**barnabasbusa** 07:06
we did not change the validator list compared to the original list.


### 2023-09-27

**parithosh** 10:15
Texting here for visibility, Holesky re-genesis is tomorrow. Configs can be found here: https://github.com/eth-clients/holesky

Most client releases are out, please get your nodes up asap if you plan on joining the network at genesis.

**yperbasis** 17:11
https://github.com/ledgerwatch/erigon/releases/tag/v2.49.3 for erigon


### 2023-09-28

**seamonkey82** 03:09
Holesky Regenesis Pregenesis
https://seamonkey.tech/holesky/2023-09-27%2022-28-59%20-%20Holesky%20Regenesis%20Pregenesis.mkv

**seamonkey82** 11:21
Client Pairs Stream
https://www.twitch.tv/seamonkey1982

**mohasdev** 11:23
Hey <@199561711278227457> Kurtosis updated their package name from eth2-package to ethereum-package . So you maybe want to update your notes : https://notes.ethereum.org/@parithosh/kurtosis-example  with the changingq cause the command don't work now 🙂

**parithosh** 11:24
thanks! 
github should have a default redirect tho, so afaik it should still work. will update the docs nonetheless 🙂

**mohasdev** 11:25
yes but this still don't work let me show you the error

**mohasdev** 11:25
<@199561711278227457> : ``` There was an error interpreting Starlark code 
Error occurred while validating /kurtosis-data/startosis-packages/kurtosis-tech/eth2-package/kurtosis.yml
    Caused by: The package name in kurtosis.yml must match the location it is in. Package name is 'github.com/kurtosis-tech/ethereum-package' and kurtosis.yml is found here: 'github.com/kurtosis-tech/eth2-package'
```

**parithosh** 11:26
fixed docs 🙂
ahhh, good to know! fyi <@459963806450450432>

**leeederek** 11:39
Thank you! Yes - when running a package remotely, its name must match with what’s on GitHub

**parithosh** 14:15
Yup! working on it. its behind dshackle and we're running into issues with that, presumibly with nginx basic auth for the downstream nodes

**seamonkey82** 16:50
Even using a local RPC in Metamask/Frame, launchpad doesn't seem to want to connect.


### 2023-09-29

**parithosh** 07:54
hmm, any idea <@415109946682769408> ?

**domintek** 13:18
This rpc.holesky.ethpandaops.io page can’t be found No webpage was found for the web address: https://rpc.holesky.ethpandaops.io/
HTTP ERROR 404           Is this related to the RPC Metamask issue? Unable to use metamask for Holesky test eth.

**barnabasbusa** 13:18
metamask issue is related to a dshackle issue (we used a loadbalancer for the rpc endpoint)

**barnabasbusa** 13:19
our alternative public rpc endpoint for now is `https://rpc.teku-geth-001.srv.holesky.ethpandaops.io`

**barnabasbusa** 13:19
metamask should be working now, as we changed the default rpc endpoint also

**domintek** 13:22
Thanks very much. I just pulled the above information not more than 10 minutes ago , thanks for updating and providing the info, will check it out now.

**domintek** 13:23
Got it!!

**velkoskiss** 14:13
Hey everyone, what is the process of obtaining larger quantities of Sepolia test ETH?

**parithosh** 14:43
Feel free to DM with your usecase for it? If you want smaller amounts, you can always use the PoW faucet

**velkoskiss** 14:44
Thank you for the fast response! Will do 🙂

**pi118** 19:02
Give me the Holesky faucet, please.

**seamonkey82** 21:08
Someone should probably remove the single pinned message in this channel from 2020-07-28. 😄

**willwhite123** 22:15
Is there an established post genesis process for getting enough ETH in holesky to run say 1,000 validators? We'd like to do this for verification of operational scaling and to help validate in the network for the new few years


### 2023-10-02

**gandalf_the_dust_wizard** 04:43
Congrats on a successful launch everyone! (I know I'm a few days late) ha

**ns_victor_10** 12:26
Hi Everyone! I have a similar request as willwhite. Is there a formal process for how one can request a larger amount of HolETH? We are an organization looking to contribute around 1000 validator nodes on holesky 😊


### 2023-10-03

**parithosh** 08:15
Feel free to DM. There's isn't a formal process yet, but we'll work on writing one up.


### 2023-10-04

**parithosh** 12:43
Martin setup the crawler for Holesky, so DNS based discovery should be supported for Holesky: https://github.com/eth-clients/holesky/pull/86
e,g: `dig all.holesky.ethdisco.net ANY`


### 2023-10-07

**parithosh** 16:26
what do you mean?


### 2023-10-10

**e1emre** 12:30
Same here added for DM


### 2023-10-18

**e1emre** 20:01
Sorry I didn't realize that message is 6 month old. Is there a formal process right now? We are planning to run about 1000-5000 validators on testnet to gather data on different clients. Our plan is running these nodes for at least a year while it could go as long as testnet goes down. How should we proceed?

**e1emre** 21:30
For our general purposes holesky make more sense. We should gather more data about sepolia though.

**jgm** 21:43
Sepolia runs less than a couple of thousand validators total, and is permissioned.  You'd have to use holesky.

**e1emre** 23:14
That was my knowledge as well but after seing a offer I assumed it's possible


### 2023-10-19

**parithosh** 08:42
Waiting on feedback for the process. But DM me and i can set you up with the holesky validators.


### 2023-10-20

**e1emre** 16:24
I can't DM you unless you accept my friend request


### 2023-10-23

**ykiitf** 09:25
buying and selling test coins is prohibited here


### 2023-10-26

**00b0b.** 19:48
Is there any date set for shutting Goerli down?

**jgm** 20:00
It's in LTS now, and likely to be unsupported come 1 Jan. But there is always someone who wants to keep chains running.

**philngo** 20:09
There's nothing coordinated amongst client teams yet who are running lots of validators to keep the chain finalizing

**00b0b.** 20:30
So it is expected to continue to be live for awhile (even if it's in a degraded state)?

**jgm** 22:39
Sure, but once they exit then whomever is left may want to keep it up.

**jgm** 22:40
"Expected" is too strong a word.  It's a possibility, in the short term, although eventually clients will drop support for it.  And there aren't many good reasons to keep it going rather than migrate to holesky (for validators) or sepolia (for dapps) outside of the fact that there is so much already deployed on it.


### 2023-11-03

**caiosa2339** 19:52
Hi, guys! I'd like to know whether I can get an archive of the rinkeby testnet. I have a contract I deployed in there, of which I know the address and I'd like only to know when (timestamp) it was deployed. Well, i'd like to also know any tx history of the contract, if possible as well. Any ideas if that's feasible?


### 2023-11-18

**postcapone** 21:21
Any resources for goerli bootnodes?  Consensus client is syncing fine, execution client has failed to find any peers

**postcapone** 21:23
ah, nvm


### 2023-11-23

**builder_benny** 16:14
are there any dashboards/resources that show client teams' share of validators on Goerli? (based on today's call seems that these make up a significant portion of validators) - I am not looking for % of valds running a specific client, but rather how many validators (%) are being run by client teams

**parithosh** 16:55
I think all client teams together would be ~80% of goerli, info could be a bit dated and haven't checked in a while


### 2023-11-28

**orenyomtov** 08:35
Hey, how can I get large amounts of Holešky ETH for staking testing?

**parithosh** 09:43
feel free to DM with info 🙂
we're still working out a formal way to request for large amounts, but it isnt ready yet


### 2023-12-09

**mahakaal17** 17:10
Can anyone give me some goerli eths

**mahakaal17** 17:10
Kinda urgent


### 2023-12-11

**abcoathup** 05:56
Goerli testnet is deprecated: https://blog.ethereum.org/2023/11/30/goerli-lts-update
Use Sepolia for application layer testing and use Holešky for staking & infrastructure testing

If you drop your address & how much you need you may get a better response.  I gave away all my Goerli testnet ETH.


### 2023-12-13

**fluxycore** 10:08
how to receive it? I need it too

**empir.ether** 14:54
Hello


### 2023-12-17

**protolambda** 18:59
Goerli testnet is being hit with inscriptions spam, causing some instability (temporary loss of finality) and missed block proposals.


### 2023-12-18

**ryanleeschneider** 20:19
Possibly related to ^ this inscription spam but are the goerli bootnodes online?  I just restarted a couple nodes and they seem to be really struggling to find peers (nodes that've been running for awhile seem to have plenty)

**parithosh** 20:27
hmm they should be, we just synced like 300 goerli nodes over the last ~3days. The 300 nodes are synced and now offline to prep for the shadowfork though, so perhaps that churn in peers is leading to some downtime?

**ryanleeschneider** 23:32
Seems like my CLs had an issue and that was my main issue, though I can confirm that these nodes are still taking quite awhile to find EL peers (they each only have a handful of peers so far)


### 2023-12-25

**rohit.zoro** 11:38
Does anyone know if one can run validators on sepolia?

**empir.ether** 12:25
Yes sir

**rohit.zoro** 12:27
How can I get myself whitelisted to run validators on sepolia? And does sepolia have a deposit contract for validator activation??

**jgm** 16:38
In general, you cannot.  Sepolia runs with a minimal set of validators and is designed to run a stable environment where users can tests out dapps and other execution layer items.  If you want to run a validator you should do so on holesky.

**rohit.zoro** 16:45
Thanks for clarifying! One of the clients had their testnet on sepolia and they wanted to test enabling staking.


### 2023-12-27

**1070072** 17:02
Hey everyone! I'm looking for a way to set up a Sepolia Testnet node to use as a personal RPC endpoint, this is just for the sake of learning and using it to interact with the testnet. Can someone point me in the right direction? I'm kind of lost. Thank you!

**potuz** 18:30
<@&595685821026271242> you missed one here


### 2024-01-09

**daniellehrner** 08:48
You can buy goETH if you are willing to spend a bit: https://testnetbridge.com/


### 2024-01-16

**sambacha** 06:58
Hello, whom can help us with holesky ETH for the purposes of provisioning validator cluster we will be standing  up as well our mev boost relay (securerpc.com) we are wanting to migrate our goerli cluster

**sambacha** 06:59
I’m requested some Genesis allocation back at network launch but was not received or fulfilled


### 2024-01-18

**gabriellassh** 13:58
Hi! Also here trying to get a substantial amount of Holesky ETH, can exchange it for goETH if someone would want it, what's our best option?

**tmiychao** 20:28
Ephemery testnet just activated Dencun upgrade! 🎉 Now it's the easiest and cheapest way to test validators and blob transactions. Faucets are bottomless, DM if you need more than 32ETH. 
Connect to network: https://ephemery.dev
Stake: https://launchpad.ephemery.dev/en/


### 2024-01-23

**philngo** 17:57
Hi all, I would like the gauge the idea of deprecating Goerli with a spectactular 🧨  for testing. With a majority of client teams and large node operators still controlling that network, what do you guys think about coordinating some sort of supermajority EL fork to collect data and provide the community with a demonstrative worst-case scenario outcome? This could also give all of our clients an idea of how we're handling a majority/minority fork scenario and if the protocol is functioning as intended. Thoughts?

**ryanleeschneider** 18:52
What would the technical process be for triggering the fork, can it be done with existing clients or would code changes be needed?

**robocopsgonemad** 18:54
you'd need code changes to introduce the bug, but triggering the fork is usually configurable

**ryanleeschneider** 19:17
could be interesting, I'd assume us normies not running goerli validators w/ the change would just stay on the minority chain?

**ajsutton** 20:37
You'd only demonstrate the worst case impact if it winds up being the valid chain that's clearly accepted. If the majority of services just follow the invalid chain you just set the expectation that majority wins regardless.  And if the chain just dies I don't think anyone learns anything because the chain was going to die anyway.

**potuz** 22:24
I agree with this, it's not clear you'll get your intended result <@578356786889752586>. For all I know everyone may turn into running geth


### 2024-01-24

**jens4601** 09:25
I think that's something that can be avoided by having a fork that intentionally breaks consensus, then either undoes that change or shuts down (automatically) after 1 day, which could be with a 50/50 chance. As far as I can tell the end result of that should be a loss of finality until we get above the 2/3 threshold again due to slashing and/or the automatic undoing of the change. That way the majority chain is pre-destined to loose after some time.

Though I don't know how many insights you'd be able to get out of that.

**philngo** 17:20
Yeah, there's no clear outcomes that we can guarantee with this. I don't even know the real makeup/distributions of Goerli currently, but one of the more useful things coming out of it will be to give all teams an environment, even if temporary, to collect data of performance on a very turbulent environment. If that's something useful at all for teams.

**g11tech** 17:22
we have seen this happening in early devnets for 4844 and surely would be exciting way to sunset goerli

**g11tech** 17:23
infact make a special forking geth release 😆  and let invalid block get finalized on goerli and then release fixed geth and see the chaos unfold (joker from dark knight comes to mind)


### 2024-01-28

**sambacha** 06:29
I would think testing new increase in gas limit or base fee elasticity multiplier value etc would be more useful for observation purposes. That or inducing ntp timing attacks


### 2024-01-31

**amichaines** 21:23
.


### 2024-02-01

**barnabasbusa** 16:31
I have noticed that we been seeing some bulk exists on goerli. We would like to ask everyone to just hold off of exits for another few days, before we can check the Churn limit change (which should take place at ~590k validators


### 2024-02-03

**potuz** 12:07
<@557201004060213248> didn't want to pollute the Sepolia validators channel
> The problem here is just having 5 days between client release and network upgrade. Of course I know how to compile geth myself but that means I would have to patch my system binaries or mess with my PATH, both things I don't want to do on a production machine which always follows the same pattern and just is unnecessary time spent on a testnet upgrade. I rather be offline one day than going that extra mile. If this is a problem for a testnet, I would suggest we go back to the old schedule we used to have back in the days: client releasrs 2-4 weeks before for testnets, 6-8 weeks for mainnet.

With this I definitely agree, and I would hope that node operators do voice these concerns on ACD, as far as I remember I was of the few complaining about the aggressive timelines and the eagerness to rush the fork on ACD, if it was up to <@412614104222531604> we would have forked Goerli in 2023  😂.


### 2024-02-04

**parithosh** 17:12
I think we're gonna have a retrospective on ACD on if this strategy is something we want for the future. That would probably be the best place to raise the concerns. The time gained is indeed nice, but there are clear downsides. 

I think the "letting releases soak" directly affected at least one bug, probably more that client teams might have patched silently. 

Holesky should also give us a good amount of feedback.

 In general I think one operator being off in sepolia didn't change anything about our fork testing, most testnet forks we've ever done have been plagued by far worse rates of operator downtime, by that regard sepolia was the best we ever did outside of mainnet.


### 2024-02-05

**timbeiko** 14:58
<@199561711278227457> <@755590043632140352> I do sympathize with <@557201004060213248>'s PoV here, especially in cases where we have an open validator set. That said, maybe one thing we could do for Sepolia (and other closed validator testnets) going forward is to make it clear what response time we expect from operators for this.

**timbeiko** 14:58
Obviously, validators aren't the only users of Sepolia, but if it's clear when people sign up as (or remain) Sepolia validators, they are expected to upgrade their nodes in 1 week in regular times and X days in an emergency, then we can have aligned expectations.

**parithosh** 15:18
Yeah agreed that we can't do anything for a fully public testnet, but i guess its worth re-iterating the commitment for closed validator set networks. 

We did so shortly after genesis: https://github.com/eth-clients/sepolia/issues/12

Linked validator expectation doc: https://notes.ethereum.org/@parithosh/HkVjQfkc5 (The numbers are suuuuper vague and outdated. I'm quite sure we can make them more concrete based on what validators agree and reference that for the future). Also probably best to move that somewhere more easily accessible.


### 2024-02-08

**nullmames** 23:47
I gang. Our organisation is learning about running ethereum validators, first at small scale while we developed our tooling and automation and the large scale deployments. Can we please get in contact with some members that may be able to supply us with hoETH for our testing. All tokens will be returned to the appropriate sources following testing after a couple of months. We would love to connect with any other devops folks and become part of the community here. Please feel free to hit us up for a chat.


### 2024-02-09

**shitfuck27** 18:37
check ethstaker (Discord and reddit): https://discord.gg/ethstaker

**nullmames** 19:33
thanks mate


### 2024-03-04

**sambacha** 00:45
Put me in coach i got you

**sambacha** 00:49
Does anyone have a list of protocols that have deployed onto Holesky by chance?


### 2024-03-05

**ppf.** 10:28
rip goerli 🪦

**barnabasbusa** 10:28
Great place to tests non finality scenarios

**potuz** 12:48
many missed slots, we synced to head being down about 3K slots, but I think on mainnet it would have been much harder


### 2024-03-06

**yaxir137** 14:41
I have 2 private testnets running on a network - one is Ethereum using PoW consensus and the other is using PoS consensus

i want to create a bridge between them - say i want to move ether, from the chain running PoW to the chain running PoS.

**yaxir137** 14:42
how can i achieve this? do i have to learn to write a bridge - that will allow interoperability between these two chains ?


### 2024-03-11

**ryanleeschneider** 00:35
Anyone else seeing lots of instability in their goerli nodes?  Anyone else actually still running any? 🙂

**pk910** 02:25
I've shut down my lighthouse goerli nodes yesterday because they're having problems with the long unfinality and were unable to produce blocks anymore (operation timed out).
network looks really bad at the moment (<10% participation), I guess there are more clients having problems with the long unfinality?

**pk910** 02:26
(I'm running 200 validators only, so shouldn't matter much)

**nishant0** 04:39
Participation is more like 40% rather than 10%, beaconcha.in seems to have gone offline for a while and might have been stuck in a fork. But yeah unfinality does stress clients and a lot more stuck nodes now


### 2024-03-19

**1soxgrpui** 14:42
I don’t know if the channel for mentioning this is correct, but I have seen developers digging into Sepolia causing laptop CPUs to burn out due to high temperatures. I sympathize with this and think developers should help each other. Two years ago, I opened the Sepolia faucet and generated 100,000 transactions. Now I want to resume the business and update the scheme, I have to check the IP and defense mechanism at the beginning of the session because I found someone abusing it without any restrictions, causing my balance to be low and stopping someone from trying to abuse it again, I hope someone Willing to help me <@552133098075193354> thanks again for your generosity


### 2024-04-08

**killari.** 08:18
hey, does Holesky have WETH contract that is being used? if so, whats the address?


### 2024-04-17

**qczcro1565** 10:29
I don't know if I am in the right place, I would like to ask if it is possible to bridge from Holesky ETH to Sepolia ETH?

**barnabasbusa** 12:58
you can't.


### 2024-04-26

**yaxir137** 14:35
can i get help on how to cancel a transaction on a private testnet?

**yaxir137** 14:35
its stuck in metamask

**yaxir137** 14:37
[attachment: image.png]


### 2024-04-27

**ykiitf** 17:02
can anyone give me 2k sepolia?


### 2024-04-29

**pk910** 13:14
what do you need it for?


### 2024-05-01

**egormajj** 19:48
My name is Egor, I am RubyScore head of business development.

It's a pleasure to meet you.

I am contacting you to discuss the possibility of requesting ETH Sepolia as developers, as we are looking to create our own faucet on the site and rank the entire ETH network and integrate it into the RubyScore dashboard.

RubyScore is an on-chain ranking protocol that evaluates wallet positions and performance based on various parameters.

Key features of the platform include a unique on-chain reputation system utilizing SBT, advanced analytics to evaluate 10+ parameters, and a distinctive ranking system with NFT rewards.

Here are some of our immediate plans:
- Create Faucet and Ethereum integration
- Create a wallet identification API and introduce API offerings to large blockchain projects and dApps ecosystems.
- Create a deferred transaction service
- SocialFi - a single decentralized rating layer on the blockchain in one place
I wasn't trying to advertise our project, I was just stating the goal. We just want to create our own Faucet for both developers and testers. Could you help with the Faucet Sepolia release?


### 2024-05-02

**parithosh** 07:42
DM-ing you to validate some things and will help out 🙂

**egormajj** 13:01
Done ✅


### 2024-05-19

**gekklord** 17:30
Hello everyone

**gekklord** 17:31
In urgent need of help ASAP plz

**gekklord** 17:31
I have a demonstration for an online voting system (https://www.brightgov.tech/) for a potential client in just 2 days...

**gekklord** 17:32
We need something like 5 ETH (Sepolia)

**gekklord** 17:32
This is the wallet address: 0x40310f844bFA971bdFD3Fa9D2D73E1B7e1F5B879

**gekklord** 17:32
Any help is appreciated........


### 2024-05-22

**arnetheduck** 07:32
https://github.com/eth-clients/eth2-networks/issues/84#issuecomment-2124047744 - I used the opportunity to "normalise" the layout of the repository a bit - cc <@199561711278227457> <@412614104222531604>  - in particular, we had duplicate bootstrap and deploy block height files - I presume there's a tool that generates these config directories for testnets, it would be great if it was updated to use this same layout

**barnabasbusa** 08:17
Wouldn't this break other clients that expect a certain file name for enrs?

**arnetheduck** 08:23
they can update their expectations - ie it's a pointless difference to maintain

**arnetheduck** 08:25
notably, the old https://github.com/eth-clients/eth2-networks/tree/master/shared/mainnet has this structure without these extra files

**arnetheduck** 08:26
the change I would _maybe_ make if I was doing this from 0 today would be to update the name to `discv5_enrs.txt` or something like that (since we use discv5 in eth2 and discv4 in eth1)

**arnetheduck** 08:26
but that feels like a bit of unnecessary churn

**barnabasbusa** 08:27
I'll make these changes, and play around to see if anyone breaks

**barnabasbusa** 08:39
LH is failing with: ```Unable to open testnet dir at "/network-configs": Unable to open deploy_block.txt: Os { code: 2, kind: NotFound, message: "No such file or directory" }```

**barnabasbusa** 08:39
I think its going to be a huge organisational effort to use common file names

**arnetheduck** 08:53
I don't 🙂 it's a PR away and and absolutely trivial change - for example, the mainnet config never had this file - in fact, I'd describe these files in the spec just to make it explicit and clear what's expected

**arnetheduck** 08:53
last I talked to people, there was broad support to get rid of this pointless duplication, it's a matter of getting it done

**barnabasbusa** 08:56
For sepolia: `parsedBeaconState.json -> genesis.json`
genesis.json is already a file

**barnabasbusa** 08:56
genesis.json is a file used by geth/erigon for EL data

**arnetheduck** 08:56
doh.

**barnabasbusa** 08:57
parsedBeaconState is not used by any client natively. Its used to debug the genesis state in a readable format (coming from ssz file)

**arnetheduck** 08:57
yeah, I know - was just thinking that since we call it `genesis.ssz`, the name would make sense

**arnetheduck** 08:59
ideally we'd have the execution data in there as well though.. I'll remove the `parsedBeaconState` change from the PR for now

**arnetheduck** 08:59
one option is indeed to make a broader change while we're at it and make sure to include both el and cl configs in there for each network

**arnetheduck** 09:00
then we could rename things to names that make sense in this context (the current names come from early 2.0 days)

**arnetheduck** 09:01
one trivial way to do this is to name this directory `metadata-cl` and put all the execution files in `metadata-el`

**arnetheduck** 09:01
this should be "mostly compatible" with current clients

**arnetheduck** 09:01
or call them `consensus` and `execution` or something like this


### 2024-05-29

**crebsy0x** 07:34
hey all, glad to be here 🤗 I have a client deploying many testnet rollups with sepolia as the settlement layer. The spending rate is ~3k sep ETH per month for running multiple sequencers. Atm, they're buying new sep ETH from secondary markets once funds are low. Is there any other way to retrieve some chunks of sep ETH in the range of 10k sep ETH per month?  We would be happy to run some public sepolia infra like validators or faucets in order to support the network as well 🙂

**barnabasbusa** 13:12
Which rollup is having issues with Sepolia funds? Maybe talk with your client to have them reach out to us directly. We are not generally gatekeepers of any funds.

**crebsy0x** 16:03
sounds good, it's for multiple OP-stack based rollups which use blobs quite heavily and fee payments just went through the roof recently. Could we create some group on telegram or discord to further talk about this and what options we have ? can dm u all handles


### 2024-05-31

**prestonvanloon** 15:34
I would like to set the goerli github repo to a public archive. Does anyone have any final updates or objections? https://github.com/eth-clients/goerli

We see a few random / spam issues opened from time to time. Goerli is sunset completely and should be made a public archive. If no objections, I will change the repo to public archive on Monday, 2024-06-03.

**crebsy0x** 17:00
could you please dm me (I can't) or do you prefer another way of getting in touch to talk more about this ?


### 2024-06-06

**yaxir137** 13:06
I have a question about network **re-configuration**
currently, my test network takes 8 hours to activate a new validator ( so after deposit i have to wait around 8 hours, before the validator can start earning rewards)
i know, i can modify the config.yaml file to speed up the block production, epochs etc
but I wonder if that will require me to Start a new network ( as i need to generate another genesis.ssz for that configuration)
i don't want to start a new network, since we have some important NFTs and some other data (work done by students) on the existing testnet
therefore, my question being:
**How can i modify the network parameters / network configuration for a testnet that is currently running**
we have 3 nodes, on 3 different machines
i have total control over all of them

**yaxir137** 13:06
any help is massively appreciated!

**mariusvanderwijden** 13:14
Pretty hard to do on an existing nw, your best bet is to do a hardfork of your network or maybe do a regenesis

**mariusvanderwijden** 13:14
Both won't work without writing custom code I think

**barnabasbusa** 13:15
Have you looked into kurtosis yet?

**yaxir137** 13:16
Hi Barnabas

**yaxir137** 13:16
is there any material that covers this? where i can read a bit about this?

**yaxir137** 13:17
i am open to hard forking, it shouldn't be a problem as long as we can keep the data

**yaxir137** 13:17
i think the professor would prefer running the nodes as i am doing currently, as it is easier to manage

**yaxir137** 13:18
and i am not very good with docker, yet

**barnabasbusa** 13:19
this is not going to be easy.

**yaxir137** 13:19
i am open to writing custom code, if it is a means to an end - in this case, keeping the network running

**barnabasbusa** 13:19
I'd look into programmable deployment

**mariusvanderwijden** 13:19
But kurtosis don't allow you to keep the state between runs

**barnabasbusa** 13:19
Will take you a lot less time redeploying whatever NFTs you have deployed on your current testnet vs rewriting clients

**barnabasbusa** 13:19
you can leave it running tho.

**mariusvanderwijden** 13:21
The easiest way I see is to write code to dump the state into something that resembles the genesis allocation and start the network with that anew. Problem is that if you have significant state, that becomes very costly/impossible

**mariusvanderwijden** 13:21
Do you know how big the state is?

**yaxir137** 13:21
this is a strange question probably, but how do i find that out ?

**mariusvanderwijden** 13:21
(Geth db inspect)

**yaxir137** 13:22
ah thanks

**yaxir137** 13:24
this doesn't work ..

**mariusvanderwijden** 13:24
Maybe need to specify --datadir, whats the error?

**yaxir137** 13:27
[attachment: image.png]

**mariusvanderwijden** 13:27
Are you in the js console? You need to run it on a shut down node

**mariusvanderwijden** 13:28
In the normal console

**yaxir137** 13:35
oh ok, no the js console

**yaxir137** 13:35
so i just shut down the node and writh geth db inspect

**yaxir137** 13:35
i am running a slightly older version of geth

**yaxir137** 13:35
geth version 1.12.0-stable-7b423b00

**yaxir137** 13:37
ok got it!

**yaxir137** 13:37
[attachment: image.png]

**yaxir137** 13:44
if this is the state, its not even 1 GB

**yaxir137** 13:45
do you think its feasible to do a regenesis with less than 700 MB of state

**mariusvanderwijden** 13:46
The state is account snapshot and storage snapshot, so <1mb. That should be doable

**yaxir137** 13:56
fantastic then!

**yaxir137** 13:56
so ..

**yaxir137** 13:56
how can i go about it

**yaxir137** 13:56
any tutorials or documentation to read, on how to prepare and perform a regenesis?

**mariusvanderwijden** 14:11
You need to write something to dump the state into a genesis.json and then just import the genesis.json normally

**mariusvanderwijden** 14:12
There is code to iterate the state in cmd/geth/

**yaxir137** 14:18
perfect, so its like creating a pickle file of the current state of the blockchain

**yaxir137** 14:18
saving it

**yaxir137** 14:19
and then starting a new blockchain

**yaxir137** 14:19
and loading that saved file

**yaxir137** 14:19
like you would load a save game

**yaxir137** 14:21
i guess you are talking about this
[attachment: image.png]

**yaxir137** 21:54
will appreciate help on how to dump the state into a new genesis file

**mariusvanderwijden** 21:56
No I mean this https://github.com/ethereum/go-ethereum/blob/master/cmd/geth/snapshot.go#L268


### 2024-06-07

**yaxir137** 12:08
thanks, this makes sense and i see your idea now

**yaxir137** 12:08
instead of verifying, you want me to write all the state in a file

**yaxir137** 12:08
and then (and this is where i am confused) do a regenesis

**yaxir137** 12:12
do i have to make changes to geth itself? any idea on how to go about this is appreciated!

**mariusvanderwijden** 12:23
For reading the file you don't need to change anythingm just do a geth import genesis.json with the genesis file you produced earlier

**yaxir137** 14:48
quick question, i checked the state on another node;

**yaxir137** 14:48
its a little bit different
[attachment: image.png]

**yaxir137** 14:50
do you think this is normal?

**yaxir137** 14:50
and which state would be better to replicate?

**yaxir137** 14:50
this node was created much later

**yaxir137** 14:50
and this is from the first node of the network

**mariusvanderwijden** 14:50
The snapshots are the same

**yaxir137** 14:51
eh .. they have different total sizes, no?

**mariusvanderwijden** 14:57
31.16kb  for account snapshot, 707.75kb for storage snapshot

**yaxir137** 15:05
ok

**yaxir137** 15:05
and do you think the NFT information is preserved in there?

**yaxir137** 15:05
or should i experiment with this first and then share my findings here for further discussion?

**mariusvanderwijden** 15:07
All information is in there, and yes


### 2024-06-18

**barnabasbusa** 12:41
<@449019668296892420> we good to merge https://github.com/eth-clients/holesky/pull/104 and https://github.com/eth-clients/sepolia/pull/78 ?

**arnetheduck** 13:03
let's do it

**barnabasbusa** 13:05
holesky one merged, sepolia one will be merged shortly

**yaxir137** 16:18
hey Marius! quick question

**yaxir137** 16:18
do i also need to dump the beacon chain state?

**yaxir137** 16:19
or just the execution layer state is enough for regenesis?

**mariusvanderwijden** 16:19
just the execution state is enough

**yaxir137** 16:19
fantastic thanks, i will be trying it soon (have some other high priority work)

**yaxir137** 16:19
will report back!


### 2024-06-21

**pawandhananjay** 18:53
just build a docker image locally and use your local docker image name in the `el_image` key of the config


### 2024-07-06

**umairnazir0650** 21:18
As a new researcher in blockchain. while exploring i got very little information regarding error code. As execution and consensus clients use UDP and TCP for peer discovery and further information exchange. there must be errors that encounter while maintaining peer to peer network. 

there is a long list of error codes when it comes to TCP/IP . Is there any specific known error coded specific to blockchain peer to peer network that are not currently addressed? Moreover is there any tool like wireshark etc that can help identifying errors at network level. plz let me know is there any existing research on this?


### 2024-07-16

**0xevan** 22:43
<@808969530608451584> hey I am trying to use your repository here

https://github.com/ethpandaops/goomy-blob/tree/master

**0xevan** 22:43
but having problems. It keeps trying to fund child wallets...this command here
```./blob-spammer normal --privkey private_key --rpchost https://ethereum-rpc.publicnode.com --throughput 3 --max-pending 3 --max-wallets 0```

has this output:
```WARN[0000] client check completed (1 good clients, 0 bad clients) 
INFO[0001] initialized root wallet (addr: 0xc6D66bfca39d5f8f8afb765CD9e099623727f105 balance: 0 ETH, nonce: 0) 
INFO[0001] funding child wallets... (0/30)              
WARN[0011] could not send funding tx: insufficient funds for gas * price + value ```

**0xevan** 22:44
I dont want any child wallets - I just want the private key wallet to send blobs in a continuous manner to holesky

**ryanleeschneider** 23:20
FWIW I tried figuring out a way to skip the child wallets last week but couldn't find one.  If you don't need the full goomy logic you could just use `cast send --blob` in a loop.

**0xevan** 23:26
I ended up finding this which was helpful. Minimal modifications to send a blob programmatically - https://github.com/colinlyguo/EIP-4844-dev-usage/blob/main/blob-send-transaction-Go-SDK/main.go


### 2024-07-17

**pk910** 06:44
not sure what you're trying to achieve 😄
It looks like the key you've started goomy with just has no funds?

besides of that, there are 2 executables included with goomy:  `blob-spammer` & `blob-sender`.
The `blob-spammer` is intended to do mass blob spamming and therefore needs a few child wallets to be able to send blobs in parallel.
The other tool `blob-sender` is much easier and sends a single blob from the provided key only.

**0xevan** 13:15
why can't I use blob-spammer with a single wallet from the provided key only?

**0xevan** 13:15
that's what I wanted to do

**pk910** 13:19
hmm, yea, I see.  It currently doesn't support that unfortunately.

But you can use `--max-wallets 1` to create a single child wallet only, which is almost the same.
It tries to prefund the child wallets with 5 ETH, so be sure you have that amount in the root wallet.

**0xevan** 13:43
it doesn't transfer funds correctly to the child wallet

```INFO[0000] starting blob testing tool                    version=git-
WARN[0000] client check completed (1 good clients, 0 bad clients) 
INFO[0001] initialized root wallet (addr: 0xc6D66bfca39d5f8f8afb765CD9e099623727f105 balance: 0 ETH, nonce: 0) 
INFO[0001] funding child wallets... (0/1)               
WARN[0002] could not send funding tx: insufficient funds for gas * price + value ```

**0xevan** 13:44
I have 23 ETH in the root wallet


### 2024-08-09

**yaxir137** 05:39
how can i make geth dump its state as a Genesis.json?

**yaxir137** 05:39
including the execution state ofcourse

**yaxir137** 05:39
so that the NFTs are intact

**yaxir137** 05:39
i used the geth dump, but so far i have figured out how to  get the config dump

**yaxir137** 05:40
need help on how to dump the current state of the network into a new genesis file

**mariusvanderwijden** 08:04
It's not implemented yet

**yaxir137** 08:07
ah

**yaxir137** 08:08
then how can i do a regenesis?

**yaxir137** 08:09
ah ok, you wanted me to write custom code ..


### 2024-08-29

**egormajj** 08:59
Hi
can you check the DM?


### 2024-08-30

**taro_356** 11:51
Hi
I am an Ai and front end blockchain developer and looking for new position.
I have developed blockchain Games, Dapps like Dex and Defi project and also supported NFT marketplace.
I'm looking for new opportunity that can provide my skill and experience.
Could you please give me an opportunity to work with you?


### 2024-09-19

**joyvoister** 15:16
hi fellas, 

on this generator branch v3 : https://github.com/ethpandaops/ethereum-genesis-generator/tree/v3.3.7 

what version lighthouse and geth to use?

**barnabasbusa** 15:17
what are you trying to test? Pectra? You need to use pectra specific images.

**joyvoister** 15:19
run private testnet, and enable cancun

**barnabasbusa** 15:20
cancun is enabled by default on that latest release

**joyvoister** 15:20
master branch right?

**joyvoister** 15:21
geth and lighthouse latest version ya?

**rduboiscrypto_91682** 16:38
Hello, dunnow if this is the appropriate channel, i am testing pectra-devnet3, trying to delegate EOA to another contract. Is 7702 operational rn ?

**parithosh** 16:54
it indeed is, how are you trying?

**rduboiscrypto_91682** 16:55
actually i managed to do it. Thx a lot. Is RIP7212 implemented in pectra devnet3 ?

**parithosh** 17:01
RIP isnt on there


### 2024-09-20

**joyvoister** 03:12
GM Guys, why i always got warn on bellatrix not ready but on prague ready ? 

`Sep 20 03:09:27.001 WARN Not ready Bellatrix      info: The execution endpoint is connected and configured, however it is not yet synced, service: slot_notifier
Sep 20 03:09:27.001 INFO Ready for Electra           info: ensure the execution endpoint is updated to the latest Electra/Prague release, service: slot_notifier`

**barnabasbusa** 06:51
it’s a warn, ignore it.

**joyvoister** 10:23
Thanks


### 2024-10-04

**abcoathup** 05:14
**Bike shedding**
<@199561711278227457> I propose 🦛 MooDeng for the name of the public testnet during Devcon.
https://ethereum-magicians.org/t/naming-the-public-pectra-testnet/21263

**parithosh** 08:10
thanks for the thread! also left a suggestion there 😄


### 2024-10-08

**racytech** 18:01
Guys, do I have to add special parameters to kurtosis config file so that the transactions spammer will work?

**barnabasbusa** 21:25
additional_services:
  - tx_spammer


### 2024-10-09

**abcoathup** 04:25
Vote on a name for the public Pectra testnet (voting for signaling purposes only)
https://ethereum-magicians.org/t/naming-the-public-pectra-testnet/21263


### 2024-10-10

**aniketpr01** 11:20
Hey Folks, 
I am running geth testnet in dev mode, and machine went down, i do not want to loose all the accounts that were creating when it was running, 
how to fetch all accounts, transaction from datastore/datadir location ? is there any library or script reference?


### 2024-10-14

**tmiychao** 15:58
Ephemery community call with ethstaker starting now, we are sharing some cool updates: https://www.youtube.com/watch?v=sG_b1HkQnno


### 2024-10-22

**eniko1555** 08:18
Sharing this here as well. 
eth-node alpha is out. It's not meant for devnet, but others might still find it helpful: 
https://discord.com/channels/595666850260713488/843176491386667018/1298198335345262613


### 2024-10-30

**ak4222** 13:24
Possible idea for broader test area


### 2024-12-26

**caiosa2339** 17:29
How do I get some goerli? Is there a public reliable faucet anywhere? I'd like to test flashbots...

**abcoathup** 23:53
Goerli has been sunset

Public testnets:
 * Sepolia (https://github.com/eth-clients/sepolia#readme): use for application layer testing
 * Holešky (https://github.com/eth-clients/holesky#readme): use for staking & infrastructure testing
 * Ephemery (https://ephemery.dev/): use for testing validator setups


### 2024-12-27

**caiosa2339** 18:32
Hi, thanks <@365300888354422794> Do any of these support flashbots yet?

**parithosh** 20:20
Sepolia does indeed have the flashbots relay: https://boost-relay-sepolia.flashbots.net/ and so does holesky: https://boost-relay-holesky.flashbots.net/


### 2025-01-24

**mpaulucci** 13:51
Hi, Im looking for disc usage stats for each testnet, specifically execution state and chain data. I remember there was a hackmd somewhere with stats for different clients & testnets/mainnet but I can't seem to find it anymore :(. Any idea?

**parithosh** 18:22
would this do?
https://ethpandaops.io/data/snapshots/


### 2025-01-28

**remyroy** 16:42
We are looking on building the UI for consolidation, user-triggered withdrawal and user-triggered exit. Where can we find the related contracts, the ABI and the deployed address on Mekong, devnet5 and the upcoming devnet6?

**parithosh** 16:47
code and addresses can be found here: https://github.com/ethpandaops/ethereum-genesis-generator/blob/master/apps/el-gen/genesis_geth.py#L107

source code here: https://github.com/lightclient/sys-asm/tree/main/src (everything is in ASM)

**remyroy** 17:15
Can you make me a devnet5 and devnet6 millionaire? `0x537e0C85Ca9fD164B2f28cf4992420b53Fe65D02` This is meant to test the UI we are building for these new staking features started from the execution layer (consolidation, withdrawal, exit).

**parithosh** 17:29
sent devnet-5 funds here: https://explorer.pectra-devnet-5.ethpandaops.io/tx/0x5ec5ed564e60e6f0903ddbbfef43061ef5abdf2ee35c6eecd3216f7580b82996
devnet-6 will have to be done manually once its up 🙂

**remyroy** 17:33
Thanks a lot!

**remyroy** 21:47
I guess it's not worth depositing for a few hundred validators on devnet-5 if devnet-6 is launching soon.


### 2025-01-29

**parithosh** 02:14
do you want to use some of our keys? its a question of 1-2d i'd assume, but if it speeds things up then im happy to share active keys

**remyroy** 03:05
I'd like to have control over the withdrawal address for all my tests. I'll start the deposit process on my side and I'll see how it goes.


### 2025-01-31

**bez625** 10:25
Hey <@199561711278227457> - is it possible to get some genesis validators for devnet-6 so I can test vouch when the devnet goes live?

**parithosh** 10:34
Yup, I can do that! 😄
We can also do deposits soon after if you want to see the full flow for a validator on vouch. Whatever you prefer.

**bez625** 10:35
Yeah I'll likely test the deposits after, but I want to test pre and post fork and , assuming we fork at epoch 4, I'm probably going to need a genesis validator for that 😅

**bez625** 17:26
Are there any mev-relays for devnet-5?

**parithosh** 17:27
not yet, we're sorting out a relay bug. But bloxroute is also in the process of setting one up.

**bez625** 17:28
Thanks for the quick response. Is there a thread or something I can monitor to find out when it's available?

**parithosh** 17:37
ill announce it in the interop channel

**remyroy** 17:54
I deposited for 60 validators that I'm not running on devnet5. I don't want to disrupt the testnet too much. Those are mostly for tests that doesn't require them to be running for now. Am I fine with leaving them offline?

**parithosh** 18:12
Yeah that should be fine 🙂


### 2025-02-03

**parithosh** 08:16
<@447681299742982144> what timezone do you work in? I'd want to deploy the devnet soon-ish, but want to make sure you're also around to setup your vouch nodes at genesis

**bez625** 08:48
<@199561711278227457> I'm in the UK. Should be at my desk in about an hour

**bez625** 08:49
How will you give me validators? Do you need to send some private keys?

**bez625** 09:16
Also when is soonish? Do you mean today?

**parithosh** 09:21
Sounds good!

Is privkey/mnemonic preferable for you or would you rather send me pubkeys and I add it to the genesis state?

**parithosh** 09:22
Yeah in a few hours would be perfect. I'm waiting for a round of tests to complete.

**jgm** 09:23
We can happily take a mnemonic and path range.

**bez625** 10:20
Thanks <@199561711278227457> - I can't see any devnet-6 configs in github.com/ethpandaops/pectra-devnets on master - is there a branch with the devnet 6 configs? Also I'm assuming we're supposed to use the versions that you posted in interop for kurtosis testing?

**parithosh** 10:21
Yeah give me an hour or so and ill have it all up. i can ping you once its up. and yes, the interop message branches work.

**parithosh** 14:07
https://github.com/ethpandaops/pectra-devnets/tree/master/network-configs/devnet-6

**remyroy** 18:42
Can we get some devnet-6 ETH? `0x537e0C85Ca9fD164B2f28cf4992420b53Fe65D02`. This is mostly for staking features testing, EIP-7002, EIP-7251, EIP-7685, launchpad improvements, documentation and education material.

**pk910** 21:01
I've sent you 10k 🙂 happy to send more if needed

**remyroy** 22:46
I would need like 250k-500k for all the tests we would like to do if that is fine with you.


### 2025-02-04

**remyroy** 00:50
I'm having some issues with the devnet-6 RPC on <https://rpc.pectra-devnet-6.ethpandaops.io/>. I'm trying to send devnet-6 ETH or perform transaction and it just fails.

**jochembrouwer** 00:54
How are you sending the tx? Are you sure that certain params like the `chainId` are correct?

**remyroy** 00:58
I was able to send transactions a few minutes ago. I also used the button to add the network to metamask on <https://pectra-devnet-6.ethpandaops.io/>.
[attachment: chain-settings.png]

**remyroy** 01:11
It seems to be back now 👍

**remyroy** 01:17
Could it be some spam protection? I can send like 1-3 transactions after which they just all fail for some reason.
[attachment: Screenshot_from_2025-02-03_20-15-42.png]

**parithosh** 05:54
We switched to using erpc not too long ago, i think its having some growing pains :/

**parithosh** 08:33
could you try it out again?

**chirag_bgh** 10:17
Hey <@199561711278227457> , 

I'm setting up my own testnet following this: https://github.com/ethpandaops/template-devnets
Sadly I ran into this error after running `terraform apply`

```hcloud_server.main["lodestar-geth-1-arm"]: Creating...
hcloud_server.main["lighthouse-geth-1-arm"]: Creating...
╷
│ Error: server limit exceeded (resource_limit_exceeded)
│
│   with hcloud_server.main["lodestar-geth-1-arm"],
│   on hetzner.tf line 125, in resource "hcloud_server" "main":
│  125: resource "hcloud_server" "main" {
│
╵
╷
│ Error: server limit exceeded (resource_limit_exceeded)
│
│   with hcloud_server.main["lighthouse-geth-1-arm"],
│   on hetzner.tf line 125, in resource "hcloud_server" "main":
│  125: resource "hcloud_server" "main" {
│
```
Are there any recommended server limits to be followed? Also it seems Hetzner doesn't increase server limits for newer accounts 🥲

**parithosh** 10:37
Yeah that's gonna depend on your account with hetzner :/
you'll have to login to the panel, see what limits you have and modify the size used accordingly.

**killari.** 14:01
could someone send type 0x04 transactions on devnet-6? I don't think the chain has any

**remyroy** 14:27
I'd like to spin up a simple devnet-6 node to use as JSON RPC. I'm looking at client versions in <https://github.com/ethpandaops/pectra-devnets/blob/master/ansible/inventories/devnet-6/group_vars/all/images.yaml> but they are all pointing to docker images I don't have access to. Is there a client list with links to branches or commits I can easily find that are used for devnet-6? I'm happy to recompile everything from those sources.

**pk910** 14:28
you should have access to all those images 🙂
there is no authentication in front of that custom registry.

**pk910** 14:29
If it still fails for some reason,   cut off the `docker.ethquokkaops.io/dh/` prefix from the image name  and you'll get them from docker hub as usual

**remyroy** 14:29
Great, let me try that.

**chirag_bgh** 16:20
Hey <@199561711278227457> , I got some more questions 😅 . Can I dm you?

**pk910** 16:25
I've started spamming some type 4 transactions 🙂
eg. https://dora.pectra-devnet-6.ethpandaops.io/slot/6866
but blockscout currently can't display them

**killari.** 16:26
ah nice! Thank you

**killari.** 16:39
when I do:
```json
{
    "jsonrpc": "2.0",
    "id": 0,
    "method": "eth_getBlockByHash",
    "params": ["0xfa1e45dd709e17fc54dfddcab28d857bc67386be653b7a790219375013c9537b", true]
}
```
to <https://rpc.pectra-devnet-6.ethpandaops.io/> I don't get any type 4:s

**pk910** 16:43
not sure where you got the blockhash from,  but it's not the block I've sent you 😄
`curl -X POST -H "Content-Type: application/json" --data '{"jsonrpc":"2.0","method":"eth_getBlockByHash","params":["0xeba31f06425b86065f8b1990b94108a3ebc1d3e455d0df59645b982876db0cb1", true],"id":1}' https://rpc.pectra-devnet-6.ethpandaops.io | jq`

**killari.** 16:44
ah sorry, its the parents :P

**killari.** 17:56
is it possible to get `eth_simulateV1` enabled on <https://rpc.pectra-devnet-6.ethpandaops.io/>? I get "method ignored by upstream: 94 upstream skipped"

**pk910** 18:55
should be enabled now 🙂

**killari.** 19:17
hmm I get "method not found" now

**killari.** 19:17
and when I tried again I got: `'eth_simulateV1' is not a registered RPC method`

**pk910** 19:22
uhm,  I kind of expected that tbh 😄
not all clients support that method and the load balancer doesn't know which client supports it

**killari.** 19:29
geth and nethermind should 🤔


### 2025-02-05

**kewei9453** 04:53
Hi <@199561711278227457>, I am testing and debugging the consensus layer Caplin with Erigon, and I’d like to request some validators on devnet-6 to see how it works.

**parithosh** 07:10
Yeah we don't have fine grained "send api call" to subset of hosts type functionality afaik. So it would be easier if you ran a node locally or if i gave you the credentials to talk to a node's rpc directly instead of via the lb

**parithosh** 07:10
hey! can i just give you some testnet eth and you make deposits with it? they shouldn't take long to activate

**kewei9453** 07:31
Sure. Maybe I can pm you my test wallet?

**killari.** 11:33
I can spin my own node too. Just not sure how I do that, I guess I need to pass this to geth <https://config.pectra-devnet-6.ethpandaops.io/el/genesis.json>? and I guess I need to find some seed nodes

**killari.** 11:33
do you happen to have the command for geth on hand? :)

**parithosh** 11:39
this script should have everything: https://pastebin.com/6nxFPmht

**remyroy** 16:49
We would like to keep devnet-5 online for testing since <https://pectra-devnet-6.beaconcha.in/> is offline and it will stays offline for at least another week. Is that possible <@199561711278227457> <@808969530608451584> ?

**remyroy** 16:58
Our issue is we depend on beaconcha.in APIs for the launchpad and since those aren't available for devnet-6 yet, we are getting somewhat screwed if devnet-5 dies now.

**remyroy** 17:17
<https://rpc.pectra-devnet-5.ethpandaops.io/> seems to be failing for many of us with MetaMask.

**parithosh** 18:13
yeah ofc, i can leave it up!

**parithosh** 18:13
checking

**parithosh** 18:19
it should be working again!

**remyroy** 18:19
Thanks

**pk910** 18:40
Our issue is we depend on beaconcha.in


### 2025-02-06

**killari.** 09:40
are there any test appliactions on devnet6 that would have EIP-7702 support?


### 2025-02-11

**butta** 19:48
https://pectra-devnet-6.beaconcha.in/ is available now

**pk910** 20:23
https://pectra-devnet-6.beaconcha.in/ is


### 2025-02-12

**remyroy** 03:03
We are still using devnet-5 and we would love to keep using it for our tests if that is fine.


### 2025-02-13

**tmiychao** 20:42
Ephemery successfully activated Pectra! https://beaconlight.ephemery.dev/


### 2025-02-17

**mininny** 08:15
Hi team, 
I'm trying to run a custom pectra-devnet from scratch (from the [repo](https://github.com/ethpandaops/pectra-devnets/tree/master)), and I had some questions: 
- where does the [all.sops.yaml](https://github.com/ethpandaops/pectra-devnets/blob/master/ansible/inventories/devnet-6/group_vars/all/all.sops.yaml) come from? Do I need a separate secrets yaml file from my side?
- how is the network-configs for each devnet generated?
please let me know if this is not the right channel!

**parithosh** 08:48
please check the readme here: https://github.com/ethpandaops/template-devnets

**parithosh** 08:49
all.sops.yaml is our secrets file, we use sops for storing encrypted data used in devnets. You can replace that with your own solution or eliminate it altogether.

**mininny** 09:10
I see, thank you!


### 2025-02-18

**remyroy** 14:53
We have been working on improving the official Ethereum Launchpad for Pectra by updating content, refreshing some elements and adding the new user-triggered staking feature such as exit, withdrawals and consolidation requests. We currently have a public staging environment on devnet-5 accessible on <https://deploy-preview-721--dapper-rolypoly-9814ad.netlify.app/>. We would love to get your feedback on all this new stuff. I still have a bunch of devnet-5 ETH if you need any for testing. I'm happy to send some along if you give me your address.


### 2025-02-20

**remyroy** 17:33
EthStaker is hosting the Holesky Pectra Upgrade Livestream (<t:1740432600:f>) on YouTube (<https://www.youtube.com/live/XfdDV0RhDyI>). We are looking for someone to join the call and explain the key EIPs or changes included in Pectra. It would be a ~10 minutes segment. Let us know if you are interested.


### 2025-03-03

**remyroy** 15:37
Can we get some devnet-7 ETH? `0x537e0C85Ca9fD164B2f28cf4992420b53Fe65D02`. This is mostly for staking features testing, EIP-7002, EIP-7251, EIP-7685, launchpad testing and improvements, documentation and education material. 500k devnet-7 ETH would be great.

**pk910** 21:27
I've sent 100k 🙂 unfortunately don't have access to a genesis wallet right now.
Is taht enough for now or do you need more?

**parithosh** 21:41
I sent the other 400k 🙂

**remyroy** 22:38
Thanks guys <:NE_blobThanks:830159622933053450>


### 2025-03-05

**.mavrik.** 08:00
<@808969530608451584> hi, is `0x01aBEa29659e5e97C95107F20bb753cD3e09bBBb` the consolidation contract address on devnet7?

**pk910** 08:01
no, that sounds wrong.
the final system addresses start with 0x0000  and end with 00<eip-number>

**.mavrik.** 08:01
where can i find this info?

**pk910** 08:06
It's `0x0000BBdDc7CE488642fb579F8B00f3a590007251`

**.mavrik.** 08:06
thanks 🙂

**.mavrik.** 08:07
where can i find this for holesky and mainnet as well, unless they will be the same ?

**pk910** 08:29
it's the same on all.  you can find the addresses in the EIPs

**ajsutton** 08:35
There's a _heap_ of empty blocks on sepolia currently an dthen periodically some completely full blocks.  Struggling to get transactions included.

**ajsutton** 08:42
I hear it is being looked at.

**barnabasbusa** 08:42
yes we are currently looking into the issue

**ajsutton** 08:42
Let me know if I can help at all, but I suspect you have way more talented and good looking people than I on hand already. 🙂

**jgm** 08:44
I'm involved, so that brings the average down significantly.

**parithosh** 09:50
Short term problems alleviated, more stable fix incoming
https://discord.com/channels/595666850260713488/892088344438255616/1346776328304594995

**.mavrik.** 13:42
is the devnet7 faucet not working? none of my requests for eth have been processed today

**Deleted User** 16:43
Hello all!  Building Solo Nation DAO, need 0.1 Sepolia ETH for dev, I ran into wall with faucets so wondered if any help? wallet: 0x0e16D3491Ba3BAd6BB45F73fa566F43ec399875A

**closer__** 17:40
https://sepolia-faucet.pk910.de/


### 2025-03-06

**lucassaldanhaconsensys** 22:31
Did dora die on devnet-7?

**lucassaldanhaconsensys** 23:42
Ah just watched the CL call. nvm 🙂


### 2025-03-07

**.mavrik.** 07:06
i missed this, what is the status?

**parithosh** 08:38
TLDR:
- Devnet-7 dies, Devnet-6 continues onwards
- We are attempting to rescue Holesky 
- Holesky shadowfork will come live next week until Holesky finalizes (same size as mainnet), options outlined here: https://notes.ethereum.org/@ethpandaops/path-forward-holesky
- Sepolia is a testing location for any Pectra execution layer features


### 2025-03-13

**remyroy** 14:30
devnet-6 is not finalizing anymore
[attachment: dev6-final.png]

**barnabasbusa** 14:31
we are looking at it already 😄

**mariusvanderwijden** 14:37
^Nodes are running oom

**odracri.** 15:31
given the goal of moving to Plan A based on the discussion [here](https://github.com/ethereum/pm/issues/1346#issuecomment-2717501350), and the proposals [here](https://notes.ethereum.org/@ethpandaops/hoodi), could be possible to add ourselves (Consensys Staking operator) to the genesis validator set for Hoodi?

**parithosh** 15:33
Yup, we'll provide some info on this in a bit!

**selfuryon** 15:36
So the coordination about hoodi will be here? We (P2P.org) can be NO from the genesis or takes keys just after

**jgm** 15:37
Not sure where to discuss the Hoodi options, so I figure let's do it here.  For reference: https://notes.ethereum.org/@ethpandaops/hoodi

My view is that we should be building out a network that looks as similar to mainnet as realistically possible, with a bit of additional headroom.  If we look at validators on mainnet right now:

```
Pending: 417
Activating: 394
Active: 1051655
Exiting: 2
Exited: 770114
```

Is it possible to have genesis validators that are already exited?  If so then I'd love to see around 1.1MM active and 800K exited validators at genesis.  Otherwise, 1.1MM+ active to start with seems to make sense.

Regarding amount of ETH in them: again, if we want to be close to mainnet then we should start out with them all being 32 ETH validators with 0x01 credentials (a few with 0x00 ).  We can do some very initial consolidation and compounding for testing, but if we start with lots of 0x02 validators we may find ourselves with a very different configuration to mainnet which would lose some of the validity of using hoodi as a testnet.

**jgm** 15:38
(And yeah Attestant will be happy to run a chunk of the validators.)

**pk910** 15:39
The current genesis generator does not allow validators with >32 ETH or in a state other than pending or active

**jgm** 15:43
Does that mean that it's technically possible to do, and just requires a bit of tweaking?

There's a good rationale for having a number of exited validators scattered throughout the validators list, in that there has been discusion about validator index reuse in the past and if consolidation is a success we could end up with a ~2MM validator list with only a few hundred thousand active.  That's the type of scenario that we should be ensuring beacon nodes an handle well, and as/when efforts to reduce or reuse the inactive indices comes around we'll have a good testing ground for it.

Exiting the validators post-genesis is possible, but a poor substitute as I don't think we 'll get anywhere near the required level of exited validators any time soon through voluntary exits alone.

**kamil_chodola** 15:44
So to summarize ACD and get final confirmation:
1. Holesky won't be fully restored and we should expect deprecation in upcoming months?
2. Hoodi to be long-lived testnet?

Nethermind is willing to host validators ofc (even more than 50k if needed) just we need to plan accordingly to our infra costs as Holesky consumes a bit already.

**odracri.** 15:45
Yup, we'll provide some info on this in

**pk910** 15:48
Technically it should be possible, but probably not for this network as it needs a tweaked genesis generator tool  and a lot more work to set it up

**parithosh** 15:54
qq for client devs, what number of genesis validators would we want on Hoodi? ~800k (well above min needed for consolidations) or 1.2M (closer to mainnet)?

**chay_z123** 16:00
How stable will Holesky be for transactional testing after hoodi goes live?

**parithosh** 16:01
Currently there's no plans to test anything big on holesky, so it should be mostly stable short term.

**daniellehrner** 16:16
I think it should be similar to mainnet to be able to test loads that are similar to what we’ll see on mainnet.

**parithosh** 16:48
Yeah we agreed to do 1M validators, considering that there would be deposits anyway. 

Here's a issue for teams to request genesis validators: https://github.com/eth-clients/hoodi/issues/1 
Please note that we will be extremely selective with genesis validators and we might run them for the first few days and hand the keys over later to facilitate faster turnaround times. 

If you need genesis funds, please comment here after reading the full issue: https://github.com/eth-clients/hoodi/issues/2
We will be liberally allocating funds to users of mainnet, holesky and validators on both networks.

**kamil_chodola** 17:48
CC <@199561711278227457> <@412614104222531604>

**parithosh** 17:56
yes you're comment is accurate and could you leave a comment on the issue?

**spartacus_id** 23:39
Hey folks. Quick heads up from Lido: given that Hoodi will go live on Monday, we will be deprecating Lido on Holesky during next week most likely. Primary reason is that it's a huge cost to run it (infra, node operators, oracle operators, DVT etc.), and given the short deadline towards Pectra deployment on Hoodi (10 days) we need to re-focus all our resources and partners' resources on getting everything to work on the new testnet


### 2025-03-14

**daniellehrner** 09:58
Hoodi will be the least stable of the 3 testnets. Core devs will do most of the scaling tests there and might also test long non-finality. It is also supposed to be the first testnet when testing hardforks and because of that the mostly likely to break. 

Just to double check: Did you consider that when moving there?

CC <@199561711278227457> At least that was my understanding from yesterday's call. Please correct me if I am wrong.

**parithosh** 09:59
We'll have a post about hoodi and the associated usecase by Monday/Tuesday. Hoodi will be the stable testing target for valdiators. We will either repurpose holesky or have a new network that is larger than mainnet and pushing network limits, but that won't be hoodi! (we need it to be stable for pectra testing and beyond)

**daniellehrner** 10:02
Ok, thank you then I misunderstood that.

**siladu** 10:17
Thanks for clarification. It was not clear from the ethmag notes whether Hoodi would be the stable one and what the future of Holesky would be.

**kamil_chodola** 16:11
Idea (maybe not super correct but still worth thinking of)
Make sure to get some kind of emergency contact to genesis validators of Hoodi - so we can avoid problems as we had for Holesky when we needed organized work to be made.
Each entity should provide it and in case person leaves - make a replacement.

it can be either email, phone, tg handle - whatever person will find comfortable and will commit that is taking a look at it frequently so we can reach out in case of urgent need (as we can see - very rarely).

**kamil_chodola** 16:15
I'd say nice idea repurposing Holesky for that - but would require still shadowfork and a better validator distribution so at least Core devs are having 66% of validator keys to recover it as needed.

**jgm** 16:16
We have that for sepolia, with a small and known group, and there have still been times that nodes have been down for days/weeks.  I'm not against it, but not sure that it solves much.

We could say that each genesis validator needs two contacts in the 'Hoodi genesis validators' tg, that will probably be as close as we're going to get to having real emergency contacts.

**kamil_chodola** 16:17
TG was nice but still we struggled a lot to reach out to some of those.
So maybe something beyond TG which will be used only when sudden need arises would be nice to have imo.

But forcing 2 representatives and making sure that those are still in the company and care about their validators would be good (more frequently than each hardfork so we can see them offline :D)

**jgm** 16:21
Many people don't care about testnet validators, though.  And it's not just stakers, it's also client teams and the like.  The reality is that they're (relatively) high maintenance and low value, which makes it hard for people to care.  Fro sepolia, for example, we had a big push a week ago in line with the hard fork and we're back to what looks like one operator being offline again (although they did find the time to apply to be a hoodi genesis validator).

I'm all for people being responsive to testnets, and I applaud any effort.  I'm just not holding out massive hope for it.

**kamil_chodola** 16:29
Agree with above (sadly).

**kamil_chodola** 16:31
But - maybe if we will require that and point out that being genesis validator means some kind of commitment needs to be made and to be such validator, some better contact needs to be left maybe will filter out those who just applied "to be included and be visible" - not to tell that - some entities may treat it as a free advertisement.

If they want to benefit from that, at least commit to it and give some better contact point to you once we need you to act against your commitment.

Very likely it may not work at all - but better to have it in such cases rather than try to write to companies on their public group emails or try to reach them indirectly somehow.


### 2025-03-15

**parithosh** 22:24
Crossposting information about the hoodi testnet: https://discord.com/channels/595666850260713488/892088344438255616/1350592854740697171


### 2025-03-16

**jgm** 07:23
I'm running a lighthouse/reth combo for hoodi and seeing the following error in lighthouse:

```
{"msg":"Waiting for genesis","level":"INFO","ts":"2025-03-16T07:16:26.211966828Z","service":"slot_notifier","wait_time":"1 day 4 hrs","peers":"0"}
{"msg":"Ready for Bellatrix","level":"INFO","ts":"2025-03-16T07:16:26.212925421Z","service":"slot_notifier","current_difficulty":"??","terminal_total_difficulty":"0"}
{"msg":"Execution engine call failed","level":"WARN","ts":"2025-03-16T07:16:26.213331554Z","service":"exec","error":"Json(Error(\"missing field `totalDifficulty`\", line: 0, column: 0))"}
{"msg":"Unable to check genesis execution payload","level":"ERRO","ts":"2025-03-16T07:16:26.213356293Z","service":"slot_notifier","error":"ExecutionLayerGetBlockByNumberFailed(EngineError(Api { error: Json(Error(\"missing field `totalDifficulty`\", line: 0, column: 0)) }))"}
```

The API documentation at https://ethereum.github.io/execution-apis/api-documentation/ for `eth_getBlockByNumber` does not include `totalDifficulty` in the output schema, although somewhat confusingly it is listed in the example output.

I'm guessing that this makes this a lighthouse issue.  <@&595683849225240704> ?

**sproul** 07:28
we have fixed this issue on the release-v7.0.0 branch, which should also have back-merged to unstable

maybe just try that if you have a sec (to check the genesis config)

**sproul** 07:28
I’m still afk until tomorrow

**jgm** 07:29
Okay is unstable the best branch to build from for hoodi genesis?

**jgm** 07:52
`unstable` seems to work fine (apart from some annoying message about log compression)


### 2025-03-17

**mac_l** 06:58
What is the message about log compression you are seeing? We are going through some changes to our logging and still ironing out some issues

**jgm** 07:47
```
Couldn't compress log file: File IO error: No such file or directory (os error 2)
```

My startup includes `--logfile-max-size 0` so would I expect the logging to be disabled.

**mac_l** 08:05
Great thank you, I'll investigate 🙏

**calvix.** 09:48
I see the same error on lighthouse docker image tag `v7.0.0-beta.3`
```
{"msg":"Unable to check genesis execution payload","level":"ERRO","ts":"2025-03-16T07:16:26.213356293Z","service":"slot_notifier","error":"ExecutionLayerGetBlockByNumberFailed(EngineError(Api { error: Json(Error(\"missing field `totalDifficulty`\", line: 0, column: 0)) }))"}
```
is there a docker iamge that i can use which fixes this error?

**parithosh** 09:49
This is an ignorable error for now, the EL (you likely use geth?) doesn't repsond with that field anymore

**calvix.** 09:50
Ok great, than that's good.  (and yes it is geth)

**odracri.** 10:16
<@199561711278227457> would be the genesis be updated from [this issue](https://github.com/eth-clients/hoodi/issues/2#issuecomment-2728880908) or should we do a PR directly? thanks

**barnabasbusa** 10:17
The genesis file has been created, and no more changes will be done on them.

**barnabasbusa** 10:17
thats why we had a deadline for responding to the issue mentioned above at `Deadline for responding to the issue is 2PM UTC, 14th March.`

**barnabasbusa** 10:18
But we are going to have a faucet/fundingvault that will give out the eth post genesis .

**odracri.** 11:17
ok, thank you. we were originally requesting 1M eth to run those validators on our side, but would that amount be possible throught he faucet/fundingvault?

**jgm** 12:29
hoodi has justified epoch 2, looks like we're on our way.

**jgm** 12:36
And finalized.  Neat.

**parithosh** 12:37
crossposting: https://discord.com/channels/595666850260713488/892088344438255616/1351172593314435092

**jgm** 13:26
People shouldn't need it at the moment, but if you want to test out CL checkpoint sync then https://hoodi-checkpoint-sync.attestant.io/ is up and running.

**parithosh** 13:29
could you add it here too? https://github.com/eth-clients/checkpoint-sync-endpoints/

**chay_z123** 15:16
For spinning up Hoodi nodes, what are the recommended versions for Geth / Prysm pair?

**barnabasbusa** 15:16
client teams are still preparing a release. For now you would need to run it as a custom network, but by end of the week we should have some clients making releases.


### 2025-03-18

**siladu** 07:03
Besu release for `--network=hoodi`
https://github.com/hyperledger/besu/releases/tag/25.3.0

**barnabasbusa** 09:19
Rolled out on our nodes and seem to work fine.

**sibkatya** 09:23
When Hoodi launchpad.ethereum.org?

**barnabasbusa** 09:23
🔜

**yperbasis** 14:05
Is it OK that `SECONDS_PER_ETH1_BLOCK` is 12 rather than 14 for Hoodi?

**parithosh** 15:15
Yeah the value is from the pre-merge days, it doesnt really matter after the merge and not after pectra


### 2025-03-19

**calvix.** 12:23
Are there already any `hoodi`  MEV relays that can be used?

**parithosh** 12:25
not yet, they are in the process of being spun up.

**prestonvanloon** 16:48
When did we agree on changing the EOL date and LTS window for Holesky? I just saw the EF blog post saying that it is changed

**parithosh** 16:56
During the testing call mostly, there was interest to not have an ever increasing number of testnets. The testing call particularly wanted to look at having holesky as the core dev testnet, but as external parties migrate off of it to holesky, we'd be left running the whole thing. We asked all the validators who intend to abandon to handover keys to us and we'd continue running it. (core dev testnet also partially implies we don't need to support it in an outward facing manner)

Would there be any need for keeping holesky around for longer than half a year? It feels like we'd have learnt everything about exit queue dynamics by then and we can still use it for non-finality tests until then, perhaps even break it irrepariably at the end

**prestonvanloon** 16:59
which call was this? I'd like to review the notes. I am just concerned that we had communicated EOL/LTS then we are changing it. I didn't realize hoodi is the replacement for holesky either, i thought it was a temporary testnet until holesky reaches a mainnet size state again then we would stick to the EOL schedule

**_shemnon** 17:01
What materially changes is that holesky will not be able to do exits until sometime next year.  I read EOL/LTS plans as "if nothing catastrophic happens" and something catastrophic happened (> 2/3 byzantine fault)

**parithosh** 17:03
[notes from testing call about holesky deprecation](https://ethereum-magicians.org/t/interop-testing-call-29-mar-17-2025/23168)

[notes from ACD last week about hoodi being long lived testnet](https://ethereum-magicians.org/t/all-core-devs-execution-acde-207/23020/2#p-56194-action-items-next-steps-1)

**parithosh** 17:05
Also if holesky is not able to do exits, lido already announced that they are abandoning holesky in order to spin up hoodi support faster (As have other staking providers). So at that point, holesky isn't serving its original purpose anymore - hence the lack of urgency to keep it around longer than reasonable. 

I'm happy to revise the deprecation timeline if that's the issue, 6 months was just a suggestion - it may have well been 1y. However i do want to be vary of time spent in co-ordinating and keeping around a network that isn't being used.

**remyroy** 18:12
The hoodi explorer on <https://explorer.hoodi.ethpandaops.io/address/0x4D496CcC28058B1D74B7a19541663E21154f9c84> seems to be struggling. If you check that page for instance, I can't get the details of that wallet. Any work to improve it would be appreciated.

**parithosh** 18:13
Yeah agreed! we'll look into it, but it was just a temp instance till etherscan comes up (waiting on client releases)

**remyroy** 18:59
There is a working one on <https://hoodi.launchpad.ethstaker.cc/> until the main official one is launched. There is also a staging one on <https://deploy-preview-745--dapper-rolypoly-9814ad.netlify.app/>.

**barnabasbusa** 21:32
changed our homepage to point to this url

**barnabasbusa** 21:32
Also we now pointing to http://hoodi.cloud.blockscout.com for explorer


### 2025-03-20

**0xrpc_dev** 06:09
Hello, would like to know who is responsible for the testnet coins allocation of Hoodi testnet. We are running a public node service called 0xRPC https://0xrpc.io, and would like to contribute for Hoodi testnet RPCs and Faucets if possible.

**0xrpc_dev** 06:10
<@889157410923614209> Also, could I send you DM regards of sepolia.org?

**unnawut** 06:13
sure sure

**0xrpc_dev** 08:23
Operating temporary hoodi endpoint by now https://0xrpc.io/hoodi, could try with `cast block-number -r https://0xrpc.io/hoodi`

**parithosh** 08:26
could you create an issue in the repo linked here and we can take care of the rest? 😄
https://fundingvault.ethpandaops.io/

**0xrpc_dev** 08:27
I know, but would like to know how much allocation is possible for us or could we contact with someone responsible?

**0xrpc_dev** 08:28
Because, think that short allocation of funds always have attracted some chinese speculators and hope I could help fixing it

**parithosh** 08:28
Well it depends on the usecase, how you are setting up your faucet, what your checks are and how popular it is. Maybe start small and we can increase it based on performance.

**0xrpc_dev** 08:31
Hope the allocation could solve the current issue with testnet faucets, thinking that I would write the faucet from scratch that could spread coins based on daily demand and with fixed daily overall spendings ( so it would be like 1 / n distribution of those who have requested ) so eventually the faucet wouldn't dry up quick nor need to establish some testnet bridges for fair distrubition, etc.

**0xrpc_dev** 08:31
But still it would depend on some advice by someone familiar with the matter and coins that my faucet could be allocated with though

**0xrpc_dev** 08:43
https://github.com/ethpandaops/fundingvault/issues/64 Done

**stefanbratanov** 14:25
https://github.com/ajsutton/slot-finder/pull/9 <@340345049063882753> wondering if you still support this and can merge/deploy?

**ajsutton** 14:41
Merged. Thank you.


### 2025-03-21

**abcoathup** 03:51
Testnet name needed for Sepolia replacement
https://ethereum-magicians.org/t/testnet-name-needed-for-sepolia-replacement/23221

**0xrpc_dev** 03:55
Suggesting PyongYang as I have heard Kim would host future devcons with his ETH 😂

**svenbl** 08:21
Anybody know who this is? It's been distributing hoodi Eth since yesterday, pushing up gasprices. https://hoodi.cloud.blockscout.com/address/0x1A90A8a4b4c96C5454BCE9CFdE7064bbEC6f85dE Wondering when it's done.

**pk910** 11:07
Yea, it's us 🙂 Distributing 10 ETH to ~9M addresses, so everyone that had some funds on holesky is getting a small drop on hoodi too.
It's about 190k transactions, with 50 transfers per tx. About 20 of them fit into a single block, so there's an average inclusion rate of 10 tx/block.
Will take about 2.6 days to clear up 🙂
Gasprice for those distribution txs is capped at 200 Gwei,  so it won't go higher than that.

**0xrpc_dev** 11:53
Hello, could I send you DM?


### 2025-03-22

**kboom_ro** 19:09
Holešky Pectra Incident Post-Mortem authored by  <@552133098075193354> and <@686695036733227017>
https://github.com/ethereum/pm/blob/master/Pectra%2Fholesky-postmortem.md


### 2025-03-24

**lucassaldanhaconsensys** 01:07
<@808969530608451584> our bootnodes are up now 🙂 https://github.com/eth-clients/hoodi/pull/10

**yperbasis** 12:02
Erigon v3.0.0 (https://erigon.tech/releasing-erigon-v3-0-0/) supports Hoodi


### 2025-03-26

**s1na** 17:28
anyone has EL peers to share on hoodi?

**jgm** 18:58
```
enode://ecbdd0a859c44067287963ed739e047140c52329f2876892f375e91e99e285c32f5f56943c3df605fe35b7c3113a366730994d0ba465883173f3aedbe028579b@3.38.213.47:64011
enode://49df6667cac407e5d131d6c600b45b0afeccf89b8af0b727f547ec6f9cffca537c851fa8b62dbb35d72fe3f93b678344e02c02c2a6b11c313381c39e12fc08f7@178.162.204.214:60598
enode://51fdefc893f45752d141a179f095ef52342fa801c9d9808716bd6d78123381d7a397d1ed30f02baa03b73d0f0c288e520622ca8c2c83f2cd78314da763343044@47.32.96.208:35260
enode://9ed532cedafda9b8395e9ee5620e54b13207bb72edfe6708c0758e29a1ab9b4ae7836f4aab6fb3978978f46030f3f697d5faf3b126276ca625f1e48cdb4c55ee@141.95.98.128:15761
enode://871c5a892c0fb40bfc1b6c696559d6b1bcbd02f60921b400b20e2629cf38d7d3aaafece97db3525bce37f2a9d7a31055e3e006eac5580e90a58f28adea384fc9@141.94.143.182:30303
enode://e70dc434ae34f6df8c653f0a3b9449ec9769478bf0ac351b1845db772a96a529c776c27d640042756754b4d2041229ad50c2c12e36cb100f6a8a58d1e886dcfc@23.111.184.82:30303
enode://30eab529d65a86a66d905c878ce9bdb55d1904a484d410310e6eeca8a2a2225461f86e58732e5e499061c9ddb80d1ec00e96ad6a5e596d42445d5f3752fb96ba@113.43.234.98:61487
enode://f4736654a0f9fb9e45db6d87eef524392cb576d4971e9f14a02dafd8191557dba648088f14eab0503bbc33559847bc027cd7ad0b4c3f1efa6245ab724110c623@193.35.50.208:47894
enode://2112dd3839dd752813d4df7f40936f06829fc54c0e051a93967c26e5f5d27d99d886b57b4ffcc3c475e930ec9e79c56ef1dbb7d86ca5ee83a9d2ccf36e5c240c@134.209.138.84:30303
enode://55f925e283d160b156ad7564476a6595c9d9d6b307f3ce73fa42dc5d81dae264a6aca7115898b86e7640fdb515887f2f0afe6953ed761ff3681b4668ac69d2d9@73.231.50.199:30303?discport=29415
enode://0f06ba68fbcb4c63205582c49e4ea318b2805986f1f2a796649fbb393c80e24f73748d4cb8a8a7769f3807a89193d965e5610ca56fccbc824c2b1981650f12d6@162.55.232.246:30303
enode://60203fcb3524e07c5df60a14ae1c9c5b24023ea5d47463dfae051d2c9f3219f309657537576090ca0ae641f73d419f53d8e8000d7a464319d4784acd7d2abc41@209.38.124.160:30303
enode://0533eb1233c9214039822c7bf17496c29ebcc477b89a85805a708d0cc270ad9e3fd1d184004e943a53160251cfda5aa4bf2f068c43120cb048775d919a0968a5@65.109.125.217:53096
enode://f2ca294acfbd6638a35dd219ec7e384cc8133cdd41a8a9e65a56a57a898fea8b79d14814f3cc184f17374b9b14052310087c16dfdb3525bf19fd187e326a0a48@91.99.30.108:30303
enode://6a88ab75521c6c28bcd1ff6e3fe96bc06c1c21deb10ee2c4d989570bca398e9e2526439c076bb226f86b88a3eb305cf66b2447130357d3590f77f7f75a0aad07@57.128.20.31:30303
enode://fd2760f45525b1e3a6d7d87e457f7f158540716da3755dcc4be6664d34ab50dea3a552414a60eb8787349faf45d68eb8081116aa42a6746fde616e5b6e934d82@202.137.165.13:47500
```


### 2025-03-28

**01ahmad** 15:43
hey all 🫡  thinking this is a negative ... tho is there already or are there plans to deploy certain (common) contracts like USDC on the `Hoodi` testnet? (looks like there was one on `Holesky`)

**01ahmad** 15:43
Definitely recognize that `Sepolia` is mainly meant for that kind of testing tho just curious


### 2025-04-01

**arik_g** 08:29
What is a reasonable way to get some (good amount of) hoodi eth for testing?

**parithosh** 08:42
https://github.com/ethpandaops/fundingvault/


### 2025-04-04

**calvix.** 08:33
Hello,  We `blox_staking/ssvlabs` switched our `sepolia` eth nodes and validators to a new infrastructure yesterday and since then we fail to get blocks from MEV https://boost-relay-sepolia.flashbots.net - the error from MEV relay is
```
time="2025-04-04T08:03:37.236Z" level=warning msg="failed to get payload from relay after retries" blockHash=0x9e37b660dad4b9a819c88791526b7913963ae612f5c8da206e3b643f66a271ae error="max retries exceeded: HTTP error response: 415" method=getPayload parentHash=0x45bdf2916e8569fa0d70b6d861b5cccdb6431a44c1e621e3ebb96ce9ce3e2326 parsedProposerContentType=application/octet-stream proposerAcceptContentTypes="application/octet-stream;q=1.0,application/json;q=0.9" proposerContentType=application/octet-stream proposerEthConsensusVersion=electra slot=7335018 slotUID=8802b49b-6b10-421d-af11-9e5b1b58d06e url="https://boost-relay-sepolia.flashbots.net/eth/v1/builder/blinded_blocks" userAgent="mev-boost/v1.9-rc3 Lighthouse/v7.0.0-beta.4-0486802" version=v1.9-rc3
``` 
the error `"max retries exceeded: HTTP error response: 415` looks like we hit some IP rate limit or something like that. Is there someone from flashbots who could help with this issue? It was working fine before.

We turned off MEV build blocks for now as it caused missed blocks.

**parithosh** 08:34
ill flag it in some other chat and in the meantime cc <@388610194608750595>

**metachris_** 09:27
thanks, looking into it

**joyvoister** 12:40
Hello Fellas, i wanna ask how to create precompile contract  like at Cancun hardfork and binding to genesis.json ? i use foundry but at geth i got ERROR like this : 

ERROR error="abi: attempting to unmarshall an empty string while arguments are expected"


### 2025-04-07

**holgerd77** 12:03
Hi everyone, I wanted to do some local `devnet-6` testing combining EthereumJS with lighthouse (took https://github.com/sigp/lighthouse/releases/tag/v7.0.0-beta.5) without usage of wrapper-tooling like Docker/Ansible/Kubernetes or the like.

Basically running this command:

```shell
lighthouse beacon_node \
  --datadir=./datadir \
  --testnet-dir=./network-config \
  --allow-insecure-genesis-sync \
  --execution-endpoint=http://localhost:8551 \
  --execution-jwt=/Users/USERNAME/Library/Ethereum/ethereumjs/jwtsecret \
  --boot-nodes=enr:-Iq4QGEKWSmZX2L5BxnnLyV1lqmgb-GxWXj-DUe50ILbXzMxTfL4YVHLOqRDrlQ9XmN-JUEt_qOqSjy023N4BWTCyi6GAZTMP2G2gmlkgnY0gmlwhLympd-Jc2VjcDI1NmsxoQJJ3h8aUO3GJHv-bdvHtsQZ2OEisutelYfGjXO4lSg8BYN1ZHCCIzI,MORE_NODES
```

with `network-config` being a reference to https://github.com/ethpandaops/pectra-devnets/tree/master/network-configs/devnet-6/metadata and bootnodes taken as a comma-separated list from https://github.com/ethpandaops/pectra-devnets/blob/master/network-configs/devnet-6/metadata/bootstrap_nodes.txt, EL <-> CL connection gets established.

I am now just **not getting peers** on the lighthouse side. Anyone ad-hoc spotting what I am doing wrong?
[attachment: grafik.png]

**barnabasbusa** 12:03
any reason you aren't using kurtosis?

**holgerd77** 12:04
I prefer to have direct control over everything, not totally against though. So where would I start then?

**holgerd77** 12:05
There isn't any Kurtosis reference here https://github.com/ethpandaops/pectra-devnets if I am not mistaken.

**barnabasbusa** 12:06
```yaml
participants:
  - el_type: ethereumjs
    el_image: ethpandaops/ethereumjs:master
    cl_type: lighthouse
    cl_image: sigp/lighthouse:v7.0.0-beta.5
network_params:
  network: pectra-devnet-6
checkpoint_sync_enabled: true
checkpoint_sync_url: https://checkpoint-sync.pectra-devnet-6.ethpandaops.io
```

**barnabasbusa** 12:07
you can just specify that you want to use pectra-devnet-6 as your network and it should get all the info from our repos

**barnabasbusa** 12:09
forgot that you need to enable checkpoint sync too. I'll probably set that as default for devnets

**holgerd77** 12:10
Can you give me a dummy-first-round-pointer? So I would roughly...
1. Install/setup/understand Kurtosis from https://github.com/kurtosis-tech/kurtosis
2. Clone https://github.com/ethpandaops/pectra-devnets (do I need to setup anything from there as well?) and then...
3. Run some Kurtosis command against some file from the `pectra-devnets` repo?

Is this roughly correct?

**barnabasbusa** 12:11
Step1: install kt: https://docs.kurtosis.com/install
Step2: Save the file under file.yaml
Step3: `kurtosis run github.com/ethpandaops/ethereum-package --args-file file.yaml --image-download always`

**barnabasbusa** 12:12
no need to clone anything, just have that above mentioned yaml file saved locally so you can reference it

**holgerd77** 12:12
What is "the file" from step 2?

**barnabasbusa** 12:12
and you can also use your local branch if you build a docker image locally

**barnabasbusa** 12:12
this is file.yaml

**holgerd77** 12:13
Ah, so that's self-contained? No extract from some `pectra-devnets` file?

**barnabasbusa** 12:13
its done automatically 😄

**barnabasbusa** 12:13
it fetches all the network params and bootnode info automagically

**holgerd77** 12:13
Ok, I guess I might be able to do that! Thanks a lot! 🙏 🙂

**barnabasbusa** 12:13
👍


### 2025-04-08

**jgm** 15:53
FYI the batch validator depositor contract has been audited (thanks to the Ethereum Foundation for sponsoring the audit), available at https://dedaub.com/audits/ethereum-foundation/ef-batch-validator-depositor-april-02-2025/

A new version of the contract post-audit has been deployed to hoodi and mainnet, the addresses of the contract for these networks can be found at https://github.com/attestantio/batch-validator-depositor


### 2025-04-10

**yaxir137** 15:47
Hi all

**yaxir137** 15:47
i already have a private proof of stake testnet running on the network, but i need Cancun upgrade on the network

how can i do that without resetting and destroying the network?


### 2025-04-11

**siladu** 03:39
Is this the best channel to talk about making changes to some Ephemery config?
In particular, I'm looking for the source of https://ephemery.dev/latest/metadata/besu.json


### 2025-04-13

**pk910** 21:27
the genesis is generated here: https://github.com/ephemery-testnet/ephemery-genesis
but in behind it's using the ethereum-genesis-generator as used for kurtosis testnets.
there is a branch for it: https://github.com/ethpandaops/ethereum-genesis-generator/tree/ephemery-genesis 

what changes do you want to make?


### 2025-04-14

**siladu** 00:25
Would like to add the discovery/bootnodes config block to besu.json as per the other testnets https://github.com/eth-clients/hoodi/blob/7f71638afc431675c19b9e306998b9d4925b7cec/metadata/besu.json#L34-L42
That would mean we could download the latest besu.json and launch without further bootnode configuration.

**pk910** 01:05
oh yea, I see 🙂 I think the right place for this is in the scripts of the ephemery-genesis repository.

**pk910** 01:19
I can take care of it, so it gonna be added in the next iteration


### 2025-04-16

**_kernelkennethg** 11:24
Hi i am trying to to test eip 7702

**_kernelkennethg** 11:26
[attachment: message.txt]

**_kernelkennethg** 11:27
These are the logs an error messages, i am unsure why is the transaction fee so outragiously high:
```
Error: server response 500 Internal Server Error (request={  }, response={  }, error=null, info={ "requestUrl": "https://rpc.hoodi.ethpandaops.io", "responseBody": "{\"jsonrpc\":\"2.0\",\"id\":9,\"error\":{\"code\":-32603,\"message\":\"tx fee (232414291402.86 ether) exceeds the configured cap (1.00 ether)\"}}", "responseStatus": "500 Internal Server Error" }, code=SERVER_ERROR, version=6.13.5)
    at makeError (/Users/zhenhaowu/code/chainup/test-js/node_modules/ethers/lib.commonjs/utils/errors.js:129:21)
    at assert (/Users/zhenhaowu/code/chainup/test-js/node_modules/ethers/lib.commonjs/utils/errors.js:149:15)
    at FetchResponse.assertOk (/Users/zhenhaowu/code/chainup/test-js/node_modules/ethers/lib.commonjs/utils/fetch.js:839:32)
    at JsonRpcProvider._send (/Users/zhenhaowu/code/chainup/test-js/node_modules/ethers/lib.commonjs/providers/provider-jsonrpc.js:898:18)
    at process.processTicksAndRejections (node:internal/process/task_queues:95:5)
    at async /Users/zhenhaowu/code/chainup/test-js/node_modules/ethers/lib.commonjs/providers/provider-jsonrpc.js:281:40 {
  code: 'SERVER_ERROR',
  request: FetchRequest {},
  response: FetchResponse {},
  error: undefined,
  info: {
    requestUrl: 'https://rpc.hoodi.ethpandaops.io',
    responseBody: '{"jsonrpc":"2.0","id":9,"error":{"code":-32603,"message":"tx fee (232414291402.86 ether) exceeds the configured cap (1.00 ether)"}}',
    responseStatus: '500 Internal Server Error'
  },
  shortMessage: 'server response 500 Internal Server Error'
}
```

**_kernelkennethg** 11:28
i see ok thank you

**_kernelkennethg** 11:37
is this even legitimate ?
[attachment: image.png]

**mariusvanderwijden** 11:39
Probably not, where is this "moderator" from?

**_kernelkennethg** 11:43
there was a support person before this message ..

**_kernelkennethg** 11:43
phew .. left the server .. the question sounded weird and i left lol

**jgm** 11:51
That usually means that your tx is invalid somehow. You can look at https://github.com/wealdtech/ethereal for an example of generating these transactions (or just use it to generate the txs if you prefer).

**_kernelkennethg** 12:34
is there a genesis file and configuration for prague that i could start geth locally ? so that i could debug the issue locally ?

**_kernelkennethg** 12:51
Hi i looked at the repo, i could see how it creates the signed transaction by receiving the txn data ... but i can't see how it actually builds the transaction lol .. i feel that it is doing much like what im doing in my js codes. Do let me know if i overlooked any files .. ty >. <

**jgm** 13:02
It's the code starting at https://github.com/wealdtech/ethereal/blob/b8246ba0365ebf1415a48f92c8c875ffa7bcedda/cmd/validator/common.go#L185

(You may be better off continuing the conversation in the ethstaker discord https://discord.gg/ethstaker as this discord is for R&D of the protocol.)


### 2025-04-17

**_kernelkennethg** 07:42
0xdd1674b7d3332f8e8e2083cbdc9aa986403c88bb463e2265e8d2cee6333967f1 << my txn on hoodi

**_kernelkennethg** 07:42
i found the errors in my script, i needed to make more of the variables hex, but forgot to include the "0x" in front ...

**_kernelkennethg** 09:01
Hi,

I've deployed a smart contract and i've successfully made a type 0x04 transaction with my script, but when i tried to transfered to the wallet address with the code, wallet A, it does not trigger the smart contract ... here is my script:

**_kernelkennethg** 09:02
This is the deployed smart contract with contract address: "0x2c572EdfF0C28d9ccAce104d2DB104319a0008C2"
```
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract DelegateContract {
    function transferETH(address payable recipient, uint256 amount) public {
        require(address(this).balance >= amount, "Insufficient balance");
        recipient.transfer(amount);
    }
}
```

**_kernelkennethg** 09:04
Here you can see the multiple failed attempts:
https://hoodi.etherscan.io/address/0x3b98517FC209671AeA5d22a58e068f5a7Eab03A8
I also tried to directly send a transaction to the smart contract. But of course it fails the smart contract hash no balance and does not have any payable function .
https://hoodi.etherscan.io/address/0x2c572edff0c28d9ccace104d2db104319a0008c2

**_kernelkennethg** 09:50
This is the test setCodeTx script
[attachment: message.txt]

**pk910** 09:59
Your authorizations have a too low nonce.

Let's take this one:
https://hoodi.etherscan.io/tx/0x2cc3443005219277098374b0ce77b7c6a6a1e06b1084721b77ea87bc780d3e00#authorizationlist

The TX has nonce 25 and the code authorization has nonce 25 too.
Both operations (tx & authorization) require their own nonce and increase it by 1 after processing.

To make that work, you need to increase the nonce of your authorization by one.
So the tx has nonce 25 and the authorization nonce 26. 
You wallet's nonce is increased by 2 at the end.

Right now your authorizations are ignored because the nonce is too low

**_kernelkennethg** 10:25
Thank you ! <@808969530608451584> . Really appreciate the warm response. T_T

that made alot of sense. So i tried on sepholia this time so that i could actually make use of tenderly to view the transaction.

i've updated my tuple creation function:
```
async function createAuthTuple(wallet, chainId, contractAddress, nonce) {
    let authNonce = nonce + 1; // Increment nonce by 1 for the next transaction
    const chainIdHex = "0x" + chainId.toString(16);
    const nonceHex = "0x" + authNonce.toString(16);
    const addressHex = contractAddress; // Should already be a hex string like "0x..."

    // Step 1: RLP encode [chain_id, address, nonce]
    const rlpEncoded = RLP.encode([chainIdHex, addressHex, nonceHex]);

    // Step 2: Prepend MAGIC (0x05)
    const magic = Buffer.from('05', 'hex');
    const messageBuffer = Buffer.concat([magic, rlpEncoded]);

    // Step 3: Hash to get the message
    const message = ethers.keccak256(messageBuffer);

    // Step 4: Sign the message
    const signature = await wallet.signMessage(ethers.getBytes(message));
    const sig = ethers.Signature.from(signature);
    const yParity = sig.v - 27; // Converts v to 0 or 1

    // Step 5: Return the tuple
    return [
        chainIdHex,
        addressHex,
        nonceHex,
        yParity,
        sig.r,
        sig.s
    ];
}
```

This is the transaction hash for tx2: `0xe83c5c931d6454d7060b0d8ee4bc3582bf303a6c3d978ca668166fcdb49aa8fe` on sepolia
it should trigger a transfer that would send 0.1 eth to 0x6aE2F56C057e31a18224DBc6Ae32B0a5FBeDFCB0

**_kernelkennethg** 10:26
[attachment: image.png]

**_kernelkennethg** 10:26
good thing now is that i can see the trasferETH function being called ..

**_kernelkennethg** 10:27
but the state did not change for the wallet address `0x6aE2F56C057e31a18224DBc6Ae32B0a5FBeDFCB0`
[attachment: image.png]

**_kernelkennethg** 10:27
it should trigger a transfer from Wallet A `0x3b98517FC209671AeA5d22a58e068f5a7Eab03A8`(context of the smart contract) to Wallet B (`0x6aE2F56C057e31a18224DBc6Ae32B0a5FBeDFCB0`).. if i understood correctly ..

**pk910** 10:34
I think your authorization still didn't get applied. Etherscan should show the delegation address on the wallet overview when set:
https://hoodi.etherscan.io/address/0x9f53917b21852c66dfc572c4807c90bfc39351ec  (see the delegated addresss entry under more info)

**_kernelkennethg** 10:36
i transacted on sepholia

**_kernelkennethg** 10:36
let me try hoodi..

**_kernelkennethg** 10:38
you are right ! there's no delegated address ! in wallet A `0x3b98517FC209671AeA5d22a58e068f5a7Eab03A8`

**_kernelkennethg** 10:42
https://hoodi.etherscan.io/tx/0x95a5fc2508aa9580ba5072e579483f50e89cfa3a4bb22a6dbe6641a09ae4423a#authorizationlist

but the nonce for the authList is correct now ... its + 1 of the transaction nonce.
[attachment: image.png]

**pk910** 10:55
hmm, it looks all right 🤔

**pk910** 10:58
I think there's something bad with the signature.. Everything else looks good

**pk910** 11:14
how does your `messageBuffer` look like before hashing?
can you print it for comparison? 🙂

**pk910** 11:22
oh,  I think `ethers.signMessage` is not a low level signer. 
That function does a lot more, it generates a EIP-191 signed message signature.

**_kernelkennethg** 11:34
YOU'RE RIGHT !!!! WOO HOOO !!!

**_kernelkennethg** 11:34
https://hoodi.etherscan.io/address/0x3b98517FC209671AeA5d22a58e068f5a7Eab03A8

**_kernelkennethg** 11:34
```
async function createAuthTuple(wallet, chainId, contractAddress, nonce) {
    let authNonce = nonce + 1; // Increment nonce by 1 for the next transaction
    const chainIdHex = "0x" + chainId.toString(16);
    const nonceHex = "0x" + authNonce.toString(16);
    const addressHex = contractAddress; // Should already be a hex string like "0x..."

    // Step 1: RLP encode [chain_id, address, nonce]
    const rlpEncoded = RLP.encode([chainIdHex, addressHex, nonceHex]);

    // Step 2: Prepend MAGIC (0x05)
    const magic = Buffer.from('05', 'hex');
    const messageBuffer = Buffer.concat([magic, rlpEncoded]);

    // Step 3: Hash to get the message
    const message = ethers.keccak256(messageBuffer);

    // Step 4: Sign the message
    const walletSigningKey = new ethers.SigningKey(wallet.privateKey);
    const authSignature = walletSigningKey.sign(ethers.getBytes(message));
    // const signature = await wallet.signMessage(ethers.getBytes(message));
    const sig = ethers.Signature.from(authSignature);
    const yParity = sig.v - 27; // Converts v to 0 or 1

    // Step 5: Return the tuple
    return [
        chainIdHex,
        addressHex,
        nonceHex,
        yParity,
        sig.r,
        sig.s
    ];
}
```

**_kernelkennethg** 11:34
updated authTuple function ! used the primitive sign function .

**_kernelkennethg** 11:35
<@808969530608451584> thank you 3000


### 2025-04-18

**kriswstaked_44705** 20:24
according to this page the last deposit recognized on the hoodi beaconchain is 22 days ago: https://hoodi.beaconcha.in/validators/deposits
is that right? is the hoodi activation queue that long? it doesn't appear to be progressing, at least according to beaconcha.in

**parithosh** 20:50
https://dora.hoodi.ethpandaops.io/validators?f&f.status=active_ongoing&c=50&p=22153&c=50

seems like a bug in the explorer and not the chain. The validator activation seems to work as expected

**kriswstaked_44705** 20:57
agreed, thanks


### 2025-05-01

**terencechain** 22:22
Are we seeing any issues with the Hoodi boot nodes or peer connectivity? Our team has been having trouble connecting to peers on Hoodi lately. We’ve even updated to the latest boot node list, but it's still been really difficult


### 2025-05-02

**parithosh** 07:03
hmm, is the issue still persisting? we had to resync some of the bootnodes. But they have like ~300-500 peers now, so that looked fine?

**nishant0** 09:49
Hoodi Bootnodes


### 2025-05-08

**bez625** 12:42
<@199561711278227457>  I'm not sure if anyone has raised this yet, but we're seeing slow responses from `rpc.hoodi.ethpandaops.io`. We were only using it for metamask and that was being slow.

**barnabasbusa** 12:46
gonna bump it to have some more rss

**barnabasbusa** 12:50
our rpc endpoints aren't meant to be used as prod btw

**barnabasbusa** 12:50
its just meant to be a temp solution while other rpc providers get their endpoints up.

**barnabasbusa** 12:50
kinda like a bootstrapper

**bez625** 12:51
We were just adding the network to metamask via the https://hoodi.ethpandaops.io/ page.

**barnabasbusa** 12:51
yeah

**barnabasbusa** 12:52
are there any other rpcs online already?

**barnabasbusa** 12:52
Happy to change the default url

**bez625** 12:53
Chainstack announced a new hoodi rpc in the `Hoodi genesis validators` TG chat this morning

**bez625** 12:53
https://docs.chainstack.com/changelog/chainstack-updates-may-7-2025

**barnabasbusa** 12:54
Thats not public afaik?

**bez625** 12:57
Ah fair enough! Then no i dont know any stable rpcs for hoodi.


### 2025-05-09

**samcm** 06:10
https://github.com/eth-clients/checkpoint-sync-endpoints/pull/54

**samcm** 06:10
Looking for an approval or two on this one, just adding all the hoodi checkpoint sync endpoints 🙏

**gabrocheleau** 14:45
Seconding that the RPC seems to be down:
[attachment: image.png]

**parithosh** 14:50
we're looking into it

**barnabasbusa** 15:31
can you check again please?

**barnabasbusa** 15:31
We have had some issues here and there, and looked a bit deeper in today

**barnabasbusa** 15:31
Should be somewhat stable now hopefully

**gabrocheleau** 15:40
Still can't seem to be able to fetch chainID and balance through the wallet. Tried metamask and rabby

**gabrocheleau** 15:41
It works when I query things manually though

**gabrocheleau** 16:14
It works now! Slow but functional.

**gabrocheleau** 16:14
Thanks for quick action <@199561711278227457>  & <@412614104222531604>

**barnabasbusa** 17:34
🥲


### 2025-05-29

**atkinsonholly** 13:37
Hi everyone, I've been working on adding native ephemery testnet support to clients, here's my update for Prysm 
Issue => https://github.com/OffchainLabs/prysm/issues/15357
And here's the linked PR to add the ephemery network flag => https://github.com/OffchainLabs/prysm/pull/15358


### 2025-06-03

**0xsilencio** 10:20
Hi.
We run a large amount of mainnet validators. 
We need to run a Hoodi validator so that we can test validator integrations with Lido's v3 stVaults.
Who can I speak with about obtaining a validator-amount of Hoodi ETH.
Thanks!

**barnabasbusa** 10:20
https://github.com/ethpandaops/fundingvault/blob/master/README.md

**philip005921** 10:24
Any progress yet? <@865415025098752000>

**0xsilencio** 10:24
Thanks. That says Holesky and Sepolia are supported. Is Hoodi?

**barnabasbusa** 10:24
also hoodi

**0xsilencio** 10:24
Thanks :)

**barnabasbusa** 10:26
fixed the readme thanks

**0xsilencio** 10:27
ty


### 2025-06-04

**0xsilencio** 12:21
https://github.com/ethpandaops/fundingvault/issues/97


### 2025-06-13

**milos88** 05:36
<@917769600542851102> replying to your message https://discord.com/channels/595666850260713488/692062809701482577/1382911652126523464

See the discussion above, tldr: https://github.com/ethpandaops/fundingvault/blob/master/README.md

**milo.yang** 06:15
Thanks


### 2025-06-17

**lightclient** 10:56
kind of random question, but have people considered that when sepolia is "retired" it is probably valuable to have another chain with some "PoW" component so it is as similar to Mainnet as possible?

**parithosh** 19:44
We can, but its gonna be very very annoying to set it up and we should be sure we need it + test it ahead of time + clients still have the merge/pow mining codebases working


### 2025-06-23

**prestonvanloon** 11:59
What is the value in testing pre-merge network? On Prysm, we are discussing removing some code specific to block production and other validator actions in older forks. Block processing is still maintained for all forks

**lightclient** 12:08
testing the pre-merge history expiry / retreival systems was the main thing that came to mind

**__flcl** 12:11
We need to be able at most to re-execute pre-merge blocks. Consensus and production does not seem useful.


### 2025-07-08

**bitz0099** 08:53
Hi,
We are an organization that actively develops applications on the Ethereum blockchain and extensively test our contracts and dApps on the Sepolia testnet. We’re looking for a way to acquire Sepolia ETH in bulk to support our ongoing development and testing efforts. Any assistance or guidance on this would be greatly appreciated.

Thank you!


### 2025-07-09

**.piersy** 13:50
Hi there, does anyone know anything about why Holesky stopped finalizing about 1hr ago?

**parithosh** 14:03
A couple of operators were updating and it happened at the same-ish time and it took the participation rate down. It should be done now and finalizing. We also found a few nodes down on our end, we're fixing it now and it should improve the participation rate some more.

**bitz0099** 20:58
Hey guys, can you help me to fast-track this process . It would be really helpful 🙏 
https://github.com/ethpandaops/fundingvault/issues/103


### 2025-07-11

**bitz0099** 18:59
Guys any leads <@199561711278227457>

**bitz0099** 19:00
<@412614104222531604>

**barnabasbusa** 21:04
approved

**bitz0099** 21:27
Thank you so much.  🙏

**bitz0099** 21:38
appreciated


### 2025-07-26

**mostwanted4299** 11:54
Hi, can someone send me 0.01 Sepolia ETH for testing ? My address is: 
0xd4f0eE09598Da790FF085e076888feFf2F7d88cc

**mostwanted4299** 20:17
<@199561711278227457>

**mostwanted4299** 20:17
<@412614104222531604>


### 2025-07-27

**barnabasbusa** 04:21
https://sepolia-faucet.pk910.de/

**mostwanted4299** 12:31
Corse of Geo I can’t use this crane 🏗️


### 2025-07-29

**mostwanted4299** 10:07
<@412614104222531604>

**parithosh** 10:14
sent 0.01


### 2025-08-04

**pipsqueecs** 17:03
Hi, I just realized I still have 2 validator clients attesting for holesky. Should I leave them up or take them down?

**parithosh** 17:35
it'd be great if you can submit an exit and then leave them on till they process, or if the wait is too long for you - then feel free to take it down

**pipsqueecs** 22:57
They've actually already been marked to exit automatically by the network back when the Pectra incident happened. I kept them up running as part of the effort to get back finalization and kinda forgot about them. I don't mind keeping them up. It's just the teku client, not even the node since many of us couldn't get our nodes to sync after restart. Would you happen to know where to check to see when they'll exit? http://holesky.beaconcha.in/ doesn't seem to load.


### 2025-08-05

**parithosh** 07:30
Oh you're right!  I dont think there's an alternate UI right now, cc <@97774605351010304>

**pk910** 10:53
explorer fixed 🙂


### 2025-08-06

**pipsqueecs** 03:32
Haha, 2 validators will exit at epoch 203000 or so... feels like a year from now? 1724058 is closer at 157324.

**parithosh** 06:25
If it’s just two validators, then please feel free to take them offline


### 2025-08-08

**mr1anders0n** 02:49
Yes


### 2025-08-25

**nimbuu** 05:40
if i am running a ethererum staking infra on kubernetes, do i have to use nodeport?? for the validators, i am running geth with lighthouse beacon node with cluster ip and logs indicate its all okay


### 2025-08-26

**builder_benny** 17:00
Could someone confirm that the plan remains to sunset Holesky on September 30th?

**parithosh** 17:13
Yes, that is still the plan. Ill make sure there's another post about it.

**builder_benny** 20:15
Thanks, Parithosh!


### 2025-08-29

**yorickdowne** 02:13
It’s just about Q4 ‘25, and that means Sepolia replacement would be launched MoreSoonerish if still keeping to the 4+1 schedule.

Is that still the plan, <@199561711278227457> ? And more importantly, is there a name?

Original lifecycle thread: <https://ethereum-magicians.org/t/proposal-predictable-ethereum-testnet-lifecycle/11575>

**yorickdowne** 02:14
This interacts in interesting ways with Fusaka. I don’t think giving clients the task to support another testnet pre-Fusaka is reasonable, so this’d launch post-Fusaka - right when everyone needs a holiday break.

**yorickdowne** 02:19
There is also the option to not do that - pros and cons. Pro, dApps don’t need to redeploy; con, they don’t exercise their ability to do so. And - is Ethereum responsible for forcing them to?

**abcoathup** 03:28
Naming suggestions (haven't done a poll yet): https://ethereum-magicians.org/t/testnet-name-needed-for-sepolia-replacement/23221

**parithosh** 07:41
Its still under discussion and we haven't brought it up on ACD yet - but the team is internally leaning on not doing so this year. We just had a lot of testnet chaos earlier this year with Holesky/Hoodi that triggered a lot of re-deployments + the the interactions with fusaka timelines. We also got feedback from dapps/etc that they'd like testnets to churn less frequently - and I can see them changing 2x deployments in under a year as a lot of churn. Similar issues with documentation and tooling, we're yet to see full coverage for Hoodi. 

So the proposal we're considering is to start up a new testnet maybe Q2' 26, giving us some respite from testnet churn. But this is still pending discussion on ACD of course.

**yorickdowne** 07:42
Makes a lot of sense


### 2025-09-24

**cyberpigeon_** 09:43
Hey guys, wanna run a devnet to test fusaka ELs, any worked  yaml config file for ethereum-package ? seems devnet-3 and devnet-5 config file is not working know

**qu0b** 10:10
what issues do you have when trying to run devnet-3 (which is currently still running and should work)? 
Devnet-5 is already turned off, devnet-6 will soon be turned on

**cyberpigeon_** 10:21
Caused by: Unexpected error occurred starting service 'cl-1-lighthouse-geth'
  Caused by: An error occurred waiting for all TCP and UDP ports to be open for service 'cl-1-lighthouse-geth' with private IP '172.16.0.17'; this is usually due to a misconfiguration in the service itself, so here are the logs:
  == SERVICE 'cl-1-lighthouse-geth' LOGS ===================================
  error: unexpected argument '--supernode' found


### 2025-10-05

**yorickdowne** 13:38
Hoodi Nethermind might have had an issue. Around epoch 45412 target vote went down.

From a genesis chat. Says head but I see target.

“
Something Blew up on Hoodi ~ 5 hours ago? My Nethermind client blew up and at least 1 other in support. https://dora.hoodi.ethpandaops.io/epochs?epoch=45458&count=50 shows head vote dropping from > 95% to under 80% at that point.”

**handelaar2** 17:48
Indeed. Slot 1453184.....BOOM (running Prysm+Nethermind)
[attachment: 2025-10-05_Hoodi.txt]

**handelaar2** 18:00
Nethermind log:
[attachment: 2025-10-05_Hoodi_nethermind.txt]


### 2025-10-06

**parithosh** 07:58
From ben: 

We have a patch for this on branch nethermindeth/nethermind:release-1.34.1-rc needs resync; we are still testing and will make official release when is confirmed

**handelaar2** 08:08
Can this also happen on mainnet? Which Nethermind release is safe on mainnet?

**parithosh** 08:18
Cc <@&652918665943056397>

**marekm3498** 08:37
<@219523277163331586> Please give us some time. We are still investigating the root cause, and in the meantime, we are implementing automatic recovery from this situation. 

For now, I recommend sticking with the version you are currently using on mainnet. We will keep you posted

**lukaszrozmej** 10:25
The answer is yes, but it is not very likely (we had the code with the issue for few months now). Preparix hotfix release.

**lukaszrozmej** 10:26
Reason: Optimizing code batching to db in separate thread - optimization from perfnet - rare occasion it might not be saved correctly

**marekm3498** 10:42
<@219523277163331586> we will release the fix very soon (we are preparing now), and this will be recommended for production nodes

Besides the fix, we have developed an automatic process for this situation (in case a similar bug were to occur). However, since it happened on the testnet, we prefer not to rush the release with recovery.

**handelaar2** 10:57
<@628018527470616606> <@758579010027782144> Thanks for the info. Good to hear that you also do parallel work to avoid getting stuck in the future. 🙏

**lukaszrozmej** 14:05
Release is out: https://github.com/NethermindEth/nethermind/releases/tag/1.34.1
Needs resync


### 2025-10-13

**rocknet** 18:10
Hi there.  I've seen several Holesky deprecation timelines ('two weeks post-Fusaka fork', 'October 17', 'by the end of the month').  Two weeks post-Fusaka implies morning of 15 October, right?  Wondering if we'll get more specific, or just assume people will turn off their nodes starting Wednesday and when it dies, it dies?

**parithosh** 18:39
Yeah i think we should have clarified a bit better, two weeks after BPO2 would be ideal. But as long as the bpo2 is done and successful then it doesnt strictly matter if the network is around or not.

If there’s big validators turning off, let us know beforehand!

**rocknet** 18:40
I'm a genesis validator, and coordinating the rest of Rocket Pool genesis validators.  Just want to put out the best info to that group.


### 2025-10-23

**merklefruit** 09:55
Hi all, does anyone know where i can get some Hoodi ETH, beyond small amounts available on public faucets?
I need a good amount as i keep running out of it for a rollup testnet. thanks

**tmiychao** 21:48
Ephemery started its latest iteration today with Fusaka activated!


### 2025-10-25

**doodle_dev** 15:33
hey guys i have raised request for testnet tokens 

https://github.com/ethpandaops/fundingvault/issues/121

<@808969530608451584> <@412614104222531604>


### 2025-10-26

**doodle_dev** 11:44
<@&1416139337179074590> can anyone process this

**parithosh** 12:02
please give us atleast a few working days to process it. raising a request on a saturday evening and pinging multiple times on the weekend isn't great etiquette.


### 2025-10-27

**selfuryon** 11:06
Hey! We (P2P.org) shutdown our Holesky infra (we announced that in the TG Chat last week, so duplicate that here too) today

**gwenall** 11:06
Hello,
As it’s now over two weeks since the Holesky BPO2, we ( Kiln - http://kiln.fi ) plan to shut down our Holesky infrastructure.
This will result in 92,656 validators going offline.
Are there any counter-indications or precautions we should be aware of before proceeding in the next couple of hours?

**barnabasbusa** 12:21
Final reminder that Holesky is going off this week. Please migrate all your activities away from Holesky as soon as possible, if you haven't done it already


### 2025-10-29

**yokem55** 00:00
I'm seeing a string of handful of bad blocks proposed by Reth on Hoodi. I'm seeing this on slots 1623386, 1623414, 1623436, 1623530. I don't think anything else is accepting these blocks as dora reports them as missed blocks.
Lodestar logs looks as follows -

**yokem55** 00:00
```
Oct 28 23:27:13 hoodi-host nvm-exec[250939]: Oct-28 23:27:13.416[execution]        warn: Execution client is syncing oldState=SYNCED, newState=SYNCING
Oct 28 23:27:13 hoodi-host nvm-exec[250939]: Oct-28 23:27:13.435[network]         error: Error processing block slot=1623386, peer=16Uiu2HAm1NKTFtHgEXUwSNPUTeEpNhQp1s997ddBr5Ymr8kyGBK4, blockRoot=0xf281…799a, code=BLOCK_ERROR_EXECUTION_ERROR, execStatus=INVALID, errorMessage=mismatched block state root: got 0x9f5d614fc4e51e1c4fe5fa48f1c86fb40357bdf7e0fb71fccc79be5778d1d8d5, expected 0xe60e5814ec6f987d586da57d3454c6b98f6a6d33234f81bd2d7c22b1e660e332
Oct 28 23:27:13 hoodi-host nvm-exec[250939]: Error: BLOCK_ERROR_EXECUTION_ERROR
Oct 28 23:27:13 hoodi-host nvm-exec[250939]:     at verifyBlockExecutionPayload (file:///home/lodestar/lodestar/packages/beacon-node/src/chain/blocks/verifyBlocksExecutionPayloads.ts:337:25)
Oct 28 23:27:13 hoodi-host nvm-exec[250939]:     at processTicksAndRejections (node:internal/process/task_queues:105:5)
Oct 28 23:27:13 hoodi-host nvm-exec[250939]:     at verifyBlocksExecutionPayload (file:///home/lodestar/lodestar/packages/beacon-node/src/chain/blocks/verifyBlocksExecutionPayloads.ts:157:28)
Oct 28 23:27:13 hoodi-host nvm-exec[250939]:     at async Promise.all (index 0)
Oct 28 23:27:13 hoodi-host nvm-exec[250939]:     at BeaconChain.verifyBlocksInEpoch (file:///home/lodestar/lodestar/packages/beacon-node/src/chain/blocks/verifyBlock.ts:101:9)
Oct 28 23:27:13 hoodi-host nvm-exec[250939]:     at BeaconChain.processBlocks (file:///home/lodestar/lodestar/packages/beacon-node/src/chain/blocks/index.ts:76:7)
Oct 28 23:27:13 hoodi-host nvm-exec[250939]:     at JobItemQueue.runJob (file:///home/lodestar/lodestar/packages/beacon-node/src/util/queue/itemQueue.ts:102:22)
```

**pawandhananjay** 00:24
We saw this on our infra too. Our reth 1.8.2 node rejected the payload as well, so doesn't seem like an issue in the latest reth release

**yokem55** 14:19
Looks like the reth folks were already on it. They had a problem on the block building side of things and fixed in 1.8.3


### 2025-10-30

**cortze** 10:02
Hey there, I've been trying to upgrade Hermes (a Libp2p and GossipSub Tracer) to support Fulu, and I've been experiencing connectivity issues when testing the changes in Hoodi.

I've seen some Prysm nodes sending GoodBye messages with the error codes: `fault/error` and `client banned this node`, and some Lighthouse nodes sending `peer score too low`
After some debugging, the issue seems to be related to invalid messages being forwarded around. Please note that Hermes doesn't do any message validation at the GossipSub level, so we would also forward them back, but this also means that nodes originated them  

I've done some debugging at a local Prysm node, and I can see that there were indeed messages that failed the validation, which does indeed point towards the hypothesis I just mentioned.

Has anyone experienced similar levels of invalid messages or similar errors being reported?

I'm only aware of this Issue at Prysm -> https://github.com/OffchainLabs/prysm/issues/15952

CC: <@531934490826768418>
[attachment: image.png]

**radekkapka** 19:52
Ever since Fulu kicking off on Hoodi, sync committee participation has dropped by a few % - before the fork it was almost always >95% and now it reaches 95% only about half of the time

**radekkapka** 19:53
You can compare e.g. https://light-hoodi.beaconcha.in/slots?s=1636696&c=50 vs https://light-hoodi.beaconcha.in/slots?s=1536666&c=50

**radekkapka** 19:55
Current participation is better than during the first three epochs of Fulu though where 95% is very hard to find
- https://light-hoodi.beaconcha.in/epoch/50688
- https://light-hoodi.beaconcha.in/epoch/50689
- https://light-hoodi.beaconcha.in/epoch/50690

**radekkapka** 19:56
Maybe it's just non-updated nodes?


### 2025-11-06

**handelaar2** 11:15
Anyone else seeing this on Hoodi?
[attachment: 2025-11-06_12-14-11.png]

**parithosh** 11:24
Yes, the nethermind team is investigating it.

**cortze** 11:48
Any idea of how big the DB is currently in Hoodi?

**parithosh** 12:06
https://ethpandaops.io/data/snapshots/?snapshot-network=hoodi

~50GB


### 2025-11-21

**0xfornax** 02:06
Not sure where would be the best place to post this but Ephemery is into epoch 64 and no finalization so far
[attachment: image.png]

**pk910** 02:37
should be fixed in a moment,  thx for the ping 🙂
I think noone watched the reset today as most operators are traveling (devconnect)


### 2025-12-09

**alanbtc_eth** 08:49
https://checkpoint-sync.sepolia.ethpandaops.io/ seems to be down

**alanbtc_eth** 08:50
<@&1416139337179074590>

**alanbtc_eth** 08:51
WARN[12-09|08:51:11.538] [Checkpoint Sync] Failed to fetch beacon state uri=https://checkpoint-sync.sepolia.ethpandaops.io/eth/v2/debug/beacon/states/finalized err="checkpoint sync failed, bad status code 500"

**alanbtc_eth** 08:56
Resolved ✅


### 2025-12-26

**sambhavjain6766** 21:04
getting this error 
There was an error executing Starlark code 
An error occurred executing instruction (number 20) at github.com/ethpandaops/ethereum-package/src/prelaunch_data_generator/el_cl_genesis/el_cl_genesis_generator.star[70:26]:
  run_sh(name="run-generate-genesis", run="cp /opt/values.env /config/values.env && ./entrypoint.sh all && mkdir /network-configs && mv /data/metadata/* /network-configs/ && mv /data/parsed /network-configs/parsed", image="ethpandaops/ethereum-genesis-generator:5.2.2", files={"/opt": "genesis-el-cl-env-file"}, store=[StoreSpec(src="/network-configs/", name="el_cl_genesis_data"), StoreSpec(src="/network-configs/genesis_validators_root.txt", name="genesis_validators_root")], wait=None, node_selectors={}, tolerations=[], description="Creating genesis")
  Caused by: Run sh returned exit code '1' that is not part of the acceptable status codes '[0]', with output:
    "cp: cannot stat '/opt/values.env': No such file or directory\n"

Error encountered running Starlark code.

while trying to run https://github.com/ethpandaops/ethereum-package 
tried changing to older version / diff examples 
didn't work


### 2025-12-27

**sambhavjain6766** 15:02
Resolved nw


### 2026-01-08

**emilijus9709** 20:09
Does anyone have the old Olympic testnet blockchain history? How can I get it?


### 2026-01-29

**tersec** 09:32
what's going on with Hoodi?
[attachment: 2026-01-29T0931032244290200000.png]

**parithosh** 09:40
seems fine to me? https://dora.hoodi.ethpandaops.io/

**parithosh** 09:40
likely an explorer issue

**tersec** 09:43
ok, but that's also a dora

**tersec** 09:43
they're both doras

**parithosh** 09:43
connected to different backend nodes though

**parithosh** 09:43
so different datasource

**pk910** 13:45
That's a rare edge case.  Dora calculated the proposer duties wrong, and the last state request failed or timed out, so it didn't have the proposer lookahead from state..
It should resolve on it's own after the epoch completed as the state is re-fetched at the end of the epoch.

The logic will change for gloas anyway as I need to load a full state at the beginning of each epoch to get proper PTC duties


### 2026-02-05

**lightsaber1211** 18:24
is there anyone looking for a dev?


### 2026-02-19

**yorickdowne** 00:16
March 2026 is almost here. I haven't heard much about a Sepolia replacement: I'm assuming it's been pushed.

What's the new timeline?

**lightclient** 18:42
I think since we did the hoodi -> hooli situation last year we're not jumping to churn the testnets again until a bit later since it is a lot of effort for everyone in the ecosystem to update tools, scripts, deployments, etc

**pk910** 19:02
The funding situation is a lot better on sepolia as we have a lot of reserves left.
On the other side, the sepolia datadir reached a size of 640G now and it's getting more and more expensive to run sepolia nodes.
We shouldn't push it too far imo. The current schedule says we're going to launch a new testnet in april,  but keep running sepolia till at least end of year.
But yea, I think we could extend it by another year

**pk910** 19:05
One more thing to consider:
Sepolia is the only testnet that ran though a PoW mining phase like mainnet.
Clients dropped the ability to mine, so we can only launch new testnets post bellatrix (or latest available fork).

**lightclient** 19:28
This is one unfortunate thing IMO, since sometimes we do need to test certain behaviors around pre-merge and post merge

**lightclient** 19:28
I wonder if we could hack something together where we run the start of the testnet in PoW using old client releases, then after a few weeks/months jump through the remaining forks


### 2026-02-23

**barnabasbusa** 08:32
we can run older versions of the clients that still supported mining

**barnabasbusa** 08:32
We need specific client versions and update them before the following fork

**barnabasbusa** 08:32
it’s a bit of a hassle but definitely can be done

**pk910** 11:29
I've been playing around a bit with it:  https://github.com/pk910/all-phase-testnet  😆


### 2026-02-25

**parithosh** 13:45
Currently it seems like we'd start hitting sepolia state being too big to run cheaply issues around mid next year. How about we launch a PoW network that goes through all the phases with a few days/weeks (depending on phase) at a time and then eventually ends up at the latest fork by Q1 2027? 

Once we're at the latest fork, we can distribute the keys to the small set of signers. It'll mimic sepolia, so not everyone can stake. That way we'd end up with a network thats very similar to mainnet and small to sync up to.  We can deprecate Sepolia after launch and sunset it fully in Q2/Q3 2027 (Giving everyone about half a year to deploy and update to the new network). 

We're open to suggestions and pushbacks on the plan!

**lightclient** 15:52
SGTM


### 2026-03-01

**wjmelements** 05:35
hoodi PoW faucet is out of funds


### 2026-03-02

**barnabasbusa** 09:40
https://hoodi.etherscan.io/address/0x6Cc9397c3B38739daCbfaA68EaD5F5D77Ba5F455 we have about 2.5M ETH there still

**pk910** 13:08
I think something is broken :/  I'm getting a SQL error when trying to mine..
I'm working on it..

**pk910** 16:06
^should be fixed

**robocopsgonemad** 17:03
would we even be testing those if we're using old clients to handle the merge? I'm curious what we get for retaining the PoW chain in our infra. anything more thatn completeness?

**raxhvl** 17:32
Curious what was it

**lightclient** 17:37
wdym? i think we should always have a test network with PoW prefix because that's how mainnet is. i've personally experienced several situations where it was nice to have sepolia around for this reason

**robocopsgonemad** 18:52
are we ok with being lax on testing crossing the merge boundary? i.e. would we do a TTD countdown to time it?

**robocopsgonemad** 18:52
it would be easiest for us to time them by block height instead

**barnabasbusa** 18:52
We good to drop merge stuff in latest releases

**barnabasbusa** 18:53
we gonna be testing old stable releases with known workin codes around the merge for the next sepolia replacement

**barnabasbusa** 18:53
and then update the clients as the forks keep moving forward

**barnabasbusa** 18:53
there is absolutely no need for clients to hold on to pre merge code stuff

**robocopsgonemad** 18:54
k, good enough

**wjmelements** 23:04
ok. The ethpandaops site has a red error "Sorry, the faucet is out of funds :("


### 2026-03-04

**jakubgs** 07:04
Hey hey, who do I talk to about an issue with Hoodi Launchpad not allowing me to exit a validator?

I created a validator just to test how partial deposits work, and it's registered now(not running it tho):
https://hoodi.beaconcha.in/validator/0xb0c17ca23cece45c98c6731a8f823200027a7ad8089cfa396b90a3ee01cd81fbc9340de1e71a4e7bd0ab2aa3956fc346#deposits

That was almost 3 days ago, but I still am unable to exit it using launchpad:
https://hoodi.launchpad.ethereum.org/en/validator-actions

Can't tell if it's a Launchpad bug or partial deposit validators are somehow different and just take longer to appear there.
And yes, I verified the withdrawal address I'm using is correct.
[attachment: image.png]

**pk910** 08:21
something is bad on the launchpad :/
I can see the underlying call to the beaconcha.in api fails with a missing authentication

**butta** 08:58
we recently added the requirement of an api key, so that'd make sense

**carlbeek** 14:45
Thanks for raising, will look into it!

In the meanwhile if you need to exit, give the EthStaker interface a try: https://hoodi.console.ethstaker.org/


### 2026-03-06

**jakubgs** 13:48
nice, that worked, didn't know there was an alternative to EF launchpad


### 2026-05-27

**abcoathup** 01:19
When will Sepolia testnet be replaced?


### 2026-06-29

**__flcl** 11:01
Why does hoodi genesis have difficulty=1?

**barnabasbusa** 11:09
we used to have 0x01 hardcoded. As of last year april all our new devnets are running with 0x0

**barnabasbusa** 11:09
https://github.com/ethpandaops/ethereum-genesis-generator/commit/0fa01170ac8f97042e9a2c07ae14832cf7ba7784

**barnabasbusa** 11:09
is it causing some issues now?

**__flcl** 11:26
No, was just a very small issue with postmerge era files. Wanted to know the reason to account for it for the future networks

**__flcl** 11:26
Also do you guys plan to provide em(era files) for hoodi?

**barnabasbusa** 11:35
future networks will be 0x0


### 2026-07-01

**d8acom** 15:57
anyone got any spare sepolia testnet eth?


### 2026-07-02

**barnabasbusa** 07:58
https://sepolia-faucet.pk910.de

**d8acom** 10:57
love that.. viva la sepolia


### 2026-08-06

**abcoathup** 02:35
<@199561711278227457> has Platåberget testnet name been simplified to Plataberget?

**parithosh** 05:41
Yup, to make it a bit easier for typing

**abcoathup** 06:15
I thought difficult to spell was a (optional) requirement for testnet names. 😄 

* It NEEDS to be hard to pronounce
* It can optionally have a difficult spelling
* It can optionally be easy to look up online (SEO)

**parithosh** 06:29
Yeah but special characters are hard😂 
I’m sure people will get the spelling wrong even with the simplification

**barnabasbusa** 08:02
we can't use å in urls 😄

**barnabasbusa** 08:02
so all urls gonna just standard characters


### 2026-08-13

**pk910** 10:48
that's not right 😄 
https://å.com
(oooh,  discord fixes the rendering :D)

**barnabasbusa** 10:48
[attachment: Screenshot_2026-08-13_at_12.48.17.png]

**barnabasbusa** 10:48
my browser shows like this

**pk910** 10:48
yea, it'S a forward

**barnabasbusa** 10:48
do you really wanna edge case test all clients to have to add support for special characters in their clients?

**barnabasbusa** 10:48
😂

**pk910** 10:48
it shows å.com  first 😄

**parithosh** 10:49
hey boss we broke the testnet by using special characters in the domain name

**barnabasbusa** 10:49
sounds like me


### 2026-08-18

**abcoathup** 06:10
Thanks for using the non-simplified name in the blog post

https://blog.ethereum.org/en/2026/08/17/plataberget-testnet


### 2026-09-03

**dhanush0512** 20:21
we’ve put the existing DevNet-9 resources together in one place for anyone testing the network: Dora Explorer, Execution RPC, Faucet, Checkpoint Sync, Forky, Forkmon, and Assertoor.

🔗 https://eipsinsight.com/upgrade/devnets/glamsterdam-devnet-9


### 2026-09-04

**abcoathup** 01:31
Forkcast: https://forkcast.org/networks/glamsterdam-devnet-9/


## Thread: When will Sepolia testnet be replaced_


### 2026-05-27

**abcoathup** 01:19
<@199561711278227457> when will Sepolia testnet be replaced?

Getting questions in Eth Magicians: https://ethereum-magicians.org/t/testnet-name-needed-for-sepolia-replacement/23221

**parithosh** 08:09
Sorry i didnt get to making a more persistent post about this!
https://discord.com/channels/595666850260713488/595701053161209866/1476213516221284353

**parithosh** 08:09
i can post something on eth mag

**parithosh** 08:11
posted


### 2026-05-28

**abcoathup** 02:54
I split into a new topic, as didn't want it to be hidden in a naming discussion

