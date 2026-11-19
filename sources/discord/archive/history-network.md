# #history-network

Eth R&D Discord, category: Portal R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2025-01-29

**deme1744** 12:34
Created the issue regarding deployment of header with proof spec changes: https://github.com/ethereum/portal-network-specs/issues/363


### 2025-02-04

**deme1744** 08:24
<@403636673914863626> The test-vectors I mentioned in the call are here https://github.com/ethereum/portal-spec-tests/pull/34, for when you want to try those out.


### 2025-02-15

**milos88** 08:54
Looking again at the spec for ephemeral data on history network, nothing is mentioned regarding ephemeral bodies and receipts. 
Does that mean that we shouldn't care about those until we have header with (historical summaries) proof for them?

**kolbyml** 15:58
If you are tracking the last 8192 blocks you can consider the bodies and receipts “proven”

**milos88** 20:47
I was more thinking in the context of the network requests. Should they be accepted if offered? Should they be queried/returned with FIND_CONTENT?

**kolbyml** 21:19
If you can prove it I think you should accept it


### 2025-02-16

**pipermerriam** 23:58
I think we need to make a decision. Straw man here is that we might want to make two more new ephemeral content types for bodies and receipts in order to keep them segregated.


### 2025-02-17

**pipermerriam** 00:00
Consideration needs to be taken for what happens during reorgs, what happens at the transition between epoch boundaries and what our expected use cases are for near head data

**kolbyml** 00:48
We also have to account for re-orgs for state

**kolbyml** 05:59
I don't think they need to be different content types to be treated differently

**kolbyml** 06:02
To prove them you need access to the header, if you have access to the header you know if the bodies are receipts are proven to an ephemeral header, if they are proven to an ephemeral header you can store them in a separate table with extra meta data if needed, but I don't think there is value in creating ephemeral types for bodies and receipts, as it wouldn't make a difference with or without them, so we might as well not have a new type.

**deme1744** 14:36
<@261161007982968833>  Good point on raising this, I think we did not pay enough attention to this (or did we discuss this?).
I think I agree with <@240180844130598912>, they can stay the same content type and when being offered they can be marked (in whichever way, different table, extra column, etc.) as has been proven with Ephemeral headers and thus potentially to be thrown away at later stage. 

Reason I think it is best to keep them as the same content type is that they don't actually change of encoding / object structure (which is different for the headers as a proof gets added). They are also proven in similar way, that is, by checking the header roots. The one difference is that the actual header might be dropped

Initially I thought that having separate types might make handling them less complex. However, I don't think this is the case as even with separate types you should ideally still track the head of the chain and verify if in incoming offer of bodies/receipts requires getting a `HeaderWithProof` or  a`EphemeralHeader`  to validate as else you might be doing useless requests for the headers in case of bugs/malicious actors.

**deme1744** 14:38
Another reason to keep them as the same content type would be that it I think is is actually required that bridges offer/gossip these. Considering that we cannot just get this data from the beacon light client data.
So this is different from the Ephemeral headers where they are received through other means and not to be offered/gossiped.

**milos88** 15:26
My understanding is that bridges don't gossip ephemeral headers, and each peer is responsible for obtaining those (e.g. from beacon network). And bridges would gossip headers with proof once they are available.
When should they gossip bodies / receipts?!

If I understand correctly, you are suggesting that bridges:
- gossip bodies and receipts as soon as these blocks are created (verifired using "ephemeral" headers, and maybe deleted later)
- gossip headers once they are no longer ephemeral

<@510413979080720385> Is that correct? Does that mean that each node needs to have some out-of-protocol solution for deletion of those headers (I consider beacon network out-of-protocol in this context)?

**milos88** 15:27
Just to clarify, I'm not against this idea. Just wanted to make sure we are on the same page, as I think that specs don't explain this well enough.

**deme1744** 15:28
Yes, that is correct. Now the deletion of the ephemeral headers was already assumed/discussed (specified?). Any description about this regarding the bodies/receipts is however missing/underspecified.

**deme1744** 15:29
I'm not super bound to this plan by the way, it just seems most straight forward to me at this point.

**nick.ghita** 22:38
I've added what I believe to be valid `HeaderWithProof` content key / value test vectors in this pr, using the new changes to the type. If other teams could validate these vectors, that would be great!
https://github.com/ethereum/portal-spec-tests/pull/39


### 2025-02-18

**deme1744** 14:18
Forgot to mention this in call yesterday, but <@261161007982968833> already pointed it out in the meanwhile (https://github.com/ethereum/portal-spec-tests/pull/34#issuecomment-2665425356). Hive test vectors also need to get updated. <@240180844130598912> do you have a script/tool for that or is it semi-manual work?

**milos88** 14:26
Speaking of upcoming migration and hive, we should aim to test clients in hive environment before next Monday (similar how we did it for ping extensions).
So we will need help/instructions from all clients on how to get/build proper docker image.

**deme1744** 14:42
Yes, that too would be useful. But in this case I think it would be slightly different and would require a hive branch which has those hive test vectors updated to test from (and then similar as the yaml file with the different git revision of the clients to be tested).

**milos88** 14:48
I didn't yet look into how exactly we do it, but we should do it. I think Nick will look into doing required work for hive. As a first step, I think we don't have to worry about post-merge content as most clients might not support it initially anyway (maybe a test that old types without content values without proof are not stored).

I plan today/tomorrow to have a branch that can be used to build trin.

**deme1744** 14:50
Another item is to turn of gossip of latest headers/bodies/receipts in the bridges as no client will accept them anymore anyhow until that gets implemented.

**deme1744** 14:51
I will disable this today already in our single history bridge. And just set the config to randomly gossip headers/bodies/receipts from pre-merge.

**milos88** 14:53
we already turned off our bridges ~2 weeks ago and we won't enable them until at least some clients accept this type of content (we also need to implement our bridges to support new types)
If you check Glados, "latest" is basically zero for a while

**milos88** 14:58
we will also change our bridge infrastructure a bit. I think current plan is to have:
- random era1 bridge (for pre-merge data), which might be enabled next week (or when ready)
- random era bridge (once some clients supports valid proofs)
    - we might ship this paritally if there is support for historical roots only
- head of the chain bridge
    - maybe this one will gossip beacon data as well... tbd

**kolbyml** 15:00
When I made the hive test data file for history I made a script on the spot for it, for the state network I reused the data already generated

**kolbyml** 15:12
> maybe a test that old types without content values without proof are not stored
Wouldn't just adding a test for false cases cover that?

**deme1744** 15:19
Sounds good. We will probably do something very similar.

**deme1744** 15:27
ok, well I can update the hive test vectors if needed, but it does mean that I will just delete all that is post merge in there, as I think that would fail else

**deme1744** 15:27
Do we do that in separate PRs?

**kolbyml** 15:28
so is your plan to update the vectors, or just delete all post-merge vectors?

**kolbyml** 15:28
Seperate from what?

**deme1744** 15:28
Update pre-merge, delete post merge.

**deme1744** 15:28
From the existing PR with test vector update that is typically used in client CIs

**kolbyml** 15:30
<@439193900096290816> do we have the code ready to generate historical roots and historical summary proofs yet? Because I would prefer to have test cases for all proof types

**kolbyml** 15:31
We will see what Nick says, I am assuming it will be a seperate PR

**deme1744** 15:34
Creating test vectors and testing this functionality in unit tests is not the same as having the client ready and activated for this. I understand that no clients would have this at the moment.
But we could just let those tests fail of course or have them marked in some way (I don't know what functionality hive has regarding something like that).

**kolbyml** 15:35
We do

**deme1744** 15:36
So your client is ready to accept headers with proof post merge, based both on historical roots and historical summaries?

**kolbyml** 15:36
For HistoricalRoots, I don't see a reason for not including the test cases for historical summaries though

**deme1744** 15:37
Yes, historical roots is fairly easy addition 🙂

**kolbyml** 15:37
Currently we don't validate HistoricalSummaries, so the tests would pass if the data was there

**deme1744** 15:37
Well, I rather test something that actually tests something

**kolbyml** 15:37
You would need to add false cases to test that

**kolbyml** 15:38
It would be testing the encoding/decoding of historicalsummary proofs

**deme1744** 15:38
true

**deme1744** 15:38
Anyway, I will not activate this on fluffy in such way, as it allows for garbage to be stored, and I'm already putting effort on pruning that

**kolbyml** 15:38
Nothing wrong with that

**kolbyml** 15:39
I don't see that as a reason to avoiding adding valid test data though

**deme1744** 15:39
Sure, it can be added. I will not focus on updating hive test vectors then.

**milos88** 15:46
As the first step and being done asap, I'm fine with having only pre-merge content in hive tests (as said above, clients will most likely fail post-merge anyway). This will let us test the next week's rollout. <@510413979080720385> if it is easy, I would include it in your PR (migrate pre-merge, delete or comment post-merge).

I'm also fine adding tests for post-merge content as well, but I see that as a lower priority, therefore it can go in the followup PR. And I'm fine if some clients fail those tests.

**nick.ghita** 16:30
i should have historical roots done by eod today, and summaries by eod tm (just estimating there)

**acolytec3** 19:23
I can generate both pre and post capella as well if you need some samples

**kolbyml** 19:41
<@403636673914863626> <@510413979080720385> (I am not sure if this was linked in a chat), but <https://github.com/ethereum/portal-spec-tests/pull/39#issuecomment-2666328013> Nick made a PR to add testvectors for headers with historical roots and historical summary proofs yesterday I believe if you want to check it out

**acolytec3** 19:41
ah, sorry, maybe I missed that in the conversation

**acolytec3** 19:41
will take a look

**kolbyml** 19:41
I am not sure if it was posted to be honest

**kolbyml** 19:42
I just have email notifications on

**kolbyml** 19:42
Oh Nick shared it up here very cool

**deme1744** 20:29
I am aware yes but I wanted to focus first on the union removal for Monday

**nick.ghita** 20:39
I'm currently working on generating post-capella proofs in trin, and once that's done, i'll update https://github.com/ethereum/portal-spec-tests/blob/master/tests/mainnet/history/hive/test_data_collection_of_forks_blocks.yaml - which hive pulls from, so then clients shouldn't have to do anything special to be tested against the updated HWPs


### 2025-02-19

**deme1744** 15:46
<@439193900096290816> <@261161007982968833> <@240180844130598912> I updated my test vectors PR (https://github.com/ethereum/portal-spec-tests/pull/34) to include update of the hive test vector file, however only for pre-merge headers, and I added a TODO for post merge.

**deme1744** 15:48
I'd like to get that merged soon and ideally before the PR of <@439193900096290816> (https://github.com/ethereum/portal-spec-tests/pull/39). Reason being that I have fluffy PR's that depend on each other (incrementally doing the changes of Union removal, enabling post merge proofs, etc), and it would be nice if I can also incrementally update the test vectors repo revision for those.

**milos88** 15:51
I would personally comment out post-merge headers, as they wouldn't decode properly (and I think we have a code that iterates over all entries in that file and performs the test)

**kolbyml** 15:51
You use the hive test vectors in fluffy’s? Codebase?

**deme1744** 15:52
lol, no. But the individual files, yes.

**deme1744** 15:53
I thought I made it pretty clear already that I dislike that 0.5MB yaml file 🙂

**kolbyml** 15:53
Ok so you don’t depend on <https://github.com/ethereum/portal-spec-tests/blob/master/tests/mainnet/history/hive/test_data_collection_of_forks_blocks.yaml>

**deme1744** 15:54
Nope

**deme1744** 15:54
I can comment it out, but I thought it was not preferred.

**kolbyml** 15:54
I don’t understand this claim then

**kolbyml** 15:55
Without commenting it out the history hive tests wouldn’t run at all

**kolbyml** 15:56
I am pretty sure consensus-spec-tests has bigger yaml files then that

**deme1744** 15:56
Make up your minds please. What do you want now?

**deme1744** 15:57
Might be, but I think they typically separate test cases. I might be wrong though.

**kolbyml** 15:57
I repeated what Milos said, that is consistent. I don’t think we are in a rush to update the hive test files, it will be done by the end of the day by Nick, so remove it from your PR then

**deme1744** 15:59
Well, that is not consistent with was said before. Sigh.

**deme1744** 16:00
The PR seperation as it is now makes sense imo.

**deme1744** 16:00
As it is in line with the steps we outline for the different functionality

**deme1744** 16:00
But sure, if it is preferred, I'll revert and then merge

**deme1744** 17:18
<@439193900096290816> <@403636673914863626> As I was testing the HWP test vectors for bellatrix/capella, I realized I still had to make adjustment to use a `List` for the `ExecutionBlockProof` (we changed that in the PR because in deneb the proof size increases from 11 to 12, as you pointed out <@403636673914863626> ). When implementing it now it seems to me better to just stick with `Vector` as the gIndex changes anyhow for building and verification of the proof. I'll revisit this after my week off.
Did you implement that fully yet for deneb?

**acolytec3** 17:20
I did implement as a list but happy to revisit (especially since we've got discrete containers for the proofs now)

**nick.ghita** 17:24
> Did you implement that fully yet for deneb?

The change you're talking about would also affect `Capella` data / vectors, right?

**deme1744** 17:25
Yes, it would.

**nick.ghita** 17:25
I also used a `List`, but no strong feelings bw `List` & `Vector`

**nick.ghita** 17:29
Though in terms of rolling out the new `HeaderWithProof` type, I guess this change doesn't block us for stage 1 on monday? since it's only post-merge (specifically, post-Capella) data. and the following steps are something like
- update spec
- update test vectors
- implement changes into bridges / clients
sound about right? since i'm in the middle of this right now, I might just go ahead and pre-emptively implement these changes to the vectors/trin if we're 👍 that this is the direction we're going?

**deme1744** 17:34
Nope, it does not block for stage 1 on monday. important only for post-capella headers

**nick.ghita** 17:37
ok, cool. i'm just gonna go ahead and implement this new change, unless you think there's any potential for pushback to it?

**deme1744** 17:38
Well, did Trin implement the capella vs deneb proof building/verification difference yet?

**nick.ghita** 17:39
nope, i haven't touched anything past capella yet

**nick.ghita** 17:39
maybe <@690224518383534174> has?

**nick.ghita** 17:42
tbf, i'm also ok with just using `List` for now, and if we decide on this change later, it's not a very heavy lift

**deme1744** 17:51
Basically in Deneb the `ExecutionPayload` of the beacon blocks changed in amount of fields such that the proofs change.
Proofs go from 11 to 12 digests, and GeneralizedIndex changes. For this reason we swapped to a List instead in the specs PR, so that the same type could remain to be used. 

But as I am now implementing this ... it feels counter productive. As it is not just the Vector size that changes but also the gIndex, so you would have to make a selection based on the slot number anyhow.
And when using a List, you also will need to check the size of the list, so then it seems like one might just as well go for the Vector, as it will give better type safety.

**deme1744** 17:52
But in terms of spec it does mean we would have to define a `BlockProofHistoricalSummariesDeneb`.

**milos88** 18:48
We only have types implemented, but we don't have proof verification/building (some verification work is done, but I don't think it works properly)

I'm in favor using Vector for proofs. But if we decide to stay with List for capella/deneb, we might use List for pre-capella as well (or is there a reason why that would be different?)

**kolbyml** 19:00
Using a Vector does seem cleaner then specifing an additional proof type 👍, as then you can just select the gindex by header timestamp

**nick.ghita** 19:17
I've updated all pre-capella test vectors for the updated `HeaderWithProof` type that are used inside Hive. Decided to leave post-capella alone until the spec is updated with the final changes discussed above. But if any other teams have a moment to validate the vectors & the proofs they contain, that would be great! 
https://github.com/ethereum/portal-spec-tests/pull/40


### 2025-02-20

**ogenev** 09:37
If I remember correctly, the recent changes are not implemented for Deneb

**kolbyml** 18:07
<@&1331662419659063337> <@&1331662799000043681> <@&1331663186088431788> <@&1331663350937157813> <https://github.com/ethereum/hive/pull/1246> here is a PR and instructions for how to test client interop that the no union changes and pre-capella proofs are working as expected.

<@&1331663350937157813> currently shisui is commented out as I couldn't find a PR with the changes available


### 2025-02-21

**deme1744** 12:58
Thanks for setting this up. I ran it locally, I got some errors but they seem explainable.
[attachment: image.png]

**deme1744** 12:59
They are post-merge headers, which fluffy will not accept currently (always fail validation). I do have a branch to do this but will only merge this at a later stage.

**deme1744** 12:59
And for the PutContent test, when I look at the logs is due to an error on not accepting offered data post-merge.

**deme1744** 13:00
So I think it looks good.

**deme1744** 13:00
I did have an error when running this on the build step for <@&1331663186088431788> , not sure if that is something known or specific to my setup.

**deme1744** 13:01
```
Feb 21 14:01:15.352 ERR image build failed image=hive/clients/ultralight:latest err="The command '/bin/sh -c echo \"Cloning: $github - $tag\"     && git clone https://github.com/$github ultralight     && cd ultralight     && git checkout $tag     && npm i     && mv .git /.git' returned a non-zero code: 128"
```

**acolytec3** 16:07
lemme take a look at it this morning

**acolytec3** 16:30
<@510413979080720385> try with this commit - a5437099da0423ed2ef0e4e42fc11e43f9a1e04c (we merged our union removal PR into master) and it's building and running for me locally

**acolytec3** 16:31
will let it all run locally and report results here once they're ready

**nick.ghita** 17:06
I've been working on updating trin's bridge for post-merge data and looking for some feedback on an idea...

Initially the plan was to maintain an `era1` bridge for pre-merge, an `era` bridge for post-merge (non-ephemeral) and then a `latest` bridge for ephemeral. 

However, `era` files don't have receipts, so we could either use a live provider (which has mixed performance in terms of being able to deliver those receipts) or we define a new `era` format that contains the receipts. It seems like the best option here is to define a new `era` format.

Ok, so if we have to define a new `era` format, then maybe we can define this format to be compatible pre & post merge, by updating `Header` to be `HeaderWithProof` 

Pros:
- we have a single era file format for all non-ephemeral history data
- the bridge can be relatively "dumb" and just gossip the deserialized content without having to generate proofs on-the-fly, which involves some overhead based on the height. 

Cons: 
- the height-based proof generation overhead moves into the tooling that generates these files, but now the proof-generation only has to happen once when you're creating the file, rather than on-the-fly every time you want to gossip a particular epoch
- we'll have to maintain some architecture that generates/uploads a public endpoint to access these files for each new epoch (a la `https://mainnet.era.nimbus.team/`) but that'll be required regardless
- work required to regenerate pre-merge files in the new format, but this only needs to happen once

maybe the only concern I can think of is that the new era files will be based on a portal-defined type, rather than more "established" native ethereum types. so, let's say we want to change `HeaderWithProof` at some point in the future, we will have to re-generate all of the files (though, imo after the recent union removal, this type has solidified)

**kolbyml** 17:45
Quick note, <https://github.com/ethereum/hive/pull/1246> we now have a valid build for testing shisui avaliable, ultralight has updated their commit hash as well

**kolbyml** 17:48
I am for this proposal, we need to create a new format regardless, by doing it this way we can bridge block 0-latest minus ~8192, and have much simpler bridge logic. Not needing to always download portal-accumulators will be very nice as well. Having the proofs pre-generated seems like a no brainer 🚀

**nick.ghita** 19:43
I've created a pr with a proposed file format, any feedback / ideas would be great!
https://github.com/ethereum/portal-network-specs/pull/368

**acolytec3** 20:45
This is a great idea and we'll be happy to support.

**acolytec3** 20:46
I've run all the `history-interop` tests locally and it "seems" like everything is okay.  All the post-merge tests are currently failing for Ultralight and I can't remember if only the pre-merge proofs were updated to the new format or not in the hive test vectors so not sure if that's an issue on the Ultralight side or not

**kolbyml** 20:47
That should be good enough for the deployment on Monday

**acolytec3** 20:47
We also have a couple of gossip tests failing for premerge but it doesn't appear to be related to deserializing the data

**acolytec3** 20:47
I'll have to run the tests locally to try and decipher that

**kolbyml** 20:47
The post merge test vectors were updated to the new format for pre-capella proofs

**kolbyml** 20:48
We don't have any post-capella test vectors active next week, hopefully they are added in a week, they are commented out for the time being

**acolytec3** 20:49
ok, so maybe we have an issue I didn't spot then with post merge set since I thought I'd run all of them and it was only post capella that was failing validation for us

**acolytec3** 21:10
hmm, ok, we've definitely got a bug with pre-capella header proof structure that I missed.  Will update the PR once we get it resolved


### 2025-02-24

**milos88** 09:47
I re-run the hive tests including all clients and latest available versions: https://github.com/ethereum/hive/pull/1246
Total of 116 failed tests. I groupped them and here is the summary:
- Following 8 tests. **Note:** first client is always ultralight (interestingly, *ultralight --> trin* and *ultralight --> ultralight* tests are passing)
  - OFFER Block Header by Hash: block number 100 ultralight --> fluffy
  - OFFER Block Header by Number: block number 100 ultralight --> fluffy
  - OFFER Block Body: block number 7000000 (post-byzantium) ultralight --> fluffy
  - OFFER Block Receipt: block number 7000000 (post-byzantium) ultralight --> fluffy
  - OFFER Block Header by Hash: block number 100 ultralight --> shisui
  - OFFER Block Header by Number: block number 100 ultralight --> shisui
  - OFFER Block Body: block number 7000000 (post-byzantium) ultralight --> shisui
  - OFFER Block Receipt: block number 7000000 (post-byzantium) ultralight --> shisui
- 32 are following two tests, with all possible combination for CLIENT_A and CLIENT_C. **Note:** client B is always ultralight
  - FIND_CONTENT content stored 2 nodes away stored in client C (Client B closer to content then C). A:<CLIENT_A> --> B:ultralight --> C:<CLIENT_C>
  - FIND_CONTENT content stored 2 nodes away stored in client C (Client C closer to content then B). A:<CLIENT_A> --> B:ultralight --> C:<CLIENT_C>
- 76 are related to post-merge (maybe we can mostly ignore these for now)
  - majority of these involve ultralight, but not all. fluffy is not accepting post-merge content and that is another known issue

<@403636673914863626> it seems that you detected some pre-capella bug, but it seems that there is something else as well (see first and second group of tests, they should be pre-merge)

**acolytec3** 10:29
Yes, I haven't tracked that one down yet. But our container for post merge blocks is definitely out of alignment with the spec. Hoping to track down the other bug today

**acolytec3** 17:26
I've pushed a new commit c32549692752ca96e2134723904cac181a1294a6 for ultralight that looks like it addresses all of the `findContent` tests

**acolytec3** 17:26
we still have some failing OFFER tests but those appear to be uTP related and not specific to the proof union removal

**acolytec3** 17:27
we have one last local thing to iron out and we'll be ready to do our cutover

**milos88** 17:35
that would explain why it's passing for some clients and not for others

**acolytec3** 17:39
yup, that's been an ongoing challenge for us in hive tests

**acolytec3** 17:40
I will try and recreate those tests in local code without hive so I can get a better sense of what might be going on

**milos88** 18:01
trin started making the release. Will update when we start deployment

**milos88** 19:11
trin release is ready. starting deployment
hive and glados updates are in progress

**deme1744** 20:03
Half of the fluffy fleet is back online (db migrated).

**milos88** 20:05
our db migration will take few hours

**jason.carver** 20:06
Glados (with the updated trin) is deployed

**deme1744** 21:21
The other half of the fluffy fleet is also updated and back online

**jason.carver** 21:34
Interestingly each trin node is running the migration at slightly different rates, so they are coming back on incrementally as each on finishes. Maybe 1/4 are online now (eyeballed from https://glados.ethdevops.io/census/explorer )

**kolbyml** 21:37
I am going to deploy to state, kolby and trin-execution nodes. (well not really kolby nodes as all of them are disable right now, since they were all set to 21m to latest header bridges)

**kolbyml** 21:46
I am done deploying to state and trin-execution nodes

**pipermerriam** 21:52
census explorer is quite cool for this

**milos88** 21:56
you might be done, but some of them are still updating their db 🙂  but, they should update relatively fast
the slowest trin nodes would take another 3-4h to update

**kolbyml** 22:00
[feat: update state:history storage to 1:1](<https://github.com/ethereum/trin/pull/1561>), I don't think the state nodes should store 50/50 history/state

**kolbyml** 22:01
I think I will update the state nodes to 34GB for state 1GB for history

**kolbyml** 22:01
I thought the weights were still 1:99

**kolbyml** 22:02
The code is deployed, I would consider the migration to be a distinct progress from the deploy

**kolbyml** 22:02
I will wait till after the migration is done to deploy this

**kolbyml** 22:12
Milos told me in dm's the migration is done, so I am going to update the storage split on the state nodes now

**kolbyml** 22:15
Ok the new storage splits on the state nodes are deployed now, I expect the nodes to be down for some time due to pruning the history content out


### 2025-02-25

**jason.carver** 00:24
There are still a couple nodes with migrations running, but there's enough redundancy that it has no effect on the network. Glados shows no audit failures among pre-merge data, for at least an hour

**fearlessfe** 05:57
Shisui has deployed the change, it looks ok except some errors with fluffy
[attachment: image.png]

**deme1744** 06:56
Post merge is normal currently, fluffy has disabled still all post merge data


### 2025-02-27

**ogenev** 10:08
I’ve started implementing ephemeral headers in Trin but have a few questions about the specification. The specs at [ephemeral block headers](https://github.com/ethereum/portal-network-specs/blob/master/history/history-network.md#ephemeral-block-headers) state:

    `ephemeral_header_payload = List(BlockHeader, limit=MAX_EPHEMERAL_HEADER_PAYLOAD)`

However, it’s unclear what format `BlockHeader` should take.

I assume that it follows the standard EL header (as per the execution-layer specs). But if a portal node relies on a beacon chain oracle, then it only has access to `LightClientOptimisticUpdate` objects, which expose `LightClientHeader` and its `ExecutionPayloadHeader` rather than the classic EL header format.

I’ve raised this before because of the discrepancies between the EL header format and the `ExecutionPayloadHeader`:

    •    PoW fields (e.g., `difficulty`, `mix_hash`, `nonce`, `uncles_hash`) appear in the EL header but not in the `ExecutionPayloadHeader`.
    •    PoS fields (e.g., `fee_recipient`, `prev_randao`, `block_hash`) appear in the `ExecutionPayloadHeader` but not in the EL header.
    •    `parent_beacon_block_root` is included in the EL header (via EIP-4788) but not yet in the `ExecutionPayloadHeader`.

We don’t need these extra fields to verify data near the chain head, but it’s important to clarify and standardize the definition of `BlockHeader` for ephemeral headers. Since every history node is expected to fetch recent headers from its respective oracle, one possible solution is to define a minimal header type that includes only the fields necessary for verifying bodies and receipts. Clients would then respond with this minimal format on request.

What do you think, does this make sense?

**kolbyml** 10:36
>    •    parent_beacon_block_root is included in the EL header (via EIP-4788) but not yet in the ExecutionPayloadHeader.
The parent root is in the `LightClientHeader`

**kolbyml** 10:38
I wrote code for extracting the `Execution Block Header` from the deneb `BeaconBlock` here <https://github.com/ethereum/trin/blob/75a56e157f84541406664c60935a1541dcf3e7e7/bin/trin-execution/src/era/beacon.rs#L144-L165>. We can basically do the exact same thing for this usecase. Converting CL data to `Execution Block Header`'s is standard practice by all Execution Clients so it isn't like this is undefined or anything.

**kolbyml** 10:40
> We don’t need these extra fields to verify data near the chain head, but it’s important to clarify and standardize the definition of BlockHeader for ephemeral headers
There is no reason we can't use the valid execution header, the oracle has all the information to construct the valid execution header, we want to provide valid headers for our json-rpc regardless, so I don't think it makes sense to do something custom here like a `minimal header type`. I think using valid execution headers is a requirement, for a few reasons.

**acolytec3** 11:22
Agree with this. This is what we are doing in our code

**ogenev** 11:36
I forgot that we want to provide the headers close to the head to  the end users <:crazycry:932693133546889216> . 
Ok, so `BlockHeader` is a valid EL header and needs to be constructed from whatever the oracle provides. Every client decides how to construct this and what oracle to use.

I'll open a PR to clarify this. In other parts of the specs, we use "header" instead of "BlockHeader," which can also be confusing.


### 2025-02-28

**acolytec3** 16:28
On ephemeral headers, since we can return these in FOUNDCONTENT messages, I'm assuming that implicit in the spec is that we should never respond with the ENRs FOUNDCONTENT option but return an empty header list in the `EphemeralHeadersPayload` if we're not able to provide the requested header + ancestors

**acolytec3** 16:30
secondarily, we can provide only a partial list if a peer requests 255 ancestors but we only have the most recent 10 ancestors to the requested header, right?

**acolytec3** 16:40
and a third related question.  if a client requests more than 255 ancestors, do we just send up to 255 or do we just drop the request?  The spec says `The ephemeral_headers_key.ancestor_count MUST be in the inclusive range 0-255.` which implies that we should just reject the request


### 2025-03-01

**milos88** 08:43
I would say that we should always return as many headers as we have (up to 255) but no more than what was requested.
So for your questions:
- I wouldn't return ENRs
- I would return only 10 headers
- the `ancestor_count` is `uint8`, so client can't request more than 255

**milos88** 08:50
But I also have related questions.
- Do ephemeral headers include transactions as well?
- How do we handle BlockBodies and Receipts for ephemeral headers? I assume they are also not gossiped, but can they be retrieved via FINTCONTENT?

**kolbyml** 10:11
Emphermal headers are just headers, they don’t include transactions or receipts

**kolbyml** 10:11
Bodies and receipts should be gossiped

**kolbyml** 13:01
Bodies and receipts will be stored in the ephemeral table if they are not finalized so the latest 64 bodies and receipts, as if a re-org happens we would need to delete them

**kolbyml** 13:02
Other then that bodies and receipts shouldn’t be handled any differently


### 2025-03-24

**nick.ghita** 19:53
<@510413979080720385> could you take a look at https://github.com/eth-clients/e2store-format-specs/pull/6 when you get the chance?


### 2025-03-26

**pipermerriam** 23:44
Would like to get an update on the status of ephemeral header deployment from teams as well as some time reviewing any updates we need to make to our bridge infrastructure to get reliable latest data in...


### 2025-03-27

**kolbyml** 05:36
I spoke with Etan and we made a few wrong assumptions when originally designing the spec for how to do `ephemeral header's`, so I think we will need to rework what we have a bit


### 2025-03-28

**jason.carver** 23:11
(the key one being that we can reliably source every canonical header from light client updates, as I recall)


### 2025-04-22

**acolytec3** 18:27
I was rereading the ephemeral headers spec and this phrase now confuses me. 
`The client accepting an Offer MUST neighborhood gossip the headers from index 0 of the content keys list to the accepted anchored header`. Where does neighborhood gossip mean here? Are we talking nodes that are "close" to the OFFERing node since node radius doesn't apply to ephemeral headers?

**kolbyml** 18:54
I need to update this since the list is reversed now. Just gossip to N random peers then

**kolbyml** 18:59
Oh the definition for `Neighborhood Gossip` just mentions you want to offer to nodes `near`/`interested` it doesn't mention radius, all nodes are interested in the content so I think we are good on that regard


### 2025-04-23

**deme1744** 18:07
`interested` means within radius . This should be better clarified. I could swear it used to be written in the specs somewhere.

**kolbyml** 18:08
`interested` is context dependent

**kolbyml** 18:08
Not all networks/content_types use `radius` as a metric for `interest`.

**deme1744** 18:09
Ah, it is apparently written per network: https://github.com/ethereum/portal-network-specs/blob/23dda51f0d60e700b94d6b4f14dc87e7073c38da/history/history-network.md?plain=1#L81

**deme1744** 18:09
Yeah, but for those we do not use NH gossip in the first place.

**deme1744** 18:09
Those should use Random gossip.

**kolbyml** 18:10
NH gossip where the `interested` metric is every node is random gossip

**deme1744** 18:11
Yes

**deme1744** 18:11
I'm just explaining


### 2025-04-24

**milos88** 07:37
<@510413979080720385> Was there a discussion to make [ExecutionBlockProofCapella](https://github.com/ethereum/portal-network-specs/blob/23dda51f0d60e700b94d6b4f14dc87e7073c38da/history/history-network.md?plain=1#L182-L183]) a `Vector` instead of a `List`, and use different length based on the fork which can be deduced from header?

**milos88** 07:39
If I remember correctly, there was short discussion on this topic durign one of the meetings, and it sounded like:  "`List` covers all the cases, but it's hard to work with and `Vector` might be better".
If that's correct, I think we should make the change before we start gossiping this content.

**deme1744** 07:49
Yes, I lost track of what and what not we got updated in the specs. I'll go through this today and update it

**kolbyml** 07:52
I thought it was the opposite we wanted to use a `List` instead of a `Vector`

**kolbyml** 07:54
Because a `List` covers all cases, and makes our proofs more future proof, without needing to constantly add/modify custom deserializers to deal with different `Vector` lengths

**kolbyml** 07:54
So `List` would be easier to work with then `Vector` here no?

**milos88** 09:16
My understanding is that `List` type covers all cases and we don't have to update type, but it makes it hard to work with because you still have to handle them differently for different forks (different forks have different length, proofs are created/verified slightly differently, etc). So if you need all special logic to handle different cases, we might as well have different type to be explicit about it.

Now, I didn't work on this myself and I'm not sure if I remember things correctly. But it was definitely a discussion after we already had `List` as type. But maybe I missunderstood to context or what it was about.

**kolbyml** 09:23
I wanted to bring this up yesterday, but I couldn't find the issue/PR for the life of me where this conversation was held, if someone finds it and could link it that would be great. I was interested in re-reading into the context

**milos88** 09:23
I think it was just discussed live during Monday's team call, but very briefly...

**kolbyml** 09:25
I swore it was discussed on github, but maybe my mind is playing Tricks on me

**kolbyml** 09:26
I believe me and Nick agreed on the same approached, then I think Kim said we could finish discussing it another time or something then things get blurry in my memory

**kolbyml** 09:29
I think it was brought up in the content of Nick trying to get others to test/approve the Capella HeaderWithProofs he built and put into portal-test-specs, but idk

**deme1744** 13:56
Yes, that's the correct summary of it. And that is also how consensus specs deal with proofs. 
The proper future proof way to deal with is is the EIP regarding StableContainer.

I believe the discussion around this took mostly place on discord (and perhaps a little github), I do believe that we were in agreement on this.

Since then I did start updating the fluffy code on this (we currently use `Vector` and not `List`, but they are not actually yet enabled on the network as we do not have the historical summaries to verify the proofs), but due to other tasks jumping up in the last months I have lost track of this in updating it in specs + test vectors (I had to also disable full verification for the test vector updates from nick due to these still being lists). My bad on not following this up.

**deme1744** 13:59
<@690224518383534174> Because of this I could also only partially verify your test vectors: https://github.com/ethereum/portal-spec-tests/pull/45

**deme1744** 14:31
https://github.com/ethereum/portal-network-specs/pull/396

**deme1744** 20:25
Test vectors for the above:
https://github.com/ethereum/portal-spec-tests/pull/47
https://github.com/ethereum/portal-spec-tests/pull/48


### 2025-04-25

**deme1744** 11:00
So I also updated those test vector PRs with removal of `beacon_state.ssz` and replace with smaller `block_roots.ssz`. Should be sufficient to rebuild proofs from.
If that is all good for Trin, I think we can merge all 3 PRs?

**deme1744** 11:00
I also reactivated/updated the hive test vectors. But I did NOT test these within Hive (I did run the data in local tests).

**acolytec3** 12:48
I remember these discussions before and still kinda like the list but will go ahead and make the change for ultralight. Do we need to coordinate this with a version bump or is this something we just do and lube with the breakage until historical summaries are consistently on the network?

**deme1744** 13:01
I would say it is something we just do as they are currently not being accepted anyhow (no historical summaries to verify). (Actually, fluffy already has this change in there since months).

**deme1744** 13:02
The list just gives you a false idea of future compatibility. You'd still have to adapt it to check the amount in the list.

**acolytec3** 13:09
This isn't an issue for us as we do this already.  Regardless, `StableContainer` is the real better solution

**deme1744** 13:13
Sure, but the point is that if there ever is another update, you have to add another limit & size check. So you might as well just have another vector type and be type safe about it.

**deme1744** 14:38
So the test vectors work for Trin and fluffy, and there seems to be general agreement on the specs PR. So if no other remarks/concerns, I will merge these PRs.

**milos88** 16:33
👍 from trin
I also don't think this is something that needs coordinated rollout, because as Kim said, there are no historical summaries available to validate them at the moment, so no clients should be storing them.
If some clients were storing them, I would say that they should purge them from their db.


### 2025-04-30

**milos88** 12:54
Created PR for adding more test-vectors for HeaderWithProof: https://github.com/ethereum/portal-spec-tests/pull/49
These test vectors are for fork boundaries (last pre-fork, first post-fork)
Would be good if at least one other client can verify them

**acolytec3** 15:24
Will try and take a look today.

**milos88** 16:45
I just updated PR to rename files from [../headers_with_proof/block_proofs_bellatrix/](https://github.com/ethereum/portal-spec-tests/tree/master/tests/mainnet/history/headers_with_proof/block_proofs_bellatrix) to remove block_hash from their name, in order to be consistent with names in other files.
Besides, block_hash is already a field in a file, so I don't think it's needed at all.
Let me know if there are objections and I will revert it.

**acolytec3** 17:02
Ultralight was able to deserialize all of the serialized proofs

**acolytec3** 17:03
and helped me uncover that our capella and deneb block numbers were off by 1 😅

**milos88** 17:10
we had similar problem, that's what made me create the PR and make sure nobody else makes the same mistake 😁

**acolytec3** 17:10
Job done 🤝


### 2025-05-01

**rafa3ls** 11:37
> Ephemeral header content keys offered to the client MUST be in a strictly consecutive descending order by block_number

**rafa3ls** 11:37
> When offered ephemeral headers, clients should scan the content keys for a block_hash anchored via the external oracle. All headers preceding the anchored header in the content keys list MUST be treated as its direct ancestors in order of decreasing height.

**rafa3ls** 11:37
it is confusing to me, offer content keys are ordered new to old, but I got that content comes from old to new. Can I really assume content comes with old headers first?

**milos88** 12:37
I believe that the order of keys changed during PR review. Very likely that some part of the spec wasn't updated after the change.
If I'm not mistaken, first key is the newest, followed by chain of direct ancestors. <@240180844130598912>, can you confirm?

**kolbyml** 15:02
Yes

**kolbyml** 15:04
The list you are sent is `new <- old`. The newest header would come first

**kolbyml** 15:05
> Very likely that some part of the spec wasn't updated after the change.
> If I'm not mistaken
I think both lines are up to date

**kolbyml** 15:05
The list is read from right to left chronologically

**kolbyml** 15:05
You would be able to prove the downloaded list by reading right to left, so you can prove the ancestors well you download the list


### 2025-05-02

**kolbyml** 19:56
[attachment: image.png]

**kolbyml** 19:57
Our coverage is getting a bit low on the history network, yikers


### 2025-05-05

**acolytec3** 19:13
When OFFERing ephemeral headers, only bridges are expected to offer the 8 headers worth of padded depth (i.e. most recent header + 8 previous ones), right?

**acolytec3** 19:14
As an individual node, I can just offer whatever list of headers I get when I accept an offer for the most recent set of headers, right?

**acolytec3** 19:15
So say I am OFFERed only a single header (i.e. most recent header) and it matches with my current head as known from the Beacon network, I'm okay to only offer 1 ephemeral header to other peers, right?

**kolbyml** 19:35
If a node is offered

x -> x - 1 -> x - 2 -> ... x - y

And a node accepts an anchor lets say `x - 2`, the node accepting should re-gossip `x-2 to x - y`

- `x` is the latest header the bridge is aware of
- `x - 2` is the latest head you are aware and is anchored via your oracle

**kolbyml** 19:36
You have to regossip the whole range `x-2 to x - y` even if you only accept a subsection of that range. `x-2` is the anchor in this case, but the anchor you choose could have been anything

**kolbyml** 19:39
in this case  you would be offered 9 headers, you already have 8 and there is 1 new one, you would only accept the new one, you would then regossip all 9

**milos88** 19:42
I would agree with tihs being the expected/default behaviour. But is there anything agains node gossiping `from x-2 to x-y-2`? (basically the same number of blocks that it was offered)

**kolbyml** 19:44
We already have a padding for redundency why would we need an even bigger padding?

**milos88** 19:52
I'm not saying we _need_ it. I'm asking if it would be bad if we would do it?

**milos88** 19:53
And why we would do it, specifically because we stripped some redundancy from the initial offer by not accepting it

**milos88** 19:53
Either way, I'm fine with whatever, I don't have strong preference.

**kolbyml** 19:56
I don't think it would be bad per se  just not needed

**kolbyml** 19:57
as this isn't a mechanism for backfilling, but the utility of the padding if I understand it was if there was momentary outages on a node for some reason.

**deme1744** 20:05
Ah, so this +8 padding is in every case? That is, also just a single block update? I had not interpreted the text like that before, but I can see that now.

**deme1744** 20:06
I guess it makes sense, normally nodes would not accept all those anyhow.

**deme1744** 20:09
"So normally this would be 1 header, unless a re-org occurred where multiple would be included. An additional 8 header's content keys, MUST be included in the Offer message as padding."

This sentence made me originally interpret it as minimum 8 additional headers when a re-org occurred.

**kolbyml** 20:10
It is more so `1 + re-org-depth + 8`

**kolbyml** 20:10
So most of the time the re-org-depth would be 0

**deme1744** 20:10
Ah, I see.


### 2025-05-11

**fearlessfe** 07:17
In the offer post-shanghai block header test case in hive
1. store the `historical_summaries_with_proof` with epoch 364328 in beacon network
2.  offer `header_with_proof` content entries

when validate the header, we should get `historical_summaries_with_proof` from beacon network with contentKey, we should know the epoch of `HeaderWithProof`
In trin,  epoch = `HeaderWithProof->Proof->Slot` / 32 (slots per epoch), but I think the epoch is not equal to 364328, so how they get the right `historical_summaries_with_proof`

**kolbyml** 07:36
The epoch the HistoricalSummaries were generated in doesn't change or affect proving

**kolbyml** 07:38
<https://github.com/ethereum/trin/blob/fd0b3c19c20c68059370a51d9b433ed34daa0591/crates/validation/src/historical_summaries_provider.rs#L34-L37> this is how you would convert the HeaderWithProof's slot to the respective index of the HistoricalSummary within the HistoricalSummaries

**kolbyml** 07:41
The HistoricalSummaries at epoch 364328 contains 666 HistoricalSummary's if my math serves right, which is able to prove up to the fork boundry for Electra

**kolbyml** 07:41
You should always be using the latest HistoricalSummaries you store

**kolbyml** 07:42
As HistoricalSummaries are just an appending list of anchors to prove against

**fearlessfe** 07:44
When there is no data in cache, we should get from HeaderOracle, send json rpc with contentKey
```
let content_key =
            BeaconContentKey::HistoricalSummariesWithProof(HistoricalSummariesWithProofKey {
                epoch,
            });
```
And I think if the epoch in contentKey is not 364328, there will no response,

**kolbyml** 07:45
Your storage code should return the latest HistoricalSummaries you have

**kolbyml** 07:46
`SELECT epoch FROM historical_summaries WHERE epoch >= (?1) LIMIT 1` this is what we do

**kolbyml** 07:49
Ops I meant `SELECT value FROM historical_summaries WHERE epoch >= (?1) LIMIT 1`, but same idea

**fearlessfe** 07:50
Got it, I will check our beacon network


### 2026-07-20

**nixo.eth** 22:08
this channel hasn't been used in ~14 months. if no one has any objections, will archive in ~48 hours

