# #withdrawal-methods

Eth R&D Discord, category: Consensus R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2020-08-27

**djrtwo** 13:26
Hi all! As prompted by some discussion around a recent tweet by <@!273808422753796097> (https://twitter.com/VitalikButerin/status/1297676370936344576), we've added this channel to discuss the future of validator withdrawals.

In general, this will require a new `WITHDRAWAL_PREFIX` (e.g. 0x01, 0x02, ...) and specified logic on how (and where) it would be handled.

cc: <@!591364117592539137>

**ryg9705** 13:38
Do I get that right that the benefit for the end user would be that he or she can get to his or her ETH rewards in ETH 2 Phase 1.5 (The Merge) rather than ETH2 Phase 2?

**djrtwo** 13:38
no

**djrtwo** 13:38
the benefit for commiting to a contract-based withdrawal scheme today would be that people can use more sophisticated ownership models for withdrawal credentials today

**djrtwo** 13:40
the 0x00 withdrawal prefix is just a BLS signing key.
If we commited today to a new withdrawal prefix that _will_ be honored via some predetermined mechanism on eth1 (likely the addition of an opcode to consume a wthidrawal from the beacon chain) then people could use that logic

**djrtwo** 13:40
the tough parts are (1) defining a standard today with imperfect information about the future and (2) writing an EIP in such a way that there is a social commitment to implement it on eth1 when the merge happens

**jgm** 13:41
I'd be inclined to preceed this with a "change withdrawal credentials" operation.  That would give some surety that validators can move to a smart contract-based approach without the pressure to do so at the moment they start staking.

**djrtwo** 13:42
interesting approach! trying to think if there are any security issues here

**djrtwo** 13:42
I suppose the owner of the bls key has all the power anyway so having them change the withdrawal method isn't really giving them more power

**djrtwo** 13:43
other than the power to revoke or nuance their power

**jgm** 13:44
The only concern it brings for me would be that pepole would probably use it is a back-door transfer system, and then we'd have to worry about chain rollbacks.  As such, I wouldn't suggest bringing it in right at the beginning of the chain but a little later down the line.

**djrtwo** 13:45
indeed

**djrtwo** 13:45
interesting transfer system!

**djrtwo** 13:46
I'm inclined to more concretely define this (potential) standard and assssing the risks before figuring out how it would be 'deployed' on eth2

**ralexstokes** 15:48
<@144468805697929216> how does a “chain rollback” figure in? I’d imagine operators will wait for finalized “change withdrawal credentials” operations before acting on them

**djrtwo** 15:48
emergency rollback in early days of eth2

**djrtwo** 15:48
if there are no transfers, that is much more of an option

**ralexstokes** 15:54
the concern here being that if i transfer i may just walk away from my staking concerns and then under rollback i'd not be available to continue my duty

**ralexstokes** 15:54
whereas w/o transfers my stake holds me accountable for the foreseeable future

**djrtwo** 15:55
no, the concern being that a rollback could essentially trigger a double spend

**djrtwo** 15:55
or undo some sort of user to user tx

**ralexstokes** 15:55
ahok

**ajsutton** 21:05
If changing withdrawal credentials was used as a transfer mechanism you'd likely wind up with two people having the signing keys then.  And the original owner would no longer have anything at stake.
Potentially works for custodial staking services though.

**jgm** 22:09
And non-custodial staking services, but yes it wouldn't work if the original owner held both keys.

**djrtwo** 22:10
seems like more of  a viable strategy for exited vals

**djrtwo** 22:10
hmm

**jgm** 22:11
The primary purpose of my suggestion was to allow someone to change their withdrawal method, so if it doesn't work for transfers I don't see that being a significant downside

**djrtwo** 22:12
right

**jgm** 22:14
(Been thinking about this a bit, there are fair few wrinkles in allowing withdrawal to a smart contract, or in general to an ETH1 address.  A lot depends on how ETH2 finalizes ETH1; do we have any docs with current thinking on this?)

**djrtwo** 22:21
in the phase 1.5, eth2 just builds eth1 chain as a shard. it is first crosslinked into the beacon chain and then finalized

**djrtwo** 22:21
eth1 will have access to "system" level opcodes about the beacon chain

**djrtwo** 22:22
from there, you could imagine a TX that "consumes" a validator that is "withdrawable" and has the special `0x01` prefix into the specified contract

**djrtwo** 22:22
the accounting on triggering that "consumption" back to the beacon chain might be tricky..

**djrtwo** 22:22
yes things to think through

**djrtwo** 22:22
standard BLS withdrawals will need this thought through to a certain extent as well

**jgm** 22:29
Thanks.  I'd assume that the BLS withdrawals would be some sort of (ETH1 address, BLS signature from withdrawal key) operation.

If the withdrawal credentials are appropriate you could perhaps push the balance directly the validator becomes withdrawable?  If we aren't going to allow recycling of withdrawable Ether in to new validators it seems like the manual withdrawal is an unnecessary step (unless we have a good reason to keep the withdrawable Ether sitting in the validator until the smart contract asks for it).

**djrtwo** 22:30
> I'd assume that the BLS withdrawals would be some sort of (ETH1 address, BLS signature from withdrawal key) operation.
yes, it'd have to be. but at the same time, the eth1 shard chain needs to be able to prevent "double withdrawals" and maintain some sort of bitfield or other data structure to remember consumption of a withdrawal

**djrtwo** 22:31
>  push the balance
This is possible, but would need a max per block if it were an auto system operation instead of a gas-limited operation


### 2020-08-28

**darcius** 00:35
<@!291925846556540928> Many thanks for creating this channel and getting the discussions going. Being able to have ownership models for withdrawal credentials today baked into a smart contract would be an absolute game changer imo. At Rocket Pool it's our single biggest centralising issue that could be solved entirely with this approach, so we'd be more than happy to help out with it wherever we're able <:simpsonhappy:405668432147775488>


### 2020-08-31

**jakepospischil** 00:03
<@!144468805697929216> I initially had similar thoughts around automatically pushing the validator balance to the ETH1 address when the validator becomes withdrawable.

However, I think this method could make it difficult for dApp developers to reliably discern whether the validator balance has actually been withdrawn to their contract and handle the event appropriately. If the contract balance simply updates at some point, how do you know where it's come from? It could just as easily have come from a contract with an ETH balance which has been self-destructed to your contract's address.

In contrast, a "pull" method gives the dApp developer complete control over the mechanism, so they can be certain that a validator withdrawal has actually been processed.

**jakepospischil** 00:11
.
Also, my 2c on a "change withdrawal credentials" op - this is a pretty interesting idea, but I think (at least for our use case), a commitment to a specific ETH1 withdrawal method carries a lot more weight and is an important piece of the puzzle - as opposed to a mechanism which only allows for such a method to *maybe* be implemented in future.

If there is no guarantee of / commitment to ETH1 withdrawals being supported, nobody can build platforms which take advantage of that concept for trustless validator pool withdrawals. You would always need to build with the assumption that they won't be supported, and implement some centralized / custodial withdrawal system first.
.

**jakepospischil** 00:18
> standard BLS withdrawals will need this thought through to a certain extent as well
<@!291925846556540928> Pardon my ignorance, but how are standard BLS withdrawals affected by this concept? I assumed that a different withdrawal prefix would flag a completely separate / unrelated withdrawal method and the beacon clients would (presumably) check this byte and run entirely different logic depending on its value. Is this not the case?

**jgm** 07:19
<@!332037095482720256> no reason the transfer couldn't trigger a call to the relevant contract with well-known parameters.

As for the commitment to an ETH1 withdrawal method, the problem isn't making the commitment as much as defining the method.  2 months or so before mainnet launch, seems like a very short time to work through all of the various possibilities, interaction with how phase 1.5 is likely to work, fallbacks in case it changes, _etc._ and have something set in stone.  The point of being able to change withdrawal credentials is that it would allow whatever is worked out in the future to become available to all, without the time pressures to build it right now.

**jakepospischil** 07:22
<@!144468805697929216> Cool, wasn't sure if it was possible to trigger a call using that method but if so, that sounds good :)

Re: the withdrawal method, as long as there is a commitment to supporting eth1 withdrawals, wouldn't the credentials basically look the same regardless of the implementation? I figured it's basically a given that they would consist of a specific prefix byte followed by 20 bytes for the eth1 address, plus padding. Am I missing something which would potentially make this more complex?

**jgm** 07:25
Well what would the ETH1 address be for?  A deployed smart contract?  Without knowing the requirements for the smart contract how would it be deployed?

**jakepospischil** 07:36
Right, sorry I see what you mean yes. I was picturing a "push" method with no call / opcode etc, but that doesn't really make sense given the requirements

**jgm** 07:46
If you have any ideas about your requirements for this, it would be great to note them down here.  At current I think this is more of a "wouldn't it be nice if..." and some specific use cases would allow this to be firmed up

**jakepospischil** 07:55
I suppose that depends on your perspective. It probably isn't necessary for most use cases, but for a truly decentralized staking pool it's basically mandatory. Trustless withdrawals split between multiple parties aren't viable using BLS withdrawals as per the current spec. So without something like withdrawals to smart contracts, we get forced into centralized solutions like professional custody providers or similar.

**jakepospischil** 07:55
Granted, a "change withdrawal credentials" mechanism would at least allow us to move to a decentralized withdrawal mechanism at some point in the future, but probably doesn't inspire much confidence in our user base for phase 0

**jakepospischil** 07:56
I suppose it would be a matter of bringing that possibility forward rather than having to wait until phase 2, when BLS pubkeys could (afaiu) represent smart contracts on eth2 shards

**jgm** 08:00
Sure, sorry my point was more that this has more been discussion around an idea, rather than something that is being drive by concrete requirements.  I'm all for seeing this as soon as practicable, but it's hard to consider the implications of it without having a firmer idea of what it's trying to achieve.

I guess I could start off with some off-the-top-of-my-head thoughts.  I'll leave the method of triggering the smart contract, and consider the function signature.  We'd want:

  - the amount of Ether sent (should be in `msg.value`)
  - the validator from which the Ether was sent (index?  pubkey?)
  - if the validator had been slashed
  - some sort of chain identifier from Ethereum 2, in case of forks (fork_version is a possibility, although that changes so the smart contract would need to be kept up-to-date)
  - anything else?

**jakepospischil** 08:01
Sorry, I'm with you now, yep 🙂

**jakepospischil** 08:03
that sounds like a pretty comprehensive list to me, although I'm coming at this primarily from the POV of a dApp developer, so I'm not as intimately familiar with the eth2 internals as probably most others in this channel

**jakepospischil** 08:03
validator pubkey makes the most sense to me, although I suppose there would be no harm in passing index as well

**jakepospischil** 08:05
possibly for the sake of being thorough, `withdrawable_epoch` might be useful to some as well? but can't imagine that we would use that ourselves.

**jgm** 08:06
If it's cheap then a dump of the validator struct may be a good idea.  Basically gives the history of the validator as it moved through its lifecycle, which may be useful to some.

**jakepospischil** 08:07
yeah that makes sense

**jakepospischil** 08:07
perhaps it would also be useful to have genesis_fork_version as well as current fork_version too

**ajsutton** 08:31
Genesis validators hash has become the defacto identifier of eth2 chains.

**m.kalinin** 12:25
Are we locked in with a particular BLS withdrawal scheme? If not, we could use `withdrawal_credentials` to authorise the withdrawal whatever withdraw scheme we end up with.

**jgm** 12:30
The idea is to lock the withdrawal recipient to be an Ethereum 1 smart contract, so the withdrawal credentials would have to reflect that.

**m.kalinin** 12:49
why is it important for withdrawal credentials to reflect that?

**jgm** 12:50
If the Ether is guaranteed to be returned to a smart contract then its distribution is defined by the rules of that smart contract, allowing for trustless staking pools (for example).

**m.kalinin** 12:52
what if this smart contract would be specified in the withdraw operation?

**jgm** 12:55
That would require trusting the holder of the withdrawal credentials to enter the "correct" address in the withdraw operation.

**m.kalinin** 12:58
doesn't trusting to a staking service already implies that?

**jgm** 13:04
Pooling doesn't necessarily imply a service, or trust.

You could have two people with 16 Ether each.  One runs the validator, so they hold the validator key.  But the funds return to the smart contract, where the first 16 Ether plus 1/3 of the value above 32 Ether goes the the person not running the validator, and the rest goes to the person running the validator.

Just an example, but the type of thing that this would enable (to be fair, I run a service to which the above doesn't apply so I may be misrepresenting something).

**m.kalinin** 13:17
I am not sure about the example. It seems that we would need a pair of withdrawal credentials to implement it. We need a particular destination, this is reasonable. What I was thinking about is to have a flexibility in at least contract address if we're talking about Eth1 withdrawals. Though, if it were a system contract processed by Eth1 node then this flexibility doesn't make much sense.

**m.kalinin** 13:22
What I was thinking about is since we can't foresee now how the exact scheme looks like then let's just keep it flexible. Probably, we can submit Eth1 address in withdrawal credentials but it's hardly possible to add anything other than that before we have a prototype for exact Eth1 withdrawal scheme.

**jgm** 14:41
Sure, we discussed allowing the withdrawal credentials to be updated as a separate operation and that would tide us over until we had a full specification.  But that wasn't going to be helpful to those who want to deposit early in phase 0 but still have some amount of surety that the current holder of the withdrawal credentials won't run off with their funds.

**m.kalinin** 14:51
Which key is going to be used to sign withdrawal credentials update?

**djrtwo** 14:51
if we did that as an operation type, it would have to be withdrawal keys

**m.kalinin** 14:53
in this case, don't we face with the necessity of trusting to the holder of withdrawal key?

**schone_wizard** 14:56
Excuse me for asking the same question I did on <#598292067260825641> but what was the technical reason withdrawal to eth 1 chain weren’t possible with eth2 phase 0?

**schone_wizard** 14:57
Like how did that decision come about

**djrtwo** 14:58
Early phases of eth2 do not require consensus changes on the existing chain. This allows us to bootstrap the new consensus mechanism without encumbering the existing tech. Only when its ready to drive the consensus of the current chain will breaking changes need to be made

**djrtwo** 14:58
This allows for eth2 to move rapidly while derisking the existing infrastructure

**jgm** 15:01
<@!425572898787426305> May be worth summarising where we are so far:

  - having withdrawal credentials being an ETH1 address allows smart contracts to receive validator funds on withdrawal
  - to do so, we need to define (at a minimum) the function that would be called on withdrawal, the method of withdrawal (manual or automatic), and ensure that it will work with whatever ETH2->ETH1 integration we end up with
  - because this isn't fully defined as yet, the idea of allowing withdrawal credentials to be updated was mooted to allow the second point to be fully fleshed out without the pressure of requiring it before phase0 goes live

That's pretty much it.  As of the point that we can have an ETH1 address suppplied as part of a validator deposit that would obviously be the preferred way to go, but until then the ability for users to decide if they want to trust the withdrawal credentials holder short-term until the ETH1 interface is finalised could be a half-way house.

**m.kalinin** 15:12
Thanks for the summary <@!144468805697929216> An op to change withdrawal credentials looks like a temporal solution then until we have withdrawals to Eth1 settled down. Am I right?

**jgm** 15:14
Yep

**m.kalinin** 15:20
What worries me for a little bit is that after this operation removed there is no room for a bug in withdrawal scheme cause withdrawal credentials will be tightly coupled with the scheme. And if any vulnerability or bug is found at some point in time there will be no way to switch the scheme other than hard fork

**m.kalinin** 15:21
* to switch the scheme for already made deposits

**jgm** 15:56
We don't need to do implement the "change withdrawal credentials" operation until we've finalised the scheme (or at least, there will not be a lot of use to carry out the operation until we've finalised the scheme).  And yes, if there's a bug in the scheme that's a problem, but then that's always going to be the case and as long as we the time to work through it we should be able to reduce the risk.

**m.kalinin** 17:19
Automatic withdrawals could potentially add more risk in that regard

**jgm** 18:13
Yep

**jakepospischil** 23:08
would automatic withdrawals also involve more complexity wrt paying gas fees etc? intuitively it seems like it could be difficult to figure out how gas is paid when an automatic withdrawal hits some  `eth2receive` method. e.g. do we subtract the gas cost from the validator balance and give that to the miner who includes the block (... if so, I assume this has implications on using `msg.value` for the withdrawn balance)?


### 2020-09-04

**darcius** 05:15
<@!144468805697929216> Where abouts would you be leaning on the pull/push approach for withdrawals? I can see some benefits to automatic, such as integrations into defi platforms where a human wouldn't be required to action the process and it "just happens" when the node logs out, but generally a pull method is safer and better understood among dapp developers.

**jgm** 05:34
<@!405158743920345128> main reason for push is around the simplicity of ETH1/ETH2 interaction.

If ETH2 pushes withdrawals at the time they become possible it could update its own state and the push happen as some sort of notification in the consensus metadata so that ETH1 picks up on it.  If it's pull then there needs to be some way of ETH1 querying and updating ETH2 state, which seems like a harder problem to me.

This does, however, assume quite a bit about how ETH1/ETH2 interactions could occur.  I'm not particularly pushing for one method over another, but if one has simplicity (and hence time to deployment) benefits it probably makes sense to move in that direction.


### 2020-09-07

**dapplion** 15:05
Would adding the "change withdrawal credentials" operation require significant changes to the spec?

**dapplion** 15:36
If I understand correctly the entire withdrawal process (both for regular BLS and hipotetical smart contract addresses) is quite unknown. The problem with the latter is that since you are commiting to a specific smart contract code your future-proof maneuverability is reduced.

**dapplion** 15:38
I imagine all solutions would require some jump of faith. So that exists an implementation in the future to make the solution work. If a sound scheme is proposed here, how much research and testing do you think it would be necessary before adoption?

**okyne** 15:50
Can I also jump in here and weigh against the 'edit withdrawal address' option if it's to be the validating key that has this power? I'm developing centralised staking as a service tooling for eth2, and an important design constraint is that clients will generate and mind their own BLS withdrawal addresses, and the centralised staking party will only control the validating key. That means the centralized validator can either continue to stake, or exit staking, they cannot otherwise screw around too much with a clients funds (bar getting intentionally slashed, which triggers an exit). If the ability for a validator to change it's withdrawal address was added, the staking pool could now exit scam with users funds by updating the withdrawal address to a key they (or a hacker) controls. This increases the risk of a hack and also increases the custodianship of the system which can have legal complications too. 

I would vote for defining a push-based system from eth2, where the withdrawal would call a known function method with a known set of params (validator details), and allow the Eth1 side to handle the complexity of it. If we wanted to go further, we could copy things like the ERC721 safe receiver pattern, and add spec to the deposit verification work underway that if the `withdrawal_credentials` prefix is 0x1, the contract address is checked to have interfaceID `safeWithdrawFrom(address, data)` or whatever it would be. That said, I don't see this as feasible before the current Phase 0 go live, so I would suggest it be added in a fork when it's ready. Mainly, I just don't want the edit withdrawal address option added, as this adds more trust to the validators, not less, despite it making things more adaptable.

**jgm** 16:17
> Can I also jump in here and weigh against the 'edit withdrawal address' option if it's to be the validating key that has this power?

It would require the existing withdrawal key to sign such an operation, otherwise it wouldn't be very secure.

**dapplion** 16:21
The eth1 address in the withdrawal crendentials could also be an upgradable DAO governed by the depositeers. When the withdrawal mechanism is defined, then upgrade to a contract with the required interface and functionality.

**okyne** 16:36
<@144468805697929216> just making sure 🙂 That's quite a bit different than how the deposit contract currently works.

**jgm** 16:38
The deposit contract doesn't bother with a signature related to the withdrawal credentials, because if a user isn't happy with them they simply won't sign the ETH1 transaction.

**okyne** 16:50
Agreed. And to keep the withdrawal address as cold as possible I suppose. Either way, withdrawal key driven or validator key driven, I think the ability to edit a withdrawal address reduces the determinism of the staking system and thus makes it harder to tokenise and trade the derivatives of the staking rewards, so I would lean away from the ability to update, and target having the ability to specify an eth1 contract address only when it's good and ready to go in. What about Eth2 contract addresses while we're on the topic? No need to require contract withdrawals to go only to the eth1 shard when we have 63 other execution enabled shards they could go to. Would the regular BLS address suffice for those shards or would it need a third prefix type? Not sure if there is an EOA vs Contract address distinction in Eth2.

**jgm** 16:52
There's nothing I'm aware of that is defined well enough to be able to confirm that a particular set of withdrawal credentials will point to a particular contract, given the open questions still around phase 2.

**jgm** 17:01
> I think the ability to edit a withdrawal address reduces the determinism of the staking system and thus makes it harder to tokenise and trade the derivatives of the staking rewards

Whomever holds the private key is going to be able to do whatever they want with the funds.  The point of having the ability to change withdrawal credentials would be to hand over control of the funds to a smart contract, once the appropriate interfaces are defined.  So it doesn't increase the risks, but does give a method that could reduce the risks.

**okyne** 17:23
> So it doesn't increase the risks, but does give a method that could reduce the risks.
Okay I can agree with that. How I see it is right now you can assume a withdrawal address cannot change, but with the transferable withdrawal address in place, you would need to go further to assume it cannot change, first you would confirm the withdrawal address is in fact a contract, then you must look at the source code of this contract to be assured that it doesn't have any proxy pattern in place nor the functionality to execute the transfer of a withdrawal address a second time (perhaps by an `onlyOwner` method that could be used as an exit scam), you would also need to confirm that there are no selfdestructs in the contract to make sure you're not being fooled by a `create2` contract. More work to confirm the immutability of a contract, but it can still be confirmed, and in that case, can be trustlessly used for derivatives on the rewards. I retract my objection to transferable withdrawal addresses. 🙂

**eduadiez** 17:32
Does anyone know what was the reason why "change withdrawal credentials" wasn't part of the specs from the beginning? simplicity? As <@!688748669268132001> has mentioned I believe this requires significant changes to the specs. <@!144468805697929216> Have you evaluated what changes this would mean?

**jgm** 17:55
<@!437235496071069698> not sure it was ever considered.  It's only being brought up now to bridge the potential gap between the launch of phase 0 and a secure definition of requirements of the contract at the supplied ETH1 address.


### 2020-09-08

**tsudmi** 15:11
Hi guys, I think the idea is awesome, and having something in place before phase 0 would be great. I also think that getting provenance of the funds is possible without sending additional data about the validator to the contract. 

One possible way is to deploy a minimal proxy contract (see https://eips.ethereum.org/EIPS/eip-1167) for every validator and use the proxy address as a withdrawal destination for that specific validator. This way we can keep the implementation of validator withdrawal to ETH1 address very simple (just call `receive` function of the contract).

**djrtwo** 16:05
The simplest commitment that could be made today to this scheme is that the ETH and a gas allotment would be passed along to the eth1 addr specified in the withdrawal credentials. The actual destination addr/contract would not have any sophisticated functionality/knowledge about it being an eth2 withdrawal. The entry point immediate prior would handle such complexity (e.g. a TX to a system "contract" that consumes a withdrawal and forwards the ETH/gas to the destination addr).

In such a case, due the gas accounting, a "pull" would make most sense. As in some external account on the eth1 shard chain would trigger the withdrawal TX that then hits the destination ADDR.

If account abstraction exists, the withdrawal ETH could actually pay for it's own gas, but that is neither here nor there on this proposal

**djrtwo** 16:34
This does have the downside of the contract not "knowing" if the ETH received is actually from a withdrawal or not. This may limit some designs, but I'm not immediately seeing the particular downsides.
Does anyone have an instance of a withdrawal contract design that would be limited by not knowing if the funds received were from a withdrawal?

**jgm** 21:11
<@!291925846556540928> would a pull system be able to complete the withdraw operation within the scope of the transaction _i.e._ end the call with the relevant funds on its balance?  Or would it take a few slots for the state on the beacon chain to be updated and the funds released?

Regarding not knowing if the funds were received from a validator, I think the question is more _which_ validator.  Validators aren't going to be directly fungible: validators can start at different times and have different performance, resulting in them having   different balances.  A staking pool contract would keep track of who put what in to a given validator so that it can apportion the funds back the users on return.  For it to do that, though, it would need to know for which validator it is receiving funds.


### 2020-09-09

**jakepospischil** 00:04
Having a "system withdrawal contract" at a fixed address to call to perform eth1 withdrawals (and to receive withdrawn funds from) sounds like it would solve a lot of problems. And makes a lot of sense given the symmetry with the VRC.

Would it make sense / be possible for validator balances to be pushed to the system withdrawal contract while updating some mapping of `withdrawalAddress => balance`? This way, we could design contracts which simply pull their allocated balance within the scope of a single transaction (and the caller would pay all their own gas costs). All we need to know ahead of time is:
- The address of the system withdrawal contract
- The method signature of its "withdraw" method

Re: not knowing which validator funds are coming from - could we maybe specify an interface which validator contracts must implement, which gives them this information? Something like `function receiveValidatorBalance(bytes memory _pubkey) external payable`

**jakepospischil** 00:08
.
Even if a system in which withdrawals are performed atomically isn't possible, it would still be nice to have the funds come from a known, fixed address. This way, we can implement a `payable` method which reverts if `msg.sender != ETH2_WITHDRAWAL_ADDRESS`. Then we have confidence that funds are actually coming from a withdrawn validator and not from some malicious actor trying to trigger our withdrawal logic with an incorrect balance.


### 2020-09-16

**darcius** 05:00
> This does have the downside of the contract not "knowing" if the ETH received is actually from a withdrawal or not. This may limit some designs, but I'm not immediately seeing the particular downsides.
> Does anyone have an instance of a withdrawal contract design that would be limited by not knowing if the funds received were from a withdrawal?
<@!291925846556540928> 

If memory serves, this is the way it was in the old Casper contract if you registered a contract address as the withdrawal address and that worked fine back then. Only addition to that which ties into what <@!332037095482720256> said above, is that back then you could use a smart contract to determine if that validator had indeed finished staking and you could naturally assume that the received ETH was from it. Currently a smart contract wouldn't be able to do this, so if that contract received ETH from anywhere, it wouldn't know if that ETH was sent from the validator exiting and then how to act accordingly since it doesn't know if it was from ETH2 or another user trying to trick the contract.

I think an interface method or even as <@!332037095482720256> suggested, a from address that is known to be from ETH2 would be ideal and still quite light to implement from a dapp perspective. Honestly whatever is the easiest and quickest from both sides would get a huge thumbs up from me given how majorly helpful this would be for ETH2 <:simpsonhappy:405668432147775488>

**djrtwo** 20:56
Designing anything at this point that involves any firm commitment to the eth1 scheme other than "ETH ends up in the addr specified by the withdrawal credentials" would require much more thought/time than I think people are willing to take to make this useful before mainnet.

**djrtwo** 20:57
I personally haven't been able to give this the time it needs. For it to get some more serious consideration, one of the interested parties should probably write up a design doc detailing the few methods discussed and the apparent trade-offs at this point in time


### 2020-09-26

**pintail_xyz** 22:17
If there isn't the time now to agree on the best mechanism (although I would argue something this important is worth delaying for), would it not be at least worth stating an intention that withdrawals will be possible as the next stage after beacon chain launch? i.e. a "phase 0.5"?


### 2020-09-27

**ethking6477** 06:26
<@!466048602326695938> Agree 100%, it's so useful and has really been a missing piece that would help so many use cases out in ETH2.


### 2020-10-11

**alon.ssv.network** 12:45
Great thread everyone!
On the point of being able to change the destination eth1 address, i think it might be absolutely necessary. 
eth1 contracts might have vulnerabilities in them which might require them to be changed. We have enough examples the past few years. 

Being able to change the target eth1 address, IMO, is a security concern. I wouldn't want to get stuck with a compromised contract i can't change.


### 2020-10-20

**.vshvsh** 17:59
hey! Vasiliy from Lido (lido.fi) here. We think it's an absolutely crucial feature, and I just made a comment in an issue to lay put our reasoning: https://github.com/ethereum/eth2.0-specs/issues/2040#issuecomment-713037071

**.vshvsh** 18:02
TLDR we think that  the only credible competition to staking derivatives is custodial liquid staking on exchanges;  and refusing to add a mechanism for staking derivatives doesn't help self-staking, but just pushes less technical people to use more centralized exchanges.

**jgm** 18:58
Someone needs to build out a plan for how to handle this on the ETH1 side, though.

**.vshvsh** 19:07
Eth1 has upgradable contracts

**.vshvsh** 19:08
That's how we are handling this

**.vshvsh** 19:09
You can't make a good contract for withdrawals when no one is sure how exactly it's going to work but you can make a placeholder that's going to be upgraded when phase 1.5+ is out

**jgm** 19:47
The problem is, if there is no definition of what is required then there is no guarantee that users will definitely deploy upgradable contracts.  They may use an unupgradble contract, or supply an EOA.  In those situations the staked Ether is lost.  Which is why some sort of definition is required so that users know the expectations on them when supplying an ETH1 address.

**.vshvsh** 20:14
I think withdrawals should and will be designed in a way eoas will work. Supplying credentials of a contract that can turn out bricked is on the supplier though


### 2020-10-21

**alon.ssv.network** 15:28
<@!144468805697929216> <@!240826102619176963> maybe it will be a good idea to setup a community call (together with someone from the EF) to start discussing this. I know that everyone are focused on mainnet but the sooner we start discussing a plan the better IMO.

**.vshvsh** 15:50
<@!345680403052625930> could you help with that?

**lsankar** 17:49
Seems like a good idea. Hosed with some other stuff atm, but can circle back here later this wk


### 2020-10-22

**alon.ssv.network** 15:50
I’ve talked with Carl, he suggested doing the call after mainnet.

**russell6361** 16:23
Does the Ethereum Foundation have a list of Custodians who can handle multi-key BLS cold storage?


### 2020-10-25

**emansipater** 22:13
I'll just chime in on this and say that I think it's important to figure this out pretty quick, because the one-way nature of deposits means that an early rush to deposit with a fully trusted staking pool that merely issues its own tokens will significantly sap demand for later introduction of trustless ones, at least until phase 1.5


### 2020-10-26

**alon.ssv.network** 08:13
> I'll just chime in on this and say that I think it's important to figure this out pretty quick, because the one-way nature of deposits means that an early rush to deposit with a fully trusted staking pool that merely issues its own tokens will significantly sap demand for later introduction of trustless ones, at least until phase 1.5
<@!695019898274840626> It might have the opposite effect "convincing" users that if their withdrawal key is set to a contract then they are using a trustless service, which they probably don't. 

Also, decentralised trustless poosl are still 6 months away from a viable testnet so even if we have this option it's still not there yet in terms of production readiness.

**emansipater** 15:32
> Also, decentralised trustless poosl are still 6 months away from a viable testnet so even if we have this option it's still not there yet in terms of production readiness.
<@!636950487089938462> true.

**russell6361** 15:36
is there a good place to go and see the ELI5 explanation of the trustless pool construction?

**pieterastra** 15:42
<@!636950487089938462> how do you define a decentralised trustless pool?
if a user controls their own validator keys and their withdrawal keys to a contract, isn't that as trustless as it gets? 
(maybe not completely as the contract could theoretically be 'upgraded' to one that steals the ETH it receives)

**alon.ssv.network** 15:56
> <@!636950487089938462> how do you define a decentralised trustless pool?
> if a user controls their own validator keys and their withdrawal keys to a contract, isn't that as trustless as it gets? 
> (maybe not completely as the contract could theoretically be 'upgraded' to one that steals the ETH it receives)
<@!687950695218937857> I guess an open network without a centralised (or semi centralised) point of failure will be a good definition. 
Basically, anyone can join the network as an operator or a user and no single entity in that network has a privileged authority/ position over any other entity.
An add-on on that will be a network protocol which has the right incentives and design to promote decentralisation of power.

**pieterastra** 15:58
so any contract upgrades would have to be done by a DAO, or something like that

**alon.ssv.network** 15:59
> is there a good place to go and see the ELI5 explanation of the trustless pool construction?
<@!336569819833040898> design goals in mind will be: stake any amount, no need to run infra (for the end user) and liquidity via tokenization of the stake

A pool network will consists of 3 parts
1) Pool level: a protocol to operate an eth2 validator keys in a distributed way  
2) Consensus layer that bids all the pools together (rewards, penalties, creation/ liquidation of pools, etc.)
3) Tokonomics to incentivise node operators to actually join the network instead of just staking solo

**alon.ssv.network** 16:04
> so any contract upgrades would have to be done by a DAO, or something like that
<@!687950695218937857> It's more nuanced than that. There are a few moving pieces in the life cycle of a pool, from creation to operation, to rewards/ penalties, to liquidation and anything in between. 
If one part is highly centralised it can compromise the entire network. For example, if you tokenise the stake and have a contract which manages that but that contract is controlled by a centralised entity than a big part of that network is centralised.
Another example will be enforcing network actions on individual pools like liquidation.

**pieterastra** 16:07
hmm, interesting points :)
I think bootstrapping such a decentralized network is a challenge

**alon.ssv.network** 16:07
It is

**alon.ssv.network** 16:09
Although you can have a design where both node operators and stakers can start small, we are looking into making it so a node operator can start with just 2 ETH and a staker with literally any amount.

**pieterastra** 16:11
That sounds really flexible.
I'm looking forward to seeing the various solutions you and other parties are working on 👍


### 2020-10-28

**.vshvsh** 07:00
My preferred solution to this would be a separate "withdrawal" contract that allows withdrawal credentials to claim withdrawals by calling an appropriate function. That option has a nice symmetry to deposit contract and sidesteps all potential compatibility issues - up to the point that withdrawal contract can even be made a first-class primitive in EVM if need be.


### 2020-11-09

**_0xuser** 23:07
What do you guys think about setting a date for submitting different proposals, and then having a call a few days afterwards?
Like November 30th for proposals and having a call on December 4th


### 2020-11-11

**alon.ssv.network** 07:31
I think we should realistically aim for beginning of next year. Most teams are busy until mainnet and then we hit the holidays.

**djrtwo** 15:26
Agree on the new year. there is also active R&D on the merge that should get some good progress done before end of year that will inform this


### 2020-11-14

**emansipater** 17:21
Hey all, I dropped a proposal on ethresear.ch for a "Dirt Simple Withdrawal Contract" designed to be deployable as fast as possible with essentially no development/design effort: https://ethresear.ch/t/dirt-simple-withdrawal-contract/8218

**emansipater** 17:22
I think sooner is better to give people the ability to start working on contracts which accept withdrawals, in particular so that we can have trustless staking pools as soon as possible.

**emansipater** 17:23
Thoughts/feedback welcome


### 2020-11-15

**alon.ssv.network** 05:52
<@!695019898274840626> Great initiative! 
I think my only worry is that is_final bit, I’d be hesitant to use it without knowing what a future contract will look like. Of-course you could always have an upgradable proxy contract but that complicates thing.

It seems to me that a lot will choose to stick with a non final address until things are more set and tested which kind of misses the point because now the user will need to maintain 3 keys instead of 1.

**emansipater** 11:00
There is no need for users to use the withdrawal contract at all if they just want to keep their existing deposit and withdrawal keys.  But obviously the is_final bit is needed to grant binding control over withdrawals for validators who have already been deposited.

**alon.ssv.network** 11:51
Say i bind my validator to some eth1 address and deploy a contract to that address for future use. If i made a mistake or a bug was discovered in later time i have no way of changing that contract. 
I could make it a proxy contract but that adds complexity and risk.

The idea, originally, behind setting up an eth1 address is to serve pools and other applications with the ability to fix a withdrawal method. I'm a little hesitant about that as it seems risky when you don't know and can't test the end result. 

(this goes to any implementation that sets a non changeable address)

**alon.ssv.network** 11:52
We develop a staking pool network which means i'm first in line waiting for this binding but it also comes with risk which i'm not sure i'd like to have

**emansipater** 11:55
Wouldn't the same concern hold for literally any programmatic pooling method that has control over funds? The advantage of DSWC as I see it is that the interface is kept to the literal minimum. You can never make it impossible to write bad smart contracts. But setting the requirements to be as simple as absolutely possible, and giving as much runway as possible to develop them, is the best way to permit good and safe contracts to be developed.

**emansipater** 12:20
And I should add that with the DSWC it is very easy to test your contracts by just sending real ETH to them (or GoerliETH on Goerli)

**alon.ssv.network** 12:29
> And I should add that with the DSWC it is very easy to test your contracts by just sending real ETH to them (or GoerliETH on Goerli)
<@!695019898274840626> We don't necessarily know how a eth2->eth1 transaction will look like.

**alon.ssv.network** 12:31
> Wouldn't the same concern hold for literally any programmatic pooling method that has control over funds? The advantage of DSWC as I see it is that the interface is kept to the literal minimum. You can never make it impossible to write bad smart contracts. But setting the requirements to be as simple as absolutely possible, and giving as much runway as possible to develop them, is the best way to permit good and safe contracts to be developed.
<@!695019898274840626> That's what i'm saying. It's committing to some futuristic thing that we don't yet know how it will look like.
Not sure if there is anyone working on the eth1<>eth2 merger here, maybe they did could shed some light on how the actual transaction will look like.
Maybe it's just me over thinking it, if we can commit to a simple value transaction than it could bee ok. Can we?

**jgm** 12:36
There is work being done in this area, but nothing concrete regarding solving this problem.  Best thing at the moment would be for people to clearly state requirements, as that way a solution would have a better chance of meeting them.

**alon.ssv.network** 13:09
<@!144468805697929216> i think you had a good draft in terms of requirements:

  - the amount of Ether sent (should be in msg.value)
  - the validator from which the Ether was sent (index?  pubkey?)
  - if the validator had been slashed
  - if the validator exited/ drained all the stake? 
  - some sort of chain identifier from Ethereum 2, in case of forks (fork_version is a possibility, although that changes so the smart contract would need to be kept up-to-date)

**alon.ssv.network** 13:10
I think most can get behind that.

**emansipater** 16:53
> <@!695019898274840626> We don't necessarily know how a eth2->eth1 transaction will look like.
<@636950487089938462> in the DSWC is included the specification that ether will be sent as a standard ether transfer to eliminate this uncertainty. I'm certainly open to the possibility of committing to something that includes more metadata, however the point of the DSWC is to minimize complexity so that development can begin immediately. My suggestion is that we do the DSWC first and then spend time developing the metadata version after that. That way those use cases which need more metadata can wait for that spec to be finalized, but those which do not will not be further delayed.

**alon.ssv.network** 17:29
I suggest we write in a single channel so the conversation will be in 1 place :)

I think that without a minimal metadata like suggested above it won't serve pool like applications which, if I read the conversations correctly, is the main reason for this in the first place.
I suggest we start from the use-case/ spec as suggested and then can specify what a solution would look like.

**djrtwo** 18:15
What does metadata enable that simple transfer fails at?

If the pool needs to operate with more granularity, it can create child contracts that are tied to individual vals or sets of vals

**djrtwo** 18:23
When merge, the notion of chain identifier will be merged

**djrtwo** 18:24
I see the desire for is slashed

That will be readable from beacon chain state when merge so contracts eventually can use this natively. I would say over engineering and passing in meta data or specifying how to read right now is too much of a commitment to an uncertain future

**djrtwo** 18:26
Without is-slashed, the user or pool essentially just gets the remaining amount and can distribute as normally. 

I suppose you could have special logic in the future to not reture slashed funds at all or something but given being slashed is already punished by the protocol this seems unnecessary in the majority of cases we might design for initially

**djrtwo** 18:29
Regardless of source contract, just assuming that eth comes in from somewhere via normal transfer to the spec'd 0x01 prefixed eth1 addr seems like it will give us 80% of what we want today and doesnt attempt to design and commit to things we cant predict before going down the merge rabbit hole for 3 or 4 more months

**alon.ssv.network** 18:30
The way i see it, given this option i'd probably use some proxy contract on that 0x01 address to have the ability to change things. That's equal to not using the is_final flag which is equal to having 3 keys to worry about rather than 2.

**alon.ssv.network** 18:32
I think what people expect is the ability to tie without a validator to an eth1 address for good but since we don't know what the future will hold i think most will set it to some placeholder which kind of misses the point.

**djrtwo** 18:33
I dont see how this doenst allow to "tie without a validator to an eth1 address"

**alon.ssv.network** 18:33
<@!291925846556540928> when do you think we can commit to the points above and bee sure it's implementable during the merge? are we talking a year? or 6 months. I think it can change the way we can approach it

**djrtwo** 18:34
I just assumed what this contract might do.  I think I was assuming wrong. Let me review first

**djrtwo** 18:35
😬

**alon.ssv.network** 18:38
> Maybe i'm overthinking it and we can make do with a simple value tx and that's it but i'm worried we are losing some important functionality. If say we can well define this transaction + make sure it's implementable during the merge i think it's worth waiting aa bit.

**djrtwo** 18:45
Ah, so this contract lets you change your credentials. Im not sure if there is a lot of value there. Pretty much, dont deposit if you arent comfortable with bls withdrawal creds, the ability to change them doesnt really signify trustlessness in any meaningful way

Instead, we need a new withdrawal prefix 0x01 signifying an eth1 addr

I think there are two things to do:

- specify how ether will be transferred somewhere when withdrawal (push  vs pull, etc)
- specify the opcodes to read about the beacon state or some sort of  meta data tied to the withdrawal tx

For the former, we can probably come to an agreement on this and do something very simple in the near term. Im pretty convinced this will open up a huge design space for pools and other custody options

For the latter, I dont really feel comfortable specifying this until much closer to merge

If we try to add meta data  to be carried by the withdrawal tx, similarly I dont see us be able to concretely commit to a design until nearer the rest of the merge is specified

**djrtwo** 18:46
I might be totally wrong, but I'm fairly convinced a majority of designs here can be handled with the simple tx method

**alon.ssv.network** 18:48
Mm ok so the second suggestion is really interesting. You saying let’s do a simple value tx but open up op codes to read data about it? Separate the two things?

**alon.ssv.network** 18:49
If so it still means anyone who wants to tie to a contract doesn’t know how those op codes will look like which makes it harder to actually set a 0x01 address

**djrtwo** 18:50
Im saying you can design many withdrawal contracts that dont care about those calls and you can do that today

**djrtwo** 18:51
Then nearer the merge, you can design contracts that do care about those calls using the opcodes

**djrtwo** 18:52
Using child contracts that a parent configured per validator, you can get pretty solid granularity  on withdrawal info

**djrtwo** 18:52
If thats what you need

**alon.ssv.network** 18:52
Ok.

**alon.ssv.network** 18:53
I’ll do some thinking how it fits in our design.. there are some challenges here. 

Other than pools, what other use cases people need this for?

**djrtwo** 18:57
There are probably a lot better custody options for eth1 addrs in general so I could see many just wanting a standard addr with final control

Smart contract wallets are increasingly used for security and functionality. Ability to have more sophisticated rules other than bls multisig and threshold  (e.g. gnosis safe)

And beyond that, better options for pools and multi-party setups

**djrtwo** 18:58
Chew on it. Would love to better understand the challenges sometime this werk

**alon.ssv.network** 18:58
> There are probably a lot better custody options for eth1 addrs in general so I could see many just wanting a standard addr with final control
> 
> Smart contract wallets are increasingly used for security and functionality. Ability to have more sophisticated rules other than bls multisig and threshold  (e.g. gnosis safe)
> 
> And beyond that, better options for pools and multi-party setups
<@291925846556540928>  for all that a simple value tx is probably enough.

**alon.ssv.network** 18:59
Btw, how will that tx happen? 
1) gained eth above 32
2) when actually exiting and withdrawing.
Is the eth1 address just passively receiving? Or is it a pull and if so with what key (eth1 or 2?)

**emansipater** 22:11
> Ah, so this contract lets you change your credentials. Im not sure if there is a lot of value there.
<@291925846556540928> one scenario this is extremely useful for is when multiple parties share a BLS key via some form of keysplitting.  So they can agree on a contract to divide funds and individual parties are assured of a secure outcome even if the others disappear. Meanwhile the parties can change the contract they have assigned so long as they all agree to the change.  You might say, the same is possible by just permanently setting a multisig contract or similar. But the main difference is that the EVM currently can't use BLS signatures. So this effectively gives BLS capability to the withdrawal contract before the EVM supports it

**djrtwo** 22:48
So there are two problems

(1) being able to initiate staking with an eth1 withdrawal addr (and thus contract / trustless support)
(2) being able to control the destination address with an 0x00 bls credential

I've always considered (2) as something that would happen via a message further down the line. This attempts to solve (2) in an immediate and dynamic fashion, right?

But it does not really aim to solve (1) directly, right?

**emansipater** 22:53
~~Correct, no attempt to solve (1).~~ Exits still have to be initiated with BLS sigs on beacon chain, and deposits still have to be initiated as normal. I think any other strategy would take longer to implement (unless someone else can think of a very simple way that I'm missing). *edited to clarify since yes it does basically solve 1, just with an extra step of having to pre-submit a final withdrawal address as noted in the message below.*

**emansipater** 23:23
Note however that one can commit to a final withdrawal address via the DSWC prior to making the deposit, which is almost as good imo

**djrtwo** 23:33
I see. yeah the pre-commit makes sense!

I have some notes on a different path. I'm afk for the rest of the evening, but will try to share them by mid tomorrow


### 2020-11-16

**jgm** 08:37
Surely updating the withdrawal credentials on-chain would be a simpler and more robust solution, here.

**dmitriishmatko** 10:44
<@!291925846556540928> when you say 
> Regardless of source contract, just assuming that eth comes in from somewhere via normal transfer to the spec'd 0x01 prefixed eth1 addr seems like it will give us 80% of what we want today and doesnt attempt to design and commit to things we cant predict
 I still not clear what do you mean by this prefix
So, you propose to use same `withdrawal_credentials` field we have, but instead of setting it to 0x00 + bls_pubkey, set it to some eth1 address limited to those that started with 0x01. Did I get you?

**dmitriishmatko** 10:47
ahh I see
> Instead, we need a new withdrawal prefix 0x01 signifying an eth1 addr
> 
> I think there are two things to do:

**dmitriishmatko** 10:47
So, same `withdrawal_credentials` field, but with eth1 address data, no additional calldata, no possible  changes, no 2nd key you should use on withdrawal

**dmitriishmatko** 11:45
Btw, do we have any proposals for eth1->eth2 gate system contract or opcodes? The idea is to call smth on eth1 shard to, say, initiate Validator’s exit (translates to Exit message in ETH2).

**dmitriishmatko** 11:50
Without callback it's pretty simple and could be a valuable tool for contracts.
If it is needed with callback, it's not that straightforward, but maybe still possible.

**djrtwo** 14:20
> Surely updating the withdrawal credentials on-chain would be a simpler and more robust solution, here
on which chain? meaning as an operation on beacon chain?

**jgm** 14:24
Sorry, yes

**djrtwo** 14:24
yes, I tend to agree. working on a simple proposal that relies more heavily on beacon chain ops. will share soon


### 2020-11-17

**jakepospischil** 00:30
> What does metadata enable that simple transfer fails at?
> 
> If the pool needs to operate with more granularity, it can create child contracts that are tied to individual vals or sets of vals
<@!291925846556540928>

The other consideration is being able to verify that transferred ETH is in fact coming from the beacon chain / is equal to the validator's deposit. If this was implemented as a simple tx, would it be possible to verify this? Or could arbitrary addresses send txs to the withdrawal contract which are indistinguishable from the real thing?

E.g. Say a staking pool wants their validator withdrawal contract to disseminate the received ETH to the appropriate parties and then destroy the associated validator contract on the eth1 chain - it would be extremely helpful to have some way to verify that the amount received is correct *on chain*. Not sure what the alternative would be, but seems like it would necessitate some kind of oracle system to commit beacon chain data to the eth1 chain to "confirm" the received amount?

**jakepospischil** 00:32
Or would there potentially be some special `msg.sender` value for txs originating from the beacon chain, say `0x000...000`?

**alon.ssv.network** 09:53
So i'm running ways to do basic creation/ liquidation/ withdrawal for a pools network having an eth1 as the withdrawal credentials. 
I think it's important to discuss who initiates the actual transaction? 
- In case of a simple transfer (say liquidating rewards) 
- In case of an exit/ slashing will the ETH move automatically or by pulling?

**jakepospischil** 19:47
> So i'm running ways to do basic creation/ liquidation/ withdrawal for a pools network having an eth1 as the withdrawal credentials. 
> I think it's important to discuss who initiates the actual transaction? 
> - In case of a simple transfer (say liquidating rewards) 
> - In case of an exit/ slashing will the ETH move automatically or by pulling?
<@636950487089938462>

I think it would be preferable if the mechanism was the same regardless of whether the exit was voluntary or forced (and this probably fits better with the beacon chain anyway since exits are processed the same way regardless).

Imo pull looks more useful than push, since it allows the contract to run arbitrary logic in the same tx which is sent to claim the reward.

**alon.ssv.network** 20:45
If it's pull than what key initiates the transaction? the eth1 key?

**alon.ssv.network** 20:46
If so it means we need mapping between validator <> eth1 address

**jakepospischil** 22:44
> If it's pull than what key initiates the transaction? the eth1 key?
<@!636950487089938462> Yeah that's what I would imagine

> If so it means we need mapping between validator <> eth1 address
<@!636950487089938462> Probably, although perhaps there are potential impls where this isn't the case - if running a beacon node alongside an eth1 node becomes a requirement there might be some async way to withdraw validator balance over to the eth1 chain within the scope of a tx 🤷 ?

At any rate, what I was picturing was something like:
- A global withdrawal contract at a fixed address on each network (similar to the validator registration contract)
- When a validator's `withdrawable_epoch` passes, if it's using eth1 withdrawal creds, the beacon chain pushes its balance to the eth1 withdrawal contract
- A mapping of `address => balance` on the withdrawal contract is updated somehow
- The eth1 address calls a `withdraw` method on the withdrawal contract to pull its balance (and if the eth1 address is a contract, it can do so in an internal tx and then run any additional logic it needs to)

I don't really know enough about eth1 internals and how the eth1 <> eth2 link will work to know how realistic an impl like that would be - just my take on what would be most beneficial for those using it.


### 2020-11-18

**alon.ssv.network** 11:07
How a transaction is initiated is important as a contract address can't sign a tx but a normal eth1 account can. That's something we need to think about

**emansipater** 13:11
I think the simplest assumption is that it's either pushed or anyone-can-trigger.  As long as we use the constraint I suggested ( https://ethresear.ch/t/dirt-simple-withdrawal-contract/8218/9?u=technocrypto ) of having the DSWC be the sending address for the funds, the timing is already controlled by the exit process so there is no inherent security requirement for anything else.  Of course there are lots of possible designs that could *use* something else, but they could wait for the full metadata version.

**jakepospischil** 23:35
> How a transaction is initiated is important as a contract address can't sign a tx but a normal eth1 account can. That's something we need to think about
<@636950487089938462> 

Surely if the eth1 address in the withdrawal creds points to contract, a normal eth1 account (with necessary perms) could initiate a tx to that contract, which in turn sends an internal tx to perform the withdrawal? Or is there a reason that wouldn't work that I'm missing?


### 2020-11-19

**alon.ssv.network** 05:30
> <@!636950487089938462> 
> 
> Surely if the eth1 address in the withdrawal creds points to contract, a normal eth1 account (with necessary perms) could initiate a tx to that contract, which in turn sends an internal tx to perform the withdrawal? Or is there a reason that wouldn't work that I'm missing?
<@!332037095482720256> we are then just replacing a BLS sig for an ecdsa sig. The idea was to point to an eth1 contract.

**jakepospischil** 05:32
> <@!332037095482720256> we are then just replacing a BLS sig for an ecdsa sig. The idea was to point to an eth1 contract.
<@!636950487089938462> Sure, but the contract can have enforceable logic for how it distributes the funds, unlike a signed withdrawal message broadcast to the beacon chain

**jakepospischil** 05:33
The method called by a regular address to trigger that doesn't even necessarily need to be permissioned

**jakepospischil** 05:33
(and tbf probably shouldn't for it to be truly trustless)

**alon.ssv.network** 05:34
I'm referring to how technically that will happen. Registering an key and verifying a signature against it is on thing, if we are counting on a pull method to a smart contract that's logic that has to be built into the bacon chain.

**jakepospischil** 05:34
yes, definitely

**jakepospischil** 05:35
I suspect any given solution will require logic to be built into both the beacon chain and the eth1 chain

**jakepospischil** 05:35
although not 100% on that

**jakepospischil** 05:36
definitely the eth1 chain at any rate, since we're talking about effectively minting new ETH to it with this proposal

**alon.ssv.network** 05:37
Yes, so now the question is do we feel comfortable to set an eth1 address as withdrawal without knowing those things..

**jakepospischil** 05:39
I'm not sure it would even be possible to... my understanding is that the required functionality would involve adding new opcodes to the EVM, so until that gets specced out, implemented, and activated in a HF, you couldn't write a contract which makes use of it. Would need for it to be implemented before deploying any eth1 withdrawal contracts and making deposits using creds pointing to them.

**jakepospischil** 05:46
> How a transaction is initiated is important as a contract address can't sign a tx but a normal eth1 account can. That's something we need to think about
<@!636950487089938462> I think I understand this comment you made better now - you're saying that a regular eth1 account can sign arbitrary messages, so it could be used for withdrawal creds before knowing what the spec for the withdrawal looks like in advance... but a contract can't do that, so it can't really be set as withdrawal creds in advance of the spec - is that right?

**alon.ssv.network** 05:47
yes

**jakepospischil** 05:47
cool, yeah I get you now. and I agree that just using a regular eth1 account for pull isn't useful since that would just replace BLS with ECDSA, 100%

**jakepospischil** 05:54
I can see the argument for push in that regard, since you could create a contract to receive "pushed" ETH in advance since it would require no knowledge of the mechanism for how the ETH is sent to it.

My concern is that under that kind of system, it's difficult to verify that the ETH received by the contract is actually the validator's balance. For example, you could have some public `dissolve` method which does the following:

1. Checks that the contract has a balance of 16+ ETH (and assumes it has received the validator withdrawal if so)
2. Transfers the balance to various pool members
3. Selfdestructs the withdrawal contract

But this is easily exploited by forcing a balance to the contract via selfdestruct

**jakepospischil** 05:57
.
A "pull" mechanism, on the other hand, allows for the possibility of some verifiable metadata which means we can be certain that the received ETH is what we expect it to be, within the scope of an EVM tx. The obvious downside being that this means waiting for a fork before the functionality can be used.

**.vshvsh** 12:02
<@!332037095482720256> I think your suggestion is the way to go. A dirt simple smart contract that has an option to accept funds with an earmark for who can withdraw it, and an option to withdraw ether earmarked for your address (be that address an EOA or a smart contract). 
All the more complex logic has to be built on top of it. 
Pushing the funds to the contract can be initiated by a cross-shard tx on beacon chain, or by a non-transaction event not unlike how block reward is distributed - that's up for implementors.

**alon.ssv.network** 13:04
> <@!332037095482720256> I think your suggestion is the way to go. A dirt simple smart contract that has an option to accept funds with an earmark for who can withdraw it, and an option to withdraw ether earmarked for your address (be that address an EOA or a smart contract). 
> All the more complex logic has to be built on top of it. 
> Pushing the funds to the contract can be initiated by a cross-shard tx on beacon chain, or by a non-transaction event not unlike how block reward is distributed - that's up for implementors.
<@!240826102619176963> So the issue is not technical but rather committing to something without specifying the technical solution for it. No doubt it's possible, i just think it's worth waiting and maybe better understand how it will look like on the other side.

**alon.ssv.network** 13:05
For me, if we can get an ok from the guys working on eth1<>eth2 merger than we are good to go with DSWC

**.vshvsh** 13:06
one option is to wait for the spec, other is to agree to a solution that's not going to put a strain on spec development and can basically work with whatever

**alon.ssv.network** 13:08
So even for a simple solution like this there are complications, who initiates the transaction and how for example

**jakepospischil** 23:35
> Pushing the funds to the contract can be initiated by a cross-shard tx on beacon chain, or by a non-transaction event not unlike how block reward is distributed - that's up for implementors.
<@!240826102619176963> Cross-shard tx won't be possible until phase 2 right? Yeah, I had pictured this as something like block reward inclusion.

**jakepospischil** 23:53
> one option is to wait for the spec, other is to agree to a solution that's not going to put a strain on spec development and can basically work with whatever
<@!240826102619176963> Yep. Having an immediate solution would be great, but I'm not sure if any have been proposed so far which address the needs of trustless staking pools. E.g. out of the 2 problems outlined by <@!291925846556540928>:
> (1) being able to initiate staking with an eth1 withdrawal addr (and thus contract / trustless support)
> (2) being able to control the destination address with an 0x00 bls credential
The DSWC proposed by <@!695019898274840626> addresses (2) but not (1). I believe addressing the first problem is mandatory for trustless pools - being able to change the destination address later is nice, but in the short term it still assumes trust in the holder of the BLS withdrawal key.


### 2020-11-20

**emansipater** 06:13
I think you might have missed this: https://discord.com/channels/595666850260713488/748530848470663208/777675231060951100

**emansipater** 06:14
In short, with the DSWC you can set a permanent withdraw address before you deposit, making the deposit fully trustless

**emansipater** 06:15
That doesn't allow *programmatic* initiation of staking, but since you need someone to supply the validator key at the minimum anyways, one-time signing a message with a BLS withdrawal key doesn't really add any restrictions that I can see.

**emansipater** 06:19
The main difference is just that it makes a deposit into a two-step process instead of the theoretical minimum of being able to just directly specify the contract in the deposit directly (which would be nice but not a backwards-compatible method for those who have already deposited)

**emansipater** 06:20
But supporting trustless pools is the whole purpose of the is_final bit

**emansipater** 06:25
In terms of authenticating the withdrawal, I updated the proposal to suggest that we specify the sender of the eventual withdrawal will be the DSWC address.  So you just need to log that in the contract when it receives money, and it will be able to distinguish between money sent from somewhere else and/or just "appeared" via selfdestruct

**emansipater** 06:25
This is compatible with either a push or pull design for the actual send itself.


### 2020-11-21

**ghosts_in_the_code** 09:26
you are @technocrypto from the github, right?

**ghosts_in_the_code** 09:27
i didnt get how your proposal makes things any more feature-rich than just specifying a one-time withdrawal address

**ghosts_in_the_code** 09:27
this withdrawal address could be a smart contract which implements logic such as a changeable address for for further withdrawal, or an is_final bit

**ghosts_in_the_code** 09:28
as for backwards compatibility, people who have already deposited could also have the option (or mandate) to specify a withdrawal address now. Once specified it doesn't have to be changeable.

**ghosts_in_the_code** 09:30
<@!273808422753796097> suggestion seems to be going for minimalism, whereas you are going in the opposite direction for a "future meta-data rich standard"

**ghosts_in_the_code** 09:30
so maybe we need consensus on that too, which direction is better

**emansipater** 09:53
Yep that's me!

**emansipater** 09:56
The goal of DSWC is not "feature rich", it is to provide the fastest path possible to getting the most important features so that trustless pools will not be delayed any further.  Yes, you could do everything DSWC does in your own custom smart contract.  But if you were to actually write the logic to handle all of that it will take you much longer to finalise, audit, and deploy.  By contrast the DSWC could be done in less than a month even with third party audits, because of the simplicity of the proposal.  And nothing in the design would preclude adding more complex metadata later, which some people certainly do want.  But DSWC doesn't require any of that, it just doesn't preclude it either.

**emansipater** 10:05
> as for backwards compatibility, people who have already deposited could also have the option (or mandate) to specify a withdrawal address now. Once specified it doesn't have to be changeable.
First of all, you still have design a way for them to do that, and it will end up looking very much like the DSWC.  So that's why I think DSWC is close to the minimal version we can deploy.
Second there are many good reasons to take advantage of the built-in features of BLS signatures for withdrawal keys (and some tools that have already been built are doing this so we don't want to lose support for that).  However right now there is no BLS support in the EVM, so it would not be possible yet to support these use cases via a contract, that would have to wait for a future hard fork.  Example:  one BLS key can be split into multiple parts, so that only when all parties agree, or a sufficient threshold of them, can they update the withdrawal address.  By not making all possible address assignments final we allow for this possibility.  By contrast, if there was no way to set any withdrawal contract at all, there would be no safe way to start sharing the validator status.  But as long as there is some contract set, every party is safe even if the others disappear. However they can update to any future contracts which are released to allow, e.g. tokenisation of exited funds or something like that.  So there are a large number of use cases supported at a very tiny additional complexity by allowing the is_final bit to determine whether an address is final or not.

**ghosts_in_the_code** 11:39
i dont really understand how BLS keys work well enough to answer, sorry, i think ill have to read up first. thanks for the detailed reply though


### 2020-11-23

**jakepospischil** 00:43
Sorry, I did see this part but probably just didn't explain my statement in enough detail. I understand that with the DSWC you can use the `is_final` bit to set a *permanent* withdrawal address before you make your deposit, and that can be set to a contract address (which is precisely what you'd need to do for the withdrawal to be split trustlessly).

What I was getting at is that it's difficult to write & deploy your own receiver contract (and set your validator to withdraw to it) safely before knowing what the mechanism for minting the validator balance onto the eth1 chain actually looks like. If we assume that minting the ETH can be implemented as a simple transaction (originating from e.g. `0x000...000` or the DSWC address) hitting the contract's `receive` method, that's all great. But if it turns out that it can't be implemented that way, and it ends up looking more like how block rewards are handled, that could cause issues. Specifically, if the impl ends up requiring new opcodes then we can't deploy a receiver contract until those are known, and therefore can't set the withdrawal creds on the DSWC until that time.

None of this is to say that I don't like or agree with the DSWC approach by any means, just thought it was important to note that we might need more clarity on the mechanics for minting validator rewards. Or possibly specify and commit to those mechanics now (e.g. a simple tx as described above) if at all possible.

**jakepospischil** 00:47
Yes, I see this as the main advantage of the DSWC over the alternative of simply submitting withdrawal creds with a different prefix byte (e.g. `0x01` for eth1 addresses). The DSWC adds a little complexity over that approach, so it would be good to know what the demand for such a feature is like (although I imagine we might not know that for some time, so would make sense to err on the side of caution!)

**jakepospischil** 00:53
I like this approach - assuming that the minting of validator balances can be implemented as a simple tx. I think setting `msg.sender` to `0x000...000` could also be intuitive since the balance is being newly minted from the perspective of the eth1 chain. But either way works as long as there is a standard :)

Possibly worth noting that this assumes the requirement of a gas stipend high enough to set a boolean storage var to record that the validator balance was received.

**jakepospischil** 00:54
Assuming a "push" method which looks like a simple tx, yes. If it behaves more like block reward minting, that might not be the case.

**alon.ssv.network** 07:33
Push method will be a tax nightmare... It has to be pull for that reason IMO.

**alon.ssv.network** 07:42
A pull method prompts the following issues:
1) gas price and limit
2) what key you use for pulling? If it's an eth1 than the beacon-chain needs to process eth1 transaction to identify a pull request.
3) Metadata is important, might be able to work without it but it will make life much easier

**alon.ssv.network** 10:58
<@!695019898274840626> not tying to be the negative dude here, i'm just afraid those details should be discussed before hand

**emansipater** 11:13
The idea is to specify that there will be an actual tx, not just have the funds appear like block reward minting.

**emansipater** 11:13
Why are you under the impression that there will be any tax implication for push vs pull at all?  This seems very unlikely to me in the jurisdictions that I am familiar with

**emansipater** 11:15
I see no conflict at all between having something like the DSWC and having something with more metadata.  But the latter *will* neccessarily take months longer, that's just a fact.  Why not have both options and the people who don't need metadata don't need to wait?  There's no reason that doing something like the DSWC would even neccessarily delay the second one, they can be worked on in parallel.

**emansipater** 11:31
Honestly because of the total withdrawals that I expect will build up over the time period when withdrawals are not available, it will probably take more than 1 block to process all the withdrawals.  So *something* will have to trigger them.  What I see as simplest would be for the DSWC to have some type of keyvalue store of exited amounts per validator which is populated with all completed exits and updated each time a new exit completes, with the DSWC balance incremented to match, as well as with all the current withdrawal addresses which have already been set through the DSWC up until that point, and all the withdrawal credentials.  Then from the point of the hardfork introducing that on anyone can "poke" a validator with a non-zero balance to exit it to the designated address with a fixed gas stipend.  And for addresses which do not have the is_final bit they can be updated by the withdrawal credentials with the DSWC verifying the credential.  Again the details don't matter but just to give an example.  So there would be no problem with contracts themselves needing to already know how to trigger their transfers, and people can initiate the withdrawals they care about at their leisure.  I don't think there need to be any keys for the actual pull, nor do I see any problem with the beacon chain just dumping all completed exits into the withdrawal contract.  And of course the deposit contract would be modified to simply update the DSWC keyvalue store directly when new deposits are made.  There could be any metadata we like added to the keyvalue store of the DSWC at a later date, and methods available to read it. But that's just an example.

**emansipater** 11:31
the details of however the DSWC works, or the metadata, can all be finalized later.  All that is needed for now is the specification that withdrawals will happen by regular tx, having the DSWC as sender, with some minimum gas stipend. How they are triggered/initiated etc. truly does not matter for the simplest set of use cases.  The ones which care about all of that can take as long as they need to come up with a spec.  But the ones who don't need metadata don't have to wait all that extra time.

**alon.ssv.network** 11:42
As long as the assets are in a staking account one can claim they are locked, if the rewards are pushed continuously to your account it's effectively realising gains.

**alon.ssv.network** 11:43
Even without metadata there are still implementation decisions to consider. Setting a solution now will dictate how the implementation will look like in the future, with major implications IMO. 2 of those i've mentioned above

**emansipater** 12:08
I actually haven't seen any tax professional say that. Most have been saying the conservative assumption is that you declare your gains from staking in real time. And I strongly suspect that the remainder would call gains realized whenever the deposit contract goes live, regardless of when you do the transaction

**emansipater** 12:10
Which 2 do you mean?

**alon.ssv.network** 12:16
We the big 4 we've consulted the lockup will change significantly how the tax authorities will look at it. Pushing rewards kills all of those assumptions, you will be taxed for each push transaction. 

If it's pull you need to process txs in the beacon-chain as they can appear as internal contract transactions.

Those things are not small, i don't see the point of rushing into it..

**alon.ssv.network** 12:16
1) gas price and limit
2) what key you use for pulling? If it's an eth1 than the beacon-chain needs to process eth1 transaction to identify a pull request.

**emansipater** 12:19
I really don't think pull vs push has any inherent implications for the beacon chain.  The whole exit process is already defined, and exits are and will remain beacon chain initiated.  From the beacon chain perspective it's perfectly fine to just specify that funds disappear once exited. It really doesn't matter how users interact with the DSWC.

**emansipater** 12:20
But I'm happy to be corrected by someone deeper into the beacon chain spec work

**emansipater** 12:21
Which jurisdiction are you in?  Also if locking is that powerful surely a lock controlled by the contract in charge of withdrawals would have the same property, no?  There's plenty of room in contract design for adding a totally separate pull/push step.

**alon.ssv.network** 12:24
I don't think suggesting people need to start deploying smart contracts to not be hit with tax liabilities is a good thing.
We have European and US presence.

**emansipater** 12:25
It definitely wouldn't be forced on people.  You can just not set any withdrawal address and then no one can push a withdrawal to you.

**emansipater** 12:25
DSWC is totally opt in

**alon.ssv.network** 12:26
Exit is not withdrawal. 
You need to verify a transaction asking to withdraw assets. If it's an eth1 transaction somehow you need to process that transaction, the beacon-chain for now has no way of doing that. 
That's why i'm saying we need to specify those things, it's not a technical issue as much as a design issue. 
None of those things are designed and just setting an eth1 address as a recipient without thinking of those things before hand is problematic.

**alon.ssv.network** 12:28
Then i really don't understand what's the use... why create a system wide change for a very particular problem? 
Transactions are expected to work like eth1, that's what people expect..

**alon.ssv.network** 12:29
DSWC is not the issue here but rather the behind the scences. 
Any how, i'd really like eth1<>eth2 merger dev to be in this discussion..

**alon.ssv.network** 12:31
I guess what i'm saying is i'm ok with DSWC just not with enabling it before we have a better understanding of the actual tx.

**emansipater** 12:31
I'd definitely like to hear from eth2 devs for sure

**emansipater** 12:34
I do think that the "very particular problem" is waay bigger a set of use cases than you realise though. Lots of people just want to be able to split funds into some fraction, or let one party get funds out after a delay, or tokenize whatever value gets withdrawn, or something like that.  They don't need more details to do that, a simple send is fine.

**alon.ssv.network** 12:43
I think that the type of people that stake until phase 1.5 would potentially accept the situation as is. 
I understand the value, we are developing a pool so we count on that. On the other hand i'd rather not have it until we have a full picture of the actual merger. 
The last thing we want is for people to build mountains on a feature which can change or might face difficulty.

**emansipater** 12:55
For me there is a strong sense of time urgency

**emansipater** 12:56
It's a black mark on the beacon chain that we don't have any trustless pool options ready for launch

**emansipater** 12:56
We need at least some as soon as possible

**emansipater** 12:56
Even if they are dirt simple

**.vshvsh** 13:28
I am fully with you on that <@!695019898274840626>

**.vshvsh** 13:30
Full custody solutions don't have any obstacles to implement the service and on-chain ones are crippled. If custodial solutions have better product, they get the first mover advantage and it'll be hard to dislodge that

**alon.ssv.network** 14:04
That won't solve it, decentralized trustless pools is still under active R&D (secret shared validators, consensus and more). 
Having an eth1 address set is necessary but not sufficient for pools.

**alon.ssv.network** 14:05
Most services do not hold the withdrawal key anyhow, most hold the validation key

**.vshvsh** 16:12
fully trustless pools are impossible and many shades of trust minimized are possible with only eth1 withdrawal credentials being implemented

**emansipater** 17:37
It's all about looking at how long those R&D cycles take.  Without a spec to develop against, you're pushing back the whole chain of contract development, testing, auditing that has to happen before trustless pools can actually go live.  I don't want to push that entire chain back by 1-2 months more than is necessary.

**emansipater** 17:40
There are always degrees of risk and threat minimization.  But models with vastly lower counterparty threat or worst case risks are definitely possible, and with newer tools arriving I'm not willing to say that risk and threat models comparable to solo validation are impossible.  I agree it is a lot of work to get close though.

**emansipater** 17:42
This is only true for 32*n offerings.  sub-32 offerings all hold the withdrawal key at present, for obvious reasons

**emansipater** 17:43
Although obviously holding it within some type of trusted hardware may be seen as lower risk

**jakepospischil** 23:48
I can get behind this idea, but I think it raises a lot of questions which need to be answered before we know *for a fact* that it can be implemented this way, and we can commit to it, e.g.:

1) How are eth1 miners incentivised to include validator withdrawals in eth1 blocks? E.g. do we add a static 'validator withdrawal bonus' per withdrawal processed, and if so do we reduce the base block reward to compensate? Or are they just paid gas fees from the tx (see #3)?

2) How does the network verify that validator withdrawals in eth1 blocks are valid? Would this necessitate some type of "eth2 voting" system to include some eth2 block data in the chain, similar to how eth2 includes eth1 blocks (and if so, how would this even work on PoW)? Or are eth1 clients going to have to query a paired beacon node for every eth1 block to verify that the validator withdrawals in it are valid?

3) What is the gas stipend for the validator withdrawal txs? Are we just sending enough to set a single bool storage variable (and maybe to log an event too), or is there more that might be required? Who pays the gas costs - do we just deduct those from the validator balance? If so, does this have any implications on / require changes to how gas is currently handled (seeing as this would seem to involve deducting an amount from `msg.value`, which is unusual)?

**jakepospischil** 23:58
> What I see as simplest would be for the DSWC to have some type of keyvalue store of exited amounts per validator which is populated with all completed exits and updated each time a new exit completes, with the DSWC balance incremented to match

I agree with this, but it does raise the question of how exactly the key/value store is updated. It sounds like some kind of internal tx would have to be generated for each exit, which would update the contract state. How do these txs get included in eth1 blocks, how are they verified, and who pays the associated gas costs?

> And of course the deposit contract would be modified to simply update the DSWC keyvalue store directly when new deposits are made. 

Not sure how useful this is since we will want to know exited balances, not balance at time of deposit. Also, not sure how likely it is for a new deposit contract to be deployed and for the beacon chain to be updated to reference it in a fork, that sounds dangerous and hard to communicate to people to stop them accidentally burning their ETH.


### 2020-11-24

**jakepospischil** 00:01
It seems unlikely that we would ever go down the road of rewards being *continuously* pushed to an address. Beacon chain exits (& so presumably withdrawals) are all-or-nothing - you would just send the entire final balance one time, whether it's push or pull, right?

**jakepospischil** 00:09
Totally agree, but even a dirt simple solution makes assumptions about how a lot of this stuff works under the hood (e.g. that validator withdrawals to the eth1 chain can take the form of a simple tx). As <@!636950487089938462> said, setting a solution now dictates how the implementation will look in future, and we need to know that what we commit to will be possible.

**djrtwo** 00:51
Sorry I'm super late on this. Promised it last week but been a busy one

**djrtwo** 00:51
https://ethresear.ch/t/simple-eth1-withdrawals-beacon-chain-centric/8256

**djrtwo** 00:52
It is not incredibly refined, but gets the general structure I've been thinking across. 
Committing to something like this is the absolute simplest commitment we can make that will allow for a large portion of withdrawal contracts to be designed today

**djrtwo** 00:54
The commitment in the eth2 spec would be simply to the structure of `Eth1AddressPrefix` type withdrawal credentials and to the minimal send that ETH would arrive to withdrawal addrs.

This could easily be done in a minor release in January

I'm keen to hear withdrawal contract / pool designs that are not satisfied by this simple structure

**jakepospischil** 01:29
I can't think of any reason that this wouldn't work for us. Looks great!

**potuz** 01:57
<@!291925846556540928>  Do you use the `withdrawn_epoch` explicitly somewhere or would it be enough to have a `is_validator_withdrawn()` that returns true if `(current_epoch > withdrawable_epoch) and (validator.withdrawal_credentials[0] == Eth1AddressPrefix)`  ?

**djrtwo** 02:04
withdrawn_epoch serves as a flag to ensure only one withdrawal happens per validator and to allow cleaning up and reusing validator indices in the future

I think even if we use vitaliks mod, we'd still need the field to ensure the withdrawal doesn't happen twice. 

You might be able to get rid of the field depending on the fine details chosen in actual implementation, but its probably clean to have it and its at least good for illustrative purposes in the post

**alon.ssv.network** 05:54
<@!291925846556540928> looks great! I had just one question (posted in the thread as well). 
How is the withdrawal initiated on the beacon-chain? what key/ tx?

**djrtwo** 15:02
so the actual withdrawal for 0x01 prefixed withdrawal credentials happens automatically once the validator is exited and enters into the "withdrawable" state

**djrtwo** 15:02
for 0x00 withdrawal credentials, the BLS key behind those credentials has to signal the eth1 addr before the withdrawal will automatically occur

**djrtwo** 15:02
the *exit* of a validator happens with the active pubkey

**alon.ssv.network** 15:11
So for 0x01 prefix it's just on interaction? exit with the validation key and fund land in your eth1 account?
For 0x00 you need to exit and then transfer with the withdrawal key?

**alon.ssv.network** 15:12
It also means it's an all or nothing transfer? i can't move earned ETH?

**alon.ssv.network** 15:12
<@!291925846556540928>

**potuz** 15:13
Buterin remarked that it's equivalent to arbitrary transfers

**potuz** 15:13
Since you can exit to a contract that mints futures

**jgm** 15:14
Transfers are a separate issue, but one that needs to be addressed.  The trick is doing it without flooding the beacon chain with value transfers.

**jgm** 15:14
(Been considering this, will write something up when I have a chance)

**jgm** 21:54
And there it is: https://ethresear.ch/t/simple-transfers-of-excess-balance/8263

**potuz** 22:41
Perhaps I'm the only one that feels this way but I think we should be looking for ways of allowing withdrawals so that trustless pools may eventually be a thing, but at the same time discouraging ( or even make them unviable ) excess transfers. This proposal in particular would help a  any large pool/staker to immediately compound their income while diluting small stakers. I understand this may be something inevitable, but I'd love to see some effort to actually prevent this.

**jgm** 22:49
Once Ether leaves the beacon chain it is free.  Any new deposit cannot be considered "good" or "bad" based on if it was previously used for validating.  If withdrawals are possible then users can compound through an "exit-withdraw-deposit" cycle, but that has ramifications for the short-term security and long-term health of the beacon chain.

Given that, I think that putting in transfers before, or at the same time as, withdrawals is something that needs to be done.

**potuz** 22:53
Oh I do understand that either  <@291925846556540928> or <@695019898274840626>'s proposals both allow for these transfers to happen. I just think that we should be looking for modifications of those such that these excess transfers become more difficult or less profitable, rather than just providing a channel that makes them easier. Specially when you have validators proposing often rather than once every 20K slots

**emansipater** 23:03
I just don't think this is a realistic goal. Digital currency is liquid. People are going to do whatever they want with it. If you're concerned about differences in compounding between large multiples of 32 ETH and people who only have one or two 32 ETH slots, the correct way to solve that is with trustless pooling. Which should in any case arrive long *before* any of these withdrawals are actually enabled. Provided we don't gum up the withdrawal standards with impossible to achieve design goals, like stopping liquid currency from being liquid.

**potuz** 23:06
I agree, if this is the way things are going to go i think you'd have to be crazy to be a solo small staker. I'll withdraw my validator as soon as possible and join a pool. But at the same time solo stakers are the ones providing decentralization and scale, which were the main sales pitch of this whole transition.

**emansipater** 23:06
That's not what I said at all

**emansipater** 23:09
In fact, the ability to withdraw just the excess is perfect for a solo validator, because they can keep withdrawing their extra income and investing it in pools or anything else until they have enough for a second validator, and so on.

**potuz** 23:11
Not if you withdraw only on proposals

**emansipater** 23:13
I don't understand your claim

**emansipater** 23:17
Each individual validator slot is in the same situation, with the same frequency of proposals, etc.  The only gains to scale here are that someone with more validators earns enough for a new validator sooner, plus hardware/administration costs.  Larger stakers aren't getting easier withdrawals *per validator*.

**potuz** 23:20
The gain is linear, if you are compounding on every other slot by withdrawing your excess and forming new validators you approximate an exponential way better than someone just withdrawing whenever his only validator proposes. If you are a solo validator and both proposals here pass, the right approach is to withdraw and join a pool that will be compounding faster

**emansipater** 23:20
False

**emansipater** 23:25
Withdrawing just the excess to put in a pool is better because there will be very slight additional overhead to trustless pooling. On a per-slot basis, running your own validator will be cheaper than getting someone else to do it, that's just economics. Besides, there is a giant difference between saying that someone can gain .001% by doing something and saying that they always will. The point of this design is to make solo validating financially feasible for those who want to help the network stay decentralized. It's a very hobbyist type thing, like running your own node is in general. There simply is no way to ensure that no other opportunities will exist to make more money elsewhere.

**emansipater** 23:30
And with decentralized pooling you have to run a node anyways. So it's not clear that a given person contributes less to decentralization by running trustless pooled nodes instead of dedicated solo nodes anyways. As long as they actually have control proportionate to their deposit size, their contribution to decentralization is the same. Perhaps better if they are helping improve liquidity for other trustless pooled stakers.


### 2020-11-25

**jakepospischil** 01:04
Looks like this would effectively eliminate the incentive for performing "exit-withdraw-deposit" loops (and cluttering the beacon chain), while also being limited enough to make it unreliable as a means for arbitrary value transfer. The fact that the entire excess is transferred and the validator can't specify an amount is a nice touch. Seems like the negligible data impact would cost far less than the potential churn & bloat of having to deal with "exit-withdraw-deposit" loops 👌

**jakepospischil** 01:15
Will add this to the ethresearch thread, but I think it's important that transfers can only be performed with a message signed by the withdrawal key. Decentralized staking pools' validators will be using a validator key controlled by the node operator and withdrawal creds controlled by the pool (preferably an eth1 contract). If the validator key can be used to transfer balance, that will cause problems.

**alon.ssv.network** 07:16
It gets complicated if the withdrawal address is an eth1 contract.

**daodesigner** 07:31
https://c.tenor.com/SdiiDPoxJUgAAAAM/richard-ayoade-it-crowd.gif

**alon.ssv.network** 07:36
haha.. Well  I think any validation of an eth1 transaction on the beacon-chain complicates things as we need to include smart conntract txs in that.

The proposal made by <@!291925846556540928> just pushes the balance to an eth1 address as a value tx so it does't really matter what's behind that address.
If we want to have a pull mechanism of any sort (withdrawal or transferring access ETH) than somehow the beacon-chain needs to know that the request is valid. 
If the requester is an eth1 address than we need to somehow parse those txs and validate them on the beacon-chain.

**jgm** 07:41
If the validator key is a composite held by multiple parties that requirement is fulfilled automatically by the process of signing the block proposal.

**alon.ssv.network** 07:50
But then the validation key is controlling "withdrawal" actions

**alon.ssv.network** 07:58
I read the proposal again and it seems the validation key also specifics the destination which breaks the assumption that the withdrawal destination is not controlled by the validation key.

**jgm** 08:37
It does somewhat change the definition of "validator" key to be more administrative.  Note that a transfer isn't a withdrawal

**alon.ssv.network** 13:22
<@!144468805697929216> what if it just initiates a transfer like Danny suggested? 
If it's an eth1 it will send the assets. If it's a BLS key it will require completing the transfer with the withdrawal credentials?

**jgm** 13:24
The destination is a validator index, not a key or credential

**jakepospischil** 21:53
On a technical level, yes. A transfer of balance is a lot like a withdrawal conceptually though, from the point of view of users of the beacon chain. It seems unintuitive to me for validator keys to have control over that operation (in addition to causing problems for us and any staking pools with similar architectures).


### 2020-11-26

**sky.cactus** 02:28
I'm not really fully paying attention to this conversation, but I am very adamantly against validator key having any transfer ability.  Doing so would give it the power to steal deposits via validator key compromise.

**jgm** 02:51
Trouble is, if withdrawal keys are required to carry out this type of transfer it will result in the withdrawal keys being hot, or intermittently hot.  So they'll end up with the same combination of protection+availability that validator keys have, and that's just made the problem worse.

At some stage people are going to want to move the Ether they have been rewarded around.  Finding some way of doing that with minimal disruption to the chain is something that's going to need to be tackled.

**jakepospischil** 03:53
"Hot" withdrawal keys definitely sounds like something to be avoided at all costs (although from my perspective, is less problematic than giving validator keys transfer ability).

Is this definitely the case in any implementation, or does it depend on the contents of a transfer operation? E.g. would it be possible to sign transfer messages in advance and have a validator simply hold them until they propose a block and include them at that point?

**sky.cactus** 04:06
> intermittently hot
Intermittently hot is *way* better than "key on a server"

**sky.cactus** 04:06
I can use a hardware wallet or multisig, for example.  And I can (hopefully) roll keys.

**sky.cactus** 04:08
From a security standpoint, the ability to transfer is effectively the same as the ability to withdraw.  If someone has your transfer key they can do an equal amount of harm to you as if they have your withdraw key (steal all your money).

**sky.cactus** 04:08
So I think it isn't accurate to argue that these should be different keys.

**jgm** 07:32
<@!301186049323958275> bear in mind that thie proposed transfer is only for funds above 32 Ether, so the principal is always protected.  There is higher risk to the principal from losing the validator key, as it can be used to trigger a slashing event and burn some/all of the funds.

**sky.cactus** 07:33
> there is higher risk to the principal...
Depends on how long the person has been validating for, right?

**sky.cactus** 07:33
If you have 32 ETH principal and 50 ETH worth of interest accumulated over the years, someone would benefit more from attacking the interest.

**sky.cactus** 07:34
> burn some/all of the funds.
My understanding is that the burn is pretty limited in most cases (though I still would like to see a better breakdown of how much burn happens).

**sky.cactus** 07:35
I think the other aspect is that if you steal a validator key, you can harm the person but profits are pretty minimal (shared among all not-attacked validators).  If you steal the transfer key, you can profit.  This means theft of the transfer key would have much higher motivation than of the validator key.

**jgm** 07:36
<@!332037095482720256> there are options.  The simplest would be to allow the withdrawal key to assign rights to the validator with a simple set bit operation on the validator struct.  A more detailed option would be to allow the withdrawal key to specify which index to allow transfer to.  But each of these comes with additional chain bloat and (probably) attack vectors.  The point of the proposal was to find a balance between functionality and complexity.

**jgm** 07:37
<@!301186049323958275> slashing penalty is ~0.3% of funds, plus negative rewards for ~1 month, plus additional penalty of x% of your funds where x% is the percentage of other validators slashed in the same period as you (+/- 18 days)

**sky.cactus** 07:39
Happen to have some example numbers for "one slashed validator" vs "1% validators slashed" vs "32% validators slashed" vs "49% validators slashed" or something?  Just to get an idea of scale/scope.

**jgm** 07:42
Thing is, we need to enable transfers somehow.  Making them mini-withdrawals will be painful in different ways to allowing a simple transfer of excess, we aren't going to be able to this for free.

This would move "validator key" to "administrative key", but _something_ is going to change.

**jgm** 07:44
1% of validators slashed => 0.3% + ~2% (at genesis; in general, dependent on number of active validators) + 0 = ~2.3%
32% of validators slashed => 0.3% + ~2% + 32% => ~34.3%
49% of validators slashed => 0.3% + ~2% + 49% => ~51.3%

(Bear in mind that the first and last number are /3 for the start of the chain, and are expected to go back to their full amounts once the chain settles down)

**sky.cactus** 07:48
I'm fine with 3 keys.  As long as validator key can be different from withdraw and transfer keys.

**jgm** 08:43
I don't see how another key helps.  It would in all likelihood be held by one of the existing holders, so pretty much reduces to that.

The other issue with keys is that if we require a signed operation to carry out the transfer then it will fail for smart contracts.

**sky.cactus** 08:47
A user can *choose* to use the same key for validating, withdrawing, transferring.  I definitely don't think we should have strict enforcement at the protocol level that those things are different.

**sky.cactus** 08:47
However, since the risks differ for each of the operations, I think there is value in making it *possible* to have a different key for each task.

**sky.cactus** 08:49
* Validator key risks are pretty low, 2.3% pragmatically, but can be higher.
* Transfer key risks increase as you earn. They start out at 0% but increase unboundedly. These risks can be mitigated by withdrawing more frequently.
* Withdraw key risks are high, you can suffer 100% losses if your withdraw key is compromised.

**sky.cactus** 08:50
> The other issue with keys is that if we require a signed operation to carry out the transfer then it will fail for smart contracts.
As I have mentioned before, I'm actually against keys for everything if possible.  I think you should be able to use a contract address for validation, transferring, and withdraw.

**sky.cactus** 08:51
However, I recognize that contracts for validation adds notable complexity to the system as you need to deal with something similar to gas, state synchronization, etc.  For transfer and withdraw though nothing is immediately obvious as "contracts don't work".

**jgm** 08:58
This was why my proposal was purely on the beacon chain, to other validators, and bounded to rewards.  A general-purpose transfer mechanism on the beacon chain isn't the aim.

There are other ways that this can go, but there is going to be almost immediate pressure for rewards to be made useful (not only for stakers, but for the network).  Making the merge a pre-requisite would stall this, hence trying to work with what we have.

For problems like "the validator can run off with the rewards", this only matters if we have two separate key holders.  And for something like Rocketpool it should be possible to handle that with accounting when the validator exits, in the same way that it is done for slashing or other loss.

**sky.cactus** 11:42
My concern isn't that "validator will run off with rewards", it is that I don't trust myself to secure a private key on a physical host that is using the key to run some software.

**sky.cactus** 11:43
I expect to have the same keyholder for all 3 keys, but they will utilize different security systems for each, since they have varying levels of risk.

**jgm** 12:00
If we have a separate key then we're back to a separate operation to those which the validator undertakes, and a much more complicated system to carry out the transfer.  It is, of course, possible, but would probably not happen due to the added complexity and level of similarity to withdrawals.

**jakepospischil** 20:34
Allowing the withdrawal key to assign transfer rights to the validator sounds like a good solution, assuming that the resulting bloat (sounds pretty minimal but maybe im missing something) is acceptable. Making tbat opt-in removes any nasty surprises for those who don't want it to have those rights

**jgm** 20:37
Depends how it's implemented.  If the withdrawal key can give carte blance to the validator to transfer excess balance to whichever index it wants that can be pretty minimal.  If the withdrawal key has to give explicit permissions for each target index it would be a little more ugly (and would require the withdrawal key more often).

**jakepospischil** 20:38
Perhaps along similar lines, a one time operation which sets the transfer index and "enables" the excess transfers, then from that point on, its always done automatically when the validator proposes blocks?? Idk if that makes sense

**jakepospischil** 20:39
True. I don't think I have a good enough picture of all the possible use cases to know if option 1 covers everyone's needs... but it sounds good to me

**jgm** 20:43
I have a fair few bits of feedback to cover, will try to get around to that tomorrow and will update the ethresear.ch post with the options with their pros and cons as discussed so far.


### 2020-11-28

**ghosts_in_the_code** 15:20
validator key being used for withdrawal wont lead to compromise if withdrawal is only allowed to your pre-determined address

**ghosts_in_the_code** 15:21
as per <@!695019898274840626> contract

**ghosts_in_the_code** 15:21
why are we discussing a 3rd key lol

**ghosts_in_the_code** 15:21
i mean here the 3rd key becomes an eth1 address but thats okay i guess?

**sky.cactus** 15:21
Because security is important.

**sky.cactus** 15:21
Users can choose to use the same key for all 3 things, or any two.

**ghosts_in_the_code** 15:22
no i mean whats the problem with 2 key system

**sky.cactus** 15:22
The idea is to *enable* security conscious users to have different levels of security for things that have different attack vectors and risks.

**ghosts_in_the_code** 15:22
as long as you lock-in what eth1 address withdrawals happen to

**ghosts_in_the_code** 15:22
(at the start of staking i mean)

**sky.cactus** 15:22
The amount someone can steal from you and the mechanism by which keys are accessed/stored differs between the 3 things.

**ghosts_in_the_code** 15:23
have you seen <@!695019898274840626> proposal

**sky.cactus** 15:23
Probably not.

**ghosts_in_the_code** 15:23
https://ethresear.ch/t/dirt-simple-withdrawal-contract/8218

**ghosts_in_the_code** 15:24
basically if you pre-decide which eth1 address the withdrawals are allowed to ... then your kind of stealing is impossible

**potuz** 15:24
<@488328812501663744> I think the issue of the validator key came to light only after @jgm proposal

**potuz** 15:24
For transfers

**ghosts_in_the_code** 15:24
the only way to steal would be to compromise this eth1 address after it has been finalised

**ghosts_in_the_code** 15:24
oh ok

**sky.cactus** 15:24
Yeah, the 3rd key is specific to the proposal to allow transfers within ETH2, separate from withdraws.

**ghosts_in_the_code** 15:25
yeah i got your proposal im just saying this is simpler to implement

**ghosts_in_the_code** 15:25
if you got mine

**ghosts_in_the_code** 15:25
no need for a 3rd key

**sky.cactus** 15:25
I don't have a horse in the race, I only care that if any given proposal is implemented it provides users effective mechanisms for securing their assets.

**sky.cactus** 15:26
A withdraw-only proposal doesn't introduce a new risk profile, so no need for a new key for such a thing.

**potuz** 15:40
I think one of the issues is that either <@695019898274840626> 's or <@291925846556540928>'s proposals leave open the door for congestions on both the entry and exit queue with validators just withdrawing to create new ones with 32ETH. <@144468805697929216>'s alleviates this issue by allowing excess transfer.

**jgm** 15:44
Yeah, the basic idea is to have a mechanism for transfers that avoids users having to carry out withdrawal-as-transfer.

**emansipater** 16:25
As I noted on ethresear.ch I think there is an easy amendment to jgm's proposal that integrates it smoothly with either of mine or <@!291925846556540928>'s proposals, reduces the complexity, and adds no new capabilities to either key (nor does it require the withdrawal key to become or remain "hot").  https://ethresear.ch/t/simple-transfers-of-excess-balance/8263/5?u=technocrypto

**potuz** 16:35
I don't think it's so trivial to integrate <@144468805697929216>'s proposal to <@291925846556540928>'s as the latter relies on the exit mechanism and uses a flag to keep a list of withdrawn validators. It's possible to implement but I think it will change the essence of the simplicity of that proposal

**emansipater** 18:48
As I noted here: https://ethresear.ch/t/simple-eth1-withdrawals-beacon-chain-centric/8256/10 I think it's necessary to include the required features in djrtwo's proposal anyways.


### 2020-12-08

**dmitriishmatko** 19:35
I have published
https://ethresear.ch/t/make-validator-withdrawals-great/8334
At first I tried to oppose <@291925846556540928> but the more I dive into it, the more I sympathize with his proposal. After all I'm going to create PoC of trustless contract pool and minimal system contract


### 2020-12-09

**alon.ssv.network** 09:06
What about just having a trigger per Jim's suggestion that sends the excess to the defined eth1 address. Validation key can trigger but not decide where the assets will be transferred to.

**dmitriishmatko** 14:16
Transfer is not free, and should not be

**jgm** 14:24
You'd need to convince me that there is any significant cost involved if you wanted to add a fee.

**dmitriishmatko** 14:29
I mean there should be an economic motivation to not push every reward to eth1 just after it is issued. It would be unnecessary load on eth2

**jgm** 14:29
The proposal I made doesn't involve the Ethereum 1 chain at all

**dmitriishmatko** 14:36
Yeah, I see, I replied to Alon

**dmitriishmatko** 14:36
That it could be an issue, if we want to see it in eth1

**jgm** 14:37
Isn't that what withdrawals are for?

**dmitriishmatko** 14:39
> I mean there should be an economic motivation to not push every reward to eth1 just after it is issued. It would be unnecessary load on eth2
Just think that there should be motivation for some grouping. So if it's possible, it doesn't make sense to send every reward, but few months of rewards

**jgm** 14:42
Isn't that the validator lifecycle?  You need to exit (takes time), wait for withdrawable (takes time, no rewards), do the withdrawal process, and *then* go through the validator activation process again.  So there is an impact in terms of the time you spend not validating, and you would not want to do this as any sort of common operation (which is another reason for having transfers; it stops validator churn)

**dmitriishmatko** 14:44
It's a very good point, but I don't see good way to solve it in a near term

**dmitriishmatko** 14:45
We want to see validators always live as a part of network safety

**jgm** 14:47
I'm not sure there is anything to solve.  Withdrawing takes time and has an opportunity cost, so people are less likely to do so.  However, at some stage they will decide it's worth the cost.  So transfers of excess balance enable a cheap beacon-chain-centric way to move the excess balance to another validator and hence leave the initial validators active (which, as you say, increases network safety).

**dmitriishmatko** 14:48
Yeah, but how to do it?

**jgm** 14:49
Which, withdrawal or transfer?

**dmitriishmatko** 14:49
Transfer of excess balance

**jgm** 14:49
That's the proposal I made on ethresear.ch

**dmitriishmatko** 14:49
It doesn't work for all

**dmitriishmatko** 14:52
1. Individual user, 1 validator - doesn't work. 2 validators+ works, but didn't help much until a lot validators
2. Individual user, a lot validators -works
3. Unshared custodial pool -works
4. Unshared trustless pool - not works
5. Shared pool - not works

**dmitriishmatko** 14:52
And it's hacky

**dmitriishmatko** 14:53
It's good to have excess balance transfer but we need implementation that could fit all

**jgm** 14:53
4) and 5) you'd have to explain why it doesn't work.  As far as I'm aware it works fine for any implementation of which I've heard so far.

**dmitriishmatko** 14:54
Shared pool -it doesn't have withdrawal key. If we stick with Danny's proposal, initial deposit is made with withdrawal_credentials started with 0x01

**jgm** 14:54
This has _nothing_ to do with withdrawal keys.

**dmitriishmatko** 14:55
Proxy validator without something like contract logic doesn't sound trustless

**jgm** 14:56
If you trust the block proposer to send excess balance to another _validator index_ then great.  If not, split the validator key across multiple parties and they can agree on the validator index to which to send.  A shared pool would use the first method, a trustless pool would use the second method.

**dmitriishmatko** 15:03
Until this hack trustless pool could make the whole money flow without manual interventions based on ethereum contracts. I cannot agree on any target validator because I don't trust it. I have eth1 withdrawal_credentials, which I trust, because there is an open contract there. That's why it could be called trustless.

**dmitriishmatko** 15:03
Don't you think that always have validator for a slaughter is a bit hacky for a normal flow?

**jgm** 15:06
I don't understand this comment.  Please could you expand?

**dmitriishmatko** 15:07
I mean you propose flow: 9 validators: 9 works, 8 transfers to 1, kill 1, resign, 8 transfer to 1, kill 1, resign

**jgm** 15:08
You need to trust the holders of the validator public keys to not slash you, and to generate an exit when required.  The transfer of excess balance has exactly the same level of trust required.

**jgm** 15:08
The transfer requirements are such that the target validator must not yet be active.

**dmitriishmatko** 15:09
We'd better solve how to make possible excess transfer  for active validators

**jgm** 15:11
Why would you want to transfer excess balance to a validator that is already active?  What would the purpose of that be?

**dmitriishmatko** 15:11
no no, to the same withdrawal target that is in withdrawal_credentials

**dmitriishmatko** 15:11
which i approved on deposit

**jgm** 15:12
That's solving a different problem, with a different set of prerequisites and a different timeframe for implementation.

**dmitriishmatko** 15:14
Assuming slashing could be contract-insured, it's not true. It's a different kind of trust. Different pools could provide different options for participants.

**jgm** 15:14
If that is necessary for trustless pools then fair enough, but none of the 40,000-odd validators out there today are in trustless pools so holding up a proposal that addresses 100% of the existing validators because it may or may not need to be extended at some point in the future to meet the (as yet undefined) requirements of a different set of validators doesn't seem reasonable.

**jgm** 15:15
And if you can provide slashing insurance you can provide rogue excess balance transfer insurance.

**dmitriishmatko** 15:15
it couldn't be applied automatically

**dmitriishmatko** 15:15
slashing - could

**jgm** 15:15
Only if you have data from the beacon chain, in which case my comment stands.

**dmitriishmatko** 15:16
yeah, we will definitely have opcodes to check validator's status, whether it was slashed etc

**dmitriishmatko** 15:16
The only question is in level of sync and delay of this data

**dmitriishmatko** 15:19
> In that case, the eth1 contract address probably would have no way to permit this balance transfer anyways. So it should be a non-issue.

**dmitriishmatko** 15:19
good point on ethresear.ch from OisinKyne

**dmitriishmatko** 15:21
so if it's signed with bls withdrawal key, this shouldn't be an issue

**jgm** 15:23
The initial permission to allow the transfers is, yes.

**potuz** 15:46
On the other hand when you first posted this proposal the argument you put forward first was that this proposal was to alleviate the hole opened by the withdrawal proposal that will clog the queue. I don't see how to reconcile this with having this proposal implemented before the other one

**potuz** 15:48
I see transfers as the less of two evils for small stakers if otherwise they'll have to wait ages to exit/entry. But I don't think we should allow small stakers to be dilluted without a reason

**jgm** 15:54
It doesn't have to be implemented before withdrawals, but makes sense to for a number of reasons.  One is to get people used to the idea that they can do transfers rather than going through the withdrawal loop, another is to allow withdrawals to be built on top of a chain with transfers to be able to look at any issues with interactions between the two processes, a third is to show some progress towards movement of Ether on the beacon chain over time rather than the current "big bang" approach.

**jgm** 15:56
This is an interesting one.  I can see most small stakers ending up joining trustless pools.  If trustless pools are built properly the benefits to small stakers would be such that they will be better of running their node as part of a pool than as an individual.  Long way to go, though, in terms of defining how the pools operate and the like.

**jgm** 15:56
However, putting in transfers early makes sense for the network, as well as extending those benefits past the point where withdrawals are available.

**potuz** 15:56
I agree, but that will require also withdrawals before

**jgm** 15:57
For trustless pools?  Yeah.

**potuz** 15:57
So I see no reason to implement transfers before withdrawals are in place

**jgm** 15:57
Apart from the reasons I just gave, you mean?

**potuz** 16:02
To tell the truth I see the three reasons you mention above "getting people used..., Allow withdrawals to be built... To show progress..." As very minor against the impact of the dilution that will be immediate to small stakers. If the max effective balance is increased to the average holding of a validator at the time of implementation I wouldn't be against this, but otherwise I'd advocate for not implementing transfers until necessary

**jgm** 16:15
I don't think that artificially limiting transfers because one set of people have fewer Ether than others is a sound basis to proceed.  There are always going to be some with more than others, for example a single validator staker could be many years until they have enough to create a second validator.

Liquidity is an important part of the picture for the network as a whole.  And I'm unsure what the "impact of the dilution" would be, but either we have few solo stakers so the impact will be small (as few exist), or we have many solo stakers and the impact will be small (as few will have 32 Ether rewards to create new validators).

**potuz** 16:17
The point is that the only thing that enabling this will achieve is effectively allowing some to compound interest, diminishing the stake of the smaller stakers given the issuance formula and without an option for withdrawal, if this is not unfair I don't know what is


### 2020-12-10

**tsudmi** 22:57
Hey, I’ve created a tool for generating shared BLS keys in a trustless manner. It’s more useful for the withdrawal key rather than the validator key as some of the steps should be performed on an air-gapped machine and are interactive. Check it out here: https://github.com/stakewise/bls-horcrux


### 2020-12-11

**djrtwo** 22:15
https://github.com/ethereum/eth2.0-specs/pull/2149


### 2020-12-28

**ghosts_in_the_code** 08:05
In a mature ETH 2.0 world won't compounding of interest anyway happen?

**ghosts_in_the_code** 08:05
As in ... is the plan really to block the withdrawal (and subsequent restaking) of returns permanently?

**ghosts_in_the_code** 08:07
Compounding of returns is a problem inherent to proof of stake itself, the only consolation is that it will only happen by a few percentage points

**potuz** 08:55
1) when withdrawals are allowed surely compounding will happen. I  am just saying that it's incredibly unfair to small stakers to allow excess transfer (and therefore compounding) before withdrawals are allowed.
2) an exponential is much larger than a linear function no matter how small the exponent

**ghosts_in_the_code** 08:59
"incredibly unfair" might have to be quantified and balanced against the benefit of the proposal i guess


### 2021-01-08

**lz3029** 01:42
Hi！The Trustless Staking Pool is very important to Eth2.0. Many users are looking forward to such a platform. When will we see such a platform come online and use it? I think it's the spirit of ETH.


### 2021-01-09

**alon.ssv.network** 11:52
trustless pools has its challenges. 
We are planing of launching a testnet in Q2 which is based on secret-shared-validators and tendermint as a consensus layer that connects all pools.


### 2021-01-20

**ghosts_in_the_code** 13:59
<@!291925846556540928> Looks like this fizzled out. Any idea when this will be taken up next?

**alon.ssv.network** 17:52
Started the work on turning the POC into a quality project 

https://github.com/bloxapp/ssv


### 2021-01-25

**roundelephant** 18:15
I think we're using two different definitions of "trustless". To me, trustless staking is enabled as soon as  smart contracts can be set as the withdrawal address -- I consider <@!291925846556540928>'s proposal to enable "trustless" staking since no one  needs to custody the withdrawal key (this is what pools like RocketPool are waiting for). 

I think you have a higher standard of "trustless" than this, right? Your proposal goes further in that it is concerned with distributing the validator keys themselves, right?

**djrtwo** 19:04
Hey, so I would like to release the 0x01 credentials very soon, but I want to better understand if the fact that the contract can't trigger exits is a major issue for this first round of credentails
(yes, maybe post merge there can be an operation type that is triggered from eth1 contract layer to the consensus to mitigate this issue but would be a different credential -- maybe a 0x02 or something)

**djrtwo** 19:05
So essentially with 0x01 as specified, an eth1 contract can custody the funds once a validator exits but the contract has no recourse or control over a rogue operator

**djrtwo** 19:05
there are unfortunate things that can come into play if the operator doesn't exit. you could imagine holding the funds hostage or something

**djrtwo** 19:06
I don't know the staking pool designs well enough to know if the 0x01 credentials are *good enough* for today

**djrtwo** 19:06
so am seeking some more explicit input around this issue

**dapplion** 19:08
How would that mechanism work?

**dapplion** 19:10
Keeping funds hostage is a worrying attack but IMO it's not a deal breaker on doing a pool today

**djrtwo** 19:10
which mechanism?

**djrtwo** 19:10
the hostage?

**dapplion** 19:10
Triggering an beacon-chain exit from eth1

**djrtwo** 19:10
essentailly, as an operator, I can say, I won't exit funds unless you pay me

**djrtwo** 19:11
likely need to define a certain interface that 0x02 credentials contracts can implement and function calls on that interface can trigger operations that bubble up to the beacon chain

**djrtwo** 19:12
the reason we can't define such an interface toay is that the details are a bit too fuzzy and dependent on exact merge mecahnics

**djrtwo** 19:12
whereas the 0x01 credentials are a much simpler promise

**dapplion** 19:13
IMO the lack of clarity in staking pool contract <> withdrawal contract interaction is more problematic than this attack. See for reference https://ethresear.ch/t/simple-eth1-withdrawals-beacon-chain-centric/8256/21?u=dapplion

**roundelephant** 20:23
I'm only versed on RocketPool. But, your proposal seems like it would be good enough for their purposes.

RocketPool validator operators must put up 16 ETH themselves and the other half is from the pool. So they wouldn't be able to hold the funds hostage without holding an equal amount of their own ETH hostage -- their protocol has an economic deterrent to this hostage scenario.


### 2021-01-26

**alon.ssv.network** 06:02
<@!291925846556540928> what do you mean by releasing? merging the spec/ merge code to the beacon-chain/ deploy a test withdrawal contract?

**dmitriishmatko** 12:50
<@!291925846556540928> one of the option is to have ExitMessage stored signed onchain in eth1 in advance on start of validator with exit epoch, say, in a year. With public key you could verify it when BLS is avalialbe in eth1. It doesn't suit all cases, but it provides shared stakers enough level of confidence as if operator doesn't submit it, anyone could do it.

**dmitriishmatko** 12:51
this way every shared staked validator looks like a bond issue with specific exercise date


### 2021-01-27

**dmitriishmatko** 10:19
it requires update of the message if there is a fork in the middle, but it's better than nothing

**jgm** 10:50
Trouble with this is it basically forces the exit.  So if, for example, there was some sort of bug resulting in exits losing funds then a malicious user could run the transaction and force the exit.

One option for this could be to have a pre-agreed fork version at which exits will be available (e.g. `0x00100000`), and publish the signed exit for that fork version.  That way, the exit will be invalid until internally everything is ready to go, then we have a HF that 'enables' such transfers.

**jcrtp** 14:19
Hi Danny, I asked <@!405158743920345128> about this earlier on the Rocket Pool server and here was his response: https://discord.com/channels/405159462932971535/704196071881965589/801246003562676234

> What did you think about his sticking point with it (that you can't make an ETH1 contract tell an ETH2 node to exit validation)?
> 
> darcius01/19/2021
> Oh I think that's fine for us, it's ultimately up to the node operator how long they wish to stake for. If they score a high commission 16ETH block from the network, they'll probably want to stake that for a while. So long as the withdrawal ETH ends up on a smart contract, that's all we really need.

**jcrtp** 14:20
I'll let him know that you're looking for feedback when he gets on later tonight

**ghosts_in_the_code** 17:49
<@!332037095482720256>


### 2021-01-28

**jakepospischil** 02:02
My understanding (correct me if I'm wrong) is that the existing BLS withdrawal credentials also can't be used to initiate validator exits; this can only be done by the validator pubkey (https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/beacon-chain.md#voluntary-exits). So eth1 withdrawal creds would be no different in this regard, right?

Either way, this should not be an issue for Rocket Pool specifically. To elaborate on <@!405158743920345128>' comment above, user stakes in RP are tokenized as rETH, which has a dynamic exchange rate for ETH based on total network value (this is reported by oracle nodes and includes eth2 validator balances). rETH can be burned for ETH at the current exchange rate, subject to liquidity.

Node operators (who hold the validator pubkeys) are disincentivised from holding validator balances hostage as they are bonded by fronting half of the deposit themselves. If they do so anyway, then they can limit ETH liquidity within RP. However, since user stakes are tokenized, users can easily exit their position on the open market at a marginal discount if this happens. The possibility of *some* illiquidity is basically implied as part of the risk for RP stakers, and is something we're comfortable with.

I can't speak for other staking pools, but I imagine the pattern of tokenizing stakes is/will be fairly common and it seems like this is not a big issue for anyone doing so.

**xer0dps** 04:44
Jakepospischil is a Rocketpool Dev 🙂

**dmitriishmatko** 09:31
there is an epoch in signed message. It could be used only on specific epoch

**jgm** 09:32
On *or after* the specific epoch for exits, no?

**dmitriishmatko** 14:11
<@!144468805697929216> Yeah
>     # Exits must specify an epoch when they become valid; they are not valid before then
>     assert get_current_epoch(state) >= voluntary_exit.epoch
I assume if you publish it, you want to exit on this epoch, publishing protects shared stakers from the case when validator operator is not exiting at agreed time.

**ghosts_in_the_code** 14:30
is there any restriction on this? like how far into the future you can do it?

**ghosts_in_the_code** 14:30
or if you claim one exit, can you make a second claim to prepone it

**dmitriishmatko** 15:01
you cannot exit 2 times

**dmitriishmatko** 15:02
you are required to have exit_epoch == FAR_FUTURE_EPOCH (endlessness)  of validator to process exit request


### 2021-01-31

**potuz** 22:09
I want to run this here which seems more appropriate than the ethstaker's discord. The proposal is for excess transfers and it seems to me that's with small changes to the spec.  Add a `earnings-recipient` to the `Validator` class. It consists of a validator index which by defaults initializes to the owner's index. Then either in calls to `increase_balance` (or in this function itself and change the name) pass `earnings-recipient` instead of the proposer/attester index. A validator would be allowed to change its `earnings-recipient` by sending a message signed with its withdrawal key. Pools can set up validators and accept deposits from small stakers this way, and no need to involve any eth1 address at this stage


### 2021-02-01

**jakepospischil** 23:53
<@!144468805697929216> submitted an existing proposal very similar to this one, you can see the full discussion around that here: https://ethresear.ch/t/simple-transfers-of-excess-balance/8263

**potuz** 23:58
I'm aware of <@144468805697929216> 's proposal but they are different on many ways. His proposal is really about transfers, this one is about simply changing the recipient of  earnings so there's no need to keep track of a transaction between validators.


### 2021-02-16

**xer0dps** 00:30
any progress towards PR 2149?

**alon.ssv.network** 09:34
Was PR 2149 suppose to go in HF1? HF2?

**lsankar** 17:05
PR 2149 doesn't require changes to the beacon chain, so merging it seems decoupled from HF1/HF2/etc.

**lsankar** 18:31
It does seem like discussion here (and on the PR) has stalled. i suspect that getting the 0x01 withdrawal cred commitment in the spec is worth doing now with an understanding that withdrawal creds that can trigger withdrawal (i.e. 0x02 option <@!291925846556540928> mentioned above) can be decoupled into a future spec update

does anyone feel differently?

**djrtwo** 18:33
Yeah, I was just looking at this again today. Sorry I've gotten general support when reaching out but a few negative feedbacks.

IMO, 0x01 functionality is *very* similar to 0x00 functionality (that is, 0x00 key will have to sign a message specifying an eth1 addr for ultimate withdrawal) so the code paths to support this additional credential are minimal

**djrtwo** 18:34
I also think that 80% of interesting usecases can be built out today and the remaining 20% that need more advanced features like reading of beacon chain state (e.g. is validator slashed?) can wait until later development

note, 0x01 can even be used when beacon cahin state can be read with new conditionals in how withdrawn funds are dsitributed

**djrtwo** 18:34
(obviously can't plan for how beacon state is read today so it would be jsut for future uses)

**djrtwo** 18:34
as for anything more advanced like eth1 triggering exits and things, we can't reasonably plan for that today so must be deferred

**lsankar** 18:35
i think there's slight nuance here as 0x01 creds (if they're eth1 addresses) can be interpreted by smart contracts built in eth1 *today*. i.e. don't require a contract in eth1 validating a bls sig

**djrtwo** 18:35
so 0x01 I think is as good as it gets today and as I mentioned has very similar logic as 0x00 so isn't a terrible increase in legacy support

**djrtwo** 18:36
yes, of course. there are plenty of things you can do with 0x01's today so I think it's worth it

**djrtwo** 18:36
I'm just saying, that on beacon chain, there wil probably be a "set withdrawal destination addr" operation that 0x00 creds wil sign

**lsankar** 18:36
it's the difference b/w being able vs not being able to compose functionality on withdrawal contracts today in eth1

**djrtwo** 18:36
and once that is done, the withdrawal of 0x00 and 0x01 looks the same

**djrtwo** 18:37
I talk about how these two things ultimately are similar here -- https://ethresear.ch/t/simple-eth1-withdrawals-beacon-chain-centric/8256/

similar in that beacon chain logic paths are similar. not in that the practical functionality for users is the same

**lsankar** 18:38
right

**lsankar** 18:39
is there any additional research/spec-ing you think should be done before merging the 0x01 pr?

**djrtwo** 18:39
I'm opening the PR right now
why don't you do a final pass as well

**lsankar** 18:39
yep, on it

**alon.ssv.network** 18:44
<@291925846556540928> 0x01 is only for newly deposited validators? How would we go about changing existing validators from 0x0 to 0x01? Will that require some changes to the beacon spec?

**djrtwo** 18:46
practically, there will be an operation in the future to allow for 0x00 validators to sign a message to specify the destination eth1 address. This could happen either in the beacon chain or when a withdrawal proof is being consumed in eth1 (assuming efficient bls in the EVM). I lean toward beacon chain side, but that doesn't matter too much here.

With the simple release of 0x01, it would not allow for any new functionality for already deployed 0x00 creds today. It would only open up new functionality for newly submitted validators

**alon.ssv.network** 18:47
Understood. Would you expect being able to change existing validators happen after the merge? Or maybe sooner say in HF1/2?

**djrtwo** 18:48
not in HF1.

Merge might be next fork after

The specification of the destination eth1 addr functionality for 0x00  is primarily there for withdrawals so I would assume that is addressed then.

**alon.ssv.network** 18:50
Got it. Thanks!

**jcrtp** 19:01
There are a lot of people in the Rocket Pool server currently spamming F5 on this PR page right now

**djrtwo** 19:02
lol

**djrtwo** 19:02
maybe they can bring down github

**jcrtp** 19:07
Thank you Danny and co 👍
[attachment: unknown.png]

**xer0dps** 19:08
wooot wooot

**xer0dps** 19:08
I guess <@!405158743920345128> finally let you out of the basement 😆

**eatdatshrimp** 19:08
Thanks Danny cheers!

**djrtwo** 19:11
thank <@!345680403052625930> 🤣

**jcrtp** 19:11
<@!345680403052625930> 🙏

**lsankar** 19:12
haha anytime

**darcius** 22:48
Thanks <@!291925846556540928> and <@!345680403052625930> for all your hard work guys, we'll put it to great use! <:simpsonhappy:405668432147775488>


### 2021-02-17

**jakepospischil** 02:41
<@!291925846556540928> couple of questions:

1) I assume that merging this PR into the `dev` branch does not constitute a commitment to 0x01; for that it would need to be merged into master correct?

2) Re: this statement:
> IMO, 0x01 functionality is very similar to 0x00 functionality (that is, 0x00 key will have to sign a message specifying an eth1 addr for ultimate withdrawal) so the code paths to support this additional credential are minimal
Once this PR is merged in, validators should also be able to (safely) deposit to the VRC using 0x01 withdrawal creds straight away (rather than signing a message using BLS key later), correct?

**dkdkdkdkdkdk** 18:43
> After the merge of eth1 into eth2, withdrawals to eth1_withdrawal_address will be normal ETH transfers (with no payload other than the validator's ETH) triggered by a user transaction that will set the gas price and gas limit as well pay fees. 
1. who will sign the transaction?
2. what happens if the transfer amount is different from the validator's balance?

**jakepospischil** 23:17
1. I believe the intent is that any ethereum address can send a tx to the system withdrawal contract for a validator, to cause that validator's balance to be transferred to its designated withdrawal address (thus, whoever sends the initial tx signs it, pays gas, etc). Might need confirmation of that though.

2. It sounds like if that happened it would be the result of a bug in the implementation of the eth1 <> eth2 bridge, or the SWC. I think if we assume that the implementation is ok then the transfer amount should always be correct??


### 2021-02-18

**djrtwo** 00:53
(1) this is correct. And if the transfer doesn't make it, the receipt will not be marked as consumed and the withdrawal will still be in limbo. It can then be tried again with, e.g. more gas or whatever the failure was

**djrtwo** 00:54
(2) a precise ETH amount would be be specified in the withdrawal receipt tree when the beacon chain withdrawal is initiated. Then the consumption of the receipt on eth1 would transfer precisely that amount

**djrtwo** 00:56
(1) I need to cut a release. There is no intention of changing what is in there, but I'll put up a minor release PR for final review and cut the release in next two days
(2) yes. I just wanted to note that in the final end of the flow (withdrawn balance heading to eth1, it is a very similar code path. Both specify an eth1 addr (0x01 is just a pre-commit, 0x00 will do it at the end) and both go into a receipt tree to be consumed in eth1

**jakepospischil** 00:57
sweet, thanks Danny! 🙂 figured that would be the case, just wanted to triple check


### 2021-02-21

**.vshvsh** 08:26
https://hackmd.io/2kKpoqE6SfaS9m5GunW90g?both <- I'm making a withdrawal protocol for Lido liquid staking, and got to a point where the draft is presentable. I'd like to have community feedback on it, is it fit for ethresear.ch?

**.vshvsh** 09:03
also, please check out this discussion

**.vshvsh** 09:03
https://ethresear.ch/t/withdrawal-credential-rotation-from-bls-to-eth1/8722


### 2021-02-23

**lsankar** 22:44
how are validator withdrawals enforced in the options you present?

is it fair to say that the main problem you're addressing in this doc is slashings that occur during the withdrawal period? i.e. making [liquid staking token deposit -> withdrawal] an atomic action despite any slashings that occur in the meanwhile?

**lsankar** 22:46
^ i think a post about the tradeoffs of solutions to this problem is ethresear.ch worthy


### 2021-02-24

**dmitriishmatko** 11:35
I've submitted an issue to the specs, eager for your comments
https://github.com/ethereum/eth2.0-specs/issues/2213

**dmitriishmatko** 11:36
it's mainly inspired by <@!291925846556540928> proposal, want to push it forward

**dmitriishmatko** 11:37
Like to see comments especially about my concerns whether to allow change for exited validators

**jakepospischil** 23:07
huge thanks for your work on the v1.0.1 spec release <@!291925846556540928> ! 🙏


### 2021-02-25

**.vshvsh** 13:23
You mean how we force node operators to exit? There's no technical solution for this on our side. We thought about making all validation keys threshold and issue an exit via threshold signing but decided against it for v1. Too many moving details, and we thought that malicious/erroneous slashings due to attacks or malfunctions were a greater threat than node operators not complying with requests for withdrawals

**.vshvsh** 13:25
It's fair to say that slashings during withdrawals are the main problem for Lido


### 2021-03-07

**alon.ssv.network** 11:53
<@!291925846556540928> what will be the next step in terms of implementation?

**djrtwo** 14:23
There are no current implementation steps for client teams. Tools could move to support it (e.g. the deposit cli)

**jgm** 14:38
One question regarding ETH1 withdrawal credentials: are they going to be considered "first class citizens" in all future operations?  Specifically, for any future operations that require a signature from the withdrawal credentials holder will a valid ETH1 signature be acceptable in the same way that a valid ETH2 signature would be accepted?

To make that question a little more concrete: Dankrad put forward a proposal that the withdrawal credentials could be used to sign an exit transaction.  If this were to go forward, would it allow an ETH1 signature in the case that the withdrawal credentials were an ETH1 EOA?

**dkdkdkdkdkdk** 16:03
that wouldn't work if it's a contract, right? I assumed that's the main use case for ETH1 withdrawal credentials

**dkdkdkdkdkdk** 16:06
why would you set the withdrawal credentials to an ETH1 EOA? it seems you're just narrowing your options with no gain

**alon.ssv.network** 17:30
That would be more complicated as a future merge would need some eth1 > beacon op code for that.

**jgm** 21:40
A better question would be why wouldn't you use an ETH1 address?  Benefits include:
  - better tooling for address generation and confirmation
  - fuller hardware support
  - checksumming of address when creating deposit transaction
  - easier to provide proof of ownership if required
  - ability to set withdrawal address to a smart contract without requiring its immediate deployment
and that's just off the top of my head.  As it stands, use of the BLS withdrawal credentials is an anachronism.  The only thing that would change that would be if future validator-related operations required BLS credentials to operate, hence the question.


### 2021-03-08

**dkdkdkdkdkdk** 14:12
do you know why BLS withdrawal credentials were introduced in the first place, then? it seems ETH1 is the "obvious" approach

**lsankar** 21:59
At the time that bls withdrawal creds were made the default, the current plan for merging eth1/eth2 hadn’t emerged as the path forward yet. So wasn’t as obvious that eth1 creds were the way to do it

**lsankar** 22:11
Seems reasonable!

**jgm** 22:28
The more I consider it the more that it makes sense with the current direction of the merge.  I don't see any value in a BLS withdrawal key unless it has some additional privileges around future operations.


### 2021-03-09

**alon.ssv.network** 11:15
I agree, i'd would go so far as to say we should consider dropping it in the future. 
It complicates things and confuses users.

**.vshvsh** 17:05
will be tricky with eip-1271

**.vshvsh** 17:06
esp. given smart contracts can invalidate signatures

**djrtwo** 17:07
I'm not sure 0x01 credentials would be given new rights in the future as that might break a security promise of today, but an extended 0x02 following something akin to dankrad's proposal might make sense. That said, arbitrary communication/signal from application layer to the beacon chain has complexity and overhead that needs to be considered

**jgm** 17:14
I'm not talking about communications from the application layer to the beacon chain, I'm talking about a future beacon chain operation that may be signed with the BLS withdrawal key.  If we can have an assurance that 0x01 credentials can sign any such operations that would pave the way to use 0x01 credentials for future deposits.

**djrtwo** 17:14
0x01 can be a smart contract in the application layer so you would have to effectively communicate something across this layer, right?

**jgm** 17:21
This is more for EOAs than smart contracts.  Basically thinking about using them as a drop-in replacement for BLS keys.

**lsankar** 18:31
Stated differently, The main use case of 0x00 creds today seems to be as an intermediate state b/w staking and eoa eth1 addresses. So why not just use eoa 0x01 creds in those cases?


### 2021-03-10

**.vshvsh** 08:14
https://ethresear.ch/t/handling-withdrawals-in-lidos-eth-liquid-staking-protocol/8873


### 2021-03-24

**zsfelfoldi** 01:00
Hi! I have a question that's slightly related to withdrawals: how hard would it be to make it possible to change your validator key without stopping validation? Changing your keys sometimes might be good for security reasons. It's fine if you can only do it while proposing a block, I guess it shouldn't be extremely hard or expensive, it does not affect the security properties of consensus.

**ralexstokes** 17:01
in theory, its doable but would lead to some consensus complexity -- you can get the same effect by simply exiting as a validator and re-entering the validator set w/ new keys if you need to rotate and this solution skips having to bring the rotation logic in-protocol

**jgm** 17:04
Yeah, changing the validator key would be painful both in the protocol and outside it (the validator key is commonly used to track validators in explorers, for example).


### 2021-03-25

**zsfelfoldi** 03:33
exiting and re-entering involves waiting months for my ETH to be unlocked and then waiting in the queue to re-enter... that is a very expensive way of changing my keys. I understand that it's not trivial to do (to change the key without stopping validation), just saying that it would be a good feature from a security perspective.

**jgm** 07:16
What attack are you attempting to mitigate?

**pietjepuk** 09:49
How do you get to the "months"? Isn't it more like 2 days?

**potuz** 11:00
I think he is referring to the fact that now his ETH is locked so if he were to attempt an exit it would take until withdrawals are implemented to actually be able to take his ETH out and then redeposit. <@!202397237962211328> this kind of change anyway won't be there (if ever) before withdrawals are implemented, so for all practical purposes validator rotation would take just a couple of days and not months.


### 2021-03-29

**tsudmi** 10:57
Hey guys, I'm trying to come up with a simple mocked version of the system contract to test against.
Based on what I've found in ETH2 specs and some discussions here, I have the following mock contract in mind: https://gist.github.com/tsudmi/4fc6aa4e3793db9d6c8637b512b23b36

If I understand correctly, the system contract address will be the same for all the validators with ETH1 withdrawal credentials.
If that's the case, then the contract above could be changed in a way that it handles multiple validators, and the `withdraw` function takes the validator index/public key as an argument.
The important part that worries me the most is whether the funds will be transferred to the recipient using the `call` as in the above link?
If that would be the `transfer` or `send` function, then I'm worried about problems described here: https://consensys.net/diligence/blog/2019/09/stop-using-soliditys-transfer-now/ 

Would love to hear your thoughts.

**jgm** 11:03
You don't need to track the balance, your withdrawal function can just send the entire contract balance.  That simplifies it down to just the constructor and withdrawal methods.

**tsudmi** 11:08
Good point, I've updated the gist.


### 2021-03-30

**tsudmi** 18:53
Does anyone know whether there could be any complications with specifying a proxy contract as an ETH1 withdrawal address?
An example of such contract: https://github.com/OpenZeppelin/openzeppelin-contracts/blob/master/contracts/proxy/Proxy.sol
There is a `receive` function, but it requires more gas than the same function without the proxy contract in front.


### 2021-03-31

**dmitriishmatko** 10:38
I think it's a point of discussion how system contract mints money
1. It transfers money
2. It just adds balance like coinbase reward works
We need to weight up both approaches. In second case you don't need receive function. As it will be pull in both cases, I guess, you get the status of operation and pay all gas when pulling in both cases

**dmitriishmatko** 10:41
It's difficult to get any beaconstate data from eth1, so withdrawal function will need to verify withdrawal data without actual access to it, so I guess we need input like that https://github.com/zilm13/SerenityPool/blob/b1715455bf8f96a31944f1935c7bb639942ac80e/contracts/SystemContract.sol#L45

**dmitriishmatko** 10:42
it uses open data from BeaconState and requires only beaconblockroot verification, which is done by appropriate opcode

**dmitriishmatko** 10:47
<@!543760088993890334> what's your preference between 2 approaches?

**jgm** 11:13
To keep the accountancy sane, the ETH1 chain should remove 32 Ether from the deposit contract address and mint the rewards.

**dmitriishmatko** 11:16
If/When we have several options for deposit/withdrawal it could make a mess. Also deposit contract is final.

**dmitriishmatko** 11:16
Anyway it's a good point to keep in mind

**dmitriishmatko** 11:22
I think it will be better to burn deposits on arrival when there is enough trust on all of it

**dmitriishmatko** 11:23
And it's more clear as these money are in BeaconState just after deposit

**dmitriishmatko** 11:53
It will be possible after merge when we have eth1 as application shard with single finalized fork

**jgm** 11:57
If we can burn deposits (actually burn, rather than send to an arbitrary address) that would make things easier.

**dmitriishmatko** 11:58
you mean some opcode instead of deposit contract?

**jgm** 12:01
Guess so, yes.  Otherwise we're in the situation where a simple "total supply" calculation of summing all of amounts held be each address across mainnet will end up with increases every time someone withdraws.

**dkdkdkdkdkdk** 13:15
does "total supply" include ETH sent to 0x0000000000000000000000000000000000000000?

**tsudmi** 14:07
I think the second one is more agnostic to the amount of gas passed to the withdrawal address.
The `transfer` call here https://github.com/zilm13/SerenityPool/blob/b1715455bf8f96a31944f1935c7bb639942ac80e/contracts/SystemContract.sol#L69 won't work for the contracts that have some additional logic in `receive` function. It passes only 2300 gas and that's only enough for emitting event.
If we want to be able to pass an arbitrary amount of gas to the withdrawal address, it's better to use `call`:
```
(bool success, ) = targetPayable.call{ value: _withdrawal.amount * GWEI }("");
require(success, "Withdrawal has failed");
```

**dmitriishmatko** 17:26
Yeah, I know about 2300 gas, it's just an option of implementation. Actually with mint by (2) approach there will not be such line anywhere

**dmitriishmatko** 17:28
I'm just trying the simplest solution to mix things together

**dmitriishmatko** 17:42
Actually it will not help much if you have one withdrawal address for several validators

**dmitriishmatko** 17:43
But transfer can force to keep withdrawal contracts small as you will need dedicated contract for every validator in network

**dmitriishmatko** 17:49
I had a task to think this out and you remembered me


### 2021-04-08

**.vshvsh** 06:13
Dedicated contract for every validator is not a good idea. It's very expensive with no real upside

**dmitriishmatko** 10:56
it's just no logic, receive money contract
on the other side you couldn't be sure to which validator belongs money you've just received


### 2021-04-27

**hellodarknessmyoldfriend** 14:03
Say i stake and only want to take out a chunk of that rewards without losing my place, is that going to be possible? I asked this a while ago but there weren’t any clarity back then. 

Thanks

**schone_wizard** 15:44
it hasn't been determined yet

**schone_wizard** 15:44
but generally speaking, the community seems to be in line with that thinking.  wanting to have a method to take the excess balance out without having to stop staking

**schone_wizard** 15:45
either way, withdrawals are at least a year away


### 2021-05-01

**potuz** 10:29
I'm looking at the doc with the proposed specification for withdrawals. What are the risks of not having the withdrawal list in the beacon state? We already hold a list of validators and they themselves hold their withdrawn epoch. So for proof of processed withdrawal that should suffice as there can be only one per pubkey.

**potuz** 10:30
I worry that with validator rotation both lists of validator and withdrawal will grow quite fast

**jgm** 16:13
If only there were some way to withdraw the excess balance without needing to exit and resubmit the validator, that would help right? 😆

**potuz** 16:16
Hehe don't pick another fight with me, I'm all for it as long as it's implemented at the same time of withdrawals. Although from reading that document it looks that the partial withdrawals that fit there won't really alleviate this but actually make it worse

**jgm** 16:21
Yeah the model I proposed stay entirely on the beacon chain.  And yeah reality at the moment is that we're most likely to see a "withdrawal and associated tidy-ups" patch that comes in after consensus upgrade.

**potuz** 16:28
Yeah I did like your proposal. It's sort of not very helpful to single validators since they're expecting to propose a block seldomly after the merge. I had proposed to simply send all rewards to another address and it's very simple to implement, but admittedly I don't know of the risks of immediate validator transfers

**potuz** 16:29
But my question above remains I'd like to know the risks in not keeping the list of withdrawals

**jgm** 16:35
It could be possible to remove the validator info (leaving a stub)  once you go past the weak subjectivity period (I think), but I suspect that we're going to end up with some way to change ownership of validators and see that being used more far more often than actually exiting (as that comes with a cost of Ether not obtained from validating whilst the validator waits for the withdrawal period to clear) so it may not end up being a concern.

**potuz** 16:47
Oh but I understand a need to keep the list of validators in the state, those already hold a withdrawn flag, I don't understand why the need of keeping an extra list with the withdrawal and the epoch, presumably one can add the epoch to the validator itself instead of a flag and then just keep the list of validators


### 2021-05-03

**mheuer** 08:45
I think **any** withdrawal method would be greatly appreciated. For some stakers in some legislations, the possibility to withdraw is extremely important because the accrued dry-income from 2021 can ruin them if they would have to tax it in 2022 before withdrawals are available. I know two stakers that are really worried because of this because they didn't estimate the ETH price increasing that much. Sure, its everybodies own risk but this aspect should also be considered.

**jgm** 12:06
I certainly agree that it's something that needs to happen sooner rather than later.  That said, the merge is a pre-requisite before this can be made available.

Personally I'd like to see a separate team working on the "merge+1" hard fork functionality, including withdrawals, but there is very much a limit to the number of people around who could work on it and there is already work on sustaining engineering for the deployed code, near-term work on Altair and London, and of course the merge.  As such I don't see it happening until at least 3rd quarter this year, and that will be dependent on how well the merge work goes through the summer.

The alternative is to find the ability to change ownership of validators.  Something I'd love to spend a bit more time thinking about, and it would still require a beacon chain hard fork, but could be something that could be built far more easily than a full withdrawal functionality.

No-one is thinking that the ability to withdraw isn't important, and I do expect there to be increasing pressure as time goes on as more and more people need to free up the Ether they locked in validating for one reason or another.


### 2021-05-05

**lsankar** 21:43
a proposal to move lido to smart contract withdrawals: https://research.lido.fi/t/project-a-design-for-smart-contract-withdrawals/569

would love to hear what folks think


### 2021-05-11

**ghosts_in_the_code** 06:57
Are smart contract withdrawals a meaningful improvement to status quo for lido? Cause validators are anyway trusted based on reputation. In theory they could still demand a ransom (in ETH) by threatening to have the ETH slashed.


### 2021-05-13

**dmitriishmatko** 13:24
I have tried to implement rewards withdrawal on the top of exit withdrawals proposal, please take a look, any feedback appreciated
https://hackmd.io/@zilm/withdrawal-spec
Link to rewards withdrawal section:
https://hackmd.io/@zilm/withdrawal-spec#Partial-withdrawals-

**jgm** 14:32
General question about the withdrawal process set in the doc: the restriction for only having a single withdrawal makes life difficult in user error situations.  It seems to me that it should be possible for partial withdrawals from active validators to be made easier (as well as full automatic withdrawals) if there was additional data in the `Block` structure.

Partial withdrawals would be operations, similar to how exits are today.  Withdrawal requests would be signed by the *validator* key (as the withdrawal credentials may be an ETH1 smart contract, and this is analogous to exits).

When the beacon chain calls the execution engine to generate an ETH1 block it also provides the list of operations that are active this block.  The operations are the explicit ones (partial withdrawals as above) and implicit ones (the automatic withdrawals as per the document).  The execution engine alters the balances of the ETH1 addresses as per the list of operations as part of its block processing.

This seems to be cleaner in a number of ways.  First, we aren't adding additional data to the beacon chain (outside of the list of withdrawal transactions in the beacon blocks).  Second, it unifies partial and total withdrawals.  Third, it allows for the situation where a user of a withdrawn validator accidentally deposits again to the validator (they can withdraw with an additional operation).

Any thoughts on this as a flow?

**prestonvanloon** 14:35
Have you considered a design where we don't add a withdrawal registry? I'm wondering, why is it necessary to maintain a historical registry of withdrawals. We don't do this for deposits, is it really necessary for withdrawals?

**djrtwo** 14:36
you need a merkle root for the execution layer to consume things from. You could dynamically build a root by maintaining the right-most branch of the tree like the deposit contract does but at the cost of complexity

**prestonvanloon** 14:37
The complexity trade off may be worth it to pay this tech debt now rather than later imo. I'd be interested in hearing more about this approach

**djrtwo** 14:38
what is the technical debt you are trying to avoid? beacon state growth?

**djrtwo** 14:39
there are other alternatives. Like a double-batch merkle accumulator

**djrtwo** 14:39
like we do with historic roots

**prestonvanloon** 14:39
yes, another long list that is maintained in the state is what i am concerned about

**djrtwo** 14:39
essentially, do a list of withdrawals per time period, then merklize that and put it in it's own list

**djrtwo** 14:40
this bounds growth nicely and allows you to use ssz hash tree root out of the box

**prestonvanloon** 14:40
right, like pending withdrawals or unclaimed withdrawals then moved into another structure or an updated root container?

**jgm** 14:43
Why do you need a merkle root for the execution layer?  As long as the beacon chain keeps its accounting correct, it should be possible for the beacon chain to provide the execution engine with a list of "and do these transfers" when it asks the execution engine for an ETH1 block, and the execution engine include said transactions.  Although the transactions could be invalid (e.g. "give me all the money"), that should make the beacon block invalid, relieving the burden on the execution engine.

**m.kalinin** 14:44
would it be inconvenient to use historical batch roots to get proofs of withdrawals that have been cleaned up from the state? do we need an extra accumulator for this specific thing?

**dkdkdkdkdkdk** 15:45
I might be missing something obvious, but would it not be possible to just add a field to the beacon block with a list of "eth2->eth1" transfers that would get passed to the execution client together with the execution block?

**ralexstokes** 21:00
if you let the caller consume a merkleized receipt, questions of who pays for gas / metering are answered pretty nicely

**ralexstokes** 21:01
this becomes even more important as we move to smart contract withdrawals etc

**ralexstokes** 21:02
haven't looked at details so may be off on intuition here but if (pending) withdrawals are large relative to how frequently we batch a state root into the historical accumulator, it may be worth our while to have a separate mechanism

**jgm** 21:03
Who is the "caller" in the case of a withdrawal transaction?  Especially if the withdrawal is automatic, it seems like it's a call by the network rather than by a particular account on it.

**ralexstokes** 21:04
i haven't looked at the automatic withdrawals, let me go see

**ralexstokes** 21:11
i see -- yeah we could treat this w/ a gas subsidy like when you make a call in the EVM today

**ralexstokes** 21:13
for "automatic withdrawals" that is

**ralexstokes** 21:14
seems like if you  have a concrete withdrawal transaction you would need to specify an execution layer address to pay some gas, if only to move the ETH from consensus space to execution space

**ralexstokes** 21:15
so the way i'm thinking about it right now is that when sufficient conditions are met, some withdrawal record is stored in the beacon state

**ralexstokes** 21:16
then, some later time, a proof can be made in the EVM against the state root and it moves ether into the EVM

**ralexstokes** 21:16
looks like the "system contract" idea in this doc


### 2021-05-14

**m.kalinin** 08:13
It is possible but relies on synchronous communication between consensus and execution. One of design considerations for the merge is to be forward compatible and allow for making this communication async if we will want to move execution to a shard at some point in the future.

The other inconvenience with this is that this scheme goes around EVM and doesn't allow for the smart contract logic executed during claiming withdrawn funds which could be useful for staking pools.

**m.kalinin** 08:20
Right. A number of withdrawals per slot/epoch will vary and it makes it a bit unpredictable in that regard. One will have to follow this number closely to be able to prepare proofs linked to either withdrawal or historical batch accumulator. 🤔


### 2021-05-17

**dmitriishmatko** 13:43
> When the beacon chain calls the execution engine to generate an ETH1 block it also provides the list of operations that are active this block.  The operations are the explicit ones (partial withdrawals as above) and implicit ones (the automatic withdrawals as per the document).  The execution engine alters the balances of the ETH1 addresses as per the list of operations as part of its block processing.
There are a  lot of issues with such approach. It's not general, not proof-verified, it requires non-native eth1 execution logic. I really don't like it. Could you document it a bit maybe I'm missing something.

> Withdrawal requests would be signed by the validator key
Yeah, signing with validator key could resolve `0x01` targets issue, let me think about it

**dmitriishmatko** 13:49
what if, simply, some of these transactions are not consumed in this block

**dmitriishmatko** 13:50
how are you going to handle it?

**jgm** 13:50
I agree it isn't general, but I don't see that being an issue because this will all be for the single requirement of moving Ether from the beacon node to the execution chain.

Regarding not being proof-verified: surely if there are proofs they must be against a root supplied by the proposers, so doesn't this still reduce to "trusting the proposer", which in turn means trusting the beacon chain (as the proposer's block will be attested to only if it is considered valid).

**jgm** 13:51
Under what situation would this occur?

**dmitriishmatko** 13:54
- we want it pulled, not pushed, so smb is paying for it and it cannot be overused, in this case withdraw and consumption is always detached
- even with push we cannot put any number of withdrawals in one block, it could be a potential threat

**dmitriishmatko** 13:56
plus we tied here to one consumption system

**dmitriishmatko** 13:56
if we want to have later l2 withdrawals or whatever it would be ugly hack over it

**dmitriishmatko** 13:57
shards, whatever

**dmitriishmatko** 13:57
it's monolith system

**jgm** 13:57
Gas fees could be taken from the tx value, or a hardcoded value (or percent) could be taken if it proved to be difficult to manage.  When you say pull, do you mean pulled from the execution layer?  Because that would be a pain.

**jgm** 13:57
And we can easily limit the number of withdrawals per block, if that's necessary.

**dmitriishmatko** 13:59
I mean someone initiates consumption of withdrawal

**jgm** 13:59
As for being a monolith: well, yes.  But given the rest of the ETH architecture I don't see requiring withdrawals of validators to go direct to the ETH1 chain being a massive long-term issue.  And if it is then I suspect it'll be in the queue with lots of other similar issues we'd face today if somehow layer 1 became unusable for the average person.

**jgm** 14:05
So there is a three-stage process of "mark withdrawal available for consumption" on the consensus layer, which is somehow reflected to the execution layer, and can then be retrieved by a consensus layer transaction?

If this is just to ensure that gas accounting happens on the execution layer it does seem a lot easier to have an operation on the consensus layer that just pushes the ETH to the execution layer at the supplied address, and either make it a 0 price transaction (with gas limits if required) or a fixed fee deducted from the amount withdrawn (perhaps burned at the consensus layer).

**dmitriishmatko** 14:05
it's monolith again

**jgm** 14:12
We already require the existing execution layer to create validators, so if we're already in that world is it such a burden to have an equivalent system to finish their lifecycle?

**dmitriishmatko** 14:19
We are not creating Validators in application layer (eth1), we have existing option of depositing funds for them there and consume this info in BeaconChain (eth2). It's not monolith tie and could be easily modified to add more deposit options. And it's one-way flow

**jgm** 14:23
By that reckoning, could we not have different withdrawal credentials that provide different information as to where to send the withdrawal values? A `0x02` withdrawal credential could send directly to a shard, for example?

It would require different logic in the beacon chain for each type of withdrawal credential, but that's going to be the case if we have different options for deposits as well so it seems analogous.


### 2021-05-18

**lsankar** 15:50
true! but having authorization of withdrawals (assuming initiated) transparnetly controlled by the DAO instead of the threshold sig group seems like a win

**ghosts_in_the_code** 15:51
true 🙂

**ghosts_in_the_code** 15:52
Validators will have to demand ransoms from the DAO then, harder to negotiate I guess. Hard to tell.

**lsankar** 16:11
just a larger group to ransom 🙂

**ghosts_in_the_code** 17:11
technically individual validator can still ask ransom

**ghosts_in_the_code** 17:11
but yeah DAO is more likely to refuse to pay then, because if they pay one they risk someone else asking next

**ghosts_in_the_code** 17:11
repeated game :p


### 2021-05-27

**cryptofreezerzkwasm** 07:39
Hi everyone, is there a timeline for activating withdrawal on Eth2? we have some slashed validators and we want to reuse their locked ethers on another newly created validators.

**cryptofreezerzkwasm** 13:01
Can someone answer this question? This is getting serious on our side...

**.vbuterin** 13:01
The first hard fork after the merge

**.vbuterin** 13:02
So realistically ~2 months after the merge?

**cryptofreezerzkwasm** 13:02
when is the merge? Thanks Vitalik..

**philngo** 13:04
The targeted optimistic timeline is Q4 2021, but likely in Q1/Q2 2022 for the merge at the current moment

**cryptofreezerzkwasm** 13:05
Thank you for the clarification.


### 2021-06-04

**langers** 06:41
<@!784446040073175040> and I would like to thank everyone for their time on the eth2 call.

The PR (https://github.com/ethereum/eth2.0-specs/pull/2454) has seen some healthy debate around the proposed 0x02 withdrawal credential solution. Please continue to contribute to the discussion - having multiple perspectives can only strengthen the ultimate solution.

To reiterate the problem we have encountered: decentralised staking pools (such as Rocket Pool) that promote independent node operators are unfairly disadvantaged compared to centralised pools (which control their own nodes).
As isidorosp said in the PR comments:
"the concern around network/ecosystem health from any possible increased incentives for side-channeling payments for block production should be weighed against the concern of a non-decentralized staking landscape, and the latter is more important, especially when considering the ethos of Ethereum in general."

For evidence on why this latter point is compelling: 
https://twitter.com/sparkpool_eth/status/1395662646951641090

We feel this is an important issue to be addressed for a variety of reasons, but we are supportive of the eth2 implementors' efforts to minimise scope creep to ensure delivery. *If* the solution was refined and agreed we would not require it to be part of the merge. Similar to 0x01 we would be fine with a promise. We would assume that when withdrawals are implemented (approx next hard fork after merge) it would be an opportune time for 0x02 to be implemented.

Many thanks again and we look forward to discussing the proposal further.
<@!301186049323958275> <@!425572898787426305> <@!291925846556540928> <@!755590043632140352> <@!219015859182632960> <@!273808422753796097>

**sky.cactus** 06:43
I am of the opinion that the thing we want to strongly encourage as much as possible is that each validator operates their own execution client and consensus client.

**sky.cactus** 06:44
I think that ensuring that solo staking has the most "advantages" over both decentralized and centralized pools is the most important endpoint to target.  In fact, I am of the opinion (not shared by all) that if we can do things to actively make pooling unattractive we *should* because pooling in general is bad for the long-term health of the platform.

**sky.cactus** 06:45
While I agree that decentralized staking pools are better than centralized staking pools, any change that makes *any* pool better than or equal to solo validators is a bit of a non-starter.

**sky.cactus** 06:46
(this is separate from the arguments I made in the EIP, though it does give insight into my biases)

**sky.cactus** 06:47
solo staking > decentralized pool staking > centralized pool staking
This change would remove one of the advantages of solo staking over decentralized staking, which would both make decentralized pool staking even better than centralized pool staking, but it would *also* reduce the benefit of solo staking over decentralized staking.

**jcrtp** 06:48
I don't mean to be disrespectful, but I mean... it costs $84,000 USD to solo stake right now

**sky.cactus** 06:48
The goal of staking isn't to turn everyone into stakers or provide a social good.  It is to secure the network.

**pietjepuk** 06:48
> This change would remove one of the advantages of solo staking over decentralized staking
What advantage are you referring to here?

**sky.cactus** 06:48
The way to achieve this is to have as many unique/independent actors involved in the staking process as possible.

**langers** 06:48
Understood but pools do exist and currently centralised pools have the advantage.

**sky.cactus** 06:49
A centralized pool gets a lot of people involved, but there is only one decision making actor.

**sky.cactus** 06:49
A decentralized pool is better, the involved people have weak decision making power, but it is still fairly limited compared to solo stakers.

**langers** 06:49
This is exactly what a decentralised pool does.

**sky.cactus** 06:50
Reducing trust requirements.  Currently, solo staking has 0 external trust requirements.  The proposed change would *reduce* the trust requirements of decentralized staking, thus making it more attractive from a trust minimization standpoint and thus giving solo staking less of an edge over decentralized pool staking.

**sky.cactus** 06:50
Can someone remind me, how many blocks to finality in PoS?

**langers** 06:51
In our model, each validator is an individual node operator - running their own consensus and execution client.

**sky.cactus** 06:51
Decentralized staking pools definitely get people *more* involved than centralized staking pools, I agree.

**jcrtp** 06:51
Well to be fair, they can use Infura or Pocket for ETH1

**jcrtp** 06:51
But yes

**jcrtp** 06:51
That's the same story with solo staking today

**sky.cactus** 06:52
Yeah, the Infura/Pocket problem is separate I think and we can ignore it for this discussion.  🙂

**jcrtp** 06:52
Sure

**sky.cactus** 06:52
How does rocket pool decide what to vote on?

**jcrtp** 06:53
In terms of block proposals?

**sky.cactus** 06:53
For voting in general with the 32 ETH validator.

**sky.cactus** 06:53
(including block proposals)

**jcrtp** 06:53
The infrastructure is identical to solo staking, the only difference is a validator is comprised of 16 ETH from the node operator, and 16 from the staking pool

**jcrtp** 06:54
When it's time to withdraw, the total validator balance is sent to a smart contract that disberses the appropriate amounts to each party appropriately

**pietjepuk** 06:54
I guess, but that isn't a big driver for many people unfortunately. I personally would prefer stronger _financial_ incentives (which mostly favor large centralized pools at the moment).

**jcrtp** 06:54
But otherwise, Rocket Pool node operators are identical to solo stakers

**sky.cactus** 06:54
So the person running the consensus client and execution client have 16 ETH stake, and then there is 16 ETH stake from random people on the internet who tag along essentially?

**jcrtp** 06:54
Correct

**potuz** 06:55
While I agree 100% that we should be trying to benefit single stakers over any form of pool, and this can be seen in my passionately fighting over small things like bad head votes on late blocks or the later 3% rewards on the sync committee. There are larger effects that as far as I'm being told are unavoidable. So if things like MEV is a thing that can't be avoided. Then I'd argue that solo staking is just for the altruistic person that wants to help the network. Thinking on the interests of that solo staker: he is currently presented with two options, either forfeit MEV earnings that may be a relevant part of rewards, or move to a centralized pool. I'm afraid that the lack of this solution or a similar one will cause solo stakers to move to a centralized pool instead of a decentralized one which is the lesser of two evils.

**langers** 06:55
But the node operators stake is at risk first. In other words they take the hit on any penalties.

**sky.cactus** 06:55
The reason I think solo pools are healthier for the network than decentralized pools like this (and all other designs I have seen proposed) is that it gives leverage to an attacker.  Essentially, an attacker now needs half as much money to attack the network because they can double their "voting power" by being a rocket pool node operator.

**sky.cactus** 06:56
This is most impactful for attacks where you *expect* to lose 100% of your stake as part of the attack but make it back in some other way.  You now need half as much ETH to execute such an attack, which halves the security of the network against such classes of attacks.

**jcrtp** 06:57
It's not exactly half, because they need to include some supplemental insurance to counter that kind of attack, but such an attack is still prohibitively expensive to launch

**sky.cactus** 06:57
Today, yes.  Tomorrow, 🤷

**pietjepuk** 06:57
That 1.6+ ETH worth of RPL is not much of a supplemental insurance imo

**jcrtp** 06:58
Ok

**sky.cactus** 06:58
We should be designing these systems so they work at all scales and don't depend on any particular valuation of anything.

**izz.y** 06:58
But we haven't.

**sky.cactus** 06:58
We strive to (usually).

**sky.cactus** 06:58
We don't always succeed, but we try to get as close as possible.

**izz.y** 06:58
Ideally the vast majority of validators would be solo validators and they would be incentivized via the protocol as such, but they aren't.

**izz.y** 06:58
It's unfortunate and it's probably also very difficult (if not impossible) to do properly

**sky.cactus** 06:58
I agree, and I *think* many others would agree that such a goal is ideal.

**izz.y** 06:58
Because you'd need some kind of built in sybil resistance

**sky.cactus** 06:59
But we need not let the perfect be the enemy of the good.

**sky.cactus** 06:59
Which leaves us with the question, which is worse:
More solo validators, but also more centralized pool validators, or fewer solo validators and fewer centralized pool validators?

**izz.y** 06:59
So the reality is that you have centralized/quasi-decentralized (i.e. permissioned) staking pools who will leverage economies of scale and take on the balance of stake ETH concentration

**jcrtp** 06:59
I would say the same thing about `coinbase` versus side-channel problems

**sky.cactus** 07:00
FWIW, it is not *obviously* clear that weakening decentralized validators is the optimal solution.  I believe it is in this case, but I can definitely appreciate that not everyone will agree on this.

**izz.y** 07:00
I'm not sure that dichotomy is completely fair, but honestly I would go for the latter

**jcrtp** 07:00
Unless I misunderstood, this is not how things will play out in reality though - the pie chart <@!376562530463776787> linked makes that quite clear

**jcrtp** 07:00
There is a large market for people that want to stake but cannot afford a solo validator, and they are going to stake one way or another

**sky.cactus** 07:01
That is, if you decrease the distance between solo and decentralized pools, while at the same time increasing the distance between decentralized pools and centralized pools, that may be a worthy trade.  You'll lose solo validators to decentralized pool validators, and you'll also lose centralized validators to decentralized pool validators.

**izz.y** 07:01
I mean it's *already* clear that centralized staking services have a huge foothold and are growing faster than anything else... so what do we do?

**pieterastra** 07:01
if decentralized pools cannot compete, small stakers will go to centralized exchanges, since they cannot become solo stakers

**jcrtp** 07:01
That is our mission indeed

**sky.cactus** 07:01
I think this is a very reasonable argument, even if I disagree at the moment.

**pietjepuk** 07:02
Do note that liquidity also comes into play here. Even without decentralized pools, one could still think of a way of allowing solo stakers to use their staked balance as collateral (with the other party assuming a certain counterparty risk of course)

**sky.cactus** 07:02
Out of curiosity, how much ETH is currently staked by people who have less than 32 ETH?  How much by people with more than 32 ETH?

**jcrtp** 07:02
The day we come up with a mechanism to let people run solo validators in such a way that pools are obsolete is the day I retire

**jcrtp** 07:02
Until then, we fight the good fight haha

**potuz** 07:02
Currently 64 under optimal conditions. I'm not sure why the question though

**izz.y** 07:03
I don't think we can know to be honest

**jcrtp** 07:03
Do tell

**izz.y** 07:03
People with >32 ETH can choose not to solo validate (i.e. validate via a centralized staking service, or LIDO, or whatnot)

**sky.cactus** 07:04
I wanted to validate my assumptions about the human response time necessary for defending against a noticed validator attack.  ~12 minutes means we cannot rely on social consensus to stop an attack against finality, and we cannot reasonably roll back finality with consensus changes.

**jcrtp** 07:04
True, just because you have the capital doesn't mean you want to (or know how to) manage a node

**izz.y** 07:04
Well one of the most efficient forms of capital allocation is to allow experts to do it for you 🙂

**pietjepuk** 07:04
Well, it's basically all the RocketPool stuff, but requiring 32 ETH for a validator instead of 16 + 16, no?

**jcrtp** 07:04
It'd still be locked up though

**jcrtp** 07:05
I must have misunderstood your liquidity comment

**sky.cactus** 07:05
All forms of "follow the leader/expert" staking lead to the "attack cost reduction" problem.

**potuz** 07:05
If there is a valid attack it will take longer than two epochs to finalize (unless the attacker has a vast majority of the network)

**pietjepuk** 07:05
No, I think you got me, I just didn't think it through 😅

**sky.cactus** 07:05
We want as many unique actors *making human decisions* as possible, that is what gets us security.

**sky.cactus** 07:06
A human decision in this case is stuff like "what software do I run".

**sky.cactus** 07:06
We do not gain security by having more people say "I blindly and automatically follow all decisions by X".

**jcrtp** 07:06
For what it's worth, RP's smart node stack offers you all four beacon clients, and its default behavior is to select one randomly

**sky.cactus** 07:07
Sure, the problem is when a malicious actor runs custom software.

**sky.cactus** 07:07
If people are running stock software we generally don't have a problem.

**jcrtp** 07:07
Ah, the side channel problem

**jcrtp** 07:07
Well, to be fair, with the `coinbase` issue we do

**sky.cactus** 07:07
That is, if we had a way of guaranteeing that eveyrone was running the exact same software we wouldn't need more than one validator.  Proof of Authority would work, as it would essentially be "proof of execution".

**sky.cactus** 07:08
(and there are system designs that try to leverage SGX to this end, which actually works if you trust SGX, which you shouldn't)

**izz.y** 07:08
This is kinda bad though, no? e.g. you end up with something like the Prysm bug and the chain breaks

**sky.cactus** 07:08
The chain doesn't break, it just has an unexpected ruleset.  😄

**izz.y** 07:08
haha fair!

**sky.cactus** 07:09
That being said, there would be value in writing 3 clients, having 3 authorities, and following consensus of 2/3.

**sky.cactus** 07:09
This would be a pretty trivial modification.  You could further add more nodes for redundancy and resilience, but at this point it is pretty standard "enterprise architecture" stuff.

**jcrtp** 07:12
Is there a compromise we can make in the (short term?) until a solution that incentivizes solo staking more is in place?

**sky.cactus** 07:15
For the current proposal, the one that would likely sway me philosophically is evidence that we will gain significantnly more "independent decision making stakers" with this change than we would lose.  Presumably, some number of solo stakers will switch to decentralized pool staking (because it is easier perhaps) with this trust minimization, and some number of centralized actors will switch from centralized pool staking (because it is a big enough trust reduction/profits are more competitive).

**sky.cactus** 07:15
This is something that will be incredibly hard to show empirically, but at the moment my *suspicion* is that we won't benefit enough to be worth the cost.  I am interested in any evidence/arguments that may convince me otherwise though.

**izz.y** 07:15
There's also the argument that there is some ETH on the sidelines waiting for a more decentralized+trustless staking option

**jcrtp** 07:16
Our concern is that *without* this proposal, the number of independent decision making stakers would be severely compromised because it trivializes cheating, which hurts staking contributors

**izz.y** 07:16
But I have no idea how you could gather that data and shore it up well enough to make a strong statistical analysis

**sky.cactus** 07:16
Yeah, there may be some amount of people with > 16 ETH < 32 ETH who want to run nodes but cannot.

**izz.y** 07:16
Well, even people with >32 ETh who do not want to run nodes but also don't want to stake via a centralized service

**jcrtp** 07:16
I don't have personal experience with this, but I suspect standing up an MEV-capable side-channel-friendly stack (and the accompanying social trust that comes with that) is more complex than changing a command line argument

**sky.cactus** 07:16
<@784446040073175040> Dose rocket pool have too many >16 ETH stakers that are able to run a node or too many < 16 ETH stakers?

**sky.cactus** 07:16
Presumably it doesn't have an exact equal number of both?

**izz.y** 07:17
Also consider that ETH treasuries of protocols/DAOs are much more incentivized to stake some of that ETH via a decentralized on-protocol solution

**sky.cactus** 07:17
Not anymore.  😢

**sky.cactus** 07:17
You just run MEV-Geth instead of Geth (for PoW).

**sky.cactus** 07:17
Just an executable swap essentially.

**jcrtp** 07:17
We don't know yet, we haven't launched on mainnet because of this problem so we don't know what the real numbers look like

**sky.cactus** 07:17
And the MEV-Geth diff from Geth is actually pretty small.

**izz.y** 07:17
This is assuming flashbots for the Searcher interaction though right?

**izz.y** 07:18
And flashbots is semi-permissioned or not anymore?

**izz.y** 07:18
(i.e. miner whitelist)

**sky.cactus** 07:18
Why not launch and just assert that node operators get all rights to block.coinbase targeted funds and see how things shake out initially?

**jcrtp** 07:18
Why not is because that isn't fair

**sky.cactus** 07:18
Arguably it is.  🙂

**jcrtp** 07:18
We *could* do that if we had no other choice

**sky.cactus** 07:19
The node operator is the one doing basically all of the work.

**jcrtp** 07:19
And they get a commission for it

**sky.cactus** 07:19
The non-node operator is just tagging along for the ride.

**sky.cactus** 07:19
Remove that commission.

**sky.cactus** 07:19
Just say they get block.coinbase and that is it (beyond their normal staking returns on 16 ETH).

**langers** 07:19
They are putting capital at risk.

**sky.cactus** 07:19
Right, but they aren't securing the protocol.

**sky.cactus** 07:19
From a philosophical standpoint, they aren't functionally doing anything for Ethereum.

**sky.cactus** 07:20
Rocketpool type stuff is valuable because it bleeds people away from centralized pools (a very good thing).

**jcrtp** 07:20
I respectfully disagree, they're enabling a new node that wouldn't otherwise exist

**sky.cactus** 07:20
But overall we would be better off if those people just walked away IMO.

**jcrtp** 07:20
Sure, but they won't

**sky.cactus** 07:21
I agree with this, but only for the set of node operators who have between 16 and 32 ETH.  Node operators who have > 32 ETH would have been solo stakers most likely.

**sky.cactus** 07:21
It is unclear to me how many people fall in that bracket (relative to the total number of unique validating actors).

**izz.y** 07:21
I don't think we can say either of these things ^^

**jcrtp** 07:21
I submit that the number of people with 16 < x < 32 is significant based on the traction around our protocol

**izz.y** 07:21
it's still way too early, withdrawals aren't even ennabled yet

**izz.y** 07:21
IMHO there's a lot of ETH on the sidelines waiting to be staked

**sky.cactus** 07:22
I agree with this as well, which is why I currently am interested in entertaining the idea of decentralized staking pools.

**izz.y** 07:22
There's a lot of > 32 ETH which DOESN'T get solo staked and LIDO has proven this

**sky.cactus** 07:22
Yeah, all of this is hard to answer because data is scarce.

**jcrtp** 07:22
It is

**sky.cactus** 07:23
Circling back, why doesn't Rocket Pool say "node operators get block.coinbase + staking rewards, tag-alongs get staking rewards only" and there are no other bonuses given to node operators?

**izz.y** 07:23
If you look at the depositing addresses to the LIDO deposit contract it's REALLY concentrated, really big deposits (now we can argue that those come from entities perhaps and not individuals, but it doesn't really change the mechanic)

**sky.cactus** 07:23
I *feel* like this could be a viable decentralized staking pool model, and even if not I think launching with this design would give us much more information to work with.

**jcrtp** 07:24
The coinbase bonuses have the potential of being massive, a significant fraction of overall value

**jcrtp** 07:24
Our commission is capped at 20% but will realistically be around 10%

**izz.y** 07:24
because reward smoothing > volatile erratic rewards

**jcrtp** 07:24
There's a fairness problem if we do that and the coinbase values end up amounting to more than 20% of the total rewards

**sky.cactus** 07:24
Yeah, definitely.  I still think it is worth trying it out because you can launch with that *today* with no protocol changes, and the data from that experiment would help inform and potentially strengthen the argument for protocol changes.

**jcrtp** 07:24
Plus, those caps are controlled by the DAO

**jcrtp** 07:25
If that ends up being a problem though, we're right back where we started and 0x02 still won't be a thing

**jcrtp** 07:25
So now we have no fallback plan

**langers** 07:25
Because centralised operators will garner greater returns and thus decentralised pools are commercially less attractive. Withdrawal credentials are defined on deposit so it would essentially hardcode most operators to that model - changing later is hard/impossible.

**sky.cactus** 07:26
You won't be *worse* off, and you may find that the solution actually is amenable to your users (and is much simpler, and doesn't have other side-channel problems).

**jcrtp** 07:26
To make up some example numbers, say the `coinbase` rewards account for 40% of the total

**jcrtp** 07:26
<16 ETH stakers will be receiving, on average, 40% less rewards

**jcrtp** 07:27
They're going to jump off and head to a centralized provider with better returns

**sky.cactus** 07:27
I'm not *yet* convinced that centralized pools won't pocket the coinbase.  🤷  We already see this in PoW pools, they are pocketing MEV rather than distributing it to their miners because they can receive MEV via side channel payments.

**sky.cactus** 07:27
I think it is more honest to be explicit about that in the contract than do it in secret.

**langers** 07:27
But they have the choice 🙂

**sky.cactus** 07:27
MEV very much could be given to hashing power, but *some* pools choose not to.

**sky.cactus** 07:28
In fact, it takes a bit more engineering work (not a ton, but some) to secretly siphon off MEV as a pool operator today.

**jcrtp** 07:28
The opposite end could be argued too: what happens when L2 effectively removes MEV and high priority fees from the equation entirely - now the node operators have a near-0% commission

**sky.cactus** 07:28
So by default a PoW pool would share MEV with hashing power

**sky.cactus** 07:28
This is unlikely to happen, because no one has any viable solutions to this problem and MEV increases over time rather than decreases.

**sky.cactus** 07:29
It sometimes *moves*, but it doesn't appear to be going away (sadly).

**izz.y** 07:29
yes but some pools share the MEV, and therefore th ere's overall increased miner rewards. long term this means that hash power should move to this pool

**izz.y** 07:29
which means that other pools will need to do the same

**jcrtp** 07:29
Are you saying it will never move off of L1 and onto L2 (where it can't affect staking)?

**izz.y** 07:30
The timeline for MEV on PoW is relatively small right now (there's the "the merge" deadline) so we don't really have time to watch the whole thing play out

**sky.cactus** 07:30
We have found this doesn't actually occur for the most part (it does a little).  I suspect it is because hashing power is priced incredibly opaquely.  Every pool has their own special magic method for calculating rewards for hashing and they are not constant and you need to run for long periods of time to find out what the *real* rewards are.

**sky.cactus** 07:30
This is an information asymmetry between pool operators and hashing power that makes it so it is very difficult to identify which pool pays more.

**izz.y** 07:31
Yeah, you need to actually "live" the rewards to figure it out, which is why I think it requires a longer timeline than we have at our disposal (for MEV+PoW)

**sky.cactus** 07:31
The MEV extraction can move to L2, but it is still present.  Also, there are some techniques for extracting MEV via L1<->L2 bridging and checkpointing manipulation (depending heavily on the design of the specific systems involved).

**jcrtp** 07:32
Wild

**izz.y** 07:32
Is there not a possibility for even more MEV extraction with ETH 2.0 given that we know multiple block proposers in advance?

**izz.y** 07:32
i.e. cross-block MEV?

**sky.cactus** 07:32
Yeah.

**izz.y** 07:32
They're announced for the next 2 epochs or something right?

**chrisco512** 07:32
One argument I tend to advance in favor of decentralized staking pools is that DAOs themselves need a decentralized pool to exist and to thrive in order to be able to trustlessly stake their ETH, and I expect DAOs to accrue a large portion of ETH over time

**izz.y** 07:32
what if you "chain" epochs by getting lucky?

**izz.y** 07:33
Imagine a massive stakig pool (e.g. 40%+) that lucks into multiple block proposers ovver subsequent epochs (like in the middle of epoch group 1, you get the validators for the next 2 epochs, and see that you have more  blocks to propose)

**sky.cactus** 07:33
MEV strategies can get pretty crazy and complex.  It is really hard to predict what will happen with any given change.  If you *could* predict that, you would make yourself rich very fast by exploiting it first.  😄

**langers** 07:33
yes that is the big one

**sky.cactus** 07:33
So the people who *do* know all of the exploits rarely talk about them publicly in advance.

**izz.y** 07:34
This is kinda the Voldemort problem

**sky.cactus** 07:34
From an Ethereum economic security standpoint, I don't think DAO staking actually helps.  What it comes down to is "who controls what software is run", and outside of an SGX-like solution (which I don't like for other reasons), you cannot have a DAO actually be in control of that.

**langers** 07:35
Think Coinbase Priority Service product...

**izz.y** 07:35
It's kinda the same as "MEV". MEV was kinda "not spoken about" because people thought that raising attention to it would prevent it from happening, but in reality it was already happening

**jcrtp** 07:35
I need to head out unfortunately but this was a very enlightening discussion, thank you everyone

**jcrtp** 07:36
I'll be back 🕶️

**langers** 07:36
Likewise gang, but would love to carry on the chat later.

**jgm** 07:38
Current epoch only.

**izz.y** 07:39
When do the proposers for the next epoch get announced?

**jgm** 07:40
Going back to the original question about withdrawal credentials, I don't believe that having a `0x02` withdrawal credential has any downsides compared to the `0x01` credentials, and does have _potential_ upsides (personally I think the upsides are pretty strong, and can help towards decentralized pools, but recognize there are arguments against them) so it's worth making available.

**jgm** 07:40
Beginning of the epoch.

**chrisco512** 07:43
A DAO can influence another DAO to run a diversified set of validators. For example, if Uniswap wanted to stake its ETH somewhere, based on the principles that Uniswap has, they will make that choice. And they have a vested interest in the security of the Ethereum network, but solo validation is not an option for DAOs

**izz.y** 07:44
OK good, so at least there's no "epoch-chaining" possible, but only cross-slot within each epoch?

**sky.cactus** 07:44
Ultimately a human is the one running/operating a particular client, and they don't have to listen to the DAO.

**sky.cactus** 07:44
Are there additional upsides besides the "makes decentralized staking pools more viable" one?

**sky.cactus** 07:45
Like are there other high level features that 0x02 enables?

**izz.y** 07:47
Someone in the PR (<@708348711054344334>) made the argument that it more closely aligns the security around rewards to the current model (where control over the eth1/execution node doesn't let someone commandeer rewards)

**potuz** 07:48
I thought that was you :) that not having it makes validators more of a target

**jgm** 07:48
It depends on what you consider a "feature", but to date the assertion has been that the withdrawal key should be the only key that has the ability to divert funds.  A `0x02` withdrawal credential would continue this assertion (and yes there could be side channel payments, but at some stage we accept that out-of-band is out of band, but we still do what we can in-band.)

**izz.y** 07:49
Yes from a "security of the protocol" perspective indeed that's me. I mean from a more technical "security of the validator and its rewards" sense.

**sky.cactus** 08:00
We are already seeing out of band networks start to be used more and more across the ecosystem because there are small advantages to using them.  Things could get worse if it is also *cheaper* to use them, which is what I believe will be the case here.

**sky.cactus** 08:01
I'm not convinced that in-band payments will reign supreme simply by nature of being the default.  I am concerned that we may end up in a future where no one is using the built-in gossip mechanisms for transaction propagation because it is cheaper to use the out of band systems.  Unfortunately, this can come with its own set of problems if the out of band system has ecosystem health downsides (related to end-user security and censorship resistance).

**jgm** 08:12
I'm not sure I would agree that out of band would be cheaper.  The additional work and cost required to provide a separate payment to a non-coinbase address would make it more likely a rare occurrence than the common case, and would run the risk of the block producer being caught taking out of band payments (at which point the decentralized pool could have some punishment method).

As for no-one using in-band protocols for transaction propagation: if there were no in-band transactions then it would wipe out a large chunk of ability for MEV, as there would be no mempool to mine.  And so value for the out-of-band transactions would drop, more transactions would move in-band, and the pendulum swings.

It's definitely a dynamic system, and I don't think that out of band transactions will go away, but I also don't think that in band transactions will go away and so I continue to see benefits for the `0x02` credentials.  It may not be the best solution, but it's a solution that has benefits and is consistent with previous statements from the eth2 team about their desire for who controls funds in a validator.

**sky.cactus** 08:14
Shadow mempools just reduce the number of people who can extract MEV, they don't remove the MEV.

**ghosts_in_the_code** 08:15
"I'm not sure I would agree that out of band would be cheaper.  The additional work and cost required to provide a separate payment to a non-coinbase address would make it more likely a rare occurrence"

Out of band payments dont need to be made on block by block basis

**ghosts_in_the_code** 08:19
offtopic but are you concerned of the same happening for block propagation as well? block producers might stop propagating blocks publicly, just among each either ... and provide minimum needed info to the shadow mempool operators

**sky.cactus** 08:24
No, because your chain won't be followed by the *users* of the network if you don't provide block bodies.

**ghosts_in_the_code** 08:25
so you provide them through the same people who operate mempools

**ghosts_in_the_code** 08:25
not saying whole chain goes private

**jgm** 08:25
Depends on how shadowy the mempool is.  It's easy to imagine a commit/reveal setup where the individual transactions are not made visible until the producer has committed to including them at specific locations in the block.

**ghosts_in_the_code** 08:25
but propagation may be through certain fixed entities

**ghosts_in_the_code** 08:26
because its cheaper than directly propagating to *everyone*

**sky.cactus** 08:26
Without in-protocol support, the block producer becomes subject to data witholding attacks.

**sky.cactus** 08:26
I *would* be interested in seeing in-protocol support for commit-reveal transactions that addresses the data witholding problem.

**sky.cactus** 08:26
Yeah, this already happens.  I think it is BloXRoute's entire business model in fact.

**sky.cactus** 08:26
But BloXRoute basically says "we'll get your block to *everyone* faster than the gossip network will".

**jgm** 08:27
Which is a plus point for in-band transactions, hence the general point that I'm trying to make that having `0x02` credentials is likely to keep in-band in-band, _perhaps_ create some out-of-band situations, but still provide the primary benfit.

**ghosts_in_the_code** 08:29
And once everyone starts using bloXroute ... can stop the block propagation through gossip?

**ghosts_in_the_code** 08:30
and maybe then even other validators need to go get the data from bloxroute

**sky.cactus** 08:31
Miners are currently strongly incentivized for their transaction to get propagated, so I believe they send to both BloXRoute and the gossip network.  This is good because it means BloXRoute cannot censor in their position of power, they can only improve performance.

**ghosts_in_the_code** 08:32
if a supermajority of miners has a agreed upon channel where they communicate blocks with each other .. say bloxroute ... and the public is also already used to getting data from this channel ... then miners wont bother to propagate elsewhere?

**ghosts_in_the_code** 08:33
and now if this intermediary is earning something from this whole setup .. they can pass some of that onto miners, giving miners an incentive to not break from this arrangement

**ghosts_in_the_code** 08:33
not sure how much they can earn though

**ghosts_in_the_code** 08:37
incentive is basically for other miners to mine on top of them, right? but smaller miners are more desperate (economically) to follow whatever big miners want (say which communication channel to use) than vice versa

**dkdkdkdkdkdk** 08:39
what about those potential node operators who can't afford 16 ETH? where do you draw the line?

**sky.cactus** 08:42
The business model for BloXRoute is to be paid by miners and other people who need fast propagation.  A "kickback" to miners would be in the form of a discount to the miner's costs at best.

**ghosts_in_the_code** 08:43
not sure of current details but bloxroute could survive purely on user's fees i guess? why charge miners?

**ghosts_in_the_code** 08:43
i mean they can even discount both sides and operate at a loss if there's a realistic way to get to this profitable centralised equilibrium later on

**sky.cactus** 08:55
I think miners are actually their primary target.  Users are a new entrant into their system I think.

**ghosts_in_the_code** 08:56
cool, but still suggesting a hypothetical like https://discord.com/channels/595666850260713488/748530848470663208/850290978052112384 might be more relevant for rollups actually cause block producers and users are both more time sensitive

**ghosts_in_the_code** 08:56
(so maybe not bloxroute)

**veekta** 21:22
really cool discussion going on here. if we went with <@!301186049323958275>'s suggestion to just release rocketpool and allow the node operators to pocket the `coinbase`, I don't see why any node operator would ever ever solo stake rather than try to get in as a rocketpool node operator, since theyll be pocketing 100% of those rewards with 50% of the capital (of course there will be much less incentive for those with <16 eth to join in at that point as well. They'll just go to a centralized service with more traditional guarantees)

**veekta** 21:32
Ultimately, when decentralized pools such as rocketpool are added in, regardless of the implementation, I think they will eat into most of the solo staking pie. However, given that rocketpool essentially runs a collection of solo stakers with double the voting power, this may actually help with network security bc it will give solo stakers more power compared to centralized pools. It would basically be a "solo staking incentive" provided by rocketpool rather than the base protocol.

**gator__1** 22:15
I think this recent proposal by vitalik is relavant to the possibility of solving the side channel issue (he mentions decentralized pools): https://ethresear.ch/t/proposer-block-builder-separation-friendly-fee-market-designs/9725

**paniczone** 22:56
I just read the discussion from this morning, it was very informative I appreciate everyone collaborating on this

**paniczone** 22:56
On thing I think that wasn’t discussed nearly enough though was the ability to use tokenised staked ETH more or less the same as regular ETH when we have merged:
In my opinion, the ability to use interest-bearing tokenised staked ETH as collateral in DeFi, in regular trading and just in simple hodling means two things: that quickly all pooled ETH will also be represented by an ERC token, and that pooled staking>>>>solo staking from a financial perspective for all stakers who have DeFi in mind

**paniczone** 22:56
If my thesis is correct, then there will be an immense demand for liquid staking as we approach merge and when it becomes possible to unstake nonliquid staked ETH

**paniczone** 22:56
The problem that decentralised staking pools have is that for every 1 liquid staked ETH there is 1 locked staked ETH that cannot be liquid, and for security reasons its very difficult to advocate for otherwise, perhaps the ratio of liquid to illiquid ETH could improve but not by much

**paniczone** 22:57
On the other hand, centralised staking pools scale trivially and can tokenise all 32 staked ETH of every node they produce. 
Imagine this, a major CEX offers all ETH trade pairs in their own version of tokenised staked ETH, offering a commission discount for trades on those pairs and interest on those tokenised staked ETH holdings. This will certainly happen as it benefits both parties.

**paniczone** 22:57
An extremely large portion of ETH just sits in exchanges or in smart contracts and it is imperative that we can make the maximum decentralised alternative as financially viable for the staker as possible, to make the cost of Doing The Right Thing as low as possible.

**paniczone** 22:57
For the simple reason(and a few smaller reasons) that liquid staked ETH is more desirable than illiquid staked ETH, and decentralised pools must print liquid staked ETH roughly 1:1 with staked ETH, decentralised pools will always charge a higher commission IMO.

**paniczone** 22:59
The cost to the staker of doing what’s best for the network must be as low as possible. Therefore I submit that 0x02 is essential, although it is an imperfect solution, as part of the wider picture of making decentralised pooled staking as desirable as possible in order to promote as much client diversity as possible, as tokenised/pooled staking will unavoidably dwarf solo staking by some margin.

**chrisco512** 23:51
Ultimately under a dpool, it's a collection of individuals that are running the validators. And the network statistics such as client diversity, uptime, history, etc are transparent for inspection. To your point earlier, DAO staking indeed does help Ethereum from an economic security standpoint. without decentralized pools, DEXes and other DAOs are forced to pay Coinbase and Binance for security while CEXes use MEV to extract value from DEX customers and 1559 burns the gas that DEX customers spend. It's a really messed up mechanic that doesn't encourage and enable DEXes to stake especially given the fact that DAOs / DEXes have the highest interest in maintaining the security of the network. At least with competition among dpools, DAOs will be able to choose how to allocate their capital and by accruing governance tokens over the pools, influence the development of decentralized pooling protocols


### 2021-06-05

**jcrtp** 04:11
Sorry, just getting to this - we draw the line at 16 ETH for node operators, because we don't want to encourage a situation where you can have over 100% leverage to attack the network

**vgr2774** 08:31
If we look at the actual data regarding validators (Solo, CEX related, Others) we can already see that CEX related validator market share is high. There are lots of people who can't afford to run a solo validator or don't want to go through the effort to run a node but still want to stake their ETH. Like it or not, these people look at the options available and will mostly put financial incentives before the health of the network. Assuming that RP launches as-is, CEX'es would only have to share a fraction of the MEV/coinbase rewards to have a serious advantage over decentralized pools. 0x02 partially solves this problem because at least there's a fair distribution of the coinbase rewards to all actors in the pool. Wouldn't we rather have these people consider joining a decentralized pool as a node operator or as a regular staker where we have 1 human per validator instead of 1 company for all validators?

**jgm** 08:35
There are some serious tax considerations here.  Swapping one asset (ETH) for another (staked ETH) is considered a disposal in many jurisdictions.  Lots of people have ignored this, in a "they kind-of look the same if you turn your head sideways and squint" manner, but it's going to cause some major problems when the tax authorities come calling.

(This isn't a problem for everyone, but _e.g._ long-term holders will not want to expose themselves to this.)

**zwit** 14:57
capital efficiency dictates that this locked ETH will be - and is -  tokenized by pools to allow defi plays, this is a greater threat than decentralized exchanges like RP diverting people from solo staking, as it will generate more yield

**paniczone** 16:34
There are strategies which may enable a large ETH holder to gain exposure to tokenised eth but still avoid that taxable event. They will begin to emerge as the market matures imo, most notably it will be possible to use a platform such as aave to borrow staked ETH using ETH as collateral. One could borrow most of the value of their regular ETH collateral as staked ETH, paying a small premium to those who are willing/able to take the regular taxable route to obtain their staked ETH

**paniczone** 16:55
FWIW I think the cost of this strategy may be very low as eventually a defi lending platform will tokenise the staked ETH deposits similar to how aave has tokens for interest bearing ETH that can be traded

**vgr2774** 18:19
I think we need to focus our arguments around 2 topics; 

- why decentralized pools are of benefit to the network without harming decentralisation.

- the security risk/attack vector that exists by allowing the coinbase to be set by an address that is not related to the address related to the withdrawal address of the validator.

**peter.davies** 19:12
I'm not convinced that converting ETH to rETH (or whatever form of staked ETH) is likely to be a taxable disposal. Generally tax law is only concerned with beneficial ownership and I can't see how that counts as a change in beneficial ownership. I go from owning 1 ETH to owning 1 ETH, just through a more circuitous route.

**greg7mdp** 20:08
Not really. I have over 32 ETH but I'd rather run two rocketpool nodes than a solo node. I believe that the 32 eth that complement my 32 eth will most likely come from people who would stake on CEX otherwise, so really in that case me running two rocketpool nodes instead of a single solo one just takes 32 ETH from CEX staking, and does make the network safer.

**greg7mdp** 20:33
Except that if the RP node operators pocket all the coinbase, and CEXs share some of it with their stakers, it will be more attractive for small holders to stake with CEXs, thereby killing RP staking (as the RP node operators won't get the 16 eth needed to complete their node).
For the system to remain in balance, RP staking has to be at least slightly more attractive than staking on CEXs for small holders, because it is less easy. Without 0x02, RP is at the mercy of the first CEX who decides to share some of the coinbase revenue in order to kill RP, and this would remove the only possibility for small holders to stake in a decentralized way.

**tedsteen** 21:02
I plan to run a RP node and I don't intend to pocket all the coinbase.

**greg7mdp** 21:10
Neither do I. I'll be happy to get my share (maybe 50% + 5-20% of the other 50%). Would seem a fair reward for the node operator.

**gator__1** 21:13
I don't think we should assume NOs are irrational (go against their economic incentives) tho

**potuz** 21:16
I agree on the second point: having the coinbase on the execution client makes it a target unnecessarily.  
I disagree on the first point: any advantage to any form of pool over solo stakers harms decentralization. Perhaps you can sell it as the less of two evils. But true decentralization lies with users running nodes, and if there's incentive to have the few users that are technically apt to run nodes and economically solvent to do so, to move to pools (decentralized or not) then we're doing something wrong

**jcrtp** 21:19
Regarding the first point, it's fair to say that the current PoS architecture does not support the participation of people with less than 32 ETH, and until it does so, this will remain a problem

**potuz** 21:21
That's fair, those users will look for pools regardless. The problem is having incentives for myself to run 64 ETH  on a pool instead of two nodes

**greg7mdp** 21:21
> if there's incentive to have the few users that are technically apt to run nodes and economically solvent to do so, to move to pools (decentralized or not) then we're doing something wrong
You are missing half of the equation I think. We are not talking just about moving solo stakers to a decentralized pool. 
We are talking about moving solo stakers + equivalent ETH amount of CEX stakers to decentralized staking.

**jcrtp** 21:22
But that's what I mean, and what <@286614389061058561> made apparent - those people with less than 32 will stake one way or another, and that cannot be ignored

**veekta** 21:22
There's also the fact that rocketpool decentralized pools are more like a collection of solo stakers who now have 100% more leverage rather than a pool controlled by rocketpool only

**veekta** 21:23
The lesser of two evils argument is pretty strong imo when the alternative favors cex so heavily

**potuz** 21:25
This diverts from my reply: <@357606845965139975>  statement literally said that decentralized pools do not harm decentralization to which I answer they do: incentivizing those that may stake solo to move to pools (any kind)! Harms decentralization

**jcrtp** 21:26
I agree with you, and I agree with the lesser of two evils assessment

**jcrtp** 21:27
I am simply offering that until the protocol itself supports first-class staking with an arbitrary amount, one of those evils will exist

**jcrtp** 21:27
I do not know of a solution that removes them both

**greg7mdp** 21:30
>  incentivizing those that may stake solo to move to pools (any kind)! Harms decentralization
not if they prevent an equivalent amount of ETH from staking on cex.

**veekta** 21:31
it'll be interesting to think of how ultimately rocketpool may be "copied" in the future with different parameters.. giving pool stakers the ability to increase leverage with other economic incentives (maybe higher % return for the tagalongs) such that we end up with a sliding scale of pool stakers with varying degrees of power over a pure 32 eth solo staker

**jcrtp** 21:31
This is the lesser evil argument IMO, which implies that the ideal situation is one in which the people with less than 32 ETH simply do not stake

**jcrtp** 21:32
I don't know why that picture was there, I blame android haha

**jcrtp** 21:32
Sorry

**greg7mdp** 21:34
> the ideal situation is one in which the people with less than 32 ETH simply do not stake
Clearly some people with less that 32 eth *do* stake

**jcrtp** 21:35
Yes

**jcrtp** 21:35
That brings us to the situation today

**greg7mdp** 21:36
So reasoning as if these don't matter makes little sense, especially if we are bothered by CEXs grabbing the lion share of staking and centralizing the consensus mechanism

**vgr2774** 21:42
In a world where some people don't have 32 eth and still want to help run nodes without actually running nodes & people who want to run nodes but don't have 32 eth I would say that these kind of people (& by extension ethereum) are better off if a decentralized pool option exists, definitely if we see that these people currently go to centralized options.

**greg7mdp** 21:43
The way I see it, currently a few large exchanges have a very large share of staking. Solo node operators are not keeping up with the growth in exchange staking.
The only chance we have to prevent CEXs controlling the Ethereum consensus mechanism if if small holders have a decentralized alternative to CEXs. Currently all that ETH is flowing to exchanges.
As far as I know rocketpool is the only such solution. 
So it seems very important - possibly critical - that the ethereum protocol allows such decentralized staking solution to exist and flourish.

**jcrtp** 21:44
Yes but even if it weren't, a different solution would still be negatively impacted by not having 0x02

**potuz** 21:47
I am not opposing to 0x02 per se. If you scroll back in the server you'll find that I suggested this essentially a while ago:
https://discord.com/channels/595666850260713488/692062809701482577/847417670466011156
However I tend to agree with <@301186049323958275>'s concerns about dissincentivising solo stakers

**veekta** 21:48
i guess it's just the issue that we currently face regarding the state CEX validators

**gator__1** 21:48
I agree with potuz in regards that any pool will take over solo stakers but I don't personally see a future where solo stakers can have as much power as centeralized entities unless you somehow ban centeralized entities even if RP doesn't launch

**greg7mdp** 21:48
Without affirming that 0x02 is absolutely required, I wonder if all can agree that the CEXs having a larger and larger share of staking is a problem, and that we should strive to encourage and enable any solution which allows small stakers (just a couple eth or less) to stake on nodes not controlled by a large, centralized entity.

**veekta** 21:50
minor semantics, but more like we are trying to disincentivize CEX stakers as much as possible

**jcrtp** 21:50
This is my opinion as well, damage to solo staking is not desirable but may be unavoidable

**veekta** 21:51
this still requires the economics of rocketpool or other decentralized pools to be more attractive to <32 eth stakers than CEX staking

**gator__1** 21:53
Btw keep in mind as Langers stated above, the current trend is for CEXs/centeralized entities gaining market share over solo stakers so this is not a hypothetical situation. It's happening already

**jasper.the.friendly.ghost** 21:53
The world in which there are only solo stakers or centralized pools is a losing one for solo stakers, *even without MEV.* Clearly economies of scale support centralized pools if MEV is allowed. However, as others suggest, economies of scale with liquid staking will create opportunities for centralized pools to offer higher returns per ETH. I contend that in these universes, solo staking falls to pools. We can think of the pool stakers (<32 ETH) as just capital looking to go somewhere. This capital has no option for staking except for DeFi (providing limited ETH security) or CEX staking (undesirable security).  This capital going to CEXs is bad for solo stakers as it increases the power of liquid staking further.

**vgr2774** 21:53
And that can't be the case if we can't share the coinbase rewards with every actor on the decentralized pool. Because if CEX solutions have this option & offer better rewards (e.g. sharing part of the extracted MEV) then decentralized pools won't stand a chance.

**vgr2774** 22:08
If people have to choose between having X(X)% less rewards but helping decentralise the network or having more rewards and go with a CEX option, you can be sure that most of them will be choosing the CEX option. I can't see CEX staking going away any time soon. So if there's a chance to level the playing field for the decentralized option, I think less people would choose the CEX option. This is only valid if the attack vector for the decentralized pool is limited. For Rocketpool, it's 16 eth to run a node but that's still a large investment for a lot people and every validator is actually run by a human being. While every eth staked on CEX alternatives is an eth more that 1 company/entity can potentially use to attack the network. I agree it's the lesser of 2 evils but imo it's still decentralized. Every validator on RocketPool is up because someone put in the effort to make it up & running, maintain it, guarantee uptime and put in a sizable amount of capital.

**paniczone** 22:44
I think "moving to pools" may be an inadvertently misleading phrase, in proof of work pools are all centralised by nature with only one entity in the middle observing the blockchain and posting blocks, thats not how a 
decentralised pool works under proof of stake at all. An individual with 64 ETH instead deciding to run 4 rocketpool nodes isn't "moving to a pool", the pool is moving to him and his political power over the network is increased with ETH that otherwise would have gone to the centralised pool which can be more thought of as a traditional pool

**paniczone** 22:59
While decentralised staking may multiply the political power of individual centralised staking pools who decide to use it, it does not multiply the political power of centralised staking as a whole, as most decentralised staking depositors would deposited to a centralised solution otherwise. 
On the other hand, decentralised staking does multiply the political power of individual stakers as a whole, as they are able to spin up more nodes with the ETH that would have been on a centralised pool otherwise
This is what "moving to a pool" means in this case and I think it should be encouraged


### 2021-06-06

**sky.cactus** 03:35
I suspect that there are people who have less than 32 ETH and value the trust minimization offered by rocket pool and will choose it over CEXs, even if block production rewards aren't shared.

**sky.cactus** 03:36
It is also possible that CEXs will keep the block production rewards, like we see mining pools doing today in PoW with MEV.

**a35u** 03:57
is there any indication what the CEXs will do about MEV? is there any communication with them?

**sky.cactus** 04:01
My guess is extract and pocket.

**greg7mdp** 04:02
It is possible that CEXs will keep the block production rewards, yes. If that happens, being a rocketpool node operator will be very profitable, I think, because you'll be able to run double the amount of validators vs a solo staker and keep all the block rewards. It doesn't seem quite fair to me, but I guess you are right it is not that different from the current state with PoW. I personally would benefit from this. But then there would be little incentive for small eth holders to stake with RP, unless RP took your suggestion and removed the commission altogether, relying on the block rewards to compensate the node operators. 
On the other hand, if the block rewards were fairly distributed by RP, it would make staking via RP very attractive for small holders, esp. if exchanges do not share the block rewards as you expect (because RP would then provide  significantly better returns). So the eth may flow away from centralized exchanges, towards decentralized nodes operated by RP node operators, reversing the current trend. Seems desirable to me, especially since if RP is not successful, it seem that higher and higher staking centralization is just about guaranteed.

**jcrtp** 04:03
I will note that Dave said removing the commission is not realistic, it is used for other mechanics behind the scenes so it has to stay

**sky.cactus** 04:03
I very much think RP should remove the commission.  I think the benefits of being a block producer for twice as many blocks significantly outweigh any commission you may get.

**sky.cactus** 04:03
Where can one get details on these other mechanics?

**jcrtp** 04:04
Your best bet is to probably interface with him tomorrow directly

**sky.cactus** 04:04
Note: I'm not making an actual proposal with the following, mostly just contemplating/thinking out loud.

Proof of Stake gives us a new ability to slash bad actors after-the-fact via social consensus.  I wonder if we, as the Ethereum community, could just go into Proof of Stake with the general understanding/agreement that centralized staking is disallowed and if we (the community) notice a centralized staking pool we will slash it via hard fork?  In theory, not all rules need to be hard coded anymore because of the delay in withdraws.

We obviously wouldn't be able to stop all centralized staking, but we would be able to limit their growth a bit by forcing them to operate in the shadows and not publicly market their services (thus making them hard to find).

**jcrtp** 04:06
I'm personally a proponent of natural selection; if all options have a fair seat at the table, we will hopefully see a migration towards a more decentralized option organically

**sky.cactus** 04:07
That seems very unlikely without incentive mechanisms driving that.

**sky.cactus** 04:07
One such incentive mechanism is punishing people who behave against the interests of the protocol.

**dybsy** 04:08
This presumes everyone is operating with the same ultimate incentive; however, we would effectively be pitting the ethos of decentralization against personal (and corporate) economic interest. It would be great to believe natural selection would tend toward decentralization, because that's what most of us want, but history and common sense suggest otherwise.

**greg7mdp** 04:09
>  if we (the community) notice a centralized staking pool we will slash it via hard fork?  
Could we use such a threat to try to prevent some MEV? I'm not sure if it can be proven that transaction manipulations occurred though.

**sky.cactus** 04:09
Possibly, but that is a bit more fuzzy and harder to come to social consensus on.

**yokem55** 04:09
Right now Coinbase is using different addresses for each of their validators. Unless there is a good way to identify which ones are part of a pool and which aren't , a social fork slashing won't work.

**jcrtp** 04:09
My concern with force-slashing a known centralized pool's validator is it will turn into an endless cat-and-mouse game and won't have the desired effect

**avy2515** 04:10
just make sure the rules are crystal clear before slashing anyone

**jcrtp** 04:10
I also don't believe a decentralized option would need an additional incentive over a centralized one to gain appreciable market share if they provide the same benefits to the <32 ETH stakers

**sky.cactus** 04:10
Yeah, that is certainly possible, maybe even likely.  I brought it up merely as a thought experiment, with a weak hope that maybe it would spark some better idea.

**potuz** 04:14
I believe we need CEX. People again and again have demonstrated they don't care about decentralization (look at BSC). And they will stake on their exchange unless the benefits of other methods are significantly higher to justify moving the funds. I believe that if we ban CEX what will happen is we'll see big chunk of that ETH being converted to other coins and staked in the CEX anyway

**jcrtp** 04:16
I think this is a realistic view of how it would play out

**greg7mdp** 04:17
Maybe there would be support for accepting the 0x02 proposal, if the RP DAO committed to only match the distribution % of block rewards done by the exchanges. So in effect we keep the system balanced. If the exchanges don't distribute block rewards to small stakers, RP doesn't either. If exchanges provide a higher APR (say 15%) by using the block rewards, RP matches that higher percentage to stay competitive (by using up to 1/2 the amount captured in the coinbase address). That last possibility may discourage solo stakers from switching to being RP node operators.

**jcrtp** 04:18
To make sure I understand, you're saying that a decentralized option would need some kind of economic advantage to outweigh the simplicity of one-click staking that CEX's provide?

**jcrtp** 04:20
This isn't a general argument (which I try to stick to with respect to 0x02) but in Rocket Pool's case, it does have a website that provides similar one-click staking functionality (provided you know how to use a web3 wallet, which admittedly is its own barrier to entry)

**jcrtp** 04:21
I would suggest that the tokenized staking provides such an economic advantage

**jcrtp** 04:21
Perhaps not, I'm not an expert in that area - I just build stuff

**gator__1** 04:27
I think a lot of mining pools do give out MEV. Here is ethermine announcing it: https://www.coindesk.com/ethermine-adds-front-running-software-to-help-miners-offset-eip-1559-revenue-losses. flexpool: https://www.reddit.com/r/EtherMining/comments/m0wswe/flexpool_celebrating_1000th_block_with_beta_mev/ Sparkpool: https://www.reddit.com/r/EtherMining/comments/mvbv3b/sparkpool_shares_mev_rewards/ Here is random people talking about their MEV rewards: https://www.reddit.com/r/EtherMining/comments/nm294b/mev_income_doubled_since_10_days_ago/ . I think it'd be very unlikely that a big chunk of pools and every person crunching the numbers is lying no? Btw Lido which is a permissioned staking pool is working on pooled MEV for eth2 already: https://github.com/flashbots/raytracing

**gator__1** 04:27
sorry for link overload

**sky.cactus** 04:28
That is fine.  Our goal here shouldn't be to pump our bags, but rather to build a secure censorship resistant execution platform.  If we lose some people who have no interest in those things and gain security from it, that is OK with me.

**sky.cactus** 04:29
I would prefer a data-first approach personally.  Launch RP with block production benefits going to the operator of the execution client and remove the commission, and see how that works out, what the user feedback is, how participation compares to CEX, etc.

**sky.cactus** 04:30
Another option would be to have a *negative* commission to offset the benefits of block production rewards.

**potuz** 04:30
I think we are evaluating with different degrees the risk of losing ETH on CEX. I think that iF ETH currently on CEX is liquidated that could be a mortal blow to ETH as whole

**sky.cactus** 04:30
How so?  Just because we'll lose some holders?

**potuz** 04:31
Because of the loss in liquidity will imply lose of value which will imply lose of developers and the ball continues

**sky.cactus** 04:31
A lot of mining pools say they are giving out MEV rewards, and do give out *some subset* but then "secretly" pocket a large portion.

**sky.cactus** 04:32
Mining pool operation is not the most honest field from what I have seen.  Some pools are more honest than others, but there is a *lot* of sketchy/scammy stuff that goes on.

**potuz** 04:32
What are centralized non custodial services going to do with block rewards. I mean services like blox?

**sky.cactus** 04:33
I think most Ethereum developers are more resilient to market fluctuations than that.  This argument is essentially, "we need to pump our bags for Ethereum to succeed", which I disagree with pretty strongly.

**gator__1** 04:33
well as long as CEXs/centralized staking providers give out a significant enough portion to counteract even -100% commission of RP, we have the same issue. They don't have to give out all MEV

**jcrtp** 04:34
My understanding is they have to manually track the rewards they earn, which validator they belong to, and send them out accordingly - they have expressed interest in 0x02 forcing the execution client to do this automatically (see https://discord.com/channels/595666850260713488/692062809701482577/847367811096903680)

**potuz** 04:35
Yes, Alon left comments in the PR was well, that is why I ask

**greg7mdp** 04:35
>  negative commission to offset the benefits of block production rewards.
I think this assumes that all RP node operators are sophisticated enough to extract as much block production rewards as possible. That is very likely not the case. If a RP node operator was not extracting block rewards, then RP staking (with a negative commission) would be a losing proposition.

**sky.cactus** 04:36
Extracting MEV today is not particularly hard, you just run MEV-Geth instead of Geth.

**sky.cactus** 04:36
I assume that will be fairly similar under Proof of Stake.

**sky.cactus** 04:37
You can certainly do better than that, but just running MEV-Geth gets you a good portion of the way there and you can then tune/maximize from there.

**potuz** 04:37
I was under the impression that pools would be more likely to receive bundles than a random solo staker

**sky.cactus** 04:37
The goal of Flashbots is to "democratize" MEV, which means making it so anyone can run a searcher and anyone can run a custom miner.  There have even been talks about weakly integrating some of this directly into the Ethereum protocal.

**potuz** 04:38
If the mev opportunity would be just running geth-mev and the same for solo stakers than pool operators, then I don't see much reason in switching

**sky.cactus** 04:38
For Proof of Work at the moment there are some risks with allowing any miner to participate, but a lot of these risks go away with Proof of Stake, and there are privacy solutions being developed that will fully mitigate them.  I am optimistic that by the time PoS launches, FB will allow any staker to participate.

**potuz** 04:41
In that case the benefit of switching to pools is only the socialization of this reward and avoidance of the time risk. Not the reward itself.

**potuz** 04:41
That makes me happier

**potuz** 04:41
The situation is not as bad as I thought

**gator__1** 04:42
btw flashbots is also working with RP on MEV client stuff so I don't think ease of access will be an issue either. The big question is will any negative commission (can't go past -100% because we can't access their coinbase obv, only normal staking rewards) be able to offset MEV?

**greg7mdp** 04:43
So what is to stop the exchanges from distributing a small percentage (say 15%) of the block rewards to small stakers, like current POW pools do? This will be enough to make RP unattractive, and push all small stakers towards pooling their ETH in exchanges. Don't we want RP to survive to fight the centralization trend?

**jcrtp** 04:45
My understanding is Micah's intention is to make *all* pools unattractive, and this scorched-earth slashing approach is certainly the most direct way to do it

**veekta** 04:46
yeah i see the idealogical argument to it, and I'm sure Micah doesnt mean that that will definitely be the way to do it, but I can't think of an actual way that doesnt become a perpetual cat and mouse game

**jcrtp** 04:46
I agree

**veekta** 04:46
unless we build in sybil resistance

**veekta** 04:46
which is its own can of worms

**veekta** 04:48
ultimately what rocketpool enables is a tool for solo stakers to try to win back a portion of users who choose to do pool staking and gain back control away from CEX staking

**veekta** 04:49
but it is also at the mercy of becoming a cat and mouse game with CEX where they will continually change their rules in order to be the more attractive option

**greg7mdp** 04:49
But RP is not really a pool, because each node operator is independent and runs his own software locally. Because the RP stack includes the unmodified validators (prysm, lh, ...), RP nodes are equivalent to solo stakers, so conflating RP and centralized operations is not correct imho.

**sky.cactus** 04:51
Keep in mind, I am not an important person so just because I propose a thing doesn't mean Ethereum will do it.  🙂

**veekta** 04:52
but you make good points which are worth exploring

**sky.cactus** 04:53
My first choice of solution would be a scortched earth one where we somehow figure out a way to burn anyone who does pooled staking of any kind.  This is probably not possible.

My second choice of solution would be for RP to launch with no or negative commission and block author gets to keep all block production related rewards and see if that is enough to make RP competitive with centralized systems.

My third choice of solution I'm much less sure of.  It is not obviously clear to me whether 0x02 will be better overall for decentralization or not for the reasons I have outlined previously.

**gator__1** 04:54
I'm confused by this. Let's assume vitalik's recent proposal to make MEV side channel impossible goes through(I think that's what it does) and 0x02 gets passed. How else would CEXs entice anyone with 16 eth+? they could entice people with just lowering fees at <16 eth but RP can go as low as 5% and CEXs still need margin

**veekta** 04:54
what margin do you think they would need?

**sky.cactus** 04:55
Block producers can siphon basically all block production related rewards if they want, even with 0x02.

**veekta** 04:55
id argue due to the scale of their operation they can cut down the margin to razor thin

**veekta** 04:55
and still profit substantially

**veekta** 04:55
at least when it becomes apparent that they are losing market share to decentralized pools

**gator__1** 04:55
but RP could go just as low theoretically. The DAO can lower the floor afaik

**gator__1** 04:56
via side channel? isn't this what vitalik's proposal solves or am I misreading

**veekta** 04:57
yeah ultimately we'll see how much competition will squeeze the margins.

**veekta** 04:58
it would also be really cool if by squeezing the margins it completely disincentivizes CEX from even running their pools (though there are probably other benefits to them for running validators, such as the stakedETH token they can generate more trade volume with)

**jcrtp** 04:59
Thank you for writing this, it does a good job of summarizing things

**sky.cactus** 05:01
Vitalik's recent proposals related to MEV stuff protect searchers from malicious block producers, but they don't stop block producers and searchers from colluding against the protocol's interest.

**jcrtp** 05:02
I will relay your 3 choices to the team when they get back from the weekend, and I'll ask Dave to reach out to you to discuss the commission mechanics

**gator__1** 05:04
"In addition to this problem, MEV also complicates decentralized pooling, as in a decentralized pool there would still need to be one entity packaging and proposing the block, and they can easily secretly extract MEV without sharding that revenue with the pool itself." from recent proposal: https://ethresear.ch/t/proposer-block-builder-separation-friendly-fee-market-designs/9725

**gator__1** 05:04
I think by sharding he meant sharing here lol

**potuz** 05:05
I assume that even with 0x02, a block producer can insert flashbot winning transactions to his own accounts. And socialize only on the tx fees while keeping the principal gain

**gator__1** 05:05
but doesn't "secretly extract" mean they'd be stopped from colluding

**gator__1** 05:05
tbh the technical aspects of this go over my head but I'm going off that paragraph

**sky.cactus** 05:05
No, you can still secretly be a searcher and a block producer.

**sky.cactus** 05:06
The proposals make it so searchers don't have to trust block producers, but it doesn't prevent block producers from competing with searchers from an advantaged position.

**sky.cactus** 05:07
Right now a searcher can send transactions to a block producer and the block producer can just steal them all and pretend it found them itself.

**sky.cactus** 05:07
What is being talked about in that research post is a way to make it so a searcher can send their transactions (in the form of a block) to a block producer without the block producer being able to steal those opportunities.

**sky.cactus** 05:08
The block producer can still find the opportunities on their own though.

**gator__1** 05:09
interesting. thanks for the info

**jasper.the.friendly.ghost** 05:10
I believe the hope was to work with flashbots, given 0x02, such that the default setting (which would theoretically be good enough for many) would allow the rewards to be divided by the protocol. Some people would still steal their funds but it'd take an additional effort to do so.

**potuz** 05:11
First option does seem impossible. The second does not attract any capital less than 16ETH regardless on the commissions. Third I didn't get :)

**potuz** 05:12
The point is that 0x02 only deals with tips, if the RP operator is running the node and inserts it's own transactions there's absolutely nothing you can do to prevent this

**potuz** 05:15
Can anyone tell me how hardware intensive is to run a searcher? Are we talking rpi possible or are rigs with thousands of processors and T1 bandwidth needed?

**sky.cactus** 05:16
Depends on how advanced your searcher is.

**sky.cactus** 05:17
Pathfinding optimization algorithms are notoriously difficult for computers, and when you have 50,000-100,000 token pairs on various exchanges and you want to look for any arbitrage paths it can become prohibitively expensive.  However, a subset of those can be found relatively easily/quickly with minimal computing power.

**sky.cactus** 05:17
That is to say, if you are a block producer, you can definitely make money by running a searcher on modest hardware.

**sky.cactus** 05:18
You won't make quite as much as someone who has invested millions of dollars into research, development, and operations, but you won't do poorly either.

**potuz** 05:19
Thanks but the point is then that for a RP operator, he needs to weigh between tips from a bundle coming from such an advanced searcher vs gains of his own search

**jcrtp** 05:19
I would add that this does add some risk though (see Salmonella)

**sky.cactus** 05:20
Right.  Often in the current system it is more profitable for a mining pool to take a smaller opportunity that they found than to take a larger opportunity found by a searcher because they get 100% of it in the former, and a small percentage in the latter.

**potuz** 05:21
And also, what's the payment model for those advanced searchers cause I would have expected that they'd pay bulk, off chain to CEX, and then send them all their bundles

**sky.cactus** 05:21
This is especially true since the mining pool operator gets to pocket the money when they run the searcher, but they have to share with their constituents when a searcher finds the opportunity.

**sky.cactus** 05:22
Some pools today appear to have their own searchers, but it is possible that they actually have a partner.

**sky.cactus** 05:22
One of the things I dislike about 0x02 is that it gives a false sense of security to stakers which I think is disingenuous.  We see this today with hashing power who *think* they are getting MEV when in reality their pool is robbing from them fairly significantly.

**sky.cactus** 05:23
Without 0x02 and instead just asserting that RP block producers keep block production rewards, it makes it much more clear to end-users the deal they are getting.

**potuz** 05:23
I tend to agree with you. It seems to me that 0x02 only deals with a tiny part of the rewards expected by the block proposer

**syresis** 05:28
Reading through this I believe there has been one overlooked perspective in regards to the concern of overly incentivizing node operators to use decentralized services instead of solo staking:

A potential node operator with 32eth could solo stake and risk losing approximately 16-17eth from slashing before being ejected from the network

Alternatively they could join a decentralized service which in rocketpools case would allow for 2 nodes of 16eth each where they risk losing all 32 of their eth to slashing. They are effectively doubling the risk of slashing which could be due to a client bug, hardware error, etc

Of course that's rocketpools specific implementation and It's important to zoom out beyond rocketpool for the impacts of 0x02-- but I would argue that any decentralized staking service is going to have to put the majority of the burden of slashing risk on the node operators

To me at least, this along with smart contract risk gives solo staking enough compelling benefits over decentralized pools to not lose too many would-be solo stakers

With that in mind having 0x02 would assist decentralized services in disrupting centralized pool dominance (which are currently capturing enough non operator eth to have around 30% of eths validators-- even more if we could track pools using multiple addresses), while not overly incentivizing decentralized pools for users with >= 32eth

Centralized pools are an immediate threat to the integrity of consensus and while decentralized services may multiply a node operator's voting power (by 2 in rocketpools case) a centralized pools voting power is multiplied orders of magnitude higher by their users, with no stake of their own even being required

**jcrtp** 05:42
This brings us back to the original conversation during the PR - we know 0x02 isn't going to solve all of the MEV-related problems like custom searching and side channels, but our stance is that something is better than nothing, and we have no problem making these caveats / drawbacks abundantly clear in our documentation... we're going to have to do that regardless of the solution when it comes to MEV

**jcrtp** 05:43
The argument I understand here is that no, something is *not* better than nothing, which we disagree with

**jcrtp** 05:45
I don't personally know what the ratio of priority fees to MEV-related fees will be, I am not smart enough to grasp that, but we are giving every effort to balance the amount of attractiveness and fairness of the "default" configuration, such that it is "good enough" for most people who simply want a turn-key solution to running a node, which has historically been the bulk of our beta testing audience

**jcrtp** 05:46
The `coinbase` problem was the biggest thorn in our side towards providing that balance

**jcrtp** 05:50
I think <@!144468805697929216>'s argument from yesterday summarizes my stance - I'd like to make in-band dealings as fair as possible, with the understanding that out-of-band dealings exist; the spirit of the PoS system has always been that the validator key is the only one allowed to divert funds, and this paradigm should be respected as much as possible

**jcrtp** 05:51
Even if 0x02 ends up redistributing like, 5% of the total MEV value, those principals are upheld and we can say that we've made the system as fair as we could given the state of MEV

**jcrtp** 05:56
<@!301186049323958275> it may be possible to do your options 2 and 3 together, that answer will have to wait for the rest of the team to go into more detail on the commission mechanics and I have made the proper notes for them to discuss it when the work week resumes... but in the case that option 2 is viable, I will still encourage 0x02 - it has several benefits beyond fair distribution of priority fees

**sky.cactus** 06:10
I *am* interested in 0x02 if it provides *other* benefits.  If you know of some specific ones I would be interested in hearing about them.

**jcrtp** 06:13
I will name a few:

- Removes the execution client as an attack vector (malicious person inserts their own address into `coinbase` unknowingly and steals profits from a legitimate node operator)

- Automates distribution of priority fees to the validator responsible for proposing a block (desired by Blox, perhaps required for an Infura-like service though I can understand if you'd consider this a *downside* since it supports those services, in which case... oops)

**jcrtp** 06:13
The former was proposed by <@!708348711054344334> in the PR I believe

**jcrtp** 06:25
I have to get up in a few hours so it's time for me to head out, but <@!301186049323958275> <@!755590043632140352> once again I want to thank you for the excellent discussion so far (and everyone else participating, I have learned a lot from it today)

**jcrtp** 06:26
I have my actions for the team tomorrow, to be continued

**knoshua** 07:47
Regarding Vitalik's poposal: "Instead of the block proposer trying to produce a revenue-maximizing block by themselves, they rely on a market where outside actors that we call block-builders produce bundles consisting of complete block contents and a fee for the proposer, and the proposer chooses the bundle with the highest fee. The proposer’s choice is reduced to picking the highest-fee bundle, an algorithm so simple that in a decentralized pool it can even be done inside an MPC to prevent cheating."

**knoshua** 07:47
Isn't he suggesting that the RP protocol would operate in a way were a node would automatically pick the bundle with the highest fee from a market without any way of intervention from an individual node operator? I don't understand how that would be implemented, but that would solve the MEV side channel issue, right?

**knoshua** 07:47
https://ethresear.ch/t/proposer-block-builder-separation-friendly-fee-market-designs/9725

**sky.cactus** 07:48
They aren't *forced* to pick a proposer block.  They just cannot *see* a proposer block until after they have committed.

**knoshua** 07:48
I guess the forcing would have to happen on the Rocket Pool protocol level?

**sky.cactus** 07:48
To put it another way, a block proposer can always create their own block.

**sky.cactus** 07:50
I guess I should be more specific.

**sky.cactus** 07:50
In that thread he proposes two solutions.  The second solution is the one I'm arguing doesn't fix these problems.

**sky.cactus** 07:50
The first solution arguably does, but it requires pretty significant consensus changes that seem unlnikeley to land by The Merge.

**sky.cactus** 07:52
I do like the first idea and generally support it (though it needs a bit more work around the edges, I don't see any big problems with it).

**sky.cactus** 07:52
The second idea is one I have been pushing for a while, but it doesn't solve the problem that Rocket Pool is facing.

**knoshua** 07:53
Ok, I think I see what you are saying now.

**knoshua** 07:58
So in a world where the first solution is implemented your concerns about 0x02 go away?

**sky.cactus** 08:00
Not entirely, since the block producer can simply ignore submitted bundles.  It does help things a bit though.

**sky.cactus** 08:00
And I still have concerns over any solution that improves things for non-solo validators.

**knoshua** 08:01
Yes, doesn't change anything as far as the solo vs. pool argument goes.

**sky.cactus** 08:06
Actually, the more I think about it the more I think idea 1 won't help at all.  Block producers can simply lie about the headers they receive and claim to only receive the one they want to include.  I think you would need to go a step further and have some mechanism for forcing block producers to use a header that was agreed on by some other system.

**sky.cactus** 08:06
Might be possible, but hard.

**vgr2774** 08:21
<@301186049323958275> , what are your thoughts about the other benefit that 0x02 could have? (Removing the execution client as an attack vector) This would be of benefit for solo stakers too.

**sky.cactus** 09:12
I am interested in hearing more discussion on this.

**poupash** 10:07
Hi <@!301186049323958275>. I currently run a solo validator, but I would also like to run a rocketpool validator. I would prefer, even as a solo validator, that `coinbase` address could be fixed to a trusted address. This reduces (eliminates?) the economic incentive for an attacker to compromise my host. I'm sure that validators will be compromised. Either through remote code execution bugs in services, weak credentials (either in the servers themselves or in the administration consoles of cloud providers), and more attack vectors. If there are sufficient economic incentives, I can even imagine cross-VM attacks / escapes on cloud providers. It's just a matter of being worth it or not. Solo staker compromise is even more likely if we consider that many solo stakers are not professionals. Having the ability to make the `coinbase` address "static", aligns with the decision to have different keys (validation vs withdrawal) and have clear separation between validation, and reward handling duties. I fear that, by not having the 0x02 proposal accepted, some stakers that were considering going solo may go to centralized services, because it's yet another thing to be worried about. I have been watching the Rocket Pool discord server for a while now, and there's all kinds of operators. Some are tech savvy, others (many) are not. The RP discord members have been great in helping everyone from simple tasks as installing Linux to configuring the beacon client. The less technical groups is usually anxious/nervous that something  bad might happen to their funds/rewards. If I'm not mistaken, one of Ethereum's goals "democratize" staking. E.g.: running a node should not require many resources (cpu, disk, network), and should not require a great deal of technological sophistication. I would argue that, on average, the average devops operator from a CEX / centralized pool is more technological proficient than the average solo staker, by virtue of the former being a paid professional.

**poupash** 10:08
I believe that we should strive to help solo operators run as safely as they can. This is better achieved at the protocol level, and 0x02 achieves this.

**poupash** 10:11
TL;DR: 0x02 improves security for all stakers (including solo). If not approved, CEX's will have an advantage over solo stakers, by virtue of having more experienced security teams. This may scare potential solo stakers away.

**sky.cactus** 10:31
For the same reason that 0x02 doesn't solve the trust problem fully for Rocket Pool, I similarly think it will not solve this problem in a meaningful way.

**sky.cactus** 10:32
If someone gains access to your physical host and is able to propose their own blocks, they can use the block to extract MEV that they direct to themselves.  Such a block may have no miner premiums.

**poupash** 10:32
I considered this point.

**poupash** 10:34
Let's assume that all block do not haver the miner premiums. So there's only MEV left.

**poupash** 10:35
I think it's the difference between a passive vs active attack. Like sniffing vs man-in-the-middle. It's all about cost to the attacker.

**poupash** 10:36
Not having the coinbase fixed, allows for a very stealthy operation mode. It doesn't require communication (side) channels, managing infra-structure, and all that. The attacker could just silently backddor the execution client / validator, and wait.

**poupash** 10:38
It's very asymmetric (in which the attacker has to expend little resources)

**poupash** 10:39
The other question is: is there any advantage for the coinbase to not be fixed?

**poupash** 10:43
At this point I'm only thinking as a solo staker. I feel that I'm unnecessarily exposed for no advantage (to me).

**sky.cactus** 10:48
Cost/effort of change is probably the primary argument.  My understanding is that the 0x02 thing is being pushed for a pre-merge change.

**sky.cactus** 10:48
If this was just an iterative improvement to the protocol to tighten up guarantees a little bit but there was no rush to implement it soon I would be more inclined to just shrug and move on I think.

**sky.cactus** 10:49
We do stuff like that all the time with the execution client for example.

**sky.cactus** 10:49
Things that improve overall quality of life or improve security in marginal ways.

**poupash** 10:50
Hmmm, please correct me If i'm wrong, but I believe the idea was that this could be implemented post-merge. The 0x02 proposal just needs to be in the spec, and implement "sometime" after the merge.

**izz.y** 10:51
Indeed, the desire is ideally for it to be pre-merge but a simple promise/addition to the spec for it to be included sometime in the near future (probably one of the first 2 hardforks post-merge) I think is the realistic expectation

**poupash** 10:52
What the RP is asking is just (and this is my understanding - I can't speak for them): "If the ETH Core devs allow us to use an 0x02 address, we have no rush to see it implemented - we just need a 'promise', so we can launch now and eventually 0x02 is implemented."

**poupash** 10:52
But there's no time pressure for the 0x02 implementation

**izz.y** 10:55
Also honestly the proposed changes (from what I've seen from on the PR) are quite light. Obviously they'd need to be tested well etc, but it's possible we've spent more time collectively discussing this issue than implementing it would take 😄

**izz.y** 10:55
FWIW I agree that solo staking should be incentivized at the protocol level and pooling should be somewhat disincentivized (note that rocketpool somewhat achieves this via the logic explained by <@!240984336713646082> above), but that (the latter) ship has sailed.

**izz.y** 10:56
If you turn around now and try to ban CEX staking and staking pools at the protocol level, setting aside of how technically feasible a robust solution for this would be, it's going to cause a huge ruckus.

**izz.y** 10:56
And to incentivize solo staking in a way that isn't gameable you need some sybil-proof mechanism, which we don't have

**sky.cactus** 11:22
I *doubt* you'll get a promise from the core devs for a future fork, though you probably *can* get something akin to "considered for inclusion", meaning the devs don't have any outright problems with the idea and are open to investigating its inclusion in a future hard fork.

**poupash** 11:30
Thank you for considering it. I truly feel this change result in a net positive for all stakers. Attackers are very creative, and can leverage asymmetry in scary ways, **especially if money is involved**. Consider supply chain attacks: a client, or a library dependency that a client/system component uses gets backdoored to change the coinbase address, only sometimes. This could result in devastating results. And, apart from the initial compromise of a dev/repository, requires very little resources on the attacker's part. And you know this has happened more times than we're comfortable with, lately 😦 I'm sure you can think or even more scenarios...

**sky.cactus** 11:56
The piece of the argument I'm not fully convinced of is that these attackers are sophisticated enough to takeover staking hardware, but not sophisticated enough to leverage it to extract MEV.

**sky.cactus** 11:56
It *does* increase the barrier to leveraging this attack vector, but I'm not convinced it is by a significant amount.

**poupash** 12:17
In my view, the attackers do not have to be very sophisticated, unfortunately. Think about SSH botnets exploiting common credentials. Not a sophisticated attack. Think news of an exploit being published, and looking into shodan to find vulnerable hosts, using a public exploit. Not sophisticated. And the tragedy is that solo stakers are likely the ones more affected by this. They're the ones who will more likely use default/bad credentials, they're the ones who will forget to update software components.

**poupash** 12:21
And there is also a difference between someone who exploits MEV, and is operating in a gray area (like selfish Rocketpool node operators exploiting full MEV for themselves). The actions of such actors are dishonest, but they're not criminal. Then there are criminals, that can also extract MEV. But it's a different group, and they will have very different risk profiles. The criminals will want to expose themselves as little as possible, and will prefer stealthy/smaller operations.

**poupash** 12:29
I'm sure that it's not news to anyone that servers are being exploited, and being used to mine cryptocurrency. Attackers will go for easy targets.

**poupash** 12:33
The vast majority of compromises are not really that sophisticated.

**sky.cactus** 12:33
I find this to be a fairly compelling argument.


### 2021-06-08

**lsankar** 00:49
late to discussion around the 0x02 proposal, had a couple minor questions <@!784446040073175040> :
- this is only different from the 0x01 commitment w.r.t. priority fees right? not block/attestation/other consensus committee rewards
- for priority fees, this would obviate the need for a 'withdrawal' process to translate from beacon chain -> eth1, right?

**jcrtp** 00:49
Hello Lakshman!

**lsankar** 00:49
(also fwiw think that the decreased surface area for attacks on validators argument is really compelling)

**jcrtp** 00:50
Yes, this is only different to 0x01 with respect to priority fees

**jcrtp** 00:50
Those priority fees would stay on eth1 the whole time, no need to send them to eth2 - we originally thought this was the best idea but Mikhail said it would be very hard to do technically because it would add a synchronization constraint between the execution and consensus layers

**lsankar** 00:51
hmm ya, that's a good point

**lsankar** 00:52
i think generally effort has been made to reduce assumptions around sequentiality/linearity of the two systems

**jcrtp** 00:52
Yeah that's my understanding as well

**jcrtp** 00:54
Perhaps the security aspect makes it worth revisiting the idea for 0x01 instead of having separate credentials, though I am still hesitant because people are using 0x01 on mainnet today and we don't want to cause problems for them

**lsankar** 00:56
did past discussion about synchronization happen in a public channel somewhere? have been off for a week or so so playing catchup 🙂

**jcrtp** 00:57
Yeah it was in <#692062809701482577> before we made 0x02 a thing, I'll find it

**jcrtp** 00:58
https://discordapp.com/channels/595666850260713488/692062809701482577/847503652653498368

**jcrtp** 00:58
Here it is

**pospam** 18:16
Leaving decentralized staking injured at the feet of centralized staking is sure to result in centralized staking killing decentralized staking. The point of staking is to secure the network, but the result of rewarding something as easy as staking is that more than necessary will be staked. If decentralized staking is reserved for individuals with 6 figure USD, the masses will pool their money and animate a demagogue. Ethereum consensus can EASILY become centralized because the VAST MAJORITY of eth is held in small chunks. If the best option for this majority is to stake with centralized entities, the masses WILL unfortunately animate a demagogue. Decentralized pooling is injured at the feet of a looming and materializing phantom.

**pospam** 18:16
0x02 is important

**pospam** 18:17
Case in point☝️

**pospam** 18:18
<@301186049323958275>

**djrtwo** 19:52
I think that the counter arguments on the last eth2 call are valid — (1) this only targets coinbase fees on top of the 1559 burn (other MEV has no restriction to go to coinbase) and (2) it just encourages side channels for tx fees and non-coinbase use of mev

In the honest case, it looks like a benefit, but in the honest case, you don’t need enforcement anyway. In the dishonest case, it encourages side-channel payments/markets and further obfuscates what’s going on

I’m not saying there isn’t a problem for certain validator setups, but I’m not convinced that 0x02 is a solution

Pretty much any TX and MEV value on top of the 1559 burn is subject to side-channel / non-coinbase payments *no matter what* you put into the base protocol

**djrtwo** 19:54
even if fees were paid to the validator account itself, you still have this issue. All extractable value from the block can go to the producer of the block through any myriad of channels

**drdoofus0000** 20:13
Another way to look at this is via the eth2.0 design goals:

1. Simplicity: minimize complexity, even at the cost of some losses in efficiency

    0x02 proposal removes a hidden/underivable feature (that the “withdrawal” address isn’t always *the* withdrawal address). Sure, side-channels will still exist, but a complexity is still reduced.

2. Resilience: remain live through major network partitions and when very large portions of nodes go offline

    0x02 or adding the functionality to 0x01 doesn’t violate this

3. Longevity: select all components such that they are either quantum secure or can be easily swapped out for quantum secure counterparts when available

    0x02 or adding the functionality to 0x01 doesn’t violate this

4. Security: utilize crypto and design techniques that allow for a large participation of validators in total and per unit time

    This type of security might be provided by the security one gets with less avenues to hijack their coinbase payments without them knowing

5. Decentralization: allow for a typical consumer laptop with O(C) resources to process/validate O(1) shards (including any system level validation such as the beacon chain)

    0x02 promotes more decentralized validators (maybe this is opinion) or at least discourages low eth stakers from going for the easy centralized route that also offers higher returns

**djrtwo** 20:18
As for (1), this introduces consensus complexity whereas it is unclear if it solves the problem

**djrtwo** 20:19
I'm worried it creates a *false* sense of security

**izz.y** 20:19
People who are going to hog all MEV/priority fees possible would do it regardless of 0x02 or not. This doesn't create an "extra" incentive. All it does is create additional work required for them to do it (and benefit from other peoples' staked eth) in order to do so. If in the dishonest case it prevents >0% of the dishonest actors from acting due to the increased complexity of setting up a side-channel vs a simple coinbase address change then I think it's worth it.

**djrtwo** 20:19
especially for the MEV component of fees which has *zero* requirement to go to COINBASE

**izz.y** 20:22
It has zero requirement but the general (commonplace) mechanism that most node operators will use will depend on the "preconfigured"/default configurations provided. The question then becomes how easy <-> complex is it to deviate from this default mechanism

**ghosts_in_the_code** 20:26
main argument that made sense to me is that if a honest validator gets hacked, the hacker often wont bother to (or even know how to) modify it and establish a sidechannel for MEV

**ghosts_in_the_code** 20:27
esp if hacker is not crypto-targeted

**izz.y** 20:35
I think this is a valid concern but isn't really a reason to *not* do it. Does it add security vs not having it (especially w.r.t. the general security risk of a hacker surreptitiously changing a coinbase address)? Yes. Can it create a false sense of security? Potentially, which is why this (what 0x02 does and how it works, and what it doesn't do) should be clearly documented and explained.


### 2021-06-09

**trztn** 04:04
I wonder if there's not a world where the application layer is encouraged to design keeper incentives to only be sent into the coinbase? And design optimized methods for value extraction that only go into the coinbase? I realize this is outside the scope of the protocol... but if there were hypothetical "best practices" for applications to participate in network decentralization, it seems to me like developers would be willing to do their part and 0x02 opens that door.

**m.kalinin** 09:14
On the security side of 0x02. Please, correct me if I am wrong:

Hacker gets access to the machine that runs the execution client and it changes the coinbase to its address.
In this case we get either block rewards go to hacker's address in case of 0x01 or failed block proposal in case of 0x02.
In both cases staker loses its potential block rewards.

Hacker may also change clients code to the one that allows for randomly picking malicious coinbase from time to time.
Taking in account frequency of block proposals made by solo stakers it doesn't leave any incentives for hacker to do it this way.

Also, we assume that this machine does not run consensus client and hacker is not able to send `SetWithdrawalCredentials` to change BLS creds to its own 0x01 address. And then initiate exit.

Taking in account the above I don't see a big value of 0x02 in terms of protecting inexperienced solo stakers from hackers with any level of experience.
It would only work if following assumptions are held:
- Only the machine with execution client is hacked
- Hacker is looking at validator withdrawal credentials and leaving execution client alone if sees 0x02 kind of creds

Otherwise, we could get even worse result of attack or loss of block proposal rewards (including transaction tips).

**ghosts_in_the_code** 09:26
"leaving execution client alone if sees 0x02 kind of creds"

assumption is slightly weaker. Even if they wish to tamper, they need to establish a sidechannel for MEV. Can't use flashbots as long as flashbots relies on coinbase address

**izz.y** 09:38
> Hacker gets access to the machine that runs the execution client and it changes the coinbase to its address.
> In this case we get either block rewards go to hacker's address in case of 0x01 or failed block proposal in case of 0x02.
> In both cases staker loses its potential block rewards.
Yes but in case 1 the hacker gets something and with 0x02 the hacker gets nothing, therefore the hacker has less incentive to do this under 0x02 (the only incentive here is to create pain for the node operator).
> Also, we assume that this machine does not run consensus client and hacker is not able to send SetWithdrawalCredentials to change BLS creds to its own 0x01 address. And then initiate exit.
Fair but in rocketpool this will be addressed (withdrawal address changes must be signed by the current withdrawal address to take effect). Does not apply to solo stakers though

**m.kalinin** 10:01
> Yes but in case 1 the hacker gets something and with 0x02 the hacker gets nothing, therefore the hacker has less incentive to do this under 0x02 (the only incentive here is to create pain for the node operator).
Right, but before getting access to the machine the type of creds used by execution client on it won't be known. And fair argument would be that in case of 0x02 hacker will have to use execution client that uses externally set coinbase address over the one that is sent from consensus client. Modifying execution client this way is worthless because it doesn't bring any positive outcome to hackers (block proposals will be invalidated). So, all that hackers could do with this kind of setup is to break execution client with no profit.

**izz.y** 10:09
yes agreed (this is what i meant by the "create pain for the node operator" sentence but you explained it much more clearly).

**vgr2774** 10:10
From a solo staker perspective, if he gets hacked:

- If he used 0x01, he'll have lost his rewards to the hacker, but there's a bigger chance of him not knowing about this potential loss of 
revenue since nothing actually went wrong. (at least not on the surface) The block was successfully proposed and 
the chances of the solo staker finding out at a later time are increased which could lead to more loss of revenue.

- If he used 0x02, neither the hacker or the solo staker will have gotten any rewards, but since he had a failed block proposal,
there's a bigger chance of the solo staker taking notice and fixing any potential security risks in his setup. Personally,
I'd be salty if this occured, but at least the hacker didn't get any reward & on the bright side I can do something about it sooner so that
I don't miss out on future revenue.

If enough stakers follow this reasoning, hackers will have less incentive to perform these kinds of attack because:

- Their target audience becomes smaller due to stakers increasingly fixing their security leaks, denying hackers access.
- Their target audience becomes smaller because they'll be less interested in stakers that have 0x02 set because it's a waste of time for them.

**m.kalinin** 10:20
Solo stakers' block proposals are gonna be rare, thus, easy to monitor malicious coinbase address in the recent proposal and fix it long before the turn of the next proposal.

**vgr2774** 10:29
I agree that the chances of a solo staker finding out are increased due to rarity of a proposal. But doesnt the argument still stand? Having a failed block proposal would imo increase the chances of a solo staker finding out and taking action even more, all while denying a malicious party any revenue.

**m.kalinin** 10:30
Right, they won't be able to extract MEV if MEV extraction is coinbase-based. There are arguments that 0x02 incentivizes side-channel MEV extraction schemes to appear. If hacker will be able to replace the address in this side channel scheme with its own then the node operator will be damaged, stakers has already been cheated by the operator.

**m.kalinin** 10:31
I am not arguing against 0x02 has *some* security benefits. I am trying to make a point that they are not that big as it could seem at the first glance.

**m.kalinin** 10:32
I am curious how decentralized pools will establish relationships between searchers and node operators to allow for convenient communication for both parties?

**izz.y** 10:33
<@!425572898787426305> how big is the problem of possible attacks where hackers somehow arrange multiple rejected blocks in a row by using this 0x02 mechanism?

**izz.y** 10:33
it depends on the pool but rocketpool probably just intends to work with flashbots and offer preconfigured clients as options in the docker package

**m.kalinin** 10:35
Under convenient way I meant the following scheme: searcher sends its bundles to a pool once instead of sending it multiple times to each operator separately. So, there is a kind of aggregator, right?

**izz.y** 10:35
As it is currently I think a pool-specific centralized and permissioned aggregator/relayer was excluded from the possible design (I can't speak to future plans of the RPL team but in general personally I'm not a fan of permissioned relayers)

**izz.y** 10:36
ing eneral the way that it works currently via flashbots is that everything goes to the flashbots relayer

**izz.y** 10:37
if node operators wanted to use another relayer (or do their own MEV crunching), they would be allwoed to do so, provided that they shared the rewards

**m.kalinin** 10:38
I thought searchers and miners have direct communication channels as it was outline in the flashbots scheme 🤔

**izz.y** 10:39
they "can" but AFAIk the normal process  is that it goes via MEV-relay

**izz.y** 10:39
<@!301186049323958275> can speak to this as he's in the weeds on all the flashbot stuff

**m.kalinin** 10:39
By hacking only one instance? Or by hacking multiple execution clients with 0x02 and forcing them to produce invalid blocks?

**izz.y** 10:39
multiple, one instance i would assume is quite low impact

**m.kalinin** 10:40
Then it is similar to shutting down those execution clients. 0x02 doesn't increase an attacking surface in that regard

**sky.cactus** 10:46
There are a number of intermediary providers, and it does appear that some searchers have formed direct relationships with block producers, or perhaps they are the same person (there appears to be collusion).

**izz.y** 10:50
but basically if you form direct relationships you don't "need" the flashbots infra right?

**sky.cactus** 10:52
Correct.

**m.kalinin** 10:53
One argument against appearing side-channel extraction schemes is that not using the coinbase requires direct communication between searchers and proposers which is more complicated. But it is doable in case of large centralized pools. Moreover, large pools are incentivezed to avoid coinbase schemes to extract more value for themselves and not share it with its stakers.

**m.kalinin** 10:57
Though, we can imagine an MEV scheme where node operators of decentralized pool are connected to a "dark" relayer and keep extracting MEV this way while being enforced to pay transaction tips to the proposers' withdrawal address.

In this world 0x02 guarantees only tips being paid to proposer but not the extracted value.

**poupash** 11:09
Hi, I’m only mobile so it’s a bit hard to get my point across. I believe hackers (criminals) would not want to establish side channels for MEV. Because: 1. it would be noisy, and increasing chances of shutting down operations. 2. We can leverage this to inflict pain (monetary loss) to the attacker: the attacker has to trust the validator. I can register validators to the attackers botnet, and receive its bundles. Let’s assume those bundles are sandwich attacks. Now I can do the following: Create a buy transaction in front of the original transaction (that the attacker was frontrunning), put the original buy transaction, put the attackers buy transaction, DROP the attackers sell transaction

**poupash** 11:09
Attacker has lost money

**poupash** 11:10
It’s also much more difficult to maintain persistence on the network. The attackers backdoored clients have to survive software upgrades, breakage etc.

**poupash** 11:11
Ir can expand on this later if you wish so

**poupash** 11:13
Regarding “only compromising only the execution client machine”. I believe that, for solo stakers, it’s more likely there’s only machine. You compromise one machine, you comprise them all

**ghosts_in_the_code** 11:16
not sure i agree with this :p withdrawal should be cold wallet (maybe a hardware wallet), signing is hot. or maybe i didnt get you

**m.kalinin** 11:16
I agree. For those who use 0x02 type of creds the worst hackers can do is to enforce this stakers to produce bad block or initiate exit; with no profits to hackers.

**poupash** 11:17
Sorry I don’t follow.

**m.kalinin** 11:26
Won't they be able to upgrade execution client to a version that connects to some dark MEV pool?

**potuz** 11:27
not entirely like this. While true that it's a bigger barrier, for a hacker to be able to modify coinbase (or try in the case of `0x02`) he needs to have access to the way the execution engine is being run. If that's the case he could simply run geth-mev instead configured to send profits to his own addresses. This way the user doesn't see any change in his coinbase earnings (in case 0x01) or doesn't get invalid proposals (in the case of 0x02). I'd expect 0x02 to not stop hackers from trying to enter as it's being sold, since most attacks (if not all) will come from crawlers looking for eth stakers signatures on the common ports and then automatically trying to bruteforce those boxes regardless of what kind of credentials they have. I doubt they will automate the switch of coinbase since that's box-dependent. And anything that requires manual shell interaction is just as bad for them, so if they took the time to see what the credentials are, chances are that they will go for the higher rewards that are involved in running a flashbot rather than just the tips

**izz.y** 11:28
Correct. The question is kind of an argument of complexity/convenience. Like <@!221806905243205633> mentioned above, if we make it as easy as possible for NOs to get MEV rewards and fairly distribute, and make it somewhat harder to defect by adding 0x02 (because of the increase in complexity in creating the dark relay and sidechannel payment), is the "somewhat harder" an appreciable difference vs making it "not hard at all" to do so? I would argue in general yes

**m.kalinin** 11:31
AFAIK, Flashbots' scheme uses `COINBASE` opcode which enforces extracted value to be charged to the coinbase. So, there need to be another MEV scheme that allows to set an arbitrary address not equal to the coinbase

**poupash** 11:31
I don’t agree with this. Coinbase address change can be easily automated. Either through: 1. listing processes, find names of relevant ones, check open files, determine which js configuration file, change it. 2. Find list of processes, ptrace them, change coinbase in memory. Coin base is a value with high entropy and easily findable in memory

**poupash** 11:32
There’s just a number of limited clients. Attackers do this all the time.

**poupash** 11:32
<@755590043632140352> I’m sure you can script this easily

**poupash** 11:33
Sure, but it’s much more fragile, and those channels may get detected

**poupash** 11:34
Regarding MEV: MEV can be used to harm the attacker

**poupash** 11:35
It’s risky, for many reasons: fragility, chances of detection, upfront costs, risk of validator double cross (it’s interesting that Vitaliks proposal for MEV would help attackers)

**potuz** 11:37
You can cook a block to send arbitrage earnings to any address. Coinbase will still be getting the transaction fees, but those are minimal in turbulent market times

**m.kalinin** 11:39
This MEV pool could be owned by anybody other than attacker. And what would be detected is the address attacker uses to collect value

**m.kalinin** 11:41
Right, this is what is meant under MEV scheme that doesn't involve coinbase

**poupash** 11:42
Could you expand on this? How would it work? What happens after the validator frontruns the MEV bundles?

**potuz** 11:42
yeah, so my reply to you was that 0x02 will not really be stopping any attacks as most are automated and it's more profitable for the hacker to not even change the coinbase and go for the bigger rewards

**m.kalinin** 11:47
If there is an incentive (and we assume it is) to create MEV scheme that doesn't use coinbase then this scheme will appear at some point in time. I was thinking about a scheme with a "dark" MEV pool that relays bundles and share fees between its participants anyhow as *one* of potential ways of getting rid of coinbase. 

With any such scheme value extractor provides its address to either searchers or relayers to get the value. This is what hacker will do. And this is what <@!755590043632140352> is also pointing at.

Do you suggest that we can leverage from this situation by attacking this dark relayer even though it belongs to attacker? What about value already extracted by attacker by the time we discover this relayer and striking back?

**poupash** 11:47
Sorry to ask again, are you asserting that changing coinbase cannot be automated?

**poupash** 11:54
I’m suggesting that that a MEV value chain is built on trust. Ultimately you have to trust the proposer. As the proposer can reorder/add/drop transactions. And ultimately you cannot trust the validator. In order for any of this to scale, you have to automate it. The attacker hand configuring compromised machines, upgrading software after a legitimate software upgrades breaks their own software, etc. In order to trust a validator you have to ensure that it was not comprised by another actor, or that someone did not register itself to an attackers C&C server in order to get bundles

**potuz** 11:54
No, I agree with you that it may be, but then installing a flashbot can be as well

**potuz** 11:55
And not changing coinbase is better in that case

**poupash** 11:56
Are we sure it is?

**poupash** 11:56
And again, are attackers willing to risk detection?

**poupash** 11:57
I’m assuming that these side channels are chatty / latency sensitive and will show on the radar

**poupash** 11:57
And upgrade them

**poupash** 11:59
Só upgrades imply more noise. More downloads

**poupash** 11:59
I’m not saying that attackers won’t try. But it doesn’t seem to align with how typical botnets work

**potuz** 12:01
Botnets are downloading BTC miners and running them on the background, I'd say they will go for the bigger easy profit instead of calling attention generating bad blocks or stealing the proposers rewards

**poupash** 12:03
So you’re saying that they would just install geth-MEV and be done with it? Or use this dark MEV network?

**m.kalinin** 12:04
Could it be the case where there is an appealing MEV relayer that appears to be an attackers' relayer afterwards? Would it matter that much if it would be discovered after some value had been extracted already?

**poupash** 12:08
We don’t know. That are a few unknowns (and costs) in the proposed MEV operation that I’m not sure if attackers would risk it. Maybe they will. But not having a dynamic coinbase seems like a big deterrent to scale this “criminal enterprise”

**poupash** 12:09
Just the fact that we are discussing all of this (which I love btw) indicates that things will not be just copy/paste and without  risks for the attacker. Or for an attackers partner

**poupash** 12:11
All the while, these side channels will give blue teams a fighting chance. MEV will force the attacker to expose itself

**poupash** 12:12
The status quo has two benefits for the attacker: 1. easy to scale 2. Almost silent operation

**poupash** 12:14
And the dynamic coinbase doesn’t even seem to have benefits for stakers. All we can find are negatives

**potuz** 12:21
Are you implying that it's noticeable easier to change coinbase than to run a searcher? Is there a benefit for an attacker that has taken a host to change coinbase over running a searcher?

**izz.y** 12:22
How come you're comparing complexity of changing coinbase to running a searcher?

**izz.y** 12:23
IIRC these are activities on different ends of the whole MEV process (searchers propose bundles, coinbases are set by the bundle executors i.e. block proposers)

**izz.y** 12:23
or by searcher do you just mean "DIY MEV" basically?

**poupash** 12:24
Regarding 1. Can you please detail a bit how would the MEV support network work? What’s its architecture? Regarding 2., Yes. Less resource usage (no additional processes running all the time), no network activity (I.e. side channels)

**izz.y** 12:25
the general benefit of just changing a coinbase is that it's very un-invasive as a procedure and it requires none of the extra rigamarole of becoming a trusted bundle executor

**izz.y** 12:25
i.e. you take advantage of the fact that the block proposer is already proposed blocks as a part of a trusted group and all you're doing is redirecting the rewards

**poupash** 12:28
I’m asking about the architecture because I have the feeling we are talking about different kinds of attackers, with different sophistication levels, funding, etc

**izz.y** 12:29
this is a good point. Perhaps we need to lay all of these out in a document somewhere clearly

**potuz** 12:29
You do not need side channels nor bundle providers nor any dark network to search for arbitrage and you use the fact that the proposer will be proposing a block anyway. I am assuming that running a simple searcher is comparable to running a BTC miner that have gone undetected forever. This is less detectable than changing coinbase since the proposer does not lose anything. You can get more involved setups where the attacker runs the searcher himself and the modified geth contacts him only when `AssembleBlock` is requested. Which would be essentially undetected

**izz.y** 12:29
Context /requirements -> attack vector -> possible rewards -> pros/cons

**izz.y** 12:31
how would that be undedected?

**izz.y** 12:31
we're in a scenario where a nod eoperator is already running something like mev-geth because they're executing MEV-bearing blocks and sharing with the rest of the pool

**potuz** 12:31
From the proposer side there's no change

**potuz** 12:32
I'm talking about the solo staker that you guys have been claiming that he gets a benefit of security from 0x02

**izz.y** 12:32
ok same can apply

**m.kalinin** 12:32
We have started to talk about security implications for solo stakers, not only node operators

**poupash** 12:33
I can’t answer on the resource usage (or effectiveness) of a local searcher. I was under the impression that it’s not super effective. Regarding the modified geth: this is not necessarily true. The validator may be behind a firewall that whitelists access to a specific beacon client and execution client. This can raise alarms on the network. Again, this gives defenders a chance to detect anomalies. And again: more complexity, more fragility

**izz.y** 12:34
ok so in this scenario there's 2 cases right: either the solo staker is already running mev-geth for the chance to produce an MEV-bearing block or they're running plain ol' geth let's say

**izz.y** 12:34
in case 1 the attacker would have to replace/overwrite their existing setup, in case two they would have to replace geth with mev-geth

**izz.y** 12:35
now the question becomes which bundles the attacker will execute and how

**izz.y** 12:35
is the attacker goign to use the local machine to find MEV and execute it or are they going to search for bundles on their own machines (or using pwnd net) and then send them to the targeted machine for execution (in this case it pretty much only makes sense to use a side-channel for pmt), or the "least evident" option which would be to run like mev-geth with the payout going to the coinbase and just modifying the coinbase

**m.kalinin** 12:36
The original argument was to protect inexperienced solo stakers. If we're starting to talk about users that can make sophisticated setup with firewall and monitor traffic then hacking this kind of users might be infeasible

**poupash** 12:39
I agree. What I’m saying is that this increases chances of detection overall. A more experienced company (or solo staker) might detect the attackers operation. This could result in a takedown, and this would benefit everyone

**poupash** 12:40
It’s basically about having a chance of detection or not

**poupash** 12:40
I can only see the current protocol helping attackers

**potuz** 12:40
In my experience on Discord, missing a block proposal raises an alarm on users. Firewall logs doesn't

**potuz** 12:41
And also will be the case of proposing a block and not seeing rewards

**poupash** 12:44
We are talking about maybes. Maybe the user will detect missing block rewards, maybe it won’t detect suspicious network activity. Not everyone will be looking at network activity. I’m sure it will be a minority. But If a single entity detects this operation, this will help everyone.

**poupash** 12:44
Maybe the user won’t detect a searcher using CPU

**poupash** 12:45
Maybe it will

**poupash** 12:45
Forcing attackers to go to more complex setups is a win.

**poupash** 12:49
Another good thing about the coinbase address being dynamic is that is will also work even the attacker network has been takedown. It will work offline, forever. If the attacker relies on MEV, taking down that part of the network, stops attackers profits

**poupash** 12:49
Without 0x02, they can be in jail, and making profits

**m.kalinin** 12:50
I see how 0x02 can protect transaction tips earned by staker. I don't see how it can protect extracted MEV that could potentially be earned by staker, neither in the case of break-in nor in the case of node operators misbehaviour. I do agree that it might be more difficult to seize extracted value in case of 0x02 but not impossible. Especially, the possibility is higher if there is non-coinbase MEV scheme in game.

**poupash** 12:56
At the risk of repeating myself, I will say that 0x02  not only helps exposing attackers and making their operations more brittle, but it also protects stakers in case of the MEV network being taken down. This would stop all compromised stakers.

**poupash** 12:56
And more, imagine this:

**poupash** 12:57
Attacker network is taken down. Attacker bot detects that MEV relayer is gone. What can it do? It can fallback to changing coinbase and steal tips. No chance of stopping this. Running a local searcher might not be desirable if the CPU load / RAM usage results in missed proposals and/missed attestations/OOM errors if running all the time. Moreover, even if running a searcher was viable, wouldn’t this require the attacker to keep an hot wallet locally to create transactions? E.g. for sandwich attacks

**lame.eth** 12:57
What im struggling with to understand is, does 0x02 even have to be a huge security upgrade in every aspect? To me the discussion so far seemed pretty fruitful and while i understand 0x02 would not be a heavy weight update it would provide some security benefits that makes it less attractive and more tedious for hackers, while the extend surely is up for debate. The main point was that this small update, as it stands will likely make or break the competitiveness of decentralized pools vs centralized hosting services. I feel like it is currently just accepted that solo operators will be sufficient to outweigh centralized staking services but watching the massive draw of the latter over the last months i have a hard time believing it.

**pospam** 15:26
Centralized staking has the potential to far outweigh solo staking, decentralized staking can outweigh both


### 2021-06-10

**m.kalinin** 05:18
We will have to support `--coinbase` flag for those validators that are still use BLS creds as there is no other way for them. And there are potential solutions that could be built around this option, like staking pool providing execution layer service or an external execution layer services that uses coinbase to grab transaction tips and MEV and send comission via regular transfer to validator's address. There are many cases where ability to set arbitrary coinbase may be convenient. And this is the only option for validators that are using BLS creds, so, it will have to be in protocol anyway. This is my reasoning behind 0x01 allowing for arbitrary coinbase.

**jcrtp** 05:20
I've seen a lot of back and forth on the security angle, and again - one of our main criteria for 0x02 when we proposed it is that we don't break existing validators, so if putting the condition into 0x01 is a non-starter then I have no problem with that

**jcrtp** 05:20
Just a thought

**m.kalinin** 05:25
I've been thinking about 0x01 instead of 0x02. And, actually, behaviour after the Merge is not yet set in stone and we could introduce the same with 0x01. OTOH, if solo stakers choose 0x02 for security reasons and want to use external execution service then this service will have to deal with it somehow to avoid loosing potential clients.

**jcrtp** 05:25
Yes

**jcrtp** 05:27
Though presumably, the sample code you provided in the PR would be enough to do this, and if the execution client team added it, the external execution service could just upgrade to that version of the client

**m.kalinin** 05:29
Right, but they will have to keep in mind this coinbase specificity with 0x02 when building an economics part of a service

**jcrtp** 05:30
Why's that, because they don't get to capture it anymore and it could hurt their bottom line?

**m.kalinin** 05:31
There is a way they can do this that requires coinbase of a block set to address owned by a service

**m.kalinin** 05:33
Like, I am a service. I set coinbase to my address and append a transaction to a block that sends a half of extracted value to validator's address. This is one of the ways to do this. And it's pretty straightforward to implement it this way because service always know how much of value is extracted

**jcrtp** 05:35
I see, and 0x02 breaks this because now they can't set the coinbase to their address on blocks proposed by those validators

**poupash** 07:31
Could something in reverse also work? Send half of MEV to coinbase (validator) and the other half in a transaction to itself (the service). Or forgo coinbase altogether. Just use 2 transactions without the coinbase address. Assuming that the service will have to have the “transfer commission value to address” logic in place already.

**poupash** 07:34
This also has some interesting security implications right? There’s no guarantee that the validator may not tamper with the contents of the block, and steal commissions

**poupash** 07:36
I guess this is one scenario where Vitalik’s proposal about splitting block building from proposal makes sense

**izz.y** 08:56
have you seen the lido/flashbots draft on this? https://github.com/flashbots/raytracing

**m.kalinin** 09:43
Validator will have to sign and send transaction that transfers a half of coinbase delta in advance to the service. And sign this transaction with the coinbase address it owns.

**poupash** 09:51
I have not. Thank you

**poupash** 09:53
Oh, right. We’re talking about priority fees correct?

**m.kalinin** 09:54
About priority fees and MEV extracted to coinbase

**poupash** 09:54
Got it. Makes sense. Your proposed scheme requires no round trips and no hot coinbase  address wallet on the validator 🙂

**m.kalinin** 09:55
And I think there is a solution for external execution services with 0x02. It might be more sophisticated, might be not

**m.kalinin** 09:55
But there are still BLS credentials in place. And we can't avoid arbitrarily set coinbase in the system because of that

**poupash** 09:56
I understand.

**poupash** 09:58
This is interesting. Would love to hear your thoughts on this

**poupash** 10:03
Is there any concern that validators with BLS keys might be losing on rewards, due to “opportunistic” external execution clients or because the validator operators forgot to properly configure their execution client?

**poupash** 10:04
On one hand, it’s their fault.

**m.kalinin** 10:11
Yes, configuration is completely up to those validators. And they will be able to use services that require arbitrary coinbase while validators with regular address wouldn't if we would apply coinbase restriction to 0x01. This is why I think we should have 0x02 separately as it is currently proposed and do not apply this restriction to validators with 0x01 creds.

**poupash** 10:17
Off topic: This (sharing MEV rewards between validators and execution clients) is a great business opportunity to providers like Infura 🙂

**poupash** 10:17
And, at the same time, it also make them a very appealing target

**brockzillla5849** 21:12
hacking a server client with your validator running behind a custom OS doesnt even show up hack through a OS overlay good luck u only gonna see  the OS....has anyone given IPFS or is this the wrong board


### 2021-06-11

**m.kalinin** 06:19
Sorry, I don't follow


### 2021-06-15

**hanniabu** 19:40
Catching up on conversations here and this comment stood out to me. <@!301186049323958275>  stated he's worried about giving leveraged power to pool node operators and would like to incentivize solo stakers, but is also suggesting to give all MEV rewards to the pool node operator. This is a bit contradictory because it allows pool nodes operators to have full rewards which will help concentrate their power with leveraged stake. 

If you share the MEV rewards then you give the node operator only their share of rewards while also providing additional rewards to pool participants which helps them increase their ETH to have the option of becoming a solo staker.


### 2021-06-19

**ghosts_in_the_code** 08:53
consensus is that MEV is unsolveable .. so you need to either challenge that assumption or work with it :p

**ghosts_in_the_code** 09:01
Strongly not in favour of using messy human decisions to go *against* the tide of economic rationality. Hard forks are not something you can do on a day-to-day or even month-to-month basis.

**sky.cactus** 09:03
I think most (including me) are in the same boat.  That was just a proposal to try to start thinking of novel solutions.

**ghosts_in_the_code** 09:03
cool 🙂

**ghosts_in_the_code** 09:08
regarding MEV .. can we have a model where rocketpool node operators have the option to pay back any amount of MEV they choose .. and you take an average of what everyone pays ... and if some people are paying significantly lower than average then theyre kicked out / slashed for equivalent amount?
So there's no central oracle dictating how much MEV should be paid back ... but loose competition among the NOs themselves
and with other centralised pools ofc

**ghosts_in_the_code** 09:08
<@!784446040073175040>

**potuz** 10:50
That's impossible to measure in less than several years. With 4-5 proposals expected per year, it will be natural to see some validators with 10 and many with 1. In addition some will be in quiet periods and others in turbulent markets. Variation of earnings from proposals will be huge so you can't rely on any averaging mechanism to charge operators

**ghosts_in_the_code** 11:46
You can still enforce averages with smaller periods, right?

**ghosts_in_the_code** 11:47
Like use average of all block producers in the last month to enforce on the next block producer

**ghosts_in_the_code** 11:47
dont need to average across entire rocketpool if that cant be done

**potuz** 11:48
The point is that standard deviation is so high that this is impracticable

**ghosts_in_the_code** 11:48
okay


### 2021-06-23

**langers** 05:00
Hey! Thank you for the reply Danny. We have spent a considerable amount of time analysing the options and we concur with your concerns.

We still feel that the 0x02 credential would be beneficial and we would use it, if implemented, but we understand that it would add complexity to consensus without fully solving the problem. We have explored our options and we believe we have a crypto-economic mechanism that gives us the same protection as 0x02 and we are in collaboration with Flashbots to be part of the MEV solution. Many thanks, all the best, and hope to catch up soon.

**jcrtp** 05:01
We have created a research repository here to capture the problem and our ideas on how to mitigate it: <https://github.com/rocket-pool/rocketpool-research>

**jcrtp** 05:02
Hopefully it can act as a catalyst to further the conversation, which has been enormously beneficial so far


### 2021-06-25

**lsankar** 17:43
the recent sharedstake rug (https://cryptobriefing.com/sharedstake-developer-goes-rogue-sgt-price-plummets-95/) might be a reason to re-consider key rotation mechanisms sooner


### 2021-06-27

**bluepineapple888** 15:09
Also just asked the same question in the prysm discord. Would indeed be a great solution if this option could be implemented sooner. https://github.com/ethereum/eth2.0-specs/issues/2213


### 2021-07-07

**out.eth** 10:09
Does anyone know what SystemContract.sol is based on? https://github.com/zilm13/SerenityPool/blob/main/contracts/SystemContract.sol


### 2021-07-09

**dmitriishmatko** 09:30
I'm not sure, maybe I used some pseudocode from <@!291925846556540928>

**dmitriishmatko** 09:31
but anyway it's made from blank

**dmitriishmatko** 09:32
I've made a mergenet tutorial based on <@!203220829473996800> mergenet-tutorial for Rayonism hackaton to play with withdrawals in testnet

**dmitriishmatko** 09:32
Here it is https://github.com/zilm13/mergenet-tutorial/tree/feature/withdrawal

**dmitriishmatko** 09:37
Also I've made a demo how withdrawal could be initiated and processed:
https://www.youtube.com/watch?v=-YdZaKYliZE

**dmitriishmatko** 09:45
I've several ideas what I could test further:
- minting of eth in contract instead of prefunding in this test
- partial withdrawals
- withdrawal credentials change message
- proposing the way how could we burn deposits in Deposit Contract after creating validator
- moving to design with 2 separate validator fields: withdrawal key and withdrawal credentials
- interaction with pool contract which is already in development
But I'm currently stepping a bit apart, as we need more hands with merge 
I will return to withdrawals later

**m.kalinin** 09:49
<@!425907307621122049> congratulations! 🎉 
Great job on prototyping this thing!

I've tweeted it, hopefully your not opposed 😆  
https://twitter.com/mkalinin2/status/1413434573208252420

**wasabiboatresearch** 15:02
Hello, I am a member of the sharedstake community.  As you may have heard, there was a rug in late June that has cast suspicion over the dev who had access to the keys for the staked ETH

**wasabiboatresearch** 15:03
In our post mortem conversations there was talk of work that would allow ETH2 withdraw keys to be transferred to a new person or multisig

**wasabiboatresearch** 15:04
I am looking to connect with whoever may be working on this to see if there is anything we can do to support the development of this feature.

**wasabiboatresearch** 15:06
As of now there are 16k ETH locked up in the sharestake validator nodes. So quite a bit riding on this for our community.  More details on the rug and aftermath can be found here:   https://www.youtube.com/watch?v=KdVeSjMi5pk and here https://t.co/OqqrwLQwmt

**jgm** 15:18
Worth pointing out that this "feature" is highly controversial.  It would reduce the security of the funds from the level of the withdrawal key (which can be generated offline and never exposed to an online computer) to the level of the validator key (which is required to be online at all times and usually available in unencrypted form within the validator client).

**bluepineapple888** 15:34
That's an interesting precision that was not so clear in the above proposal. About that concern, wouldn't it be possible to require the use of the withdrawal keys in addition to the validator key to trigger the withdrawal_credential change ? So that the security remains at the withdrawal key level ?

**jgm** 15:36
Requiring both keys sidesteps the general principle that the withdrawal key alone controls the movement of funds.

**bluepineapple888** 15:43
Would it be such a big issue in that precise case ? (genuine question, maybe there are negative implications that I'm not aware of). That would basically be like a two-factor authentification so it's just additionnal security no ? Plus if I understand correctly in the standard config of some clients like Prysm, the validator key can be regenerated from the withdrawal key

**jgm** 15:48
It would be an issue in situations where the entity that controls the withdrawal key is different from the entity that controls the validator key.

**bluepineapple888** 15:56
Ok so your point is that the withdrawal_credential change should not be implemented at all or that the current design is not satisfactory because of this subtility ? As I see it, in your example it would indeed require collaboration between those 2 entities, so you couldn't trigger it with withdrawal keys alone, but it would still be better than the status quo where no rotation is possible at all isn't it ?

**jgm** 15:59
Withdawal credentials should only be altered with authority from the existing withdrawal credentials.

**wasabiboatresearch** 16:16
This is interesting. So under the current system the holder of withdrawal keys can transfer to another?  Currently the situation with sharedstake is that the holder of possibly compromised keys is cooperating with team. So team can ask him to voluntarily transfer to another holder. Is that accurate?

**jgm** 16:21
At the moment there is no mechanism to change withdrawal credentials, however one has been proposed.  Its function would remain fully under the control of the withdrawal key holder, however.

Once the operation is available on the beacon chain it would be possible for anyone who holds the withdrawal private key to be able to broadcast an operation that changes the withdrawal credentials.  If the holder is happy to change the withdrawal credentials to point to a smart contract under someone else's control then that would solve the issue.

What the proposal won't do is provide the ability to handle the situation where there is a malicious withdrawal key holder in an adversarial situation.

**wasabiboatresearch** 16:24
Got it. Is this withdrawal cred change operation the same proposal that you said was problematic or something you think more likely to be shipped?

**wasabiboatresearch** 16:26
I think a voluntary turnover is possible given the political context at sharedstake now

**wasabiboatresearch** 16:26
And that would go a huge way to restoring market confidence in the eth that is staked

**wasabiboatresearch** 16:33
<@144468805697929216> <@739886459376369725> btw really appreciate your willingness to engage on this. I am not a dev. Just a community member with skin in the game trying to help out. The team is massively swamped trying to recover. So I’m just trying to lend a hand and investigate this. Is there a better page I can go to with discussion on this particular issue?

**jgm** 16:35
Possibly https://ethresear.ch/t/withdrawal-credential-rotation-from-bls-to-eth1/8722 as that's the thread with the details of the most likely proposal

**wasabiboatresearch** 16:38
Thank you

**lsankar** 17:51
really cool!

**schone_wizard** 20:02
is withdrawal credentials rotation going to be implemented before a normal funds withdrawal or at the very least a profits only withdrawal?


### 2021-07-10

**rwiggum** 19:21
So what's the probability that the withdraw key rotation proposal is implemented before eth2 launch?  What is needed to make it happen?  Can someone implement it and submit a PR for it?

**jgm** 21:51
I'm not sure if we're going to see another hard fork between Altair and the merge.  It may happen at the same time as the merge, I suppose.

The spec change itself could be pretty minor: a restriction stating that credentials must go from `0x00` to `0x01` would avoid a lot of the DOS vectors, and the operation would be relatively simple (existing credentials' public key, new withdrawal credentials, signature).  Implementation would touch a fair number of areas (new p2p topic, altered beacon block body, transmission and validation, perhaps inclusion fees) so it would have to be considered in terms of priority compared to everything else that is trying to be added.


### 2021-07-21

**herbfruit** 15:51
Apologies if this is the wrong place for this. I'm working through this^  tutorial and i've hit `Teku failed to start: tech.pegasys.teku.ssz.sos.SszDeserializeException: First variable element offset doesn't match the end of fixed part` this bug. Has anyone seen this before?

**ajsutton** 22:21
I'm not actually familiar with the details of the tutorial but that kind of error generally suggests that the network specification doesn't match the state you're attempting to load (ie you're using a phase0 config to load an altair state or something like that).


### 2021-07-22

**dmitriishmatko** 00:28
Looks like you've cooked up wrong genesis.ssz
You should be sure you have the same configs when generating genesis.ssz with `eth2-testnet-genesis` (key --eth2-config) and when starting Teku (key --network). It's really a pain sometimes as ssz is not human-readable and doesn't contain a scheme. Check that you have the same config in both place. If you still have troubles, you'd better contact me in direct messages to not overburden channel


### 2021-09-01

**zkdid** 23:21
Dear ETH Devs,

I must confess that I have let you all down, I let myself down and my brilliant non custodial host down, sadly I got caught up in an elaborate hoax and let one of my two nodes withdrawal key and wallet key get compromised, yes it has made me feel sick to my stomach, I would never have let it happen, but I had previously sent a business proposal/letter to my host, but before they replied I had broken my phone and was locked out of the control panel due to no 2FA, I had asked the admin to contact me via Telegram and was then promptly contacted by the Admin via a Telegram phone call, I swear it was the admin, I checked his status and name and it was exactly the same, but it was not him 😦 I was refusing to disclose info but the bad actor was pressurising me and I was worried I was about to fall out with the admin and was confused and I let my guard down. Sadly the rest is history.  

Luckily withdrawals are not yet possible and so since then I have been trying to find a solution to my mess, I spoke to the CEO of the non custodial host, they were brilliant and said they will do everything to stop the withdrawal, I spoke to Vitaliks dad Dmitry, Tim Beiko and just the last couple of days Zilm, who I must thank for inviting me to this Discord group.

**zkdid** 23:22
My first proposal was https://ethresear.ch/t/preparing-withdrawals-for-compromised-validator-or-withdrawal-keys-fao-zilm/10453 and Zilm informed me it was not workable, but as I am pretty desperate I did not give up, thankfully Zilm said my second proposal had legs but could be complicated.

To be clear, I am willing to invest $ into this proposal and I imagine there are many more like me, if we could get 100 people to stick in 10k each we could raise $1m towards this proposal, it would be worth it, not just for me and others like me, but it would be useful for those who are yet to find themselves in a similar situation, while it is true what I did was stupid, it makes sense to protect the network and so I hope you will help me find a solution to this problem of “compromised withdrawal keys”.  

I am not trying to pull on your heart strings, I just want to be honest, I lost both my parents a few years back and used my inheritance money to invest into two validator nodes, €1900 per ETH, I was a BTC maxi but when I learned about Ethereum and then heard about POS I flipped all my BTC on May the 19th and went heavy into ETH to become a validator, I have not regretted a moment of this ride until the day I stupidly got conned.  

The second proposal I made to Zilm was this:  Could we make an optional switch, for those who need it, which could be enabled and would only allow withdrawals to be made server side? I trust my host 100% and if it was possible to block an external withdrawal, when we get to phase 1.5 my host could do one of two things for me, rotate the key to a new one, or withdraw, send me the ETH and I setup new nodes with new keys.

**zkdid** 23:22
I am in this for the long haul, I do not wish to withdraw, while I only have two nodes it makes me incredibly proud that I can support the development of ETH POS and help secure the network, I would be eternally grateful if you could help me secure my nodes.

The switch could be optional, but could save quite a few of us some serious money, please help all those who are in a similar situation to me, I know my host would be very happy for this optional switch they are one of the largest non custodial hosts and they have already expressed their thoughts to me on allowing keys to be rotated, they think it would get a lot of people indefinitely locked out of their validators.  Sorry for the long post, such a long post would be more suitable in a forum but Zilm said this was the place to discuss this, thanks kindly for reading and thanks for all the amazing work you are doing. I am praying you can help me. 

TIA

 Tobes

**jgm** 23:30
There was a (now quite old) issue regarding something similar to this at https://github.com/ethereum/consensus-specs/issues/1543  I haven't thought through if it is something that would work with the current state of the spec, but I think it would be possible to have an enhanced VoluntaryExit message that also set the withdrawal address and was signed by both parties.

**alby80** 23:33
Sorry for your loss. But your proposal does seem a little centralized, when you start talking about KYC to withdraw. This is a very isolated case, and I would say most people kept their seed phrase very safe after clicking the multiple disclaimers when signing. The only thing I thought that would have been good, is that you could have had to sign a message from the eth 1 depositing address as well as have the withdrawl keys. But since none of this was announced before people signed up, so it would be unfair to change it now

**potuz** 23:38
I have often wandered about the abstract underlying problem: I myself support human intervention and good sense, there are some handles in this server in which I trust, regardless if they are some form of AI or a group of scammers writing as one person or not , there's something human in me that makes me trust them. I think there are legitimate situations in which we, as a group of human beings, can act irrationally. In this particular case such an act would be to hardcode the withdrawal keys change on clients (by the way, you may have more chances appealing to team devs directly <@876973674564030504>) . I wish there was a way of formalizing this feeling into a protocol rule, but unfortunately there isn't one

**jgm** 23:44
The problem with any sort of special case is that it opens the door for all of the others, including the fake ones, the accidental ones, the careless ones... it quickly becomes a very complicated area to attempt to address, and not one which developers are, in general, qualified to handle.

**potuz** 23:45
I understand this obviously, still, there is a feeling that something should be done

**zkdid** 23:46
<@!144468805697929216> Thanks, the topic you posted is similar to my first proposal, I would be elated if ETH devs could make this possible, I do worry that some Devs look at my issue as a bit "tough luck" but I think they would feel differently if they were in my position.

Just to be clear, my second proposal was to allow a switch to block external withdrawals, if this was possible I could pass my Keys to my host, they would then withdraw and send me my ETH so I could fire up two new nodes, this second proposal would no interfere with any validators, in fact they would not even need to know it was possible, however, should anyone have their keys stolen, this switch could be anlabled and may save a lot of people a lot of money. I believe in ETH POS and hence I am hoping you can understand how bad it makes me feel to be in this position, if there is a way, please help me and others in this situation.

<@!712394671959048244> sadly my wallet key was also compromised hence I would need to withdraw to a new wallet 😦

<@!755590043632140352> it sounds like my case is not isolated, but maybe they are less determined than me to find a solution, please dont give up on us, me personally I have put all I own into this project, thanks for reconsidering.

**zkdid** 23:47
and sadly, yes I have learned the hard way, trust no one in these public chat rooms 😦 hindsight is a bitch but if only I never used the Telegram group uurgghh

**potuz** 23:49
By the way <@876973674564030504> if I'm in your shoes here's a list of things that can help you:
1) contact client devs to let you know in advance of their release so that you can sign and distribute the message to change address as much as you can. 
2) try to get them to hardcode yours (you most probably will fail)
3) contact pools to try to hardcode in their clients this message, you only need it to appear in a block, if you are willing to pay, perhaps a pool operator is willing to take your message first. 
Write your own script (I can do that for you in time) and spam the network before the hard fork with the message.

**zkdid** 23:57
<@!755590043632140352> Thanks kindly for your post and advice, I cannot divulge to much here but I am working on some options, obviously if it were possible to influence a proposal that mitigates my other hopeful options, it would firstly stop me from suffering from anxiety up to phase 1.5, but could save many if not hundreds of other validators.

Is my second proposal not doable? it would not interfere with any previous contract agreements, if it was possible, in my opinion it would add an extra layer of security and could be helpful for many validators now and in the future, I know my host wold welcome this, as previously stated they voiced concern to me with Key rotation, while they did not specify a number, it was clear they know of many people in my situation, thank god withdrawals are not yet possible.

**zkdid** 23:59
BTW, when I mentioned KYC I understand that does not make everyone feel comfortable, the point is my host can identify me personally as I have used the same Paypal details since I launched the node so they could 100% identify me this way!


### 2021-09-02

**ajsutton** 00:09
So as a client dev, it's not that I don't care - these kinds of stories are heartbreaking for me to hear. The problem is that a lot of the suggested solutions ultimately wind up requiring me to take responsibility for deciding who really owns the funds and we are just not qualified for that. The only thing we have to verify anyone is signatures proving they hold the public keys.  Once they're compromised we just don't have a point of trust we can rely on.

Plus we really don't want to take on the risk exposure that we'd get it wrong at some point and cause someone to lose funds.  Then we'd likely be liable for it or at least be targeted by expensive lawsuits.

**zkdid** 00:13
<@!340345049063882753> Hi, thanks kindly for your input I am grateful. With my second proposal, would it not put that risk on to the validator operators hands, I am guessing my host could identify us as we use payments to keep the nodes running, some use credit cards, I use paypal, the point is this should enable the host to identify us. I understand 100% your concern, as I say, I use a non custodial host so they should be able to identify us using our payment details, damn I would fly to California to identify myself if I had to 😄

**ajsutton** 00:16
How do we know to trust the validator operator or your host? I'd have to look more into the specifics of the details but using anything apart from the private keys to verify identity means establishing a new point of trust and is likely to be problematic.
I could potentially see some options to recover from compromising one key by signing a request with both signing and withdrawal key which wouldn't introduce new trust, but recovering from both keys being compromised is unlikely to have a viable solution.  And the double signing still requires a lot of work to design and build out which means delaying progress on Ethereum for everyone else so it's a big ask.

**zkdid** 00:18
My understanding is the validator key has not been compromised, is it ok I send you a one word dm with my host name so you know who I am dealing with?

**zkdid** 00:21
<@!340345049063882753> "And the double signing still requires a lot of work to design and build out which means delaying progress on Ethereum for everyone else so it's a big ask."

Yes that is understandably complicated, as I say I would personally be willing to pay, but I understand I cannot speak for everyone, I do not know how many validators my host understands to have compromised withdrawal keys, I could ask, sadly these public chat rooms are not great for sensitive discussions, I have no issue identifying myself in a secure manner, I would go as far to have my solicitor do it if it helped. Thanks for everyones time this evening I am grateful for your time.

**potuz** 00:26
I think there's zero chance that you'll be able to secure your funds before the moment the fork happens. I think it'd be useful to you to accept this fact and position yourself in the situation that you're on a race against whomever has your keys. The race is won by whomever manages to get a withdrawal message included in a block first. As such your best options are trying to convince as many as possible to broadcast your message in highly peered clusters right before the fork

**ajsutton** 00:29
The point I'm trying to make is that client devs completely want to avoid any kind of special case. It just opens up so many problems for us and we're software developers not lawyers etc and have absolutely no training in how to reliably do secure KYC from scratch etc.
I'm not against a general solution but it has to weigh up against the other priorities as well unfortunately.

**zkdid** 00:35
<@!340345049063882753> could I send you a dm via twitter to let you know my host? I dont know how many of us are compromised but from speaking to the CEO of my host i got the feeling there was quite a few, I know it was the CEO as he emailed me and I initiated the call by ringing their headquarters. I would  happily get my but to Consensys to identify myself with passport and everything that was needed. Again thanks for everyones time this evening, as i said from the start sorry for letting everyone down 😦

**ajsutton** 00:44
Honestly it's not about verifying who you are, it's about never setting up a system where it's up to me to do that verification. I actually believe you, I also believe there are at least a reasonable number of people in the same situation and there will be more in the future.  It's just that I'm not the person who can help here. It's not up to me and I'm not qualified or insured to deal with it.

I really feel your pain, and the pain of people who have eth1 keys compromised and lose money that way, it's awful. But I'm a software developer, I'm pretty clever but I'm not qualified to design and verify a system to help deal with that.

**zkdid** 00:49
I understand what you are saying <@!340345049063882753>. As this is a decentralised network, who would I need to talk to? Would it help if the CEO of my host spoke to some one like Joseph Lubin, I believe the host I use is one of your biggest partners!

**zkdid** 00:50
Thanks again for your time, I know you are all extremely busy and your time is very precious 🙏

**ajsutton** 00:54
No I don't think individuals are going to help here.  Having a proposal for how to recover from one of the two keys being compromised written up and advocating for it makes sense.  It will be hard to get much attention for it right now because the focus is Altair and then the merge but I suspect it would definitely be worth considering as part of planning work for enabling withdrawals.  In the mean time ensuring it is written up as clearly as possible and vetted by experts would help its cause.  It needs to avoid any form of KYC or centralised trust though or it just won't stand a chance.  Signing a change of withdrawal credentials with both keys may make sense but I'm not sure what problems that could cause for setups like rocket pool etc which deliberately separate ownership of the two keys.

**zkdid** 01:02
That is a little comforting, at least there is a chance, would this proposal need to go back on ethresear.ch I will talk to my host and then see if I can find a Dev to help me, as you can probably tell I am far too much a newbie to do that myself, but I understand you clearly, thanks so much, I am pulling at straws, but I am determined, and if it can help others which I am sure it can, then it will be more than worth it. I pray I can convince Ethereum Devs and The Foundation.

**potuz** 01:02
There are other staking pools that actually invert the roles of the keys and use your validating public key as your withdrawal credentials.

**zkdid** 01:05
Holy shit <@!755590043632140352> wow, if that is possible you might have just saved my ass BIG TIME, I would owe you for many years if that is the case.

**potuz** 01:05
You cannot change this after you've deposited

**potuz** 01:06
There are some pools that invert the roles so that the user keeps the "withdrawal keys" in the json that the deposit-cli gives them as validating keys

**zkdid** 01:07
Sorry, to clarify when you say "after youve deposited" does that mean its no help to me?

**potuz** 01:08
It's no help to you, and moreover I think there's little to no chance that a change in the weight of withdrawal credentials will be accepted in the protocol

**potuz** 01:09
I truly think you should be focusing your efforts in broadcasting fast the withdrawal message

**zkdid** 01:12
ok, pretty tough I have to admit 😦 I hope those damned scammers are not in here, probably are though 😦 Thanks to everyone for your time this evening, I will go away and see if I can come up with anything, feeling pretty glum, damn, nevertheless I am grateful for everyones time this evening 3.11am here in France. Thanks again everyone

**jgm** 08:09
Interesting.  The withdrawal private key isn't written out anywhere by the deposit CLI, as far as I'm aware.

**jgm** 08:16
A general comment on this: the hardest bit, I think, will be designing something that either doesn't disallow other proposals, or be overridden by them.  For example, there is a proposal to allow changing of withdrawal credentials that, at current, is triggered by the holder of the withdrawal key.  If that key has been compromised there is nothing to stop the attacker from changing the credentials to something they desire, and the original owner being locked out.  But that brings added security for users that have not been compromised, so the question becomes one of balancing costs and losses.

**potuz** 09:35
Yeah so what they do is they generate an independent set of keys and use that as validating keys, so the ones that a normal user gets from the deposit cli is used as withdrawal credentials and this way a user does not need to trust them with the withdrawal keys.

**jgm** 09:44
Sounds a bit convoluted to me (unless the idea is to obtain some sort of public key from the seed, but if the user is giving the pool their deposit data then they are also handing over their encrypted private key so their security is reduced to the strength of their password)

**zkdid** 09:58
I hope you dont mind me popping back to this discussion, I am grateful you are continuing to consider the issue 

<@144468805697929216> does your solution #1543 not resolve the issue? as you said last night it is the same proposal as what I made the other day to Zilm with less steps, if you have already had your withdrawal key breached, you would have nothing to lose by trusting the host, personally I trust my host 100% to help me in this situation, while they do not use KYC, they can identify me and I guess most of their clients by signup email addresses, and monthly payment details and ongoing support tickets etc.

I understand that I am not qualified to have a strong opinion, but your solution makes sense to me, as stated earlier my host is very concerned about allowing key rotation because they know that it will be game over for anyone hoping to try and get their funds out as advised by Potuz, it puts the power in the hands of the bad actor.

If your proposal was implemented, surely it is a good thing for validators, either self hosting or using a host, either way it gives a second chance, and protects those who may not have lost their key, but gives them more security.

If any of you watched this years WEF Cyber Polygon, one of the points they made is that all IT systems should take a view that their systems have already been breached, so in effect your proposal takes this into account and gives users an extra layer of security if they so choose. I highly recommend watching Cyber Polygon if you have not already. Over & Out.

**potuz** 09:59
So what they ask is only the validator public key, I don't remember if they ask to get the full json. But yeah you get the idea, it's about getting a public key from the user, without needing to get any private key, and then they generate the validating key. It's a neat business model cause it has some level of trust (they can slash you or not exit and hold your funds) but they can't divert your withdrawal and on top you're not allowed to move somewhere else

**jgm** 10:05
The question is how the interactions take place.  If a user has already changed their withdrawal credentials using a different transaction, then the exit and transfer operation would not be allowed to override it.  So any attacker would just change the withdrawal credentials at the first opportunity to something they control exclusively.

The fundamental issue is that the original design was based on the idea that the holder of the withdrawal private key should have sole and ultimate control of their funds, and anything that changes that would have significant impacts on proposed functionality as well as a change that could be seen as hostile to users who have not had their private key exposed.

**zkdid** 10:12
but if the host could not use your proposal #1543 without it being signed by the withdrawal key, the host would not be able to use VoluntaryExitTo 

At this stage I have nothing more to lose and everything to gain by working with my host. My host has 4257 ETH validator nodes, and they host and stake for most other crypto assets, in total they have a combined value of $1,892,482,909 with 18531 nodes, I am sure they do not want to risk their business reputation with any shady business, their priority is to protect their customers, they were very concerned with my case, which was kind of them, I was pretty shocked to get a phone call from the CEO

**jgm** 10:14
No, but they would be able to ask you for a payment to release sign a VoluntaryExitTo that would be valid.

**zkdid** 10:15
i would pay a lot to save this node, imagine what the value could be by time of withdrawals

**jgm** 10:20
Whatever it is worth you could be blackmailed for a significant portion of it.

I'm not trying to be awkward or dismissive of the problem, but any system that allows the withdrawal key holder _plus_ the validator key holder to have more power than the withdrawal key holder itself has to be considered in the situations where either or both of the key holders are malicious (or just self-interested).

**potuz** 10:23
And as I mentioned above there are entire pools where users do not have access to the validating key and were correctly set up under the assumption that the withdrawal key had complete control. Any change in this regard will undermine those users/pool operators

**svq** 12:02
As a validator node, I think it is important that we can choose a withdrawal address as soon as possible. I trust more in the seed of my ledger wallet (it has never been online) than in the seed of my node that it was.

The new nodes can choose a withdrawal address when creating the node, but the old ones have to continue using the old mechanism. At least I hope we are given that opportunity to choose our withdrawal address when the merge occurs and not have to wait until withdrawals are enabled.

**potuz** 13:47
this somewhat assumes that old nodes had their seed online which is not necessarily the case. My seed has never been online and it won't be even when I sign the message to change address.


### 2021-09-16

**ben.affleck** 19:33
<@!144468805697929216>  <@!340345049063882753>  <@!755590043632140352> Hi all, I was trying to follow the discussion <@!876973674564030504> initiated and found it very fascinating (and sad too). 
Since the withdrawal feature isn't available anyway, why not release a sanity/clean-up update after the merge (or even before) and before the final withdrawal feature. This clean-up could allow a VoluntaryExitTo that can *only be triggered* from the Eth1 address that initially deposited the funds. Once the final feature ships, we could remove this constraint. IMHO this is a fair solution, since the VoluntaryExitTo feature is something different then the withdrawal feature and nobody has to "wait" for anything. Wouldn't this be kind of a fair "grace period"? What's missing here?

**ben.affleck** 19:35
VoluntaryExit would still be without constrains, so everyone who fears slashing or wants to leave the network for other reasons, can still do it. Since VoluntaryExitTo only makes sense when withdrawal is enabled, it would be a good "shipping pair".

**jgm** 19:57
Allowing the ETH1 address to control the movement of funds means that the withdrawal address can be overridden.  As this was never stated,  it opens up various issues such as if the private key for the ETH1 address has been made public (due to it apparently having no value), if the address was in fact a contract, and similar.  This results in an reduction in security for those that followed the rules (i.e. secured their withdrawal keys properly), which doesn't seem like a good way to go.

**ben.affleck** 20:09
thanks, but how is this different from VoluntaryExitTo, and the fact that very early adopters had to rely on BLS withdrawal credentials only. Didn't they also follow the "rule"? I have the feeling that I'm confusing something here....

**jgm** 20:10
Everyone was told to look after their BLS keys, and that the address from which the deposit was made was not relevant.

**ben.affleck** 20:24
Got it. The only thing I don't understand is why having both seeds for the eth1 address and the validator would reduce security for those who followed the rule? I was thinking about a transaction coming from the eth1 address signed with the keys of the validator. This would proof to be the owner of both seeds. Isn't that more secure? If you lost both seeds/keys you're lost anyway. If just the keys of your eth1 address are compromised, you can still withdraw.

**jgm** 20:28
Neither the validator nor the ETH1 sender address have access to the funds individually, so should not have access to the funds in combination.

And, again, the ETH1 sender address has no relationship to the withdrawal credentials so use of one has no bearing on proof of ownership of the other.

**ben.affleck** 20:44
thanks a lot! That explains it very well. I just wonder if telling people that the eth1 address might be important when withdrawal comes would have left us with more options...

**pietjepuk** 20:50
more options maybe, also more vulnerabilities

**ben.affleck** 20:59
Guess I'm not the only one who had such thoughts: https://github.com/ethereum/consensus-specs/issues/1543#issuecomment-725591556
Might be helpful to update the issue with all the points.  I guess this is the first place where people will look for answers when they realize their keys got compromised.


### 2021-09-24

**ben.affleck** 08:07
Hey, following up on my thoughts on withdrawal again:
Could we treat withdrawal differently for stakers with `0x00` vs. `0x01` (ETH1 address) withdrawal credentials.
Stakers with `0x00` need a method to set the ETH1 withdrawal address anyway. Since `0x00` stakers were mostly very early adopters, why not verify that the withdrawal transaction comes from the initial deposit address. We could have this for a grace period before the final feature ships. If we limit this possibility to `0x00` withdrawal credentials, I don't see downsides security wise + those stakers were never told anything in regards to how the mechanics of withdrawal works.

**pietjepuk** 08:08
They were told that the deposit address doesn't matter

**ben.affleck** 08:20
Sure, and that is correct. It doesn't matter if you don't want it to matter. If you have your BLS keys for your validator + your keys for your ETH1 address, how can this be less secure then having just your BLS keys for your validator? As I said, this should only be there for a little while and only for stakers with `0x00` credentials. There is no risk for people who no longer have access to their initial ETH1 address. They just wait for the final feature to ship and can set their withdrawal address as they want. I don't get why we should not support early adopters for a very short period that causes no harm to anyone.
To be straight: Nobody was told that `0x01` withdrawal credentials will be introduced in less then 3 month after genesis. If people would have known that, they might have waited for that feature to ship since this protects you from loosing all your funds. Why not be fair to the others?

**ben.affleck** 08:23
btw: I wonder how many stakers knew about this. Personally, I have never read anywhere that the initial deposit address doesn't matter and you could throw it away. 
The only thing I knew was that deposit is not possible and that the mechanics is under discussion. 
Was it stated in the specs or in an EIP? Just out of curiosity...

**ben.affleck** 08:25
To be clear: I have both keys in a secure place, but I feel like I should lobby for people like <@!876973674564030504> since I can fully understand their frustration and their thoughts.

**_emptymind** 08:36
There could be a wider issue than just people who know their keys are compromised. It's been a long time. There will be a large number of people who may simply be concerned in CASE their keys may have been compromised. The only logical thing to do is to race to withdraw as a PRECAUTION. This worries me because I imagine lot's of people trying to exit destabilising the network or at least flooding it. The problem is exascerbated by concerns about what effect this sudden increase in liquidity might have on price, which in turn could incentivise people to exit ASAP and cause a snowball.

**_emptymind** 08:41
One thought I had was that maybe we could begin to get people to pre-register who already know they wish to exit. Then we would know the scope of the problem. Another thought I had was to only allow batches of exits in the order in which they first started validating. Still another idea might be to have a window after a withdrawal request is made to see if you get additional conflicting requests. Although this does not itself actually solve the problem, it at least signals that something is wrong with that set of keys and that some kind of compromise must have occurred. And it allows us to know how many are affected. What to do with it is a seperate problem.

**ben.affleck** 08:44
+1. 
Wouldn't my suggestion help here too? People with `0x00` credentials could sign a message from their initial deposit address and set any ETH1 address. This would give them confidence that even if their BLS keys are compromised, the worst thing that could happen is slashing. Maybe this causes some validators to exit the race because they know they won't loose everything...

**_emptymind** 08:48
Withdrawal is definitely my biggest Ethereum worry as a validator. I am slightly nervous about Altair, Prysm code rewrite for V2 and client diversity, quite concerned about the Merge being successful and taking so long, but properly worried about withdrawal and it's overall impact.

**ben.affleck** 08:51
Again, +1! Good thoughts. 
I'm kind of surprised that the community is very quite on this. The large increase in ETH price since the launch of phase-0 made some people very nervous. I have the feeling that the amount of solo stakers would be much lower given todays price level and no clear plan for withdrawal.

**pietjepuk** 08:51
I have, and I have told people as such.

**pietjepuk** 08:52
It's less secure, because all of a sudden there's an alternative method of withdrawing that wasn't strictly possible before. You're potentially opening up some people to getting their funds drained.

**ben.affleck** 08:52
It's good to educate people! I was going with a non-custodial staking service and can't remember any note on this. I know, it is a DYOR thing, but I wonder how many were aware of this in the first place.

**pietjepuk** 08:54
There's also batch deposit contracts that were used, multisigs, or other types of fancy "sources". Not sure what you would do with those then.

**ben.affleck** 08:54
I'm not in the position to have a strong opinion, but I don't get how this is less secure. It's just for a short period of time and it requires both access to your keys and your eth1 deposit address.

**pietjepuk** 08:55
"short amount of time" is all an attacker needs, not sure how that makes it better

**pietjepuk** 08:56
you're still assuming that everyone that deposit has sole ownership of their validator keys and their eth1 withdrawal address no? I'm saying that that's not necessarily the case

**pietjepuk** 08:57
I might be someone that still has ownership of their BLS withdrawal credentials, but has lost (or never had) sole ownership of the address that made the deposit and the validator keys.

**_emptymind** 08:57
I was an early adopter and I was validating in time for genesis. I have to say it was not clear to me whether or not the eth1 address I was depositing from would be needed to receive the funds back at withdrawal. I made the (false) assumption that this was why people were trying to deposit from hardware wallets. I don't think there was any narrative on the launchpad or in the somer esat guides - only that withdrawal had simply not been designed yet.

**ben.affleck** 09:01
You're right! That's what I assume, and I guess this is what I don't understand. I think this alternative should only be there for a short amount of time (days) before the final feature ships. If you're not the sole owner of your BLS keys after the features ships, then you're lost anyway. If both the eth1 address and your BLS keys are compromised, then what's the point. 
But I got you! I guess I don't have the more sophisticated deposit scenarios in mind.

**pietjepuk** 09:02
No, my _validator_ keys might be compromised, but the withdrawal keys might not be

**_emptymind** 09:07
I have a mnemonic which I have safe, and no matter how complicated everything else gets, I cling on to the promise that it will be all I need to exit "somehow", "one day". I think that is the basis for most people to assess whether or not being a validator suits their risk profile.  Hopefully not too many people try to do clever things to protect themselves from loss. Simplicity is the best thing IMO. It is human nature to put things in a "safe place" and forget where it was. This is like that but on a terrifying scale 😂

**ben.affleck** 09:09
Right, but you will never know that until it is too late. That's why I lobby for a way to set a withdrawal address before the exit + a way to do it from your eth1 deposit address first, before this limitation falls. This way we can keep some people in and not just exit because of precaution, and we support some very early adopters who by mistake got their seed(!) compromised (and know about it).
Thanks for all your thoughts, anyway! I've learned a lot and you have very valid points.

**pietjepuk** 09:17
I disagree with "never knowing unless it's too late". You could know, or at least know that there's a high likelihood of those being compromised. E.g. a combination of:
- someone broke in and stole my staking system; I can safely assume my validator keys are compromised. 
- I used a different mnemonic to generate those validator and withdrawal keys than the one of the eth address, and the latter happens to be compromised in the meantime. E.g. I drained it fully by depositing, deemed it no longer necessary to keep it safe, and shared it with the world.

**pietjepuk** 09:18
I'm not going to argue that it's a _likely_ scenario though. But as long as I played by the rules (keep withdrawal mnemonic safe), I don't see why someone else should all of a sudden get access to my validator balances.

**ben.affleck** 09:21
> I used a different mnemonic to generate those validator and withdrawal keys than the one of the eth address, and the latter happens to be compromised in the meantime. E.g. I drained it fully by depositing, deemed it no longer necessary to keep it safe, and shared it with the world.

That's interesting, but I wonder how many generated the keys from two different seeds. AFAIK, most non-custodial services and even the standard deposit cli does this from just one seed.

**pietjepuk** 09:21
Yes, the withdrawal and validator keys are typically generated from one seed.

**pietjepuk** 09:21
I mean that _that_ mnemonic is different from the one used for the eth address you deposited from

**_emptymind** 09:24
I thought it would always be different?

**_emptymind** 09:25
Are people using the deposit-cli mmemonic to set up a wallet to deposit from?

**ben.affleck** 09:26
Ah, I see! Yes, sure. But if you lost your mnemonic for the eth1 address only, then still we could debate if you need the validator keys or withdrawal keys to sign a valid message to set the withdrawal address. But I think it dawns on me, and I can imagine a scenario where an attacker gains advantage over you when *you have no more access to the eth1 address*.

**pietjepuk** 09:27
Well, you can just use an existing mnemonic with the deposit-cli right? So you can just use the one you have on e.g. your Ledger

**_emptymind** 09:27
ah, didn't realise that was possible

**ben.affleck** 09:27
yes, that's possible. There is an `existing-mnemonic` switch on the deposit cli

**pietjepuk** 09:28
Well, you need both keys. The validator keys are responsible for exiting, and the withdrawal keys for the withdrawal. Possibly a single message signed with both

**pietjepuk** 09:30
I think that if you _only_ have access over your withdrawal credentials (be it eth1 address or BLS keys), you can't exit and withdraw. You need the validator keys as well. Although with BLS keys it's generally easy, because the validator key is a child.

**ben.affleck** 09:30
Yes, correct! I was just thinking about "staged" scenarios, and if there is a clever order that would support some of the cases without the downsides you mentioned.

**_emptymind** 09:30
The deposit-cli can generate both with the mnemonic though, right? So compromised mnemonic is game over anyway.

**pietjepuk** 09:31
If you used the same mnemonic for your eth addresses, and your withdrawal/validator keys, then yes... it's game over if you lose it

**ben.affleck** 09:31
Sure, if you have the mnenomic, you can re-generate both keys again.

**ben.affleck** 09:33
btw, the name "withdrawal" key always felt wrong to me since you actually can't withdraw without a prior exit that requires the validator key (AFAIK). Maybe this is a bit misleading...

**_emptymind** 09:34
So the problem can be defined as proof of custody at some specific point in the past (which could perhaps be a block number).

**pietjepuk** 09:34
Yes, but at least with BLS keys the validator key is easily derived from the withdrawal key (by default anyway), _even_ if you lose access to the mnemonic

**_emptymind** 09:35
This is difficult and any solution does not seem like it would be retroactive

**_emptymind** 09:36
In fact worse, somebody could have keys compromised prior to even attesting. Or even at the point of creation.

**ben.affleck** 09:36
Is this really correct? I thought that validator and withdrawal keys are childs of the seed and not of each other...

**pietjepuk** 09:38
If you used the eth2.0-deposit-cli, then indeed the withdrawal key is the parent of the validator key. I doubt anyone went through the effort of saving all private withdrawal keys though (as that's _not_ a default). Just talking hypotheticals here 😉

**pietjepuk** 09:38
mnemonic is the parent of _all_ withdrawal and validator keys, and that's the one that people were told to keep safe

**_emptymind** 09:43
Even if you could prove custody at point of creation it doesn't prove ownership. Although it would seem ill-advised to pass on ownership of a validator to another party, they are not explicitly non-transferable.

**jgm** 09:46
Just a note on the "flood of exits" concern: when exits are enabled we could be up to 5 exits per epoch, so that's 1,125 exits per day.  If we assume each validator has a balance of around 34ETH at the time of exit we're looking at less than 40,000ETH per day, which I doubt is enough to cause a supply shock, even if it was all sold immediately.

**_emptymind** 09:48
Even if you can prove who everyone is, it doesn't necessarily reveal who should be allowed to withdraw. I don't think any "rescue" mechanisms will be possible.

**ben.affleck** 09:50
Sadly. Of course, my thoughts are very newbieish, but I really wonder if nobody comes up with an idea that is both secure and fair. Maybe there isn't one...
I'm curious how this turns out. Let's see.

**ben.affleck** 09:51
Thank you all for the wonderful discussion! It was a pleasure! 💪

**zkdid** 12:08
<@!780814541394935818> I can tell you from the bottom of my heart I am very grateful indeed, I have been following the discussions here but have kept out of it, but one thing that came to mind which upset me, is some members of the Ethereum Devs are willing to leave initial investors into this beta project behind, and a true inclusive team,  no matter of where we come from or how we were able to acquire the ETH to become a validator should not leave those investors behind, to me it is unthinkable that Ethereum would do that to those who put a lot of £ on line to support this project, I put roughly 75% of all my saving to activate two nodes, I have never been more excited about a project in my life, no I dont host the node I live in the countryside the internet is sktchy here, so I use one of the best non custodial hosts there is.

**zkdid** 12:09
But I feel like I have joined a family, I feel part of the most exciting cutting edge technology, the hurt both physically and financially if I was left behind would be devastating. I know the Devs can find a solution, as others have said it cannot effect others, but it should not have to, there needs to be a fail safe, a switch, that if an investor needs to flick it, we can protect our nodes, I have been told privately there could be a solution for me, but I dont want to remove the funds from the node, I am in this for the long haul, 10 years minimum but I was hoping this would be a life long investment. I am one of the little guys, I have two nodes, its true I fell for a really stupid con, but I was so convinced I was talking to the admin of my host, I was completely confused and went against everything I teach and preach, but it happened.

**zkdid** 12:10
All the devs need to do is create a switch that can be used in case of a breach, it does not need to effect any other users, and if its deemed to be abused, slash the servers, but my host can 100% identify me, while they dont use KYC they know the email I used to sign up with, they know my payment details, they can and are 100% aware of my identity. Please DEVS, dont let me down, without us how would POS get to where its going, I am truly part of the decentralised system Ethereum urns for, I am a little guy with a dream, Im no crypto expert but have Microsoft certs and studies a degree in IT, when I studied Ethereum intentively, I understood the power and shift to humanity it will bring, I couldnt be more proud to be part of the team, all my T shirts and jumper are ETH clothes, I am a walking talking Ethereum crew and could not be prouder, if the foundation left me behind I would feel betrayed and I am sure the Devs dont want that?

**zkdid** 12:10
I know there is a way to resolve this issue, and I know I am not the only one, we just need a way for the two keys, server key and withdrawal key to be used directly from the server, a way to block external connections if needs be, it cannot be that complicated to stop an external withdrawal, I trust my host 100% to protect me if they had an option to do that. They dont want to see me lose my investment, they were devastated because they felt bad because they knew the con was well thought out and I truly thought I was talking to the admin. One of the reasons I fell for it, was when I originally setup the nodes I used the Launch pad, but my host said use this script it will be much faster, at the time I was very wary and in no way used their script to initiate the contract, in my head I thought it could be a con, after working and talking with this company trust was built, so when I thought I was talking to the admin, even thought he asked me such a crazy request, and I did say no at first, but he made me feel so bad that I was accusing him of being a thief I thought I was about to have a massive fallout with the company, and so stupidly looking back at the time they said to use their script and not the launch pad, I just thought, ah shit, maybe I should trust them

**zkdid** 12:10
yes i F'ed up Big time, I let everyone down, Ethereum, my host, myself and my family, please ETH Devs, be prepared for a massive attack on the system and come up with a solution if needs be to activate something that stops external withdrawals, that way you have to be server side to withdraw/skim and the bad actors cannot use the keys, it only has to be used if the client can identify himself which if they are with a host that will be easy, and if its their own hosted node, they dont need to be identified, external withdrawals could allow a huge hack, Im no pro but please think this out, if a competitor or something more sinistar wants to destroy the project, think this out and put a switch in place to protect the nodes, if you dont, if might not be just me whos crying, it could take the whole project down. I love you guys, wish I could help more, I dont need a job I have one already,, but am so excited I would work for free to help the cause. Over and out ❤️

**zkdid** 12:19
I used a company email to sig up with my host, I use a paypal address to pay for my hosting, they can 100% identify me, why wouldnt Ethereum allow such an initiation if both parties agreed it was needed, this doesnt have to effect anyone but those who are concerned their keys were stolen or breached somehow, if we can flick a switch to make withdrawals server side only, I would fly to california with my passport and keys, identify myself with bank statements etc, and together the host and I can resolve the issue, the worst part about it is I dont want to withdraw the funds, I may be interested in skimming, but the purpose fo these nodes was a life long investment that I could pass to my daughter, I have my nodes registered under an IT company and she can inherit it tax free. Please Devs, dont let those investors down, we are part of the team. POS for life ❤️

**sky.cactus** 12:22
This isn't how permissionless systems work.  Permissionless means both the good and the bad.  It means that no one can arbitrarily create, destroy, or transfer ETH that isn't theirs, which stops both bad actors and good actors.  There is no one you can convince to make this work, the entire system is designed very explicitly to prevent anyone from being able to do what you want.  It has nothing to do with proving your identify to anyone.

**_emptymind** 13:05
I am truly sorry for your situation. The point of my comment was to illustrate that no matter how much you can prove who you are and what you did, it doesn't prove ownership. Imagine a situation where you are invited to your host's house for drinks. You spot a painting on the wall and you both get talking and he says "yeah, I bought that for £10K. But if only I could prove its provenance, it would be worth ten times that!" You tell him that you believe you have some information that proves its provenance, so you offer to buy it. You have sunk all your free capital into your validators, so you offer to hand over the keys. Your host considers this for a moment. You have both had a few drinks but he accepts and a verbal contract is made. You hand over the keys and leave with the painting. Next morning you wake up with a headache and an ugly painting. You want out of the deal but your host declines. Now what? You see how easily identity and custody can fail to establish ownership? I agree with others that you should spend your efforts on being first-to-the-post when withdrawals are enabled. I don't think devs are intentionally letting down early adopters, it's just that this issue represents the heart of what a blockchain is. Trustless and immutable.

**_emptymind** 13:14
For that matter, <@876973674564030504> there is nothing stopping you from selling your validators for a reduced price to someone who is willing to take on that risk. And use the funds to set up one new validator with a different seed. At least you still HAVE the keys. The attacker has the same problem you do.

**_emptymind** 13:20
Perhaps another approach to mitigation against loss or theft of keys is simply insurance? Is anyone offering this already?

**ghosts_in_the_code** 14:28
One suggestion - not necessarily a good one - would be if two people issue request with same key, then burn the ETH

**_emptymind** 15:10
This would at least disincentivise key theft I guess

**zkdid** 23:51
But of course I can prove ownership, I purchased ETH using KYC at Coinbase, transferred the ETH to my cold wallet air gapped, then sent it to the contract while at the same time signing up to a host using my company email and payment details, the servers are graffitied with my company name! the host knows who I am 100%, I do find this decentralised attitude a bit ridiculous because what you guys are saying is your happy to turn a blind eye to fraud which is the worst way to run any institution, you have investors who have speculated on this project, are you telling me the owner of a node who has it in his possession at his/her house for example cannot prove he/she is the owner of the node, sorry but that is just a bit ridiculous, if the Ethereum foundation is not even willing to consider an option to protect not only the true owners of the keys, I believe your being blind sighted to the fact that your not fully prepared for a full on attack. How does the foundation know that not all the keys have been compromised? If you dont have a plan for such an attack, the network is a sitting duck, imagine 50% of the nodes were compromised and an attack occurs on the day/weeks the withdrawals are allowed, this attack could compromise the whole project and take Ethereum down with it.

**zkdid** 23:56
Those who run their own nodes have two keys and a node, without an agreement in place with a 3rd party they in possession of the node and the two keys are the owners of the node. I use a non custodial host, so between us we share the keys, the foundation must not undermine the relationship between the host and the customers, you have a duty to protect your investors and the network, I feel really let down by some of the comments from Devs, until its your key or node compromised you will not understand what its like from my standpoint, but if you was in my position you would be looking for solutions, and there is a solution, you allow server side withdrawals where the two key holders can agree to activate this service to block a bad actor, you cannot just say tough luck lad, its absolutely unfair, you don't go to war and leave the wounded behind, you risk your ass to get the whole team back home over the line!


### 2021-09-25

**zkdid** 00:00
And I am sorry, that may decentivise theft of keys if its for finaincial gain, but not if the point is to compromise the network!

**zkdid** 00:12
Hi MIcah, thanks for your reply I understand you are a busy Dev here, but in the spirit of Ethereum, what you say is not true, the system is in a beta phase, it evolves as time goes on, you cannot seriously say that if an issue is identified the foundation wont find a fix, there is a fix, you allow a way for withdrawals to be made server side if it is needed, you dont have to force that on everyone, do you not think if it was possible the only people to use the server side option would be the good guys, I mean seriously, we're not talking 5k or 10k, we're talking hundreds of £100s it is grand theft, Ethereum has a duty to protect its investors, whether it is permissionless or not, what yuor suggesting is the key holder has no authority over his key or node, sorry but that makes no sense to me. Please work on a solution 🙏

**zkdid** 00:14
And if this is to become a recurring issue which I guarantee it will, why not allow people to add Identity details to the contract if they so wish, why cant a client ID themselves? We are legit business people not money launderers

**zkdid** 00:27
Sorry to keep going on, please understand I am not having a go at you or any other Dev, but I disagree with the viewpoint and your explanation, I do not have a verbal contract, I have a full on digital trail, in my case there is no way the bad actor can prove he is the owner, not unless he can also hack my DNS and my paypal and banking system and ID at coinbase. Also my host knows I was conned because the conman then tried to pretend to be me to withdraw the funds and they knew straight away it wasnt me because they knew I would never have asked the questions the bad actor asked, they sent me screen shots of the conversation, the conman tried to con us both at the same time. Please ETH Devs, think this out more, while I am concerned of course for my finances, imagine some entity wants ETH 2.0 to fail, are you fully prepared for that. Please watch Cyber Polygon 2021, they warn that all IT systems may be breached. ALL, its no joke they are seriously concerned!

**zkdid** 00:29
Yes I asked my host if they were insured and they said no, they have $2B assets and no insurance, can you belive that, its madness

**potuz** 00:57
I think it does prove ownership, and someone else may think it doesn't. The real problem is that someone has to set a line in "what constitutes proof of ownership" and there's no infallible way to do this,  so we settle for "I have the private key".  I do hope though that we eventually find a way to have a social manual intervention in these manners. Even though it seems theoretically impossible

**zkdid** 01:06
I can 100% prove my ownership and I can gaurantee my host knows their clients because they use email registration, and CC and Paypal payment details. Just as Coinbase and exchanges use KYC, no bad actor can prove these points. The point is, for arguments sake, if two people have the same key, then lock the node and let them go to court over it, if the host cannot identify the client, let it go to court, there is no way in a million years some Nigerian guy with a stolen key could ever prove ownership of my nodes, I have far too much evidence to prove its mine, everything is recorded digitally. Potuz, youve been very kind and understanding and given me hope via DM as have my host, I pray EF takes this issue seriously because it will happen over and over again, and it could damage the rep of Ethereum or worse damage the network, I wish you all a good night. ❤️

**zkdid** 01:17
The most logical way was to add some identity details to the contract, yes I admit I dont know what I am on about with Blockchain, but never in my life have a signed a contract that does not have my name and signature on it. Really sorry to go on, I am in awe of the project I really am. GN, will switch off Discord now so I dont spam the hell out of the board, I was just grateful people were still discussing my issue. Thanks everyone. ❤️

**ghosts_in_the_code** 03:33
True!

**ghosts_in_the_code** 03:34
Users can opt into smart contract wallets with social recovery. That way you don't need a universal line, each user picks their own notion of proof of ownership.

**ghosts_in_the_code** 03:38
Vitalik is in favour of social recovery wallets too, but very few actually building and experimenting with them

**ghosts_in_the_code** 03:39
<@876973674564030504> next time you can consider using a multisig or SSV if you aren't confident of custodying your own keys and would rather split ownership of the key with someone else.

**mearix** 03:51
Why not just initially allow a holder of the withdrawal key to only withdraw to the address that made the deposit, for a limited time? Say a week or something like that. Then open up withdrawals to any address.

**sky.cactus** 04:12
That is an interesting idea.  If your original deposit source address is compromised, but your withdraw keys are not, then you simply don't queue up until a week later.  If your withdraw keys are compromised but your deposit source address is not then you queue your withdraw right away.

**sky.cactus** 04:13
Still an open question whether it is worth the code complexity or not.  We have to be mindful that building a system that only protects one person is probably not worth the cost to the system overall due to increased complexity.

**mearix** 04:24
Yeah I am not sure how difficult it would be to implement, but it is obviously more complex. Who knows how many keys have been compromised though? It might give many stakers some peace of mind.

**ajsutton** 04:28
I think the major complication is that the beacon chain has no idea where the original deposit came from so can't verify it.  It's not included in the deposit contract records or event logs so you actually have to do a bunch of chain data analysis to work out where it came from which I suspect would require a full archive node or at least transaction trace data which isn't normally stored.

**ajsutton** 04:29
Block explorers make it look like it's easy to get this data but it actually really isn't.

**mearix** 04:30
Hmm yeah I know Zapper tracks it but I imagine they are chain data wizards

**_emptymind** 07:35
I actually quite like this idea. So it goes like this at withdrawal: 1) You initiate withdrawal 2) The withdrawal process waits x number of blocks to ensure there are no additional conflicting withdrawal requests to different addresses 3) At the end of the period if there is only one requested withdrawal address the validator is exited and funds transferred. If not the validator continues and keys are locked until a court makes a decision. The interesting bit is we build a smart contract for legal purposes and that is the only way to unlock the keys. The only difficulty then becomes defining who "the courts" are. But if that challenge could be overcome then the problem is mostly solved. I mean, what are the chances your attacker would even show up in court?

**_emptymind** 07:46
The good thing about this is it solves multiple issues. If you never had your keys compromised you are unaffected. If you did but you didn't realise then when the attacker tries to exit you send your own exit request to block it. If you try to exit to the wrong address by mistake you have a window to try again and then explain in court what happened. And devs never need to get involved in legal issues of ownership best left to the courts, who in turn would not have any mechanism to get involved unless a conflict exists.

**_emptymind** 07:52
Personally I think that any withdrawal mechanism that is designed should incorporate a grace period to listen for conflicting withdrawal requests IN CASE it is decided to do something about it. Even if it is only to identify how widespread the issue is. From a logical point of view I hate the idea that the fastest to get the message out should get the funds.

**_emptymind** 07:53
"Compromised keys" is a condition that can be tested for, even if we don't want to do anything about it.

**sky.cactus** 07:55
> until a court makes a decision
This is the part that doesn't align well with the ethos of Ethereum.

**_emptymind** 07:55
I appreciate that

**_emptymind** 07:56
We should still test for the condition

**sky.cactus** 07:56
Just adding the power for *someone* to make a decision as to who gets some money is a huge departure from the entire system's design.

**sky.cactus** 07:56
At the moment, noone anywhere in the system has that power, and this is very intentional.

**sky.cactus** 07:57
Adding code always increases complexity.  If we have no intention of actually using that code then we should avoid adding it because it increases costs to the system.

**_emptymind** 08:05
This case differs slightly because a change later when the intention arises could not retroactively test for the condition. I wonder what the code cost would be to just wait x blocks after a withdrawal request in case of other requests from the same keys. If another is received invalidate both requests? That way they could at least battle it out until someone gives up or there's a code change.

**_emptymind** 08:07
And also we would know it's happening.

**_emptymind** 08:09
And those requests are going to have a cost, attackers aren't going to want to keep paying that on risk.

**_emptymind** 08:13
It's a compromise that again doesn't affect anyone whose keys have not been compromised, (other than a short wait when they withdraw,) throws a lifeline to those whose keys have been compromised whether they knew it or not, doesn't involve third party trust and measures the scope of the issue. 🤷‍♂️ It even serves as a mechanism for cancelling a withdrawal request during the grace period if you change your mind.

**_emptymind** 08:21
"Conflicting withdrawal request during grace period invalidates both requests"

**_emptymind** 08:47
This should probably also be slashable.

**ghosts_in_the_code** 08:47
Imo simplest is burn the ETH if two conflicting requests. As you say, deters people from wanting to steal keys in the first place.

**sky.cactus** 08:48
I can easily see people accidentally burning themselves with such a feature though.

**sky.cactus** 08:48
Like you initiate a withdraw and forget, then initiate another.

**_emptymind** 08:48
Either way you have to test for the condition with a grace period

**sky.cactus** 08:49
Or you initiate a withdraw and don't understand that withdraws aren't instant so you withdraw again thinking something went wrong.

**_emptymind** 08:49
That wouldn't be a conflict

**_emptymind** 08:50
invalidating both requests rather than burning would be safer though

**ghosts_in_the_code** 08:50
Can the client warn you? "This validator has already requested withdrawal to 0xABC, your request will conflict with this one and risks burning the ETH"

**sky.cactus** 08:51
It could, but that is more code that needs to be written and tested and ensured to be robust.

**sky.cactus** 08:51
I can't speak to how *much* more code in this case, or how complex it would be given current client architecture.

**ghosts_in_the_code** 08:52
Maybe <#595721451651465227> but I'm also wondering if there's a way to do this for all addresses on ethereum. Burn seems better than race condition or PGA.

**ghosts_in_the_code** 08:53
Makes sense

**zkdid** 10:55
Dear emptymind, I am grateful that you are considering ways around this situation, this is my point, if a key was breached or stolen, the bad actor could not prove it was theirs in court, & as you say more than likely would NOT show up in court becuase they would probably go to jail once the judge realised the person was a thief, but why can EF not create an option A: where the the server side key & withdrawal key can be used together to initiate an option to block external withdrawals & make withdrawals possible only from the server side . Lee Sutton explained to me before this could create an issue with the host, but if this can only be activated with both keys, whats the issue? If the host is having difficulty identifying the rightful owner then phase B: is initiated where the node stays locked until the rightful owner is identified, this achieves multiple things, 1: gives the host and key holder a chance to work together or resolve the issue in court, 2 it gives the rightful owner a chance to get legal ownership of the node back, 3 locking the node means the network doesnt have a withdrawal making the network stronger and doesnt burn the ETH which is a bad idea anyway sorry, 4 it mitigates any resentment from investors who get robbed who most likely will initiate court cases because we could be talking serious sums of money at the point of withdrawal, & lastly 5 it protects the reputation of EF. To me it is unthinkable that EF would turn a blind eye to fraud within the POS network, especially to investors that basically helped launch POS. I truly do get the ethos behind decentralisation but there has to be logic which protects users, otherwise the system is flawed. Has anyone wondered if people would like a way to register their key ownership? if a second person tried to register the key, straight away, the user could go to step A or if the host is not willing to help, go straight to step B and lock the node? I am very grateful for all your efforts ETH Devs 😘

**zkdid** 11:01
I am ashamed to admit but I lost one server key and the wallet key. I truly am ashamed so please be kind!

**zkdid** 11:08
Burning the ETH does not resolve the problem, I don't want to remove my ETH I want to protect the network and skim, your solution is destructive and is not useful in any event, I do not mean to be rude please excuse me ❤️

**mrfwashere** 11:23
it sounded like a mechanism for withdrawal to the deposit address was feasible, but since you have lost both here i don't think you are going to accomplish more in this server

private key access meaning ownership is just fundamental to blockchains and decentralization, its awful that you lost yours and that you may lose the funds (since there is maybe a 50/50), and i think everyone here feels bad for you and are probably too polite to be firm

its just not reasonable to expect the developers to add some centralized mechanism to rescue your funds, the network is so much larger than you

**ghosts_in_the_code** 11:23
If I may be blunt ...
a) Core devs will not be creating an on-chain court in response to arguing here, that's an almost certainty. Your money is lost.
b)
> I truly do get the ethos behind decentralisation
If you did, then you wouldn't be asking for a protocol-level court. Designing this to be sufficiently decentralised and secure is much harder than you probably think it is.

**ghosts_in_the_code** 11:26
I agree it's worth innovating on - be it social recovery wallets or even new forms of consensus, but it's not going to happen overnight and certainly not from a discussion in this channel.

**zkdid** 11:38
All I am asking is give the host and the withdrawal key holder a chance to stop a bad actor, thats not asking for any on-chain court!

There will be two types of users, those who host the node and hold the validator & withdrawal key, and those who use a host who holds the validator key and a user who holds the withdrawal key, in my view, the simplist of solutions is to give those users, host & withdrawal key owner a chance to withdraw from the server side only.

I totally understand this is nt a dicsussion that can be agreed here, I am simply trying to find a solution to my problem, but I am not the only one, thats gauranteed. I do not expect an overnight solution and have huge respect for ETH Devs and the network, but what if the issue is far greater than anyone truly percieves..

Please, if you have no yet watched Cyber Polygon 2021, I implore you to do so, WEF has suggested there could be some serious issues not yet identified and have specifically stated that all technological company entities need to be aware that their systems may be breached, they were talking about Nuclear Power Stations, ISS and the like, it is a serious issue that they are very concerned about, and the security of Ethereum POS keys should be paramount becuase it is an area that could compromise the security of Ethereum network.

I do not wish to cause offence, it may seem like I am selfishly trying to find a solution to my own problems, but I am trying to find a solutin for everyone and anyone, past and future who this could happen to, it seems the consensus is the discussion needs to continue, but as you say, not here, in private, with Consensys and all the other companies creating the operating systems for the nodes, thanks for your patience with me, I only came back to this forum because my case was mentioned and I pray you guys wont leave us behind no matter how much bigger the project is than me or others. Together we are Ethereum, not alone! Peace & Love

**_emptymind** 11:42
To be clear, I am not advocating for a protocol-level court here either. I am just enjoying the discussion, learning and exploring ideas. I would be more interested in something like "Conflicting withdrawal request during grace period invalidates both requests" since it is relatively simple and doesn't seem to conflict with the general ethos.

**zkdid** 11:47
While I am in no way a coder, that was the type of idea I wrote here: https://ethresear.ch/t/preparing-withdrawals-for-compromised-validator-or-withdrawal-keys-fao-zilm/10453

I will switch off discord and try not to continue spamming yuor space, thanks to everyone for your time. x

**_emptymind** 11:48
Are there mev incentives to get your withdrawal included first here?

**nishant0** 11:48
You can try co-ordinating with the flashbots team

**_emptymind** 11:49
I don't think you are spamming the space. The discussion is relevant imo

**nishant0** 11:49
they do similar whitehat retrievals from compromised accounts

**nishant0** 11:50
where there is a 'race' between the real user and unauthorised user in order to retrieve the funds.

**zkdid** 11:56
Hi Nishant, thanks for your input, my host is very professional and these ideas have been discussed here already, it is not definitive that I will lose my funds, but I still think it would be logical to find a better solution becuase this will be recirring issue I am sure. Its very frustrating that I have invested £100,000 and am being told I cannot prove ownership of my key, could you imagine if it was a house, you lost yuor key or your bag was stolen and the response from your insurer or police was sorry mate, youve lost your house, the guy who found your key now lives there. Its a silly comparison but you get my point.

I think its great that the problem is being discussed, there is quite a bit of time to find a solution, and the space may change quite a lot by the time withdrawals are allowed. I am grateful for everyones times, I really am, even those who are being gently firm, the reality is I F'ed up, the scam was a good one because I am not that dumb, but sadly feel I am probably the stupidest on this discord chnnel hence my comment above about feeling unworthy to post here.

I bid you all a nice day and thank you for considering to ponder the situation. ❤️

**potuz** 12:48
I think this idea shouldn't be dismissed just yet: we can put the onus on proving the deposit on the caller. Perhaps the caller can provide whatever information is needed to verify the transaction and the original 20 bytes address from which it originated. Then consensus engine will just forward this directly to the execution engine to verify it before scheduling the withdrawal. If this is feasible then we can also mitigate the engineering complexity by giving it low priority and putting the onus on providing the respective PRs on the affected wallets by either directly coding or financing devs to do it.

**zkdid** 14:06
Sadly Potuz, my specfic issue, I lost the key to the node and the wallet I made the transaction from, but the ETH was originally transferred to my cold air gapped wallet from my acccount on Coinbase so I could get that verified as they use KYC. I have just sent an email to the CEO of my host, I would like to ask to what extent they have breached keys, how common or rare it is, the other problem is some may not know the keys have been breached, I dont quite understand how the CLI setup works, but does it create a log on the computer with sensitive infrmation that can be hacked?

I know I am a nobody, but in my tiny brain, I still think a way for a key holder to work with the host, where the withdrawal key holder authorises the host to block external withdrawals and then the two parties can work together stress free to either withdraw and setup a new node, or just leave the node running if there is no fear for an external threat is the best option. If I had to, I would travel to California from Europe so we both input the keys at the same time to inistiate the withdrawal, this option does not have to affect any users, only those who are uncertain if their key were breached or sure they were, it gives the key holders a chance to resolve a breach, learn from their mistakes, and with luck, continue to be part of this exciting project protecting the Ethereum base layer, the more the ETH increases in value the harder it will be for people like me to be involved in securing the network, so for a decentralised point of view, protecting the little guys does makes sense.

If my host tried to screw or blackmail me I would sue them, I just cannot see that ever happeing, my host for example has $2B value of nodes, I am sure they would never consider hurting their customers or reputation, my understanding is they are prepared to go to great lengths to protect us.

Sorry to put my awe in again, over and out.

**jacknelson** 14:07
not your keys not your coin

**jacknelson** 14:07
if you dont have a hardware wallet kept safe you might as well have burned 100k

**jacknelson** 14:08
in  the end

**jacknelson** 14:08
if you have someones words

**jacknelson** 14:08
there is no way around it

**jacknelson** 14:08
ah well

**jacknelson** 14:09
did you send the money to a wallet that you own?

**jacknelson** 14:09
do that asap

**jacknelson** 14:09
make a new wallet

**jacknelson** 14:09
like send it to coinbase or something idk

**jacknelson** 14:09
send all of it before its too late

**jacknelson** 14:09
coinbase should be safe

**jacknelson** 14:09
safe for now

**jacknelson** 14:09
did you loose any coin?

**jacknelson** 14:10
so you lost nothing

**jacknelson** 14:10
ok good

**jacknelson** 14:11
if i were you i would buy yourself a ledger nano

**jacknelson** 14:11
write down the keys on paper

**jacknelson** 14:11
and hide it

**jacknelson** 14:11
never give the keys to anyone

**jacknelson** 14:11
under any circumstance

**jacknelson** 14:11
and there you go

**jacknelson** 14:11
secure

**jacknelson** 14:11
just send all the coin there and you will be fine

**jacknelson** 14:12
oh you want to run a eth 2 node

**jacknelson** 14:12
if you cant run it yourself then it isnt for you

**jacknelson** 14:15
i mean the whole point of a withdraw key is that you use it to withdraw

**jacknelson** 14:15
no need to implement all these extra measures

**jacknelson** 14:15
seems like a waste of time and system resources

**jacknelson** 14:15
yep

**jacknelson** 14:15
the soulultion is to not give people the copy lol

**jacknelson** 14:16
no need for all of these extra measures

**jacknelson** 14:16
you loose your priv key or it gets stolen

**jacknelson** 14:16
sorry

**jacknelson** 14:16
but thats on you

**jacknelson** 14:16
no need for all of this extra crap

**jacknelson** 14:17
this
[attachment: unknown.png]

**jacknelson** 14:17
????

**jacknelson** 14:17
i am sharing my opinion

**jacknelson** 14:17
all of these extra measures you have said are useless

**jacknelson** 14:18
you were being careless

**jacknelson** 14:18
im just letting you know not to waste your time

**jacknelson** 14:18
as this is not an issue

**jacknelson** 14:18
this was an issue for you as your keys were leaked

**jacknelson** 14:18
basicly

**jacknelson** 14:18
I'm letting you know you are wasting your time lol

**jacknelson** 14:19
listen

**jacknelson** 14:19
im trying to save you time

**jacknelson** 14:20
im done arguing with you but like this is a pointless addition

**jacknelson** 14:20
most people wont fall for a scam

**jacknelson** 14:22
i mean like in the end you never truly know

**jacknelson** 14:22
but like

**joshuaisbuilding** 14:23
Guys this isn’t relevant to R&D. Create a thread at least but preferably take it to DMs 👍

**jacknelson** 14:23
yeap

**jacknelson** 14:23
i was just trying to get this guy to stop talking bout this topic

**sky.cactus** 17:19
<@102543970525011968> Please form more complete thoughts before hitting enter when chatting in here.  Every time you hit enter a large number of people get a beep/notification/red dot.  Full paragraphs are strongly preferred over many many short messages.

**ajsutton** 21:11
I don’t believe there’s any way to create a proof of which account a transaction that caused an event to be raised came from. At least not one that’s any simpler than here are all the blocks in the block chain leading up to that event.

**potuz** 21:24
But is there a way to prove there was a transaction with the given transaction data? Because we know there hasn't been invalid deposits so just a transaction with the given public validator Id should suffice

**ajsutton** 21:27
There have been invalid deposits or at least could be. And if I have your signing key then I could create a new transaction from any eth address with transaction data that is valid for that validator public key.

**potuz** 21:32
Yeah but then an attacker willing to fake this would have to make a deposit.  I mean you need to prove the receipt of a transaction that was included with a deposit to the given withdrawal credentials.  There have been double deposits, but not invalid transactions at least not last I checked.

**ajsutton** 21:34
There’s no reason the account the new transaction comes from has to have any funds. You real account wouldn’t have funds now either and you can’t verify historical balance without a full archive node or replaying the chain.

**potuz** 21:35
I don't understand, there's no way to prove that I sent a transaction for 32ETH and that that transaction didn't revert?

**ajsutton** 21:41
Hmm you might be able to create a proof from the block root down to the transaction in the block and also down to the receipt. That might be enough but I’d have to work through it. Verifying it from the beacon node is still an issue and would require quite a lot of extra code and complexity.

**potuz** 21:43
But I don't think you need to verify the deposit on the beacon chain, just the transaction on the execution side, after all you are already talking two valid signing keys

**potuz** 21:44
So you only need to verify a valid withdrawal message and a valid transaction

**ajsutton** 21:47
But you’d have to prove that the given transaction is actually the one that created the event that was the first deposit from the validator. And execution clients don’t currently have code to check that proof.

**ajsutton** 21:48
And you’re still adding complexity so that you can make a key we said wasn’t important be important so that the key we said was important is no longer important. 
If we wanted to change the rules to free up lost funds this is probably not the biggest pool of money we could be focussing on.

**potuz** 21:51
I don't think that's necessary either, just that 32ETH got accepted, the hack for this would become very involved: hacker would have to have compromised the withdrawal address and also send 32 ETH to deposit. There are a few cases that may not be covered: you lost both keys, you lost the withdrawal key and deposited only 1ETH to reserve the validator and so on. But since potencially we are talking about saving millions of dollars to someone without prejudicating anyone, I think it deserves a thought

**potuz** 21:52
Also that's not the case: the only thing that changes in importance is if you want to withdraw during the first day

**potuz** 21:52
After that is business as always

**ajsutton** 21:52
I don’t have to have 32ETH to send to generate a transaction that looks like it would have. Unless you verify the transaction was actually the one in the block you can easily be duped for free.

**potuz** 21:54
Ok so we're back to my question above: I'm under the assumption that I can provide a proof that I sent a transaction with 32ETH that didn't revert. If that's impossible then surely I'm wasting time.

**ajsutton** 21:55
I think that requires https://discord.com/channels/595666850260713488/748530848470663208/891439169514139761 but verifying that requires code that doesn’t currently exist in beacon nodes or execution engines.

**potuz** 21:56
Ah ok that's fine, all I'm saying is that the missing code is in execution

**potuz** 21:56
Not in beacon

**potuz** 21:56
You need to prove that the transaction didn't revert and that it sent 32ETH to the deposit contract to the given withdrawal credentials

**ajsutton** 21:57
I think it would actually go in the beacon node to avoid having to have new code in both.

**potuz** 21:57
I don't see how to avoid new code in execution since it involves running the proofs in the block

**ajsutton** 21:57
Only way to prove a transaction ever executed is to prove it has been included in a block. Proving the result of that requires proving the receipt is in the block with the desired outcome.

**ajsutton** 21:58
Only requires checking a merkle proof which could start from the block root in the eth1 data in beacon state (and probably should since that’s the only globally agreed eth1 block)

**ajsutton** 22:00
I guess post merge it could start from a beacon block root but that’s a faster moving target.

**ajsutton** 22:03
Also we’d have to implement this before we enabled withdrawals for anyone so it would result in everyone having to wait longer to withdraw. That’s a big ask.

**potuz** 22:35
It can be implemented at the same time with the cost that if you want to withdraw to any address that wasn't your depositing address then you need to wait some time. This time may well be just like 6 hours for all I know

**ajsutton** 22:40
It's the time to devise and implement the scheme that causes the delay, the delay/grace period once it ships isn't a big deal.

**potuz** 22:42
Oh I see, I think that's not something that I am willing to accept (in the sense not personally but that I find unacceptable for the network) that's why my first message said the onus is on the people that are mostly interested in producing the PRs and this includes having them on time

**potuz** 22:43
The merge testnets will not have any withdrawing tests, so I'd say that gives them a few months to have something credible.

**potuz** 22:43
If there's something which is reasonable by the merge I think this can be bumped to higher priority

**ajsutton** 22:46
Yes proposals that come with a full analysis, reference tests and prs for the spec and all clients always have a much better chance of being adopted. 🙂 But that's a very, very tough ask and it still requires the client core teams to spend time understanding it enough to review the proposal and PRs.

**potuz** 22:54
Agreed, but in contrast with open source typical financing, there's accounts on Reddit of people claiming to have lost hundreds of validators, so that's a big incentive and capital to have this ready (although probably even with money it's hard to find capable people in the area?)

**ajsutton** 23:40
It would take a lot of dedication and probably some reasonable technical knowledge to even be able to hire people capable but putting up a couple of gitcoin bounties could work.


### 2021-10-11

**zkdid** 10:03
Guys, I sent a 14 page paper to Ethereum bug bounty as that was what you advised me <@!340345049063882753>  but the reply I just got was "Thank you for your submission. However, this is not within the scope of the bounty-rules at https://bounty.ethereum.org/." I was not after a bounty as I mentioned on twitter!

What do you want me to do with the paper, I want to help the network not cause it problems and thought the paper was better off being kept confidential at some kind of security level until you guys have discussed it and decided what you want to do with the info.

**sky.cactus** 10:12
My *personal* philosophy is that once you have tried responsible disclosure via bug bounty program, and the bug bounty program doesn't say "we were already aware of the issue and are working on a solution" or "thank you for the report, we will investigate further and get back to you" then you have kept up your end of the responsible disclosure side and it is appropriate to post publicly (e.g., ethmagicians).

**sky.cactus** 10:13
I'm not sure everyone here agrees, but that is what I would do.

**sky.cactus** 10:13
If you wanted you could do one reply to the email letting them know you'll be going public with the report in a week.

**zkdid** 12:10
I don't want to go public because I have taken legal advice from on of the UK's best legal chambers, plus I have my own personal details in the paper and I am pretty sure you guys would prefer it was kept private, maybe they dont want to have anything to do with whats in the paper? I will wait to see what other Devs say, thanks for your advice  though <@!301186049323958275> it is greatly appreciated! The paper explains clearly my intentions are to help protect the network! Its my priority, do any of you guys get access to the bug bounty disclosures, I emailed saying who to send it to, not yet had a reply, also sent a tweet to <@!340345049063882753>  <@!552133098075193354> <@!273808422753796097> and @blockgeekdima however it has only been 3 hours & not had a reply yet, I will continue to wait to see what you guys think, I dont have a clue who's reading the bug bounty emails, I only emailed it their because I thought it was more secure than public disclosure 🙏

**zkdid** 12:25
btw I did also send it to security@ethereum.org

**pietjepuk** 16:01
Generally, possible attack vectors and the like are just posted on ethresear.ch no?

**pietjepuk** 16:05
( https://ethresear.ch/t/a-balancing-attack-on-gasper-the-current-candidate-for-eth2s-beacon-chain/8079 , https://ethresear.ch/t/attacking-gasper-without-adversarial-network-delay/10187 , https://ethresear.ch/t/cheons-attack-and-its-effect-on-the-security-of-big-trusted-setups/6692 , https://ethresear.ch/t/fictional-rollup-attack/8549 , https://ethresear.ch/t/nearly-zero-cost-attack-scenario-on-optimistic-rollup/6336 , to name a few )

**sky.cactus** 16:36
If it is something exploitable it is good practice to responsibly disclose first.

**zkdid** 17:39
its could be exploitable and may have been already, but sadly there are some legal issues intertwined and thats why I would rather discuss it with high level devs privately, someone has received the paper, if they want me to post it publicly they should say so, maybe they dont want to respond because of the legal implications, all I want to do is protect the network, and the paper explained that, maybe they think I am chatting shit, maybe I am, but my Barrister said he was pretty sure he knew the law, all I want to do is find a solution, I dont know, maybe I sent it to the wrong place, why did they send me such a one liner to a 14 page paper backed up by one of the UK's leading Tax & Financial chambers. The chambers I used advise the British government, they know the law. All I want to do is help, but I understand it could be perceived another way, I have a priority to protect the network as I am a validator, I realise the guys have been busy with the merge tests so lets wait and see if anyone can respond who read the paper, they have my email?

**ajsutton** 21:08
I've said before but I'll reiterate here, I am not the right person to report security vulnerabilities in Ethereum to. For security vulnerabilities in Teku the process is described at https://github.com/ConsenSys/teku/blob/master/SECURITY.md (I get those reports but so do some actual security researchers who work with us who can much better work through all the details).  For Ethereum-wide things it tends to quickly get into crypto-economics which requires quite specialised skills to evaluate well and that's not my forte.
security@ethereum.org is a good place to report it. I'd give that a couple of weeks and if you don't hear back post publicly. I would be surprised if British lawyers were well equipped to reason about crypto-economic security and British law doesn't affect the security of Ethereum (it may have implications for people using Ethereum if they're under British law but that's not the same thing).

**zkdid** 21:44
Adrian I did and they said "Thank you for your submission. However, this is not within the scope of the bounty-rules at https://bounty.ethereum.org/." but the point is the reply was sent to me via the email security@ethereum.org I then asked who to send it to and they didnt reply, you would have to read my paper to understand what my Barrister has said, he's not talking about code, he's talking about legalities, do you want me to email you the paper?

**zkdid** 21:46
I am not after a bounty, I am after solutions to the problems that seem to be getting uncovered as we discuss more here, there has been some things said which, well, best bet is you read my paper, who read it and decided it was not worth forwarding or at the least giving me a contact to go to? I am trying to help, otherwise I would just post it publicly, but I dont think that will help EF, and as you know we're talking about security in a public domain, its not secure?

**zkdid** 21:48
DM me your email, if you wish, its a word document, PLEASE understand its intended to help not cause problems, I went to my barrister because some things here were said that I needed to confirm

**potuz** 21:53
I'm pretty sure this is off topic sadly

**djrtwo** 21:53
<@!876973674564030504> This is off topic for this channel. The reply sent by the bounty program says clearly that it is not within the scope of the bug bounty program. That means that it did not meet their requirements of it being a security threat to L1 Ethereum. Thus it is up to you to decide what to do with your report

**zkdid** 21:53
its not <@755590043632140352> I promise you

**zkdid** 22:01
I am lost for words, the bug bounty sent it back because they didn't like what they read, and sadly you wont either, because its an uncomfortable truth, but I am honestly trying to help and it is concerning withdrawals and stolen keys, and contracts, how is that off topic? You know I am invested into POS why would I want to do anything other than protect YOU and the network?

**djrtwo** 22:02
<@!876973674564030504> Again, this is off-topic. Please either disclose your report in an appropriate forum or not, but we will not continue to discuss a not-yet-public report here

**zkdid** 22:03
please can some one DM me then you make up your mind, I will not disclose this publicly, its not good

**zkdid** 22:03
I am guessing Adrian is the man to send it to?

**djrtwo** 22:04
You can send it to whomever you think appropriate, but we are now finished tlaking about it here

**djrtwo** 22:04
I will delete any further messages as it is off topic

**zkdid** 22:04
Ok Adrian I will DM you sorry


### 2021-11-06

**emile8096** 17:48
Can someone point me to the place I can read up on where the current thinking stands on withdrawals?  TIA!

**potuz** 20:43
Take a look at this and references therein <https://hackmd.io/@zilm/withdrawal-spec>

**emile8096** 22:06
Thanks. 👍


### 2021-11-20

**kengoh5961** 19:09
Is this true? And is there any place I can read more about this feature? https://trent.mirror.xyz/82eyq_NXZzzqFmCNXiKJgSdayf6omCW7BgDQIneyPoA
“Fourth, ETH priority fees that currently go to miners will instead go to a validator-controlled address on the execution layer. This means the ETH is immediately liquid. Given that full withdrawals of staked ETH will only go live in the Shanghai upgrade later next year, this is a significant improvement for validators with locked-up capital.”

**potuz** 19:34
I can't speak for <@420951281910284289> in that post, the first part is certainly true: tips will go to validators and you can experience that right now in the merge testnets in <#892088344438255616> . The second part is not clear to me. There are a number of EIPs that seen to be agreed upon and that are expected to be in Shanghai. I haven't seen any commitments for withrawals though

**trent_vanepps** 21:29
yes, validators will get tips that currently go to miners before withdrawals are enabled


### 2021-11-21

**kengoh5961** 05:36
Sorry, I should have been more clear about my question. Base on how I understand it. Right after the merge, tips that validators receive can be sent to a wallet and be moveable by the validators before the Shanghai update?

**pietjepuk** 09:09
Yes. And not "can be", it's "have to be". Tips stay on the EL.

**trent_vanepps** 18:50
yes, this is correct


### 2021-11-22

**yorickdowne** 11:26
I guess that's semantics. ~~Tips~~Priority fees have to be sent to an eth address; they can be sent to a wallet (EOA) or a contract.

**kengoh5961** 19:45
Can you please point me to any docs/info about how this process will be implemented.

**trent_vanepps** 19:54
how each validator sets it up is client specific and likely not even built atm. it will be set by the node operator at startup and then passed to the EL via the engine API, see link here:

disclaimer, this is all still early

https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#payloadattributesv1


### 2021-12-02

**potuz** 00:33
<@291925846556540928> since you're already opening issues and PRs for withrawals. I wonder what are your thoughts about transfers, or even automatic transfers on epoch processing of validator excess? I worry that forking with withrawals without something like this will make a poor UX because of pool validator rotation. We should have at the very least 100 000 exits right away

**djrtwo** 00:36
See the related tracking issue 

I think we need three features and one is partial withdrawals (i think this is best placed as an option for proposers but can be debated)

**potuz** 00:37
No what I mean is different

**potuz** 00:37
I mean completely cl-cl

**djrtwo** 00:39
What do transfers beyond 32 eth buy us? Beyond partial withdrawals

A transfer market and related fee market brings in a lot of complexity that my intuition is we can side step with appropriate partial withdrawals

**jgm** 00:39
If we have partial withdrawals I don't see the need for inter-CL transfers any more.

**potuz** 00:41
I don't see any complexity nor engineering problem in simply assigning your earnings to another validator. This is automatic compounding for pools without clogging the network with withrawals

**jgm** 00:41
(When these were first mooted there was no exit to EL outside of a full withdrawal, which would be a painful process.  But transferring to another CL validator is also a painful process from the user perspective, and worth avoiding if possible.)

**potuz** 00:41
And also allowing small stakers to sell their earnings without waiting months for a proposal

**jgm** 00:43
If inter-CL transfers were possible it would still be a pain.  A new validator would need to be pre-created, so would need at least 1 Ether to start with.  Then there would need to be monitoring of the flow of funds from existing validators to the new validator to hit but not exceed 32 Ether, so some sort of co-ordination effort.  Seems like a lot of effort if we can fix the problem by just having some withdrawal receipts passed back to the EL.

**jgm** 00:44
Having some sort of explicit "transfer" operation would potentially clog up the CL.  We want to keep the beacon chain as light as we can, without additional operations if possible.

**potuz** 00:44
Why these checks? You do not need nor care if the new validator has more than 32

**potuz** 00:45
And I'm not talking about complicated transfer mechanisms. A single message only once you can change your target

**jgm** 00:45
If the purpose of transfers is to allow compounding, then you do care as when you have one validator at 32 Ether you'd want to move on to the next.

**potuz** 00:45
The new validator will also use this system and transfer it's excess

**potuz** 00:46
From the beacon chain this is a very light operation and doesn't require extra processing at epoch transition

**jgm** 00:46
You also have the issue of how to authorize where the funds go.  An `0x01` address is simple and clear, other systems may not.

**potuz** 00:47
This is a message signed by the withdrawal key with the pubkey of the new target

**ajsutton** 00:47
Following a chain of these delegations is a potential DoS vector, or at least expensive.

**potuz** 00:47
How?

**jgm** 00:48
(You could make it a loop)

**ajsutton** 00:48
Setting up a loop would be a fun way to start.  But even if we explicitly check for that you can make quite a long chain we have to follow on every balance change.

**ajsutton** 00:48
And it costs you nothing because you're just delegating between your own validators.

**potuz** 00:48
This can be trivially dealt with

**ajsutton** 00:49
But this simple change is now starting to "trivially" deal with quite a lot of stuff.

**potuz** 00:49
And you leave the validators with recess

**potuz** 00:49
Ok, I think the easy thing will be to open an actual PR and see pros and cons

**potuz** 00:50
I claim this is not hard and the benefits are non trivial

**jgm** 00:50
I don't think that there is anything that we could build on the CL that we couldn't do just as easily with existing mechanisms on the EL.  And I don't see a benefit to trying to do so on the CL as it involves new operations and additional complexity.

**potuz** 00:53
Well, if there's zero churn on partial withrawals and you can trigger them by a message I'd agree. But currently a single staker that wants to take out it's earnings would have to wait months or the churn. I suppose everyone here is working under the assumption that that churn won't be large if there are partial withrawals

**jgm** 00:54
I think it's more a case that churn is irrelevant for partial withdrawals.  If you want to skim off rewards then it has 0 impact on the validator's state.

**potuz** 00:55
I understand this, but the mechanism proposed is to wait months for a proposal

**potuz** 00:55
So if you're holding one key you would probably be better off exiting

**jgm** 00:56
Probably not, when you include gas fees and the like to move funds around on the EL and submit a new validator.

**potuz** 00:56
But then again, so will pools that have now thousands of validators that can be converted 10-1 into another immediately

**jgm** 00:57
If everyone does it, it won't be immediate and it will also involve losing rewards whilst waiting in the return queue.  I suspect that most would go for an understanding that partial withdrawals, even if it's once every few months, is a better way of doing things than working through the exit and activation queues.

**potuz** 00:58
This will be an economical decision and your point is that the churn will be so bad that it may be better to wait months to take away the excess. This is the very definition of a poor UX

**jgm** 00:59
(An alternative option would be some sort of accounting super-epoch, where withdrawal receipts for all validators with >32ETH and a suitable 0x01 address were created.  Perhaps every month or so.)

**jgm** 01:01
I don't think that the beacon chain has responsiveness as one of its major goals.  I'd prefer the proposed system over additional on-chain operations, purely from the technical standpoint of having to create, manage and store them.  Less complexity on the beacon chain should be an overriding factor, given the trust that will be placed in it.

**potuz** 01:06
Ok so it will be a fun exercise but I'll open a PR to see technical arguments against it. The loops and chains are just as simple as allowing delegates only for higher validator index. The issue of the deposits are irrelevant as validators become active when they reach 32ETH. And the accounting is performed anyway per epoch. It adds just a uint64 on each validator structure, a space on blocks for the messages and one extra function with signature verification on block processing. It should take me just a few weeks.

**jgm** 01:11
i don't see any technical arguments *for* it, though, outside of validators being able to move their funds around more often.  The beacon chain stopped being a chain with transfers and the like a while back, and I don't see the benefit of attempting to bring that back in when we have the EL that was built for it.

(what happens if one of the validators you delegate to exits?  Can a validator ever change its delegation, and if so what happens to the upstream delegations to it?  It's these types of maintenance operations that will add complexity and pain.)

**jgm** 01:11
But yeah, throw the PR up and we can discuss it there.


### 2021-12-06

**potuz** 15:25
Hi, I'm trying to sell <https://github.com/ethereum/consensus-specs/pull/2763> or gauge interest. I wonder if I could get a review of someone involved with pools? Perhaps <@784446040073175040> or <@636289909359116290> ? Some of the things that should benefit pools besides quick and cheaply compounding would be to be able to buy or gather trustlessly earnings from a validator that the pool runs but doesn't have the withrawal keys for example.

**jcrtp** 15:40
I think for large node operators (with a large number of validators), this option is attractive because it's essentially letting you "batch withdraw" in a sense, if that's what you want to do. For smaller node operators, I do have some questions though

**jcrtp** 15:40
For reference, we have 322 nodes with a single validator and 57 with 2 validators right now - regarding this point:

> Validators can trustlesly sell their excess earnings, providing liquidity for small stakers without requiring them to either wait possibly months nor withdraw their stake. Thus this could in principle be a decentralizing force.

Walk me through what you had in mind for those users?

**potuz** 15:45
Well, the simplest situation is someone that holds a withdrawal key and does not run the node (like in a few pools) and wants to sell the future earnings of his validator, he can just delegate the validator to another pool managed validator. This can probably be setup with a contract in the EL after BLOCKHASH is available: you delegate your validator to a contract managed one, and that contract provides liquidity in the EL immediately. So you can continuously extract earnings without withrawing your validator.

**jcrtp** 15:46
We have kind of the reverse situation - our setup is all `0x01` based so there isn't really a withdrawal key, just a validator key and that's what those small node operators have

**chris2_2_2** 15:46
of course this is a common sense proposal to improve things. Some pools probably will use a liquidity pool to do so without this proposal.

**chris2_2_2** 15:47
Not currently running an eth2 pool though

**jcrtp** 15:47
I should also mention that we don't really have liquidity in the EL to provide, which is why I'm asking about this

**potuz** 15:48
I haven't implemented `0x01` yet cause this will depend on how it's done in the final Withdrawal spec. But if your node operators don't have the private key for the `0x01`address, then they won't be able to delegate. Whomever holds the private key will be able to delegate that validator

**jcrtp** 15:48
It all pretty much immediately gets vaccumed up by node operators in the queue and put to work on Beacon

**jcrtp** 15:48
The `0x01` address in our case is a unique smart contract on the EL per validator

**jcrtp** 15:48
It doesn't have a private key

**chris2_2_2** 15:49
The whole lineup mechanism is going to be pretty unpopular, and yes people who staked at 400 will likely be withdrawing asap at 4000. Definitely worried about collapsing eth prices. Especially as issuance will collapse after the merge likely leading to skyrocketing prices due to the shortage which will cause massive pressure once withdrawals are opened.

**jcrtp** 15:49
I mean it does, but we don't know what it is haha

**potuz** 15:49
yeah but this process should become much cheaper if you do not need to withdraw your validators and deposit again.

**jcrtp** 15:49
Oh yes, I'm just thinking about how it would work trustlessly in our situation

**jcrtp** 15:51
I'm a bit out of the loop - why are transfers / partial withdrawals done per-proposal rather than per-attestation like exit messages? Spam prevention?

**potuz** 15:51
yeah in that situation I do not know how and if this will be useful, I'll have to check how is that withdrawals are implemented. But if its only to exit and automatically withdraw, without any other option to trigger the withdrawal, proably this is useless for you.

**jcrtp** 15:52
Probably, we'd need some way of doing it with either the validator key or via a TX from the `0x01` contract address

**jcrtp** 15:53
And we'd need some kind of ETH reserve on the EL

**jgm** 15:55
Wait, are prices going to skyrocket or collapse? 🙂

Bear in mind that the exit queue means that you're going to be exiting no more than 35K Ether per day (and that's being generous), which doesn't seem like it's going to be enough to create a significant dent in the price.  Note that miners are currently issued around 12K per day, and that's new issuance rather than movement of existing funds (which is what the majority of returns from exited validators will be).

**chris2_2_2** 15:57
issuance and supply will collapse post merge as little issuance plus no withdrawals

**chris2_2_2** 15:57
once withdrawals are allowed depending on how much can be taken daily you'll have a huge difference in eth for sale on exchanges

**jgm** 15:59
According to coinmarketcap daily volume for ETH is around 6MM, not sure that an additional ~20K per day will have a massive impact.  But I'll shut up about it now, because I don't pay enough attention to the markets to have a better view.

**potuz** 16:33
I tend to agree with Jim about exit volume being minor compared to current trading volume, but I know zero about market, from the point of view of the protocol I am more worried about the user experience and network congestion because of validator rotation, than about price.

**jcrtp** 16:49
On a related note, do you know what the state of the `0x01` withdrawal specs is right now?

**potuz** 16:51
<https://github.com/ethereum/consensus-specs/pull/2759>

**jcrtp** 16:52
Thank you!

**potuz** 16:53
Take a look at the tracking issue there

**jcrtp** 16:59
Yea there's a lot we can contribute, I'm sure

**jcrtp** 17:00
I don't expect it to be very busy this month because of holidays and vacations, but I'll do what I can


### 2021-12-07

**sky.cactus** 05:49
Note: I haven't thought *at all* about this problem.  Has anyone brought up the idea of withdraws going to an L2 instead of L1?

**sky.cactus** 05:49
I guess one could argue that the beacon chain *is* an L2 of sorts in that regard.

**sky.cactus** 05:50
I guess what is bumping around in my head is the idea that you would have a payment network L2 (zkRollup of some kind) that sits between L1 and Beacon Chain.

**sky.cactus** 05:51
So people can withdraw and deposit into that ETH payment network L2 before moving it over to Beacon or back to L1.  This would allow consolidation and/or distribution to happen on that L2 without clogging up L1, and has potential to allow for utilizing that L2 as a payment network for other things so the ETH can usefully stay within it.

**ajsutton** 05:57
I’d say that core protocol operations like this should stay on eth1 - otherwise the L2 becomes critical to the functioning of the chain and the ability for L2s to compete and innovate is hampered.

**sky.cactus** 06:01
This would be a very special purpose L2, not a general purpose L2, so I think that there would still be a ton of room for competition.

**sky.cactus** 06:02
I'm thinking of something like https://ethresear.ch/t/springrollup-a-zk-rollup-that-allows-a-sender-to-batch-an-unlimited-number-of-transfers-with-only-6-bytes-of-calldata-per-batch/ which essentially allows for ETH transfers only (no contract logic, no ERC20 support, etc.).

**ajsutton** 06:03
Seems like a lot of complexity to add both for the protocol and for users who then almost certainly wouldn’t want their funds on a specialised L2 anyway.

**sky.cactus** 06:03
(not exactly that design, as it depends on a privileged sequencer, but the rest of the concepts I think are reasonable)

**sky.cactus** 06:04
It allows for consolidation without going all the way back to L1.  And it *can* be used as a low-cost payment system (e.g., transfers to/from CEXs or physical goods/services merchants).

**ajsutton** 06:04
I guess the key question is how common withdrawals will wind up being. If they’re a significant amount of traffic it may be worth it but hopefully it’s a small amount and there’s no real advantage.

**sky.cactus** 06:05
So I think it would be "useful enough" that there is value in having it, but not so useful that there isn't room for competition from other rollup solutions.

**sky.cactus** 06:05
I feel like profit aggregation is likely to be fairly common?  Maybe I'm overestimating though?

**sky.cactus** 06:08
If my math is correct, there are around 40 new validators worth of ETH minted every day.  In the absolutely most pathological case where all 266,427 validators are compounding profits into new validators every day, that is 266,000 withdraws and 40 deposits each day.  Of course, reality is *far* different from that pathological case.  Do we have any guesses on how many individual validating actors there are?

**sky.cactus** 06:08
Or perhaps more interestingly, do we have ideas on how big the biggest actors are in terms of number of validators?

**sky.cactus** 06:09
If a single actor has ~6700 validators under their control they could compound daily into a new validator.  So that would be 6700 withdraws + 1 deposit per day just for compounding purposes.

**ajsutton** 06:11
I think the more important question is how we do withdrawals. If you can only add a withdrawal to the block you create then you have at most one withdrawal per block and it’s an insignificant amount of the transaction space. 
If you can fit arbitrary withdrawals into a block (ie they’re just some kind of special transaction) then potentially it could start taking up too much space.

**sky.cactus** 06:11
Thinking more on this, I think the answer to the question of "how common withdrawals will wind up being" is a function of "how expensive are withdraws and deposits".  If they are to L1, then they will be very expensive and thus less common than if they are to an L2.

**sky.cactus** 06:12
Only withdrawing for blocks you create is rough from a UX standpoint, and I worry may push people even more toward pooling (pooling gives liquidity).

**sky.cactus** 06:13
If my math is right, that comes out to a ~50% chance each month that you can withdraw at a *random time during the month* (assuming you only have one validator).  75% chance you'll be able to withdraw once randomly within 2 months, 87.5% within 3 months, etc.

**jcrtp** 07:32
My suspicion is how frequent they are is largely a function of how accessible they are

**jcrtp** 07:33
The easier you make it to pull rewards out regularly, the more frequent they'll be pulled

**jcrtp** 07:37
I agree with all of these points

**jcrtp** 07:44
One thought based on this point from #2759: 
> A 0x00 -> 0x01 change-of-credentials operation is required to trigger a withdrawal for existing 0x00 validators (new operation to come in subsequent PR)

If withdrawals require migrating to `0x01`, then one option could be a "reverse deposit" where there's another contract on the EL, like the deposit contract, where you can send "withdrawal requests" from whatever address is stored in the `0x01` credentials

**jcrtp** 07:52
Perhaps they could be batched up the same way deposits are after the follow distance has passed, and distributed all at once to prevent congestion

**jgm** 09:00
I suggested an "accounting super-epoch", where (e.g.) every 1024 epochs *all* Ether over 32 was transferred.  Avoids the overhead of user transactions, avoids the randomness of transfers on a per-proposer basis.

If that would be too much of a spike, then perhaps every epoch of the super epoch all `validator index%1024 == super epoch offset` could be transferred.  Every validator would know when they would expect their excess funds to be made available, and the beacon node workload would be pretty much constant.

**m.kalinin** 11:15
Note that withdrawal consists of two operations: 1) burn ETH on CL side be deducting from CL account and issue a receipt, this is specified in the PR 2) burn receipt on EL side and issue ETH that is added to EL account

(2) should be handled inside of privileged code by utilizing privileged EVM operation and doing basic checks of the receipt. And this should be handled by L1. One of the solutions is to have a privileged contract or a precompile that tracks wasted receipts and issues ETH by sending the corresponding transaction to it. Tx call data may include receipt and a proof linking the receipt to the beacon block/state root, contract/precompile verifies that the receipt is valid and hasn't been wasted and then issues ETH.

**m.kalinin** 11:17
I am thinking about the case when say you have 10 validators and wanna batch partial withdrawals to reduce operational costs. Probably this contract/precompile should accept multiple receipts at a time

**jgm** 11:30
Would it be possible for receipts to be automatically acted upon/burned as part of the execution layer block transition?  Given the burning of receipts will be deterministic (_i.e._ to an execution address already defined in the receipt) why require a transaction to trigger them?

**m.kalinin** 13:09
Transaction allows for additional logic to be triggered. For instance, withdrawn ETH may be issued on the pool account which is a smart contract and then split between pool operator (fee) and user.

**jgm** 13:14
True, but it doesn't have to be triggered individually with every receipt (and will not be required for every receipt as many recipients will be EOAs).

Given that anyone that is doing this is likely to already require such functionality to be in place for splitting transaction rewards, and as such is going to have a function in their smart contract to divide the balance in some way, it seems like the chain doing the same thing for both tx fees and consensus layer rewards is a simpler and less surprising way to go.

**m.kalinin** 13:24
It could be as follows. Burn a receipt + Issue ETH by adding the amount to the account, then user claims own funds from pool's contract. The question is how EL becomes aware about the receipt. Is this gonna be a separate operation in addition to transactions on EL?

**m.kalinin** 13:30
We need a transaction for receipt to cross the layers boundary. Introducing another type of operation on EL for this only purpose seems superfluous.

**jgm** 13:33
We're passing back some sort of data from the CL to the EL (a root or other rollup of receipts; sounds like it isn't yet finalized) which I assume would end up as part of the execution payload.  If the EL processes them as part of the block transition that would seem to be a least-effort approach; there needs to be code to process the root/rollup regardless, but this wouldn't require any additional logic in the EVM (whereas anything that was triggered by a transaction would).

**m.kalinin** 13:41
This is a new operation and it requires additional logic in the EL clients, probably the complexity of implementing privileged/precompile contract is higher than implementing withdrawal operation on EL side. Processing cost of this operation is basically verifying the receipt (the proof linking it to the beacon block/state root and that it hasn't been wasted), updating the bitfield with receipt indexes and accessing account tree in order to increase the balance. But this scheme loses information about what validator has been withdrawn which might be important for rewards distribution to be done in a trustless way.

**jgm** 13:45
The original design brief for a `0x01` address was for nothing more than it being capable of receiving Ether.  If there is now a contract call required to claim the Ether then if anyone already deployed a contract it may render their rewards unobtainable.

**jgm** 13:46
(And using tx rewards as a comparator there is already no information about the validator that generates them, so rewards distribution would have to be handled in a different manner.)

**m.kalinin** 13:46
You don't have to claim your funds via transaction from your withdrawal address. It could be done from any address, but the issuance will happen only to the withdrawal one

**jgm** 13:47
Aren't we back to the same thing, then?  If a "claim rewards" transaction is totally deterministic why are we forcing users to generate transactions to do so, rather than just incrementing the (already known) address balances?

**jcrtp** 13:47
For what it's worth, this is how we designed our 0x01 contracts - they just assume the ETH will show up, and the user will call a function on them to do the splitting and distribution manually when they're ready

**jgm** 13:48
(If we care about provenance then a transaction can look them up after the fact.)

**m.kalinin** 13:55
It depends on what data you put into receipt. There could be a validator index in it. And I agree, there are definitely trade offs. Complexity of adding another operation to EL + CL feeding these operations into a block + Potentially additional logic on top of claiming the receipt **vs** Complexity of implementing a contract that issues ETH + claim costs (tx fees) + UX.

Doing this in automatic fashion allows for pruning the receipts tree and use index instead of bitfield on EL side as well. Cause in the contract scheme, the bitfield can't be pruned for sure as claiming is non-deterministic.

**jgm** 14:01
A smart contract that has access to the beacon root can always be given a proof that validator _x_ withdrew to address _y_ at epoch _z_.  So if a smart contract wants to do something clever with some of the Ether it has received it is still capable of doing so, even if it has no knowledge of the receipt at all.

(It may be that the proof is relatively expensive, but I suspect that for the majority of cases: solo stakers will receive funds directly, custodial pools will have control of the withdrawal address, non-custodial pools will have their users control the withdrawal address; it seems that the only question is really for decentralized pools, and from what <@!784446040073175040> says above they already have a splitting smart contract in place so will handle it themselves.)

Just seems that we're creating additional work for no gain by requiring user-initiated transactions to trigger a deterministic process, both for users themselves but also for the EL.

**potuz** 14:10
Well, in part that's a reason for my PR, making it cheap to compound without the need to do any withrawal. This should also make it cheaper to do general withrawals or at least not queue

**jcrtp** 14:25
> from what <@!784446040073175040> says above they already have a splitting smart contract in place so will handle it themselves.

Yep, as long as the ETH gets put into whatever the validator's `0x01` address is, we can take it from there

**jcrtp** 14:26
I'll offer that your super-epoch idea (validators with `0x01` just get their balance above 32 ETH sent automatically to the `0x01` address every 1024 epochs) is obviously awesome from a UX perspective

**jcrtp** 14:27
The Beacon balance is essentially just a buffer for a few days in that case

**jcrtp** 14:28
Off the top of my head, once possible concern if you do this is slashing - it means there's less available to be slashed, though slashing over 32 ETH is pretty hard to do

**potuz** 14:29
And also in this situation #2763 helps, you just delegate 9 of your 10 validators and withraw the tenth

**jgm** 14:30
If we're slashing over 32 Ether per validator we have bigger things to worry about!

**jcrtp** 14:30
Hahaha

**jcrtp** 14:31
Do you have the super-epoch proposal written up anywhere?

**jcrtp** 14:31
I've been out of the loop for a while and I'm just getting back into the swing of things

**jgm** 14:57
No, the withdrawal stuff is still quite nascent.  I'll perhaps make a note in to the withdrawal issue tracker.

**jcrtp** 14:58
Happy to +1 it and help flesh it out

**jcrtp** 14:59
A quick poll of our community suggests that it's a popular plan


### 2021-12-08

**m.kalinin** 09:37
Right. But if we follow the new EL operation path as we have recently discussed then batching doesn't save any costs.

**m.kalinin** 09:58
<@!144468805697929216> I keep thinking on the new operation. It could be as follows:
* There is a ring buffer with withdrawal receipts in the beacon state. The speed of withdrawal processing should be greater or equal to the re-writing speed of the buffer
* CL generates a list of `Withdrawal(receipt: WithdrawalReceipt, proof: MerkleProof)` operations and adds them into execution payload
* CL adds previous beacon block/state root to the payload which has a lot of use cases beyond withdrawals
* CL increases the `withdrawal_index` in the state and verifies that withdrawal operations in the payload are valid with respect to the order of unspent receipts in a similar vein to `deposit_index` functionality
* CL adds a `latest_withdrawal_index` with the proof linked to the previous beacon block/state root to the payload alongside withdrawal operations
* EL runs over the list of withdrawals, verifies the proof for each withdrawal receipt and that receipts haven't been spent yet, then adjusts account balances accordingly. EL doesn't need to keep the state with spent receipts -- this is done by proving `latest_withdrawal_index` and verifying receipts against it

Proofs is needed as we want to make this scheme future compatible with CL/EL separation. Otherwise, the scheme could look even more simple. The size of the buffer could be adjusted over time.

**jgm** 13:13
Initial thoughts at https://github.com/ethereum/consensus-specs/pull/2759#issuecomment-988803796

**jgm** 13:24
Still thinking through this, but it looks good.  Some comments:
  - having the state root available on the execution layer is highly useful, and although I know the merge is minimal I think it's a great shame it didn't make it in to the first cut.  I'd love to see this turn up on the EL (and be made available through an opcode) in one of the clean-up forks
  - I'm wondering what is in the withdrawal receipt, and if we can get away without it.  Assuming we have the state root available, would adding a couple of fields like `LAST_SKIM_EPOCH` and `LAST_SKIM_GWEI` to the Validator definition be enough, and also avoid the concerns about sizing the ring buffer appropriately?
  - regarding verifying that the receipt hasn't been spent yet: if the validity of the execution payload depends on all receipts being spent during block processing then this wouldn't be necessary (although this may be more an optimization than a simplification)
  - do we need to make this compatible with CL/EL separation today, or have this plan available for deployment if/when separation occurs and use the simplified version for now (I assume that there is a list of things we may need to do for CL/EL separation, and so making a subsection of the chain capable of separation without all of it being so capable is additional complexity now without any real benefit)?


### 2021-12-10

**pietjepuk** 08:34
The question has come up a few times, but since there's now actually active work being done on implementing withdrawals I'll bring it up again.

The overall purpose is that those who have lost sole-ownership of their mnemonic (with 0x00 withdrawal credentials) can "win" a withdrawal request by requesting a withdrawal to the original deposit address. With that in mind:
- As far as the 0x00 -> 0x01 transition goes, what happens if there are multiple competing 0x00 -> 0x01 messages? 
- Is it at all possible for the the CL client to query the EL client for deposit addresses? And then to prefer a competing 0x00 -> 0x01 message that has a matching deposit?

Related questions:
- Is there any order in which these 0x00 -> 0x01 messages should be processed?
- If the "attacker" has many validators and happens to be a proposer early after the fork, is there any way to force them to _not_ ignore ignore all but their own competing message?
- What should a CL client do if there are multiple deposits from multiple addresses?

Mostly just trying to provoke some discussion on this, so feel free to ignore most questions 😅

**m.kalinin** 08:59
> I'm wondering what is in the withdrawal receipt, and if we can get away without it.
Getting away without it requires tight coupling of payload processing to the beacon block processing that the payload is enveloped by. The future compatibility to CL/EL separation would be the main concern here. If we do this tight coupling today it will be almost infeasible to undo this in the future once we really need it. If we see a huge overhead in implementing a particular communication between the layers in asynchronous way, this concern may be re-considered.

> would adding a couple of fields like LAST_SKIM_EPOCH and LAST_SKIM_GWEI to the Validator definition be enough
Full withdrawals will also rely on receipts as a mechanism of moving funds to execution layer account. I do think that skimming should share the EL mechanics with full withdrawals.

**jgm** 09:31
I agree that sharing the same mechanics makes sense.  But couldn't we still rely on the validator definition to do this, given that it would have `WITHDRAWN_EPOCH == current_epoch` as a trigger for the withdrawal (assuming that we have one slot per epoch where withdrawals are processed; if not a `WITHDRAWN_SLOT` may be better)?

Regarding coupling, though, I hear you.  I think the general question is probably more: how realistic is it to worry about CL/EL separation in this particular case, when the EL will be totally driven by the CL anyway come the merge?

**mearix** 17:20
I'm quite curious how this is going to be handled as well.

**jgm** 17:37
Short version:
  - the CL has no visibility in to EL transactions, so cannot use information on there to prefer one CL transaction over another
  - competing transactions will be purely on a first-come-first-serve basis.  If a node has a credentials change operation in memory for a given validator index there is no reason it would throw it out in preference for a different one

**pietjepuk** 17:40
Are these technical limitations, or just choices that are/were made?

**jgm** 17:43
The former is just how the beacon chain is built.  The latter is more of a case of there being no non-gameable way in which to prefer one valid credentials change operation over another.

(The beacon state does have a deposit root, which contains data from the deposit contract,  but that doesn't include any information on the source address of the transaction so cannot be used.)

**pietjepuk** 17:50
With merge intensifying communication between EL/CL clients, I would've assumed that it is also possible to ask the EL for a source address of the transaction emitting the deposit event. A costly set of calls maybe, but technically possible. 

> The latter is more of a case of there being no non-gameable way in which to prefer one valid credentials change operation over another.
I'm not entirely sure what you mean by "non-gameable". In the hypothetical case that the CL client knows with validator/deposit address pairs exists, it is easy to recognize which one to prefer no?

**jgm** 18:06
The latter answer was given the current state of the interactions between EL and CL.

As for being able to fetch balance changes for a given (potentially very old) transaction from the EL in a way that all CLs can verify its veracity, I can't think of a way of doing it offhand.  But even if there were, adding a requirement that all execution nodes should retain all this data on an "in case" basis would create a significant load on all validators.

By far the simplest way to proceed would be some sort of social compact, where beacon nodes have the capability to look up a local list of allowed credential change operations for a given set of validator public keys ,and reject anything that doesn't match.  If enough beacon nodes do that, and enough people agree on the contents of the list, you'd have a fair chance of being able to rescue some funds.

**pietjepuk** 18:12
> As for being able to fetch balance changes for a given (potentially very old) transaction from the EL in a way that all CLs can verify its veracity, I can't think of a way of doing it offhand.  But even if there were, adding a requirement that all execution nodes should retain all this data on an "in case" basis would create a significant load on all validators.
Yeh, it would be very costly indeed. 

> By far the simplest way to proceed would be some sort of social compact, where beacon nodes have the capability to look up a local list of allowed credential change operations for a given set of validator public keys ,and reject anything that doesn't match.  If enough beacon nodes do that, and enough people agree on the contents of the list, you'd have a fair chance of being able to rescue some funds.
Hadn't thought of that yet, indeed might be a good idea. Are you talking about a list like a publicly shared ".txt" file (or a script you can run against your local client to generate one), that you can point a CL client to?

**jgm** 18:14
Yeah, it would obviously be opt-in and there would need to be copious notes against it for each validator operator to be happy enough to run it (and it would no doubt be subject to much argument) but it would at least be possible, which I think with the current merge architecture the other option would not be.

**pietjepuk** 18:17
Sure, but I feel it's not all that unfair to put some work back in the hands of stakers that lost sole-ownership of their keys. And by work I mean 1) convincing CL client devs to implement this hypothetical "read txt file" option, and 2) convincing solo-stakers and staking pools to use the option.


### 2021-12-11

**m.kalinin** 07:20
This is reasonable question. Suppose, EL moves to a separate shard, an execution payload will contain the root of a beacon block it's built upon. Which already implies some dependency, even minimal, but it seems unavoidable. And verifying this root implies running a beacon chain node, potentially a light client node. And we might want to avoid dependencies going beyond the light client -- this sounds like a reasonable boundary for how far we want to go with tying two layers.

**m.kalinin** 07:24
Could you please point me to the forum where this kind of recovery mechanism has been proposed?

**pietjepuk** 09:29
August:
https://ethresear.ch/t/preparing-withdrawals-for-compromised-validator-or-withdrawal-keys-fao-zilm/10453

Mostly just discussions/questions around "is it possible (to save my funds)?!":

A somewhat long discussion on this server on the 24th/25th of September
https://discord.com/channels/595666850260713488/748530848470663208/890887578335707146
https://discord.com/channels/595666850260713488/748530848470663208/891170083819372604

In April over in the Ethstaker discord:
https://discord.com/channels/694822223575384095/749027200837353512/795692435492831252
and yesterday:
https://discord.com/channels/694822223575384095/694822223575384099/918681969280290827

**pietjepuk** 09:34
(There's probably more instances of people asking/worrying about this, but those are the ones I could find in a few minutes)

**m.kalinin** 09:36
Thank you so much for this thorough answer

**yorickdowne** 18:11
I like this. The work for people who are worried would be to propose a mechanism that allows them to verify they are legit, maybe by showing control of the deposit wallet. And then the dot txt could be restricting the 00->01 change to just the eoa of the deposit wallet.
Someone who lost control of both deposit wallet and validator mnemonic, I don’t know a reasonable way to prove ownership.

**yorickdowne** 18:16
<@!397389662085185547> Are you in contact with people who are impacted? I am thinking they need to form a group; propose a solid way to prove ownership (anything signed by validator key is sus); fund dev of tools to prove ownership and maintain secured dot txt (dot json more likely :)); fund audit of those tools; fund consensus client integrations. And then do an outreach push to convince node runners to deploy this, including big outfits like coinbase, kraken, lido, rocketpool, Blox, allnodes, etc etc

**yorickdowne** 18:18
If it’s two doods with two validators each the required funds may be out of reach; if the impacted group is larger and/or has more funds staked, they may well jump at the chance to secure those funds

**pietjepuk** 18:53
> The work for people who are worried would be to propose a mechanism that allows them to verify they are legit, maybe by showing control of the deposit wallet. And then the dot txt could be restricting the 00->01 change to just the eoa of the deposit wallet.
Hmm, this is sort of the opposite direction of my original thinking. You're saying to set up a website where people can submit "I own pubkey X, deposit address Y, and this is the tx hash of my deposit" messages? I'd like to avoid a central website if at all possible, but it's going to be hard to make a single txt/json out of these messages otherwise. And also everyone that runs the file should still check with their EL client that the tx is correct.

**pietjepuk** 18:55
I am not in private contact with any no, but you can see from the links I posted they exist. Many I assume are just not sure if they lost sole-ownership, not necessarily that they _know_ they did. So I'm mostly just trying to work out what a possible solution would look like that they could center around. My thinking was a little different to yours though:

1a) There is a period of time where 0x00 -> 0x01 messages are being accepted by CL clients, but before they can be included on-chain and/or
1b) There is a (low) limit to the number of 0x00 -> 0x01 credential switches in a block.
2) CL client have to rebroadcast **and store/cache** (important assumption!) these messages for later inclusion.
3) CL clients have to do _something_ locally when multiple competing message arrive  (even it is just "pick the last one" or "ignore all but the first")
4) Have a json map/dict of _all_ pubkey -> deposit addresses, and then the CL client can have an eviction strategy like "overwrite unless existing messages matches json file"

The latter can be generated by a script that everyone can run against their own EL client.

**yorickdowne** 18:59
Well the challenge I see is that 1) this needs to be seamless for node operators and 2) it needs to function in such a way that an attacker is at a distinct disadvantage.

**yorickdowne** 19:00
What that looks like exactly is the work that hypothetical group of impacted people would work on / fund.

**pietjepuk** 19:03
The biggest challenges I see is that this all has to work _before_ credential changes are accepted on the beacon chain, and that node operators have to be convinced to use the option (because it's opt-in). Especially the latter might deter those affected from trying to tackle the first challenge.

**yorickdowne** 19:30
Yep


### 2021-12-12

**potuz** 00:54
One issue with this could be that a sole validator can try to fill the caches with contradicting messages and Dos the challenge system

**potuz** 00:55
But I do support an effort towards human, non rational intervention in case of lost keys

**pietjepuk** 09:40
Could you elaborate further? How would this open up a DoS vector that isn't already there?

**potuz** 10:26
By sending several valid and different changes. Clients would have to keep them all under this system. 
> That isn't already there
I don't know, since there's no system in place nor proposed for this.

**pietjepuk** 10:41
Why would clients have to keep all of them? I might be missing something, but there is only ever a requirement to store _one_ no? It's just that the eviction/rebroadcasting policy is different. Only rebroadcast if it's a credential change message for a validator:
1) that is not yet in your storage _or_
2) already in your storage, but the message is different from the one you stored and its credentials match those of the json/txt file 

In case 1 you add it to your storage of course, and in 2 you overwrite the entry in the storage with the new one.

**potuz** 10:44
Ah I missed the objective of your scheme. Yeah if you only allow for withrawing to the deposit address this works. The issue though is that at least two of the biggest depositors that have been adamant for losing keys for ~100 validators, deposited from an exchange. This may not be an uncommon scenario

**pietjepuk** 10:47
This scheme is definitely not for those that lost their mnemonics, just for those that lost sole-ownership of them. And then of course assuming they used a different mnemonic for the deposit address, otherwise it's rather pointless anyway. So yeah, only to resolve a potential dispute when two entities are in possession of the validator and withdrawal keys, but only _one_ can prove ownership of the deposit address.

**potuz** 11:02
Those two large stakers I mention above didn't lose their keys but where hacked and are in the situation you describe. The problem is that they do not have access to the depositing address as it came from an exchange

**pietjepuk** 11:11
Well, I'd say it's hard to verify that claim for anyone but the exchange itself. So in that case the best bet might be to force a transfer back to the exchange address with the above scheme (if implemented of course), and take it from there.

I am curious how one would make a deposit from an exchange though... Do some exchanges allow contract calls?

**benjaminchodroff** 13:48
My 10 eth2 validator seed+keys were compromised (confirmed contact with hacker), but I still hold my eth1 deposit address. My ETH2 withdrawal credentials start with 0x00 - so they were randomly generated since I used the v1.1.1 eth2 client. I would greatly appreciate a feature that allows those of us who started validating early to request a "forced return to (eth1) sender" feature that would allow a one time finalized changed to the original eth1 deposit address prior to withdrawals being allowed. I am certain there must be others who are eth2 compromised and don't even know it, that may wish to use this feature.

**benjaminchodroff** 13:49
Evidence of my claim:
ethdo signature verify --data 0x5f24e819400c6a8ee2bfc014343cd971b7eb707320025a7bcd83e621e26c35b7 --signature 0xa2965dfd099dd0e44535c443d90c3b38016e43283a5aec5c0c7c04e94af89c0878bbc18b9f3f1bd5428ddd319c5d296717f741ce0e24fbbce1ae8fa77ba4a9f015a611bddf58f713e9a7aff022b87964a66cc26c3e8388c3707b10cc2ced4974 --signer 0xa03c5ea17b017cfad22b6030575c4452f20a4737393de16a616fb0a8b0555fe66472765720abec97e8922680204d3866

ETH1 Deposit Signature:
{
  "address": "0x06f2e9ce84d5e686428d361d91b437dc589a5163",
  "msg": "0x455448322052657475726e20546f2053656e646572",
  "sig": "e1e393e6dd403e05b2f7d8e234d0dc226551b21f61fe9b655d7b1792d4bc2e955aeb04c3de876d044ac7d6b9bed505fb6bde47f83ea3dce96aae13067e7c519e1c",
  "version": "3",
  "signer": "MEW"
}

**benjaminchodroff** 15:07
I can put some funds towards this. I'm just an individual, but if others are willing to join me... perhaps we can help with this funding.

**benjaminchodroff** 15:50
I would be fine with a one time finalized request to say “send it back to my eth1 deposit address”. I really doubt anyone sent from a centralized exchange (and if they did, it’s way better to sort it out with them, than a hacker group using flashbots on withdrawal day)

**yorickdowne** 15:56
Yeah not sure, some digging in order. Those 100+ validator people would have the funds and incentive to get work going on the design and get exchanges / large staking outfits on board.
Because if just a few home stakers load the list out of altruism, that doesn't help. Also, hackers can and will run nodes and run their own lists, which benefit only themselves.

**benjaminchodroff** 15:58
Nobody can be sure their eth2 hasn’t been compromised because withdrawals are blocked. We all have reasonable certainty our eth1 has not yet been compromised because our funds are still there. How much funding is required to make this feature happen? I’ll try to help.

**pietjepuk** 16:00
> Because if just a few home stakers load the list out of altruism, that doesn't help. Also, hackers can and will run nodes and run their own lists, which benefit only themselves.
That is indeed a risk, assuming the hackers run a decent amount of validators themselves. But I think I'm not the only one rather reluctant to make these special-case 0x00 -> 0x01 messages (/prioritizing) part of consensus.

**pietjepuk** 16:05
I would say it's not about the funding, it's about coming up with a solution that the client teams can be convinced of implementing. And from that perspective I would say elegant and opt-in solutions that do not affect consensus are easier to get in, but of course leaves you with convincing most stakers to actually opt-in (and hackers with validators will certainly not opt-in, as <@!219015859182632960> rightfully pointed out).

**benjaminchodroff** 16:10
Agree. Simple works for me - signed transaction on eth2 (only helps if you still have your key) which forces a one time (final) 0x00 to 0x01 which must be set to the validator eth1 deposit address. It doesn’t solve people who lost their eth2 keys…

**jgm** 16:13
To repeat myself, the beacon chain doesn't have information on the deposit address so it would have to be provided through a social mechanism (hence the mention about having some sort of "community list" that individual beacon nodes could adhere to, or not).

**benjaminchodroff** 16:14
Ah, good to know. Thanks.

**benjaminchodroff** 16:18
Won’t the beacon chain have the deposit address data once merge happens, yet before withdrawals are allowed? <@144468805697929216>

**pietjepuk** 16:19
https://discord.com/channels/595666850260713488/748530848470663208/918926763877343242


### 2021-12-13

**jgm** 16:03
https://ethresear.ch/t/preparing-withdrawals-for-compromised-validator-or-withdrawal-keys-fao-zilm/10453/9 tries to bring together various discussions that have been had on the topic of finding a way for those with compromised seeds/withdrawal keys to be able to regain full control of their validators.  I suggest that all further conversation regarding this topic go to that thread rather than here.


### 2022-01-04

**Deleted User** 14:02
Maybe a dumb question... is there any consideration for direct to L2 withdrawals?  Or moving the staking contract to L2?  It would be nice to live totally on L2 and still be able to stake and run a validator.

**pietjepuk** 19:22
I would say that staking is, somewhat by definition, a L1 service.


### 2022-01-05

**benjaminchodroff** 23:54
Consensus Layer Withdrawal Protection (CLWP) proposal - additional security and convenience measures clients can implement to assist and protect users wishing to change their withdrawal address from CL to EL: https://github.com/benjaminchodroff/ConsensusLayerWithdrawalProtection I would appreciate any feedback on this early proposal.


### 2022-01-06

**potuz** 11:00
Hi <@!291925846556540928>, putting in this channel as it is vaguely tangential and I remembered it because of this question by <@!273808422753796097> <https://github.com/ethereum/consensus-specs/pull/2759#discussion_r774583960>. Hashing the validator registry is one of the largest chunks of hashing the entire Beacon State (It accounts for about 70% of the time needed in our benchmarks). We are testing the hasher that uses vectorization to paralelize this to potentially 1/10th of the time. It was noticed by <@!476250636548308992>  that there is a simple trick because the number of fields in the validator structure is a power of 2 (8 in this case) so one can lay out a Merkle tree with all the field roots as leaves instead of the validator roots, and the third level of this tree consists of the validator roots. Hashing it this way instead of the naive way of computing each validator root and laying it out as a list (as the spec dictates) dramatically reduced CPU time. I am only pointing to this here cause it's a subtle edge case but it does have useful implications, this will of course not be possible without doubling the initial list, if the `epoch_withdrawn`  field is added as in the current proposal. I'm not advocating against it, just saying that if there are design choices that allow for a power of two number of fields on containers vs some that don't, this is a reason to keep in mind when making those decisions.


### 2022-01-29

**.vbuterin** 20:18
But if the number of fields is not a power of two, in hashing it just gets padded to a power of two, no?

**.vbuterin** 20:19
Oooh I see, you mean making a tree that splits by field at the top and validator ID at the bottom instead of the reverse

**.vbuterin** 20:19
So basically applying the validator balances approach to all the fields

**.vbuterin** 20:19
It's an interesting stategy!

**.vbuterin** 20:20
Though would be significant complexity to rearchitect the state that way

**potuz** 20:30
So for the validator registry in our case (prysm) this comes at no cost. The complexity comes because clients tend to cache the whole hash tree so that you only recompute the needed branches. We haven't yet readjusted the cache to this design as it's not clear if it's worth it cause it's dependant on the fixed number of fields per validator structure


### 2022-02-02

**Deleted User** 07:57
<@&595685821026271242>

**himitttt** 08:00
Stop

**srisht** 08:00
Wtf is ur problem

**Deleted User** 08:01
🤣 **I** have the problem?

**tenntoker** 08:01
Stop spamming brooooo <@456226577798135808>


### 2022-02-07

**yorickdowne** 14:55
Question re partial withdrawals. I saw a proposal to automatically partial withdraw every N epochs, and a concern that this might get a little too concentrated. Has there been discussion of making it automatic every N epochs, using the validator index mod N to spread it out? Something like "partial withdrawal check happens in every epoch X for all validators where validator index mod N equals X mod N". N could be 20,000 - roughly once a quarter - or 32,768, because it's a power-of number and those are generally liked.


### 2022-02-08

**emile8096** 05:13
Huh. Stray thought. Has there been any talk of some sort of spawn option where you could spin off another validitor from your already in contract consolidated eth earnings from a set of validators?

**nishant0** 05:13
That would be basically this proposal from <@!755590043632140352> 
https://github.com/ethereum/consensus-specs/pull/2763

**emile8096** 05:19
Yep, that'd do it. I remember talk from the time and hadn't realized it'd been proposed.


### 2022-02-16

**schone_wizard** 18:40
I remember someone mentioning before a proposal to lock withdrawals before they are enabled to a specific EL address. Has there been any EIP or work on that front?

**schone_wizard** 18:41
<@!144468805697929216> I think you were corresponding on it for a bit?

**pietjepuk** 18:42
lock withdrawals?

**pietjepuk** 18:43
Do you mean this: https://ethresear.ch/t/preparing-withdrawals-for-compromised-validator-or-withdrawal-keys-fao-zilm/10453 ?

**schone_wizard** 19:26
Yes that’s the one <@!397389662085185547> thanks


### 2022-02-18

**3xmd1559sporebraytondingo** 10:53
Do we expect that as soon as there is a "highly credible date" for withdrawals being enabled (e.g. it's specifically included in a HF) or post-withdrawals-enabled, that there'll be an inflow of Ether to the beaconchain? (there may/will still be a net outflow initially)

**jgm** 10:54
I suspect not, people who haven't deposited yet will likely wait for withdrawals to be enabled.

**3xmd1559sporebraytondingo** 10:54
Without a set date, there are likely some agents who would not be willing to lock up their Ether (and maintain a node) who otherwise would be.

**3xmd1559sporebraytondingo** 10:55
So you reckon it's more about the ability to withdraw on demand, than the confidence that one could do so by a particular date?

**sky.cactus** 10:55
Such agents certainly exist.  🙂

**3xmd1559sporebraytondingo** 10:55
The motivating question is "how will the security vs time curve look like, once withdrawals are enabled".

**sky.cactus** 10:55
However, I wouldn't recommend anyone rely on a set date (even if one was announced) for making financial decisions.

**jgm** 10:59
Bear in mind that this should also bring skimming, so lots of genesis validators sitting on 3+ ETH rewards may want to reinvest.  As to if the inputs outweigh the outputs, I doubt anyone really knows due to the number of participants out there.

**3xmd1559sporebraytondingo** 11:02
Are there any withdrawal methods that are lower burden on the beaconchain for skimming than they are for complete exits?

**jgm** 11:07
https://github.com/ethereum/consensus-specs/pull/2759#issuecomment-988803796 skimming is healthier for the beacon chain than an exit/re-entry because  validator churn in general isn't good for either the validator or the chain.


### 2022-02-19

**axic3354** 15:36
After ACD yesterday there was a discussion about withdrawals, and I suggested a solution for having it as a contract without breaking supply account entirely (https://discord.com/channels/595666850260713488/692062809701482577/944255376843493387).

Drafted up an "EIP" explaining it: https://notes.ethereum.org/@ipsilon/H1lC5OAJ5

**axic3354** 15:37
It takes some inspiration from 4788 (and the discussions around it yesterday) regarding wording / structure.

**jgm** 15:59
<@!425279588009246720> is it expected that users will call this contract to retrieve their withdrawal, or will it run as part of the execution layer state transition to clear down whatever receipts have been pushed from the beacon chain?

**axic3354** 16:02
Users have to call with the proof.

**axic3354** 16:02
Just like they do with the deposits.

**jgm** 16:04
What is the argument for doing it this way, rather than it happening automatically as part of the state transition?

**axic3354** 16:07
Less complexity on the client side

**axic3354** 16:08
Even if it is done as part of block processing, I think the supply numbers need to be "fixed" similarly to what is proposed in the above.

**jgm** 16:08
More generally, given that the beacon chain is passing an execution payload back to the execution client, why not have a simple list of (address, balance) to add to state before the rest of the block is processed?  The consenus layer would have to ensure that the numbers net out, but that seems significantly simpler.

**jgm** 16:11
Regarding "fixed" numbers, we've been living without this for quite a while.  But yes the section under "Ether supply accounting" seems reasonable.

**axic3354** 17:12
It hasn't been a problem so far because the balance was locked in the deposit contract. After this however we would be minting new ether would we not do something like what I propose.

**potuz** 17:12
I'm with <@144468805697929216> on this one, given that the user already provided proof on the beacon chain. Having to send it again on the EL is bad UX, I don't see why doing this automatically would be more complicated in the client side

**potuz** 17:13
I do agree with the accounting though

**jgm** 17:18
Yes, I agree with the approach for that bit.

**axic3354** 18:14
I see this could be read as I proposed it to be a contract. The contract solution was proposed by <@539495253418180618> and <@291925846556540928>. I just sketched out the contract and proposed the balance updates.


### 2022-02-22

**Deleted User** 11:16
Hello, apologies if this has been answered but is there a rough date for the merge currently?

**evanvanness** 22:43
the target is mid to late q2.   the kiln v2 testnet is planned to be the last longstanding devnet before we fork the public testnets (Goerli, Sepolia, etc)


### 2022-03-11

**ralexstokes** 16:27
want to share a “meta-spec” for validator withdrawals that i’d like to see shipped in Shanghai

https://notes.ethereum.org/@ralexstokes/Skp1mPSb9

feedback welcome!


### 2022-03-13

**dcposch** 05:47
<@!539495253418180618> look great. two notes.

1. in 4863, you write 
> If a block contains any transactions with WITHDRAWAL_TX_TYPE type, they MUST come after ALL other transactions in the block.
but later on
> By requiring all withdrawal transactions to be at the front of every block

**dcposch** 05:47
guessing you mean "at the back of every block"?

**dcposch** 05:55
2. for 4865, a point of clarification. correct me if I'm wrong but I think that *all* balance changes in current Ethereum are the result of either a transaction or block reward. 4865 could mention that all software that tracks the history of an account (block explorers, chain analysis tools, wallets, etc) will have to add support for a third type of balance-changing event.


### 2022-03-14

**ralexstokes** 16:09
ah yes -- they could go either way as long as there is some schema to simplify processing 

i had originally leaned toward "front of block" but after thinking some more feel that "back of block" is more natural

and i missed an edit. thanks for pointing it out, i'll go update now!

**ralexstokes** 16:17
yes, we will have to extend all of the existing infra to support this "operation" class of object if we go the 4895 route

this EIP is a bit light on what it could contain as i mainly wanted to sketch out the idea and then circulate it to get feedback

4895 is "cleaner" but requires invasive changes

4863 mixes concerns a bit but only requires supporting a new 2718-style transaction type which is a much smaller ask

i expect to get broader feedback from client implementers on the next ACD (this friday) and if we get serious about 4895 then i can consider fleshing out more of that EIP

**ralexstokes** 16:18
if you want to dig into some of the convo already, go check out the <#745077610685661265> channel starting from my (duplicate) post on march 11


### 2022-04-05

**schone_wizard** 00:13
few questions about the push method being talked about these days:

**schone_wizard** 00:14
1) does the normal loop checking for eligible validators for withdrawals, dump the whole amount over 32ETH that is eligible?

**schone_wizard** 00:14
2) how long would it take to cycle thru all valiadators who are eligible taking exit queues into account?

**schone_wizard** 00:14
3) what happens when someone wants to exit 100%? (32+rewards)

**jgm** 06:27
1) Yes.
2) Still under consideration but in the current PR around 10 days (may be 7, worth reading the PR for exact numbers).
3) The owner exits the validator.

**schone_wizard** 13:57
Firstly, thank you! re (3) - would it then enter this push queue for consideration and then upon being hit, will get released the 32+rewards in the next push cycle?

**schone_wizard** 13:58
4) how does one specify where the funds go to on the EL? (for most of us with 0x00 withdrawal credentials)

**jgm** 14:36
3) the funds would move to the execution layer as soon as the validator was withdrawable.

4) there will be a beacon chain operation to change 0x00 credentials to 0x01 credentials.

**schone_wizard** 19:30
what would be required to prove ownership for changing the 0x00? what happens to people who had their (CL) seeds stolen?

**jgm** 19:37
They would need to send a beacon chain operation with a message containing the current public key and the desired execution address, signed by the current private key.  Anyone with access to the private key can sign a message containing an execution address, and the first one that is included on the beacon chain is the only one which is acted upon.

**djrtwo** 19:38
and to be clear -- the pubkey *behind the withdrawals  credential hash*
(rather than the active key)


### 2022-04-06

**svq** 06:11
Will #4 occur at the time of the merge or when withdrawals are later enabled?

**jgm** 06:24
When withdrawals are enabled.

**schone_wizard** 16:05
you mean the the private key for the withdrawal credential is needed?

**schone_wizard** 16:06
why aren't we adding that at the time of merge, giving more of a chance to people who'se seeds have been compormised a chance to set things to a new address

**schone_wizard** 16:06
before withdrawals are actually enabled and start occuring

**djrtwo** 16:06
if seeds were compromised, it doesn't matter when the change of credential feature is added

**djrtwo** 16:06
because at that point, it's a race between you and the attacker

**djrtwo** 16:07
and "why" -- the feature is relatively nascent in design and the Merge is committed to being minimal to get it done

**schone_wizard** 16:07
i see

**schone_wizard** 16:07
well thank you for the response and explanation!

**pietjepuk** 20:14
See also https://eips.ethereum.org/EIPS/eip-4736 on the topic of "how to help those with compromised seeds"


### 2022-04-08

**Deleted User** 15:07
Gentlemen, I'd love to test this for geth2 0 but I need 32geth. I got very little goerli at the faucet for a few days. What's the better way to get goerli

**Deleted User** 15:07
[attachment: unknown.png]


### 2022-05-18

**3xmd1559sporebraytondingo** 07:13
I'm wondering what the thinking is on the current maximum withdrawals per slot.

The latest estimate from Capella specs is at 16: https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/beacon-chain.md (first screenshot)

The only other value I've seen thrown around is 8, from an old EthResearch comment: https://ethresear.ch/t/the-economic-incentives-of-staking-in-serenity/4157/10 (second screenshot)

**3xmd1559sporebraytondingo** 07:13
[attachment: bingo1.png]

**3xmd1559sporebraytondingo** 07:13
[attachment: Screen_Shot_2022-05-18_at_5.09.15_pm.png]

**jgm** 09:34
https://github.com/ethereum/consensus-specs/pull/2862 has the latest information


### 2022-05-30

**tsudmi** 22:21
In case contract receives a withdrawn amount, would it be possible to distinguish between partial and full withdrawals, e.g. they will have different `msg.sender`?


### 2022-05-31

**jgm** 05:00
No, neither partial nor full withdrawals will trigger the contract. Some combination of the beacon state/block root plus a proof should provide you with the required details, but it's another thing that needs to be worked on to see how it operates in practice.


### 2022-07-20

**benjaminchodroff** 23:32
We have launched Consensus Layer Withdrawal Protection EIP-4736 website https://clwp.xyz to help explain how this *optional* protection can be enabled, and how we intend to use Kleros curated lists to collect validator withdrawal address signatures and broadcast these requests once supported, and screen invalid requests using this list. No change to consensus is required. CLWP can optionally be used by every validator as the fastest as safest way to set their withdrawal address as the earliest available block height - and may even help compromised consensus layer seed phrases from being withdrawn to the attacker's execution layer address. I would greatly welcome any feedback on this proposal under development.

**benjaminchodroff** 23:33
[attachment: CLWP-5-2-3-2-Simple.drawio.png]

**potuz** 23:57
Just a couple of comments:  the website and the graph mention Kleros in a principal role, the EIP does not. I wouldn't mix these. 

Another one:
> Client teams and node operators may verify these claims independently and are suggested to include “Uncontested and Verified” claims enabled by default in their package.

For node operators I can't say much. I myself may be inclined to include this feature in my personal node. But I think there's no way on Earth that client teams will include this "by default in their package"


### 2022-07-21

**benjaminchodroff** 00:37
We will make the EIP-4736 neutral to the collection method — and we have no intention to add this to the EIP text itself, because it would be a conflict. If anyone wants to use another method to collect the data, the CLWP would still “work”

**benjaminchodroff** 00:39
I hope we can convince the client teams to support the mechanism, but enabled by default will be unlikely - and frankly, not necessary. We just need a small group of willing volunteers to help the entire community.

**benjaminchodroff** 00:41
Kleros is used to absolve myself and the others from appearing to be the arbitrators in case of any dispute. It’s not perfect, but this is the best we could think of.


### 2022-07-25

**potuz** 15:29
<@291925846556540928> we started implementing Capella on Prysm, will we have a P2P spec? For now we will just provide an endpoint that takes a `SignedBLSToExecutionChange` in some custom-cooked JSON message and broadcasts it as SSZ.

**ralexstokes** 15:34
the p2p document right now is empty lol

**ralexstokes** 15:34
i'd imagine we have a global gossipsub topic for the new operation

**ralexstokes** 15:36
not sure how far ahead  you want to move from the spec but i'd just map over all the infra we have for voluntary exits

**ralexstokes** 15:38
and wrt "custom-cooked JSON message", if you mean exposing a beacon HTTP API endpoint to accept the signed operations, i'd also just copypaste the signed voluntary exit infra

**ralexstokes** 15:39
shouldn't really need to be that custom

**potuz** 15:45
no I mean I would want the workflow to start from <@550420431744794624>'s `deposit-cli` producing a JSON version of the `SignedBLSToExecutionChange` message. On the one hand so that it makes it more difficult for users to use an online validating computer to sign it. And also because in this JSON file we can include other metadata that may be useful. We just starting playing and exploring which info may be useful or not.

**ralexstokes** 15:53
ok and what's wrong w/ the format suggested by similar types in the beacon HTTP APIs?

something like

```
{
  "message": {
    "validator_index": "1",
    "from_bls_pubkey": "0x...",
    "to_execution_address": "0x..."<
  },
  "signature": "0x1b66ac1fb663c9bc59509846d6ec05345bd908eda73e670af888da41af171505cc411d61252fb6cb3fa0017b679f8bb2305b26a285fa2737f175668d0dff91cc1b66ac1fb663c9bc59509846d6ec05345bd908eda73e670af888da41af171505"
}
```

**potuz** 15:57
oh no, that's perfect, just want to start implementing  cause we may find out at implementation time that having extra information may be useful.

**potuz** 15:59
For example, one of the questions that arose today is that with regard of MEV-Boost, I want to implement that on proposing blocks we should prioritize locally signed messages. But for this to work with MEV-Boost then we need to have a way of sending this info (like the fee recipient) to the relay/builder.

**potuz** 16:00
So they may also want some custom fields in the message.

**ralexstokes** 16:14
i don't fully understand your use case but mev-boost has nothing to do w/ the policies a beacon node uses to pack the consensus data into a given block

**ralexstokes** 16:15
so i'd imagine prysm already does this for the existing operation types and it would just carry over to this new type

**potuz** 16:33
Oh you're right, I guess for the messages they go outside of the payload so the builder is not really involved, the withdrawals are taken from the state and no option from the builder


### 2022-08-02

**thomasanderson3906** 16:32
Is there a primer anywhere on how validator withdrawals are planned to work on 2.0?

**thomasanderson3906** 16:32
<@453386940490711054>

**ralexstokes** 16:54
i'd start here: https://notes.ethereum.org/eVl-zGVnT5mpq3w7uSYVuA


### 2022-08-10

**builder_benny_figment** 14:34
As of now, is there any limit to the withdrawal address provided? (i.e., could it be either an externally owned account or a contract address?)

**ralexstokes** 14:39
no limit

**ralexstokes** 14:39
the current specification is here: https://eips.ethereum.org/EIPS/eip-4895#state-transition

**ralexstokes** 14:40
the balance of the owner's account is incremented by the withdrawal amount

**ralexstokes** 14:40
there is no evm execution so differences like EOA or a contract are not relevant

**builder_benny_figment** 14:44
thank you!


### 2022-08-31

**jochembrouwer** 06:50
I have posted some remarks regarding the EIP on magicians <@539495253418180618> 🙂


### 2022-09-08

**gakonst** 18:05
What is the latest thinking here? Are there any considerations for smart contract triggerable withdrawals?

**gakonst** 18:06
There were some concerns iirc about introducing a messaging bus from EL <> CL? Because it'd maybe cause DOS vectors on the CL when processing messages?


### 2022-09-09

**yokem55** 16:07
The DOS vectors can be probably be mitigated if the beacon root is available on the execution layer. The TX to initiate the exit could probably include a proof against that root that the validator whose exit is being requested is still active and that the sender is authorized to request it. Or if that isn't available, a refundable 'exit deposit' could be required and probably make dos attempts not worth it. 

The bigger thing to sort out is what credentials need to be on the beacon layer to authorize a force exit from the execution layer. Some folks would just like to reuse existing 0x01 credentials. If the sender on the execution layer is the EL address in the credential, then the the exit is considered authorized.

The problem with that approach is that there are quite a few validators using 0x01 credentials who may not have full control over that exit address, and may not feel they should have to give up arbitrary exit authority just because they setup the validator with a 0x01 credential in the past. It overloads the previous purpose of 0x01, which at the time was to only ensure funds went to a certain address when the validator was exited and withdrawn. 

So, now there could be another can of worms around adding more credentials to the beacon chain and determining how those credentials get added.

**ralexstokes** 19:51
no on the smart contract triggerable withdrawals -- i believe the actual feature you would want is smart contract triggerable *exits* and honestly i'd just consider another EIP for that

**ralexstokes** 19:52
(and im happy to work with you on that if i can be helpful)

**gakonst** 19:52
At the highest level,  I'd like the ability of a staker to specify programmatic rules on when the corresponding validator is exited

**gakonst** 19:52
Is that something that's desired?

**ralexstokes** 19:52
there was a suggestion from lido a few months ago for a "generalized message bus" implementation but i think less flexibility is better given the high security requirements of this part of the stack

**ralexstokes** 19:53
so then we could do something like that but just for exits

**ralexstokes** 19:54
i think there is desire for it, this is the only part of the validator lifecycle that is not currently processed either automatically or already triggered from the EL

**ralexstokes** 19:54
so it unifies things

**ralexstokes** 19:57
right, so just this alone has quite a big design space already along w/ some considerations that <@474028048551772160> brings up

**ralexstokes** 19:57
i think the first step is just a concrete spec and then we can go from there

**gakonst** 21:35
i'd be happy to help kick that work off


### 2022-09-13

**schone_wizard** 15:24
are most legacy validators `0x00` or `0x01`, if the former, how are validators going to be turned into `0x01` before partial withdrawals are enabled and does `0x01` lock them into a(n) particular EL address space?

**pietjepuk** 15:26
> are most legacy validators 0x00 or 0x01,
legacy being.. what?

> how are validators going to be turned into 0x01
by sending a message to the network

> 0x01 lock them into a(n) particular EL address space
What is address space?

**schone_wizard** 15:33
thank you for responding

1) validators created with the deposit-cli before the genesis of the CL
2) is that option available already?
3) does `0x01` lock a validator to a particular EL address?

**pietjepuk** 15:35
> 1) validators created with the deposit-cli before the genesis of the CL
There isn't much/any difference between pre-genesis and post-genesis. 0x01 credentials became available in April 2021 I think, so quite a few months after. There are, by your definition, no 0x01 "legacy" validators (yet).

> 2) is that option available already?
No.

> 3) does 0x01 lock a validator to a particular EL address?
Yes. If you want to change the address, you will have to do a full withdrawal + redeposit.

**schone_wizard** 15:37
is (3) the current response or the overall destination? meaning if you'd like a `0x01` post withdrawals being allowed, you'd have to withdraw/redeposit a pre Apr-2021 validator?

**schone_wizard** 15:38
in other words, are partial withdrawals not a solution that with current plans become available for pre April-2021 validators?

**pietjepuk** 15:38
As far as I know, the support for validators changing from 0x00 -> 0x01 credentials will come first (or along-with) partial/full withdrawal support.

**pietjepuk** 15:39
( https://github.com/ethereum/consensus-specs/issues/2758 )

**schone_wizard** 15:39
oh okay, i now notice i misread your response to (3)

**schone_wizard** 15:39
thank you for the link

**schone_wizard** 15:40
where are withdrawals in the pipeline right now? (I'm sorry i haven't noticed it being spoken about on latest dev calls and it might be that i've missed the dev call where it was talked about)

**schone_wizard** 15:40
is it still realistic to expect a hard fork containing that within 6 months or more like 1+ year plus?

**schone_wizard** 15:41
(assuming a successful merge)

**pietjepuk** 15:41
🤷‍♂️

**pietjepuk** 15:41
You should know better than to ask questions about planning 😉

**schone_wizard** 15:41
lol

**schone_wizard** 15:41
the truth... 🙂

**pietjepuk** 15:42
Vaguely from what I understand is that everyone needs a little break after the merge, maybe discuss things async for a bit. And then in a month or so start dev calls again to see/slowly decide what goes in when

**schone_wizard** 15:43
that's already more than I knew, so thank you for that


### 2022-09-16

**catwith1hat** 21:28
<@489217181104734219> https://ethereum-magicians.org/tag/shanghai-candidate has EIP 4895 listed as Shanghai candidate.


### 2022-09-17

**freek7899** 08:31
Am I correct that a new sort of cli will come with which it would be able to change a 0x00 address to a 0x01 address so that partial withdrawals would be possible without exiting for pre April2021 validators?

**pietjepuk** 08:44
Seeing as you'd have to enter a mnemonic again, and might want to do this on an airgapped machine, I'd say that is _very_ likely indeed 😉

**freek7899** 08:51
In what way is an airgapped machine able send a message to the network changing a 0x00 address to a 0x01?

**pietjepuk** 08:52
It isn't, that's the point. You generate and sign the message with your mnemonic on the airgapped machine, and then put the message on e.g. a USB drive and transfer it to one that _is_ connected.

**freek7899** 09:04
Ok. To summarize, So when the time is right. I download the new cli, usb transfer it to the airgapped, put in mijn pre April2021 mnemonic and my withdrawal address, sign it, put the  signed message on the usb back to the connected computer and publish it. With that my pre April21 validator with a 0x00 address becomes a 0x01 address and I can then partiality withdraw to the withdrawal address?

**freek7899** 09:09
Won’t it be possible to put the mnemonic in a new ledger and sign a message that way?

**jgm** 09:12
No, the message will require a BLS12-381 signature which is quite specific to the Ethereum consensus layer.

(In theory the ledger _could_ sign the credentials change message, there is some support in it for BLS12-381, but I don't believe that there is a general-purpose signing interface so they would have to build their own signing app to do so or open up an API for others to do so, and there has been no sign of that so far.)

**freek7899** 09:15
So the airgapped route it is

**freek7899** 09:16
Thank you guys!

**schone_wizard** 21:49
thanks!


### 2022-09-21

**smartprogrammer** 11:04
Was wondering if Withdrawal execution should generate any receipts or a trace if we are going with EIP-4895 <@539495253418180618>
since the withdrawal updates the state of the account, shouldn't there be some type of receipt for the change?

**ralexstokes** 12:34
<@226589605816696832> we decided to skip any EVM execution to reduce overall complexity; for example, if we had general execution then we would need to handle failure states that would need to be tracked either back on the CL or somehow in the EL

**ralexstokes** 12:35
and without execution, i'd ask what would the receipt actually say? it would just indicate success... however, this is already implied when the withdrawal is queued in the CL and dequeued into the EL

**smartprogrammer** 14:06
<@539495253418180618>  is there a reason why CL will send `withdrawals` with `PayloadAttributes`

**smartprogrammer** 14:07
is EL required to compare and validate the withdrawals with the payload withdrawals it has?

**ralexstokes** 14:25
that is to include the required withdrawals in the built block

**ralexstokes** 14:27
the EL will just blindly apply whatever withdrawals are in the execution payload

**ralexstokes** 14:27
the CL then must verify that only valid withdrawals are in the execution payload

**ralexstokes** 14:27
there is some additional queueing logic to ensure withdrawals are rate-limited

**ralexstokes** 14:27
there is more info here: https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/validator.md

**yokem55** 14:40
Will there be any way to distinguish between withdrawals that happen from an exit vs withdrawals that happen as a result the 'skimming' partial withdrawals? Size is the most obvious parameter, but it is possible for a heavily slashed validator to exit with an amount of funds that appears to be from a skimming operation.

**jgm** 14:42
What's the actual requirement here?  There are various things that you could do, for example checking the status of the validator on the beacon node, but without understanding why you need to know this it's hard to tell if that may fit your use case.

**yokem55** 14:50
Just thinking if there would be a way to do this within the evm, without help from an oracle. Rocketpool minipool contracts try to make sure that the liquid stakers get their contribution to the validator back before paying out to the operator. So, if an amount of funds appears in the minipool contract in a withdrawal operation, is that from a skimming operation to be divided up according to the original conribution, or is it what is left over from a slashing and all of it needs to go to the liquid stakers? It would be nice to not depend on the oracles to make that determination, but I suspect that capacity may have to wait for the beacon root to be in the evm.

**jgm** 14:54
That's something that could be achieved by having the beacon state/block root on-chain and submitting proofs to the contract so it can understand what happened.


### 2022-09-24

**catwith1hat** 13:58
<@539495253418180618> Is it possible to have withdrawals go through the deposit contract? Of course, the deposit contract would need to be redeployed to support that, but I found the withdrawal method = "the creation of ETH out of thin air with no connection to the deposit process" somewhat weird. If people keep hoping in and out, and in and out of staking, the deposit contract will nominally acquire an ever-increasing amount of ETH. I know that the arguments for your proposed method are "reduced complexity", but it seems also to create technical debt.

**catwith1hat** 14:13
Ah looks like, I am thinking about EIP-4788 + withdrawal functionality in the deposit contract that would check withdrawal requests against the withdrawal list in the beacon state during the EVM execution.

**ralexstokes** 19:39
i think the risk of changing the deposit mechanism, which works, is too high relative to the cost of a few extra caveats to compute total supply

**ralexstokes** 19:40
i think there is even a PR to extend the execution APIs with a method “total supply” which would just encapsulate the calculation for you


### 2022-10-04

**ethdreamer** 16:25
So I've been implementing capella for lighthouse. I don't see a capella branch in the engine API, or references to any changes. Are we keeping all the names the same?

Meaning we still use `PayloadAttributesV1` for the new `PayloadAttributes` which includes withdrawals?

**potuz** 20:38
I've seen <@425572898787426305> making references to `newPayloadV2` here https://discord.com/channels/595666850260713488/595701195843174434/1025333600889090089


### 2022-10-05

**m.kalinin** 11:38
There is a short guide in the spec on when versions should be bumped https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#versioning

**ralexstokes** 14:23
<@554799849288105986> https://github.com/ethereum/execution-apis/pull/195


### 2022-10-08

**rubo2** 11:46
<@539495253418180618> eip-4895 introduces `withdrawals_root` in the execution payload header but in `ExecutionPayloadV2` there's no `withdrawals_root`. do i miss something?


### 2022-10-09

**ralexstokes** 15:33
<@912415191067676693> we don't need to include it here

**ralexstokes** 15:33
it is the same reasoning for the root of the transactions trie

**ralexstokes** 15:34
as far as the engine API is concerned, the EL can recompute the withdrawals root (along the way of verifying the `ExecutionPayload`'s block hash


### 2022-10-11

**rubo2** 12:54
as far as the engine API is concerned


### 2022-10-12

**potuz** 20:29
<@539495253418180618>, could you take a look at <https://github.com/ethereum/consensus-specs/pull/3032> please? I'm not sure if it's the best solution (we could perhaps process withrawals in the same loop as effective balances) but adding a validator registry size loop is not something we're happy about. It'd be nice if we could get some indication that a change like this would be accepted cause we're already implementing state transition. CC <@680234424037670912>


### 2022-10-13

**.paulharris** 03:16
Sorry for coming to the party late :/


### 2022-10-25

**ralexstokes** 18:00
i'd lean towards what makes the spec simpler although if there is strong demand from a majority of CL teams to unify the queue then lets do it

**ralexstokes** 18:01
i'm also going to use this channel as a sort of "withdrawals interop" until we need a separate one

ideally we can get a cross-client testnet w/ just withdrawals working by EOY

**potuz** 20:14
<@539495253418180618> I came here to post precisely the opposite view to you for the same arguments. The proposed change is simpler than the current implementation. We need to implement a sweep anyway for partial withrawals. So putting all withdrawals in the same footing has less cognitive cost and is simpler to reason both at the spec and production level. Having said so, I would favor any decision on this, be it implementing it or not, rather than delaying. I'm about to implement this in prysm tonight since I got the feeling that we had a slight majority leaning towards implementing it. But now I'm not sure

**ralexstokes** 20:15
<@755590043632140352> if we didn't make the change, would prysm be ready _right now_ or are there still features to build out?

**ralexstokes** 20:16
i mainly want to do what is fastest for everyone 🙂

**ralexstokes** 20:25
tracking client progress here:
https://notes.ethereum.org/@ralexstokes/SyDqVjr4i

if you see your client has information missing, please coordinate w/ me to update the list

**ralexstokes** 20:26
cc <@524738020033691659> (or anyone from besu), and also are there any erigon devs here?

**potuz** 20:26
Oh it would be slightly slower cause I'd need to implement the current method that requires two different logics, but either way not much of a difference

**potuz** 20:28
We currently have the structures implemented. A bunch of helpers. We are missing Epoch transition, state transition and RPC endpoints. The latter may take some time. The former is just a few hours after a decision is made

**potuz** 20:34
Can we put this into the CL call agenda so as to get to consensus by then at least?

**ralexstokes** 20:35
well i'd hope there is consensus before then 😅

**ralexstokes** 20:35
can discuss on ACD this Thursday, or we wait till the CL call

**daniellehrner** 20:44
For Besu we have a WIP PR: https://github.com/hyperledger/besu/pull/4552


### 2022-10-28

**potuz** 13:15
<@539495253418180618> (would also tag Danny but I think he's on vacations). What is the reason for the queue if we do the sweeps? What would be the problem of only keeping in the state the `state.next_withdrawal_index` and a proposer will put withdrawals up to `MAX_WITHDRAWALS_PER_PAYLOAD`  starting from that index, including both full or partial withdrawals. When we process block operations we can deterministically check that these correspond to our view of the state and validate the block correctly if these withdrawals correspond to our validator set

**potuz** 13:15
this gets rid of the entire queue from the state, what is the problem?

**potuz** 13:24
Hmmm, I'll prepare a PR, I guess I'll only understand just then what's wrong

**potuz** 14:54
https://github.com/ethereum/consensus-specs/pull/3068

**potuz** 15:00
There must be something seriously wrong cause this is much simpler than the current implementation, but I can't really see something seriously wrong now.

**potuz** 15:13
Ohhh c'mon Alex I saw you typing and I'm suffering now

**ralexstokes** 15:14
lol im thinking

**ralexstokes** 15:14
you want to do it "just in time"

**ralexstokes** 15:14
what i was typing:
i don't exactly follow what is happening in this PR

but i can say we have the queue to do what queues do: uncouple production from consumption of the queued object

**ralexstokes** 15:15
the idea is to let withdrawals accumulate at the CL, regardless of the EL's ability to process them

**potuz** 15:15
yeah I imagine, but I don't see any danger in paying right now, the queue only delays it a few slots now

**potuz** 15:15
plus you can't get out too much capital per block.

**ralexstokes** 15:15
i don't think there is a safety issue

**ralexstokes** 15:16
but e.g. if you have a bunch of missed slots, you could still get withdrawals into the queue and not have them blocked on getting a block on-chain

**potuz** 15:17
there's no need for that if we have a sweep

**ralexstokes** 15:17
so either amortize this load across epoch processing sessions or you concentrate it all into block processing

**ralexstokes** 15:17
what exactly do you mean by sweep? #3042?

**potuz** 15:18
Right, if you process every single validator the same way, and go looping through the validator registry 16 per slot, then you do not need to queue them. You still need to get your BLS_TO_EXECUTION message in a block. But your withdrawal will be automatically inserted

**ralexstokes** 15:18
sure

**potuz** 15:18
This takes away a lot of the complexity and bloat from the beaconstate

**potuz** 15:19
and can't seem to see anything seriously wrong with it

**ralexstokes** 15:19
well i do like having withdrawals directly committed to in the state

**ralexstokes** 15:19
so you can make stable proofs about them

**ralexstokes** 15:19
it should be the same if we did "just in time" and just adds a few extra hashes to go through the block root, so not end of hte world

**potuz** 15:20
But the queue is ephemeral in the current implementation anyway

**ralexstokes** 15:20
taking a step back, i want to acknowledge that we can revisit the overall design but i personally feel it is a bit late in the process given everything else the client devs as team want to implement in the next 6 months

**potuz** 15:21
the problem with the queue that I am seeing in my own implementation is memory fragmentation, it's not nice to have a queue changing every 12 seconds. If 3024 passes then we can make that queue into a circular buffer of fixed size, that is much better, but no queue at all is way better for us

**ralexstokes** 15:21
it feels like the kind of thing where the entity that wants to re-open the design process needs to get broad support from those who would bear the cost before going down this road

**ralexstokes** 15:22
just to play devil's advocate, it seems like you could implement it this way and just have some special logic to hammer the state computation into the spec as-is

**potuz** 15:23
I was afraid that I was going to get this, however there's something wrong with the whole Ethereum development cycle if it happens like this. EF research proposes something, and we only see problems when we implement it. The merge happened about a month ago, we are now starting to implement Withrawals and we immediately found two issues, that's why 3024 was born, and now I'm saying that it can be done actually in a much simpler way. We couldn't give feedback before because we weren't implementing it before. If it's always going to be late by the time we start implementing, then we would never have a saying in the process. and this is really unnacceptable

**jgm** 15:23
To be fair, I'm not sure that we ever had broad support for the existing design.  Seems that the general feeling was "we'll look at this after the merge", so isn't the right time to be looking at this right now?

**ralexstokes** 15:26
it seems like you have a say right now, we have an active discussion going across multiple forums -- the intention is not to crowd out your input, it just seems from my perspective that this change isn't unilaterally better; just another alternative in the design space

**ralexstokes** 15:26
i want client teams to chime in on the design here and if things were uniformly in one direction then i think we would all agree this is the way to go

**potuz** 15:31
Ah then we are talking, I am happy to hear points against it and weigh them. From you I hear that you have the hability of making proofs against the state  for withdrawals. I'd give the point that this feature, if ever used, requires you to have the state at that precise time since the queue is ephemeral and lasts only a few slots while with this design you know on chain that if a validator is withdrawable you know when it can be withdrawn (and if yuo force proposers to include the maximum number of withdrawals) then you know exactly when it was withdrawn. So with this proposal you can always give state proofs by proving that the validator was withdrawable at any given time

**ralexstokes** 15:32
yeah like i said i don't think the proof point is deal breaker

**ralexstokes** 15:32
the arguments in the PR are the more important ones -- the way we approach testing the spec, and the latency around validators waiting for withdrawn value

**ralexstokes** 15:33
i think at this point, we should just discuss w/ everyone on the next CL spec call

**ralexstokes** 15:34
and if you want to bring #3068 as support for this design i'd also think about cleaning up the code some, i'll leave some comments on the PR

**potuz** 15:38
Thanks a lot for this, yeah I left it as a minimal draft to test if it's viable. I'll tag <@680234424037670912> who's looking at this on Teku, <@688748669268132001> who was against 3024 but perhaps I can make him change mind here that now is a much simpler implementation for us. And <@654267572107083777>, <@607055410104500244> but I don't know who's looking in Nimbus/LightHouse. Already tagged the prysm team, not sure what they'll say

**ralexstokes** 15:42
<@755590043632140352> one point to consider is that having a materialized queue in the state simplifies the block building code for validators

**dapplion** 15:42
I'm still really put off by the extra delay on withdrawals caused by 3024

**tersec** 15:42
been the one working on withdrawals for Nimbus so far yeah

**ralexstokes** 15:42
otherwise you need to do the validator set scan at block building time, rather than having it already be done ahead of time when processing the chain

**potuz** 15:43
yeah, this was one of the things that came while thinking this problem. But the loop to find 16 withdrawable validators is farily trivial and cheap. The nasty case is if the chain is having a leaking time

**tersec** 15:44
but I haven't looked at the edge cases that closely yet

**potuz** 15:46
But notice that this scan doesn't really happen in real life: unless the chain has been leaking for a couple of weeks, you find your next validators immediately. It's true that if the chain is leaking for weeks then it takes time, but even this is better since each client can optimize this as they see fit

**potuz** 15:46
instead of having the state dictating their behavior

**ralexstokes** 15:47
yes and to make the point, that's why we want a queue 🙂

**tersec** 15:48
have a working, naive implementation per consensus spec tests, not thrilled about two loops, with loop mechanics that aren't trivial to merge with other steps both for spec test structure and more intrinsic (the rotating-base-queue) reasons

**potuz** 16:04
Just reading your comments in the PR <@539495253418180618> thankful for them 🙏. Have a question though: you want to keep the withrawal index in the `Withrawal` object so that this will be an increasing counter of how many withdrawals have been there already? If so, do you want me to keep track of this index in the beacon state as well and check against it on block processing?

**potuz** 16:24
Perhaps I just got this point. Yeah, certainly we will cache a queue all the time. However this will be done in our terms, it doesn't need to be tested, it's not in the state, and most importantly it will have constant size 16, so it'll be a circular buffer

**ralexstokes** 16:49
the idea is it is a nonce, so even if you had two otherwise duplicate withdrawals, each withdrawal will be unique — and the intent is this facilitates tracking them off-chain

**potuz** 16:50
sounds good, does it need to be tracked also on the Beacon?

**potuz** 16:51
I suppose it does otherwise it's useless to keep it in the message 🙂 alright will make that change

**ralexstokes** 16:52
and i think from a safety perspective, your claims actually argue for a reified queue in the state

“done on our terms” => now 5+ impls to track/test vs 1


“doesn’t need to be tested” => yes it does, and now the effort is duplicated in an ad-hoc fashion across each client, rather than have a unified approach that all testing energy can concentrate on

**ralexstokes** 16:52
and if we could make the queue in the state a circular buffer if that’s a sticking point

**ralexstokes** 16:52
we can have the queue in the state as is and clients can still implement as a circular buffer

**ralexstokes** 16:53
yeah, the state has to live somewhere and it has to be under consensus

**potuz** 16:55
not at all: we test our own implementations, we have spectests to check that they agree, we do not need to include fields in the beaconstate just to make it easier that we all implement the same thing

**potuz** 16:56
yes, this is my last comment in 3024, if we go with that approach, then the queue better be a circular buffer of fixed size, that would make that approach much easier. But no queue at all is much better

**potuz** 16:58
the no queue approach removes completely the logic of `withdraw_balance`  and epoch transition... epoch transition is always a touchy thing for clients. Not having any changes there seems like a big win

**ralexstokes** 16:58
yeah and i’m saying you can leverage the testing work done for all clients in your client or we can fracture the energy across distinct implementations, if you don’t see the value then i won’t be able to convince you

**potuz** 17:00
I do see the value in spectests to test that we agree on our implementation. The forkchoice spectests have saved my neck many many times of making huge mistakes. But I certainly do not see the value in having an object in the beaconstate that will require a hardfork to take out if we decide to change that design for the sole purpose of testing equal behavior

**realbigsean** 17:06
<@554799849288105986> has been working on it for lighthouse, but I am interested in the discussion so I'll try to catch up

**potuz** 17:17
Ah nice, curious what Mark would say

**potuz** 17:17
And you of course

**ralexstokes** 17:20
yes, we should not put it in unless we think it will stay there indefinitely

**ethdreamer** 18:20
So the current capella specs don't seem to specify how `bls_to_execution_change`'s get included in a block.. no mention of them being gossiped or incentivized to include..

Are you supposed to wait until you propose a block to include them locally?

**.paulharris** 22:12
I had discussed not needing any queue and just processing per slot, but <@340345049063882753> and i ended up settling on minimal adjustments to make the idea less controversial.
In terms of <@688748669268132001> being put off by the extra delay, that's on me, I only read the spec on the Monday of devcon, and for that I apologise, but I don't think that's a fantastic reason to avoid rationalising things a bit...
Several people did say they didn't like the loop but it was easier to just implement, I'm not sure that's a place we want to be in either if there's alternatives that are objectively simpler...

**.paulharris** 22:17
I think there was a discussion about adjusting balances for the entire epoch being potentially an issue, the state changes a lot more.. it'd certainly make things a little clearer than a buffer...
I agree with the concept of the buffer only needing to be small rather than 2^40, but it'd at least need to cope with a few epochs of buffering when things go south if we continue to have a buffer...
Ultimately I raised the PR for discussion, and I'm not 100% set on that as a solution if there's good alternatives. I'm back from travelling now so starting to implement capella on the teku side, so will try to keep up with this thread!

**.paulharris** 22:24
bls_to_execution_change in block body max 16...

**.paulharris** 22:25
an assumption i made given that is that there must be a gossip topic to distribute?

**ethdreamer** 22:26
I would've thought that would be in the `p2p-interface` document but there's nothing there. Would also expect the block reward calculation to change to incentivize proposers to include them

**.paulharris** 22:29
that sounds sensible, haven't seen anything re. reward calcs

**.paulharris** 22:31
i can't see it working without gossip though, reward or not 🙂

**dapplion** 23:45
If there's quorum on 3042 I'm okay to roll with it, not willing to contribute on delaying capella implementations for this issue


### 2022-10-29

**.paulharris** 00:00
There was some interesting discussion around not having a queue at all, which would also be attractive, but I agree that it's probably close to time that we just get on with it...

**realbigsean** 00:04
I think if we do sweeping withdrawals the non-queue implementation seems really nice. I think I'd still slightly prefer the original 2 loop implementation because I think the prioritization of the full withdrawals is really nice because those are voluntary (ignoring slashing) and just larger sums locked up - and there's a tangible cost there. I also haven't been involved in the actual implementation for us so I'll also have to defer on the technical implications of each a bit here 

+1 for not wanting to delay capella regardless though

**.paulharris** 00:29
Just because it was on telegram but i feel like this is a better place to capture everything
 - there was never a stated requirement to prioritise full over partial, i did ask specifically
 - the single loop was more around offering a minimal viable solution... but the lack of queue would make that simpler again
 - was pretty much an agreement around not getting into the 'fairness' discussion as thats not really my wheel house
And now Im onto reading <@755590043632140352> PR https://github.com/ethereum/consensus-specs/pull/3068  on same topic

**.paulharris** 01:00
POLL: Should it be considered a 'requirement' that full withdrawals be prioritised over partial withdrawals when processing withdrawals?

Please react with ✅ (Tick mark) = Yes, ❌ (Cross) = no


### 2022-10-31

**schone_wizard** 00:17
for EIP-4895, does the end user (validator) still need to make some kind of a request in order to get queued for a push withdrawal to occur?

**.paulharris** 00:17
other than change bls key -> eth1 address?

**schone_wizard** 00:18
perhaps i am not understanding how EIP-4895 works at all....

**.paulharris** 00:18
i'd have to check that eip number...

**.paulharris** 00:19
ok cool... on the CL side, most validators currently have a 'withdrawal key' which is a bls key...

**.paulharris** 00:19
or the nemonic for it

**.paulharris** 00:19
so on the CL side they will have to change to using a eth1 address for withdrawal

**.paulharris** 00:20
after that it'll just be an automated process to move funds through execution payload under a new op code

**schone_wizard** 00:20
that's the part i am unclear about

**schone_wizard** 00:20
what causes one validator index to be put into that queue for funds withdrawal ?

**.paulharris** 00:21
https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/beacon-chain.md
so current spec suggests 2 processes - partial and full.. and processed subtly differently

**schone_wizard** 00:21
how will that be done?

**.paulharris** 00:21
basically during epoch transition full withdrawals will be added to a queue, and that queue will be drained gradually during block production

**.paulharris** 00:22
i guess ultimately 'some' partials get added to that queue each epoch too

**schone_wizard** 00:22
will full withdrawal be a request a user must initiate manually?

**.paulharris** 00:22
ahm... basically no

**.paulharris** 00:22
so they will have to have eth1 address set, and have exited

**.paulharris** 00:22
and waited the appropriate periods etc

**schone_wizard** 00:22
so they need to initiate an exit?

**.paulharris** 00:23
unless slashed, they need to be in the exited state

**schone_wizard** 00:23
got ya

**.paulharris** 00:23
so the 2 ways are slashings, or submit a voluntary exit

**schone_wizard** 00:23
okay, that I can understand

**schone_wizard** 00:23
is a voluntary exit an EL transaction with gas costs?

**.paulharris** 00:24
voluntary exit is on the CL side, no gas

**schone_wizard** 00:24
okay

**.paulharris** 00:24
afaik at least

**schone_wizard** 00:24
i think you're right, I haven't looked at it deeply

**schone_wizard** 00:25
what about partial withdrawals? how will those be dequeued? who gets it first? or is it random for any validator index above 32ETH?

**.paulharris** 00:25
i mean i know its on the CL, and there was no gas mechanism for it when we wrote it, i cant imagine that'd change

**.paulharris** 00:25
so the spec is basically process up to 256 per epoch ,and keep a counter of where we get to, so it's like a sweep over a number of epochs

**.paulharris** 00:25
and literally anything over 32 eth gets drained and given back (if eth1address set)

**.paulharris** 00:26
at 256 per epoch, people likely to get a deposit every couple of weeks roughly

**schone_wizard** 00:26
is it just an incremental counter starting from 0 representing the validator index? or is it randomized?

**.paulharris** 00:27
increment start from 0

**.paulharris** 00:27
round robbin

**schone_wizard** 00:27
okay understood

**schone_wizard** 00:27
and one final question if you don't mind

**.paulharris** 00:27
sure 🙂

**schone_wizard** 00:27
how does one set their eth1 address?

**.paulharris** 00:27
thats a good question 🙂

**.paulharris** 00:28
there's a process in the spec to set it, but im not sure whether clients will each implement a CLI, or if it should belong somewhere else... a lot of people will want to submit a nemonic and set their eth1address, so it may need more tooling than a lot of clients support currently

**.paulharris** 00:29
it's also a 1-shot kinda deal - so people will need to be super careful

**schone_wizard** 00:29
is that going to be an execution layer operation or similarly to an exit, a CL operation ?

**.paulharris** 00:30
the CL will need ot process the command to update the validator in the state, the EL won't need to be aware of that detail

**.paulharris** 00:30
so it'll be like 16 per block currently to make that change, and clients will likely need to gossip and keep a queue, i think

**.paulharris** 00:31
the constant is `MAX_BLS_TO_EXECUTION_CHANGES`

**schone_wizard** 00:31
16 such updates per block? so you're looking at a waiting time until your update gets solidifed?

**.paulharris** 00:31
yeh it'll process fast, but its limited by the number allowed per block

**schone_wizard** 00:31
got ya

**.paulharris** 00:32
full block inclusion would be 512 / epoch

**schone_wizard** 00:32
i seem to remember some talk of a possible mechanism to help those that got their validator mnemonic exposed... is there anything like that still being talked about or is that impossible?

**.paulharris** 00:33
i haven't seen anything concrete, but yes i'd be concerned if i was in that bucket

**schone_wizard** 00:33
yeah not the best bucket to be in for sure

**schone_wizard** 00:33
i was just curious if this is still a race to get your operation before the hacker

**.paulharris** 00:34
also a hard problem, i'm not sure if anyone is specifically investigating that... we've been mostly in the weeds looking at the implementation details

**schone_wizard** 00:34
i can imagine, you guys don't really have a lack of problems to tackle

**schone_wizard** 00:34
and its all very much appreciated

**.paulharris** 00:35
thanks 🙂

**schone_wizard** 00:35
is the eth1 address set going to be the same one used for the exit operation?

**schone_wizard** 00:35
one address for both partial and full

**.paulharris** 00:35
yep - and it can't execute EVM code when using that new op code, so that's probably worth being aware of

**.paulharris** 00:36
its a free op, so won't cost gas, but also restricted from running EVM... not sure the implications because i'm on the CL side, but it does sound important to know

**schone_wizard** 00:36
yes it does indeed

**schone_wizard** 00:37
are partial and full both currently slated for finding themselves into Shanghai or is only one of the two for now going to make it?

**.paulharris** 00:37
it's the 1 op from the EL side, so it'll just be what gets put into that list... currently both are slated for the same release on the CL side

**schone_wizard** 00:37
i understand

**schone_wizard** 00:38
thank you very much for answering all of these questions! really really appreciate it!

**.paulharris** 00:38
very welcome 🙂

**schone_wizard** 00:38
hope you have a nice rest of your day!

**.paulharris** 00:38
you too

**schone_wizard** 00:38
thanks!

**potuz** 18:58
<@199561711278227457> how can I run locally all of the CI for a spec-repo PR so that I stop spamming the CI runner?

**potuz** 22:15
Ah I think I got all CI but spectests passing. I won't fix tests unless that's the PR we're going with


### 2022-11-01

**parithosh** 09:05
There's a makefile in there, so you should be able to run `make citest fork=phase0` or so 😄

**jameshe5018** 15:05
Forgive me if i missed a discussion around this earlier
It was my understanding that the EF would be developing/extending the staking cli/withdrawal cli to produce the message+signature for the changeblstoexecution address call.
1. would the staking cli/withdrawal cli attach to a beacon node via webhook to call the beacon APIs directly for the changeblstoexecution ( similar to what ethdo does i think)
2.or would the withdrawal cli simply provide a json/yml file with the message+signature for clients to deal with sending to the beacon node?

**pietjepuk** 15:16
if 1 implies entering a mnemonic on a PC that is _not_ airgapped, I'd say at least provide option 2

**pietjepuk** 15:16
I think ethdo supports both ( https://github.com/wealdtech/ethdo/blob/master/docs/changingwithdrawalcredentials.md#basic-operation )

**jameshe5018** 15:21
ah cool thanks

**potuz** 16:00
not necessarily, ethdo can do this... I do agree that the `staking-cli` should **only** provide the JSON to send the beacon. Clients can write tooling to submit that JSON to the endpoint for those users that refuse to learn curl. `ethdo` already will do that.

**ethdreamer** 16:46
So looking at the operations in a block we have the following structure:
```
+--------------------------+--------------+
| operation                | model        |
+--------------------------+--------------+
| slashing                 | incentivized |
+--------------------------+--------------+
| attestation              | incentivized |
+--------------------------+--------------+
| deposit                  | forced       |
+--------------------------+--------------+
| exit                     | altruistic   |
+--------------------------+--------------+
| sync_committee           | incentivized |
+--------------------------+--------------+
| bls_to_execution_changes | altruistic   |
+--------------------------+--------------+
```

**ethdreamer** 16:46
I think all of these make sense *except* `bls_to_execution_changes`

**ethdreamer** 16:47
It's in a validator's interest to include maximum `exit` operations so they can earn more rewards

**ethdreamer** 16:49
But it's not *necessarily* in their interest to facilitate other validators withdrawing

**ethdreamer** 17:59
I've added a PR to `consensus-specs` to add in the `bls_to_execution_change` gossip topic. Welcome feedback:
https://github.com/ethereum/consensus-specs/pull/3075

**g11tech** 19:26
that should make the full withdrawals a priority 😆

**potuz** 20:29
nope, exiting is already enough for this, Mark's right that the incentives don't really match up, but the issue is that in principle this is a temporary situation, we will have all tooling not producing BLS validators anymore.

**ajsutton** 20:44
Also in the worst case a validator will eventually produce their own block and can include their `bls_to_execution_change` in that, so there's no ability to fully censor (nor is there any incentive to censor).

**g11tech** 20:47
right! yea there are enough altruist validators around (for e.g. operator vals run by client teams) for it to be real issue in the interim


### 2022-11-03

**marekm3498** 11:42
<@539495253418180618> I have a quick question about withdrawals in newPayload. In engine spec we have:
"- `withdrawals`: `Array of WithdrawalV1` - Array of withdrawals, each object is an `OBJECT` containing the fields of a `WithdrawalV1` structure." https://github.com/ralexstokes/execution-apis/blob/add-withdrawal-operations/src/engine/specification.md#executionpayloadv2

However, in EIP-4895 we have:
"The execution payload gains a new field for the withdrawals which is an RLP list of Withdrawal data."
https://eips.ethereum.org/EIPS/eip-4895#new-field-in-the-execution-payload-withdrawals

Should EL expect objects or rlp enoded array (like transactions)? I assume objects, but we want to be 100% sure 🙂 
cc: <@912415191067676693> <@792822129019584562>

**potuz** 11:58
cc <@308223150725005322>

**ralexstokes** 13:18
the format in the engine api is the “json rpc” format we use in that context 

so the EL will receive the data as an array of withdrawals where each field is listed separately in the json syntax 

when making an execution block as regards consensus, the withdrawals are RLP encoded just like transactions (and the rest of the block)

**ralexstokes** 13:19
this mirrors the current usage of the engine api while retaining backwards compatibility with the EL

**ralexstokes** 13:20
the transactions in the engine api are a bit of a special case and really just bc we kept them “opaque” to the CL — we can (and should imo) change this in the future

**ralexstokes** 13:21
no reason i can see to do the same with the withdrawals here, as the reasoning for txns was mainly to avoid making the decision on ssz vs rlp boundary decision

**marekm3498** 13:22
okay thx! 🙂

**rubo2** 13:30
the format in the engine api is the

**g11tech** 13:37
yes i got confused as well when i was tryying interop with <@360491619402776577> 's build, and post using this object format it went through

**potuz** 22:09
One of the nice things that happened with being bought by offchainlabs is that there's weekly shout-outs to acknowledge any achievement of members that you want to publicly recognize. I liked this practice so I'll use this space to give a shout out to <@415109946682769408> for being awesome! She fixed all tests in my PR before I even came back home!


### 2022-11-04

**ralexstokes** 19:48
https://github.com/ethereum/consensus-specs/issues/3079

**ralexstokes** 19:48
issue to discuss bounding the length of the validator scan per block

**ralexstokes** 19:52
this is the last thing i think is important to consider before "feature freezing withdrawals"

**ralexstokes** 21:15
https://notes.ethereum.org/@ralexstokes/B1RlKlXBj

**ralexstokes** 21:15
^ notes on extending the `staking-cli` to support `capella` withdrawal credential changes

**jgm** 22:01
You may or may not care, but `ethdo` already has this functionality https://github.com/wealdtech/ethdo/blob/master/docs/changingwithdrawalcredentials.md

**ralexstokes** 22:25
excellent! i still think we want to extend the `staking-cli` as a form of "offical" support for this use case

**potuz** 23:10
When I deposited I was very thankful that there were two independent implementations that computed the deposit data. I verified 1000 times that the deposit-cli and ethdo  returned the same values and both recovered the same accounts from the given mnemonic. I'll surely appreciate this again for withrawals


### 2022-11-05

**potuz** 09:56
<@539495253418180618> I have a question about the fork for Capella. According to the spec right now, the `latestExecutionPayloadHeader` is not changed, it uses therefore at the fork a Bellatrix Payload header. I think this needs to be corrected to have a `withdrawals_root=Root()`. Do you want me to add this to my PR or should I add a new issue?

**ralexstokes** 14:23
i can fix it, which file?

**potuz** 14:49
it's on fork.md

**potuz** 14:50
<@539495253418180618> sorry didn't get the ping. It's on fork.md

**potuz** 14:50
probably easiest to push to my PR that hasn't merged anyway


### 2022-11-06

**potuz** 01:07
Oh my bad, this is correctly stated in the current version, I didn't see it


### 2022-11-07

**ralexstokes** 22:24
opened a PR to add some prose/instruction around making a `BLSToExecutionChange` like we do with guiding a validator to make deposits

https://github.com/ethereum/consensus-specs/pull/3084

**ralexstokes** 22:24
PTAL, feedback around wording etc is appreciated

**potuz** 23:06
I've been thinking more about the issue of tooling, I'd be nice if tooling can in the same process of creating the message, check (under a flag) that these credentials can be recovered from a given private key. For example in my case I'm using the same mnemonic for my validator and my eth1 addresses, using simply different paths. It'd be nice to in the same command be able to specify the change and be sure that I own the new eth1 credentials

**jgm** 23:14
A generic "do you have the private key to this execution address" question isn't easy to answer.  I considered adding in a requirement to provide a signed message from the new withdrawal address, but there still isn't a widely-adopted way to create signed messages.

It's not a common case to use the ETH2 mnemonic to create ETH1 addresses (commonly the former comes from the deposit CLI and the latter from a hardware key, at least from those I have been talking to).

**potuz** 23:18
Yeah I can see it could be a problem but for validators in particular, many may want to do the same as me and use the same mnemonics.  True that signatures are an issue. To sign the message to beaconcha.in I had to do some magic to convince them that the geth signature was good


### 2022-11-08

**potuz** 18:22
<@539495253418180618> <@291925846556540928> the specs are being too verbose. Just wanted to clarify that adding the extra % and the semantics of the loop variable to be latest_validator_index, will still withdraw validator 1 first. The only way to start the fork at validator 0 would be to change also `upgrade_to_capella` and this is my objection that I wouldn't want to do that

**potuz** 18:22
I don't mind the first two changes though

**ralexstokes** 18:49
yeah i don't think starting at 1 vs 0 is a big deal

**potuz** 20:48
Will push these changes then in about an hour


### 2022-11-09

**.paulharris** 01:04
it'd be nice to start at 0 but its just way more complicated than it's worth imo

**.paulharris** 01:04
esp given the first sweeps are likely to be fast

**potuz** 15:27
<@291925846556540928> I'm lost, and you seem to be on the same page as <@539495253418180618> so surely I'm missing something here. The notion of `next_withdrawal_validator_index` does not make any sense to me, so renaming the variables that way seems confusing. But since eitherway seems like you want to change a two liner and not change the sweeping mechanism, feel free to push to my branch.


### 2022-11-10

**.paulharris** 01:35
that bit i get 🙂 if we make it named in that way, then we store the next one due to look at, then we can set it to 0 initially and have it process 0
basically the pre-increment vs. post-increment discussion

**potuz** 01:35
yeah I do not like that

**potuz** 01:35
but I won't fight over that

**.paulharris** 01:36
given its pre-increment vs. post increment im not going ot aruge either way, it's just semantics imo

**potuz** 01:36
well, in this particular case it means the beacon state holds the latest validator that withdrew, vs the next validator that we will try to see if it withdraws.

**.paulharris** 01:36
literally yep

**potuz** 01:37
I believe the former is an epsilon more clear

**potuz** 01:37
but it doesn't really matter

**.paulharris** 01:37
as long as its named either your way for what we do now, or we use next for the other method, i find it relatively clear

**.paulharris** 01:38
advantage of latest imo is its what we've actually done, as opposed to expressing a desire for what to do next

**.paulharris** 01:39
so latest to me is probably better in some ways, as we apply the modulo when we set the loop index, rather than when we figure out the next one... but again, its not something i've got strong opinions on

**.paulharris** 01:41
i suspect if someone actually has a strong opinion it will win this argument 🙂

**.paulharris** 01:41
<@340345049063882753> is always good with opinions... 😄

**ajsutton** 01:57
Eh. Next, last, whatever. It’s easy to write tests to make sure it’s handled right so it’s not something that’s going to cause issues I don’t think.

**.paulharris** 01:58
... if even Adrian doesn't care i'm out of strongly opinionated people to ask 🙂

**.paulharris** 03:09
actually looking at the code, it looks like `next_withdrawal_index` is the nonce, which is a little confusing i guess

**paulhauner** 04:13
I'm catching up on the withdrawals devnet plans! I understand there's talks of a new devnet starting soon, I'm wondering if there's hard/firm/soft consensus on (a) when and (b) queued/queueless.

I see a bit of a conundrum where we only have tests for queued (AFAIK), however queued is all but antiquated. It seems like we'd be losing ground by honing our queueless implmentation, just to throw it out. It also seems like a doomed plan to start an interop net without consensus tests (been there, done that).

**.paulharris** 04:14
we won't be ready to participate in a testnet starting without Potuz's PR... we're moving forward on the basis of it being what is going to be broadly accepted, and haven't got support for 1.3.0-alpha.0 version of withdrawals

**.paulharris** 04:16
if its not a fair assumption would be worth shouting as we're not far down the rabbit hole thus far 🙂

**paulhauner** 04:17
We have 1.3.0-alpha.0 but it never got to the stage of running against consensus tests before it was abandoned in favour of queueless. So, we effectively don't have 1.3.0-alpha.0 either.

We could be ready for a devnet next week with queueless, however I do recall us consensus devs swearing never again to interop without consensus tests.

**.paulharris** 04:18
we're possibly not far off that, hard to tell without the state ref tests if i've broken something else 😄

**paulhauner** 04:18
It seems like Prysm is team-queueless as well: https://discord.com/channels/595666850260713488/1031999860997619843/1040112926087979149

**.paulharris** 04:19
yep i think they're all in, so does seem like we should just press merge already 😄

**philngo** 04:20
<@792822129019584562> already implemented the queue, but after the last consensus call we seemed have have consensus on queueless so he started on the queueless implementation here: https://github.com/ChainSafe/lodestar/pull/4730

**paulhauner** 04:23
I understand that <@360491619402776577> has been hungry for a devnet. It seems sensible to me to get spec tests running before we do that. Otherwise we're wasting devops cycles and embarrassing ourselves.

Perhaps <@415109946682769408> has some ideas on when we might see tests? 🙏

**.paulharris** 04:24
it'd certainly give a lot more confidence

**terence0083** 04:33
From the 4844 implementer's call, Danny said it's on track to be merged today or tomorrow, I think we are almost there! 🤞

**philngo** 05:01
I don't know where this message ( https://twitter.com/vdWijden/status/1589931437507379204) from <@360491619402776577> and <@412614104222531604> is located, but a testnet is already in the works for today. <@792822129019584562> already did a small interop with lodestar-nethermind and lodestar-ethereumjs.

**mariusvanderwijden** 07:43
Yes, we tested interop between lodestar, prysm, geth, nethermind and ethereumjs

**potuz** 08:57
How did you test Nethermind? I've been trying for the last 3 days to do interop with it and I can't merge cause I can't get a single block. I don't know how to configure the genesis state of the clique network or there is some other configuration issue

**mariusvanderwijden** 09:03
<@758579010027782144> ran my test vector against nethermind

**potuz** 09:10
Ah oh, that's a different kind of interop then 🙂

**g11tech** 09:27
lodestar is interoping one o one with geth/ethereumjs/nethermind : check the CI run: https://github.com/ChainSafe/lodestar/actions/runs/3430273795/jobs/5717025529

**g11tech** 09:28
this section in particular
[attachment: image.png]

**marekm3498** 09:28
Moreover, <@792822129019584562> ran full interop with Nethermind 😉 <@755590043632140352> I was off, but I hope I will catch with Nethermind <> prysm problems soon

**g11tech** 09:29
every test is of two sections : part 1. is api stub part 2: is local interop 1:1

**g11tech** 09:31
this is the genesis: https://github.com/ChainSafe/lodestar/pull/4730/files#diff-edfae525f6b358cbc50a415e876dfac294152748a0f5f0916f5a50263502ade0 ( <@758579010027782144> has coded an equivalent genesis in this `nethermindeth/nethermind:withdrawals_yolo` image

**potuz** 09:31
We can't start with a merged state, so I need nevermind to start mining to merge before

**g11tech** 09:31
yes these are are post merge genesis tests

**potuz** 09:31
Surely this is a configuration issue unrelated to capella

**g11tech** 09:36
<@755590043632140352> whats going on with the next vs latest for validator index? because from the look of current diff of the PR, it looks the same to me

**g11tech** 09:37
i.e it would start the first probe from 1 than 0, despite rearranging the validator_index assignment

**g11tech** 09:37
( i seem to have missed all the action on this 😆 )

**potuz** 09:40
oh yeah, I really did think that Danny and Alex were asking to just rename the variables. Starting the sweep from zero requires a semantics change on the beacon state stored index: from "the last validator that withdrew", to "the next validator we will start sweeping from", which I don't particularly like. The next withdrawal index is really the next one. I guess If I had an order to choose would be

**potuz** 09:42
1- Name them both last (if we really want symmetry) and also start withdrawals from 1 (so withdrawals[0] does not exist, this is not nice)
2- Name withdrawals next, and validator index last as it was before 
3- name them both next. 
But whatever choice here is really something that I consider completely irrelevant so we should merge whatever is chosen and that's it. I think Danny is going to write a change for 3)  today, I can do it today too otherwise.

**g11tech** 09:44
yea , 3 looks fine to me but as you observed its not really a  big deal

**g11tech** 09:45
so lets just choose and go 🚀

**potuz** 11:05
Ok, I'm going to fix tests in my specs branch and push that. I think <@291925846556540928> is doing this on purpose to punish us for changing this while he was on vacations. I'll have to change prysm's implementation that already implemented the "last_validator_index" logic and is merged in develop 😦

**g11tech** 11:07
whats the new name?: next_validator_index?

**hsiaowei** 12:31
Yes, I'm keen to merge Potuz's PR asap and rebase 4844 PR  🥹

**hsiaowei** 12:34
I can provide test vector tarballs without 4844 clean-ups once the PR#3068 is merged

**potuz** 14:04
I think the PR is ready, i pushed the changes that Danny was requesting, I'm not sure if he agrees on the issue of the tests already covering balance changes on epoch transition, perhaps he wants something more explicit

**potuz** 14:05
The testvectors may need to be fixed to check that no validator is in active duties when fully withrawing

**ralexstokes** 14:18
i think it is possible to be in a sync committee while withdrawable

**potuz** 14:35
Not fully withrawable

**potuz** 14:37
Hmm, need to check the queue sizes and the spec actually 😦

**potuz** 14:45
nah, I don't think it's possible to be in a committee

**potuz** 14:46
validators in the committee are taken from the active validator set, and the MIN_VALIDATOR_WITHDRAWABILITY_DELAY is 256 epochs

**ralexstokes** 14:46
i will also double-check

**.paulharris** 21:26
you can't be in a sync comittee once exited...

**ajsutton** 21:41
You can if you were scheduled to be in the committee before you exited (and if the exit queue is less than 2 days).

**.paulharris** 21:42
..so basically we're relying on the withdrawal delay, but that's still plenty right?

**.paulharris** 21:43
i had a quick look, will dig more

**potuz** 22:50
Just to keep information in one place: Danny noticed that the next sync committee is decided two periods in advance


### 2022-11-11

**ethdreamer** 00:16
So while implementing `capella` and reasoning about the `builder-spec` I realized we don't even need to transmit the `Withdrawal`s in the beacon blocks. I've made a PR to `consensus-specs` to discuss this.
https://github.com/ethereum/consensus-specs/pull/3092

**jgm** 07:44
`ExecutionPayloadHeader` only uses a root of withdrawals and not the list itself?  That's ugly.

**jgm** 07:46
How would a system that doesn't have direct access to state (_e.g._ Vouch) be able to obtain the withdrawals from the root?

**sproul** 09:25
You could lookup the full block or sign the full block if desired (when not using a builder).

What do you imagine Vouch using the withdrawals for? Choosing between competing blocks?

**potuz** 10:27
that's a pretty unfair competition: at most one such block is valid

**g11tech** 10:29
we don't even need withdrawals root in the block 😆

**g11tech** 10:30
the payload's state root + beacon states balances (i.e. beacon's stateroot) 100% cover the withdrawal effects

**jgm** 10:49
How would the execution node know which balances to increment if the data is not in the execution payload?

**sproul** 11:00
if the blocks are built on different parents they could have different withdrawals, but they’d likely also have very different attestations and the one attempting a re-org would probably pay more

not sure if Vouch considers this (yet)

**sproul** 11:01
there could be an “extended payload” that contains the actual withdrawals, but it’s quite ugly from a spec PoV so IMO we should keep the withdrawals in the block

**potuz** 11:05
Oh lord I do hope that vouch is not playing with reorging 🙂

**g11tech** 12:25
because the beacon node can calculate expected ~~balances~~ withdrawals and send to the engine

**g11tech** 12:26
they are totally derivable from the beacon state

**jgm** 12:52
No, but we do have to suffer beacon nodes having differences of opinion.

As for looking up the full block, hard to do when it's still a proposal.

**potuz** 13:04
I think you guys must be talking about different things: the execution node surely needs the withdrawals to actually pay the ETH1 addresses

**potuz** 13:05
But is there an actual application for `vouch` knowing what are the withdrawals that will be included?

**g11tech** 13:13
yes, but it can be generated locally by the beacon node before it calls execution engine new payload

**g11tech** 13:13
using get expected withdrawals on the pre state

**jgm** 13:16
It allows us to sanity check the values.

**g11tech** 13:25
had some success in a lodestar<>geth, lodestar<>nethermind test , geth/nethermind seems to accept each others payloads so a +ve step
[attachment: image.png]
[attachment: image.png]

**g11tech** 13:26
thanks to <@412614104222531604> for persisting and testing out this configuration

**g11tech** 13:28
we verified that the validatorindex started from 0 (this lodestar image had latest spec changes) and looped back after some time

**ralexstokes** 15:53
it seems like a fine optimization to simply compare the hash tree root *but* i am pretty strongly against changing the spec in this way as it is a departure from what we 'expect' -- i.e. just having the data in the block

**g11tech** 16:35
we ( <@412614104222531604> + I ) just tested a full withdrawal

**g11tech** 16:36
and the balance updated 32 eth (though seems like validator still getting some rewards post withdrawal as we shortened the exit/withdraw ability window)

**barnabasbusa** 16:36
```json
{
  "data": {
    "index": "225",
    "balance": "3016",
    "status": "withdrawal_done",
    "validator": {
      "pubkey": "0x8ac4e901db208ba51b61e31a983870dce108214e8a23a4eb1d6f8ed11921084e5aa2052dd190341cbd373753913a3ae8",
      "withdrawal_credentials": "0x01dd0712bfc68f5baf52140367fe90bddf88197a5bb706bf234b502228f5dddd",
      "effective_balance": "0",
      "slashed": false,
      "activation_eligibility_epoch": "0",
      "activation_epoch": "0",
      "exit_epoch": "7",
      "withdrawable_epoch": "8"
    }
  },
  "execution_optimistic": false
}
```

**barnabasbusa** 16:36
"withdrawal_done"

**g11tech** 16:37
right!

**g11tech** 16:37
awesome

**g11tech** 16:37
its balance should be 0 though

**barnabasbusa** 16:37
effective balance 0

**g11tech** 16:37
seems like it still getting some reward

**g11tech** 16:38
balance itself should be 0

**g11tech** 16:38
but thats ok, for a normal withdrawal it won't be a issue

**barnabasbusa** 16:38
balance might be leftover from last skimming ?

**g11tech** 16:38
no, balance goes to 0

**g11tech** 16:39
balance is now 2226, so another clearing round happened and then it again got something

**g11tech** 16:39
lets leave it, by tomorrow it should be/stay at 0 balance

**barnabasbusa** 16:40
bit weird.

**g11tech** 16:40
curl http://127.0.0.1:4000/eth/v1/beacon/states/head/validators/0x8ac4e901db208ba51b61e31a983870dce108214e8a23a4eb1d6f8ed11921084e5aa2052dd190341cbd373753913a3ae8
{"data":{"index":"225","balance":"0","status":"withdrawal_done","validator":{"pubkey":"0x8ac4e901db208ba51b61e31a983870dce108214e8a23a4eb1d6f8ed11921084e5aa2052dd190341cbd373753913a3ae8","withdrawal_credentials":"0x01dd0712bfc68f5baf52140367fe90bddf88197a5bb706bf234b502228f5dddd","effective_balance":"0","slashed":false,"activation_eligibility_epoch":"0",

**g11tech** 16:40
balance 0 now

**g11tech** 16:40
no thats ok, its still part of sync committee most likely

**barnabasbusa** 16:40
ahh right

**g11tech** 16:40
because we shortened the windows

**barnabasbusa** 16:54
<@577788234810130432> feel free to ask your questions here.

**barnabasbusa** 16:54
or join in for the voice call

**qu0b** 16:55
<a:graphwave:780160449115062282> hey, quick question - do the withdrawals get included in a block?

**barnabasbusa** 16:57
<@792822129019584562> joining for the call?

**g11tech** 16:59
yes

**g11tech** 16:59
in party lounge?

**barnabasbusa** 17:00
yeah

**barnabasbusa** 17:00
```withdrawals-bootnode-1    ansible_host=161.35.69.12
withdrawals-lodestar-geth-1    ansible_host=161.35.73.93
withdrawals-prysm-nethermind-1    ansible_host=161.35.78.101
withdrawals-prysm-geth-1    ansible_host=161.35.78.148
withdrawals-lodestar-nethermind-1    ansible_host=161.35.78.23```

**barnabasbusa** 17:03
<@792822129019584562> do I have to have `--eth1 false`  ?

**g11tech** 17:03
not if we are mining first

**barnabasbusa** 17:08
are we gonna be mining?

**g11tech** 17:08
yes as of the current design

**qu0b** 17:09
do you have a link to the busanet config?

**g11tech** 17:09
not sure yesterday there was talk of switching miner off/on

**barnabasbusa** 17:10
do you need genesis.ssz?

**qu0b** 17:12
no, this <https://github.com/gobitfly/eth2-beaconchain-explorer/blob/master/config/sepolia.chain.yml>

**barnabasbusa** 17:18
```    "config": {
        "chainId": int(data['chain_id']),
        "homesteadBlock":0,
        "eip150Block":0,
        "eip155Block":0,
        "eip158Block":0,
        "byzantiumBlock":0,
        "constantinopleBlock":0,
        "petersburgBlock":0,
        "istanbulBlock":0,
        "berlinBlock":0,
        "londonBlock":0,
        "mergeForkBlock":0,
        "arrowGlacierBlock":0,
        "grayGlacierBlock":0,
        "shanghaiBlock": int(data['genesis_timestamp']) + int(data['genesis_delay']) + (int(data['capella_epoch']) * 32 * int(data['sec_per_slot'])),
        "terminalTotalDifficulty":9
    },```

**barnabasbusa** 17:19
```    "name": "Testnet",
    "engine": {},
    "params": {
        "gasLimitBoundDivisor": "0x400",
        "registrar": "0x0000000000000000000000000000000000000000",
        "accountStartNonce": "0x0",
        "maximumExtraDataSize": "0xffff",
        "minGasLimit": "0x1388",
        "networkID": hex(int(data['chain_id'])),
        "MergeForkIdTransition": "0x0",
        "eip150Transition": "0x0",
        "eip158Transition": "0x0",
        "eip160Transition": "0x0",
        "eip161abcTransition": "0x0",
        "eip161dTransition": "0x0",
        "eip155Transition": "0x0",
        "eip140Transition": "0x0",
        "eip211Transition": "0x0",
        "eip214Transition": "0x0",
        "eip658Transition": "0x0",
        "eip145Transition": "0x0",
        "eip1014Transition": "0x0",
        "eip1052Transition": "0x0",
        "eip1283Transition": "0x0",
        "eip1283DisableTransition": "0x0",
        "eip152Transition": "0x0",
        "eip1108Transition": "0x0",
        "eip1344Transition": "0x0",
        "eip1884Transition": "0x0",
        "eip2028Transition": "0x0",
        "eip2200Transition": "0x0",
        "eip2565Transition": "0x0",
        "eip2929Transition": "0x0",
        "eip2930Transition": "0x0",
        "eip1559Transition": "0x0",
        "eip3198Transition": "0x0",
        "eip3529Transition": "0x0",
        "eip3541Transition": "0x0",
        "eip4895TransitionTimestamp": hex(int(data['genesis_timestamp']) + int(data['genesis_delay']) + (int(data['capella_epoch']) * 32 * int(data['sec_per_slot']))),
        "terminalTotalDifficulty":"0x9"
    },```

**mariusvanderwijden** 17:19
shanghaiBlock -> shanghaiTime

**mariusvanderwijden** 17:20
<@412614104222531604>

**g11tech** 17:29
cc <@360491619402776577>

**barnabasbusa** 17:29
<@360491619402776577>

**mariusvanderwijden** 17:30
Thanks

**barnabasbusa** 17:41
genesis at 1668188441 + 1000 = 1668189441  (2022-11-11 17:57:21 +0000 UTC)

**barnabasbusa** 17:44
```processing mnemonic 0, for 500 validators
...validator 100/500
...validator 200/500
...validator 300/500
...validator 400/500
...validator 500/500```

**ralexstokes** 17:52
FYI https://github.com/ethereum/consensus-specs/pull/3095

**barnabasbusa** 17:57
http://161.35.69.12:3334

**barnabasbusa** 18:12
Shanghai:  Friday, 11 November 2022 19:37:27 (1668191847)

**g11tech** 18:15
[attachment: image.png]

**g11tech** 18:16
[attachment: image.png]

**barnabasbusa** 18:17
<@360491619402776577> added your keys

**mariusvanderwijden** 18:17
thx

**barnabasbusa** 18:18
<@&652918665943056397> is anyone around?

**mariusvanderwijden** 18:18
```
022-11-11 18:13:50.4621|Processed block 1 (0x0a6a51...39beb5) is invalid: 
2022-11-11 18:13:50.4621|- hash: expected 0x81b89fcfa811b07c9a40228b4a6dbbea0cbb9de829ba2c16744807e268d2e5a0, got 0x0a6a51479fcb7ce9c7b9dfb4fd0515cea45a70d0f3d0ddd7fffa5e9f9339beb5 
2022-11-11 18:13:50.4621|- state root: expected 0x58f397226d7b9bebb9533294102ed5382e729bc23d54af3d41a6859683063fd4, got 0x5c9ba34f1167c7f2ccb56623667e04f2d3e769148d181f4a51484e14b3ced910 
2022-11-11 18:13:50.4621|Processed block is not valid 1 (0x81b89fcfa811b07c9a40228b4a6dbbea0cbb9de829ba2c16744807e268d2e5a0) 
2022-11-11 18:13:50.4625|Suggested block TD: 131073, Suggested block IsPostMerge False, Block TD: 131073, Block IsPostMerge False 
```

**mariusvanderwijden** 18:20
This is the block on geth:
```
> eth.getBlock(0x1)
{
  baseFeePerGas: 875000000,
  difficulty: 131072,
  extraData: "0xd883010b00846765746888676f312e31382e38856c696e7578",
  gasLimit: 4198399,
  gasUsed: 0,
  hash: "0x81b89fcfa811b07c9a40228b4a6dbbea0cbb9de829ba2c16744807e268d2e5a0",
  logsBloom: "0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
  miner: "0xb02a2eda1b317fbd16760128836b0ac59b560e9d",
  mixHash: "0x7ec94cb5544bb62a5aec37f0b29367d0d91a44a74df1a19e65c3c88d3c8888df",
  nonce: "0x789ea841983c15b2",
  number: 1,
  parentHash: "0xcaaa2b228f183dabc91e49646cf9c734ead24450c2fd5adf48a7af143554d559",
  receiptsRoot: "0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421",
  sha3Uncles: "0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347",
  size: 541,
  stateRoot: "0x58f397226d7b9bebb9533294102ed5382e729bc23d54af3d41a6859683063fd4",
  timestamp: 1668190232,
  totalDifficulty: 131073,
  transactions: [],
  transactionsRoot: "0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421",
  uncles: []
}
```

**mariusvanderwijden** 18:23
```
ERROR[11-11|18:23:21.367] 
########## BAD BLOCK #########
Block: 31 (0x0c2862654472d5b627b610e0c9d56824da5557482ff61c574855a78bd6126212)
Error: invalid withdrawalsHash: have 0xd2f953d6c402faf0df0b89a1670aa3d350ce63a4533d5e161ed972051bc12091, expected nil 
Platform: geth (devel) go1.18.8 amd64 linux
VCS: f0248d23-20221110
Chain config: &params.ChainConfig{ChainID:1337803, HomesteadBlock:0, DAOForkBlock:<nil>, DAOForkSupport:false, EIP150Block:0, EIP150Hash:0x0000000000000000000000000000000000000000000000000000000000000000, EIP155Block:0, EIP158Block:0, ByzantiumBlock:0, ConstantinopleBlock:0, PetersburgBlock:0, IstanbulBlock:0, MuirGlacierBlock:<nil>, BerlinBlock:0, LondonBlock:0, ArrowGlacierBlock:0, GrayGlacierBlock:0, MergeNetsplitBlock:<nil>, ShanghaiTime:<nil>, CancunBlock:<nil>, TerminalTotalDifficulty:9, TerminalTotalDifficultyPassed:false, Ethash:(*params.EthashConfig)(nil), Clique:(*params.CliqueConfig)(nil)}
Receipts: 
##############################
  
WARN [11-11|18:23:21.367] NewPayloadV1: inserting block failed     error="invalid withdrawalsHash: have 0xd2f953d6c402faf0df0b89a1670aa3d350ce63a4533d5e161ed972051bc12091, expected nil"
```

**mariusvanderwijden** 18:24
ShanghaiTime:<nil>,

**barnabasbusa** 18:25
<@360491619402776577> `cat ~/customer_config_data/genesis.json | grep shanghai`

**mariusvanderwijden** 18:30
> ShanghaiTime        *big.Int `json:"shanghaiBlock,omitempty"`

**qu0b** 18:35
```
devops@withdrawals-bootnode-1 ➜  eth2-beaconchain-explorer git:(feature/testnet) ✗ sudo docker run -d -p 127.0.0.1:6379:6379 redis:7
8a4d9365d5d4b2556c9f5477f48bbf194b08fd8184635b8cbe12c0e00003359e
docker: Error response from daemon: driver failed programming external connectivity on endpoint intelligent_wescoff (223f477d0dc788ce3cb3b3ddc7e317918b2ced1b47b53ab77209964be6b67112):  (iptables failed: iptables --wait -t filter -A DOCKER ! -i docker0 -o docker0 -p tcp -d 172.17.0.2 --dport 6379 -j ACCEPT: iptables: No chain/target/match by that name.
 (exit status 1)).```
any idea why I can't start redis?

**mariusvanderwijden** 18:41
>                              
> INFO [11-11|18:39:09.802] Writing default main-net genesis block

**mariusvanderwijden** 18:43
For next tries to start the miner:
```
docker exec -it execution /bin/sh
geth attach eldata/geth.ipc
miner.setEtherbase("0xb02A2EdA1b317FBd16760128836B0Ac59B560e9D")
miner.start(1)
```

**barnabasbusa** 18:45
Nuking both testnets now for the weekend

**barnabasbusa** 18:46
We try again on monday

**skylenet** 19:47
Seems like "DOCKER" chain on iptables got nuked by something else. Restarting the docker daemon normally fixes this as it will set up this iptables chain on start. `systemctl restart docker`

**marekm3498** 23:51
yes, so we rejected the block and geth accepted?


### 2022-11-12

**barnabasbusa** 07:49
We had a little incident with how the geth shanghai fork is called, causing bad blocks. We will try again on Monday.


### 2022-11-14

**gezero** 17:18
sorry for bothering you here with this. What is the agreement on the EL forking on timestamp vs on block number for shanghai?

**gezero** 17:19
how does it get mentioned in the genesis file?

**barnabasbusa** 17:54
Nethermind has a flag `"eip4895TransitionTimestamp": "0x63724b60"`, which is basically epoch time converted to hex. Geth has `"shanghaiBlock": 1668434784`, which is also refers to actual epoch time and not a block (even tho the name has block in it, its more of a requirement of geth to use a "block" name.

**ethdreamer** 21:14
So I'm lookin at the `EngineAPI` change. Particularly this comment:
https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#specification-3

> If withdrawal functionality is activated, client software **MUST** return error `-38003: Invalid payload attributes` if `payloadAttributes.withdrawals` is `null`. Similarly, if the functionality is not activated, client software **MUST** return `error -38003: Invalid payload attributes` if `payloadAttributes.withdrawals` is not `null`. Blocks without withdrawals **MUST** be expressed with an explicit empty list `[]` value.

I'm interpreting this to mean that before the `Capella` fork, we must set `payloadAttributes.withdrawals` to `null` and after it must be a list, which may be empty

**ethdreamer** 21:16
Is that a correct interpretation?

**ethdreamer** 21:20
I ask because if this is a correct interpretation, this implies that we're basically replacing `engine_forkchoiceUpdatedV1` with `engine_forkchoiceUpdatedV2` even before the `Capella` fork.

There's some coordination around doing that.. we'd need to ensure all the execution clients support `engine_forkchoiceUpdatedV2` before the consensus clients could start using it..

**ajsutton** 21:40
The idea is that you can indeed replace it like that. The piece that's currently missing is that there will be a new method you can call to get a list of supported engine APIs and so you can easily check if V2 is supported or not before enabling it (you can do the same thing by detecting a method not found kind of error as well without it).  Of course you'll want to know that method exists etc...

For now in Teku we're planning to use V1 on any network where Capella isn't scheduled and V2 on any where it is. That way all the existing networks keep using V1 but Capella testnets will use V2 even before Capella actually activates so that functionality is tested.  We may need to tweak that before we start scheduling Capella on long lived testnets to avoid issues if people upgrade Teku before their EL but it depends a bit on how the EL support landscape looks at the time.

**ethdreamer** 21:41
ah perfect, thank you!

**ethdreamer** 22:58
Petition to make the
> new method you can call to get a list of supported engine APIs
super simple.

Like can we just make it return a version number and not have to enumerate every supported method explicitly?

If you say you support version `N` that means you support ALL the `VN` methods; you don't have some weird situation where you support `engine_forkchoiceUpdatedV2` but you don't support `engine_newPayloadV2`..

**ajsutton** 23:02
In discussions at devcon we settled on listing the specific supported methods. You can always map that to a simple value (ie if you don't support V2 of everything just use V1 everywhere) or you can be more selective (forkchoiceUpdatedV2 is really important to me but I just use newPayloadV1 all the time).  For Capella either approach works out the same really, but when there are non-hard-fork related changes (eg returning the amount of tips in a new block) the additional selectiveness of listing each method can be quite useful.

Plus it avoids a lot of the messiness that happens with things like the eth sub-protocol where only a version is specified and then every change has to be supported in order and all at once which doesn't always fit well.

**ajsutton** 23:04
The other factor is that EL's largely already have a way of listing the methods they support - it's used by things like `geth attach` to provide autocompletion. Just not currently available on the engine API as far as I know.

**ethdreamer** 23:09
> EL's largely already have a way of listing the methods they support
this is the `rpc_modules` method and the response from this method looks like:
```
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "admin": "1.0",
    "eth": "1.0",
    "net": "1.0",
    "rpc": "1.0",
    "web3": "1.0"
  }
}
```
So even in this case, the different modules represent a collection of methods that are all implemented and the version numbers represent methods updated to their latest version as well

**ethdreamer** 23:09
they don't explicitly enumerate every method and every version of every method

**ajsutton** 23:10
hmm, interesting. I thought it was more detailed than that but I must have misremembered.

**ajsutton** 23:12
I'm not particularly strongly opinionated about which way the api should be designed to be honest. But I lean towards providing more information since it increases flexibility and you can still easily emulate a lower-resolution version (ie by considering "V2" supported only if all V2 methods are listed).

**ethdreamer** 23:24
Let's define this question better.. the question is:

Do we want to create a concept of a group of methods?

If we do, then the supported API can be expressed by enumerating the supported groups instead of enumerating every supported method.

Either answer is maximally flexible and can express any API since the group case can emulate the non-group case by having every method be alone in its own group.

**ethdreamer** 23:28
So far, the API methods we've got are conducive to groups. But as you said:
> when there are non-hard-fork related changes (eg returning the amount of tips in a new block)
If we support grouping by version number, then this change might be alone in its own version number (e.g. `engine_getPayloadV4`).

**ethdreamer** 23:33
and the `engine_supportedVersionsV5` response might be something like:
```
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": [1, 2, 3, 4, 5]
}
```

**ajsutton** 23:34
Well it's only maximally flexible if the set of APIs in a group are what you actually want and they are all supported together.

**ajsutton** 23:34
And currently we're versioning each method independently so saying "2" is supported doesn't provide enough info because there may be new V2 methods added later.

**ethdreamer** 23:38
Wouldn't we have not made that decision yet? We've never added additional `V1` methods and we have now added `V2` methods for the first time. Since we haven't shipped `V2` yet we could still add methods to it, but if we did ship and we adopted this understanding of version numbers, then we would enforce that new methods be added as `V3`

**ajsutton** 23:41
I mean we could require adding a new version of every method for every change we make but it seems like an overly disruptive approach that generates a heap of extra code just to get a "simpler" versioning scheme.  I'm not really seeing what it would buy us.

**ajsutton** 23:55
We could tag the engine API at a certain point and give it a release number which would enable that kind of versioning though without necessarily needing to move every API to V2 at the same time.

**ajsutton** 23:56
Overlap in overall version and method specific version numbers could create confusion but we could always use letter for the overall version or something like that.

**ethdreamer** 23:57
I'm using version numbers as our concept of groups. The Ethereum RPC API has `modules` for their concept of groups.

It would not require "a new version of every method for every change"
We are still going to be using `engine_exchangeTransitionConfigurationV1` even after the engine API has reported that it supports `V2`, because that method didn't change in `V2`

It would only require a new version number when the engine API changes. Whether that change adds a single method or a bunch of new methods. I also think this lends itself naturally to splitting up the `specification.md` file into versions the same way we split the spec up into forks.

> I'm not really seeing what it would buy us.
So if we take that approach, the response to `engine_supportedAPIVersions` could be:
```
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": [1, 2]
}
```
instead of:
```
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": [
    `engine_newPayloadV1`,
    `engine_newPayloadV2`,
    `engine_forkchoiceUpdatedV1`,
    `engine_forkchoiceUpdatedV2`,
    `engine_getPayloadV1`,
    `engine_getPayloadV2`,
    `engine_exchangeTransitionConfigurationV1`
}
```

**ajsutton** 23:58
The second response seems a lot better to me though. It provides more accurate information and is self describing.  We don't have a reason to minimise data here and don't expect the supported method list to become particularly big.

**ethdreamer** 23:58
the second response gets longer and longer as we add changes

**ajsutton** 23:59
You'd be dropping support for old versions of methods though.

**ethdreamer** 23:59
no because it reported that it supports the old version

**ethdreamer** 23:59
but it does allow the engine to drop the old version if it wants

**ajsutton** 23:59
But you wouldn't support all old versions in practice. Particularly since in many cases they wouldn't work with new forks.


### 2022-11-15

**ajsutton** 00:00
ie forkchoiceUpdatedV1 is useless once Capella ships.

**ethdreamer** 00:04
that's a good point

**ethdreamer** 00:05
i was mainly thinking that this would simplify the logic in the consensus side for determining which method to call.

**ajsutton** 00:09
It depends how you look at it really.  If your CL code is setup to treat all methods as a single group then having it reported as a single group is easier - if they're more independent it's easier to have the independent list.

**.paulharris** 00:36
even if we could query 'is this specific method supported' would be a plus...

**.paulharris** 00:37
but i think an array of supported functions is what i'd ideally like

**sproul** 01:11
I was on team version-bundling, but I'm feeling persuaded by the individual method argument. I think it's not too much complexity

**sproul** 01:11
Churning the whole API with each release would be quite annoying

**sproul** 01:12
and we may as well stay consistent with the beacon-APIs way of doing things

**potuz** 22:56
What we're doing to avoid any problems until the last minute is call V1 right up to the fork, and start calling V2 at the fork

**ajsutton** 23:16
Yeah that works fine. Personally I like finding problems as far before the fork as possible but there's a benefits to both approaches. 🙂


### 2022-11-16

**tbenr** 10:16
Hey, one question. When we do the state upgrade (applies to Capella as well as Eip4844) we should set in the new Capella latest ExecutionPayloadHeader. So it needs to be upgraded too. We should set new fields with ZERO values, right?

**tbenr** 10:20
ah yes, i see it in the spec https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/fork.md

**tbenr** 10:21
never mind

**ethdreamer** 16:22
Okay now this is an entirely different discussion

But I'm wondering why the execution API is designed so that you can call the new `V2` methods before the fork?

**ethdreamer** 16:33
As currently written, the definition of `ExecutionPayloadV2`:
https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#executionpayloadv2
contradicts the specification of `engine_newPayloadV2`:
https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#specification-1

The specification of `engine_newPayloadV2` implies that the `withdrawals` field is not an `Array of WithdrawalV1` but an `Option<Array of WithdrawalV1>` because the field can be `null`. It heavily implies that a `ExecutionPayload::Merge` serializes to an `ExecutionPayloadV2` by setting `withdrawals` to `null` while an `ExecutionPayload::Capella` serializes to an `ExecutionPayloadV2` by setting `withdrawals` to `non-null`

I say heavily implies because it doesn't explicitly say that, instead saying to you `null` or `non-null` depending on "if withdrawals are activated" which I assume is a statement about what fork the payload belongs to and not a statement about whether we've enabled withdrawals functionality on that testnet (because some 4844 testnets will disable withdrawals)

**ethdreamer** 16:50
While the specification of `engine_newPayloadV2` seems to give strict requirements for how an `ExecutionPayload::Merge` and an `ExecutionPayload::Capella` should serialize into an `ExecutionPayloadV2`, the same requirements are NOT included in the specification of the response from `engine_getPayloadV2`, which returns an `ExecutionPayloadV2`.

So exactly how the consensus client is supposed to know which fork to deserialize the `ExecutionPayloadV2` into is not defined

**ralexstokes** 16:51
the idea is that users can upgrade w/o worrying about the fork timing

**ralexstokes** 16:51
devs cut release, users upgrade and have the new logic but if it is called before there are any withdrawals, the API needs to represent that somehow

**ralexstokes** 16:53
hmm i don't follow about your point for the `newPayloadV2` spec vs `getPayloadV2` spec

**ralexstokes** 16:54
we can add a note about handling the empty vs null withdrawals?

**ethdreamer** 16:56
by `Merge` I mean the `Bellatrix` fork, and by `Capella` I mean the the fork where withdrawals are activated, even if we've disabled them for `4844` testing by making `get_expected_withdrawals` always return `[]`
okay a couple direct questions:
1) by "if withdrawals are activated" does the API mean "if this is an `ExecutionPayload::Capella` and not an `ExecutionPayload::Merge`"

**ralexstokes** 16:59
i'd say so

**ethdreamer** 16:59
this was my second direct question:

There appears to be an implied requirement on the execution side that the `ExecutionPayloadV2` returned by `engine_getPayloadV2` set `withdrawals` to `null` if this is a `ExecutionPayload::Merge` and set `withdrawals` to `non-null` if this is an `ExecutionPayload::Capella`

**ethdreamer** 17:00
The answer to this question has implications for how the consensus side deserializes the payload so I'd say this requirement should be made explicit if it's real. And perhaps both specifications should speak in terms of forks instead of in terms of "if withdrawals are enabled"

**ralexstokes** 17:05
sure, you are interpreting the current spec correctly

**ralexstokes** 17:05
i can make a PR to make that part clearer on `getPayload`

**ethdreamer** 17:13
Okay then this also has implications for future forks. Lets suppose `4844` is not included into `Capella` and is instead its own fork. In that case there will be an `ExecutionPayloadV3` with new fields that are nullable. There will be corresponding `engine_newPayloadV3` and `engine_getPayloadV3` requests.

The question is, will the new `V3` objects and methods (`newPayloadV3`,`getPayloadV3`,`ExecutionPayloadV3`) be designed so that:

1) it can handle all 3 forks, `ExecutionPayload::Merge`, `ExecutionPayload::Capella` and `ExecutionPayload::4844` 
2) it will only handle `ExecutionPayload::Capella` and `ExecutionPayload::4844`.

**ethdreamer** 17:13
the difference between `1` and `2` is whether or not `withdrawals` will be a nullable field in `ExecutionPayloadV3`

**ethdreamer** 17:14
The answer to this question again has implications for how the consensus side will serialize and deserialize the objects

**ralexstokes** 17:18
i'd say v3 assumes withdrawals are always there

**ralexstokes** 17:22
you think a PR to clarify `getPayloadV2` is helpful <@554799849288105986> ?

**ethdreamer** 18:12
Yeah I think that would be good.

**ajsutton** 21:02
I'd have said that V3 should be designed to work with all hard forks. Otherwise you can't ever drop support for earlier versions and we wind up carrying a heap of legacy APIs around forever.

ie the reason you can call V2 prior to Capella activating isn't really about ease of deployment, it's so that post-Capella we can remove V1 entirely.


### 2022-11-17

**.paulharris** 01:40
i dont suppose anyone has notes on running geth with CL to play with withdrawals?

**siladu** 02:16
There's this https://hackmd.io/-7X3aN3KRvOcY2TsDbFcvQ

**.paulharris** 02:21
that looks pretty awesome! thanks

**barnabasbusa** 09:45
Feel free to ping me if you feel like you have something ready to be tested. I'm running lodestar now with geth/nethermind/besu successfully past shanghai.

**.paulharris** 09:46
im stuck trying to connect to geth, so it may be nearing that point

**.paulharris** 09:47
the main problem i have is teku has a 'minimal' but not an 'interop' like the above describes

**barnabasbusa** 09:47
Are you trying to get started from a merged genesis ?

**.paulharris** 09:48
no i basically did the same as the hackmd, with 4 slots per epoch and go through each transition

**.paulharris** 09:48
but never get the EL doing anything, which im fairly sure is me failing to use geth more than anything

**barnabasbusa** 09:48
Prysm goes through all the steps as they can't (yet) start from a merged genesis file, however teku can.

**.paulharris** 09:48
oh! hrm i wonder how i make that work

**barnabasbusa** 09:49
Got some time now to test things out? I can give you a hand.

**.paulharris** 09:49
yep tha'ts my current obsession..

**barnabasbusa** 09:49
Lets hop into a call.

**m.kalinin** 13:29
We can remove `V1` after the fork next to Capella, i.e. after `V3` takes over `V2`. `Vn` supporting all previous versions sounds like unnecessary spec and engineering overhead to me

**m.kalinin** 13:32
I thought that it is just easier for CL to use `V1` and then completely switch to `V2` once it is available and do not care about block is after or before the fork when CL needs to call `newPayload`.

**m.kalinin** 13:38
From the spec perspective, `V2` not backwards compatible to `V1` would be cleaner. And if there is no engineering gain in backwards compatibility then we should not aiming to do so. I don't think supporting two separate versions at the same time is somewhat complicated

**ethdreamer** 17:57
I also agree this may be the right approach. Something has to delineate which fork the `ExecutionPayload` is deserialized into.

It's bad design to do it by whether or not some of the fields are null. In the future we might have fields that can reasonably be null without changing the fork.

The way this is handled in the beacon API is to add a header with the fork info.
Or if we don't deprecate the different endpoint versions, we know that each endpoint only deserializes into two possible forks.

**ethdreamer** 17:59
I'm not strictly against making the future endpoints handle all forks so we can deprecate old versions, but I think if we make that decision, we should make the API more explicit about which fork to deserialize into.

**potuz** 18:31
<@539495253418180618> <@291925846556540928> I'm just reading the notes from Ben on the call. I see there's discussion about whether or not we can be stuck if we don't advance the pointer. As I noted in the PR we definitely will get stuck if all validators in the sweep are actually withrawn. If the bound is added then we need to update the pointer, that's a must

**ajsutton** 20:53
But if we always use V1 to import Bellatrix blocks we'd have to keep it around forever to support nodes stepwise syncing through Bellatrix. So we can only remove older versions if the new versions can be used in their place.

**ethdreamer** 20:55
Yes. I agree that's not ideal. I'm saying we could allow the new endpoints to be compatible with all forks, but we should add a field to be explicit about what fork the block belongs to.

**ajsutton** 20:56
Yeah I'm happy to have a field defining the milestone if that's helpful.  The CL should always know what milestone it expects based on the slot involved (and it always initiates calls so I think that works pretty neatly).  The EL though would have to parse out the timestamp from newPaylad requests and forkchoiceUpdated probably can't know reliably. So yeah, a field would very likely be useful.

**ethdreamer** 20:56
the beacon API already deos this:
`/eth/v2/beacon/blocks/{block_id}`
```
{
  "version": "phase0",
  "execution_optimistic": false,
  "data": {
        ...
    }
}
```

**ethdreamer** 21:00
Yeah that's one way around this, or including the fork in the `PayloadAttributes` as there is a natural flow:
`PayloadAttributes`->`PayloadId`->`ExecutionPayload`

Either of these would work but they're like hacking around deficiencies in the API instead of just making it explicit which I think is a better option

**ajsutton** 21:04
Yep, I'm totally on board with adding a field listing the milestone if it's at all useful and I believe it will be - was just thinking out loud about where it may become needed given we didn't hit any issues with knowing the milestone involved while using V2 for everything on Teku. 

My only real argument is that we have to be able to use the latest version of methods for all blocks - otherwise we can't ever remove old versions and tech debt will just pile up.  Anything that makes that easier I'm good with. 🙂

**ethdreamer** 21:08
I'll draft a PR then


### 2022-11-18

**m.kalinin** 09:53
I think we should not make a decision for every future fork and every time make a decision depending on the fork. It can be (I am actually not sure how) that with some changes we will have to *not* support the previous fork. Today I would not make any remarks in the spec that would restrict us in the future

**m.kalinin** 09:57
We already have a field in the method/structure suffix. The only difference is that we would like to deprecate old methods. But I'd argue that we should not support forks that are two forks further from the current one. EL that is syncing from scratch doesn't need this information from CL, for EL that has abandoned for 2 forks and recently started would be easier to make to sync from scratch by wiping out the database. Also, CL should be started from the WS checkpoint where there is no blocks older than 2 forks ago

**m.kalinin** 10:13
Backwards compatibility up to `V1` is what we can avoid in our design. This is the thing that we would like to get rid of from EL with EIP4444 (requirement for client software to be capable of running blocks from all forks). I do not understand why would we want to follow this philosophy in Engine API.

I thought having `V2` supporting `V1` semantics is good because it reduces complexity on CL side:
* CL sees that EL started to support `Vn+1` method after another `getCaps` call
* CL switches to `Vn+1` and never falls back to `Vn` onwards as CL is sure that `Vn+1` is backwards compatible with the previous version

If we would like the version leaking to EL then I would prefer to do this by strictly calling old method before, and advanced method after the fork. Or, we can remove version in the suffix and always send version as a field

**yperbasis** 11:23
What happens to withdrawals if a slot misses attestation or EL block?

**m.kalinin** 11:47
If slot is empty the same withdrawals will be swept in the next non-empty slot. What do you mean by missing EL block? EL payload with empty transactions and withdrawals? If the latter then this block will be deemed invalid by CL

**.paulharris** 12:23
from the current spec https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#specification-3
it sounds like pre-shanghai, null is ok, post shanghai would need to be empty list? is there that distinction in rlp?
and if theres a list (empty or not) pre shanghai, thats invalid, and if its null post shanghai, thats invalid... thats what it sounds like in that description anyway...

**.paulharris** 12:24
Anyway this is basically the sticking point for us to join test networks by the looks, will check on the flip side (it's late at night) and see - would like some kind of resolution so that we can talk to non teku nodes...
will check the logs i got and see what else i can fix in the meantime

**m.kalinin** 12:25
We don't need to have this distinction in RLP, this is only for Engine API which uses JSON. On EL side it will be two different block body and header structures

**.paulharris** 12:25
ah ok that makes sense

**ethdreamer** 19:48
> We already have a field in the method/structure suffix

I might be interpreting you wrong, but I believe what you're saying here is that the suffix of the method/structure is used to identify the fork.

This is **NOT** true. Even if we stop supporting old forks as you suggest. Every method/object version will support **at least** two forks. So the suffix alone will not differentiate which one

As currently written, the fork appears to be decided by the presence or absence of a `null` in a field. I'm saying this is bad design. It prevents us from adding fields in the future which could reasonably be nullible.

**ethdreamer** 19:48
We should instead be explicit about the fork.

**.paulharris** 20:09
My understanding is the fork is determined by the shanghai bock configuration item, and what the spec is saying is 'you can use v2 before shanghai, but the withdrawals field needs to be null'... further, if it's null post fork, then it'll also be rejected...

**ethdreamer** 20:13
Yes. This is what I meant by:
> As currently written, the fork appears to be decided by the presence or absence of a null in a field

**.paulharris** 20:15
The point I was trying to make, is the fork is not determined by the field being null or not, but it's a validation on the object that would need to pass

**ethdreamer** 20:18
Indeed.

**.paulharris** 20:20
another option is being more tolerant like json sometimes is, but it'll lead to silent bad data which in this case is probably very sub-optimal


### 2022-11-19

**ethdreamer** 03:32
Okay i now disagree with this idea..
The execution engine does not use the same nomenclature for the fork as the consensus side. It would be just as ugly to pick one and have one of the clients map between them as it would be to have both of them calculate the fork


### 2022-11-20

**ethdreamer** 05:15
Lighthouse should be ready to join the withdrawals testnet.. if anyone has some docs or something

**.paulharris** 23:11
I'm almost ready to join a testnet with teku, just debugging an issue which i think relates to the v2 calls... Barnabus has been super helpful 🙂 appreciate all the assistance!


### 2022-11-21

**m.kalinin** 09:16
Engine API versions are not suitable to become a fork trigger. I saw an idea to have a fork version as a part of data structure -- my point is that we wouldn't need it there, because it is already present in the name of the method.

**barnabasbusa** 14:10
<@554799849288105986> any reason to use `EIP4844_FORK_EPOCH` flag instead of `CAPELLA_FORK_EPOCH` ?

**barnabasbusa** 16:13
Looks like the branch with features set to withdrawals and withdrawals-processing still errors to ```Nov 21 15:55:12.032 CRIT Error whilst producing block            message: Recoverable("Some endpoints failed, num_failed: 1 http://127.0.0.1:4000/ => RequestFailed(Recoverable(\"Error from beacon node when producing block: ServerMessage(ErrorMessage { code: 500, message: \\\"UNHANDLED_ERROR: GetPayloadFailed(EngineError(Api { error: ServerMessage { code: -32602, message: \\\\\\\"invalid argument 1: missing required field 'prevRandao' for PayloadAttributes\\\\\\\" } }))\\\", stacktraces: [] })\"))"), service: block```

**barnabasbusa** 16:13
Using the following Dockerfile: ```FROM rust:1.65.0-bullseye AS builder
RUN apt-get update && apt-get -y upgrade && apt-get install -y cmake libclang-dev protobuf-compiler
COPY . lighthouse
ARG FEATURES1=withdrawals
ARG FEATURES2=withdrawals-processing
ENV FEATURES $FEATURES1 $FEATURES2
RUN cd lighthouse && make

FROM ubuntu:22.04
RUN apt-get update && apt-get -y upgrade && apt-get install -y --no-install-recommends \
  libssl-dev \
  ca-certificates \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/*
COPY --from=builder /usr/local/cargo/bin/lighthouse /usr/local/bin/lighthouse```

**barnabasbusa** 16:14
Using eip4844 branch on LH.

**ethdreamer** 16:41
You'll need my fork.
github.com/ethDreamer/lighthouse

**ethdreamer** 16:41
branch is `capella_eip4844`

**ethdreamer** 16:41
Don't set `EIP4844_FORK_EPOCH`

**ethdreamer** 16:42
Set `CAPELLA_FORK_EPOCH`

**ethdreamer** 16:43
Compile with `cargo build --features withdrawals --features withdrawals-processing --release`

**ethdreamer** 16:43
But I'd like to be able to run it myself

**ethdreamer** 16:43
I'll spin up a docker image for you now

**ethdreamer** 16:43
But I'd like to join locally so I can debug problems

**ethdreamer** 17:09
Sorry getting weird rust compiler panics I gotta figure out

**ethdreamer** 17:40
Okay gotta go to the gym now but I'm trying to build with the nightly compiler. If successful there will be a docker image here:
https://hub.docker.com/r/ethdreamer/lighthouse/tags
with tag `withdrawals` in ~20 minutes

**ethdreamer** 17:41
otherwise I'll keep trying to figure it out when I get back.. weird cause it builds on my host machine


### 2022-11-22

**barnabasbusa** 08:37
```Unable to open testnet dir at "/custom_config_data": Unable to parse config.yaml: Message("missing field `EIP4844_FORK_EPOCH`", Some(Pos { marker: Marker { index: 40, line: 2, col: 11 }, path: "." }))```

**barnabasbusa** 08:37
Looks like it still requires the EIP4844_FORK_EPOCH field to run it <@554799849288105986>

**barnabasbusa** 08:41
Ok, I have set the EIP4844 epoch to something far out in the future, so it wouldn't complain anymore

**barnabasbusa** 08:42
And now it looks like lh can go up to the point of capella, but not after that. Head seems to be stuck at slot 31 (which is just one slot away from capella fork)

**barnabasbusa** 08:42
I'll nuke the testnet and try again from scratch

**barnabasbusa** 08:56
<@554799849288105986> I'm still getting ```Nov 22 08:56:12.009 CRIT Error whilst producing block            message: Recoverable("Some endpoints failed, num_failed: 1 http://127.0.0.1:4000/ => RequestFailed(Recoverable(\"Error from beacon node when producing block: ServerMessage(ErrorMessage { code: 500, message: \\\"UNHANDLED_ERROR: GetPayloadFailed(EngineError(Api { error: ServerMessage { code: -32601, message: \\\\\\\"the method engine_getBlobsBundleV1 does not exist/is not available\\\\\\\" } }))\\\", stacktraces: [] })\"))"), service: block```

**barnabasbusa** 08:57
feel free to login and try to debug, gonna keep it up a while. `devops@164.90.190.165`

**sproul** 11:01
I was doing some testing today as well but I didn't see this error. I did find a a bug in the main eip4844 branch that breaks BlocksByRoot requests though, waiting on this PR to merge to fix it: <https://github.com/sigp/lighthouse/pull/3743>

My testnet set up is here: <https://github.com/sigp/lighthouse/pull/3742>

Still working through some issues with the merge transition, but they may not be relevant for your testnet starting with a merged state from genesis

**barnabasbusa** 11:09
The error is produced by the validator process

**barnabasbusa** 11:10
I'll do a quick checkout on that branch, and build the image locally and try to test it like that.

**sproul** 11:55
ok cool, if you're trying a branch use my `capella-testnet` branch as it has Mark's latest stuff + the BlockByRoot bugfix

**sproul** 11:55
I was running validators and they managed to finalize the Capella transition (once I hacked the merge transition to work)

**barnabasbusa** 12:02
got a link for this ? or even better a docker img that I could use ?

**sproul** 12:05
unfortunately that one doesn't have Mark's stuff yet :\

**sproul** 12:05
this is the more complete one: <https://github.com/sigp/lighthouse/pull/3742>

**sproul** 12:06
I can't build a docker image for it sorry, I've gotta go to bed now 😓

**barnabasbusa** 12:07
This has everything in it so far?

**barnabasbusa** 12:07
I'll pull and build this, and give it a test then

**sproul** 12:08
yep, that's the current bleeding edge

**barnabasbusa** 12:27
```Nov 22 12:27:48.067 INFO Successfully published block            slot: 1064, graffiti: Some("lighthouse-geth"), attestations: 7, deposits: 0, block_type: Full, service: block```

**barnabasbusa** 12:28
Looking good


### 2022-11-23

**ethdreamer** 03:32
<@602753420033785856> did u find the missing camel case bug?

**sproul** 03:37
noo, where's that?

**sproul** 03:38
my net didn't have any actual withdrawals, so I haven't checked withdrawal serialization

**ethdreamer** 03:41
Just submitted PR.

**ethdreamer** 03:42
<@412614104222531604> if you use this image `ethdreamer/lighthouse:withdrawals` it has that fix

**barnabasbusa** 08:03
Is that image also up to date with pr #3742?

**barnabasbusa** 09:22
<@554799849288105986> <@602753420033785856> When I try to make a voluntary exit (to mimic full withdrawal within LH), I keep getting ```Unable to parse yaml config: Message("missing field `EIP4844_FORK_EPOCH`", Some(Pos { marker: Marker { index: 58, line: 4, col: 11 }, path: "." }))```

**barnabasbusa** 09:22
```docker stop validator && \
docker run --rm -it --network host -e EIP4844_FORK_EPOCH=99999 -v /home/devops/validator:/validatordata ethdreamer/lighthouse:withdrawals lighthouse account validator exit --keystore /validatordata/validators/$validator/voting-keystore.json --password-file /validatordata/validators/secrets/$validator --beacon-node=http://127.0.0.1:4000 && \
docker start validator```

**barnabasbusa** 09:22
This above command is what I try to do to trigger the voluntary exit

**barnabasbusa** 09:22
do you know how could I get rid of the EIP4844 issue?

**barnabasbusa** 09:22
I tried to set it as an env

**barnabasbusa** 09:23
could you let me know how to trigger an exit, or try it yourself: `devops@164.90.190.165` pubkey: `0xb763af8b379e10938e5c3ef877457246c12c3a617847c825fe285402a409630898005c72c1e5bc9ae2642d54b86b0af3`

**terence0083** 18:51
Hi <@412614104222531604> how can I join the testnet? Ie where can I find the config files, genesis state and bootnode info ser? 🫡

**barnabasbusa** 18:53
https://github.com/ethpandaops/withdrawals-testnet/tree/withdrawals/withdrawals-testnet

**terence0083** 21:11
<@412614104222531604> <@360491619402776577> which geth branch are you guys using to test withdrawal?

**mariusvanderwijden** 21:12
withdrawals-timestamp on lightclients repo


### 2022-11-24

**barnabasbusa** 07:43
<@&595683849225240704> We have started a testnet yesterday where lighthouse seems to be syncing off to another chain from the genesis. Could you pls take a look at it? `devops@164.90.190.165`  Bootnode for that chain is: `167.71.63.228` (Post merge genesis chain)


### 2022-11-25

**.paulharris** 19:48
Looks like on mainnet the first 0x01 withdrawal address is index 120374, and we have 182k 0x01 withdrawal addresses... At 16 per block we'll loop through that list in like 1.5 days...

**sproul** 21:05
great data thanks!

**.paulharris** 22:06
was 182111 when i ran it but i rounded down 🙂

**potuz** 22:17
That's a huge number of eth1 addresses. Does the staking-cli default to eth1 prefix? Otherwise which are the pools that require eth1 prefix?


### 2022-11-26

**nishant0** 02:50
I suspect its mostly staking pools

**ajsutton** 03:11
eth1 addresses have been very popular with anyone paying attention to things as well (which is not as many stakers as you might expect…).  It simplifies security a lot as you can just use the address from your hardware wallet and make it much harder to lose your whole stake accidentally.

**potuz** 08:36
I just use the same seed in a hardware wallet for bls addresses and eth addresses

**potuz** 08:37
I am always skeptical of higher entropy: I know eventually I can move to an ETH1 prefix, but not the other way around


### 2022-11-28

**ethdreamer** 16:59
Where's the repo for the latest multi client withdrawals testnet config?

**potuz** 20:01
https://github.com/ethpandaops/withdrawals-testnet/blob/withdrawals/withdrawals-testnet/inventory/inventory.ini


### 2022-11-29

**.paulharris** 23:44
im not sure about the `genesis.ssz` in there, at least i'm having issues syncing from genesis and it sounded like <@363800010518822915> may be also

**ajsutton** 23:52
There must be a correct genesis.ssz somewhere on the teku instance that was used as the `--initial-state` when it started up.

**ajsutton** 23:52
Teku is likely in prune mode so you can't get it from the API but if it's setup like other testnets the genesis file is likely on the box somewhere.

**potuz** 23:56
The genesis file is found in `custom_config_data/genesis.ssz` <@680234424037670912> <@363800010518822915>

**.paulharris** 23:59
i was using that genesis.ssz, will see if i can get better info on what went wrong


### 2022-11-30

**.paulharris** 00:00
oh unless you meant on the box <@755590043632140352>, just saw that path, will download now

**.paulharris** 00:02
ok genesis from box is fine, thanks!

**terence0083** 00:11
<@680234424037670912> can you drop the genesis ssz here? I dont know how to download it from the box 🙂

**.paulharris** 00:11
oh haha ok

**.paulharris** 00:12
[attachment: genesis.ssz]

**.paulharris** 00:12
scp ftw 🙂

**potuz** 00:15
`scp -i /path/to/terences-github-key devops@ip-of-prysm-box:custom_config_data/genesis.ssz /tmp/`

**potuz** 00:15
<@363800010518822915>

**.paulharris** 00:16
oh yeh i just use `scp devops@_IP_:~/custom_config_data/genesis.ssz .`

**plasmapower** 05:58
FYI scp is deprecated, it's preferable to use sftp where possible

**plasmapower** 05:58
so
```
sftp devops@_IP_
get custom_config_data/genesis.ssz
```

**plasmapower** 05:59
it also has tab complete which can be handy 🙂

**plasmapower** 06:00
more info on the deprecation here: https://lwn.net/Articles/835962/

**potuz** 12:26
WTF!!!

**potuz** 12:34
scp also has tab-complete

**potuz** 12:34
on bash at least

**jimmygchen** 13:43
hi <@144468805697929216> , I've been going through the Beacon API type changes you made for Capella and noticed that `bls_to_execution_changes` is in the full `BeaconBlockBody` but not the `BlindedBeaconBlock`, and wonder what's the reason for this?
https://github.com/ethereum/beacon-APIs/blob/master/types/capella/block.yaml#L45

**jimmygchen** 13:43
^ cc <@665236020312145930>

**.paulharris** 20:59
oh which reminds me the state will likely be wrong now

**potuz** 21:34
<@539495253418180618> what's going on with the bounding PR? I'm getting nervous with all the closing and openings 😂

**ralexstokes** 21:44
just trying to trigger the CI but i mis-read something

**jgm** 21:51
Yes, looks like this one was missed.  I'll raise a PR for it.

**jimmygchen** 22:20
Thanks!


### 2022-12-02

**.paulharris** 04:34
<@412614104222531604> if <@720075860807254059> can have access to those test net nodes that could be handy 🙂

**barnabasbusa** 07:17
<@720075860807254059> what’s your GitHub username ?

**.paulharris** 07:34
https://github.com/lucassaldanha

**barnabasbusa** 07:47
added

**bbuddha.xyz** 08:05
Was there ever more discussion about this? https://ptb.discord.com/channels/595666850260713488/892088344438255616/1036753583833612358

Partial withdrawals might be often enough that proving balance updates on execution layer might cost a significant fraction of the withdrawn rewards...

**.paulharris** 21:08
There’s no cost to process the op in the implementation, but the balance change won’t run any EVM code, just deposit funds

**.paulharris** 21:12
Sorry forgot to press reply but ^

**bbuddha.xyz** 21:17
gotcha, i guess im more referring to withdrawal credentials that are contracts that account for beaconchain balances and want stakers to prove their withdrawals before taking away balance from the contract. iguess thats not really an option with the current design?

**.paulharris** 21:53
I’m not great on the contracts topic.. my understanding is they can accrue balance and have some kind of other interaction that would distribute that balance, and the fee occurs at that point… so small deposits add up, and when it’s worth it they get distributed….

**.paulharris** 21:55
There was a point made about a type of address that only runs code and can’t handle having balance, but I’m not sure about all the finer points of that discussion…

**.paulharris** 21:57
I guess the other important thing CL side was the change to eth1 address is a 1 shot deal, so if you choose the wrong address, there’s no fixing that, and the user needs to get it right …

**jgm** 22:01
The problem raises its head when there is a single contract that is the target for multiple validators, and wants some way of distributing the rewards.  This would likely require some form of proof that a given amount of ETH was transferred to the contract from a given validator, and if the amount of ETH was very small then the gas to prove the transfer could eat up a fair chunk of the rewards.

There are alternatives, such as having a separate contract for each validator, but that burns a chunk of gas in creating them as well as losing out on some more interesting options for contracts with pooling and the like.

**.paulharris** 22:18
blocks will contain the changes, so it could be calculated per validator id, not sure if that makes life easier... it'd literally have validator id and balance change and it could be computed fairly easily, but it's another process

**bbuddha.xyz** 22:23
yep, the problem is that the proof of the withdrawal against the block header could actually end up being a significant fraction of the rewards haha

**.paulharris** 22:30
i wouldnt suggest doing that in evm, otherwise yes -but someone will figure out an efficient process now that the rules are known...
I guess on the flip side you don't want the EVM spending its life running 'free' contracts either

**potuz** 22:55
The issue here is what the EVM has access to. I tend to agree with <@144468805697929216> here but I haven't seen anyone from the community actually complaining about this so it makes me think that no one is making proofs on chain. You can cheaply make proofs on the beacon chain once you have the state root on the evm


### 2022-12-03

**.paulharris** 02:41
This is all well outside my wheel house 🙂

**.paulharris** 04:14
if anyone is curious about prater, first validator id with 0x01 creds is 210001, and there's only 32_440 validators with 0x01 creds, so roughly 2534 slots at 80% inclusion will cover withdrawals for every validator that qualifies... so roughly 3 payouts a day initially...


### 2022-12-05

**yperbasis** 08:37
There'll be no 0-value withdrawals, will there? Can we enshrine that in EIP-4895? (So that we don't have to worry about EIP-161 removal of empty accounts kicking in or not.)

**yperbasis** 09:15
cc <@539495253418180618> <@291925846556540928>

**.paulharris** 09:46
there will be no 0 value withdrawals

**.paulharris** 09:54
In an unlikely case like a mass leak, it's possible that you may get an empty list of withdrawals, but you'll not get any individual withdrawal with amount == 0, hopefully that answers as completely as possible for you <@583892532644151312> 
CL literally skips past any that don't have a balance to transfer, so that we can be more efficient in filling the space.

**djrtwo** 17:37
correct there will be no zero value withdrawals.

I have nothing against enshrining that in 4895 if it reduces complexity

**ethdreamer** 17:47
<@539495253418180618> I made a PR to fix the nullable fields in the engine API
https://github.com/ethereum/execution-apis/pull/332

**ethdreamer** 17:50
I originally thought we needed an additional note in `engine_getPayloadV2` similar to the ones in `engine_forkchoiceUpdatedV2` and `engine_newPayloadV2` but I realized that point 1 in the [`Payload Building`](https://github.com/ethDreamer/execution-apis/blob/main/src/engine/specification.md#payload-building) section should already cover it

**ralexstokes** 18:05
<@583892532644151312> want me to update the EIP to explicitly say the amount will always be greater than 0? happy to do so


### 2022-12-06

**yperbasis** 09:31
Yep, that'd be great

**rays5439** 11:44
hey folks, just wonder what it the current proposal for daily withdrawal limits post Shanghai and if the request to withdraw exceeds that limit, what's the rule to decide who gets the chance on that day? Thanks!

**sproul** 11:57
withdrawals of balance above 32 eth are automatic and round robin averaging 1/week in current design 

full withdrawals are possible via an exit, which places the validator into the exit queue

**rays5439** 12:01
thanks! just make sure I understand it correctly, if I want to withdraw e.g., 64 eth, I will receive 1 eth per week, if I withdraw 128 eth, I will also receive 1 eth/week?

**sproul** 12:02
no sorry, one withdrawal per validator per week. any balance in excess of 32 is automatically withdrawn

**sproul** 12:02
so if your validator has a balance of 64 eth it’s first withdrawal will be 32 eth

**rays5439** 12:04
so that's one withdrawal activity per validator per week?

**sproul** 12:04
yeah

**rays5439** 12:05
and the max amount per withdrawal will be 32 eth?

**barnabasbusa** 12:06
If you have a validator with balance 100, then first “partial withdrawal” will be 100-32 so 68 eth. Then you can still make a full withdrawal of the effective balance of 32.

**barnabasbusa** 12:06
Basically the idea is to keep the 32 effective balance on the accounts by removing all excess with partial withdrawals

**barnabasbusa** 12:07
And when it comes to make a full withdrawal then it’s always just gonna be the 32eth which is your effective balance, and the excess will be removed by the partial withdrawals.

**rays5439** 12:20
Thanks! Just wonder in terms of timing, how fast these two activities can happen for each validator?

**barnabasbusa** 12:21
There is a queue that gets emptied and filled at the same time thus round robin.

**barnabasbusa** 12:23
Partial withdrawals will be automatically triggered as soon as you change your BLS credentials to an address with 0x01 address. Each partial withdrawals will be triggered about every week. Full withdrawals will also be triggered approximately a week from request.

**barnabasbusa** 12:23
(Assuming that the exit queue is empty)

**rays5439** 12:24
Thanks, just wonder what's the rule for exit queue, if there are 1000 validators exiting, how fast these requests will be processed through the queue?

**barnabasbusa** 12:47
Exits are very similar to how deposits are handled. https://kb.beaconcha.in/glossary#2.-pending so number of exits are dependent on the number of active validators. Currently there are ~1575 validators that can go in/out. (As we have more than 458752 but less than 524288 validators. 7 exits/entries are processed per epoch.

**rays5439** 12:52
oh, it's already 7 exits per epoch, thanks a lot!

**barnabasbusa** 12:53
yes, but if the number of validators decreses below the limit, then it will also decrease.

**rays5439** 12:54
Something like this right?
[attachment: image.png]

**rays5439** 12:54
the last entry is the current no of validators

**barnabasbusa** 12:55
well, depends how you define limit

**barnabasbusa** 12:55
I would shift the validators limit one down

**rays5439** 12:55
like btween 393k and 458k, exits per epoch is 6?

**barnabasbusa** 12:56
yeah

**rays5439** 12:56
yeah, like lower limit

**rays5439** 12:56
got it, thanks!

**ralexstokes** 16:52
ptal: https://github.com/ethereum/EIPs/pull/6089

**yperbasis** 17:54
Why was amount changed from 256 bit to 64 bit? uint64 will overflow for 32 ETH.

**ralexstokes** 18:21
ah because i had a typo, let me go fix it now

**ralexstokes** 18:25
https://github.com/ethereum/EIPs/pull/6090

**ralexstokes** 18:25
thanks for noticing that!

**.paulharris** 23:33
The rate depends on the number of validators with the correct credentials... basically a block has 16 withdrawals max, so on mainnet pretty much every slot will have 16. With around 200k validators that qualify that's every 12500 (200000/16) blocks, so closer to every 1.8 days or so than once a week....
If all 500k validators qualified, it'd be around 1 every 4.5 days...
I'm not sure about the once per week , but agree with the rest about it being an automated round-robin where excess balance is automatically shifted - no fee, no interaction needed once eth1 withdrawal address has been set...

**.paulharris** 23:36
also no EVM code can be executed with that balance change, so if that's needed by anyone it needs to be a separate transaction... hopefully that's the right way to phrase that

**sproul** 23:36
my bad on the once a week thing, right order of magnitude but I didn't run the actual numbers 😅

**sproul** 23:36
thanks

**.paulharris** 23:36
The numbers may get tweaked

**.paulharris** 23:51
I could be completely wrong here, it depends where this all fits in I guess... but the CL uses `uint64 gwei`, and when we call the execution-api, it's translated to wei and a uint256...
https://github.com/ethereum/execution-apis/blob/main/src/engine/specification.md#withdrawalv1
so depending on whether EIP-4895 is on the EL side, it might actually be `uint256 wei`, rather than `uint64 gwei` in the CL...
I think you're meaning the `uint256 wei`...
Hopefully this doesn't confuse it all more 🙂 I'm only really involved on the CL side and translation to call the engine so hopefully this information is enough to decide on the amount description...


### 2022-12-07

**potuz** 00:40
The EIP (and the EL) only deals with amounts in WEI

**_pengwyn** 16:06
Hey guys, I'm interested is there any possibility to play with withdrawals using json-rpc at the moment?

**rays5439** 16:18
Wow, does that mean if all 500k validators decide to withdraw at the same time, it only takes them 4.5 days to get the withdrawal? Isn't there a limit of 7 withdrawals per epoch or sth at the moment?

**pietjepuk** 16:25
yes, exit != withdrawal. For all validators to exit it would take months

**.paulharris** 21:33
So there's partial withdrawals that are 'business as usual' where you get back any balance in excess of the 32 eth, and if all 500k have creds, then that is the timeline that i'm referring to...
As <@397389662085185547> indicated, exiting is a whole other thing with its own limits and constraints...
Full withdrawals do happen during the same sweep, so if there's a number of full withdrawals due, they'll all be processed when it's their turn.


### 2022-12-08

**potuz** 01:27
Yes, what are you planning to test?  Currently devnets are pretty closed but you can try all clients on interop

**tyntynq4** 07:00
<#745072678079168654>

**rays5439** 09:35
Thanks, just to make sure I understand it correctly, "exit" means the validator wants to stop its node and withdraw the minimum 32 eth? And withdrawal of this 32 eth has to happen during these exits?

**pietjepuk** 09:58
If you want to exit, you broadcast a message of the sort. Then you get put in the exit queue. You still have active attestation duties while in the queue. Once your validator has exited you no longer have attestation duties, but still have to wait 27 hours before your 32 ETH becomes withdrawable.

If you have 0x01 withdrawal credentials (an address), the withdrawal will happen automatically when it's your turn in the (partial _and_ full) withdrawal processing loop, this can take a few days. If you have 0x00 withdrawal credentials (a hash of a BLS withdrawal pubkey), you will be skipped over, and your balance stays as-is.


### 2022-12-13

**lucassaldanhaconsensys** 02:22
Hey folks, it looks like we have consensus in merging https://github.com/ethereum/consensus-specs/pull/3095 ? We have already implemented this change in Teku (sitting as a PR, haven't merged it yet to keep Teku nodes in the testnet healthy). What's the status from other teams?

**sproul** 06:21
we (Lighthouse) don't have it implemented yet but are supportive and could get it done for the next devnet

**potuz** 18:51
I have the PR out as of today, but I can't merge it cause it breaks spectests

**potuz** 18:52
I would rather not test on devnet until testvectors are up


### 2022-12-16

**builder_benny_figment** 19:37
is it contemplated that MAX_PARTIAL_WITHDRAWALS_PER_EPOCH  will still be a parameter in use for Capella? (don't see it in spec currently); I see MAX_WITHDRAWALS_PER_PAYLOAD (=16), which pertains to both partial and full withdrawals

**ajsutton** 20:38
No that got removed a while back I believe when we changed to the queueless approach.

**builder_benny_figment** 20:42
Thank you!

**.paulharris** 21:21
https://github.com/ethereum/consensus-specs/issues/3166 potential test case for withdrawals

**potuz** 22:03
I just realized that my old "compounding validators" PR can be easily changed by allowing withdrawals to BLS addresses and BLS changes to BLS addresses

**jgm** 23:06
How would it know which address to withdraw to?  Wouldn't there have to be a field added to the validator to hold this?

**potuz** 23:10
You would "withraw to the beaconchain"

**jgm** 23:12
Sure, but what would the equivalent of the `0x01` credentials be for another entity on the beacon chain?  The field isn't big enough to hold a full BLS public key.  Would you use a validator index, for example?

**potuz** 23:15
Nah, you could just do a BLS change to a full BLS pubkey. The length of the field is good enough to differentiate the type

**jgm** 23:21
Curious as to how that would work, given you only have 32 bytes to play with even if you steal the type identifier (which you could, given that compressed BLS public keys have a usefully high lower bound for their upper byte).

**potuz** 23:36
Oh I now see what you mean, you ask how do you overwrite the withrawal credentials? Sure it's simply 0x02000... And finish with the validator index in the last 8 bytes

**jgm** 23:48
Gotcha.  So could I point validator A's credentials at validator B, and validator B's credentials at validator A, and blow up the chain? 🙂

But seriously, it's certainly interesting to find some way of allowing validators to fund further validators without the additional steps of funds leaving and re-entering the beacon chain.  I do wonder if it's worth any additional complexity, however, given that the solution we will have with capella seems to be workable.

**potuz** 23:50
Actually my original design prevented this to only allowing you to withraw to higher indices. You could do that with this system too but since these would be part of the usual sweep there's no problem in having cycles

**potuz** 23:52
I closed myself that PR cause I think partial withdrawals already are good enough for this.


### 2022-12-19

**dapplion** 07:14
Q for CL implementors: How are you pruning BlsToExecution changes from the op pool? Naive solution is to prune once a state finalizes, iterate over pending changes and drop the once already applied. However retrieving the finalized state is not cheap in all cases so would prefer to avoid. CC <@792822129019584562>

**potuz** 10:55
We remove from the pool any objects we have seen in blocks and reinsert them on reorgs


### 2022-12-20

**.paulharris** 06:38
Fairly sure ours is the same as <@755590043632140352> describes

**potuz** 21:25
Hi <@291925846556540928> <@539495253418180618> I am just typing up some slides and realize that I am confused by something on the EIP-4895. On the CL specs, that I understand a little better, we compute 
```python
withdrawals_root=hash_tree_root(payload.withdrawals),  # [New in Capella]
```
Where `hash_tree_root` is defined by the ssz spec as hashing a list, therefore we mix in the length of the list when hashing it. 

On the EIP I see 
```python
def compute_trie_root_from_indexed_data(data):
    trie = Trie.from([(i, obj) for i, obj in enumerate(data)])
    return trie.root

execution_payload_header.withdrawals_root = compute_trie_root_from_indexed_data(execution_payload.withdrawals)
```
Now I don't really know if `trie.root` here computes the same thing as the CL, the only specification I could find is here  https://ethereum.github.io/execution-specs/autoapi/ethereum/arrow_glacier/trie/index.html?highlight=trie#root 
```python
def root(
    trie: Trie[K, V],
    get_storage_root: Callable[[Address], Root] = None,
) -> Root:
    obj = _prepare_trie(trie, get_storage_root)

    root_node = encode_internal_node(patricialize(obj, Uint(0)))
    if len(rlp.encode(root_node)) < 32:
        return keccak256(rlp.encode(root_node))
    else:
        assert isinstance(root_node, Bytes)
        return Root(root_node)
```
And this is explicitly different than what we set in the header. What am I missing here?

**potuz** 23:02
Ah probably this is just name clashing and there are two different things being called `execution_payload_header`?  The EL one is keckack and the CL one SHA256... cc <@881905303011086387> you've been complaining about this?


### 2022-12-21

**ralexstokes** 01:41
not only the hash fn but also the data structures are different

i can point you to the execution specs like you found or the yellow paper for a definition of the merkle patricia trie used at the EL

we do the same thing with having a “transactions root” in the CL’s ExecutionPayloadHeader vs the transaction accumulator in the EL header

**potuz** 01:52
Yeah I new the tries are different but I didn't imagine that we would share the same object names with different meanings

**potuz** 01:54
The first time we were debugging interop we wasted hours thinking we had a bug getting a different hash than Nethermind. When we figured this out I imagined that the only shared name was in the inner structure (that is withdrawal_root or transactions_root, but not also on the execution_payload_header... I assumed that the term execution_payload to refer to a "block" was CL terminology)

**etan_status** 07:30
the problem I raised is that there is `CL ExecutionPayloadHeader` vs `EL block header` — they have some fields that are named the same but mean different things. similar to what you mean. the other nice trap in there is that EL withdrawal objects are in wei while CL withdrawal objects use gwei 🙂

**etan_status** 07:32
https://github.com/ethereum/consensus-specs/pull/3126/files#diff-7b8b83a79369461e7c0c259fd5dcadcccd9d3a7fe95ffe1ea270bc504d7eceb1
here is the conversion code

**etan_status** 07:33
[attachment: hexssz.pdf]

**etan_status** 08:08
The context for me is that it is impossible to get from `CL ExecutionPayloadHeader` to an `EL block header`, and that clients with access only to `CL ExecutionPayloadHeader` cannot validate proofs w.r.t. the `EL block header`'s hexary `txs_root` and `withdrawals_root`

**builder_benny_figment** 14:21
Hey, sorry, but is there not a sense of any withdrawal queue? Given the max of 16 withdrawals per payload, would have assumed that there would be some sort of queue (in the sense that folks that have been waiting to withdraw the longest get higher priority than a more recent request)

**g11tech** 14:25
its a round robin queue implemented simply by keeping track of `nextWithdrawalValidatorIndex` in state

**builder_benny_figment** 14:51
Thank you!

**radekkapka** 18:12
Hey guys, do we have a user-friendly name for `BLSToExecutionChange`?

**radekkapka** 18:13
Something that we can uniformly use in our docs and tooling

**radekkapka** 18:14
`withdrawal address update`?

**jgm** 18:43
Trouble with something like that is that it isn't specific enough; a user is likely to expect that an `update` operation could update an existing execution address to a different one, which isn't the case.

`BLSToExecutionChange` is wordy but precise.

**pietjepuk** 19:59
"address" makes more sense than "execution" though

**potuz** 22:07
Colloquially I've been using BLS change, and I think everyone understands me in context and definitely not planning on changing this 🙂

**jameshe5018** 22:42
i always thought of it as `set withdrawal address` just like telling people `set fee recipient`


### 2023-01-05

**marekm3498** 12:36
<@628018527470616606>  bring up an interesting topic about withdrawals during his review

Should EL validate in any way these cases on their side? 
From the spec:
`1. a monotonically increasing index, starting from 0, as a uint64 value that increments by 1 per withdrawal to uniquely identify each withdrawal
2. a nonzero amount of ether given in wei as a uint256 value.`
https://eips.ethereum.org/EIPS/eip-4895#specification

Do other EL clients validate it in any way? 

The most interesting scenario is amount == 0. The potential issue: we don't have an account, so if there is no validation, we could create the account and break the rules of EIP155. I guess, it is only possible in case of a bug in the CL client or a malicious peer could send it through the network.

Wdyt <@425572898787426305> <@539495253418180618>?

**lukaszrozmej** 12:42
My point of view is that this should be validated on EL side too.

**potuz** 14:29
I don't see any likely attack regarding these checks, the CL makes specifically those checks, so if any of these two is violated the block will be invalid anyway. It doesn't hurt to double check this, but I do not see how can an attacker leverage the lack of checking in the EL side

**ethdreamer** 18:29
cross-posting this from api's channel because it didn't seem to get eyes there:

**ethdreamer** 18:30
For the `engine_api`, the  `V2` methods are backwards compatible and can be called before the `Capella` fork.

However for the `4844` fork, the proposal for `ExecutionPayloadV3` is **not** backwards compatible because `baseFeePerGas` is not optional.. this implies we must switch methods AT the fork..
https://github.com/ethereum/execution-apis/blob/main/src/engine/experimental/blob-extension.md#executionpayloadv3

**ethdreamer** 18:31
Should we aim to make each new method versions compatible with at least 2 forks so that we can always use the latest version available and deprecate old versions?

**lukaszrozmej** 19:14
During sync we are getting blocks from the network.

**potuz** 19:21
FWIW, we switch AT the fork eitherway, so either system would work for us

**ralexstokes** 22:03
the EIP goes into detail here so that clients can leverage the invariants to help (at least plausibly) optimize storage and handling of the data, BUT there is no need for the EL to verify these conditions and so the EIP does not require that of implementers (the EIP _does_ state where implementers need to verify integrity, e.g. w/ the `withdrawals_root`)

**ralexstokes** 22:04
the EL _could_ check but it is redundant as the engine API is already a trusted endpoint

**ralexstokes** 22:04
you are trusting the CL to feed you verified data here, which is why it is safe to just apply the effects of the withdrawals and not care about the integrity of the data

**ralexstokes** 22:05
even in the syncing scenario, you are trusting the CL to provide some future head hash to target (that sets you up to sync along some chain you don't have yet) so it doesn't change the security model either

**ralexstokes** 22:06
i replied to you over there, i'm confused what you see as breaking w/ `baseFeePerGas`

**lukaszrozmej** 22:38
well it would change the result of the sync if we had a bad block along the chain, the target we got from CL can be a bad one

**ralexstokes** 22:40
as in you would sync and the heads would not match? or are you worried about the CL feeding you a bad hash in the first place?

**lukaszrozmej** 22:40
CL cannot be tricked here?

**ralexstokes** 22:41
i believe this is our trust model for the engine API

**ralexstokes** 22:41
otherwise the EL would just be hosed

**lukaszrozmej** 22:41
I was forged in the `never trust your inputs` world 🙂

**ralexstokes** 22:42
which is fair but a CL could feed you a valid but _non-canonical_ head and the EL would not be able to know

**ralexstokes** 22:42
so you just have to trust it here and the withdrawals design was made under this assumption

**ralexstokes** 22:43
there isn't another way to do it if we have separation of the layers, really

**lukaszrozmej** 22:44
are there some cross-client tests for those scenarios on CL side? (like hive test on EL clients)

**ralexstokes** 22:45
which scenarios?

**ralexstokes** 22:46
there are tests for the CL that ensure all of the invariants for the withdrawal feature in the CL protocol


### 2023-01-06

**ethdreamer** 19:44
ah woops, replied there


### 2023-01-08

**.paulharris** 23:28
that was the theory, are the EL clients playing the game now? some were not liking it called before capella...

**.paulharris** 23:29
i have some workarounds that i can remove if this is fixed


### 2023-01-10

**hsiaowei** 14:59
Hey CL devs 👋

The `staking-deposit-cli` tool is planning to generate a `bls_to_execution_change-{timestamp}.json` file which includes the `SignedBLSToExecutionChange` fields and the meta for debugging. The idea is to allow the stakers to import this JSON file to the `SignedBLSToExecutionChange` pool of their beacon node (BN) with BN commands.

We are seeking client teams' feedback on the process and data schema design 🙏

Discussion thread is here: https://github.com/ethereum/staking-deposit-cli/issues/312

/cc <@755590043632140352>


### 2023-01-12

**potuz** 13:19
Cc <@884836500037066862> , pinged you in the issue

**hsiaowei** 16:25
FYI the CL specs proposal of using `GENESIS_FORK_VERSION` to sign `BLSToExecutionChange` is here: https://github.com/ethereum/consensus-specs/pull/3206

/cc <@144468805697929216> <@425572898787426305>

**potuz** 16:53
<@415109946682769408> <@144468805697929216> do you think we can have tooling for the next devnets?

**jgm** 17:28
Shouldn't be a problem, when is the next one launching?

**parithosh** 19:38
It should be next week, we'll plan it out tomorrow but tentatively the 17th.

**.paulharris** 23:47
ok so we're pushing for that bls change for next devnet?


### 2023-01-13

**potuz** 04:03
We'll have that tomorrow

**hsiaowei** 14:01
deposit-cli can provide a workable branch on Monday for testnets, but I won’t cut prod release before strict security review.


### 2023-01-16

**hsiaowei** 14:45
**staking-deposit-cli Updates**
- I addressed the JSON schema suggestions. (Thank you all for the feedback 🙏) See https://github.com/ethereum/staking-deposit-cli/issues/312
- The feature branch location: https://github.com/ethereum/staking-deposit-cli/tree/bls-to-execution-change
    - Please see the PR description about the usage: https://github.com/ethereum/staking-deposit-cli/pull/313
    -  NOTE: we can use the `--devnet_chain_setting` argument to set custom devnet info.


### 2023-01-20

**sproul** 04:46
Hey <@453386940490711054> <@144468805697929216>, regarding CLWP, would it be sufficient for clients to support a pre-loaded list of `SignedBlsToExecutionChange`s? This would be a lot simpler for us to implement as all our code already deals with and understands `SignedBlsToExecutionChange`s. The file formats defined currently in EIP-4736 are more bespoke and would be less clean for us to implement (referring to the formats defined here: <https://eips.ethereum.org/EIPS/eip-4736#1-change-withdrawal-address-acceptance-file>).

On the CLWP side, I think it would just require users to submit their `SignedBlsToExecutionChange` to the CLWP Github repo. The messages could be checked against the Kleros-verified claims and the signatures could be checked by your tooling. The CLWP tool could output a `.json` file with a list of `SignedBslToExecutionChange`s that is agreed on by the community before the fork. This format would also match up with the `POST` method on the beacon API, meaning that clients actually don't need to do _any_ extra work to support CLWP: users could just POST the agreed file to the HTTP endpoint ahead of the fork: <https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev#/Beacon/submitPoolBLSToExecutionChange>

Apologies if you've already come to the same conclusion and I've missed it. Seems like this would be a good way to get lots of clients compatible

**sproul** 04:55
nvm, just found your latest YouTube video on the CLWP Discord 😁

**benjaminchodroff** 09:03
We are looking forward to supporting the common format of staking-deposit-cli/ethdo (and we expect other clients to generate a compatible format). Suggestions welcome 🙂

**superlouis.eth** 11:07
Hello all, quick question: the withdrawal address can be any address (like a smart contract)? or does it have to be an EOA with a signing key?

**potuz** 11:09
Any address works

**potuz** 11:10
However, care must be taken since there is no EVM involved, so if the contract relies on being triggered by the EVM or no one has access to releasing funds from it, that ETH will be locked

**superlouis.eth** 11:28
good point, I was just thinking of a gnosis safe wallet, so it should be fine


### 2023-01-23

**bbuddha.xyz** 20:47
is there a way to tell, from a validator pubkey, the slot in which the corresponding validator's withdrawal occurred?

**jgm** 21:38
The validator definition has the pubkey and the index, and the withdrawals have the validator index, so you could link them like that.  Note that for most validators there will be multiple withdrawals (skimming), all the time they are active.

**bbuddha.xyz** 21:41
ah yeah, good point. i meant the full withdrawal when the validator is already exited. is there any way using beacon/execution apis to get the corresponding validator's full withdrawal?

**pietjepuk** 21:43
not exactly the block when it was transferred to the EL layer, but you can easily get when it was withdrawable

**pietjepuk** 21:44
```curl -X GET 127.0.0.1:5052/eth/v1/beacon/states/head/validators/<pubkey> -H "accept: application/json" | jq```. Will list the withdrawable_epoch, and then you have to find the next EL block in which the withdrawal of the respective validator is listed

**bbuddha.xyz** 21:48
ah rip, ty tho

**jgm** 21:54
Yeah I don't think that the beacon APIs will expose individual withdrawals, it doesn't really fit with the simpler "expose-the-data" approach.

`chaind` will have the withdrawal data in it  (currently undergoing internal test, expecting to pre-release it in time for the testnet) so you could use that to obtain the info that you need, but that's another process (and database).

**bbuddha.xyz** 21:57
ooh nice! are you expecting to maintain this long term?

**jgm** 21:59
Well I've maintained it so far 🙂

**bbuddha.xyz** 22:16
haha. do u have a public endpoint for it? is there a public endpoint for a mainnet beacon chan rpc at all?

**potuz** 22:51
Do you need to prove this on-chain or can it be off chain running a beacon. You can always subscribe to a beacon stream of blocks

**bbuddha.xyz** 23:17
I guess what the ideal functionality for the withdrawal thing i was asking about would be like `/validator/withdrawals` which would return all of the withdrawals for a specific validator. kinda wierd that partial withdrawals dont have anything differentiating them from full withdrawals in their container (other than amount).

**potuz** 23:21
I think this would be very hard to implement as a beacon endpoint. This requires tracking every block. We used to have a registry on the beacon state but that's gone.


### 2023-01-24

**benjaminchodroff** 02:24
Consensus Layer Withdrawal Protection (CLWP) is now accepting set withdrawal address submissions [using ethdo, but we we hope to support staking-deposit-cli submissions too] via GitHub. The automated review process can tell you within ~2 minutes if your withdrawal address is valid for mainnet or goerli validators. Once the Capella hard fork happens (no official date, still estimated for March-ish), our community of volunteers will help broadcast to many beacon nodes the CLWP submissions - giving you the fastest and more secure way to set your withdrawal address. Happy to help anyone who needs it. https://github.com/benjaminchodroff/ConsensusLayerWithdrawalProtection/ We greatly appreciate any suggestions, help or volunteers.


### 2023-01-26

**potuz** 12:11
Do you have an idea of how many keys will there be in that list? Will you make an effort to make sure people in that list have a credible reason to be in that list? We will implement a system where the latest message in the pool will be the first one included in a block, so it will be in the interest of pools to broadcast their messages as late as possible

**benjaminchodroff** 19:28
If we encourage late block submissions, it delays crucial time during the block for P2P gossip - which impacts far more nodes than a single node’s last message received via http, right? Just trying to think through this game….    We have a lot of people (“hundreds of validators”) who had seed phrases in password managers like lastpass that are just “concerned” but only a small handful of individuals (less than a hundred validators, so far) that are certain they have a compromised seed phrase and have contacted us via white hat submission route (not GitHub). We are allowing anyone to submit to GitHub and may have thousands of uncontested validators. Appreciate the help.

**benjaminchodroff** 19:29
Let me know if I can provide any more details

**potuz** 19:30
I'm interested in a number of keys that you think you'll have in your list

**benjaminchodroff** 19:58
~100 validators confirmed compromised, but it wouldn’t surprise me if we see over 1000 validators in mainnet submitted to CLWP as it offers convenience and security (set on many nodes via community) to set withdrawal address. Best guess at this time.

**potuz** 20:00
Thanks. ~100 keys or 100 operators. Cc <@361447803194441738>

**benjaminchodroff** 20:02
Validator == single withdrawal key


### 2023-01-27

**arjoon3307** 10:00
Hey y'all, excited for Shanghai/Capella!
I had a question - from what I've read is my understanding of full withdrawals "basically" correct?

Put in a full withdrawal request
every epoch 16 withdrawals requests get picked up so wait for mine to be picked up

then a 27 hour exit period

then I'm put into a queue (which speed depends on the validator count)

Is that right?

**ralexstokes** 10:53
there is no "withdrawal request" object, you can exit your validator and then once you have left the exit queue and become withdrawable (two separate decision points based on several network-wide factors), then the protocol will automatically generate a withdrawal for the remainder of the validator's balance

**ralexstokes** 10:54
the exit queue depends on how many other validators are also exiting at the same time as only a small amount relative to the size of the set can exit per epoch; if you aren't slashed then the withdrawal delay after the exit epoch is around a day; if you are slashed, there is more complex logic with a longer delay until you are withdrawable

**arjoon3307** 15:15
Ah okay thanks! But is the 27 hour period correct?

**pietjepuk** 15:28
There's an exit queue (could be nothing, could be months), then there's a 27 hour waiting period before your exited validator's funds are withdrawable, and then there's a 0-3 day waiting period for your validator funds to be transferred (automagically) to the EL

**thedzhon** 15:35
Hey 👋 

Just wondering regarding the withdrawals sweep. 

I see that both partial and full withdrawals are intermixed and treated with the same priority of inclusion. 
On mainnet it's highly likely, that most of the withdrawals will be partial and, as a consequence, `withdrawable` -> `withdrawn` transition for a validator will take up to ~4 days (though, exiting for the uncrowded queue will take ~27 hours). 

Was it considered to disentangle partial and full withdrawals to prioritize latter ones and, in case if it was, what were the decision drivers to choose opposite?

**pietjepuk** 15:45
> Was it considered to disentangle partial and full withdrawals to prioritize latter ones and
The "first" design had them separate indeed. So it was considered I guess?

> in case if it was, what were the decision drivers to choose opposite?
Simplicity of implementation, not _yet another queue_

**pietjepuk** 15:47
See https://github.com/ethereum/consensus-specs/pull/3068 for when the queue-less design was introduced, and some comments on it (e.g. about its complexity and how it compared to the previous variant)_

**thedzhon** 15:49
Thank you!

**arjoon3307** 17:14
Ah okay, so just to confirm, the queue (which depends on how many people and validator count) is *before* the 27 hour waiting period?

**pietjepuk** 18:43
Correct!

**pietjepuk** 18:44
see the last two lines in https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#initiate_validator_exit for this `withdrawable_epoch` and its delay (relative to the exit epoch)


### 2023-01-30

**arjoon3307** 15:21
Thank you for the knowledge ser


### 2023-02-03

**bbuddha.xyz** 04:39
looks like the withdrawals update is out? 🙂 any pointers on how to get my own instance running connected to a devnet?

**jgm** 09:16
https://notes.ethereum.org/@launchpad/zhejiang


### 2023-02-08

**hossein_mohebbi** 16:40
Anyone know how to make a voluntary-exit on a zhejiang validator

**jgm** 17:29
You can use `ethdo`

**potuz** 21:48
Which CL client are you using, you can most probably find this in their documentation

**hossein_mohebbi** 21:50
I set up my validator with Prysm and tried running what was here https://docs.prylabs.network/docs/wallet/exiting-a-validator
Unfortunately I had issues since I'm not sure if it supported zhejiang
Maybe I was misusing the cmd but right now I am trying to follow ethdo to see if I can use that to make it work

**potuz** 21:51
Oh indeed we may have not considered the devnet for zheijiang specifically, we can probably add this cc <@476250636548308992> ? I'm a little hesitant since this will die soon.

**potuz** 21:52
Actually pinging the right person since we added documentation for this <@884836500037066862>

**hossein_mohebbi** 21:54
<@755590043632140352> how are people exiting on zhejiang currently, I doubt any of the CL clients have devnet support for zheijiang? 
I saw <@412614104222531604> was able to withdraw

**hossein_mohebbi** 21:54
Also do we know the port for the Beacon API endpoint https://beacon.zhejiang.ethpandaops.io ?

**potuz** 21:55
We typically use ethdo on testing

**jameshe5018** 21:57
what was the issue you ran into for this? I did update a bit but the base command can still be used. did you provide it with a wallet-dir?

**hossein_mohebbi** 21:59
Yes and this is the cmd I ran `./prysm.sh validator accounts voluntary-exit --wallet-dir ~/Desktop/ethereum/consensus --beacon-rpc-provider 'https://beacon.zhejiang.ethpandaops.io/' `

**hossein_mohebbi** 22:00
The err was ```[2023-02-08 16:59:56] FATAL accounts: Could not perform voluntary exit error=rpc error: code = Unavailable desc = connection error: desc = "transport: Error while dialing dial tcp: lookup tcp///beacon.zhejiang.ethpandaops.io/: nodename nor servname provided, or not known"```

**jameshe5018** 22:02
it's trying to rpc connect to it, i'm guessing that's probably why and not an http connection. I haven't tried this in a long time but try changing --beacon-rpc-provider to --beacon-rest-api-provider

**hossein_mohebbi** 22:03
yeah so `flag provided but not defined: -beacon-rest-api-provider` I am not sure how else to specify the endpoint

**jameshe5018** 22:04
hmmm  I'll take a look at that, but I think the issue is it's trying to gRPC connect to that endpoint. would need to be a prysm client

**hossein_mohebbi** 22:06
Hm, do you think ethdo might be an alternative option for me to follow through with? the beacon api endpoint is for the zhejiang public node

**jameshe5018** 22:07
oh yeah please ignore my previous comment about using the flag * yes right now both validator accounts voluntary-exit command and the prysmctl won't be able to support REST based exit * as our validator only uses gRPC based connections 😅  ( we're working on migrating to REST for our validator *

**jameshe5018** 22:07
Yes ethdo will be able to do this as well

**hossein_mohebbi** 22:09
So for ethdo it is also a little confusing on how to setup the connection https://github.com/wealdtech/ethdo#setting-up
It seems that I need to specify a port and some extra details depend on the CL client but would you know what it would be for the case of https://beacon.zhejiang.ethpandaops.io ?

**jgm** 22:09
Just specify `--connection=https://beacon.zhejiang.ethpandaops.io/`

**hossein_mohebbi** 22:10
Will try it out  - thanks!

**hossein_mohebbi** 22:17
I just got this fail message ```Error: failed to process: failed to submit voluntary exit: POST failed with status 400: {"code":400,"message":"BAD_REQUEST: Invalid object: gossip verification failed: ExitValidationError(Invalid(TooYoungToExit { current_epoch: Epoch(1642), earliest_exit_epoch: Epoch(1778) }))","stacktraces":[]}```
This is my validator https://zhejiang.beaconcha.in/validator/0xb8a650e4315b5e7674da5365f7fafb2b17db556bc653e944413c10ad890fca1811dea893b164d5737a62f58fe47cf588
In the good news it seemed the command I gave worked and was sending the right request , but it won't let me exit because I am not eligible to exit yet? Why is that?

**jgm** 22:18
You cannot exit until ~27 hours after the validator has been activated.

**hossein_mohebbi** 22:18
The cmd I ran was `./ethdo validator exit --validator=61825 --mnemonic='phrases for the mnemonic ...'   --connection=https://beacon.zhejiang.ethpandaops.io` for anyone wondering

**hossein_mohebbi** 22:19
Ah I see, I did not know that - okay thank you for helping out with this - I will try again later but at least I know how to exit now


### 2023-02-12

**gakonst** 01:26
Maybe dumb Q, is there an intent to expose WithdrawalsHash to the EVM?

**yashkamalchaturvedi** 08:17
Hi everyone! I was reading consensus specs:  https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/beacon-chain.md

Can someone explain this part a little bit or point me to a resource where i can read more about it.
[attachment: Screenshot_2023-02-12-13-46-23-59_320a9a695de7cdce83ed5281148d6f19.jpg]


### 2023-02-13

**.paulharris** 04:47
Basically `historical_summaries` has been added to the state object, https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/beacon-chain.md#historicalsummary which will be better ongoing than `historical_roots` - its storing roots per epoch, which allows someone to validate they're the roots they're following in a fairly lightweight way.

**yashkamalchaturvedi** 04:54
Thanks <@680234424037670912> 🙌

**m.kalinin** 08:55
AFAIK, there is no such intent

**ralexstokes** 15:24
yeah i think better to just expose the beacon state (or block) root a la EIP-4788

**potuz** 15:49
What is the technical problem in doing this? I don't understand why wasn't this considered for Shanghai?

**ralexstokes** 15:53
no technical problem

**ralexstokes** 15:54
i wrote 4788 as it was going to be requisite for "pull"-style withdrawals and when we went down the "push" route, it became far less of a priority

**ralexstokes** 15:54
if someone had been championing it all along the way, it is possible it would have made it in for shanghai

**ralexstokes** 15:55
i personally would like to see 4788 and maybe 2537 in Deneb/Cancun

**jgm** 16:00
Yeah would be very nice to have those two in so that we can verify information from the consensus chain.


### 2023-03-02

**mheuer** 08:38
Hey, I would like to ask in which order the different validator indexes that have been submitted to the BLSToExecutionChange pool will be processed.

**mheuer** 08:43
I am asking because I would like to understand better when validators can expect their first withdrawals after submitting the credential change.
Is the following correct?

~533916 active validators
~58% have 0x00 credentials
~~7200~~ 115200 validators/day can change from 0x00 to 0x01 (16 validators every 12 seconds (per block))

👉 533916 validators * 0.58 / (~~7200~~ 115200 validators/day) = ~~43~~ 4.6 days.

**mheuer** 08:45
So 43 days worst case after submitting the signature. 
But are the indexes processed in a certain order, e.g., starting with 0 or in random order?

**jgm** 08:51
> 7200 validators/day can change from 0x00 to 0x01 (16 validators every 12 seconds (per block))

That's out by a factor of 32, it's 16  * (86400/12) = 115,200

**jgm** 08:53
Ordering of change credentials operations on-chain isn't related to validator index.

**mheuer** 08:54
ah, forgot to multiply by 16 👌

**mheuer** 08:54
And what determines the order?

**jgm** 08:56
Each block will contain operations based on what is in the pool of the beacon node proposing it, the order of arrival of those operations at the node, and the process used by the beacon node to select the operations from the pool.  Some beacon nodes were going to be last in first out, but I'm not sure which ones actually implemented that.  Others may be first in first out, or random, or... it isn't defined in the spec so up to the individual client teams to pick whatever method they wish.

**mheuer** 08:59
Thank you 👌

**sproul** 09:22
For reference Lighthouse is LIFO, and I think Prysm, Lodestar, Nimbus and Teku are too (pretty sure about Prysm and Nimbus)

**sproul** 09:22
LIFO disincentivises spamming at the fork

**nishant0** 09:23
The above is correct, Prysm is LIFO .


### 2023-03-03

**potuz** 16:18
except the changes that are submitted before the fork, to the local node, in which case we will broadcast those randomized and we will do 128 at a time with 500ms intervals. This was Lighthouse suggestion so I think they may still have implemented this way

**sproul** 21:18
Yeah we do the same. Our broadcast order is random, inclusion is LIFO


### 2023-03-15

**robocopsgonemad** 18:58
Can anyone point me to the history of why we initially setup validators with BLS keys instead of EL keys?  I understand how the withdrawal creds upgrade process works, and why its necessary, am just curious as to why we didn't use type 0x01 from the start... Did we just not want to burden registrants with providing 2 keys?

**potuz** 19:10
I think originally we were planning on moving everything to BLS addresses so that we could do aggregation and have more resistance than the current 20 bytes.  I think this comes from this post of Justin Drake https://ethresear.ch/t/pragmatic-signature-aggregation-with-bls/2105. At least this is what Ben Edington claimed in his work which is my unique and only one reference for all history of eth2 https://eth2book.info/altair/part2/building_blocks/signatures

**robocopsgonemad** 19:32
of course, i should've thought to check bens book.... thx potuz


### 2023-04-08

**sansar57** 00:20
Hello folks, I have lost my mnemonics and cant change my withdrawal credentials. Is there any chance that in future, devs will considers this and adjust the process for validator exit and funds withdrawal. i have the validator keys and  and passwords, but cant find the mnemonics. After 2.5 years of contributing to the blockchain, I got stuck with this. There many others like me. Would it be possible to send the funds to another address in the consensus layer after exiting validator duties. From there, with the new address and known mnemonics, the bls can be changed. I know it sounds stupid. Sorry for that. I am not a dev, just an excited ethereum fan who locked his funds 2.5 years ago. 😦

**sky.cactus** 05:56
Such a change would create a significant increased security risk for validators because it would mean that if someone acquires the validator keys they would be able to steal the stake.

**sky.cactus** 05:57
Validator keys are very hot, and the withdraw address is meant to be cold.  It would be bad to give more power than necessary to the hot keys.

**sansar57** 14:51
I got that point. I hope there is another way to get the funds in future.


### 2023-04-10

**ellisaul** 09:53
hey everyone! can please anyone tell me if there is a way to test the prefix change for withdrawal https://notes.ethereum.org/@launchpad/withdrawals-guide now?

**sansar57** 16:10
At least it should be possible to send them back to the address they came from. There has to be a way out.

**pietjepuk** 16:43
But the address the came from is of no importance at all. Those addresses might even have been compromised in the meantime. I wouldn't get my hopes up of a way out; "keep your mnemonic safe" was in huge bold letters everywhere.

**sproul** 21:44
yeah you can test on Goerli where the Capella upgrade is already live, info: <https://goerli.launchpad.ethereum.org/en/withdrawals>


### 2023-04-13

**superlouis.eth** 08:57
Hello! I was surprised to see today that my validator has a pending withdrawal for the outstanding ETH. I didn't know that they would be automatic as soon as the 0x01 withdrawal credentials would be set, I thought it would be on demand only. Does it mean that it will constantly withdraw the outstanding balance to the eth1 address, every few days?

**g11tech** 08:59
yes and its totally free (no gas costs/fee)

**sansar57** 13:02
Let’s see how many BLS addresses aren’t able to change to 0x01.


### 2023-04-14

**lilroland** 13:10
I’m in the same situation. Have my keystore but not seed phrase. Can’t change to 0x01

**lilroland** 13:13
You can use keys to rebuild wallets and transfer funds on the regular chain. What’s the difference in this case?

**sky.cactus** 13:26
The withdraw address keys should be kept far more secure than the validator keys.  This is because an attacker that gets your validator keys can only cause you to lose money, they cannot gain money (caveat for some edge cases).

**sky.cactus** 13:27
If someone has your withdraw keys, they can steal all of your stake.

**sky.cactus** 13:27
This means people are far more careful with how they store/secure their withdraw keys (for good reason), and the validator keys are just thrown onto a server and are generally not particularly protected most of the time.

**sky.cactus** 13:28
For example, you may lock your withdraw keys in a box and bury it under a key and they may have never seen an online computer.

Your validator keys necessarily are on an internet connection computer at all times.

**lilroland** 13:30
I’m just trying to understand though…on Ethereum it’s possible to use those keys to derive a new account. But it’s not possible to use the same method on Beacon chain to convert from 0x00 to 0x01 in order to withdraw the stake. What’s different?

**sky.cactus** 13:31
Perhaps I'm misunderstanding your situation.

**sky.cactus** 13:31
Do you have your original mnemonic?

**lilroland** 13:31
I have everything except that

**sky.cactus** 13:32
I recommend asking over in the EthStaker Discord server.  I think if you have the derived keys you are fine?

**lilroland** 13:32
I guess that’s what I need clarity on

**sky.cactus** 13:32
The mnemonic is just a way to derive many keys from one memorizeable thing, but the keys are what matters.

**lilroland** 13:33
That’s what I had thought. So maybe there’s hope

**sky.cactus** 13:33
EthStaker discord is where I would start.  They are very knowledgeable and very helpful.

**lilroland** 13:33
Thanks.

**lilroland** 13:33
<@403776905012314132> let’s see what we can find there

**sansar57** 15:31
I have tried in the ethstaker discord, they try to refer you to a health consultant. :-). What if it would be possible to send the funds to a newly created address in the beacon chain itself? It’s transfering funds in the same blockchain. The validator keystore is password protected, what is the risk here?

**lightclient** 15:43
your funds are tied to the original mnemonic, if you don't have that your funds are gone - i'm sorry but nothing can be done about it

**sansar57** 15:50
As Roland Wood described, it is possible to send funds with a password and keystore in all blockchain, or do you always type in your mnemonics to make transactions? Validator setup and starting works with the password and keystore, but no withdrawal, that’s absurd a bit. There wasn’t a possibility to enter a eth1-address back in December in the launchpad website, that was added afterwards. Being one of the first  doesn’t pay out sometimes. Yes, it’s my mistake to lose the mnemonics, but still the whole process of bls change is absurd.

**pietjepuk** 16:01
You always have to sign messages with the private key. Rightfully the deposit tool did _not_ write out the private withdrawal key, or we would have had a lot more people having their funds stolen. It was also very clear about there being a distinction between hot/cold keys (signing / withdrawal keys), and that you needed to keep your mnemonic safe.

**sansar57** 16:03
I got that point, but if I lose my node now, I am able to rebuild that thing from scratch. Without any issues. But not able to change an address.

**pietjepuk** 16:04
If you lose your node, and you didn't back up your private signing keys (keystores, or mnemonic of course), then you are not able to rebuild it?

**sansar57** 16:05
I understand that you guys are justifying the current process. Let’s see how many more people having this issue.

**pietjepuk** 16:06
It's not the current process

**pietjepuk** 16:06
It's not new I mean. It's been the process since HD wallets. Keep, mnemonic, safe.

**sky.cactus** 18:23
Do you have the key corresponding to your 0x0 withdraw address?

**sansar57** 18:26
Validator keys, back in December 2020, it wasn’t possible to generate withdrawal keys with deposit-cli. So.

**sky.cactus** 18:27
Ah, if you only have validator keys and not withdraw keys then your funds are functionally burned.

**sansar57** 18:29
That’s all the community can say. I know it’s my own fault.


### 2023-04-15

**potuz** 01:22
I think a case can be made in the future. One such system could be that validating keys are allowed to send messages to change the bls address. These messages can stay on chain for say 1 year. If they aren't challenged by the withdrawal key (or the same validating key) then the bls change takes effect

**potuz** 01:23
This adds a bunch of complexity to the protocol but if there are enough lost keys it may be acceptable IMO

**sansar57** 03:09
That would be awesome. I hope related persons are reading this.

**pietjepuk** 08:25
I'd say that is _very_ dangerous still. Only yesterday there was someone being surprised about partial withdrawals not being opt-in, that's how much people are paying attention to changing rules. It's _less_ dangerous (not perfect, but a lot better) if you require the depositing address to somehow sign the message as well.
Unless hundreds if not thousands of people are affected, not worth the risk to the protocol imo. And even then we'd be setting a precedent similar to an irregular state change, and I don't think anyone wants to reminded of the drama around "recover funds" initiatives like EIP-999.

**sansar57** 10:45
Fee-recipient-address can be set with the validator keys, so …

**pietjepuk** 10:46
Your point being? The fee recipient address doesn't have control over the validator balance

**pietjepuk** 10:52
Anything you add or change to the protocol to retrieve your validator funds goes against the security mechanism implemented (separation of concerns with keys). Simply put, whatever you have to add to get your validator balance back means that _others_ might be put at risk of getting theirs stolen (by not paying attention or whatever other reason). This is strictly _worse_ in consequence than some irregular state change (e.g. EIP-999), and even that couldn't get in. And that was about 500k ETH!

**pietjepuk** 10:53
It fucking sucks having lost your mnemonic, but I would advise against getting your hopes up of ever retrieving those funds.

**sansar57** 11:01
It’s like letting few guys alone to their own fate in a community /society, because they have made a mistake. In order to protect the majority from things which probably will never happen.  Whatever risk you guys are seeing in allowing deposit keys to sign that damn bls-change……

**pietjepuk** 11:04
Again, you say "probably will never happen". That's already worse than consequences of previous "recover fund" proposals (where it was "definitely"), and those also didn't get through.

**potuz** 11:18
What is the actual danger here? That some unsuspecting party has BLS prefix and some hacker claimed a new address and for over a year the unsuspecting party didn't do anything?

**pietjepuk** 11:30
Yes

**potuz** 11:33
I think this is minimal if not zero if done at the right time and with the right parameters, as I said in my post, a case could be made in the future. And the parameters can easily be changed: two years lockup, require the validator to be exited for over a year before accepting the bls change, etc.

**pietjepuk** 11:59
And as i said, similar (although on the EL) proposals have failed, where "minimal if not zero" was not even question. I'm not _against_ recovering funds to rightful owners if it's clear who owns them, but i do think that is a much harder case for lost withdrawal BLS credentials than e.g. some contract errors.

**potuz** 21:12
I think the comparison with EIP-999 is unreasonable. In that case that was about treating a single contract differently than any other contract that may have lost funds. In this case this would be a criteria that would apply to every single one and only someone that has exited his validator for over a year and didn't hear all the warnings that his key has been claimed to change for another year could fall victim of this. While every one that actually lost their mnemonics could honestly recover their funds. It's not about benefiting some vs others, nor treating them separately. Other than protocol complexity I don't understand any pushback against such movements

**jgm** 21:18
I think that this would open up some serious issues.  The protocol is pretty clear that the private key related to the withdrawal credentials are required to access funds.  If we change it in this situation, what about all of the other situations where keys have been lost?  I don't think that it would be a good look for core devs to be picking and choosing which lost funds they are choosing to create a mechanism to access.

**potuz** 22:13
This is not about core devs deciding anything but we as a community doing so, and yes, if there are other situations where keys are lost, can be proven beyond reasonable doubt (and I claim that the setup described above goes beyond anything that is reasonable to doubt) then by all means, we should always pick to recover those funds, it's not me advocating for one case vs others, I would always chose to recover in these cases

**sproul** 23:33
Here's a dumb thought experiment: validators with lost withdrawal keys could sell their ability to double-vote to the highest bidder. The highest bidder could use the double vote to attack the chain in the traditional way (probably ineffective), or to attempt an unbundling attack on a MEV relay.  The validator has "nothing to lose" in a sense because their 32 ETH is already de-facto burnt, so the attacker only has to pay them in excess of the expected value of future proposed block fees (minus running costs). The attacker could also recoup some of the locked 32 ETH by including the slashing themselves in the next slot (if patient/sophisticated).

However, I think the risk to the protocol in this scenario is very minimal, so this doesn't lend any weight to either side of the debate. Could be an interesting strategy for someone to try to recoup their capital though 😳


### 2023-04-16

**potuz** 00:50
There's (at least) one instance that renders the argument I laid above invalid: people that staked with custodial services may be tricked by such mechanisms out of all of their money

**sky.cactus** 04:01
There were other attempts to recover lost funds in a much more broad way, they all failed.

**sky.cactus** 04:04
I don't remember the EIP, or if I ever got enough support to create one, but I tried for a while to get the core devs to agree to recovering cases of lost/stuck/burnt funds via irregular state change when the losses were due to very obvous human error, like contract creation transactions with ETH attached and no calldata.

**libertariansalvation** 11:50
Would you please create a new easy way to withdraw validators rewards without programing/coding skills required to accomplish all these hard tasks?

**potuz** 11:53
I don't see how to accomplish this other than just a nice graphical interface with gui tips to explain the fields. Since you have to do this anyway offline to not expose the mnemonics, very little can be really changed IMO. 
I think the right place for this request is on hardware wallets support: once hardware wallets support BLS signatures and the such (probably they already do?) Then this can be made online

**libertariansalvation** 11:59
My validator is not in any hardware wallet.  There is many ways to guide users to accomplish all these hard tasks.  A video showing how to execute all the steps could be a very good example.

**potuz** 12:01
That's a good point but probably this already exists? The Ethstaker community had several calls with videos demonstrating how to withdraw, perhaps they recorded these? I'd ask in their discord server

**libertariansalvation** 12:03
If you could provide the link to the video (if the video exist) it would be very nice! 😃

**potuz** 12:04
Oh I have no clue, haven't attended the calls, that's why I'm saying to ask in the Ethstaker server since they held the calls

**potuz** 12:05
https://youtu.be/EMQoVtxNaxo

**libertariansalvation** 12:06
Ok. I am asking about withdrawals in the Ethstakers server too. No solution at this moment.

**potuz** 12:06
This is the first hit in YouTube, you can ask in Ethstaker or pinging <@102952036382830592> if he knows more

**libertariansalvation** 12:08
<@755590043632140352>  All right.  I will watch the video to see if this video can help with how withdraw validators rewards.  Thank you!


### 2023-04-17

**sansar57** 19:58
Is there an EIP needed for that? How is that working?

**potuz** 21:33
I think the argument about staking pools being able to steal users funds this way may be enough of a deterrent for anyone to explore this space

**sansar57** 21:40
Isn’t a password still needed for this?

**potuz** 21:41
It's the password that they have to be able to validate

**lightclient** 22:33
also you need to pay for these messages, right? otherwise i can spam the network at no cost?

**potuz** 23:05
These messages can only be sent once

**potuz** 23:05
<@543900561460822016>

**lightclient** 23:07
ah okay right


### 2023-04-18

**pietjepuk** 16:37
I know the onus on people to set their withdrawal credentials properly (i.e. to an EOA/smart wallet they own), but of course some people decided to set it to an address at e.g. Binance or Coinbase. They don't detect withdrawals (as they're a balance increase), so that leaves the funds in limbo. I know it's a long shot, but it'd be great if there's someone in here that knows anyone at CEXes that can make it work for withdrawals. Or can help spread the word to users to _not_ do this, or at least educate Coinbase support on what exactly is going on as they don't quite seem to understand [0]. 

[0]: "While the block explorer shows that the transaction was successfully completed, the funds were not received by Coinbase because we don’t currently support this crypto via that network."

**sky.cactus** 17:23
This is pretty par for the course when working with a large faceless company, especially ones where Ethereum/stakers aren't their primary business/revenue stream.

**sky.cactus** 17:24
I agree though, if anyone has contacts at exchanges it would be valuable to find out if they are aware of the problem and if they are working on a plan to resolve it or not.  Similarly, would be great for any exchanges listening in to publicly announce acknowledgement and/or plans to resolve the issue.

**pietjepuk** 19:11
Isn't requiring deposit address ownership enough for this? I still think it's unlikely this'll ever get anywhere, but still, out of curiosity.

**sky.cactus** 19:45
I would imagine that staking with a pool goes something like user => pool_contract => deposit_contract, so "deposit address" would be the staking pool, not the user.

**pietjepuk** 19:50
I vaguely remember that not being the case, and if it is, it's still a single transaction originating from user. I assume we're talking about hosted (32 ETH) validators here, not < 32 ETH ones (where you pool assets, and the staking service can already steal your funds).

**sky.cactus** 19:51
One could easily imagine a pool that lets you (or even requires you) deposit in one transaction and execute in another.

**sky.cactus** 19:52
I believe some of the staking pools are designed such that they cannot steal your funds, but I don't follow pool design closely.

**sky.cactus** 19:52
I think the worst they can usually do is burn your funds or use them to launch an attack?

**sky.cactus** 19:53
In the case of Rocket Pool I believe the design is that the pool operator cannot burn/attack with your funds but a 16+ ETH holder can?

**pietjepuk** 19:54
I think <@755590043632140352> is just talking about pools that have your validator keys (or generated them for you), but you have the withdrawal BLS keypair or the validator has an associated withdrawal address that's yours. Not Rocket Pool, not any other fancy thing out there.

**sansar57** 20:06
<@755590043632140352> as you mentioned, if the validator_key isn’t challenged by the withdrawal _key for let’s say a year, a case can be made for signing BLS changes with the validator key. For guys who have their mnemonics, this shouldn’t be a problem and by that time, most of the addresses are changed to execution layer addresses already and it can be done only once. For all remaining people with lost mnemonics, the validator_key can be an option out, after exiting validator duties. Does it really matter for one who lost his mnemonics and has no access to his funds, if the pool operators trying to steal it? At this point, they are useless anyway, besides earning fees. I might miss some other points, i am no dev.

**sky.cactus** 20:20
The argument is that the same rule change that would allow recovery for lost mnemonics would also allow for theft by pools.

**potuz** 20:24
This I think is a no go immediately cause the huge number of deposits that came from cex, also technically it's very hard to implement as it mixes consensus with execution. Don't think that will gain much

**pietjepuk** 20:24
How did people deposit from a CEX?

**potuz** 20:25
I don't know at all how cex even work, but have a bunch of people on our discord saying that their deposit came from a cex

**potuz** 20:26
Perhaps it's impossible? If they don't provide a UI to send the deposit data

**pietjepuk** 20:26
I'd say so, but there are weird things out there

**potuz** 20:46
Yeah I was guiding myself from hearsay but a quick look and the major ones at least did not provide a way to deposit

**potuz** 20:48
Still, I think it's  very hard to implement and may have tons of problems itself


### 2023-05-17

**rubo2** 18:27
<@420951281910284289> just noticed that withdrawals faq needs a small revision at https://notes.ethereum.org/@launchpad/withdrawals-faq#Q-What-are-0x00-and-0x01-withdrawal-credentials-prefixes:
> The first two bytes
this either should be "*the first byte*" or "*the first two digits*"

**trent_vanepps** 20:47
I don’t think I own this note but can’t see who the actual owner is - you should message them!


### 2023-05-18

**rubo2** 09:44
hmm, just saw `tvanepps` on top of the page, thought it was you. maybe <@552133098075193354> or <@291925846556540928> know then?

**potuz** 10:10
Who is @launchpad? there? Perhaps <@550420431744794624>


### 2023-08-04

**sky.cactus** 06:24
Has any research been done on validator withdraw privacy?  Making it so, by default, when you receive validator rewards/payments it isn't linkable back to your deposit address.

**sky.cactus** 06:24
Happy to receive any links to existing research/discussion on the subject!


### 2023-08-05

**potuz** 09:11
Isn't this the case already? You can specify any recipient for proposal rewards and for withrawals you can set any address on the deposit and/or your bls change message

**potuz** 09:12
Ah you probably mean that this is still linked to your original address

**potuz** 09:13
Yeah you have to submit your deposit through a mixer I guess

**sky.cactus** 09:23
Right.  The idea with privacy by default is that everyone who stakes would have their deposit and withdraws unlinked.  This has two very significant benefits over opt-in privacy layers:
1. Anonymity set is all validators.
2. It normalizes privacy as people will have to go out of their way to remove their privacy.


### 2023-09-04

**yperbasis** 09:21
Is there something similar to etherscan that tracks BLSToExecutionChange events?

**jgm** 09:44
They are consensus operations, so perhaps beaconcha.in

**yperbasis** 10:53
Is it possible to show all BLSToExecutionChange events for a specific eth1 address?

**yperbasis** 11:05
Such tracking is useful for accounting because it shows assignment of the beneficiary of staked ETH.

**jgm** 13:11
Isn't that information easier to pull from the validator list in the current state?

**yperbasis** 14:19
For accounting purposes the time of historical events can be relevant. But say I'm happy to look at the current set to list validators who have a particular eth1 withdrawal address. Is there a public website that can do that?

**jgm** 14:27
Not that I know of.  You're best off querying a local beacon node as validator info is quite large, but if not you could use (e.g.):

```
curl -s http://mainnet-consensus.attestant.io/eth/v1/beacon/states/head/validators | jq -r .data[].validator.withdrawal_credentials | sort | uniq -c | sort -rn | head -10

 269070 0x010000000000000000000000b9d7934878b5fb9610b3fe8a5e441e8fad7e293f
  45347 0x010000000000000000000000210b3cb99fa1de0a64085fa80e18c22fe4722a1b
  45316 0x0100000000000000000000008e609ac80f4324e499a6efd24f221a2caa868224
  13045 0x0100000000000000000000001cedc0f3af8f9841b0a1f5c1a4ddc6e1a1629074
  12349 0x010000000000000000000000e839a3e9efb32c6a56ab7128e51056585275506c
  11208 0x010000000000000000000000eee27662c2b8eba3cd936a23f039f3189633e4c8
   8451 0x0100000000000000000000007e2a2fa2a064f693f0a55c5639476d913ff12d05
   6366 0x0100000000000000000000008306300ffd616049fd7e4b0354a64da835c1a81c
   5300 0x010000000000000000000000a8c62111e4652b07110a0fc81816303c42632f64
   4452 0x0100000000000000000000006357e4bdaff733dfe8f50d12d07c03b3bed0884b
```


### 2023-09-17

**prestonvanloon** 14:22
<@404294839908171778> try here. Is there any work in progress on updating withdrawal addresses after BLSToExecutionChange has been set already?

**prestonvanloon** 14:23
I remember this post from a few years ago: https://ethresear.ch/t/simple-withdrawal-credentials-rotation/9555/10

**prestonvanloon** 14:24
here's another relevant post <@404294839908171778> https://ethresear.ch/t/preparing-withdrawals-for-compromised-validator-or-withdrawal-keys-fao-zilm/10453

**buthe3000** 14:25
I made a script but the hacker is faster. He's taking out the funds at 10 seconds

**buthe3000** 14:25
0x06418d05a3C5ac39A90002Aae67C6a3b6E3b9aA4

**buthe3000** 14:25
This is my withdrawal address which is compromised

**buthe3000** 14:27
The hacker is took out 28.8 eth twice and left 3.64 ETH

**buthe3000** 14:29
https://www.reddit.com/r/ethstaker/comments/12kodrr/compromised_withdrawal_address/?xpromo_edp=enabled

**buthe3000** 14:29
<@399309815517544451>, this is my problem. Same as this guy

**prestonvanloon** 14:31
yeah, seems like it

**buthe3000** 14:31
Can we change the withdrawal address? As mine is compromised

**buthe3000** 14:31
I have 30 validators

**prestonvanloon** 14:32
It's not possible right now, but there may be some work in progress or EIP we can surface again

**buthe3000** 14:32
2 i lost before when i tried to download them

**buthe3000** 14:33
If you can do this it would be awesome. I'll be very grateful

**sky.cactus** 14:36
Reach out to the Flashbots Whitehat rescue group.  They may be able to do a recovery.  They charge a hefty fee, but less than the hacker.  😬

**buthe3000** 14:37
Where can I find them?

**sky.cactus** 14:37
Looks like there are some links in that Reddit thread.

**buthe3000** 14:38
I'll try

**buthe3000** 14:38
Thank you

**jgm** 15:09
Don't hold out your how for any EIP to save you, anything that is proposed will have to assume you have control of the withdrawal address, so a hacker could change the credentials ahead of you. As mentioned, working with a rescue group is the best option.

**buthe3000** 18:10
Yes but i don't know where to find those.


### 2023-09-18

**sky.cactus** 06:09
https://docs.flashbots.net/whitehat


### 2023-09-19

**buthe3000** 09:58
Thank you. I'll go into and keep you updated with it


### 2024-05-22

**blackjack0513** 11:26
Hey, I am working on creating an API to automate validator exit, I would appreciate it if someone can provide guidance as to how the exit message signing procedure works. Took ethdo as a reference to replicate it but kept on getting gossip verification failed error when I tried to send the message to the beacon API. Thanks in advance! ✌️


### 2024-11-11

**akachi0905** 23:39
Did you resolve this issue?


### 2024-12-20

**timbeiko** 18:00
Anyone opposed to moving this channel to the graveyard 🪦 ?

