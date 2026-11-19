# #breakout-room

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2020-09-04

**poojaranjan** 15:04
Herding participants for a breakout discussion on EIP-2718

**poojaranjan** 15:05
Author - <@!301186049323958275>

**poojaranjan** 15:05
Working on implementation - <@!543900561460822016>

**poojaranjan** 15:05
HFC - <@!187490121698770945>

**poojaranjan** 15:06
Geth - <@!211091239112671234>

**poojaranjan** 15:07
OpenEthereum - <@!414247794375655424>

**poojaranjan** 15:08
TurboGeth - <@456226577798135808>

**poojaranjan** 15:08
Besu - <@!552133098075193354>

**poojaranjan** 15:08
Trinity - <@!364458974906548225>

**poojaranjan** 15:09
Proposal for meeting  - Date & Time

**timbeiko** 15:09
I think the best people from Besu to be part of this are <@!574864862338088960> and <@!680337202521440470>

**poojaranjan** 15:10
Thanks <@!552133098075193354>

**poojaranjan** 15:10
please feel free to "@" anyone from your team who is working on that EIP.

**poojaranjan** 15:10
Monday, Sep 07 at 1400 UTC

**poojaranjan** 15:11
Monday, Sep 07 at 1800 UTC

**poojaranjan** 15:11
Friday, Sep 11 at 1400 UTC

**poojaranjan** 15:11
Friday, Sep 11 at 1800 UTC

**poojaranjan** 15:11
alternate time

**poojaranjan** 15:12
Pls vote on suggested date and time to lock a date and time for zoom meeting

**mrchico_** 15:12
> Geth - <@!307777296406806529>
<@!642887713246150666> <@!211091239112671234>

**holiman** 15:24
Monday, Sep 07 at 1400 UTC

**poojaranjan** 15:26
thanks <@!211091239112671234> ! Can we have 👍 on date that would be helpful to count and decide on a date to finalize, thanks!

**poojaranjan** 15:43
<@!307777296406806529> edited the name on the list to avoid confusion, thanks for tagging the correct individual 🙂

**sky.cactus** 16:17
I can do Monday UTC... but only if someone sends out one of those useful 24-hour and 10 minute reminders because I don't know how to work a time zone.  😉

**poojaranjan** 16:31
Sure!

**sky.cactus** 16:32
I did setup my own reminder, I am just not very confident I got the time zone right.  😬

**timbeiko** 17:40
Should we create an agenda on the ethereum/pm repo? Or a calendar invite so people don't miss it 😄 ?

**poojaranjan** 17:49
> Should we create an agenda on the ethereum/pm repo? Or a calendar invite so people don't miss it 😄 ?
<@!552133098075193354> I think creating an agenda is a good idea from future reference point of view.

**poojaranjan** 17:57
However, I don't mind sending calendar invite with zoom link. Feel free to dm me or share email here, if a calendar invite is requested.

**poojaranjan** 17:58
So far, we've received confirmation for first option only - Monday, Sep 07 at 1400 UTC. Let's wait till tomorrow, and if no one has an alternate suggestion, we will go ahead with Monday?

**timbeiko** 17:58
Here is the agenda: https://github.com/ethereum/pm/issues/204

**timbeiko** 17:59
Yeah, let's see for the date. We can update it as needed. If people can add comments or ping me here about discussion topics, I'll add them to the list 😄

**poojaranjan** 18:11
My impression was that we're planning to discuss only EIP-2718 in this meeting. Do people want to include EIP-2929 as well in the agenda?

**timbeiko** 18:16
Oh, my bad. I thought it was all of YOLOv2, but 2718 was clearly the biggest bit of it.

**poojaranjan** 18:49
No worries! I think we can have a discussion focused on EIP-2718 and it being on YOLOv2. If time permits and we have the right set of people on call, other EIPs considered for YOLOv2 may also be discussed.

**madeof_tin7509** 21:34
Can we add the breakout room EIP to the channel text?

**madeof_tin7509** 21:34
It will help me keep track of what we are talking about where easier.

**hudsonjameson** 21:50
<@!187490121698770945> are you talking about the channel name?

**madeof_tin7509** 21:59
Yes

**madeof_tin7509** 21:59
breakout-room (EIP-2718)
or something like that.

**madeof_tin7509** 22:00
I can make the edit, I wanted to get feedback first if others agreed it is a good idea.

**hudsonjameson** 22:53
I think we should avoid labeling the breakout-room for specific EIPs, because that will very quickly create a ton of channels when really the breakout room should be to organize calls with some context around the issues brought up in the ACD calls primarily

**madeof_tin7509** 23:45
Could we reuse this one?

**madeof_tin7509** 23:45
It would be nice to see the current topic of the breakout room, even it it rolls into different ones as we go


### 2020-09-05

**poojaranjan** 00:04
We can pin a message with an EIP name under discussion, if its helpful

**hudsonjameson** 00:27
Yeah pinning a message would help. My dear about naming it is that it will confuse people who may need to use the room for coordination beyond the EIP listed as the room name. Open to other comments though.

**sky.cactus** 02:42
I'm fine with a channel per breakout, pinned message to EIP, or topic updates.  Keep in mind, that one can freely create, rename, delete channels in Discord so you *can* have ephemeral channels effectively.

**sky.cactus** 02:42
In another server I am in they have a whole set of channels that just rotate through usage so history is retained, but they can have per-question channels at any given point in time.

**sky.cactus** 02:42
May be overkill in this case.  🤷

**sky.cactus** 13:57
Hmm, removing RLP from 2718 introduces the problem of potential replay attacks with legacy transactions.

**sky.cactus** 13:58
I *think* we can avoid it by just asserting that `6` and `9` is not a valid transaction type?

**sky.cactus** 14:05
Current transaction signatures sign a payload that starts with `6` (pre-EIP-155) or `9` (post-EIP-155) since that is the first byte of an RLP encoded transaction of length 6/9.  So if you have a 2718 transaction where the first byte is the transaction type and the remaining bytes are the transaction payload, then you *may* end up with a signature overlap.

**axic3354** 14:05
I don't fully understand why is it a good idea allowing the translation to be transparent from old format to the wrapper format. The signature in that case only covers the inner payload.

**sky.cactus** 14:05
> allowing the translation to be transparent from old format to the wrapper format
What do you mean?

**sky.cactus** 14:06
Currently, the translation from old format to new is *not* transparent.  You have to take a step to actually convert.

**axic3354** 14:07
On the call it was explained it can happen transparently in the client, e.g. old transactions remain valid.

**sky.cactus** 14:07
Oh, old transactions remain valid only for client APIs, which is only a suggestion in the spec, not a requirement.

**sky.cactus** 14:07
This makes it so legacy signing tools (e.g., MetaMask) don't have to update.

**axic3354** 14:08
You mean `sendRawTransaction` or what exactly?

**sky.cactus** 14:08
Yeah, `sendRawTransaction`.

**axic3354** 14:08
Well that practically means the old transaction format remains valid?

**sky.cactus** 14:08
Not over devp2p or as part of a block (transaction merkle trie).

**axic3354** 14:09
If the signature does not extend beyond the payload, then the old format is valid, no matter what, if i understand it correctly.

**axic3354** 14:09
As one can freely wrap and unwrap without changing the signature.

**sky.cactus** 14:09
The issue I brought up above is that someone may have signed something 2 years ago like `[6, ...]` and once we introduce transaction type `6`, if we go with "no RLP encoding, just first byte is type" then `[6, ...]` may mean something different and that signature from 2 years ago may sign something valid and new.

**sky.cactus** 14:10
All transactions *except* type `0` **SHOULD** include the transaction type in the signature.

**sky.cactus** 14:11
Otherwise you have to deal with ensuring there is no overlap between types, which is a big motivation for the EIP in the first place.

**sky.cactus** 14:11
🤔 I should strengthen the wording on that to say that the signed payload should include the transaction type *first*.

**axic3354** 14:12
Btw to avoid that overlap is why I had that weird idea for the first byte, see <#745077610685661265>.

**axic3354** 14:12
But I am just trying to understand all aspects better, and whether it is a good idea allowing this transition period of old transactions remaining valid.

**sky.cactus** 14:13
Hmm, which weird idea?

**sky.cactus** 14:14
I am generally against transition periods where we allow multiple formats of the same thing over the P2P protocol and in blocks if we can avoid it.

**sky.cactus** 14:14
In this case, I think we can avoid it pretty easily.

**sky.cactus** 14:15
The problem we face right now with introducing new transaction types (without 2718) is that you **MUST** ensure that there is no overlap in signed data with all other transaction types out there.  This rapidly becomes a minefield for EIP authors.

**sky.cactus** 14:17
It also is a burden on client developers because they can't just switch on some number, they have to differentiate between each transaction type in some special way.  Like "if it starts with a 6 that means it is either legacy transaction type or that new one that doesn't use RLP and to tell the difference we need to read it as RLP and then check to see if the 6th item is an RLP list or not."

**sky.cactus** 14:30
I'm thinking about making legacy transactions type 6 (pre EIP-155) and type 9 (post EIP-155).  That may reduce client complexity a little bit (by making it easier to differentiate those two types without having to first decode everything), and it would protect us from future replay attacks for those type numbers.


### 2020-09-06

**sky.cactus** 11:25
Thought about it some more <@!425279588009246720>, and I actually think that what we want is `0 || v || r || s || rlp(nonce, gasPrice, gasLimit, to, value, data)`, which is equivalent to `ssz(0, v, r, s, rlp(nonce, gasPrice, gasLimit, to, value, data))`

**sky.cactus** 11:26
Correct me if I'm wrong, but I believe currently in Ethereum, in order to verify the signature you actually have to unpack the RLP encoded transaction, remove the signature, and then re-pack into RLP without the signature.

**_andlan** 11:27
<@301186049323958275> yes you're right

**sky.cactus** 11:27
By extracting the signature out of the RLP encoded part, we can make it so you can verify the signature without having to decode and then encode.  If we are going to do that anyway, SSZ seems like a good choice because it can either be treated as SSZ *or* it can be treated as just 4 fixed size values concatenated followed by a dynamic sized value (which can be extracted without any specialized decoder if desired).

**sky.cactus** 11:28
e.g., `v = transaction_bytes.slice(1, 33)`

**sky.cactus** 11:29
Hmm, actually not quite.

**protolambda** 11:29
SSZ dynamic length values have a prefix in the fixed part though. Are you defining it as a SSZ container with 5 fields? (0, v, r, s, rlp)?

**sky.cactus** 11:29
Yeah, the idea would be SSZ container with 5 fields.

**sky.cactus** 11:30
And I believe you are correct, the 5th field would be an offset (though always the same in this case).

**protolambda** 11:30
Indeed

**sky.cactus** 11:30
How large is the pointer?

**protolambda** 11:30
Just 4 bytes

**protolambda** 11:31
It's more interesting when you've many dynamic fields

**sky.cactus** 11:31
```
ssz(0, v, r, s, rlp(...)) == 0 || v || r || s || pointer || rlp(...)
``` seem about right?

**protolambda** 11:31
Yes

**sky.cactus** 11:31
Where `v`, `r`, `s` are each 32 bytes, `0` is 1 byte, and `pointer` is 4 bytes.

**sky.cactus** 11:31
So it would be trivial to decode without an actual SSZ decoder (which is nice), or if you have an SSZ decoder that will work too.

**sky.cactus** 11:32
The SSZ data pointer is offset from beginning, or offset from the pointer?

**sky.cactus** 11:33
Would it just be a 4-byte `0` in this case?

**protolambda** 11:33
Offsets include the length of the fixed size part, incl pointer.

**sky.cactus** 11:34
So `101` (1 + 32 + 32 + 32 + 4)?

**protolambda** 11:35
The need for a pointer when there's only a single dynamic field is one of the few things that SSZ does  "inefficiently", but is there for consistency

**protolambda** 11:35
Yes, 101, as little endian uint32

**sky.cactus** 11:36
Bleh, little endian.  My nemesis.

**sky.cactus** 11:36
`0x65000000`?

**protolambda** 11:37
Looks correct

**protolambda** 11:38
If you end up adding a field, it would have it's fixed size contents encoded in place, a pointer if it's dynamic length

**protolambda** 11:39
So the old pointer to the rlp may then skip over those new contents

**protolambda** 11:40
SSZ is not meant for forwards compatibility like this, and rather uses versioning outside of the encoded data. But I guess it's something to consider here

**sky.cactus** 11:40
Doesn't matter here, we won't be messing with legacy transaction format in the future.

**sky.cactus** 11:41
We merely need to wrap legacy transactions in the new 2718 format is all, and I'm trying to do it in a way that maybe helps clean up the whole "decode => encode => verify" shenanigans along the way.

**sky.cactus** 11:41
Bleh, though EIP-155 is going to cause complications.

**sky.cactus** 11:41
Since there are actually 2 valid legacy transaction formats, and they are currently encoded in a way to make them look the same.

**sky.cactus** 11:43
I guess we can create two initial transaction formats:
```
ssz(0, v, r, s, rlp(nonce, gasPrice, gasLimit, to, value, data))
ssz(1, v, r, s, rlp(nonce, gasPrice, gasLimit, to, value, data, chainId, 0, 0))
```

**sky.cactus** 11:44
Will baloon the spec a bit because I'll have to specify what `v` is (`yParity + chainId * 2 + 35` for one and `yParity + 27` for the other.

**sky.cactus** 11:46
🤔  though, we could just drop `v` and have `yParity` instead.  Would save some space (technically `v` right now is 4-bytes I believe).

**sky.cactus** 11:46
And would make the signature verification algorithm a bit simpler.

**protolambda** 11:46
Alternatively `ssz(v, r, s, x || legacy_rlp)`, and versioning outside of the encoding (not sure about context here, but works for us in eth2 req/resp protocol)

**sky.cactus** 11:47
Versioning is *technically* outside of the encoding.

**sky.cactus** 11:47
`TransactionType || Payload`

**sky.cactus** 11:47
It just so happens that with SSZ you can move that *into* the SSZ container if you want.

**protolambda** 11:49
You seem to have a better overview of all the context and legacy here, whatever works best. Lmk if you've other questions about SSZ

**sky.cactus** 11:52
I think I understand SSZ *enough* for the moment.  Thanks!

**axic3354** 11:54
I still haven't had the time to read through stuff (trying to have a weekend lol), but if we want to utilise the benefits of a fixed-size encoding (including SSZ), then we should agree on https://eips.ethereum.org/EIPS/eip-2681

**axic3354** 11:54
<@!211091239112671234>'s recommendation can be seen on the discussion URL

**sky.cactus** 11:54
> trying to have a weekend lol
Man, that sounds nice... weekends are when I get caught up from falling behind during the week.  😛

**axic3354** 11:55
I've done way too many non-weekends in the past X years and it is just not healthy long term

**sky.cactus** 11:55
I agree that 2681 should be pushed to final.  I don't think it matters for 2718 though because we don't want to re-encode the signed portion, only the signature + signed data container.

**sky.cactus** 11:56
So nonce (for 2718) will still live *inside* the rlp encoded bit.

**axic3354** 11:56
If you want to have a fixed-size encoding of nonce, currently it has to be 32 bytes long...

**sky.cactus** 11:56
Agreed.  However, we won't be getting fixed size encoded nonces with 2718 (because of backward compatibility).

**sky.cactus** 11:57
Traditionally, if you have a `parity` variable, does 0 mean even and 1 mean odd?

**axic3354** 11:58
You can look at the definition for serial communication, perhaps that is what you could call "traditional"

**axic3354** 11:58
And IIRC serial communication had both 🙂

**sky.cactus** 11:59
I think that is a bit different from mathematic parity.

**sky.cactus** 12:01
We need the "parity of the y value" in order to recover the address from a signature and signed data.

**axic3354** 12:01
> 🤔  though, we could just drop `v` and have `yParity` instead.  Would save some space (technically `v` right now is 4-bytes I believe).

Even if you drop `v` in the style of EIP-2098, you still need to introduce a field for `chanid`. So it is making one thing clear at the expense of making another one less clear.

**sky.cactus** 12:02
My tentative plan is:
```
`0x00 || yParity || r || s || 0x65000000 || rlp(nonce, gasPrice, gasLimit, to, value, data)
`0x01 || yParity || r || s || 0x65000000 || rlp(nonce, gasPrice, gasLimit, to, value, data, chainId, 0, 0)
```

**sky.cactus** 12:03
That is SSZ compatible, but also easily decoded without any SSZ library.  It also gets rid of the awkwardness of extracting the chainId from `v` that legacy transactions had, and it gets rid of the silly `+27` thing (which I never understood and suspect someone will explain to me why it is absolutely critical at some point).

**axic3354** 12:03
The +27 came from the encoding in Bitcoin which I think had it due to the some ASN.1 encoding rule in some IETF spec.

**sky.cactus** 12:03
This would also mean that you no longer have to `verify_signature(rlp_encode(strip_signature(rlp_decode(transaction))), extracte_signature)`, which is annoying.

**axic3354** 12:05
So you are not "dropping" `v`, just renaming it.

**sky.cactus** 12:05
Renaming it and simplifying it.  I don't want to call it `v` because there is *sooo* much baggage with `v` in Ethereum.

**axic3354** 12:05
btw the sign RPC method used it without the +27 for a long while

**sky.cactus** 12:05
Yeah, that is the kind of baggage I'm referring to.  🙂

**axic3354** 12:05
What is the `0x6500....` thing ?

**sky.cactus** 12:06
Just makes the whole thing SSZ compatible, should one wish to use an SSZ encoder/decoder.

**sky.cactus** 12:06
If you just want to do positional extractions or concatenation you can, if you happen to have an SSZ encoder/decoder you could use that too.

**axic3354** 12:07
Is this just the re-encoding of the current signed RLP?

**sky.cactus** 12:07
I'm not married to that solution, just seemed like it would be nice to make it SSZ compatible at the cost of 4 bytes.

**axic3354** 12:07
Or which format is this? 🙂

**sky.cactus** 12:09
Yeah, so we would take a legacy raw transaction (either from a third party signer or during pending pool upgrade at fork block) of the form `rlp(nonce, gasPrice, gasLimit, to, value, data, v, r, s)` and convert it into either type 0 transaction or type 1 transaction depending on the value of `v`.  We would then have either a type 0 or type 1 eip-2718 transaction that gets gossiped over devp2p or included in a block.

**sky.cactus** 12:09
The type 0/1 transactions are simpler to validate and process than legacy transactions because we get rid of all of that baggage/complexity from eip-155, and we get rid of the need to decode/encode in order to validate the signature when processing a block or processing a devp2p message.

**sky.cactus** 12:10
My belief is that overall, client complexity will decrease slightly with this change as clients can move all of the EIP-155 and decode/encode complexity out to the edges (e.g., JSON-RPC layer).

**axic3354** 12:12
I don't remember, is the tx RLP serialised prior to signing with r/v/s set to 0 or those fields are skipped?

**sky.cactus** 12:12
I think overall the transaction size on the wire and on-disk (assuming it is stored on disk in wire encoded form) may decrease slightly as well, but I haven't actually run the numbers (it also may be slightly larger).

**sky.cactus** 12:14
Signing today goes like:
```js
to_be_signed = rlp(nonce, gasPrice, gasLimit, to, value, data, chainId, 0, 0)
// or: to_be_signed = rlp(nonce, gasPrice, gasLimit, to, value, data)
yParity, r, s = secp256k1(to_be_signed)
v = yParity + chainId * 2 + 32
// or: v = yParity + 27
raw_transaction = rlp(nonce, gasPrice, gasLimit, to, value, data, v, r, s)
```

**axic3354** 12:15
I think the fields are included as 0, so your "type = 0" above should have `rlp(..., 0, 0, 0)`

**axic3354** 12:16
If the goal is to accommodate extremely old hardware wallets, which I think we have to to avoid loss of funds.

**sky.cactus** 12:16
Only for EIP-155.  Pre-155 transactions are still valid (only 6 fields).

**sky.cactus** 12:17
Pre-155 transactions have 6 fields in the signed data, post-155 transactions have 9 fields in the signed data.

**sky.cactus** 12:18
In order to tell which type a transaction is, you have to extract `v` and then look to see if it is 27 or 28 (if so then it is a pre-155 transaction).  Once you have that information you then need to rebuild the signed data from the extracted raw transaction and then validate the signature against it.

**sky.cactus** 12:19
The whole thing is quite the PITA for both validators and signers IMO.

**axic3354** 12:19
I know, dealt with this myself, but luckily excluded myself from this part for at least 2 years now.

**sky.cactus** 12:20
Oh man, you get weekends *and* you haven't had to deal with ETH1 signing/validation for 2 years?!  I envy your life so much....

**axic3354** 12:20
Apparently my weekends are screwed 😬

**sky.cactus** 12:20
Well, you still have the second part at least... until today.

**sky.cactus** 12:20
I guess I have destroyed your life today huh.  My bad.

**axic3354** 12:21
I can tell you that working on instruction sets comes with their own problems 🙂

**sky.cactus** 12:22
Back to the original question, if I call the value `yParity`, will people naturally think that means "y is even" when the value is `0` and "y is odd" when the value is `1`?

**sky.cactus** 12:22
And if so, is it natural enough that I can skip defining that explicitly, or is it uncertain enough that I should probably define `yParity` in the spec?

**axic3354** 12:38
In any case defining it has no downsides.

**poojaranjan** 14:14
Adding Nethermind - <@!489256758989029405>

**poojaranjan** 14:15
EIP-2718: Break out-room discussion is scheduled on Monday, Sep 07 at 1400 UTC.

**poojaranjan** 14:15
Agenda: https://github.com/ethereum/pm/issues/204

**poojaranjan** 14:15
Zoom details will be shared in this channel.


### 2020-09-07

**sky.cactus** 02:10
🤔  Do all transaction types need to share a hashing mechanism, or can that be left up to individual transaction types?

**sky.cactus** 02:11
I don't think it matters, since any hashing algorithm is unlikely to produce any overlap with another for different inputs.  However, it reduces complexity of the specification and client code if we have all transactions share a hashing mechanism.

**lightclient** 04:00
I think there should be a strong recommendation that they share the same hashing mechanism, but I’m not sure that it is a requirement for all future tx types

**timbeiko** 13:28
Here is a zoom we can use for the call in ~30 minutes: https://consensys.zoom.us/j/97683842262

**lightclient** 14:02
<@!187490121698770945> looks like we might be jumping on this zoom rather than google hangout (i thought i saw you in the hangout when i tried to join, disregard otherwise)

**madeof_tin7509** 14:04
I did lol

**madeof_tin7509** 14:05
joining the zoom call now. Thanks for noticing

**madeof_tin7509** 14:07
https://github.com/ethereum/eth1.0-specs/projects/1

**madeof_tin7509** 14:08
https://github.com/ethereum/eth1.0-specs/projects/1#column-10680418

**axic3354** 14:13
https://github.com/ethereum/pm/blob/master/All%20Core%20Devs%20Meetings/Meeting%2089.md#4-eligible-for-inclusion-efi-eip-review

**axic3354** 15:06
https://github.com/ethereum/devp2p/blob/master/caps/eth.md#transactions-0x02

**poojaranjan** 15:51
Summary of today's meeting - https://github.com/ethereum/pm/issues/204#issuecomment-688404926

**axic3354** 17:32
Tired to collect all suggestions around new transaction features (and added some wishes from me): https://notes.ethereum.org/@axic/Hyrc1i7ED

It is only a rough collection and an attempt to distill all these features into some cohesive set of transaction types/formats.

**axic3354** 20:00
Added a crazy idea on the bottom of this document where external transaction types are replaced with "rich transaction". I'm curious about the gas cost of those and the complexity they introduce. Likely it is too early to have these introduced.

**Deleted User** 20:04
<@!425279588009246720> if all these types of transactions can somehow co-exist in our new transaction pool network, that would be awesome 🙂

**axic3354** 20:57
🤽‍♂️

**axic3354** 20:57
waving from the pool ^^

**Deleted User** 20:59
https://tenor.com/view/pool-party-puppy-party-dog-swimming-swimming-splash-gif-5448098

**Deleted User** 20:59
this is how the transaction pool will look like

**axic3354** 20:59
I wish ACD would be like that


### 2020-09-08

**sky.cactus** 11:39
Ended up super busy today, so probably won't get 2718 updated until tomorrow.  Tentative plane:
* Split the EIP in two, one for the new transaction/receipt formats and one for the new legacy wrapper transaction type.
* Remove everything about deprecation of the legacy format from the EIP.
* Extract the devp2p changes into their own EIP with improved definitions that better align with reality.
* Change transaction/receipt root merkle path back to an RLP encoded integer
* Create EIP for JSON-RPC endpoints for new transaction format (naming welcome)
* Update EIP-2930 to be in line with latest iteration of 2718
* Update EIP-2711 to be in line with latest iteration of 2718 (and potentially revamp it with help from <@!425279588009246720>)

**holiman** 12:32
Was going to implement "EIP-2565 option 2", thought it was just changing a constant. Nope: https://github.com/ethereum/EIPs/pull/2955

**timbeiko** 14:16
Do we know if the author (Kelly Olson, I think?) is on discord?

**poojaranjan** 14:16
yes

**poojaranjan** 14:17
i will DM you his discord

**timbeiko** 14:18
cc: <@!598593394985533473>

**holiman** 14:19
He (they all) should have been pinged by the merge-bot, if nothing else

**axic3354** 14:34
There were also some relevant comments on https://github.com/ethereum/EIPs/pull/2892

**poojaranjan** 14:41
Breakout-room discussion meeting#2

**poojaranjan** 14:41
Date & Time: Monday 14 September 2020, at 14:00 UTC

**poojaranjan** 14:41
Agenda:  https://github.com/ethereum/pm/issues/207

**axic3354** 14:42
Would it make sense having specific rooms instead for "transaction types", "repricing", etc. and have them discussed that way? Now we have discussed transaction types in 3 places (allcoredevs, eips, breakout-room).

**axic3354** 14:43
Otherwise I'm not sure what this room serves beyond what can be accomplished with <#745077610685661265>.

**axic3354** 14:49
Just a question, not sure what is the best solution ^^

**timbeiko** 16:55
I personally don't mind just using <#745077610685661265>: if people don't care it's pretty easy to skim past a large conversation on a specific topic. Just slightly annoying that there is no threading, but it's not like we often have multiple simultaneous in-depth conversations on the channel

**holiman** 17:52
For me, there are already a bit too many channels to even try to keep up. Maybe we can let the "breakout-room" become the "acd nitty gritty", so that ACD is kept fairly low-volume, and deeper discussions and long technical discussions on "stuff related to ACD" go into "the channel currently known as breakout-room"

**Deleted User** 19:26
I started mute channels quite aggressively from the beginning, and now I even had to temporarily mute <#745077610685661265> and <#688075293562503241> for few hours, and I don't feel bad 🙂

**lightclient** 22:13
were we wanting EIP-2718 to introduce a replacement for the legacy tx format? e.g. the exact same except its tx type is prepended to RLP encoded tx before hashing

**lightclient** 22:19
i believe this would allow future wallets to disregard the legacy hashing format completely

**pipermerriam** 22:29
If possible I believe we should aim for eventually depreciation of the current/legacy format. Likely on a longish timeline after eip-2718 is live to give time for the many many many things that will need to be updated. I've been considering something like a time bomb that slowly ratchets up the intrinsic transaction cost over the course of 18 months to ensure nobody is still using it at the point of full  depreciation

**lightclient** 22:41
maybe it makes sense then for this new "standard" tx type to be the 1559 type? that way, the legacy tx will fall off whenever 1559 txs take over

**axic3354** 22:42
i think you can never fully deprecate it, given hardware wallets

**axic3354** 22:43
or perhaps there could be some sort of system contract which could receive and process old style transactions, while keeping the protocol clean

**lightclient** 22:43
i was just thinking the same (regarding hardware wallets), but then how does 1559 deal with this fact?

**axic3354** 22:43
i'm not sure how 1559 deals with it to be honest

**axic3354** 22:44
i assumed it would mostly a parallel system and at some point the old-style-pool would be extremely limited in capacity

**lightclient** 22:45
my understanding was that the % of the block gas limit for 1559 transactions increases over a fixed period of time until only 1559 txs are valid (looks like the eip currently says this migration period is 800k blocks)

**axic3354** 22:47
i think you definitely could wrap the old-style-tx into a 1559-tx where the gas payer account is the one specified in 1559-tx, and you may or may not adhere the gas limit from old-style-tx

**axic3354** 22:48
i know there was a lot of discussion around sender-vs-gas-payer transactions and the different combinations of limit+price (of the sender vs. gas payer)

**lightclient** 22:51
> i think you definitely could wrap the old-style-tx into a 1559-tx where the gas payer account is the one specified in 1559-tx, and you may or may not adhere the gas limit from old-style-tx
This seems like a great idea, would make the change less draconian

**axic3354** 22:54
so I actually enabled that possiblity in the hackmd I shared, only because the document doesn't state restrictions yet 🙂


### 2020-09-09

**sky.cactus** 01:22
<@543900561460822016> <@425279588009246720> 1559 doesn't preclude legacy transactions from being included, they just don't get the UX benefit of gas estimations or payingmindmum required gas price.

**sky.cactus** 01:22
I have a PR out against 1559 that makes this change to the spec, so legacy transactions never go away.

**lightclient** 01:32
In that case, what do you think about having a third tx type in 2718 with the same functionality as the legacy tx that follows the new hashing / signing rules?

**sky.cactus** 02:58
<@!543900561460822016> The tentative plan is to remove all of the new transaction types from 2718 and create a *separate* EIP that defines two new transaction types that are just thin wrappers around legacy transactions.

**sky.cactus** 02:58
Since we aren't immediately deprecating legacy transactions with 2718, we no longer need the new transaction types to be paired with the new wrapper type.

**sky.cactus** 02:59
Most likely the two would go out in a hard fork together, but it isn't a hard requirement.

**lightclient** 03:13
So, over the wire are legacy txs still allowed (with legacy encoding)?

**sky.cactus** 03:14
Yes.

**lightclient** 03:14
Will the new ones follow the new “standard” hashing and signing schemes?

**sky.cactus** 03:14
The two new ones that I will be proposing will be signature compatible with legacy transactions, but otherwise will follow all of the new rules.

**lightclient** 03:15
What is the advantage of having them signature compatible of legacy txs will continue to be valid?

**sky.cactus** 03:19
<@!543900561460822016> so someone with a signature from a long time ago can still do a transfer.

**sky.cactus** 03:19
Or someone with a hardware wallet that cannot be upgraded can still execute transactions.

**sky.cactus** 03:20
We don't want people to end up in a situation where their funds are inaccessible because they are only able to sign legacy transactions.

**lightclient** 03:25
But I thought you said above that legacy txs will continue to be valid?

**lightclient** 03:34
In that case, why can’t hardware wallets continue signing and propagating legacy transactions?

**sky.cactus** 03:45
We would like to eventually like to get rid of legacy transaction wire/block format, but we'll probably *always* retain the legacy transaction signature validity.

**sky.cactus** 03:46
The two new transaction types I'll propose in a separate EIP will maintain signature compatibility with legacy transactions, but have the new format on the wire and in blocks.

**sky.cactus** 03:49
<@!543900561460822016>

**lightclient** 03:53
In that case, why continue allowing legacy txs over the wire in the first place?

**sky.cactus** 04:21
1. If we *can* split up the EIP we *should* split up the EIP.
2. Transaction propagation is a separate problem from block generation/validation and we cannot change both at once.
3. Transaction hashes will change with the new transaction type, and creates some complexity around the transition.
4. Receipts change, and while we can downgrade the receipt it would be cleaner to introduce new JSON-RPC endpoints for new transaction receipts, and if we do that it takes time for applications to migrate to the new endpoint.

**sky.cactus** 04:23
Summary: There is a lot of complexity around deprecation, it is easier to handle it separate from the new type EIPs.

**madeof_tin7509** 09:42
<@!211091239112671234> turbogeth isn't planning on syncing with yolov2 at this time.

**holiman** 09:52
Ok. I don't have a strong opinion on whether to include the previous eips or not, but I'd lean slightly towards including them, so we can continue fuzzing it

**Deleted User** 09:57
The reason we are not planning YoloV2 at the moment because I would like to avoid over-committing (trying to do more work that we can realistically accomplish), which I encouraged other people to avoid, but it is obviously up to them to decide what to do


### 2020-09-12

**alita85** 05:05
<@!642887713246150666> <@!191378736254287874> I think the recurring and structured meetings are a good idea, but I also want to maintain a less structured option

**alita85** 05:07
Micah mentioned that focused calls might be better (EIPIP call), and I agree with that. I think a focused call would better facilitate the free and long-form discourse needed to fully discuss contentious topics in ACD.

**alita85** 05:11
If you're okay with exploring that, I'd like to offer a breakout room to the core devs immediately following next ACD

**lightclient** 12:45
<@104006934562107392> I would prefer to have a break a between ACD and a breakout session. 3 straight hours of technical discussions is a lot at one sitting, so if we could split it up into different days, that would be ideal.

**alita85** 21:58
that makes sense, if others feel the same then I concede my points 🙂


### 2020-09-13

**poojaranjan** 10:54
> <@!104006934562107392> I would prefer to have a break a between ACD and a breakout session. 3 straight hours of technical discussions is a lot at one sitting, so if we could split it up into different days, that would be ideal.
<@!543900561460822016>  can be on Monday at 1400?

**poojaranjan** 10:55
> Breakout-room discussion meeting#2
<@!642887713246150666> Meeting in 27 hrs 🙂

**poojaranjan** 10:57
Agenda:  https://github.com/ethereum/pm/issues/207

**poojaranjan** 11:02
Tagging <@456226577798135808> <@!364458974906548225> <@&652918665943056397> <@!273808422753796097> (as per previous meeting summary)

**poojaranjan** 11:03
https://github.com/ethereum/pm/issues/204


### 2020-09-14

**poojaranjan** 12:56
Meeting in 1 hour

**poojaranjan** 12:56
Join Zoom Meeting
https://us02web.zoom.us/j/82841413734?pwd=enJQUlJSeUZpalR5blJHT09oSVh4QT09

Meeting ID: 828 4141 3734
Passcode: 931721

**timbeiko** 14:05
<@!489256758989029405> is anyone from Nethermind joining the call? We're trying to discuss EIP-2935 and it seemed like you were most interested in it as per last ACD.

**tkstanczak** 14:50
Hi Tim, sorry I missed it (was not really aware there was a special call for the EIP)

**tkstanczak** 14:52
let me join, I see it is still running

**tkstanczak** 14:53
nobody there?

**poojaranjan** 14:54
Hi <@489256758989029405>

**poojaranjan** 14:54
The meeting just concluded

**poojaranjan** 14:54
I will add the summary and share  here

**tkstanczak** 14:54
I thought that we agreed for a separate breakout room per each discussion?

**tkstanczak** 14:55
otherwise there will be difficulty to chase the different channels

**poojaranjan** 14:55
Generally the announcement is done on this channel but happy to add you to the calendar invite

**tkstanczak** 14:55
it is a lot of discussion here...

**tkstanczak** 14:55
now we have channels called: eips, breakout-room, eth1-x research

**tkstanczak** 14:55
is there a clear separation of their roles?

**poojaranjan** 14:56
Yes, past two meetings only included YOLO v2 discussion

**timbeiko** 14:56
Yeah I was in favor of deleting this one and just using AllCoreDevs but people said it'd make ACD too chatty

**timbeiko** 14:56
So this one is now "technical discussing AllCoreDevs", as I understand it

**tkstanczak** 14:56
technical discussing AllCoreDevs is called breakout room? 🙂

**tkstanczak** 14:56
so what is eips for?

**timbeiko** 14:57
> so what is eips for?
I assume the eips "processs", but not 100% sure. <@!187490121698770945>, is that right?

**tkstanczak** 14:58
there is also an allcoredevs channel

**tkstanczak** 14:58
and eth1x

**tkstanczak** 14:58
mess

**tkstanczak** 14:58
it is a mess

**tkstanczak** 14:58
I am sure we can fix it 🙂

**timbeiko** 14:58
TL;DR re: EIP-2935 is that on last week's call, <@!425279588009246720> mentioned there had been several similar proposals in the past and that there were more details to flesh out on it. There is no major opposition to it, but <@!211091239112671234> and others would like to see someone try and move the conversations forward before we begin implementation. On the last ACD call, it seemed like Nethermind was interested in having this EIP, so we were wondering if you had researched it more or started an implementation?

**tkstanczak** 14:58
how about merging allcoredevs with this one and then just create a separate channel for particular eips

**tkstanczak** 14:59
so people can quickly filter the more detailed discussion?

**timbeiko** 14:59
Yeah, and just have an EIPs top-level category 👍

**tkstanczak** 14:59
eips top level is allcoredevs 🙂

**tkstanczak** 14:59
or potentially eth1x if eth1 specific

**timbeiko** 14:59
So we can have:
- EIPs
 - EIP-2718
 - EIP-2935
 - ...
 - Process

**tkstanczak** 15:00
I think the top level one is not needed

**timbeiko** 15:00
> eips top level is allcoredevs 🙂
<@!489256758989029405> Yes, I just meant in the Discord UI, i.e. this thing
[attachment: Screen_Shot_2020-09-14_at_8.00.13_AM.png]

**tkstanczak** 15:00
merging information from various channels is something that already complained about in th epast

**tkstanczak** 15:00
we had discord, gitter, ethresear.ch and EthMagicians

**tkstanczak** 15:00
now we will need to collect also various channels from Discord

**tkstanczak** 15:01
as for eip-2935 - yes, we think it is important but we haven't implemented it yet

**tkstanczak** 15:02
we will push for it earliest possible if nobody else does

**tkstanczak** 15:02
and then we can present the solution and others can pick it up

**timbeiko** 15:02
Yeah I think it'd be good if Nethermind took the lead on it

**tkstanczak** 15:02
not much to discuss here on zoom calls I guess unless there are specific questions - but I think there are not that many and can be answered on the chat?

**timbeiko** 15:02
Given it's written by Vitalik, it may need someone else to help move it forward 😅

**timbeiko** 15:03
Re: questions, I think Axic and Martin had the bulk of them on last week's call. I don't recall much more details than "this is a bit more complicated than it seems" and "there have been similar proposals in the past, so why this one?". I'll let them chime in 🙂

**s1na** 15:04
i'm weighing eip-2935 against the approach that flyclient proposes, and if i could convince myself that the flyclient approach has enough benefits for it to be worth the additional complexity, I'd be interested in championing it

**poojaranjan** 15:33
Summary from today's meeting - https://github.com/ethereum/pm/issues/207#issuecomment-692136980

**poojaranjan** 15:51
Updated YOLOv2 list with client status here for quick reference - https://docs.google.com/spreadsheets/d/1BomvS0hjc88eTfx1b8Ufa6KYS3vMEb2c8TQ5HJWx2lc/edit#gid=408811124

**Deleted User** 16:06
As I suggested before, the deep-dive technical break-out discussions need to be as asynchronous as possible. Because otherwise, instead of attending 1 call every 2 weeks, everyone has to attend 5 calls, things will get more frustrating. Leading asynchronous discussion requires different kind of facilitation skills from what most people are used to. To be effective facilitator, one needs to understand the discussion and summarise it regularly to present "the current state of things"

**Deleted User** 16:07
Another thing I see on Discord is an "instinct" to "fork" the communication whenever there are more than 1 topic is getting discussed. This is not sustainable and leads to too many channels to monitor

**timbeiko** 16:19
> To be effective facilitator, one needs to understand the discussion and summarise it regularly to present "the current state of things"
I think this would be a very valuable thing for champions of EIPs to do. Kind of a weekly (or more frequently if many updates) summary and set of open questions.

**sky.cactus** 16:28
Bleh, sorry I messed the meeting.  I should have been to that one since I am the champion of 2718.  Feel free to @mention me in the future if you think I should be present!

**poojaranjan** 16:29
> Bleh, sorry I messed the meeting.  I should have been to that one since I am the champion of 2718.  Feel free to @mention me in the future if you think I should be present!
<@!301186049323958275> Sure! Going forward, I'll "@" all the author/champion listed in the agenda.


### 2020-09-15

**hudsonjameson** 05:19
<@456226577798135808> I agree with you and we should be cognizant to not let these breakout sessions turn into tons of calls. What is your ideal formats or mediums for async comms? If it isn't multiple sub-rooms per topic what is it?

**sky.cactus** 05:27
I would love to see **more people discussing things in public chat rooms**.  I'm a *huge* fan of the Turbo Geth discord server because it appears *all* of their dev communication is done via their channel so I can listen in casually.  Also, because of this it is really easy to get an answer/feedback from their team because they are very active in Discord.

**sky.cactus** 05:28
For the broader core dev community, I have often struggled to get feedback from them on changes (e.g., 1559, 2718, etc.) outside of a call.  It ***feels* like the ACD calls are the only time that some of the core devs will look** at anything outside whatever it is they are working on for the rest of the week.

**sky.cactus** 05:30
Often times right before (when people are prepping) or right after a call where I bring up something that has been open for discussion on Magicians forum/Discord for weeks or months there will be a sudden flurry of questions and answers that all could have been answered at any time in the weeks leading up to the call, which ***implies*** that many people are seeing the issue for the first time at/around the ACD call.

**sky.cactus** 05:30
Unfortunately, this results in **a lot of conversations that could happen outside of the call being forced into the call because it seems to be the only way to get core dev attention** sometimes.

**sky.cactus** 05:31
(note: I have seen this pattern not just for stuff I'm championing, but also stuff others are championing)

**sky.cactus** 05:31
I don't have a great solution to this as I definitely don't think us champions have any place telling core devs how to manage their time.  However, I *do* think it would be valuable to get more eyes/feedback on things outside of the calls so the calls can focus on specific issues that need a call for resolution.

**Deleted User** 06:13
<@!191378736254287874> There is no ideal medium that fits everybody. It is a balancing act, of course. And it is dynamic - we often move from one place to another. Also depends on what priorities of the groups are. For example, we used to do a lot of calls in turbo-geth team to discuss Pull requests before they are merged. It was great for education and I got a lot of positive feedback about that. But it was hard for me, because things moved too slowly. So I had to drop most of them and force communication mostly on Discord. There are things we've gained and thing we've lost. We've gained some development cadence. But people in the team started to be less aware of other people's context. I had to compensate for that by having to be on top of everything, but I prefer this to having calls, because it is asynchronous and fitted better my lifestyle (especially when schools were closed and I could not plan my days in advance)

**Deleted User** 06:13
For larger dev community like this one, the trade-offs are even harsher

**Deleted User** 06:13
You can do lots of calls, but things will get annoyingly slow

**Deleted User** 06:14
You can do a lot of async communication, but it does not mean you can just leave it to its own devices - it requires very active facilitation

**Deleted User** 06:15
What I have been saying for a long time - core developers as a group are OVERWHELMED with amount of things being proposed and needed to be processed. I have been calling for pauses and moratoriums for ages, but noone seems to be taking me seriously on that, even core developers themselves

**Deleted User** 06:15
😥

**Deleted User** 06:17
We've been through this on calls in July, many perhaps think it was useless, but I got tons of valuable information from these

**Deleted User** 06:17
and it informs my strategies and actions now

**Deleted User** 06:28
Most of things that are being proposed and discussed are not very important in my opinion. And ACD is being "too soft" and "crowd pleasing" not to prioritise harder. I would take a more active role in this, but at this moment, it is counterproductive for me to try to do it. Not only I am very busy building turbo-geth and researching eth1 scalability, but also historically I had almost no influence on any decision, so often I feel like Cassandra 🙂 But when I feel that this is changing, I may take a more active role

**sky.cactus** 06:29
I suspect everyone feels like Cassandra.  😄

**sky.cactus** 06:30
"If we don't address the usability issues Ethereum will fail!"
"If we don't address scaling issues Ethereum will fail!"
"If we don't address task prioritization Ethereum will fail!"
"If we don't address attack vectors Ethereum will fail!"

**sky.cactus** 06:31
If Ethereum fails, we'll all claim to be right.  😉

**Deleted User** 07:34
Yes, and each of us has to prioritise our own health and sanity (IMO), so we've got to "pick our fights" carefully. That is why I just let most of the things I disagree pass by me, hoping that they will be delayed (or never happen), or hoping that we can reverse them later 🙂

**holiman** 09:02
>  I have been calling for pauses and moratoriums for ages, but noone seems to be taking me seriously on that, even core developers themselves [...] And ACD is being "too soft" and "crowd pleasing" not to prioritise harde

I totally agree with this, but we have different priorities. I personally prioritize 2929 very highly, which I think you don't (?). I don't really care about subroutines, and I'm scared of bls-precompiles (and would personally rather reject them). I see the yolov1 / yolov2 definitions as the best way to drive them forward. I talked to <@!329594653097721856> yesterday; at OE, they don't want to implement anything that isn't already "definite" for Berlin. But IMO nothing is definite for Berlin, it's what we make of it. I see the decision process as a spiral between spec<->test, eventually leading up to well-tested implementations that are ready for mainnet. And the decision to include something becomes "definite" when it's eventually slated for a particular blocknumber.

**holiman** 09:04
Maybe we (personally) should be clearer about what we _really_ think about EIPs. Basically rate them on a scale: " Very much dislike ... Meh ... Very much approve"

**holiman** 09:06
I think it's problematic that it's so easy to use the  "disagreement through silence, and hope for it to pass by"  approach... that's what makes things get accepted as in "well, nobody seems to object here..."

**sky.cactus** 09:06
As both an EIP editor and an EIP champion, it would be great to get more clear feedback from core devs on their current sentiment, along with *why* they hold that sentiment.

**holiman** 09:07
And I guess a problem for you as EIP author is that the only ones who will give you feedback on a moderately complicated proposal are the ones who are already in favour of it, those who don't agree with it are less likely to spend X hours diving into it

**sky.cactus** 09:09
I *try* to address that by splitting EIPs up as much as possible into byte sized chunks, but sometimes that isn't possible, and sometimes I fail at it, and sometimes monolithic is necessary for some reason.

**holiman** 09:10
As for "2718", I personally just want to have access lists in, and if 2718 is the way to do that, well.... However, it seems like a very large proposal for something which, ostensibly, shouldn't need such large changes

**sky.cactus** 09:11
2718 is because it sure would be nice to not introduce technical debt every time we want to add something like 155 (chain ID) or 2930 (access lists).

**sky.cactus** 09:12
It isn't strictly necessary, but it makes it so we *can* do stuff like 2930 without introducing technical debt that we'll be stuck paying for years.

**Deleted User** 09:19
<@!211091239112671234> I agree with what you said. I am happy to be clear about my opinions, if that makes a difference. My current take, for example, that we can solve DOS problem without EIP-2929, but I can accept it as a temporary solution, I am afraid though that having this solution will discourage people from solving the problem properly, and insted kick the proverbial can. Everything else which is currently proposed and discussed for Berlin, can wait for indeterminate period of time, because the highest priority was and still is scaling

**Deleted User** 09:20
I also think that if EIP-2929 is so urgently needed, it needs to be carried on without exemptions

**Deleted User** 09:20
because then it becomes dead simple

**Deleted User** 09:21
and can go out in few weeks

**Deleted User** 09:23
If it is not so urgently needed that we care so much about exemptions, then it does not have to be rushed through, and proper time allocated for its implementation and testing

**Deleted User** 09:25
priorities are a bit too fluid there at the moment


### 2020-09-16

**holiman** 13:10
> we can solve DOS problem without EIP-2929, but I can accept it as a temporary solution

I started on `penalties`, pivoted to `karma/oil`, and pivoted again to accesslists. I think 2929 ended up being a very nice solution, with all the properties I desired: 

- Solves immediate problem, 
- Doesn't bork contract flows, 
- Can be scaled up in the future, if needed, 
- Provides a good base for charging for witness data, as in, pay for what you declare, but pay a LOT for what you haven't declared. Plus solves the problem of canonicalizing a witness (de-bloat a malicious witness)

**Deleted User** 13:18
what EIPs like 2929 and 2200 continue to do is to widen the semantic gap between the EVM instruction set and the gas calculation rules. Ideally, each instruction would have a constant cost. With occasional exceptions. When more and more exceptions and rules are introduced for the gas calculation cost, it makes me think that we almost need some kind of "micro-code" for EVM, something a bit lower-level so that in the micro-code you would have no or minimal semantic gap

**Deleted User** 13:19
because what these EIPs are effectively doing is the enshrining a specific approach of implementing the affected opcodes

**Deleted User** 13:22
and introducing something like transient storage is kind of micro-code approach. You then split the operations like SLOAD and SSTORE into bunch of micro code that has branching in it, and it uses transient storage or memory

**holiman** 13:22
If execution and state is totally split, then yes, ops can have constant cost, and you'd pay for witness separately. So the total cost for accessing an item twice is lower than accessing two separate items, because the witness is smaller. 

This proposal does not have such separation. Which leads to certain upsides, such as it can make these payments "optional", which is IMO very nice. 

I don't see how it enshrines any specific approaches though..?

**Deleted User** 13:24
> I don't see how it enshrines any specific approaches though..?
<@!211091239112671234> Well, it does introduce the structures like "accessed_addresses" and so on that are implied during the execution, but not formally part of EVM semantics

**holiman** 13:25
Ah, ok


### 2020-09-17

**0xraino** 21:59
what is the purpose of this channel? The first message states that it's about 2718 but it's kinda gotten off track. This is an important conversation that I want to pay attention to but with all the different comms we need to be clear on what goes where so we can confidently ignore channels. Even a bit of doubt goes a long way in making you feel like you have to check everything.


### 2020-09-18

**gcolvin** 12:28
I just counted 52 Ethereum channels.  I don't know what most any of them are for.  Discord beeps constantly - I generally have no idea which conversation it is beeping about.  So I mostly ignore them.

**mariusvanderwijden** 12:29
<@!683653554631868440> you can mute channels your not interested in by right-clicking on them (or even on categories to mute a whole category)

**0xraino** 12:31
<@683653554631868440> In a similar vein to <@360491619402776577> 's suggestion, you can set the channel default to notify only if mentioned so it applies to new channels. Then you can turn new channels up to full notifications at your discretion.

**Deleted User** 12:33
I have most channels muted as soon as they appear

**Deleted User** 12:33
there are just too many of them

**gcolvin** 12:45
Right.  But then I find out I've missed two months of important discussions on 7 channels.  Oh well,

**sky.cactus** 12:45
I recommend muting whole categories.  Like Bots for example.

**gcolvin** 12:46
This place is a low-rent Slack.

**sky.cactus** 12:46
Low rent, higher quality.  🙂

**gcolvin** 12:47
Maybe...  Is there a place where the beeps form a chronological queue?  The worst thing is the constant polling of channels to see what is happening.  Or hearing a bunch of beeps and having no idea where they came from.

**Deleted User** 13:00
Don't worry <@!683653554631868440> We can talk once in a while, I will update you on things that are happening from my point of view. No need to read the whole deluge

**gcolvin** 13:01
I just let wash over me like a warm rain.

**sky.cactus** 15:36
So, what was the result of the breakouts in the end?  I know we are doing Monday still, but is that the last one or will they continue?

**poojaranjan** 15:46
I think that should be one of the agenda items for meeting on Monday 😄

**poojaranjan** 15:47
Breakout-room meeting #3

**poojaranjan** 15:47
Meeting Date/Time: Monday 21 September 2020, at 14:00 UTC

**poojaranjan** 15:47
Agenda: https://github.com/ethereum/pm/issues/208

**poojaranjan** 15:50
<@!259648573401071617> 
> i'm weighing eip-2935 against the approach that flyclient proposes, and if i could convince myself that the flyclient approach has enough benefits for it to be worth the additional complexity, I'd be interested in championing it
inviting <@!259648573401071617>  for EIP-2935, <@!301186049323958275> for EIP-2718 and EIP-2972

**sky.cactus** 15:51
If you send out more reminders here in Discord, would be awesome if you could keep tagging me (e.g., day before meeting, hour before meeting).  Don't go out of your way for it though.

**sky.cactus** 15:52
(I will also set an alarm, but the more sources of reminder the better)

**poojaranjan** 15:52
I am okay adding "@" as long as people are fine with that 😅

**poojaranjan** 15:53
The calendar invite has been sent out too, if someone wants to be added/removed, feel free to DM me.

**_shemnon** 21:48
EIP-2929 clarification:  The changes to the non storage operators is a surcharge on top of the existing costs or does it replace the entire cost?  (EXTCODESIZE, EXTCODECOPY, EXTCODEHASH, BALANCE (0x31), CALL, CALLCODE, DELEGATECALL , STATICCALL) . EXTCODECOPY is a variable formula so a straight replacement seems unlikely.

**_shemnon** 21:52
Also, how does the WARM_STOAGE_READ_COST interact with the STATICCALL cost reductions for precompiles?  Not in YOLOv2 but this seems to undo that change pre-emptively.


### 2020-09-19

**_shemnon** 00:29
same for SLOAD, those are in addition to the old costs?  only SSTORE has replacement values not surcharges?

**holiman** 06:29
<@403707149043105803> they replace the costs. So 700 becomes either 2600 (?) Or 100. However, they don't replace the extra costs, e.g. mem expansion or value-transfer-cost or create-new-account-cost, or, as you pointed out, the per-byte-cost of extcodecopy. Just the base-cost of 700 is modified.

And yes, staticcall to precompiles eip becomes moot, since 2929 already makes it 100. 

Same w sload, it becomes either cheaper or more expensive. Check out the eip examples/testcases for more detailed info

**_shemnon** 16:37
A full table in the EIP would be helpful, like sstore got.  Once I get my first pass done I'll draft one up.


### 2020-09-20

**poojaranjan** 14:03
> Agenda: https://github.com/ethereum/pm/issues/208
Reminder: meeting in 24 hrs.

**timbeiko** 23:04
Is there a bit more specific of an agenda for tomorrow's call? Has anyone stepped up to lead the discussion on 2935? Are there specific things about the txn envelope we want to figure out on the call?

**poojaranjan** 23:27
About 2935, I checked with <@259648573401071617> and he mentioned that he isn’t championing the proposal but has some alternative approach and will be joining the call tomorrow to discuss.

**poojaranjan** 23:31
About transaction envelope, I think there was some open questions from the last meeting that people couldn’t discuss in absence of <@301186049323958275> to include it in the yolo v2 and it was moved to the next meeting. Hopefully, it can be discussed further to be included in v2.


### 2020-09-21

**sky.cactus** 01:32
Hmm, wasn't I at the last one?

**sky.cactus** 01:32
Maybe not, hard to keep track of everything.

**poojaranjan** 12:59
Breakout-room meeting #3 in 1 hr.

Join Zoom Meeting
https://us02web.zoom.us/j/84837730068?pwd=b3RWS012NWtTYStJM0JuWUovQS8zQT09

Meeting ID: 848 3773 0068
Passcode: 756469

**poojaranjan** 13:06
Inviting author/champion/proponent/alternate proposal for EIP-2935 <@!489256758989029405><@!273808422753796097> <@!259648573401071617> , for EIP-2718 and EIP-2972 <@!301186049323958275>

**poojaranjan** 14:04
Anyone available from <@&688090867927482525> <@&652918665943056397> ?

**holiman** 14:12
Hi, sorry, just joined

**axic3354** 14:21
Regarding transaction types there was this collection of proposals (and an attempt to merge them into a simple system): https://notes.ethereum.org/@axic/Hyrc1i7ED

I did not take it further (yet) to make an EIP, because focusing on rich transactions seemed like an intriguing idea.

**sky.cactus** 14:54
I'm still mildly in favor of Rich Transactions over AA.  While I get that AA is the more complete solution, it comes with *soooo* much more complexity and risks (DoS).

**sky.cactus** 14:55
By having gas payment and signing outside, but otherwise allowing addresses to execute code directly (e.g., delegate call) we get rid of almost all of the complexity of AA while retaining *most* of the benefits.

**lightclient** 14:58
although I agree that there is more risk to AA there is much more reward, and i think the latest iteration (EIP-2938) is actually rather elegant

**lightclient** 15:00
my personal preference is to start with sponsored tx + wallet contracts + relayers as it is the most minimal change to achieve "rich txs"

**sky.cactus** 15:10
The latest iteration does mitigate the risks to some extent, I believe the complexity is still pretty high compared to rich transactions.

**sky.cactus** 15:11
I think the biggest win of AA is "contract pays fees", and as someone who uses a contract wallet I can say that such a feature would be nice.

**sky.cactus** 15:11
However, needing to have some gas money on my signer is not particularly onerous either, and certainly far from the biggest pain point I run into.

**lightclient** 15:12
what are your thoughts on sponsored tx + wallet contract + relayers vs. rich txs?

**sky.cactus** 15:18
What is "wallet contract"?

**sky.cactus** 15:19
My current favorite is Rich + flags + sponsorship I think.

**lightclient** 15:19
gnosis safe, argent, etc

**sky.cactus** 15:19
Where "flags" means accesslist/expiry at the moment.

**sky.cactus** 15:20
I very much dislike like the *current* "meta-transaction" thing people are doing.

**sky.cactus** 15:21
In my experience, needing ETH for gas is not the giant UX hurdle that everyone seems to think it is.

**sky.cactus** 15:21
That is, there are *many* other problems that users run into at a higher frequency.

**sky.cactus** 15:21
I believe the counter-argument to that is that we just aren't seeing the users who would have this problem because they never use Ethereum in the first place.

**sky.cactus** 15:22
Also, sponsored transactions solves that problem *better* IMO.

**_shemnon** 15:46
<@!211091239112671234> I think EIP-2929 should have test cases for CREATE and CREATE2 since their address warming is called out in the spec.

**poojaranjan** 16:11
Breakout-room Meeting 3 (summary) - https://github.com/ethereum/pm/issues/208#issuecomment-696215635

**holiman** 16:50
Yes, there are a lot of cases that should be made into tests -- I picked the low hanging ones first off - those that didn't require any calls or prestate

**_shemnon** 18:30
Yea, getting a cold read for another account really requires prestate.

**_shemnon** 20:39
Re EIP-2929, does the list of state results https://gist.github.com/holiman/8f54f24008b57d303c92f24732a14943 include the most recent Geth?  Unless I turn off the pre-warmup (comment out https://github.com/hyperledger/besu/pull/1387/files#diff-79e6df6e2f3ed1c5f93b381229062582R324-R325) I don't get the match.  but when the access-list start empty I get matching hashes.  Here's a trace of stArgsZeroOneBalance/addNonConst.json https://gist.github.com/shemnon/b65ff4bd1898c8cd842ce23111ab7125


### 2020-09-22

**holiman** 14:15
Good question! I would suspect that it's as you guess, no or incorrect pre-warmup when executing statetests. Will look into it

**holiman** 18:04
<@!403707149043105803> yup, you were correct. I get the same root as you when I add the warm-up (there was an error in the statetest-runner)

**holiman** 18:05
Gist updated

**_shemnon** 18:05
I'll try and get a set of state tests from the existing state tests so we can start plugging these through our fuzzing tools and get traces.

**_shemnon** 18:07
That seems easier than eyeballing 3000+ log lines.

**holiman** 19:02
Dmitry has started something: https://github.com/ethereum/tests/pull/723

**_shemnon** 19:31
Yea, those address many of the issues I'm seeing in the fillers.


### 2020-09-23

**_shemnon** 06:11
I think I found another EIP-2929 difference... GeneralStateTests/stSStoreTest/sstore_0to0.json - EIP-2929 says for it's interactions with EIP-2200 to redefine SLOAD_GAS from 800 -> 100 (warm read).  EIP-2200 defines some outcomes as SSTORE_RESET_GAS (20k) - SLOAD_GAS.  Does the 2929 spec extend the redefinition to the composite value, so it is now 19900, or do we only look to EIP-2200 without regard to 2929?  So 19200?  Geth and Besu differ in this opinion currently - https://gist.github.com/shemnon/561498b1729ff0229c4563333a6b34a0

**holiman** 10:53
<@!273808422753796097> ^ ?

**.vbuterin** 10:53
I'd say should be 19900

**.vbuterin** 10:54
ie. post-2929 the number 800 should not be part of the spec anymore

**holiman** 11:02
This only concerns the second-to-last bullet, right: `If original value is 0, add SSTORE_SET_GAS - SLOAD_GAS to refund counter.`?

**holiman** 11:07
Pushed a fix for geth


### 2020-09-24

**holiman** 07:02
Another question that we should specify in the EIP, <@!273808422753796097> is when/how the `2600`/`100` cost should be applied, in terms of the `63/64ths` rule. I assume that the `2600`/`100` should be deducted _before_ calculating the `63/64ths` rule. And I think geth is erroneous as of right now cc <@!403707149043105803>

**holiman** 07:25
I've now pushed a fix to geth, so that the base is immediately deducted, before the rest of the 'dynamic' gas-calculation is applied

**holiman** 07:26
cc <@!393119312350543872> (pushed a fix to geth)

**holiman** 07:46
Oh, I think geth has another error, using a composite of `4200` instead of `5000-SLOAD_COST` for one of the refunds

**_shemnon** 15:49
That fixed almost all the issues, Just one straggler at stSubroutine/shouldSucceedWhenReturnStackGrowsUntil1023.  I haven't looked at it yet but I think we are almost there.  I'll let you know what i find (hopefully a besu bug so we can commit these for yolo launch)

**_shemnon** 16:21
nevermind on that subroutine test.  Besu's and Geths 2929 impls fail with the same roothash.  For some reason it didn't re-fill with my setup.  Obviously gas used changed.

**_shemnon** 19:24
One last bug in besu, we were not propagating the access list across create calls.  `stSolidityTest/RecursiveCreateContractsCreate4Contracts.json` caught that error.


### 2020-09-25

**.vbuterin** 02:53
>  assume that the 2600/100 should be deducted before calculating the 63/64ths rule.

**.vbuterin** 02:53
yep, it should

**.vbuterin** 02:53
the idea is that nothing changes from status quo

**.vbuterin** 02:53
so you charge 2600/100 in the same "place" that you would be charging 700 today

**holiman** 07:36
<@!273808422753796097> btw, ptal: https://github.com/ethereum/EIPs/pull/2998

**holiman** 07:36
I pushed another fix to the geth implementation now

**_shemnon** 14:06
Besu and Geth agree on all the tests that can be run from the reference tests.  There are still some tests that cannot be filled by retesteth because they run out of gas and fail postcondition checks written into the tests.


### 2020-10-02

**poojaranjan** 17:57
As per the request in the allcoredev channel, the suggested dates for a breakout session to discuss the different approaches to new 2711-like tx functionality are -

**poojaranjan** 17:57
Oct 05, 2020, at 1400 UTC

**poojaranjan** 17:58
Oct 12, 2020, at 1400 UTC

**poojaranjan** 17:59
👍  up will help closing on the selection of date

**lightclient** 18:05
pinging <@!425279588009246720> <@!301186049323958275> <@!415548822983278593> as they have showed interest

**ansgar.eth** 18:07
Would be interested in joining!

**poojaranjan** 18:10
Cool! I will wait till tomorrow to see if there is any different opinion on date, if not then will schedule the meeting on Oct 12th.

**poojaranjan** 18:20
Breakout-room discussion #4 agenda: https://github.com/ethereum/pm/issues/213


### 2020-10-03

**sky.cactus** 00:29
5 I can probably make, 12 maybe not (don't know yet).

**lightclient** 17:19
would another day later next week work?

**lightclient** 17:19
obviously, doesn't make sense to get on a call if we all can't make it 😆

**poojaranjan** 17:36
How about Oct 9 at 1400?

**poojaranjan** 17:37
There is no ACD meeting in the week so if Friday work for everyone, it can be scheduled.

**lightclient** 18:10
works for me if it works for <@!425279588009246720> <@!301186049323958275> <@!415548822983278593> (sorry for all the pings 🤦 )


### 2020-10-04

**sky.cactus** 02:47
I can probably do `2020-10-09T14:00:00Z`


### 2020-10-05

**axic3354** 13:56
Missed the ping here, are we having it today (5th), the 9th, or the 12th? Any of them are fine for me.

**poojaranjan** 13:56
Not today. But considering 9th if that works with everyone.

**axic3354** 13:57
Works for me too.

**poojaranjan** 13:57
Great!

**poojaranjan** 13:58
I will send out the invite as we get confirmation from <@415548822983278593>

**ansgar.eth** 15:00
Ah, sorry, 9th works for me as well.

**poojaranjan** 16:29
Breakout-room discussion #4 invite is out. Clients team are also added to the invite.

**tkstanczak** 16:30
what is the agenda?

**tkstanczak** 16:30
how does it differ from ACD?

**poojaranjan** 16:30
Agenda: https://github.com/ethereum/pm/issues/213

**tkstanczak** 16:31
ah 2711

**poojaranjan** 16:33
A breakout room sessison is for the discussion on a specific topic/EIP. As a process, to bring it to everyone's attention, clients representative are added to the invite. (Please feel free to ignore/decline if the topic is not of an immediate concern for any client.)

**tkstanczak** 17:05
cool, cool, would be gret to have it in the name - Brakout Session EIP2711

**poojaranjan** 17:18
Agreed. For now, I've updated the agenda title with adding EIP-2711 🙂

**sky.cactus** 18:36
I think calling it 2711 isn't quite right.  I think the goal with the discussion is to focus more on Rich Transactions (I forget the current EIP number for that one).

**tkstanczak** 18:45
that is 2711 I think

**axic3354** 18:47
I'd just call it "transaction types discussion".

**sky.cactus** 18:47
2711 is sponsored/rich/expiring.

**poojaranjan** 18:55
> I think calling it 2711 isn't quite right.  I think the goal with the discussion is to focus more on Rich Transactions (I forget the current EIP number for that one).
<@!301186049323958275> If you could add the link in the comment section, would be helpful to refer with additional documents added there.


### 2020-10-06

**kelly06407** 00:12
Hey <@!489256758989029405> - Following up on last weeks ACD call, is it possible for you to run a benchmark of the existing EIP-198 test vectors? I can run the benchmark results through the new pricing formula to ensure that the new pricing formula doesn't present a DoS risk for Nethermind.

**kelly06407** 00:18
Hopefully the performance is sufficient that it doesn't require a change to the pricing formula or libraries used


### 2020-10-08

**tkstanczak** 05:39
do we call it EIP-198 now?

**tkstanczak** 05:39
there are three different numbers then

**tkstanczak** 05:40
since there are multiple possible sources of this - would you advise which benchmark input are you using at the moment?

**tkstanczak** 05:40
with a link to benchmark input I should be able to run the benchmarks by ~3pm UTC today

**poojaranjan** 23:54
Reminder: Breakout-room discussion #4 (EIP-2711) in 14 hrs.

**poojaranjan** 23:54
Agenda: https://github.com/ethereum/pm/issues/213


### 2020-10-09

**poojaranjan** 12:58
Breakout room meeting in 1 hr

**poojaranjan** 12:58
Join Zoom Meeting
https://us02web.zoom.us/j/86761310326?pwd=cGJzYXRTNmdQWERvOG9BaEZvY1hDQT09

Meeting ID: 867 6131 0326
Passcode: 193505

**poojaranjan** 13:00
<@!301186049323958275> <@!425279588009246720> <@!415548822983278593> <@!543900561460822016>

**poojaranjan** 13:01
Addling clients team - <@!211091239112671234> <@!489256758989029405> <@!364458974906548225> <@!414247794375655424> <@456226577798135808>

**axic3354** 14:03
In the "rich tx ftw" section I propose to introduce a data/code field, whereas today there's only data which is used differently based on what the transaction is doing, i.e. if it is a creation transaction it is considered as code, otherwise as calldata.

I think that split seems to be okay and one could map the existing transactions into it the following way:

Regular transaction:
- code: empty
- data: optionally set

Creation transaction:
- code: set
- data: empty

Rich tx:
- code: set
- data: optionally set

**axic3354** 14:04
Also <@!543900561460822016> regarding unobservability of gas there's this interesting idea from https://ethresear.ch/t/counter-proposal-to-oil-karma-per-account-gas-limits/7433: 

> Option 1: Allow a transaction to specify a table T: {account: gaslimit}. A call to an account A in T would only be assigned a maximum of T[A] gas, and otherwise calls would be assigned all the remaining gas.

I think that could work well with this flag based transaction format.

I'd call this the `AccountGasLimits` list, which is mutually exclusive with `GasLimit`. The `GasLimit` sets the limit for the account specified by the signature.

**axic3354** 14:25
I keep some notes here: https://hackmd.io/CccouoTaRUu8gCrFPLB1fg

**lightclient** 15:01
thanks for recording that info <@!425279588009246720>

**axic3354** 15:02
The number of use cases still feel quite slim 🙂

**sky.cactus** 15:02
Personally, I am really hoping to be convinced of the long-term viability of Rich Transactions so I can drop interest/support in all of the alternatives.

**axic3354** 15:02
At least one thing we can agree on is that sponsoring is needed unless AA would be introduced.

**lightclient** 15:02
yes

**poojaranjan** 15:03
> I keep some notes here: https://hackmd.io/CccouoTaRUu8gCrFPLB1fg
Thanks <@!425279588009246720>

**sky.cactus** 15:03
Sponsoring and an account "doing multiple things in a row" are the two features that I think we all agree need to be solved for.

**axic3354** 15:03
<@!543900561460822016> are you adamant on having multi-sender in the batching (outside of richtx) ?

**sky.cactus** 15:04
<@!425279588009246720> Where is that hackmd where you were putting together all of the various options?

**sky.cactus** 15:04
Not the one linked above, the other one.

**lightclient** 15:05
If we can make sponsoring txs and doing multiple things in in a row in berlin, I would be more than happy to champion that effort (w/o multi-sender batching)

**axic3354** 15:05
https://notes.ethereum.org/@axic/Hyrc1i7ED

**lightclient** 15:05
and generally, its not a hill i want to die on, but if we're looking beyond berlin, i'd like to implement both

**axic3354** 15:05
<@!301186049323958275> actually started writing an alternative to 2711, but figured out the notation isn't all that bad, just hard to understand first 🙂

**sky.cactus** 15:05
Oh, the other use case <@!543900561460822016> was create2 from EOA.

**axic3354** 15:06
> Oh, the other use case <@!543900561460822016> was create2 from EOA.

Right, that's a new one.

**lightclient** 15:06
Is create2 from EOA that useful? I would think we'd want to use a deployer contract anyways?

**axic3354** 15:06
There's no need for a deployer if you can do it from an EOA.

**lightclient** 15:06
yes, but what is the use case for doing so from an EOA (besides the small gas savings)

**axic3354** 15:07
The same as doing it through a deployer/proxy: to use create2 functionality.

**sky.cactus** 15:07
It simplifies things a bit, though not much in the common case.  It does give every user their own "namespace", but that is pretty marginal.

**lightclient** 15:08
yeah, agreed that the benefit is very marginal

**sky.cactus** 15:08
~~Conditional executions are another use case.~~

**sky.cactus** 15:08
Though, really that is just more of the "breaking `isHuman` checks" I guess.

**axic3354** 15:09
> https://notes.ethereum.org/@axic/Hyrc1i7ED

Based on this I have two changes to 2711:
- Split code and data fields (this has the further benefit of not analyzing EVM bytecode twice, e.g. as part of the deployer vs. as part of deployed code)
- Introduce a flag based encoding

This is what I'm writing as an EIP, just did not found too much time this week.

**sky.cactus** 15:09
As someone with a contract wallet, I'm extremely annoyed that I cannot use my wallet with a bunch of contracts out there because of `isHuman` checks and similar, which is why I push so hard to break them.

**axic3354** 15:10
Why do people do `isHuman` checks?

**sky.cactus** 15:10
Primarily because they are trying to protect against conditional execution.

**sky.cactus** 15:11
That is, they don't want people taking some action only if certain conditions are met.  e.g., "do X if timestamp is after Y".

**sky.cactus** 15:11
When really it just says, "this contract is insecure, but only miners can exploit this contract".

**sky.cactus** 15:12
The other is rollups, because they want to ensure that transaction `data` field is laid out a particular way so they don't have to inspect the transaction.

**axic3354** 15:13
> The other is rollups, because they want to ensure that transaction `data` field is laid out a particular way so they don't have to inspect the transaction.

How is this related? A contract cannot trust the data no matter whether it is part of the an EOA or `CALL` calldata.

**sky.cactus** 15:13
<@!543900561460822016> I suspect the root of our disagreement comes mostly down to complexity.  If you ignore multi-sender sponsored transactions and I ignore `isHuman` breakage, then I think you still prefer batch because you think it is lower complexity and I prefer rich because I think it is lower complexity.

**sky.cactus** 15:14
With rollups, Etehreum is the data availability layer.  They achieve this cheaply by including all of the rollup data in the transaction's calldata, which the layer 2 chain then parses and operates on.

**axic3354** 15:14
I think complexity is comparable just differs at where the complexity lies at. And richtx has the potential to be more flexible.

**sky.cactus** 15:16
On layer 1, that data is just hashed and aggregated essentially.  On layer 2, that data is calldata for a contract execution.  The layer 2 chain has it slightly easier if they can just look at the layer 1 transaction list for any transactions with a `to` field for their rollup contract and then just read the `data`.

**sky.cactus** 15:16
If contracts were allowed to call into the rollup contract on layer 1, then they would have to simulate every transaction to find the rollup calls (since they could be internal).

**axic3354** 15:17
Contracts **are** allowed to call rollup contracts.

**sky.cactus** 15:17
Not needing an EVM (just something that speaks devp2p) does have its appeal.

**axic3354** 15:17
Sure, they can "reject" incoming transactions, but they can't reject incoming coinbase/selfdestruct.

**sky.cactus** 15:17
> Contracts **are** allowed to call rollup contracts.
Not all of them.

**axic3354** 15:17
Not sure why rollup people would want to solve user error really.

**sky.cactus** 15:17
It isn't solving user error in this case.

**sky.cactus** 15:17
It is making their tooling development easier.

**axic3354** 15:18
If their rules state "we only parse EOA calldata and ignore anything else" then it doesn't matter if someone tries to call it. It is user error, ignored by L2.

**axic3354** 15:18
Maybe this is too pragmatic for users 😬

**sky.cactus** 15:18
The rollup contract needs to *not* rollup the transaction.

**sky.cactus** 15:19
Otherwise the transaction list rollup won't match the layer 2 transaction list.

**sky.cactus** 15:19
🤔  Though, perhaps you are saying that the transaction would still show up in the L2 transaction list, it would just be executed as a no-op?

**sky.cactus** 15:19
I don't think that would work because you would still need to *see* that transaction to know to turn it into a no-op.

**sky.cactus** 15:20
I guess you could fire a really lightweight event so you at least know *something* was rolled up, but you can turn it into a no-op if it wasn't a direct call from an EOA.

**axic3354** 15:21
Wait a second, isn't the batching/checkpointing on L1 done by trusted nodes from L2 anyway?

**sky.cactus** 15:22
Not in a good rollup.  🙂

**sky.cactus** 15:22
Some of the crappier ones do that.  😛  (highly opinionated hot take)

**sky.cactus** 15:22
The most censorship resistant/trustless way to do a rollup is to have every transaction sent directly to layer 1, and those are executed (in order they appeared on layer 1) on layer 2.

**axic3354** 15:23
Though I'd argue they should look at emitted events and consider that as canon, and not transactions lists.

**sky.cactus** 15:23
Emitting an event increases gas costs pretty significantly, almost 2x I think?

**sky.cactus** 15:23
Most of the cost on L1 is the calldata payload size IIRC.  Stuffing all that into an event increases that portion.

**axic3354** 15:24
Sure, they either improve their tooling (support executing transactions) or pay more gas, right?

**sky.cactus** 15:24
FWIW, I am not a fan of the `isHuman` checks for rollups.  It is just "the other case for `ishuman`".

**axic3354** 15:25
The system is so convoluted due to all the workarounds added in order to keep "everyone happy", when it should be recognized that it is not possible to keep everyone happy and we just dig deeper in complexity with trying to avoid that.

**axic3354** 15:27
<@!543900561460822016> why do you think the `AccountGasLimit` list is a bad solution compared to tx-level batching?

**lightclient** 15:31
it just feels like a workaround, further increasing the evm complexity

**axic3354** 15:31
I think `AccountGasLimits` could be nice in general. Would have to come with making `GAS` return ~0 and `CALL` ignoring gas limits.

**lightclient** 15:32
fair enough, i don't have a strong argument against it other than it just *feels* unnecessarily obtuse

**axic3354** 15:33
It does feel like more "brutal" and not fine-tuned, not sure if that is a problem.

**sky.cactus** 15:39
What is AccountGasLimit?

**lightclient** 15:49
option 1 from this post: https://ethresear.ch/t/counter-proposal-to-oil-karma-per-account-gas-limits/7433

**axic3354** 15:57
Actually the messy part of it is that one would need to maintain that list an continuously deduct form it.

I wonder if the main thing needed would be `GasLimit` and `CallGasLimit` or `ReservedGasLimit`, where the goal is to keep some extra gas for `depth = 0`, but ignore any further call depths.

**sky.cactus** 17:37
That is pretty constraining, means your logic *must* be at the root of the stack.


### 2020-10-10

**tkstanczak** 10:30
https://github.com/ethereum/EIPs/pull/3033

**tkstanczak** 10:32
https://github.com/NethermindEth/nethermind/pull/2368


### 2020-10-11

**lightclient** 17:30
FYI, I've made some significant changes to EIP-2733 based on our discussion in the last breakout room. The main changes are i) added a "type" field which can be used to allow for future upgrades (maybe even the upper ~4 bits as a flag), ii) an "extra" field which is defined to be empty initially empty, but may be used for future features, iii) "max_gas_price" instead of "gas_price" to improve the bundling UX, and iv) added a brief discussion on how such a tx can be validated (and monitored) efficiently, under security considerations: https://eips.ethereum.org/EIPS/eip-2733


### 2020-10-13

**sky.cactus** 02:34
<@!543900561460822016> Probably worth putting a rationale for "Why does the envelope have a nonce?" in 2733.

**sky.cactus** 02:34
I figured it out, but it took me a bit and I looked in Rationale for an answer first.

**sky.cactus** 02:35
Also, why RLP?  I think the consensus is that RLP isn't great for transactions.  Just to avoid being the EIP that introduces SSZ formally into ETH 1?

**sky.cactus** 02:38
The child transaction says:
> The type field is used to denote whether the Child signer wishes to delegate the max_gas_price and gas_limit choice to the TransactionPackage signer.
yet the TransactionPackage doesn't have a spot to put the gas limit.

**sky.cactus** 02:40
Step 6 of Execution says to prepare result, but it doesn't specify if that result will be available the first frame of the next `ChildPackage` if it is the last transaction in a `ChildPackage` or not.

**sky.cactus** 02:43
The discussion in 2711 has arguments for why gas limit, gas price, one, or both should be decided by the sponsor vs the signer.  In 2733 you only have 2 options, all by sponsor or all by signer.  Recommend adding a rationale on why you do not provide an option for sponsor setting one and signer setting the other.

**sky.cactus** 02:44
Consider defining two `ChildTransaction` types, one that has a `gas_limit` and one that does not.

**lightclient** 05:12
>  Probably worth putting a rationale for "Why does the envelope have a nonce?" in 2733.
<@!301186049323958275>  yes good point, will do

> Also, why RLP?  I think the consensus is that RLP isn't great for transactions.  Just to avoid being the EIP that introduces SSZ formally into ETH 1?
Mainly the latter, if there is very strong consensus i'm not against adding.

> yet the TransactionPackage doesn't have a spot to put the gas limit.
yes, if the type is `0x01` then the package signer can choose *whatever* limit they wish for each `ChildTransaction`, because the child signer didn't sign over the limit

> Step 6 of Execution says to prepare result, but it doesn't specify if that result will be available the first frame of the next ChildPackage if it is the last transaction in a ChildPackage or not.
do you think it's confusing as is? step 4 says "f there are no more child transactions, goto 8" -- thus bypassing the result computation and therefore no result would be present for the first tx in the next package

> Recommend adding a rationale on why you do not provide an option for sponsor setting one and signer setting the other.
will do

> Consider defining two ChildTransaction types, one that has a gas_limit and one that does not.
Do you think that the `type` field does not offer the same functionality?

**sky.cactus** 05:20
Ah, I missed the skip in step 4.

**sky.cactus** 05:21
Re: type field
It does, but it references an object that is never defined IIRC.

**sky.cactus** 05:22
<@543900561460822016> I don't have the EIP open at the moment (and on mobile) but IIRC one of them has an array of "child transactions without gas limit".  The type of that should be explicitly defined somewhere.  For example, should the gas limit need to be set to zero, or omitted?

**sky.cactus** 05:23
Rather than just having a variable that says "type is `X - Y` in the variable name.

**lightclient** 05:23
it would be omitted completely, i can define more explicitly

**sky.cactus** 05:23
Note: this suggestion is a non-normative change, just a clarity improvement.

**sky.cactus** 05:25
Re: "package signer can choose whatever limit they wish", I get the idea here, there is just nowhere to put that value in the defined type.  🙂

**sky.cactus** 05:26
```go
struct TransactionPackage { chain_id: u256, children: [ChildPackage], nonce: u64, gas_price: u256, v: u256, r: u256, s: u256 }
```
No spot for limit here.

**lightclient** 05:27
the limit would be defined per child tx

**sky.cactus** 05:28
Oh, I'm against that weakly because it makes signing more complicated since the signature isn't over the whole transaction.  If you go this route, I think the limit should be *after* the signature.

**sky.cactus** 05:29
On that general note, I recommend putting the whole signed data into an array.  I did this in https://eips.ethereum.org/EIPS/eip-2972

**sky.cactus** 05:30
The idea being that you don't have to pluck pieces out of the transaction and then re-encode it in order to validate the signature (QoL improvement).

**lightclient** 05:30
My perspective is that these "signature structures" are being defined on the fly anyways: https://github.com/ethereum/go-ethereum/blob/66c3eb2f1a5c6bb4b5a678ce819f9984ac09e246/core/types/transaction_signing.go#L155-L165

**lightclient** 05:33
I don't have that strong of an opinion though, mostly just erring on the side of simplicity atm

**sky.cactus** 05:35
Same, but simplicity for all of the tools that sign and validate transactions.

**sky.cactus** 05:35
Having written a signer, I can say that having to encode twice is annoying and error prone.

**lightclient** 05:38
i appreciate the perspective


### 2020-10-14

**tkstanczak** 10:45
does anyone have input data for this COnstantinople benchmarks:

**tkstanczak** 10:45
https://github.com/ethereum/benchmarking

**tkstanczak** 10:45
\*nagydani\*


### 2020-10-16

**holiman** 20:19
<@!489256758989029405> https://github.com/ethereum/go-ethereum/blob/a3cd8a040a4ffe04a7b455f11a6c049a9b29b1c5/core/vm/testdata/precompiles/modexp.json

**holiman** 20:22
'nagydani' is because Daniel Nagy (@nagydani) came up with a few of the vectors . Casey Detrio came up with a few others, hence the cdetrio ones (oh, not for modexp apparently). The vectors were from the very first benchmarking when the precompile was introduced, and all clients implemented them (c++, parity, geth and pyethereum)


### 2020-11-13

**poojaranjan** 15:37
As per the discussion in the ACD meeting today, proposing a breakout room meeting.

**poojaranjan** 15:38
Topic: EIP-2718 discussion contd.

**poojaranjan** 15:38
Date & Time: Nov 16, 2020 at 1500 UTC

**poojaranjan** 15:38
Duration: 60 mins

**poojaranjan** 15:39
I will send out a calendar invite tomorrow at 1400 UTC if there is no disagreement in date and time.

**sky.cactus** 15:39
Main topic of discussion I think is the Transaction format specifics for 2930 and 2972.

**poojaranjan** 15:40
Okay! I'll update the topic and create an agenda.

**sky.cactus** 15:42
Topic is OK, just wanted to use that statement as a jumping off point.  🙂

**poojaranjan** 15:54
https://github.com/ethereum/pm/issues/223

**timbeiko** 15:57
Thanks <@!642887713246150666> !

**sky.cactus** 16:33
2972 as currently written:
```js
// transaction - using SSZ-compatible format so we don't have to decode-extract-encode in order to validate signature
0x00 || yParity || r || s || 0x65000000 || rlp(nonce, gasPrice, gasLimit, to, value, data)
// which is identical to
0x00 || ssz([yParity, r, s, rlp(nonce, gasPrice, gasLimit, to, value, data)])
// which is identical to
ssz([0x00, yParity, r, s, rlp(nonce, gasPrice, gasLimit, to, value, data)])

// receipt - SSZ encoded
0 || status || cumulativeGasUsed || logsBloom || 0x09010000 || ssz(logs)
// which is identical to
0 || ssz([status, cumulativeGasUsed, logsBloom, logs])
// which is identical to
ssz([0, status, cumulativeGasUsed, logsBloom, logs])
```

**sky.cactus** 16:33
Per feedback on 2930, I suspect there will be pushback on this (as <@!543900561460822016> implied in the call).

**sky.cactus** 16:35
The minimal change from legacy encoding would look like this:
```js
// transaction - mostly rlp encoded
0x00 || rlp([nonce, gasPrice, gasLimit, to, value, data, v, r, s])

// receipt - mostly rlp encoded
0x00 || rlp([status, cumulativeGasUsed, logsBloom, logs])
```

**sky.cactus** 16:37
In the minimal-change case, we are still bit packing stuff into `v` here (not separating out `chainId`) and verification is "annoying" in that you have to decode, parse, encode, validate.  You also cannot validate without speaking RLP (unlike SSZ, where you can validate without SSZ due to the fact that SSZ is basically a fixed offset encoding for the most part).

Unfortunately, for the receipt we can't do "SSZ-like", we have to *actually* use SSZ.

**pipermerriam** 16:40
Couldn't make the call this morning. I'll listen to the recording. However it's there a concise summary of what the push back is on 2718

**sky.cactus** 16:40
No pushback on 2718 really.  Just a general agreement that we should include 2972 in Berlin.

**sky.cactus** 16:40
But that means we have to decide on the format of transactions in 2972 ASAP.  🙂

**sky.cactus** 16:41
To SSZ or not to SSZ.

**pipermerriam** 16:41
If advocate for us to not assume people will push back on ssz unless someone actually is

**sky.cactus** 16:41
There has been some light pushback on SSZ mainly because it is a change, and change is risky, especially when we are in a hurry to get Berlin out.

**sky.cactus** 16:42
Does anyone know offhand what the variable length data pointer formatting is in SSZ?

**sky.cactus** 16:43
Is it number of bytes from start of fixed portion, or number of bytes from end of fixed portion, and is it prefixed with a sentinel byte?

**sky.cactus** 16:44
Ah, right.  Little endian format as well.

**sky.cactus** 16:46
(answer is: the offset is in bytes from beginning of payload)

**sky.cactus** 16:46
Is `cumulativeGasUsed` a `uint256`?

**sky.cactus** 16:47
Seems a bit ridiculous to have it be as such.

**axic3354** 16:47
That extra padding for SSZ in the legacy wrapped transaction I guess is negligible, and could go through. But what if any subsequent format would become rather complex to maintain SSZ compatibility and therefore it is decided not to be SSZ compatible.

What happens in that case?

**axic3354** 16:48
I like having SSZ compatibility, but it would be really good to have some general buy-in and not a sneaky approach.

**pipermerriam** 16:48
What kind of thing would ssz not be able to support?

**sky.cactus** 16:49
> I like having SSZ compatibility, but it would be really good to have some general buy-in and not a sneaky approach.
<@!425279588009246720> I agree.  I *think* there is general buy in on SSZ eventually, and my (weak) argument is "why not now".

**axic3354** 16:49
It is not about SSZ not being able to support something, albeit people can argue whether it can efficiently encode everything needed.

It is rather about the fact that the transaction format is **not** ssz encoded in the eyes of the client. It just happens to be compatible.

**sky.cactus** 16:49
The counterargument to "why not now" is because "we are in a hurry now and it isn't critical now".

**pipermerriam** 16:50
I don't think SSZ vs rlp makes this go any faster

**sky.cactus** 16:50
Each transaction type can use its own encoding, so deciding on RLP for 2930 and 2972 wouldn't prevent us from using SSZ in 1559 or 2711.

**axic3354** 16:51
I think that is even less ideal to have both RLP and SSZ encoded new transactions.

**axic3354** 16:51
I could see a lot of pushback to adding SSZ versions once RLP versions are already out.

**sky.cactus** 16:51
I think ETH1.x will *eventually* have to include SSZ libraries?  Is this correct?

**sky.cactus** 16:51
That is, ETH1 and ETH2 cannot merge until ETH1 clients have SSZ support?

**axic3354** 16:52
I don't think there's such a strict requirement. It depends on the not-yet-decided method how eth1 gets data from eth2.

**sky.cactus** 16:52
That does strengthen the "stick with RLP" argument then.

**axic3354** 16:52
I personally would be totally in favour of getting rid of RLP!

**sky.cactus** 16:52
Though, it is a tad frustrating because it does seem like most people agree that RLP is not a good fit for transaction/receipt encoding.

**pipermerriam** 16:53
Nobody likes rlp... Who's actually pushing back and saying "no"

**sky.cactus** 16:53
And there are supposedly some cool things we can do with proofs if we move to SSZ (that I don't understand).

**axic3354** 16:53
But that is a personal preference only. And I think the only way to get it achieved if there is some buy-in and not through the backdoors.

**axic3354** 16:54
<@!364458974906548225> there was some pushback a couple of ACDs ago when the discussion shifted to the transaction receipts / blocks. Where one would need to consider introducing some sort of new encoding as well for hashing.

**pipermerriam** 16:54
I don't see this as a backdoor. Nobody is sneaking this in.

**lightclient** 16:55
I think introducing SSZ will significantly delay 2718+2930

**sky.cactus** 16:56
That is under the assumption that adding SSZ support isn't as simple as including some package that was already developed and tested by the ETH2 team?

**sky.cactus** 16:57
I don't know what languages already have SSZ support (for various reasons), or whether that support is in a nice easy-to-consume package.

**lightclient** 16:57
The geth team would need to weigh in, but I would expect them to want to develop it themselves

**pipermerriam** 16:58
Implementing full SSZ support vs the support needed to decode a known transaction format with a known schema should be less than a day of work.

**pipermerriam** 16:58
https://github.com/ethereum/eth2.0-specs/blob/dev/ssz/simple-serialize.md#implementations

**sky.cactus** 16:59
> Implementing full SSZ support vs the support needed to decode a known transaction format with a known schema should be less than a day of work.
<@!364458974906548225> Unfortunately, I think that may not be true for receipts.  😢

**pipermerriam** 16:59
right, they have more complexity

**sky.cactus** 16:59
In particular, receipts have `logs` as the last item, and each log is variable width itself I believe.

**sky.cactus** 16:59
And it seems weird to have a transaction SSZ encoded and its receipt RLP encoded.

**sky.cactus** 16:59
But maybe that is an acceptable compromise to people?

**pipermerriam** 16:59
even still, SSZ isn't that complex

**pipermerriam** 17:00
I think we should stop assuming there is pushback and actually find out

**sky.cactus** 17:00
You should come to the breakout meeting <@!364458974906548225>, you can champion SSZ!

**sky.cactus** 17:00
(so I don't have to)

**lightclient** 17:01
i prefer to not support SSZ

**sky.cactus** 17:01
<https://discordapp.com/channels/595666850260713488/751450632543535236/776833293495959555>
> Date & Time: Nov 16, 2020 at 1500 UTC
<@!364458974906548225> ☝️

**pipermerriam** 17:01
Found it, yeah, I can do that.  Is there a calendar invite?

**sky.cactus** 17:01
Calendar invite going out tomorrow.  I don't know how to get on the list.  Probably just tell <@!642887713246150666>.

**sky.cactus** 17:03
<@!543900561460822016> Your reasoning is because you suspect that people will want extended testing of the encoder/decoder which will delay things?

**axic3354** 17:03
<@!301186049323958275> could you put an SSZ schema for the transactions and the receipt in some appendix?

**sky.cactus** 17:03
<@!425279588009246720> Yeah, that is a good idea.

**lightclient** 17:05
<@!301186049323958275> I am not convinced that the benefits (although might be able to be convinced with a compelling use case) outweigh cost of including another serialization library in eth1 clients. I think it should be added to the wish list (along with no SELFDESTRUCT) for evm2.0

**sky.cactus** 17:09
`uint64` or `uint32` for `cumulativeGasUsed`?

**axic3354** 17:09
64

**sky.cactus** 17:09
So we are pessimistic.  😄

**axic3354** 17:10
I have been pursuing two EIPs to set limits to these things, but they are still somewhat in limbo.

**lightclient** 17:10
what's the hold up?

**axic3354** 17:10
Lack of time lol 🙂

**sky.cactus** 17:10
Same hold up for most of the good EIPs.  😛

**sky.cactus** 17:11
Is there a limit on the number of logs in a transaction?

**axic3354** 17:11
But basically it was one monster EIP which tried to do it for both the EVM and the protocol. Then we split that EIP to only be concerned with the EVM. Then finally I started to write individual EIPs for each protocol element. It was in essence agreed, but still need to execute on it.

**sky.cactus** 17:11
~~Hmm, SSZ doesn't support more than 32 byte fixed width fields.  So I guess logsBloom has to be in variable width section <@!364458974906548225>?~~ Nevermind, bitvector is what I need.

**axic3354** 17:12
https://eips.ethereum.org/EIPS/eip-1985 and https://eips.ethereum.org/EIPS/eip-2681 are the two merged ones. I can pursue these further if we need them due to SSZ in transactions.

**axic3354** 17:14
The suggestion on 2681 was to apply it retroactively from genesis. That would be the case for the gas limit too, etc.

**sky.cactus** 17:14
I'm a fan of those EIPs.  Wish someone had the time to push them through.

**pipermerriam** 17:15
1985 and 2681 would be awesome to get incorperated into the core protocol

**lightclient** 17:15
I can champion 2681, it seems like not much left to bring it over the finish line

**sky.cactus** 17:16
It seems SSZ lists are required to have a max length, which means we need to assert a max number of events in a single transaction.

**axic3354** 17:16
Most of these limits are the limits in practice because geth implements them.

**sky.cactus** 17:16
If gas limit is uint64, then we can safely assume that event list max is uint64.max 😬

**pipermerriam** 17:16
<@!301186049323958275> there is very little overhead to setting the limit to something that we know we'll never bump up against

**sky.cactus** 17:17
So I guess uint64.max is the number to beat?  😛

**sky.cactus** 17:17
I feel bad putting in a spec that "this array can be as big as uint64.max items long".

**axic3354** 17:17
A `LOG` is 200 gas at the minimum, right?

**sky.cactus** 17:17
Because that seems *obviously* wrong to me (such an array would crash any machine Ethereum runs on today).

**sky.cactus** 17:17
It is 200 *right now*.  I don't think it necessarily has to be that high forever.

**axic3354** 17:18
Well, off you go writing a new EIP setting a hard limit for the number of logs in a tx. I suggest 65k 😬

**sky.cactus** 17:19
I don't know that I could bring myself to fight for 65k.  Feels too much like "256k of memory is all anyone will ever need".

**axic3354** 17:19
Hm, 65k is only 13M gas at the minimum cost. Perhaps there is potential for more logs.

**pipermerriam** 17:21
I would say pick a big ass number like uint32.max or uint64.max.  The implications on things like SSZ proof sizes and things should be on the order of a few extra bytes.

**axic3354** 17:21
Pragmatically uint32.max sounds good. Does this size make any significant difference on the SSZ encoding?

**pipermerriam** 17:21
No, the encoding is the same

**sky.cactus** 17:21
```
logs: List[{}, 0xffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff]
```

**pipermerriam** 17:21
the merkle proofs end up having longer paths but that stuff can all be mostly compressed away

**axic3354** 17:22
Oh, just like the zeroes out of calldata can be compressed. 😏

**sky.cactus** 17:23
Max of 4 topics in a log, right?

**axic3354** 17:24
Currently.

**sky.cactus** 17:24
```
  Log:
    address: uint160
    topics: List[uint256, 4]
    data: List[uint8, 0xffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff]
  Receipt0:
    type: uint8
    status: boolean
    cumulativeGasUsed: uint64
    logsBloom: BitVector[2048]
    logs: List[Log, 0xffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff]
```

**pipermerriam** 17:25
I just did a bunch of work in Alexandria using SSZ merkle proofs for doing provable multipart transmission of data from multiple peers (basically special purpose bitttorrent).  The merkle trees are dense (all the data on the left, all padding on the right, no "sparse" sections with a mixture of data/empty/data/empty.   The proofs compress quite nicely.

**sky.cactus** 17:26
You mean just using something off the shelf like gzip?

**axic3354** 17:26
<@!301186049323958275> would it make sense having status as a number to be forward compatible?

**sky.cactus** 17:26
Up to `uint8` is "free".

**sky.cactus** 17:26
Beyond that and we are paying for extra space.

**pipermerriam** 17:26
> You mean just using something off the shelf like gzip?
no, this: `https://notes.ethereum.org/oUJE4ZX2Q6eMOgEMiQPkpQ?view#Path-Serialization`

**axic3354** 17:26
I think `uint8` is plenty. Well, more than the 2 states of `bool`.

**axic3354** 17:27
But `0xffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff` seems to be `2^256-1` ?

**pipermerriam** 17:27
address maybe as `bytes20` since we tend to treat it as bytes instead of a number (encoding is the same).

**pipermerriam** 17:27
or does the official spec not recognize the `bytesxx` types?

**sky.cactus** 17:28
> But `0xffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff` seems to be `2^256-1` ?
<@!425279588009246720> I lost count and just kept going... will fix.

**sky.cactus** 17:28
> address maybe as `bytes20` since we tend to treat it as bytes instead of a number (encoding is the same).
<@!364458974906548225> All of my code treats addresses and hashes as numbers, since they are.  😬

**sky.cactus** 17:29
The underlying cryptograph spits out numbers, it seems silly to cast them to bytes since you likely just have to turn it back into a number later to use it.

**sky.cactus** 17:30
secp256k1 spits out a number (private key), which you can use to get another number (public key), which you can hash to get another number, which you can mask to get another number (address).

**sky.cactus** 17:30
The only thing that *actually* works on byte arrays is the *input* into hashing functions, but even that spits out a number.

**sky.cactus** 17:31
One could argue that public key to address is actually working with bytes I suppose, but the hashing algorithm spits out a number none the less.

**sky.cactus** 17:32
Also, working with bigints (assuming native language support) I find to be a bit easier.

**sky.cactus** 17:32
That rant all being said, I don't feel strongly if people really want bytes20.

**pipermerriam** 17:32
I retract my suggestion 😄

**axic3354** 17:33
Clients and specific tools do make a distinction, because they may be handled very differently byte order wise. That be said, both addresses, hashes (storage keys) are stored as-is and numbers are big endian.

**sky.cactus** 17:33
SSZ is little endian, so that matters.

**sky.cactus** 17:34
We have to decide `bytes20` vs `uint160`, but it doesn't matter which we decide I think.

**sky.cactus** 17:34
Once the decision is made we cannot change it though.

**axic3354** 17:34
Well wouldn't `uint160` be written out as a little-endian number?

**sky.cactus** 17:35
Yes, on the wire the low bits will be first.

**sky.cactus** 17:35
If it was `bytes20` then the high bits would be first on the wire.

**sky.cactus** 17:35
So we all have to agree which one we are going to use, otherwise people will decode each other's messages incorrectly.

**sky.cactus** 17:36
Which is why BigEndian should be used everywhere, so it doesn't matter.

**axic3354** 17:36
Exactly. Addresses are not considered as numbers in most of Eth "protocols", iirc. And it makes a big difference whether the client is using an SSZ implementation to hide this fact, or whether they manually serialise -- and in the latter case this breaks the assumption of every number is serialised big endian (as per RLP).

**sky.cactus** 17:37
Bleh, the Big/Little endian thing makes me realize that I can't just say `0 || yParity || r || s || ...`.  I have to specify that `r` and `s` are little endian, which goes against the defacto standard that network protocols are big endian.  😢

**axic3354** 17:37
SSZ probably went with little endian for the ability of writing without byteswapping on x86/arm.

**axic3354** 17:38
Computers *like* little endian, and humans like big endian 🤷‍♂️

**sky.cactus** 17:38
*x86 computers like

**sky.cactus** 17:38
ARM for life!  😛

**sky.cactus** 17:38
(I think it is ARM)

**pipermerriam** 17:38
```
In [14]: x
Out[14]: b'\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\x0c\r\x0e\x0f\x10\x11\x12\x13'

In [15]: ssz.encode(x, sedes=bytes20)
Out[15]: b'\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\x0c\r\x0e\x0f\x10\x11\x12\x13'
```

`bytes20` might be less of a footgun

**axic3354** 17:38
99% of deployed arm is little endian. It can operate in big endian mode too, but most manufacturers chose the little endian verison.

**sky.cactus** 17:39
Oh, maybe I'm thinking of RISK?

**sky.cactus** 17:39
(probably dating myself here)

**axic3354** 17:39
pretty much everything outside of x86/arm is big endian

**axic3354** 17:40
(talking about 32/64-bit processors, 8/16-bit ones are a different breed)

**sky.cactus** 17:41
Someone made the argument to me a while back that was convincing and saddening: most humans like BigEndian only because right-to-left languages stole their numbers from left-to-right languages but didn't turn them around.  😢

**sky.cactus** 17:41
If those people would have correctly flipped numbers around, then humans and computers would all find little endian easier and none of these problems 10s of thousands of years later would be plaguing us.

**axic3354** 17:42
> because right-to-left languages stole their numbers from left-to-right languages but didn't turn them around.

Don't you mean the opposite?

**sky.cactus** 17:42
Numbers came from Arabic IIRC.

**axic3354** 17:42
But Arabic numerals supposedly originate from the Indian subcontinent.

**sky.cactus** 17:42
That is, Persians (I think) were the first to develop a number writing system.

**sky.cactus** 17:43
Was Indian subcontinent left to right (back then)?

**sky.cactus** 17:43
And did the Persians not flip?

**axic3354** 17:43
It is weird though getting from ssz in transactions to where did numbers came from 😬

**sky.cactus** 17:45
One could argue that when Arabia stole the numbers from India, they *correctly* didn't flip them.  😉

**sky.cactus** 17:46
So bytes20/bytes32 for everything?

**sky.cactus** 17:46
Exception for `uint8`, because it doesn't matter.

**sky.cactus** 17:46
What about `cumulativeGasUsed`?  That is definitely a number, not bytes.

**sky.cactus** 17:46
But as `uint64` we now have the endian problem.

**sky.cactus** 17:47
Maybe I should just give up on trying to push the "you don't need a decoder!" angle?

**sky.cactus** 17:51
https://github.com/ethereum/EIPs/pull/3116/files with the schemas <@!425279588009246720>

**axic3354** 17:53
Thanks! is the `0x65000000` the fixed length?

**axic3354** 17:54
I assume the ssz `bytes` type has a length prefix.

**sky.cactus** 17:54
It is a little endian offset.

**sky.cactus** 17:54
0x65 bytes from the start of the payload is where the signed data lives.

**axic3354** 17:55
and the length of it is not stored by ssz?

**sky.cactus** 17:55
Hmm, good question on length... let me double check.

**sky.cactus** 17:56
<@!364458974906548225> may be able to answer faster than I can do a refresher (wrote that a while ago).

**sky.cactus** 17:56
https://raw.githubusercontent.com/protolambda/eth2-docs/master/eth2-ssz.png is what I use as a reference.

**axic3354** 17:56
It is weird though ssz opted to follow the footsteps of the contract abi, if that is indeed an offset.

**sky.cactus** 17:57
That *is* an offset, like the ABI.

**sky.cactus** 17:57
I don't know if there is a length prefix I'm missing though, now that you mention it.

**axic3354** 17:57
So then we need to specify a canonical shortest ssz encoding?

**axic3354** 17:58
Because if transactions are turned to be SSZ by definition (and not a strictly defined serialised version of it), then it is possible to add padding between the offset and the `bytes`.

**sky.cactus** 17:58
Ah, I don't know if padding is allowed in SSZ.

**pipermerriam** 17:59
Length is implicitely encoded by the offsets

**sky.cactus** 17:59
Either "to end of stream" or "until next item start"?

**pipermerriam** 17:59
Everything that is variable size is stored at the end, with a section in the middle where the offsets all live.

**axic3354** 17:59
Ugh. So one needs to know the total length or be certain about eof?

**pipermerriam** 18:00
Yes, total length of the stream is needed

**sky.cactus** 18:00
You can wrap your SSZ in RLP if you want <@!425279588009246720>.  😉

**axic3354** 18:00
So it doesn't seem to be suitable at replacing RLP at the devp2p level 🙂

**axic3354** 18:00
Hence why people wave for libp2p.

**pipermerriam** 18:01
beacon chain is using it in production in less than 30 days....

**pipermerriam** 18:01
> So it doesn't seem to be suitable at replacing RLP at the devp2p level 🙂
I don't understand this. can you elaborate?

**sky.cactus** 18:01
devp2p is just a byte stream.  There are no message boundaries built into the protocol aside from what RLP currently provides.

**axic3354** 18:02
One cannot rely on streaming decoding on the wire unless the message is prefixed with total length. I imagine there is a message wrapping already, with RLP likely.

**sky.cactus** 18:02
`rlp([ssz(transaction0), ssz(transaction1), ..., ssz(transactionN)]`  😬

**sky.cactus** 18:03
If we introduce SSZ with one of these new transactions, that is how it'll come across devp2p.

**sky.cactus** 18:03
And we cannot switch that outere RLP to SSZ.

**pipermerriam** 18:05
I must be missing something, digging around in our DevP2P implementations, messages have a header... seems to have a message length burried in there...

**axic3354** 18:06
I haven't touched devp2p the past 3 years and I don't remember whether the outer wrapper just has a fixed 32-bit length field, or everything is RLP wrapped.

**sky.cactus** 18:06
RLPx

**sky.cactus** 18:06
> This specification defines the RLPx transport protocol, a TCP-based transport protocol used for communication among Ethereum nodes. The protocol carries encrypted messages belonging to one or more 'capabilities' which are negotiated during connection establishment. RLPx is named after the RLP serialization format. The name is not an acronym and has no particular meaning.

**sky.cactus** 18:07
So I guess *technically* it isn't RLP encoded at the outer layer.  It is sent over RLPx transport.  It isn't a byte stream transport.

**pipermerriam** 18:07
https://github.com/ethereum/devp2p/blob/master/rlpx.md#framing

there's a `frame-size` which seems to tell us exactly how big the message is...

**axic3354** 18:07
```
frame-data = msg-id || msg-data
frame-size = length of frame-data, encoded as a 24bit big-endian integer
```

So 24-bit.

**sky.cactus** 18:08
Heh, I guess that means that we can cap logs to 24-bit.max.  🙂

**sky.cactus** 18:09
> Note that the frame-size of compressed messages refers to the compressed size of msg-data. Since compressed messages may inflate to a very large size after decompression, implementations should check for the uncompressed size of the data before decoding the message. This is possible because the snappy format contains a length header. Messages carrying uncompressed data larger than 16 MiB should be rejected by closing the connection.
~~Hmm, maybe not.  I guess ~16,000,000 bytes is the max?~~ oops, that is 2^24

**axic3354** 18:10
I remember that discussion, it was added as explicit note to the EIP.

**axic3354** 18:11
https://eips.ethereum.org/EIPS/eip-706#avoiding-dos-attacks

**sky.cactus** 18:13
Changed to 24-bits for those arbitrarily large fields.

**axic3354** 18:14
I guess I can use this in EIP-1985 😉

**sky.cactus** 18:14
Bleh.  So I just realized that `0 || ssz(variable_length)` is not the same as `ssz(0, variable_length)`

**sky.cactus** 18:15
The offset will change.

**sky.cactus** 18:25
Updated my comment in magicians thread.  I still prefer SSZ Duped, but I'm losing conviction given the above realization.

**sky.cactus** 18:25
And RLP single pass is not really that bad when I look at it compared to SSZ Duped.

**axic3354** 18:55
Well, we kind of said the type is considered outside of the encoding. Would be cool though to still have it working.

**axic3354** 18:55
So the problem is the `bytes` offset would be differnet?

**sky.cactus** 19:04
Yeah.

**sky.cactus** 19:04
It just ruins one of my stronger arguments in favor of SSZ.

**pipermerriam** 19:07
I'm missing something.  What's the problem?

**sky.cactus** 19:09
I just misunderstood something about SSZ and was arguing an incorrect argument.

**sky.cactus** 19:10
I thought `ssz(fixed, variable)` was the same as `fixed || ssz(variable)`, but it isn't I believe.

**pipermerriam** 19:11
Yeah, I think it's something like `fixed || little_endian_4_byte(len(fixed) + 4) || ssz(variable)`

**sky.cactus** 19:11
It would be nice if the variable width offset was from the offset's position, rather than the beginning of the payload.

**sky.cactus** 19:12
That probably comes with its own problems/complexities I suppose.

**pipermerriam** 19:13
> It would be nice if the variable width offset was from the pointer, rather than the beginning of the payload.
I feel like there was a reason for this.  One of the goals of SSZ was being able to quickly find nested data without needing to decode the whole payload....  but that doesn't seem to preclude either choice for offset values (beginning or relative).

**sky.cactus** 19:14
Is it allowed to have a gap between fixed width items and variable width items?

**pipermerriam** 19:14
No, must be tightly packed (I think)

**sky.cactus** 19:14
Is that actually defined, or just assumed?

**pipermerriam** 19:14
I have a vague memory of a discussion, looking to try and find it in the spec now

**sky.cactus** 19:14
Solidity's ABI for example doesn't explicitly specify it and people have exploited that fact.

**sky.cactus** 19:15
Many tools assume stuff is tightly packed and break when it isn't.

**pipermerriam** 19:19
Looking at the spec it specifically categorizes SSZ serialization as an "Injective Function": https://en.wikipedia.org/wiki/Injective_function

So that says that there is exactly one correct serialization for any object.  No injection of extra bytes.

**pipermerriam** 19:20
The spec isn't as clear about this as I'd like but I think it's clear enough with careful reading

**atoulme** 19:21
that seems like a prereq for hashing anyway - if you can represent the same object with different byte serializations, your hashing won't match

**pipermerriam** 19:22
SSZ implements hashing using merklization so it isn't based on the serialization (but for this context I don't think that actually matters since I don't think we're talking about using SSZ hashing.

**atoulme** 19:22
but the merkleization is based off the serialized bytes right

**atoulme** 19:23
yeah sorry to barge in on your convo 🙂

**pipermerriam** 19:23
> but the merkleization is based off the serialized bytes right
No, it uses a different scheme which chunks things into 32 byte chunks and doesn't do any of the offset encoding

**atoulme** 19:24
alright

**poojaranjan** 19:59
> Calendar invite going out tomorrow.  I don't know how to get on the list.  Probably just tell <@!642887713246150666>.
I am using emails from earlier breakout room meeting calendar to create an invite for this meeting. If this is your first meeting and you'd like to be added on the invite, please DM me your email. Thanks!


### 2020-11-16

**poojaranjan** 13:48
Breakout-room discussion #5 
Date & Time: Nov 16, 2020  at 1500 UTC (10:00 AM ET) 

Join Zoom Meeting
https://us02web.zoom.us/j/88297550496?pwd=ZThQV1lDYit3RERDbjIzUDA0UHUvUT09

Meeting ID: 882 9755 0496
Passcode: 884991

**poojaranjan** 14:49
Reminder: Meeting in 10 mins.

**sky.cactus** 15:03
<@!211091239112671234> Were you interested in ☝️ discussing the format of 2718 and 2930.

**lightclient** 15:03
Wrapped legacy tx EIP-2972: https://eips.ethereum.org/EIPS/eip-2972
Typed Transaction eth wire spec: https://eips.ethereum.org/EIPS/eip-2976

**pipermerriam** 15:03
I'm interested in hearing objections to SSZ if anyone has them ( in the context of 2718)

**axic3354** 15:17
<@!301186049323958275> yeah, you're right it is a range as it encodes the number of bytes for lists, not number of elements 😬

**holiman** 15:19
Wut call today? Now? I totally missed that

**lightclient** 15:19
<@!211091239112671234> https://discord.com/channels/595666850260713488/751450632543535236/777892971038113802

**sky.cactus** 15:19
Yeah, just started, your input would be valuable.  🙂

**holiman** 15:19
Cc <@194432762315407360> <@206016661470314496>

**holiman** 15:21
I might hop on for a little while

**holiman** 15:42
From Felix (he can't join right now):

> But SSZ is great, and we should use it for new stuff whenever possible

**axic3354** 16:04
I don't care that much about the wrapped transaction, as my goal is to have a new, better, nicer transaction format people move on to.

**axic3354** 16:04
But not fully sure it really improves things.

**lightclient** 16:05
<@!211091239112671234> <@!194432762315407360> would geth want to implement their own SSZ encoder/decoder? Or would you be open to using prysmatic's?

**axic3354** 16:10
The other thing I was wondering about the wrapping (just didn't had enough time on the call) what is more important:
1) to require only rlp decoding or only rlp encoding? 
2) to able to check if the signature is not flipped?
3) to be able to validate more properties of the transaction?

To that end, what if the wrapped format is completely SSZ and contains each field unwrapped. Then the client needs to RLP encode the non-signature fields in order to check the signature.  In this case transaction validity could be checked without rlp decoding, but with rlp encoding.

Don't take these as change proposal, rather just questions we could briefly discuss. Probably the current approach regarding wrapping is the best, even in my opinion.

**.fjl** 16:27
I think there is no need to create a new ssz library for go because good ones exist

**.fjl** 16:28
Our requirement in geth is mostly that it needs to work without using package unsafe. If there is an unsafe fast path, it's fine, just needs to be possible to use it without unsafe also.

**sky.cactus** 16:32
> The other thing I was wondering about the wrapping (just didn't had enough time on the call) what is more important:
> 1) to require only rlp decoding or only rlp encoding? 
> 2) to able to check if the signature is not flipped?
> 3) to be able to validate more properties of the transaction?
> 
> To that end, what if the wrapped format is completely SSZ and contains each field unwrapped. Then the client needs to RLP encode the non-signature fields in order to check the signature.  In this case transaction validity could be checked without rlp decoding, but with rlp encoding.
> 
> Don't take these as change proposal, rather just questions we could briefly discuss. Probably the current approach regarding wrapping is the best, even in my opinion.
<@!425279588009246720> Given what <@!364458974906548225> described at the end as the long term virtues of SSZ, I think something like this actually would be the ideal path forward.

**sky.cactus** 16:33
Prior to this call I didn't fully understand the benefits of SSZ **IF** we can get everything in the block (all the way down as far as possible) into SSZ.  The ability to prove anything, in any block in history with a single trie proof is really compelling to me.

**sky.cactus** 16:33
So the more data that is stored in a block in layers of SSZ the better IMO.

**axic3354** 18:50
Let's say it is fully unwrapped:
`0x01 || yParity || r || s || chainid || nonce || gasPrice || gasLimit || to || value || data`

e.g.

```
Tx:
  type: uint8
  yparity: boolean
  r: bytes32
  s: bytes32
  chainid: uint64
  nonce: uint64
  gasPrice: uint256
  gasLimit: uint64
  to: bytes20
  value: uint256
  data: bytes
```

(Also note chainid/nonce/gasLimit limitations are subject to other EIPs proposing it. Per YP they are undefined/256-bit.)

One "problem" arises here is that now there is no way to quickly validate whether this transaction is truncated (because there is no length field for `data` encoded), wheres RLP would include the length.


### 2020-11-17

**sky.cactus** 03:06
The length would be part of whatever higher level transport system you are using.

**sky.cactus** 03:06
For example, devp2p uses an RLP-like mechanism for its transport, which means each transaction is already length prefixed.

**sky.cactus** 03:07
Also, what you are proposing isn't SSZ (not sure if that was intentional or not).

**axic3354** 08:47
What is not SSZ in this?

**sky.cactus** 11:55
```
0x01 || yParity || r || s || chainid || nonce || gasPrice || gasLimit || to || value || data
```
<@!425279588009246720> The last item here is variable length, which means it needs to have an offset, and that offset is from the beginning of the SSZ payload.


### 2020-11-18

**axic3354** 11:43
I know, but I took the liberty to depict each field as an SSZ field, and not as its encoded version.

**axic3354** 11:45
And I understand that the transport protocol can provide framing, what I have said is tools (such as a wallet) outside of the transport protocol today can validate that the transaction is not truncated without recovering and validating the signature. This will be only possible with recovering the signature after this change.

**axic3354** 11:45
I'm not arguing for or against that, just noticed that is the case 🙂

**sky.cactus** 11:51
Are there people who are receiving transactions over some protocol that doesn't give strong guarantees about completeness?

**sky.cactus** 11:51
Of such people, how many of them are not validating the data received?

**sky.cactus** 11:51
I think I see the point you are making, but I suspect that it probably doesn't matter.

**axic3354** 11:52
To clarify: I am really not making arguments against SSZ. This is just an observation.

**axic3354** 11:52
Not sure why things are always perceived as argumentation in this space 🤷‍♂️

**sky.cactus** 11:53
No need to argue against SSZ, I have already done it (see <#745077610685661265>).  😬


### 2020-12-04

**poojaranjan** 20:32
Cross posting from allcoredev channel

**poojaranjan** 20:32
> Happy to schedule a breakout room meeting for EIP-2718 discussion on Monday Dec 07, 2020 at 1500 UTC.

**poojaranjan** 20:34
👍 if this works or suggest alternate date/time


### 2020-12-05

**poojaranjan** 21:28
Breakout-room discussion #6 (EIP-2718 encoding option)

**poojaranjan** 21:28
Agenda: https://github.com/ethereum/pm/issues/231

**poojaranjan** 21:29
Calendar invite sent.


### 2020-12-07

**poojaranjan** 12:05
Breakout room meeting in ~ 3 hrs

**poojaranjan** 12:06
Join Zoom Meeting
https://us02web.zoom.us/j/81048524134?pwd=aG9rT2l4QmhrWkk5MjQrbWRaYjgydz09

Meeting ID: 810 4852 4134
Passcode: 675185

**poojaranjan** 14:29
Meeting in 30 mins. <@!301186049323958275> & <@!543900561460822016>  have added some comments,  so please refresh the agenda and take a look into the comment section.

**sky.cactus** 14:34
Any idea who will be attending besides me and Lightclient?

**0xraino** 14:34
🙋‍♂️

**0xraino** 14:36
I read what's up on the github, I'm confused why the RLP Envelope isn't higher than Opaque bytes in people's minds but generally in agreement about everything else.

**sky.cactus** 14:37
Because you cannot easily/reliably differentiate between legacy transactions and typed transactions.

**sky.cactus** 14:37
Which kind of defeats the purpose of typed transactions.  🙂

**draganrakita** 14:40
Will be there :)

**0xraino** 14:42
I think it'd still be the same thing it is now, just 1 level "deeper" in the RLP nesting. In our stream decoder we can ask if the next item is a list and switch on that. It does take up more space though so I'm not necessarily advocating for it as the top choice, was just confused about the ranking.

**sky.cactus** 14:42
Any chance someone from Geth and Nethermind will be there to get good representation from all of the major clients?

**sky.cactus** 14:43
A legacy transaction's nonce can be `1`, which would be the same as a 2718 transaction's first item.

**sky.cactus** 14:43
Also, a big part of 2718 was to avoid having to ensure that all transaction types are carefully constructed to not conflict with each other.

**sky.cactus** 14:44
And also to avoid having to do things like "if the transaction's second item is a list then do X, else to Y".

**sky.cactus** 14:44
We ideally want to be able to just switch on one consistent thing for all transaction types.

**0xraino** 14:44
Ahhh

**0xraino** 14:45
You're right.

**0xraino** 14:45
On the same page now

**poojaranjan** 15:03
is someone available form <@&688090867927482525> team for the meeting?

**sky.cactus** 15:04
<@&652918665943056397> participant would be great as well so we can come to consensus (hopefully).

**holiman** 15:06
sorry, on my way

**poojaranjan** 16:19
Decisions from today's meeting - https://github.com/ethereum/pm/issues/231#issuecomment-739998185


### 2020-12-08

**sky.cactus** 03:41
<@543900561460822016> What is `payload` in your RLP serialization example?  Is that just a placeholder for the signature?

**lightclient** 03:43
<@!301186049323958275> payload is the calldata, i omitted the signature for simplicity (updated the comment)

**sky.cactus** 03:43
`calldata` is two items above `payload`.

**sky.cactus** 03:45
`calldata` fielde should be `to` field I think.  With that change everything makes sense.

**sky.cactus** 03:46
`to` or `destination` or `recipient` or `target` depending on your naming choice.  🙂

**sky.cactus** 03:46
<@543900561460822016> ☝️

**lightclient** 03:50
ah yes, your right looks like i got those mixed up - i'll get them fixed thanks!


### 2021-01-11

**poojaranjan** 18:57
(Looks like I mixed up on the channel and posted it to the <#746566142700814426> instead of this channel). Reposting here to continue the thread in the correct channel.

**poojaranjan** 18:57
Following up on the breakout room for  EVM 384 & BLS discussion. my understanding from the ACD meeting is that we want to get answers to a few open questions:
 - Clients’ general thoughts on EVM 384 & BLS12-381 & BLS12-377 curves
- Readiness on individual proposals 
- Document concerns on
(a) the performance difference 
(b) Implementation/upgrade readiness
- Thoughts on monthly discussion on EVM 384, & BLS curve progress (frequency/week day/ time).

**poojaranjan** 18:57
The process of inclusion is a “process” topic that could be brainstormed in the EIPIP meetings first and then will bring to the core devs/breakout room meeting discussion.

**poojaranjan** 18:58
Thoughts on the call date/time for the first breakout room (EVM384 - BLS 12-381 & BLS12-377 curves) meeting?

**poojaranjan** 18:58
Friday, Jan 15 at 1600 UTC

**poojaranjan** 18:58
Monday, Jan 18 at 1600 UTC

**poojaranjan** 18:58
Other suggestions on date/time?

**poojaranjan** 18:59
cc: <@!381789485777682434> <@!425279588009246720> <@!619357961923330051> <@!682078300234973185> @M H Swende (holiman) <@456226577798135808> <@!552133098075193354> <@!414247794375655424> @James Hancock (madeoftin)  (Feel free to add more people interested in this meeting)

**shamatar** 19:01
Both time options are fine for me

**prestwich** 19:10
Friday is slightly preferable

**timbeiko** 22:05
Both work for me 👍


### 2021-01-12

**claberus** 13:09
<@429719902363058177>

**poojaranjan** 13:42
Looks like **Monday, Jan 18 at 1600 UTC** is fine with most of the people.  Created agenda - https://github.com/ethereum/pm/issues/239

**poojaranjan** 13:43
Feel free to add topics to be covered by leaving a comment. Thanks!

**poojaranjan** 13:45
Calendar invite will be sent out today, anyone new to the meeting if interested to be added in the calendar invite, please share your email with me.


### 2021-01-14

**odinfree** 21:03
What are dex aggregators? For dummies...

**timbeiko** 21:06
This is probably a better question for <#595721451651465227>, but in short, they are apps that look at various decentralized exchanges (DEXes) to find the best price for your trade across them.


### 2021-01-18

**poojaranjan** 03:54
Reminder: Breakout-room discussion #7 ( EVM 384 & BLS curves) in ~12 hrs.

**poojaranjan** 03:55
Zoom link to join the meeting will be shared (in this channel) before the meeting.

**poojaranjan** 14:58
(Meeting in 1 hr. )
Time: Jan 18, 2021 11:00 AM Eastern Time (US and Canada)

Join Zoom Meeting
https://us02web.zoom.us/j/87442517626?pwd=VWR3UVA2NFVNUnd4dWVheU9KT2VwUT09

Meeting ID: 874 4251 7626
Passcode: 838143

**poojaranjan** 14:59
Agenda: https://github.com/ethereum/pm/issues/239

**timbeiko** 17:07
Created <#800773302213279784> to discuss EVM384/BLS/etc.


### 2021-01-19

**poojaranjan** 00:39
Meeting summary - https://github.com/ethereum/pm/issues/239#issuecomment-762526910


### 2021-04-02

**atoulme** 05:58
Is there a channel to talk about eth1 networking? I got this PR out and would like to see if folks are interested to play with the idea further: https://github.com/apache/incubator-tuweni/pull/204


### 2021-04-05

**.fjl** 20:04
If there is a spec for it, you can submit it to ethereum/devp2p repo

**.fjl** 20:05
BTW, there is no need to restrict protocol names to three letters

**.fjl** 20:05
They can be up to 8 letters (we just decided that recently)


### 2021-07-22

**onassisxbt** 13:22
Anyone got an Etherscan API key?

**trent_vanepps** 18:26
please stop asking this in multiple channels.

**mariusvanderwijden** 19:14
<@!388751025789468672>

**mariusvanderwijden** 19:15
Well it's a reorg between the same block, so it should be impossible

**ryanleeschneider** 19:16
So for context <@!360491619402776577> our ropsten nodes are archive nodes so I'm trying to avoid syncing them from genesis if at all possible, so was hoping `debug.setHead` would be able to force a reorg to the new chain

**ryanleeschneider** 19:17
I'll see if adding a `--whitelist` entry for the new block 538 helps

**mariusvanderwijden** 19:17
It should be, if not than you need to wait until our chain overtakes the old chain

**mariusvanderwijden** 19:18
You could also connect to me directly, dming you my enode

**ryanleeschneider** 19:22
also trying again with `--whitelist=10679538=0x569dccc25294768c23249db843ef7156e8e7c6c94cb82cd84a833f9c3e1d72e5` to see if that helps

**ryanleeschneider** 19:29
^ ok between the whitelist option and adding you as a peer it seems to be on the new chain now 🎉 .  This was actually just a throwaway test node that was fast sycned I'll try again on a "real" archive node after I grab some lunch.  Thanks for helping out!

**ryanleeschneider** 19:32
<@!153017054545444864> luckily this node was fast synced but ages ago so it's basically been in full sync mode for several months, and most of our testnet user-facing nodes are archive nodes


### 2021-07-25

**30_50_feralhogs** 23:30
Hey guys. I'm trying to learn more about the topography of Ethereum nodes and its effect on transaction propagation (delays etc.) I've seen a number of papers claiming Ethereum is heavily clustered, e.g. https://dl.acm.org/doi/10.1145/3384943.3409418 :" There are a few critical nodes that have a significant impact on the robustness and vulnerability of the whole system". Does anyone have any resources around this? The motivating question is to "how to get a transaction to propagate as fast as possible".

**30_50_feralhogs** 23:31
For example, using a public Infura node, I routinely find my txs land on the chain 3-4 blocks after I issue them (not due to gas price).

**30_50_feralhogs** 23:32
Running a full local node, the delay is, of course, smaller - but it's still there.

**30_50_feralhogs** 23:32
and I suspect the reason is network topology, i.e. clustering


### 2021-08-11

**dylanmassoud** 15:41
Guys, naive question

**dylanmassoud** 15:41
Is there an upper cap on the number of ETH that can be burnt via EIP-1599?

**sky.cactus** 15:41
No hard cap, no.

**sky.cactus** 15:42
Also, <#692078615269212180>

**dylanmassoud** 15:42
Like where does the burning stop? Won't all the ETH get burnt then?

**dylanmassoud** 15:42
Or is the time taken for the same going to be close to infinite and hence it's okay?

**sky.cactus** 15:45
Basically, yes.


### 2021-08-12

**jonathan.geisler** 19:08
Is this where the EIP-1559 post-London breakout will be located tomorrow?


### 2021-08-21

**mariusvanderwijden** 14:45
<@!543900561460822016> I'm trying to sync a ropsten node, can you dm me your enode, I can't find peers

**mariusvanderwijden** 14:45
The block has been mined by geth, the extradata contains Ø
gethgo1.16.4linux

**mariusvanderwijden** 14:48
Ah nvm am syncing now

**mariusvanderwijden** 14:50
All blocks have been mined by the same miner, might be a rouge miner/ bugged mining code

**lightclient** 14:52
👍

**lightclient** 14:53
that's what i was also thinking

**mariusvanderwijden** 14:54
They mined >9000 other blocks on ropsten though, so they might not be running custom code after all?

**mariusvanderwijden** 14:55
Can you run a `debug.TraceBadBlockToFile` for me, my node needs some time to sync

**lightclient** 14:57
do i need to `debug.SetHead` back to around the bad blocks?

**lightclient** 14:57
i don't have the state to trace anymore unfortunately

**mariusvanderwijden** 14:57
I think you can use `reexec:10000` to create the state needed


### 2021-08-23

**lightclient** 04:06
It appears these two blocks 
```
10890195: "0xbdb1777ed9ae9baca47cae3c9fc695f55ec7aae7b5d395998987ce6f710649a5"
10890194: "0x4cbd8bf28f4b629cb5dd3b8bbb330301c2ad62351b0a45f85ba5aa08d25cee46"
```
were mined by different miners actually
```
0x7dcccd428ecab612293a52d635dfe3b5f58d19ca
0x1cffe205e97976bb9d1ec006f5222360a89353e0
```

**lightclient** 04:51
5 new blocks in about an hour

**lightclient** 05:12
struggling to stay awake tbh so gonna call it, seems like things are slowly progressing

**lightclient** 05:13
there were quite a few txs from the address that caused the bad blocks, but didn’t look to see if there were txs to it in surround blocks that may have gotten out of order


### 2021-09-05

**haseebsidhu_1234** 12:19
<@543900561460822016>


### 2021-12-06

**timbeiko** 17:09
My rough view of where 4488 is at after talking with different people:

1. The implementation _is_ somewhat simple: Geth and Nethermind seem to have had one done in <1 day. Obviously needs more for testing, but it's not a big change.

**timbeiko** 17:10
2. One concern is moving away from our aggressive "don't raise the gas limit because of state growth" stance to "add 4488 and deal with the history growth later". More charitable, we probably won't hit the history growth limits in 4488 that soon, but it's worth noting the shift in stance.

**timbeiko** 17:13
3. Another concern is the change to The Roadmap: not only did we agree to focus on The Merge for now, but that also implied not doing everything else that's in the queue, and now 4488 skips ahead.

**lightclient** 17:14
My understanding of the "don't raise the gas limit" argument was that it usually had more to do with the risk of txs that are super linear in validation time w.r.t. their gas cost? E.g. Broken Metre style attacks

**lightclient** 17:20
But also, we are now working towards a way of pruning historical data so I think it's fair to pursue more aggressively proposals which increase that historical data

**vorot93** 18:34
1. If we’re no longer concerned with disk requirements, then gas limit increase should go in first and foremost, because without it Ethereum is no longer viable for most use cases.
2. A lot of very good EIPs like EOF were shafted due to The Merge. Now we want to backtrack on the roadmap, all thanks to Twitter influencer hype. Very rational decision making, yes.


### 2021-12-07

**sky.cactus** 05:59
IMO 4488 should not be considered without a very strong commitment to something like 4444.  If it is, then I don't consider this kicking the can down the road anymore since arguably the hardest part of 4444 is the PR/political aspect of it, and if we can solve *that* portion prior to 4488 then I feel like we have *functionally* stopped the can kicking.

**0xraino** 07:41
I think this might even be overstating the political difficulty of 4444. PoS already relies on WS with similar trust infra 4444 would require.

**sky.cactus** 07:46
It isn't a problem with weak subjectivity.  It is an issue with data availability.

**sky.cactus** 07:47
We are dropping the network's internal guarantee of historic data availability.

**0xraino** 07:48
Ah, right

**0xraino** 07:51
But arguably, if you're relying on WS to even find the correct chain, you should be comfortable with a similar trust assumption to get access to history.

**sky.cactus** 08:15
Finding a source in your trust network to give you a 32-byte number is *way* easier than finding a source in your trust network to give you 300GB of data.

**0xraino** 08:18
Ok, maybe I'm missing something super obvious. Why can't you just find a checksum to trust and get the 300gb anywhere? (modulo griefing)

**sky.cactus** 08:26
We are removing the guarantee that *anywhere* will have those 300GB.

**sky.cactus** 08:27
Right now the gossip protocol asserts "this giant P2P network will save those 300GB replicated across all nodes".  4444 will change that to be "we guarantee that the proof of history is available, but it is up to you to find that 300GB of data elsewhere, and hope it is replicated enough that it can't disappear off the internet one day".

**vorot93** 08:55
Before the merge occurs, beacon chain is a glorified testnet for all intents and purposes

**vorot93** 08:56
So whatever guarantees it has today, applying them to execution layer is a separate political matter

**timbeiko** 16:27
I disagree with that last part, <@!329594653097721856>: the beacon chain has 37B$ securing it today, which is far more than the PoW "cost" securing the current chain. I think it's a bit disingenuous to claim that applying its guarantees to the current chain is a "political matter" when every team is already implementing it, the community unanimously supports this and it has been part of the Ethereum roadmap for >5 years.

**timbeiko** 16:28
To cause a finalized block to revert, you'd have to be willing to burn _at least_ 12B$, whereas a 51% attack on Ethereum right now seems to cost in the single digit millions per hour, as per: https://www.crypto51.app/

**vorot93** 17:14
Everything you wrote is correct, but misses the point. Beacon chain secures nothing that cannot be written into irregular state transition should a fuckup occur. Validator ETH only exists on paper since it’s pretty useless on its own anyway. By contrast, execution layer has all the dapps, ecosystem and network effects. Any major change in chain properties will affect all of these instantly.

**vorot93** 17:16
I am not saying that 4444 should not go in, I disagree with the specific line of reasoning why we should brush off potential political fallout

**timbeiko** 18:25
Yes, this is agree with. We definitely need to offer some viable solutions _before_ 4444 goes in and not just tell applications "sorry, history is gone, fine a backup" 👍


### 2021-12-08

**0xraino** 07:26
A group of us are working on that. I think there's the first 4444 call as soon as tomorrow.


### 2021-12-09

**sky.cactus** 11:15
~~Did I set my calendar incorrectly?  Is there not a post-merge MEV breakout meeting in ~2.75 hours?~~

**sky.cactus** 11:15
Ah, apparently it got rescheduled.

**lightclient** 13:58
EIP-4444 break out room starting now: https://github.com/ethereum/pm/issues/432#issuecomment-989000723

**sky.cactus** 14:31
Link?

**lightclient** 14:31
in the issue

**sky.cactus** 15:01
<@360491619402776577> Do you have more time to discuss further in #party-lounge?

**mariusvanderwijden** 15:02
Not really, my food is getting cold^^

**sky.cactus** 15:03
K.  At some point I would like to continue that debate.  At the moment I feel pretty strongly that a torrent solution is strictly superior in terms of reliability, decentralization, etc. than a solution built in to clients.  I would like you to convince me otherwise at some point.

**poojaranjan** 21:14
Recording : https://youtu.be/lkKXlVlFvZQ


### 2022-01-12

**poojaranjan** 03:22
Breakout meeting #18: EIP-4444: Bound Historical Data in Execution Clients (2)
https://youtu.be/Kv2gbgBzQzg


### 2022-08-29

**arnetheduck** 13:15
related: https://ethresear.ch/t/era-archival-files-for-block-and-consensus-data/13526


### 2023-09-06

**smartprogrammer** 13:47
Execution Layer P2P Breakout 3 summary here:
https://github.com/ethereum/pm/issues/858#issuecomment-1708403774
Appreciating any comments on the Draft EIP:
https://hackmd.io/@smartprogrammer/rkqC8y42n

**.fjl** 15:01
Sorry for missing the call!


### 2023-10-04

**smartprogrammer** 13:08
Execution Layer P2P breakout 4 cancelled. No attendance and no agenda. Will try to coordinate something for nwxt one

**smartprogrammer** 13:08
Cc <@194432762315407360>

**lightclient** 13:12
opened agenda for next call https://github.com/ethereum/pm/issues/883

**.fjl** 13:15
Sorry I have an emergency in my home right now and cannot resppnd

**.fjl** 13:16
But I do have some agenda items for next call


### 2023-11-28

**lightclient** 13:54
call 6 tomorrow https://github.com/ethereum/pm/issues/915


### 2023-11-29

**smartprogrammer** 14:45
Breakout meeting notes here:
https://github.com/ethereum/pm/issues/915#issuecomment-1832032520


### 2024-01-23

**smartprogrammer** 21:23
Hey <@194432762315407360> and <@543900561460822016> ,
Should we cancel this week's Exectuion layer p2p breakout? Any agenda?
Also shall we change its usual time since it conflicts with RollCsll now?


### 2024-01-24

**.fjl** 13:50
I'm happy to cancel today's P2P call!


### 2024-08-06

**lightclient** 16:37
p2p call tomorrow - is there anything that ppl want to discuss or should we cancel?

**lightclient** 16:38
cc <@194432762315407360>  <@226589605816696832>

**smartprogrammer** 17:06
Nothing from side.


### 2024-12-09

**matthewkeil** 09:56
<@642887713246150666> I was wondering if you could help add a zoom link to the FOCIL breakout room on Friday.
https://github.com/ethereum/pm/issues/1210

**poojaranjan** 12:24
Added to pm Issue, & Protocol Calendar

**matthewkeil** 12:25
Thank you soo much!

**poojaranjan** 12:25
I'll upload the recording to EF YouTube after the meeting.


### 2025-01-31

**libertariansalvation** 13:50
TradingView Premium | FREE | Available version 2.9 for Windows | 1.1 for macOS: https://www.reddit.com/r/Cracked_Software_Hub/comments/1fo875c/tradingview_premium_cracked_version_available_for/


### 2026-04-02

**eminaty** 20:52
Hi

**eminaty** 20:52
No one here


### 2026-05-04

**vortix45** 05:35
Hello everyone

**nixo.eth** 06:59
this channel hasn't been used in ~17 months. if no one has any objections, will archive in ~48 hours

