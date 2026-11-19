# #key-management

Eth R&D Discord, category: Consensus Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2020-06-11

**djrtwo** 15:39
some notes from the eth2 call today : https://hackmd.io/@benjaminion/SkfYVnJ68#Validator-key-hygiene

**djrtwo** 15:39
Plan is to continue discussion here and on EIPs and to schedule a call for nextweek

**djrtwo** 15:40
make sure to share any recommendations that come out of client audits

**ethzed** 23:04
One relevant thing that came up in our external review is to consider using `aragon2id` for the key derivation function (EIP-2535). This EIP currently specifies two KDFs, `PBKDF2` and `scrypt`. 

- `PBKDF2` computations require very little RAM, making it potentially vulnerable to bruteforce attacks with GPUs.
- `scrypt` is a better alternative, but as mentioned by Carl I think, it takes large amounts of memory (and the data-dependent memory accesses might make it vulnerable to side-channel attacks).

`Argon2` won the 2015 password hashing competition. I know <@!361447803194441738> had planned to commenting on the relevant EIP with this finding, but thought I'd mention it here too 🙂

**paulhauner** 23:08
FYI we have a short blurb on key management here:

https://lighthouse-book.sigmaprime.io/key-managment.html

**paulhauner** 23:22
Something that I've noticed during converstations is ambiguity around the term "wallet":

I tend to use wallet to refer to an EIP-2386 "walletstore", which is just a single JSON file that contains (a) an encrypted seed and (b) a nonce (`nextaccount`) that allow for churning out validators incrementally as per EIP-2334 (Deterministic Account Hierarchy)

I've noticed "wallet" also being used to refer to an ethdo concept of a "wallet", which (I think) is a directory which contains an EIP-2386 walletstore and zero or more EIP-2335 keystores (and an index).

**paulhauner** 23:31
I think this naming system could be improved. We have a "keystore" which holds "keys" but the "walletstore" doesn't hold "wallets", its the other way around.

**paulhauner** 23:32
Regardless, I think a VC that wants to sign consensus messages needs not be concerned with either concept of a "wallet". It just has `n` keystores loaded from some arbitrary directory structure.


### 2020-06-12

**jgm** 07:09
> Regardless, I think a VC that wants to sign consensus messages needs not be concerned with either concept of a "wallet". It just has `n` keystores loaded from some arbitrary directory structure.
<@!361447803194441738> True in general, exept for the bit where it has to find the keystores.  Which is where a bunch of hte standards come in to play.

**jgm** 07:09
I always thought of keystore as "store of information about a key", and walletstore as "store of information about a wallet".

**jgm** 07:10
A wallet is a combination of data (keystores) and metadata (walletstore, at a minimum), designed to be relatively easy to access as a group.

**jgm** 07:14
I note that there has been some discussion about if wallets are needed at all: _please_ don't throw this concept away.  Eth1 went with the single directory/location approach, and it's a right pain to manage anything at scale.  It also forces strange compromises, such as hardware and software keys showing up in the same namespace without any real understanding of which is which (unless you look at paths, which is not fun for a non-technical user).

Wallets are really useful for separation.  They can separate by function (withdrawal accounts Vs. validators), generation (hierarchical deterministic Vs. non-deterministic), storage (hardware Vs. software), security level (encrypted keystores Vs. plaintext keystores) _etc._  They're basically namespacing for accounts, which matters already with withdrawal and validator keys and will matter more as time goes on.

**paulhauner** 09:57
As far as I see it, wallets fall under the description of "arbitrary directory structure" which contains keystores. What I'm opposed to is importing a EIP-2386 walletstore into a validator client for the purpose of signing consensus messages.

**jgm** 10:03
Yeah, I agree that importing the walletstore itself wouldn't be of any use to a validator

**jgm** 10:05
(although if we start using names of wallets more than the brute force "all wallets" style we may need to load it in to decide if we want to load in the accounts under the wallet or not; but in that situation it's more for reference on startup and can be discarded as soon as it's read.  And either way, no reason to ever require the wallet passphrase or expose the seed)

**paulhauner** 10:10
I'm also a little concerned about a setup that says "use keys 0..n from some wallet" instead of "use some wallet" since it becomes very easy to run the same validator twice. For example, `my-client --wallet my-wallet --keys 0..5` and `my-client --wallet --1..5` is the difference between getting slashed or not

**jgm** 10:17
This is true.  For me, this is another use of wallets.  You can have one wallet for Validator group 1, another for Validator group 2, etc.  That way you can choose at a high level which keys to run for different validators but have a clear differentiation (and if we want to avoid slip-ups due to the groups could be 'Red', 'Green', _etc_, although that's more a best practice than a standard)

**paulhauner** 10:20
yeah i agree, but i would also say that "a directory with keystores in it" has all those properties too

**paulhauner** 10:21
and that forcing keystores to live inside one directory alongside the eip-2386 walletstore that generated them only limits flexibility

**jgm** 10:23
> yeah i agree, but i would also say that "a directory with keystores in it" has all those properties too
<@!361447803194441738> Are you suggesting multiple directories, one per wallet, or one directory with lots of wallets?

**paulhauner** 10:24
What I would suggest is something like this:

```
└── validators
    ├── 0x8ff4951522ca67f850ebaca5b1b0b9fdfadb6d14898ecb92250b6897e3a877deac76017e6b0bf77c9c6eaabc931b046a
    │   └── voting-keystore.json
    └── 0xb4c8949cc2fb16768377e0772ebc10bd29d2888c5cd0781eaf28699ee11c1cd618a0d2c5abcd1a8d06258eef019ed782
        ├── .lock
        ├── voting-keystore.json
        └── withdrawal-keystore.json
```

**paulhauner** 10:25
no wallets, just directories with keystores in them

**paulhauner** 10:25
you could have all the keystores in a single flat directory if you want

**paulhauner** 10:25
In my example, `x8ff..` and `0xb4c..` are voting pubkeys

**jgm** 10:26
So that looks pretty similar to having a directory for each wallet, except you have an implicit wallet with single keystore per wallet

**jgm** 10:27
One reason to have wallets is to allow for logical grouping; if you had two groups of validators (red and blue), how would that look in your example?

**paulhauner** 10:28
The grouping doesn't work here. I'm not really suggesting this as a standard.

**paulhauner** 10:28
Perhaps we can just have the standard that theres some "base directory" then you do a full tree traversal and import any keystore you find

**paulhauner** 10:29
So you could have:

```
- blue
  - keystore_1.json
  - keystore_2.json
- red
  - keystore_apples.json
  - keystore_purple.json
```

**paulhauner** 10:29
But there's no "wallet". There's just keystores in a directory.

**paulhauner** 10:31
I would suggest we implement locking to prevent concurrent access. So perhaps we lock by creating `.keystore_purple.json.lock`.

**jgm** 10:34
Again, that feels pretty similar to having wallets in the way that I propose.  The only real differences are that each directory has a file with some wallet metadata, and that file/directory names are UUIDs (to avoid any oddness with filesystem interop, as well as to avoid leaking data where people don't want to).

**jgm** 10:35
Aboslutely agree on having locks; it's something that I wanted to add to the layout EIP (whose number I forget, one sec)

**paulhauner** 10:35
Is the "wallet metadata" an EIP-2386 walletstore?

**jgm** 10:35
Yes

**jgm** 10:36
(the layout EIP is at https://github.com/ethereum/EIPs/pull/2680)

**paulhauner** 10:36
But how do you split validators when you have a HD walletstore?

**paulhauner** 10:36
I argue that the method of generating the keystores is irrelevant to the validator client

**jgm** 10:38
> I argue that the method of generating the keystores is irrelevant to the validator client
<@!361447803194441738> Up to a point, although having the metadata provides flexibility.  For example, a validator may choose to generate accounts on the fly from an HD seed rather than read in individual files.

**paulhauner** 10:39
But generating them on the fly from a HD seed prevents splitting validators between clients

**jgm** 10:39
> But how do you split validators when you have a HD walletstore?
<@!361447803194441738> You could split using account specifiers, but more likely you'd have different wallets for different purposes so they'd have their own seeds

**paulhauner** 10:40
But I don't think it's reasonable to lock-in your validator->validator-client key distribution at key generation time

**protolambda** 10:40
Also consider that *requiring* metadata makes importing keystores from other places, that have a different wallet system, much more difficult to get right

**jgm** 10:41
I don't think you are locking in, if your validator can read from multiple wallets

**jgm** 10:41
> Also consider that *requiring* metadata makes importing keystores from other places, that have a different wallet system, much more difficult to get right
<@!203220829473996800> not if you have a standard for that metadata

**paulhauner** 10:42
> I don't think you are locking in, if your validator can read from multiple wallets
<@!144468805697929216> but it's completely reasonable for these to be on different computers

**protolambda** 10:43
> <@!203220829473996800> not if you have a standard for that metadata
I don't think the goal is to have more things to standardize. We just need a minimal and secure way to reach our goals, preferably something so minimal it does not require extensive standardization.

**jgm** 10:43
> <@!144468805697929216> but it's completely reasonable for these to be on different computers
<@!361447803194441738> so we're back to account specifiers?  Not sure exactly what this would look like.

**paulhauner** 10:43
I think the "keystores in a directory" approach is fully compatible with the "wallet with metadata" approach, but not vice-versa

**paulhauner** 10:44
The "wallet with metadata" has clear downsides (i.e., it stops making sense if you want to split a HD wallet across two computers)

**paulhauner** 10:44
I don't think the "wallet with metadata" is a good idea for a global standard, since it's an opinionation on the general case with clear downsides.

**paulhauner** 10:45
I'm not saying the "wallet with metadata" shouldnt exist

**paulhauner** 10:45
I'm just saying it shouldn't be required.

**jgm** 10:50
I'd argue that the additional information in the wallet metadata is going to be really important later on, as we expand our definition of what an account looks like.  For example, let's consider how to handle hardware wallets on a validator (assuming that a hardware wallet could be built to work with eth2 validators).  You need, at a minimum, to know what the wallet is and how to talk to it.  If we want wallets to be portable between clients then we need some sort of standard where that data can live.  So wallet-level metadata is useful.

**jgm** 10:51
As for being able to split HD keys between servers: how would you keep track of the index of the next key to generate?  Where would this value be stored?

**paulhauner** 10:52
> As for being able to split HD keys between servers: how would you keep track of the index of the next key to generate?  Where would this value be stored?
<@!144468805697929216> This is my point, you can't duplicate a HD wallet. What you *can* do is maintain a single server that generates keystores and then distribute them arbtirarily across validator servers.

**paulhauner** 10:53
> I'd argue that the additional information in the wallet metadata is going to be really important later on, as we expand our definition of what an account looks like.  For example, let's consider how to handle hardware wallets on a validator (assuming that a hardware wallet could be built to work with eth2 validators).  You need, at a minimum, to know what the wallet is and how to talk to it.  If we want wallets to be portable between clients then we need some sort of standard where that data can live.  So wallet-level metadata is useful.
<@!144468805697929216> I don't see how a hardware device won't just be "a hardware thing with keys on it". Having "directories with keystores in them" doesnt clash with having "a hardware thing with keys on it".

**jgm** 10:55
> <@!144468805697929216> This is my point, you can't duplicate a HD wallet. What you *can* do is maintain a single server that generates keystores and then distribute them arbtirarily across validator servers.
<@!361447803194441738> the question still stands: where is the index stored?

**paulhauner** 10:55
> <@!361447803194441738> the question still stands: where is the index stored?
<@!144468805697929216> It's stored in the EIP-2386 walletstore

**paulhauner** 10:55
`nextaccount`

**protolambda** 10:56
From a more practical view: *experimental testnet not-production* version of mass validator key distribution here; https://github.com/protolambda/eth2-val-tools
Deploying thousands of validators to different clients for a testnet with tooling is possible, but far from ideal. Being able to reduce it to distributing files and secrets would be much better and easier to get right in a secure way. Metadata adds additional logic to all this that can break and cause incompatibilities.
The metadata to link a hardware device is a good idea, but I think it still shouldn't be a requirement to always have meta data.

**jgm** 11:01
> <@!144468805697929216> It's stored in the EIP-2386 walletstore
<@!361447803194441738> Okay so we agree that we need metadata somewhere.

Regarding distributing accounts to other servers: if "distribution server" has the wallet with th eHD seed on it and generates a bunch of accounts from that, then those accounts want to be distributed to other servers, there's nothing to stop new wallets being created and those files copied over.  But again metadata comes in to play: having information about where the accounts come from would be a sensible thing to do in that "fragment" wallet.

Yes, metadata is a bit more work but it gives useful information to end users as a result.  Throwing around 96-character hex strings isn't a useful way to go for most users.

**paulhauner** 11:02
Is the metadata a copy of the EIP-2386 wallet?

**jgm** 11:03
Could be; depends if you want to throw the seed around or not.  Theoretically it's protected by the passphrase, and if we trust the crypto then we could.  Maybe we want another field in there stating "this is a fragment; don't create new keys here".

**paulhauner** 11:03
The problem with duplicating the EIP-2386 walletstore is that you no longer have a single source of truth for `nextaccount` and you risk creating duplicate keys.

**paulhauner** 11:04
If you want to add metadata I would suggest adding a "name" or "desc" field to the EIP-2335 keystore

**jgm** 11:04
(Carl said he was going to put name in to 2335; yes please)

**paulhauner** 11:05
Well, if we have that field on EIP-2335 then I feel like we have everything we need

**paulhauner** 11:05
I think tagging each keystore is more powerful than just adding a file alongside it

**jgm** 11:06
There's still questions for protection of user information (i.e. not exposing account names/keys in file names) and the like.

**jgm** 11:06
(And apologies but going AFK for 20 minutes or so)

**paulhauner** 11:06
> There's still questions for protection of user information (i.e. not exposing account names/keys in file names) and the like.
<@!144468805697929216> Is this not also present in your "wallet with metadata" approach?

**jgm** 11:31
> <@!144468805697929216> Is this not also present in your "wallet with metadata" approach?
<@!361447803194441738> Sure, which is one of the reasons why it's there.

Rather than go back and forth like this (I know it's late over there) I'll put together a doc over the weekend that starts from the use cases and goes forward to the current solution.  We can then go through them and either get rid of particular use cases if we don't think they apply, or challenge the solution if there is a better one, or whatever.  Does that sound like a decent way to proceed?

**paulhauner** 11:36
<@144468805697929216> sounds good 👍🏻 thanks for the time zone consideration 🙂

**arnetheduck** 13:21
<@!203220829473996800> fwiw, we landed keystore support in nimbus just now: https://github.com/status-im/nim-beacon-chain/pull/1093 - hopefully it's useful enough for the testnet production as well

**protolambda** 13:31
Nice, I'll try that some time 🙂

**carlbeek** 14:43
On the 2335 KDF: I too prefer Argon2 and scrypt over PBKDF2, bcrypt, etc. My fear with argon2 is the number of implementations, language support seems limited often needing a library written by untrusted source. I then wanted to just support scrypt, but I did a [twitter poll](https://twitter.com/CarlBeek/status/1169156867693719553), and PBKDF2 got the most votes by a fair margin. I also learnt my lesson on twitter polls. :/

IMO supporting multiple KDFs unnecessarily increases the complexity, so if we are going to make changes here, I'd like to reduce the number of options.


### 2020-06-13

**mratsim** 08:47
Relevant discussion? https://github.com/cfrg/draft-irtf-cfrg-bls-signature/issues/10#issuecomment-521757301

**mratsim** 08:48
> decided that the complexity of supporting multiple hash-based KDFs far outweighed any potential benefit

**mratsim** 08:48
so let's use one derivation function?


### 2020-06-15

**carlbeek** 09:59
As discussed on the last Eth2 call, we are going to have a Key Management call for all the appropriate discussions. I have scheduled it for Thursday. https://github.com/ethereum/eth2.0-pm/issues/161

**carlbeek** 12:47
I've sent some invites out for this meeting. If I missed you, or you'd like to join, drop me a message


### 2020-06-16

**paulhauner** 01:39
Here's my thoughts on loading validator keys into a validator client (from filesystem). It's not quite how lighthouse does it, writing this doc lead me to make some changes. Looking to encourage collab, not necessarily define standards.

There's three docs (all accessible via the linked doc):

- Overview (linked)
- Simple structure: only concerned with voting keys.
- Extended structure: extension to simple that's also concerned with withdrawal keys and eth1 deposits.

https://notes.ethereum.org/r6UL8XeuSfaewZwS8wzGig?view

**jgm** 06:24
<@!361447803194441738> you beat me to a doc.  I'll see if I can put extended comments in yours.

**jgm** 06:42
hackmd isn't desparately comment-friendly: any comment on a list point goes to the entire list; sorry.  I'll put numbers against the comments in future to try to avoid confusion.

**jgm** 06:44
In general, I think we're pretty close in terms of a usable system.  It feels like the biggest differences stem from you seeming to have much more faith in users' ability to manage their system than I do.

**paulhauner** 06:47
> It feels like the biggest differences stem from you seeming to have much more faith in users' ability to manage their system than I do.
I'm not sure about that.. Which part are you referring to specifically?

**paulhauner** 06:48
It's also worth noting that I'm not actually defining a concrete key management system here, I'm just trying to establish some basics that can allow for multiple different systems.

**paulhauner** 06:50
Lighthouse is going to have to apply it's own opinions to the keys it generates and I imagine other clients will too. For example, we're going to be doing key generation through a GUI front-end and that's going to need to have a rather particular layout in order for it to be user friendly.

**jgm** 07:12
Talk of moving keys around, for example, suggest a user with the ability to do so.

**sky.cactus** 07:14
Is this channel for discussion on how validators will manage their keys on a validating server without putting all of their funds at risk?

**jgm** 07:15
Tying voting keystores down with their filename, too, feels like a case of overloading metadata.  If a user wants to stop validating with a given key it will need to rename the file.  That seems more risky than having a separate list.

**jgm** 07:16
<@!301186049323958275> I don't thik that was it's purpose, but if we don't have a slashing-protection channel this is closer than anything else (and it's a good topic!)

**paulhauner** 07:18
> 
> Tying voting keystores down with their filename, too, feels like a case of overloading metadata.  If a user wants to stop validating with a given key it will need to rename the file.  That seems more risky than having a separate list.
> <@!144468805697929216> They don't necessarily have to rename/remove the file. We'll have a start/stop API and you can always add an `--exclude` flag on top of this system.

**paulhauner** 07:18
It just doesn't mandate an `--include` flag

**jgm** 07:18
Surely `--include` is safe rthan `--exclude`, when we're talking about validating

**paulhauner** 07:19
Depends, forgetting to `--include` means you get penalized.

**paulhauner** 07:19
There's already some protection against duplicate signing via lockfiles

**paulhauner** 07:20
Anyway, with this system you can have `--include` too

**jgm** 07:20
And forgetting `--exclude` means you may get slashed.  I know which I'd prefer.

Although I agree that the lockfiles provide some protection they aren't foolproof.  And if we're going for safety first (and why not?) `--include` is the safer of the two options.

**paulhauner** 07:21
I don't see any reason why you can't have an `--include`

**jgm** 07:22
Sure, but it isn't in the doc (nor is `--exclude`, as far as I can see).  I think we're back to trying to work out which bits should form a standard, and which bits are implementation-specific.

**paulhauner** 07:24
Correct, `--include` and `--exclude` aren't in the docs.

**jgm** 07:24
The standard and implementation do, of course, inform each other which is where it's all a bit mixed up.

**paulhauner** 07:26
I was trying to convey at the start of the doc and when I shared it that I'm not trying to define a complete standard here

**paulhauner** 07:29
If you want to try and define a rigid system for all validators to ahere to, then go ahead. Now you have a bunch of input from me.

**paulhauner** 07:30
Personally, I'm not convinced that going to the effort of defining a rigid standard complete with CLI flags and all is likely enough to get traction that it's worth the time. But I could indeed be wrong.

**jgm** 07:30
No, I agree that we don't need everything to be the same.

**jgm** 07:30
It's more of a case of considering the bits at the bottom that, if they are the same, make all our lives easier.

**paulhauner** 07:32
Indeed, glad we agree on something lol

**jgm** 07:32
I think we agree on most things, to be fair!

**paulhauner** 07:33
So I would guess you're saying that you think `--include` and `--exclude` are "bottom bits"?

**paulhauner** 07:33
Which is fair, I'm thinking about this now

**jgm** 07:34
It's more that having implicit inclusion/exclusion based on filenames (as well as filters) feels more dangerous

**jgm** 07:36
(On a separate level, I wonder about tying keys to purposes.  It's hard to know at the point where each key _does_ have a single purpose, but feels proscriptive overall.  But let's not go there now, we already have enough to think about 😆)

**paulhauner** 07:37
> It's more that having implicit inclusion/exclusion based on filenames (as well as filters) feels more dangerous
<@!144468805697929216> What's the way around this? Just have a `validators.config` file that has a list of validator keypairs in it?

**paulhauner** 07:39
*validator keypair paths

**jgm** 07:40
Yeah; it could be implementation-dependent but some sort of "use these keys" directive seems like a good idea, and leads to more abstraction options.

**paulhauner** 07:40
hmm.. that is pretty appealing

**jgm** 07:41
So the "fetching keys" process becomes more of an "open everything, see if it matches something in the list, if so use it".

**jgm** 07:41
(that was an awesomely generic process, I note)

**paulhauner** 07:43
I'm coming around to `validators.config`.. let me have a think about it

**paulhauner** 07:45
It does have a downside from a wide-scale distribution sense that it requires moving files *and* modifying a file.

**paulhauner** 07:45
but that can be helped with tooling

**jgm** 07:50
(Probably also out of scope for this discussion, but may be worth considering a "where" as well as a "what".  For example, my servers are currently running with "remote" as the "where" and use the "what" piece to know which (public) keys to fetch from the remote server.)

**zahary.** 08:19
FWIW, our keystore management is currently quite close to <@!361447803194441738>'s proposal. One key operation that needs additional metadata in my opinion is deriving a new keystore (and respectively creating a new deposit) from your existing master key (mnemonic).  Surely, this is what the walletstore standard is about, but I feel it's pretty important part of the user experience and a more integrated standard is beneficial

**zahary.** 08:47
But I also think that the wallet metadata around keystores can be quite thin and perhaps this is what motivates Paul's proposal - the `nextaccount` property is the only crucial piece you need in order to derive new keys.

I'm also not sure that managing all these entities as files is something that will prove to be popular in the long term. Even in the initial implementation, I've wanted to have a bit more transactional semantics for most command-line operations and storing everything in our Sqlite database seemed quite attractive. When you run multiple validator clients on multiple machines, you would quite likely want to have some kind of coordination service that ensures your configuration is not wrong (again, suggesting an approach based on a database)

**jgm** 08:48
walletstore is adding metadata, primarily the seed and secondarily a name.  Paul mentioned (and I agree with him) that a minimal system should provide details about how to access keys rather than defining a general-purpose key management system.  I'm all for people following EIP-2386 and use the data in it to create keys, but we're going to need to create individual focused EIPs to do this rather than try to create a single overarching standard.

**jgm** 08:51
Storage of keys is really interesting.  Ultimately we have lots of different ways of doing so (local, remote, database, hardware, software) and they all kind-of overlap.  This goes back to my "where" comment a little way back: being able to say to a validator client "I'm storing my keys in a directory/in a database/on a remote server/in hardware" and giving some indication of how to access the data is really important, but each of those "where"s is probably a separate EIP rather than a single standard (as each "where" has its own pros and cons, and there is no obvious single best approach)

**paulhauner** 08:53
Yeah, I'm coming around to the config file. I might write it out and see how it pans out.

**paulhauner** 08:54
Maybe if all we agree on is that you can import/export keys as EIP-2335 then we've got somewhere 😅

**jgm** 09:01
EIP-2335 is, ultimately, the only thing that *matters*.  All the rest is useful, makes life easier and the like but clients can scrape by with doing their own naming, finding, filtering _etc._  Decoding it when we find it though, that does need to be standard for us to stand a chance.

**zahary.** 09:03
So, <@!361447803194441738>, how is Lighthouse roughly going to handle restoring a number of keystores on a new machine and creating a new deposit from an existing mnemonic?

**paulhauner** 23:51
> So, <@!361447803194441738>, how is Lighthouse roughly going to handle restoring a number of keystores on a new machine and creating a new deposit from an existing mnemonic?
<@!553610810652622860> If we have a mnemonic we can generate an EIP-2386 wallet, from which we can generate EIP-2335 keystores. Once we're at that point it's pretty much the same as when generating new keys (except we have to give lots of warnings that you might be re-creating a validator that already exists).


### 2020-06-18

**carlbeek** 08:45
> As discussed on the last Eth2 call, we are going to have a Key Management call for all the appropriate discussions. I have scheduled it for Thursday. https://github.com/ethereum/eth2.0-pm/issues/161
<@!550420431744794624> 

Reminder call in 5h 15 mins time

**mratsim** 13:55
Is it in the usual zoom room?

**carlbeek** 13:55
New room, same password Meeting ID: 912 7732 2764

**jgm** 17:38
Good call today.  One thing I think we didn't get to was the KDF on EIP-2335.  My opinion is that if we want only one then we should go with PBKDF2 as it has widespread support (and a lot of people will already have implemented it as part of their EIP-2335 work to date).  If we want to stick with multiple options someone should check out the availability of argon2 code to see if it's feasible to use across all the platforms we need to support.  If so, I'd be fine with either adding it to the list or replacing scrypt with it.

I'm ambivalent on the question of one or multiple KDFs.  If pushed I'd come down on the side of a single KDF for simplicity's sake, but I don't have any strong preference.


### 2020-06-19

**paulhauner** 00:29
Our security review claims scrypt to be "a much stronger choice than PBKDF2", for what it's worth.

**paulhauner** 00:30
(Also, apologies for the scattered thoughts last night; I'm a morning person and I'm generally running on empty by the time it comes to midnight)

**ralexstokes** 00:36
you seemed perfectly coherent to me

**paulhauner** 00:45
I also wouldn't mind replacing scrypt with argon, as <@!144468805697929216> mentioned. Seems that PBKDF2 is the "crowd favourite" that's not necessarily technically superior whilst scrypt is the opposite. Having two hashers gives *a choice*, which is nice I guess. Perhaps having more would start to feel messy. Two's company, three's a crowd? Also fairly ambivalent here. And #notacrytpographer.

It seems like there's a decent argon2 Rust library, but I don't see security reviews and can't vouch for it. The current favourite Rust crypto implementations (`RustCrypto`) wants to merge it into their org, so that's a plus.

**sky.cactus** 02:03
Giving multiple crypto options means that anyone who wants to process a thing now needs to *correctly* implement multiple crypto functions.  The more crypto one has to implement and use correctly, the more opportunity for one of them having a bug.

**sky.cactus** 02:04
This isn't to say "never do it", just that the advantage has to be worth it.

**carlbeek** 07:11
> Our security review claims scrypt to be "a much stronger choice than PBKDF2", for what it's worth.
<@!361447803194441738> 

PBKDF2 is not memory hardened so ASICs make it very speedup-able. Because EIP2335 uses SHA256 as the internal hash for PBKDF2, there are lost of ASICS fit for purpose too.

scrypt is memory hardened so ASICs (and GPUs) are much less useful. Thanks to Litecoin, there are scrypt ASICs, but their speed up is not several orders of magintude over GPU or even CPUs

**paulhauner** 07:12
> scrypt ASICs
I used to own one of these!

**paulhauner** 07:13
Send me your keystores for Paul's Free Backup Service 😛

**carlbeek** 07:14
We can team up. I'll place an auto-upload function in the Launchpad so users will seamlessly have their keys hosted on Paul's Free Backup Service (tm) 😛

**paulhauner** 07:16
> We can team up. I'll place an auto-upload function in the Launchpad so users will seamlessly have their keys hosted on Paul's Free Backup Service (tm) 😛
<@!550420431744794624> Sounds like we have a standard in the works!

**carlbeek** 07:26
Regarding Argon2, there seem to be reasonable implementations/bindings in Rust, Go, JS, and Python. Java looks to be the one language where I'd be a little concerned about the quality of the bindings. That said, I am not familiar enough with the Java ecosystem to make a good judgement.

**carlbeek** 07:31
The one downside of dropping PBKDF2 support is scrypt & Argon2 probably won't run on hardware wallets for key exporting (if that ever becomes a supported feature) due to the memory requirements. That said, PBKDF2 would probably take forever too due to the number of rounds required to make it secure anyway

**carlbeek** 15:07
I made some fairly major breaking changes to EIP 2333. Most notably, HKDF_mod_r is BLS v2 KeyGen compliant. Additionally, a few areas were clarified and the tests were updated. The full diff can be seen here: https://github.com/ethereum/EIPs/compare/50c86e1..bf62883

**prestonvanloon** 19:30
<@!550420431744794624> or anyone. Have we already talked about eip-2334 and the potential desire for withdrawal keys and signing keys to remain entirely separate? 2334 requires that signing keys be a child of the withdrawal key which would mean that users most engage with their withdrawal key any time they want to derive a new signing key.

```
Validator keys
Each Eth2 validator has two keys, one for withdrawals and transfers (called the withdrawal key), and the other for performing their duties as a validator (henceforth referred to as the signing key).

The path for withdrawal keys is m/12381/3600/i/0 where i indicates the ith set of validator keys.

The path for the signing key is m/12381/3600/i/0/0 where again, i indicates the ith set of validator keys. Another way of phrasing this is that the signing key is the 0th child of the associated withdrawal key for that validator.
```

**ralexstokes** 20:38
we discussed it some on the key mgmt call yesterday

**ralexstokes** 20:38
just so i follow, the concern is that you'll need to instantiate your withdrawal key to get any key in the sub-tree and we would rather do this as little as possible to minimize risk of leakage?

**ralexstokes** 20:39
a counter question: why would you want a "subkey" of a given withdrawal key (beyond one signing key)

**ralexstokes** 20:40
given that users of this scheme will have secured the root secret, it doesn't seem to add a lot of overhead to manage N withdrawal keys (producing N signing keys as needed) rather than mapping 1 withdrawal : N signing keys

**ralexstokes** 20:49
if i'm right about the concern then it seems like we just want to separate which subtrees we are using in the root tree as much as possible which should be straightforward to do given the constraints on `m/12381/3600`

**jgm** 21:21
> given that users of this scheme will have secured the root secret, it doesn't seem to add a lot of overhead to manage N withdrawal keys (producing N signing keys as needed) rather than mapping 1 withdrawal : N signing keys
<@!539495253418180618> My point was that the assumption that the withdrawal key and signing key come from the same root is not necessarily a valid one.  But I believe we ended up with the idea of making this a suggested practice if the user wanted it, which would allow programmatic linking of withdrawal and signing key if the user so desired but not make it mandatory


### 2020-06-21

**paulhauner** 23:52
> I made some fairly major breaking changes to EIP 2333. Most notably, HKDF_mod_r is BLS v2 KeyGen compliant. Additionally, a few areas were clarified and the tests were updated. The full diff can be seen here: https://github.com/ethereum/EIPs/compare/50c86e1..bf62883
It might be worth agreeing if we're going to use this update in Altona or not. If we don't, EIP-2335 will be different across clients. It's not relevant to consensus, however it might be annoying for some users and perhaps cause dramas if we need to move keys fro client_a to client_b if client_a has a finality-stopping bug.


### 2020-06-25

**carlbeek** 09:55
> mean that users most engage with their withdrawal key any time they want to derive a new signing key.
This is not the case. Validators generate a new withdrawal key for every validator so they don't have to engage with their old withdrawal keys when making a new deposit.

> It might be worth agreeing if we're going to use this update in Altona.
This seems very wise. Given the timeframe, I'd prefer not to push these updates for use in Altona to ensure client teams focus on other deployment problems.

I made some further changes to the EIPs last night:
* EIP2334 Paths: clarifies that if it is not possible to derive the signing & withdrawal keys using the path specified, then that is ok.
* EIP2335 Keystores: Support for unicode passwords & description field (both backwards compatible changes)

**raulj** 22:55
Hey guys, here is the validator accounts management proposal from Prysmatic Labs: https://hackmd.io/@Yl0VNGYRR6aeDrHHQNhuaA/Hyxr5YM08

**raulj** 22:55
Curious to hear your thoughts

**paulhauner** 22:58
Cool, having a look

**paulhauner** 23:00
> having the passwords adjacent to them makes encryption useless
Useless is too strong IMO, directory permissions can be used to allow access to read keystores without access to passwords.
> decryption passwords can be provided at runtime.
This won't be much fun if your server goes down and `systemd` (or w/e) tries to restart it.

**raulj** 23:01
Ah I see, thats an interesting perspective. Is it necessary though to have passwords on disk?

**paulhauner** 23:02
So the other place you can get them there is via an env variable. Assuming you don't have some fancy service injecting env variables (i.e, in a cloud) you got those variables from:
- Using `export MY_SECRET=1234`: generally discouraged because it inevitably ends up with passwords in bash history.
- Using `source secrets.env`: the passwords are in a file again.

**raulj** 23:03
env vars seem to be the most recommended method from the feedback we've received

**raulj** 23:03
then why cant we go with a .env file instead?

**paulhauner** 23:03
> then why cant we go with a .env file instead?
<@!311971895828283393> Secrets are in a file again..

**paulhauner** 23:04
Also a difficult thing with env vars is when you have lots of validators; you probably want to have the env vars something like `PASSWORD_<PUBKEY>` and this is a little odd for env vars in my experience.

**prestonvanloon** 23:04
I think the threat here is that the files are located adjactent to each other whereas something like secrets.env could be on a different disk, perhaps temporarily.

**paulhauner** 23:04
You can put the secrets directory wherever you want

**prestonvanloon** 23:04
i.e. if you make a disk backup, you're in trouble

**raulj** 23:05
right, the general question we have is mostly about why the proposed file structure requires those .pass files in that exact hierarchy

**paulhauner** 23:05
Yeah the point of keeping the keystores and passwords directories separate is to allow for backups.

**paulhauner** 23:06
They're required in *some* heirarchy. At least if you (the account manager tool) create those password files you can create them with strict file permissions.

**paulhauner** 23:06
If you rely on users to source thier own env vars I think you're less likely to see them use strict file permissions on them.

**raulj** 23:07
I see, so then to adapt the proposal we could have something like:
```
datadir/
  wallet/
    account1/
       keymanageropts.json (type of keymanager: remote, direct, derived, etc.)
       deposit_data.rlp
       keystore.json (may not exist depending on the keymanageropts)
       ...
    account2/
       keymanageropts.json (type of keymanager: remote, direct, derived, etc.)
       deposit_data.rlp
       keystore.json (may not exist depending on the keymanageropts)
       ...
  passwords/
    account1.pass
    account2.pass
  validator.db
```

**paulhauner** 23:08
Yep, that would work. It's basically the proposal I had made but with some more structure around the `wallet` dir.

**paulhauner** 23:08
That being said, are you expecting to import EIP-2386 wallets into the VC and decrypt them?

**paulhauner** 23:08
Or wil the VC only open EIP-2335 keystores?

**prestonvanloon** 23:08
I still think this is a signficant risk to have the password co-located to the encrypted data. Imagine if someone set their datadir to `~/Documents` and they have icloud backup or dropbox backup. File permissions wouldn't save them

**prestonvanloon** 23:09
Or if they take regular snapshots of their disk on AWS/GCP/Azure

**paulhauner** 23:09
> I still think this is a signficant risk to have the password co-located to the encrypted data. Imagine if someone set their datadir to `~/Documents` and they have icloud backup or dropbox backup. File permissions wouldn't save them
<@!399309815517544451> You can put the `passwords/` dir whever you like. My proposal made no specifications about the location of it.

**raulj** 23:10
The main functionality we want to focus on is the ability to allow for multiple keymanager implementations. Either direct, derived, or remote. If account1 says it the keymanager is "direct", then it will utilize the keystore.json defined by the EIP. If "remote", it will utilize credentials in keymanageropts.json to connect to a server and perform responsibilities

**paulhauner** 23:10
I would *love* to not store the passwords locally, but I think it's just super valuable to have the VC boot without requiring shell input.

**raulj** 23:10
> Yep, that would work. It's basically the proposal I had made but with some more structure around the wallet dir.
Yep! Similar to your extended accounts proposal but making some decisions around having different keymanagers

**prestonvanloon** 23:12
> <@!399309815517544451> You can put the passwords/ dir whever you like. My proposal made no specifications about the location of it. 
Thanks. I thought I had seem something like what Raul posted above as the suggested directory hierarchy

**paulhauner** 23:12
> The main functionality we want to focus on is the ability to allow for multiple keymanager implementations. Either direct, derived, or remote. If account1 says it the keymanager is "direct", then it will utilize the keystore.json defined by the EIP. If "remote", it will utilize credentials in keymanageropts.json to connect to a server and perform responsibilities
<@!311971895828283393> Cool! I'm very hesitant about decrypting EIP-2386 wallets in the VC, but it seems you're not doing that 🙂

**paulhauner** 23:13
It looks like you're going down the "config file" path, if I understand correctly. This is the path I think we might follow too, I just really need to do some more thinking about it in the context of our upcoming VC API which is going to support some key management operations. I'll get to that in the coming weeks so hopefully I can figure out our plans then.

**raulj** 23:14
yep - that will depend on the exact implementation of the "keymanager". Awesome, I think we can find a good middle-ground in which we're compatible with Lighthouse accounts-management at a high level despite implementations being a tad different

**raulj** 23:14
What do you think about the proposed terminology?

**raulj** 23:15
```
- A wallet is the tangible, on disk metadata about the various accounts that an user owns and there may be multiple accounts within a given wallet. The ./prysm.sh validator accounts command, for example, interacts with an on disk wallet at a specified directory path to perform its responsibilities
- An account is a unique namespace that identifies a keystore and its associated metadata. We propose that one account should correspond to a single public key identifier (this is the same as popular eth1 wallets such as Metamask, in which one account is uniquely identified by its public key)
- A keymanager defines a software interface which provides keystore access and management: can either be “remote”, “derived”, “direct”, “unencrypted” (for interop / local dev). Proposed by Jim Mcdee
- A keystore, based on EIP-2335 is “a mechanism for storing private keys. It is a JSON file that encrypts a private key and is the standard for interchanging keys between devices as until a user provides their password, their key is safe”
```

**raulj** 23:15
In terms of shell commands, we're thinking of a simple `validator accounts new | list | import | export` structure

**raulj** 23:17
Thanks so much for the feedback, we'll revise the doc

**paulhauner** 23:46
Definitions look good to me!

**paulhauner** 23:47
I think there's still potential for some confusion between "wallet" and EIP-2386 "walletstore" but I'm not sure what we can do about that..

**paulhauner** 23:48
I think the most unforunate thing is that a "keystore" contains "keys", whilst it's the opposite for walletstore/wallet.

**paulhauner** 23:49
Oh also, regarding passwords on disk; just because they *can* be stored on disk doesn't stop an implementation from requesting interactive password input if the files are not present.

**zahary.** 23:56
in our own CLI, I'm leaning towards the terms **wallets** (which asks the user to remember a mnemonic upon creation, is always protected with an interactive password and can be used for making deposits and withdrawals), and **deposits** (used a bit interchangeably with **validator**; backed by a keystore decrypted with a password on disk, has a `status` operation)

In other words, the user may execute commands along these lines:

```
nimbus wallets create --name=mywallet
nimbus deposits create --count=10 --wallet=mywallet
nimbus deposits status
```

**paulhauner** 23:57
Our flow is more like this:
```
# Create a EIP-2386 wallet.
lighthouse accounts wallet create ...

# Create validator keypairs, deposit data, etc.
lighthouse accounts validator create ...

# Submit the validator deposit data to the smart contract.
lighthouse accounts validator deposit ...
```

**paulhauner** 23:58
It's documented here, if anyone is interested: https://lighthouse-book.sigmaprime.io/key-managment.html

**paulhauner** 23:59
My take is that a "deposit" is something that a validator does, among other things.


### 2020-06-26

**zahary.** 00:01
yeah, I'm still a bit torn between `validator` and `deposit` as the command category. I support preparing validators as offline files by specifying a`--dont-send` flag in the `deposits create` command. You then have a separate `deposits send` command that works with offline files

**paulhauner** 00:02
As a side note, when we create a validator deposit we drop a `eth1-deposit-tx-hash.txt` file alongside the keypairs so we can (a) avoid double deposits and (b) check on the transaction later.

**paulhauner** 00:03
I expand on it a little here: https://notes.ethereum.org/Xh_8uIRlQnyKAxCzFMBAMw#Optional-Feature-Eth1-Deposit-Tx-Hashes

**raulj** 00:05
Thoughts on having an accounts command instead of just validator create <@361447803194441738> ? We’re trying to emulate geth as much as possible to help users with muscle memory and they do “geth accounts new” as well as list, import, export

**raulj** 00:06
So you can have validator accounts new, validator deposits (a separate subcommand as its own namespace), etc.

**paulhauner** 00:06
oh yeah sorry, it's `lighthouse account wallet ...` and `lighthouse account validator ...`

**raulj** 00:06
Ah perfect

**paulhauner** 00:06
I think it's `account` at the moment, but can easily add `accounts` alias.

**raulj** 00:06
Makes sense

**sky.cactus** 00:52
> We’re trying to emulate geth as much as possible to help users with muscle memory and they do “geth accounts new” as well as list, import, export
I don't think that emulating Geth here is worth much at all.  Client account management has been on the way out for years and users have been repeatedly told to not use Ethereum clients for key (account) management, so hopefully very few users are actually familiar with those commands.

**sky.cactus** 00:52
<@311971895828283393>

**raulj** 00:57
It’s nothing out of this world, it’s just basic account command structure that many users of our client have been asking for <@301186049323958275>

**raulj** 00:58
What do you propose instead?

**sky.cactus** 00:58
Ugh.  Why are users asking for a syntax that aligns with a tool that they shouldn't be using!

**raulj** 00:58
new, list, import, export seem pretty straightforward to me. What do you suggest instead?

**raulj** 00:58
No cli at all?

**sky.cactus** 00:58
Nothing in particular, I was _only_ arguing against "Geth muscle memory" as a design goal.

**sky.cactus** 00:59
Having it look/feel like a tool no one should be using doesn't seem like a good design goal to me.  If you happen to land on a syntax that looks similar because it is otherwise a good design then that is fine, just don't **target** Geth compatibility.

**raulj** 00:59
We’re not doing it exactly how geth implements these things, they’re just 4 simple commands. If you have an alternative, would love to hear it

**raulj** 01:00
I understand your rationale, we’ll keep that in mind

**sky.cactus** 01:00
I'm generally against CLIs ~~for this sort of thing~~, so I'm not a good person to ask for CLI design ideas.  😉

**raulj** 01:01
This discussion was about cli’s though

**raulj** 01:01
How users will interact with a client to interact with accounts

**sky.cactus** 01:01
Yep, and my *only* feedback is that there should be 0 geth account management users if security advocacy groups have done their job well.  😄

**raulj** 01:02
I see, thanks

**sky.cactus** 01:02
Personally, I would much rather see clients serve up a little web app for account management so regular users can use it.

**sky.cactus** 01:03
The average mom/pop isn't likely open a CLI to do anything.  They'll double click on installer and then open a shortcut added to desktop, start menu, applications folder, etc. (depending on OS).

**sky.cactus** 01:04
If that shortcut takes them to a docs page on how to use a CLI, they'll be lost, but if it takes the to a nice account management UI you *may* retain them.

**raulj** 01:04
Definitely, but that doesnt mean a cli is optional

**sky.cactus** 01:05
Eh... I *personally* think CLIs are optional, but d recognize that I'm kind of alone among developers on that front.

**sky.cactus** 01:05
I much prefer GUI + API endpoint.

**paulhauner** 01:05
IMO CLI is necessary for enterprise deployments

**raulj** 01:05
What about provisioning all that stuff in cloud environments and cloud deployments?

**sky.cactus** 01:06
CLI is this weird middle ground for highly technical non-programmers.

**raulj** 01:06
How would you administer everything in k8s for example if you needed to open a web app to do everything

**sky.cactus** 01:06
An API.

**raulj** 01:06
Building a custom api as well seems intense

**raulj** 01:06
When you could just use a cli like normal

**sky.cactus** 01:06
No different from building a CLI.

**sky.cactus** 01:07
For example, almost all of my docker container interactions with deployed services is done through either built-in web GUIs or API commands from scripts (almost always over HTTPS).

**raulj** 01:08
I imagine a lot of folks would be frustrated if there were no way to administer our client except through an API

**sky.cactus** 01:08
You mean through a CLI?

**paulhauner** 01:08
> API commands from scripts
I.e., a CLI app?

**sky.cactus** 01:09
> I imagine a lot of folks would be frustrated if there were no way to administer our client except through an API
I suspect this is true, I just think those people (who outnumber people who share my thinking by a large margin) are silly.  😄

**raulj** 01:09
I feel like this conversation is becoming more about personal opinions than anything else

**raulj** 01:10
Thats a huge number of silly people

**sky.cactus** 01:11
I'm totally fine with dropping the conversation.  The only piece I really care about is that we don't have Geth CLI compatibility as a design target because that **should** have zero users.

**raulj** 01:11
Makes sense, thanks for the input

**sky.cactus** 01:11
<@311971895828283393> is right, the rest is just opinion and you shouldn't do what I say at the cost of your users on that front.


### 2020-07-14

**sacha6557** 18:25
> <@!550420431744794624> or anyone. Have we already talked about eip-2334 and the potential desire for withdrawal keys and signing keys to remain entirely separate? 2334 requires that signing keys be a child of the withdrawal key...
> 
> 
<@!399309815517544451> perhaps this can be seen as a feature, and not a bug?

While your funds can't be moved without the withdrawal key, as it stands the signing key is needed to initiate a withdrawal.

If you choose to use a staking provider, you will have to hand over control of your signing key.

This means your ability to exit, if they go offline, or you're unhappy with the service you're receiving, depends on them. 

In other words, when you use a staking provider, you surrender your control over your ability to exit, *unless* you're able to re-derive your signing key from your withdrawal key and initiate an exit yourself.

P.S. As far as I understand, although it is possible to do the key exchange in a way that obligates your staking provider to provide you with a signed exit before you submit your deposit, there is a risk that this message is invalidated by a fork. So you have the added responsibility of keeping track of the validity of that message, and possibly, multiple messages (which is not great from a UX PoV)

**prestonvanloon** 18:32
Not to pick apart your idea too much, but just because you give the staking provider a copy of your signing key doesn't mean you have no ability to exit

**prestonvanloon** 18:32
And it doesn't have to be derived by the withdrawal key

**prestonvanloon** 18:32
I think it's a risk to bring your cold wallet out of "cold storage" to restore your hot key

**sacha6557** 18:39
> Not to pick apart your idea too much, but just because you give the staking provider a copy of your signing key doesn't mean you have no ability to exit

Right, but it does protect against the case in which they own the signing key.

> I think it's a risk to bring your cold wallet out of "cold storage" to restore your hot key

It's obviously a risk. but this would be a worst case scenario sort of thing.

**djrtwo** 18:40
a staking provider can also provide you with the signed exit before you submit your deposit. and you can refuse submitting that deposit until they do so
(note this is not resistant to change of fork in eth2, but dual key exits are generally agreed upon as going in soon)

**djrtwo** 18:41
ah, just saw your PS

**djrtwo** 18:41
ha

**djrtwo** 18:41
sorry!

**prestonvanloon** 18:43
I guess it depends on a person's risk tolerence. I would prefer my withdrawal recovery keys fully air gapped, which might be difficult if these keys are also used derive hot keys.

**jgm** 18:57
> (note this is not resistant to change of fork in eth2, but dual key exits are generally agreed upon as going in soon)
<@!291925846556540928> They are?  Would be nice to have some consideration of pros and cons to the idea, for example it could not co-exist with https://github.com/ethereum/eth2.0-specs/issues/1543 which also has benefits to end users.

**jgm** 19:04
<@!668862899569295360> a staking service provider would be very hard pressed to offer a service that protects against slashing when there are multiple copies of the signing key in existence.


### 2020-07-15

**zahary.** 13:27
What do you think about the idea that the Launchpad could ask you regarding the beacon chain client you are planning to use in order to display instructions specific to that client? For example, we already have a command that can generate exactly the same `deposit_data` file as eth2-deposits-cli and when you use it, you can skip the additional step of importing the the keystores

**carlbeek** 13:30
What I don't like about this idea is that it erodes the concept of never letting your withdrawal keys get near your client, and the extended idea of doing key generation an air-gapped PC. That said, the UX is a whole lot better.

**zahary.** 13:38
Another crazier idea that I had is launching the Launchpad with an additional URL parameter that holds enough information to obtain the deposit data (e.g. it could just be an URL of the json file that the launchpad will download automatically). Since the deposit data doesn't contain sensitive information, this seems reasonable to do as a convenience


### 2020-07-21

**paulhauner** 06:17
I'm interested as to which clients are using a lockfile for EIP-2335 voting keystores when in-use by a VC? We're currently using `<keystore-filename>.lock`, so `my-keystore.json` gets a `my-keystore.json.lock` file, but I'm not attached to it. If other clients are using lockfiles it probably makes sense for us to standarize on this. It's worthwhile low-hanging fruit IMO.

**benjaminion** 09:17
<@!361447803194441738> Teku is not currently using lock files like this, but I've made an issue to look into it - seems worthwhile.


### 2020-07-24

**tobiwo** 07:47
<@144468805697929216> Is ethdo EIP-2335-compatible already? So in other words, could I create a wallet and the respective keystores to use with lighthouse? Couldn't find that information on github.

**jgm** 08:58
> <@!710132892197453824> ethdo is compatible with EIP-2335 as far as it goes, however ethdo accounts have an additiona; 'name' field that can cause problems with some clients.  There is a discussion about it at https://github.com/sigp/lighthouse/issues/1361

**tobiwo** 10:24
Thanks man. Will check this.


### 2020-07-29

**raulj** 15:20
Regarding: https://github.com/sigp/lighthouse/blob/medalla/book/src/validator-import-launchpad.md#1-run-the-lighthouse-account-validator-import-command are the passwords stored in plaintext in the filesystem?

**raulj** 15:21
we are following a similar approach and many people are surprised by this. We understand there are ways to protect that directory through permissions and other means, but just wondering if other teams have run into a similar conundrum

**raulj** 15:21
The alternative is to ask for manual input of every password for every keystore when the validator client starts up

**raulj** 15:21
which is not going to work if using systemd

**ajsutton** 22:27
In Teku we support loading the passwords via an unencrypted file or from an ENV var.  That fits in with a number of secrets providers make secrets accessible.  But we also support using eth2signer (http://github.com/PegaSysEng/eth2signer/) as an external signing service and it can load keys from various an HSM.  The ETH1 equivalent supports a bunch of cloud provider signing systems as well, not sure if that's made it over to the eth2 version yet.


### 2020-07-31

**alex.g.t** 21:16
azure key vault support just made it into eth2signer this morning. eth2signer works pretty damn well i have to say


### 2020-08-04

**alex.g.t** 14:21
anyone got some quick tips on how to decrypt and extract the keys from files generated with `eth2.0-deposit-cli` ?


### 2020-08-05

**alon.ssv.network** 06:36
<@!386151184869752834> any of the cloud providers you guys integrated support BLS12-381 sigs?
We've been developing a Hashicorp vault plugin for eth2 validators 
https://github.com/bloxapp/vault-plugin-secrets-eth2.0/tree/stage

**alex.g.t** 09:12
<@636950487089938462>  that s pretty damn cool. we ve been experimenting with eth2signer and hashicorp vault mostly. i don t think any cloud has production ready bls, but almost everybody is working on it

**alex.g.t** 09:13
i expect autumn to be full of announcements in this direction

**alex.g.t** 09:15
is there any eth2 client that works with your signer s interface <@636950487089938462> ? all i looked at seem to have a simpler sign root interface rather than giving you all the available data to process

**alex.g.t** 09:17
i much prefer your version though..

**alon.ssv.network** 09:50
Yeah we have, we will be making that available soon. 
You must have all the data to actually have slashing protection on the wallet level... otherwise the keys are very susceptible for a signing request that can cause slashing.  

Most don't realize that slashing penalties are dynamic, meaning that more people get slashed the bigger the penalty is. 
Using a service that holds your validation keys (or has unfiltered access to them) is very dangerous, the bigger the service the bigger the penalties on individual users.

**alex.g.t** 11:02
exactly

**alex.g.t** 11:02
😄


### 2020-08-06

**ajsutton** 01:04
<@!636950487089938462> Teku currently supports external signers but as <@!386151184869752834> mentioned, we have the minimal API required to enable that signing which is just the signing root. The intention however is to add additional fields to support slashing protection, though preferably we'd like to avoid serializing the entire data if possible.  I'd have thought something like slot and root would be sufficient for blocks for example.  Definitely happy to discuss what should be provided though.

**alon.ssv.network** 04:38
Hi <@!340345049063882753>, happy to discuss. 
I think at this point my team and I have some solid understanding of what's needed in a remote singer.


### 2020-08-07

**holiman** 20:14
Haven't seen this room before. 

> What do you propose instead?

<@!311971895828283393> geth has extricated account mgmt to `clef`, a CLI tool which has an external interface for signing-requests, and an internal interface, either for the CLI UI or for a custom UI in whatever language /framework people are comfortable with. I'd be happy to add relevant methods to clef to be able to use it for 2.0 aswell

**raulj** 20:15
Thanks <@!211091239112671234> , had not heard of this before! shall look into it

**holiman** 20:17
> The alternative is to ask for manual input of every password for every keystore when the validator client starts up

The clef alternative is to enable scripting instead of 'unlock'. So in place of an actual user, a script can take the seat. It can inspect the signing-request, and approve/deny. If approved (either by a human or a script), then clef checks if it already has the password in it's encrypted db. If it doesn't it asks the UI/human for pw

**holiman** 20:18
This is a year old, but it hasn't changed much since: https://notes.ethereum.org/gue_QjdkRrm2Jpz4T8VBfA


### 2020-08-10

**bobcat6146** 14:20
<@!361447803194441738> <@!311971895828283393> <@!291925846556540928> Hi guys, any progress at client swap? what is the procedure now? I was hoping for command key file and same folder structure, so a staker only needs to keep one copy of key files in one location, to reduce the chance of slashing, seems not possible at this time. 

Now i'm hoping for a common denomitor with batch deposit capability. For example, batch create key files and batch deposit by a tool, then import into different clients. Launchpad can batch create key files, however, can't do batch deposit. Both lighthouse and prysm can import launchpad's key files, however, can't do batch deposit for those imported keys.

lighthouse can create key files and then do batch deposit.

key files created in lighthouse can't be imported to prysm, vice verse.

**raulj** 15:55
Hi <@!387720149345763329> you should be able to import keystore files created in lighthouse, what errors do you get if you use the prysm.sh validator accounts-v2 import command ?

**bobcat6146** 15:56
really? let me try. there was only launchpad option.

**raulj** 17:57
all we need is a directory with keystore files and then we can import them into Prysm 🙂

**raulj** 17:57
`prysm.sh validator accounts-v2 import --keys-dir=/path/to/keystores`


### 2020-08-11

**paulhauner** 01:42
> all we need is a directory with keystore files and then we can import them into Prysm 🙂
<@!387720149345763329>  Same deal for Lighthouse

**zahary.** 10:27
<@387720149345763329>, Nimbus's workflow is very similar as well. All you have to do is:

```
beacon_node deposits import <some-directory>
```

it will scan the sub-directories recursively for keystore files and it will import them in our own database. If the keystores are password-protected, you'll be asked to provide the password interactively

**ajsutton** 10:42
Teku just needs you to give us the path to your keystores and we'll read them from there.  No import necessary.

**bobcat6146** 16:48
> Hi <@!387720149345763329> you should be able to import keystore files created in lighthouse, what errors do you get if you use the prysm.sh validator accounts-v2 import command ?
<@!311971895828283393> not working. message:

**bobcat6146** 16:48
**Importing accounts, this may take a while...

Please try again, could not use password to import account 0x9092dff7283b:**

**bobcat6146** 16:53
plain text password was provided, however, looks like lighthouse does not use that plaintext directly, instead, it uses encrypted plaintext -- it encrypt the plaintext password first, then save it to a file under secrects folder, then use that file to decrypt keystore.

**bobcat6146** 16:53
launchpad use straight plaintext password

**bobcat6146** 16:56
when i input the encrypted password, such as *nONOQvpPuQ07xn3dUawmVOc0lxcvQ3xvBFiTYm5LbstfPlZu*, error:

**bobcat6146** 16:56
**Incorrect password entered, please try again**

**bobcat6146** 16:58
Also, although a batch use same pass-phase, each keysore has a different encrypted  password file generated.

**bobcat6146** 16:58
<@!361447803194441738> <@!311971895828283393>

**bobcat6146** 17:00
i'm using lighthouse to batch generate keystores and do batch deposit.

**bobcat6146** 17:02
I used to do the same thing via prysm. unfortunately, prysm's batch-deposit script has not yet upgrade to Medalla.


### 2020-08-12

**sacha6557** 18:05
does anyone have a good answer as to when it's best to use walletstores over keystores and vice-versa?

it seems like the only functional differences are the additional `type` and `nextaccount` fields. 

But `type` is redundant since it's always required to be hierarchical deterministic. And `nextaccount` doesn't add much since it can always be derived from the path by adding 1 to the validator index.

what am i missing?

**jgm** 18:09
A walletstore holds information about a wallet, it doesn't have any particular information in it about keys.  They look similar, but have different purposes.

walletstore is meant to be generic; you can have other walletstores that aren't hd.


### 2020-08-29

**holiman** 10:50
What is the best source of various keys/formats/algos/relationships within 2.0-space? I would like to extend clef to support those usecases too, but am not quite sure where to begin

**benjaminion** 11:21
EIPs 2333-2335?

**protolambda** 17:14
<@144468805697929216> has done a lot of work on golang keystore and wallet implementations for eth2. You should chat <@211091239112671234>

**jgm** 17:23
Thanks <@!203220829473996800> .  <@!211091239112671234> happy to chat.  Also various libraries at https://github.com/wealdtech with the prefix `go-eth2`


### 2020-08-31

**hatter_hats_finance** 16:45
<@!602753420033785856> we are going to implement key migration in prysm soon and i would like to discuss https://hackmd.io/@sproul/Bk0Y0qdGD `Format 2: Minimal` section

**hatter_hats_finance** 16:45
with you


### 2020-09-01

**sproul** 00:12
<@!499114472594604044> for sure! feel free to send me a DM

**alon.ssv.network** 05:44
<@!602753420033785856> <@!499114472594604044> would be interesting to make sure a remote signer setup can get that data easily

**sproul** 05:48
<@!636950487089938462> I'm not super familiar with the requirements for a remote signer, but I would have thought it would be a once-off dump when you switch from using a local validator to using a remote signer?

**alon.ssv.network** 05:50
<@!602753420033785856> it can happen in different scenarios:
1) switching to different machine
2) restore
3) moving between providers

Whatever the reason you will need to import the slashing data. 
btw we only need a few thousands of epoch right? not the whole data

**sproul** 05:52
<@!636950487089938462> I think the minimal format (which is very succinct) will get a lot of use initially, I've been thinking about combining the minimal + complete formats into a hybrid with the best of both, but trying to ship a MVP first

**sproul** 05:53
Lighthouse will initially have a CLI command for import/export, but eventually we should maybe standardise an HTTP API

**alon.ssv.network** 05:53
> Lighthouse will initially have a CLI command for import/export, but eventually we should maybe standardise an HTTP API
<@!602753420033785856> definitely.

**alon.ssv.network** 05:54
> <@!636950487089938462> I think the minimal format (which is very succinct) will get a lot of use initially, I've been thinking about combining the minimal + complete formats into a hybrid with the best of both, but trying to ship a MVP first
<@!602753420033785856> So for the actual slashing protection a wallet really needs:
- for attestations just the signed root and slot number
- for proposals just the slot number

**alon.ssv.network** 05:55
mmm wait, that's wrong

**alon.ssv.network** 05:55
yeah, my mistake, you need the target and source points as well

**alon.ssv.network** 05:56
I think for a remote wallet you can import that data as a file or via api calls to your fav node.. should be enough

**sproul** 05:59
cool

**jgm** 06:05
I would be wary of an API endpoint to export slashing protection information.  If a validator client is live then the data could be out-of-date immediately after it is obtained.  The only safe way to pull the data would be whilst it is not validating, so probably a separate offline command.

**hatter_hats_finance** 06:14
<@144468805697929216> that's a good point

**alon.ssv.network** 06:36
that's an implementation level detail

**alon.ssv.network** 06:36
a remote wallet can simply not sign unless it fetched the necessary data

**alon.ssv.network** 06:37
API is crucial unless we expect every user to run shell commands when they restore their wallet or move it

**jgm** 06:45
It's not an implementation detail.  Simple example:

  - Validator client 1 fetches data from validator client 2, obtains proposal data up to slot x-1
  - Validator client 2 signs proposal for slot x
  - Validator client 1 signs proposal for slot x

**alon.ssv.network** 06:48
you can't control a user running multiple validators for the same key, exporting it to a file won't help in that scenario either.

**alon.ssv.network** 06:49
The more likely scenario is restoring a validator somewhere, in that case validator 1 should be killed before restoring validator 2

**alon.ssv.network** 06:50
(kill the signing operation/ wallet)

**jgm** 07:00
That's the point of what I'm saying!  If you have an online API then you can always be in the situation where the data you fetch from the API is out of date by the time you shut the validator client down.

**alon.ssv.network** 07:02
and that's true for any kind of export..

**alon.ssv.network** 07:02
the issue is not the export method but rather running multiple validators for the same key

**alon.ssv.network** 07:02
which can get you slashed regardless of exporting slashing data

**hatter_hats_finance** 07:04
maybe we can mark the db as exported and not let the validator sign things when its protection db is marked as exported

**jgm** 07:05
Could be a DOS vector, if not careful

**alon.ssv.network** 07:06
> It very tricky trying to protect against running 2 validators in parallel..

**alon.ssv.network** 07:07
But i think that is true regardless of the export discussion.

**alon.ssv.network** 07:09
What about the following idea (not optimal and not sure it even helps): A validator asks for the head slot E and will not sign an attestation which it's source is <E and target is not E+1 (for that initial attestation)

**alon.ssv.network** 07:12
NM it won't work under a fork assumption..

**hatter_hats_finance** 07:14
> maybe we can mark the db as exported and not let the validator sign things when its protection db is marked as exported
<@!499114472594604044> 
we can use it in the cli method <@!144468805697929216> suggested

**hatter_hats_finance** 07:16
btw 
i think 
```
"last_signed_block_slot": "89765",
"last_signed_attestation_source_epoch": "2990",
"last_signed_attestation_target_epoch": "3007",
``` 
should be replaced with 
```
"highest_signed_block_slot": "89765",
"highest_signed_attestation_source_epoch": "2990",
"highest_signed_attestation_target_epoch": "3007",
```
when clocks go backwards last can be different then highest

**alon.ssv.network** 07:19
> btw 
> i think 
> ```
> "last_signed_block_slot": "89765",
> "last_signed_attestation_source_epoch": "2990",
> "last_signed_attestation_target_epoch": "3007",
> ``` 
> should be replaced with 
> ```
> "highest_signed_block_slot": "89765",
> "highest_signed_attestation_source_epoch": "2990",
> "highest_signed_attestation_target_epoch": "3007",
> ```
> when clocks go backwards last can be different then highest
<@!499114472594604044> if you got highest signed block than you can use what i wrote above.
This all assumes access to the validator, what if i don't have it? for example lost the SSH keys? We should hopefully keep the ability to restore a validator with only the seed

**hatter_hats_finance** 07:23
> <@!499114472594604044> if you got highest signed block than you can use what i wrote above.
> This all assumes access to the validator, what if i don't have it? for example lost the SSH keys? We should hopefully keep the ability to restore a validator with only the seed
<@!636950487089938462> 
if you loose access to your validator you can wait couple of hours with finality look on the explorer for your highst signed block and attestation and relaunch with manual input of minimal protection

**hatter_hats_finance** 07:24
> What about the following idea (not optimal and not sure it even helps): A validator asks for the head slot E and will not sign an attestation which it's source is <E and target is not E+1 (for that initial attestation)
<@!636950487089938462> 
i am going to implement minimal protection in prysm in that way. using the highest... parameters

**alon.ssv.network** 07:38
do explorers keep forked chain attestations? how good of an assumption is it?

**sproul** 08:32
Regarding `highest_signed_block_slot` vs `last_signed_block_slot`, the spec (correctly) defines it to be:

>  the greatest slot of a block signed by pubkey

I agree we could change the name for clarity, I just used the name that Teku used

**sproul** 08:35
PSA: I've just published v3 of the interchange format spec, now with (basic) test cases! Might be useful for you <@!499114472594604044>

**hatter_hats_finance** 08:35
thanks

**ajsutton** 08:59
Happy with either name really - both are correct for Teku, the last signed block must be the highest because we'd never sign one less than or equal to that.

**hatter_hats_finance** 11:52
i think it will be clearer with highest


### 2020-09-08

**sproul** 01:11
Hey clients! I'm collecting info about implementation of the slashing interchange format. If you could ping me some shell commands and info about support for the format, I will update the section here https://hackmd.io/@sproul/Bk0Y0qdGD#Implementations

cc <@!680234424037670912> <@!340345049063882753> <@!499114472594604044> <@!311971895828283393> <@!449019668296892420> <@!534934855113506836>  (tag list based on who I suspect is working on this, sorry for omissions/mistakes)

**hatter_hats_finance** 01:17
We still dont have the implementation ready, will update on the relevant shell command later this week <@602753420033785856>

**sproul** 01:18
All good, our impl hasn't been reviewed or merged yet either

**hatter_hats_finance** 01:43
btw <@!602753420033785856>  <@!636950487089938462> suggested to add genesis time to the format and protect against signing messages from the future

**sproul** 01:47
the genesis time can be derived from the genesis validators root -- an implementation shouldn't import data that doesn't match its idea of what network it's on (including genesis time)


### 2020-09-16

**alon.ssv.network** 13:19
I'm bringing up  the issue with mainnet/ testnet derivation. 
I'm suggesting deriving testnet as m/12381/3599/... 
mainnet m/12381/3600/.. 

As we move closer to mainnet it becomes more important
Ideas? comments?

**jgm** 17:55
I wouldn't want keys holding real funds and test funds shouldn't come from the same seed, there's too much chance to muck something up.

We should have enough methods in place to separate out keys for different networks (different wallet names, different paths, _etc._)  Not sure that this would bring anything more in terms of security, and it would lead to additional complexity throughout the tooling.

**sky.cactus** 18:17
<@!636950487089938462> Are you referring to BIP-43 derivation paths or some new derivation path?

**alon.ssv.network** 18:23
Using different seeds could work but it still need different derivation paths to eliminate issues around that

**alon.ssv.network** 18:24
> <@!636950487089938462> Are you referring to BIP-43 derivation paths or some new derivation path?
<@301186049323958275>  
Yeah just for eth2 not eth1

**sky.cactus** 18:32
Why do you need different derivation paths if you he different seeds?

**alon.ssv.network** 18:44
Because you will still derive mainnet keys regardless of where you put the seed. 

In eth1 it’s the same seed but different paths, it’s convenient and prevents mistakes (like sending mainnet tokens to testnet address)

**jgm** 18:48
I'm unaware of there being different paths for mainnet and testnets, I thought they were all coin type 60.


### 2020-09-17

**sky.cactus** 02:15
> I'm unaware of there being different paths for mainnet and testnets, I thought they were all coin type 60.
They aren't supposed to be.

**sky.cactus** 02:16
Sadly, many tools don't actually follow BIP-43/44.


### 2020-09-22

**alon.ssv.network** 17:29
I'm still not convinced we have a good enough standard to reduce slashing risk.

A user, by accident, uses his seed on tesnet and mainnet will get himself slashed with 100% probability (signing at slot X on testnet and then on slot X on mainnet).

I think because of how sensitive it is we might need to consider having different derivation paths.

**jgm** 18:01
This is not correct.  The signature domain will be different.


### 2020-09-24

**mysticryuujin** 17:44
Can the deposit cli tool, or any other tools out there generate deposit data that is valid with the launchpad from an already existing validator keystore while specifying an arbitrary withdraw pubkey? jgm said he might try to make ethdo support it, just looking for alternatives.


### 2020-09-25

**ralexstokes** 01:29
it looks like the deposit cli tool follows EIP 2334 but it would be fairly straightforward to modify the code to do what you wanted

**mysticryuujin** 13:29
Is there a way to determine what the widthdraw public key is for a validator deposit?

**mysticryuujin** 13:32
Oh it looks like maybe beaconscan presents that info once it is processed in the beacon chain

**protolambda** 13:37
withdrawal pubkey is not published in the deposit. Instead, a SHA-256 hash of the pubkey is included

**protolambda** 13:37
Since there may be different withdrawal methods, it's just a digest of the necessary information

**mysticryuujin** 13:37
So if I know the pub key, I can sha256 it and validate it's correct against the "withdraw_credentials"?

**protolambda** 13:37
A prefix byte in this 32 byte "withdrawal credentials" is used to determine the type of withdrawal. Right now there's only the pubkey type

**protolambda** 13:38
Yes, it's outlined in the spec that accompanies the deposit contract. I'll get you a link

**protolambda** 13:40
https://github.com/ethereum/eth2.0-specs/blob/v0.12.3/specs/phase0/deposit-contract.md#withdrawal-credentials

**mysticryuujin** 14:17
hmmm I'm not having much luck figuring this out. Pubkey is hex string `0xblah` but `sha256(bytes[] blah)` looks nothing like `withdrawal_credentials` pretty sure I'm missing a step lol

**mysticryuujin** 14:19
i'm a shitty coder so, sorry up front haha

ethdo is converting the `bytes[] pub` to `var key bls.PublicKey` with `key.Deserialize(pub);`

That's where I get lost

**mysticryuujin** 14:19
plus trying to do it in python 🙂

**mysticryuujin** 14:32
I think I figured it out from the eth2.0-deposit-cli tool 🥳


### 2020-10-10

**emansipater** 19:13
<@!550420431744794624>  Does the eth2.0-deposit-cli tool plan to add derivation from mnemonic before mainnet launch?  Having a simple way to validate mnemonic restore procedures *prior* to depositing seems like an essential step.


### 2020-10-11

**carlbeek** 06:55
Absolutely! (There is a PR open on the CLI repo with full support) I am trying to hold off supporting the feature until the launchpad has support for detecting deposits to existing pubkeys. I am very worried people end up making double deposits by reusing key-indices when deriving from the same mnemonic.


### 2020-10-12

**emansipater** 07:19
Good call!

**emansipater** 07:19
Glad to hear both of these are planned


### 2020-10-20

**ajsutton** 02:38
Are there any tools that can be used to convert an EIP2335 keystore from one form of encryption to another.  In particular from from `scrypt` which is very slow to decrypt to `pbkdf2` which is much, much faster.  `scrypt` is great for security so offline keystores should use it and it makes sense as a default, but it's not great for validator client keys because of how long it takes to decrypt (and how much memory it needs).

**ajsutton** 02:40
It sounded like something `ethdo` would be able to do but I can't see a way to import an EIP2335 keystore into it - I seem to need the decrypted private key and there aren't many tools that will decrypt and just print the secret key.

**jgm** 06:15
`ethdo` is undergoing a security audit at the moment, so I don't want to peturb the code too much, but I definitely want to be able to import EIP-2335 keystores and also allow selection of encryption algorithm.  The former I may be able to put in sooner, will take a look

**ajsutton** 06:28
From what I hear ethdo produces `pbkdf2` keystores (though I haven't actually found that option either... - my ethdo foo is weak) so if it can import there's a good chance it solves my issues well.


### 2020-11-02

**trentmohay2268** 01:39
Hey all, I'm working on Web3signer, specifically around the implemenation of the interchange import/export, and had a few questions around corner cases, and how other clients are handling them. 
The first question is around the concept of "Genesis Validator Root" (GVR) -  atm there is a test case titled `wrong_genesis_validator_root` - which implies there is a "right" GVR... and that a signer/slasher knows which network its signing for.
We're considering making Web3signer "GVR agnostic" - and it is able to sign/slash for any network (maybe not a useful use case, but removes arbitrary constraints) - but that means, when exporting, web3signer needs to either:
1. Export a file per GVR
2. Accept a cmdline arg indicating which GVR to export (not great, as GVR isn't an end-user concept)
3. Have a "multi-GVR" export format; whereby an interchange file contains many networks worth of information - i.e. "GVR" moves out of metadata, and instead is used as an extra dimension under the data object
Thoughts or comments?

**trentmohay2268** 01:42
Second question - how are error cases being handled? For example:
* Multiple entries at a given slot/epoch with different signing roots? (assumption = reject file)
* Partial import - should a failure in entry #5 roll-back entries 1-4?  (assumption = reject file)
* Conflict with existing entries (or does import assuming the importee has no signing/slashing state recorded? (assumption = ignore entry and continue)

**trentmohay2268** 01:45
Third question:
* If importing into an existing signing/slashing dataset - should "gaps" in the dataset be able to be signed? Eg. a block record exists at slot 50, then we import slots 1-->40, can slot 41 be signed in the future? (I suspect not, but I think it's probably valid when considering the rules defined on the interchange hackmd page.)

**sproul** 03:02
Hi <@!681273808841474198>, these are all good questions and I'm glad you raised them.

Re: the GVR and the network, our intent was that a signer knows which network it is signing for, and is capable of mapping between a network name like `"medalla"` and its GVR. For your usecase, I think exporting a few files like `mainnet_history.json`, `medalla_history.json`, etc seems reasonable, although I do agree it would be cleaner to change the spec to a "multi-GVR" friendly format, it's just whether or not the coordination cost of doing so is worth it right now (it could be?)

Re: errors, the spec intentionally leaves some error behaviour up to the implementation, because in a sense there are many reasonable things that one could do. At the moment Lighthouse treats all of the cases you raised the same way, and will atomically refuse to import the whole file if any entry clashes with any other, or one from the existing DB. This should be sufficient for importing good data into a fresh DB, and alerts the user that they've done something odd (although of course it's problematic if they ignore the error). On the other hand, Teku only cares about the _greatest_ blocks and attestations from an import file, and I think it will successfully import files with conflicts (or which duplicate its existing view of the world). I think that's also a reasonable behaviour, and I don't really want to mandate that Teku has to reject files it is currently capable of safely accepting. Unfortunately I think the fact that the spec allows incomplete information (missing signing roots)  means that any export -> import -> re-export -> re-import chain that loses information has to be considered unsafe (e.g. export Lighthouse to Teku, export Teku back to Lighthouse). I'll have to think more about whether making the signing root mandatory would fix this satisfactorily 🤔

**sproul** 03:05
> Third question:
> * If importing into an existing signing/slashing dataset - should "gaps" in the dataset be able to be signed? Eg. a block record exists at slot 50, then we import slots 1-->40, can slot 41 be signed in the future? (I suspect not, but I think it's probably valid when considering the rules defined on the interchange hackmd page.)
<@!681273808841474198> This is the question I'm most confident in answering. It's _allowable_ for implementations to sign messages with slots/epochs lower than the recorded maximum, because that's exactly the mitigation that would have been required to provide safe liveness during the Medalla clock sync bug (where Prysm nodes signed messages a few days in the future). That said, it isn't _required_ that implementations do this, and in most cases it is OK to not sign anything greater than your max (and again, this is how Teku works)

**ajsutton** 03:21
On the third question it seems very dangerous that you could import one file that starts at 50 and a second with range 1-40 and then sign any non-conflicting requests. You have no record of what was signed between 40-50.  My understanding was that the minimum values in an imported file should form a low water mark and nothing be signed below that (because you don't have any record of what was signed). 
Agreed that if you import one file from 40-50 you should be able to sign anything from 40 up. But I'd default to never lowering the low-water mark when importing records, but providing some kind of user control to allow it makes sense.

**sproul** 03:36
Yeah that's a good point, only in the case where the interchange itself contains a gap should it be considered safe.

You just helped me realise that there's a flaw in Lighthouse's current impl -- we're OK in the case where the 50+ file is imported first, but if we import 1-40 and then 50+ we allow signing in the middle (because we read the watermark from our DB's whole collection of attestations). Looks like I should re-add explicit watermarks


### 2020-11-03

**trentmohay2268** 22:56
<@602753420033785856> Cool, I'll see how I go with all that 🙂 Suspect there'll be more coming once this is fully digested


### 2020-11-10

**sky.cactus** 06:45
What is the state of the art for staking security?

**sky.cactus** 06:45
Is it just "put your private keys on a host and hope that the host is never compromised"?

**sky.cactus** 06:46
And if the host is compromised, what is the max loss in such a scenario?

**protolambda** 11:35
secret-shared validators are helpful

**sky.cactus** 16:08
What is the 10,000 foot description of that?

**sky.cactus** 16:08
Slightly longer than "secret-shared validators".  😄

**protolambda** 16:46
https://unvetica.com/eth-staker-community-call-10-secret-shared-validators-and-trustless-staking-pools/
and a proof of concept: https://github.com/dankrad/python-ssv

**sky.cactus** 17:01
I'm not in a position to listen to audio right now.  Is there a text description somewhere?

**sky.cactus** 17:01
Ah, readme of the second link was enough.

**sky.cactus** 17:02
Split your key and deploy it across multiple machines then sign with the majority of machines.

**sky.cactus** 17:02
Better than having the key on a single machine, though I still worry about the OpSec required.

**sky.cactus** 17:03
What is the worst case loss if my validator signing key is compromised?

**protolambda** 17:05
Griefing, blackmail, or forging a slashing that can then be mined by attacker for a small gain

**protolambda** 17:06
But full signing key has to be leaked first ofc. A SSV should make this difficult

**sky.cactus** 17:33
Assuming the attacker's goal is to cause me as much financial harm as possible, what can they do?

**sky.cactus** 17:33
Can they wipe me out?  Cause me to lose 1%?  Cause me to gain nothing and lose nothing?

**protolambda** 17:47
It depends on context how severe slashings are. If you're the only one in a long time period, it will be light. The opposite can also happen

**sky.cactus** 17:51
Hmm, I guess I'll need to read more in depth.  As a potential validator, a document that focuses on explaining the risks would be valuable.

**sky.cactus** 17:52
Something that doesn't require I go and fully understand validation, but instead gives me only the information I need to do a risk assessment.

**toadime** 23:17
The max an attacker can do is get you slashed, which is ~1ETH under normal circumstances but can be up to 100% of your balance if the attacker gets a large number of other validators slashed at the same time

**toadime** 23:17
That would be a very difficult attack to pull off, however

**toadime** 23:19
Also for the first few months of mainnet slashing penalties have been reduced from that baseline


### 2020-11-11

**trentmohay2268** 04:11
Playing with the ref tests for interchange format - and it appears the 'test inputs' (i.e. blocks/attestations which should_pass/fail) at the end of the file, in the main, don't have corresponding signing_roots - are they meant to? i.e. without a signing root, only a subset of slashing rules can be exercised

**sproul** 04:17
> Playing with the ref tests for interchange format - and it appears the 'test inputs' (i.e. blocks/attestations which should_pass/fail) at the end of the file, in the main, don't have corresponding signing_roots - are they meant to? i.e. without a signing root, only a subset of slashing rules can be exercised
<@!681273808841474198> I'm working on these tests right now and drafting a few proposed changes. If you're registered on Eth Magicians I'll tag you (https://ethereum-magicians.org/t/eip-3076-validator-client-interchange-format-slashing-protection/)

**raulj** 04:19
<@!301186049323958275> for us in prysm, our most secure setup at the moment is using a remote signer that a validator reaches out to for public keys and to request signing of objects. This remote signer is a separate box you control and is airgapped from the rest of the eth2 code (the client)

**raulj** 04:20
but yes worst case is still someone breaks into your remote signer and steals the keys and gets you slashed

**sproul** 04:21
<@!681273808841474198> That's a good point though, I'll add optional `signing_root`s to the blocks signed at the end

**sproul** 04:21
(and attestations)

**sky.cactus** 04:40
> The max an attacker can do is get you slashed, which is ~1ETH under normal circumstances but can be up to 100% of your balance if the attacker gets a large number of other validators slashed at the same time
<@381589490130616320> is this slashing a one time thing, or can they repeat it?  If it is repeatable what is the frequency of repetition allowed?  Can one setup external monitoring/alerting with an unrelated node that can detect when the first slash occurs so I can intervene and roll keys?  If it is possible to monitor externally, are there existing tools for this?

**raulj** 04:42
Once a validator key is marked as slashed, it is marked for exit and will bleed funds until its status is EXITED and slashed set to true

**sproul** 06:14
<@!681273808841474198> I'd love your feedback on https://ethereum-magicians.org/t/eip-3076-validator-client-interchange-format-slashing-protection/4883/2

**alon.ssv.network** 07:34
> https://unvetica.com/eth-staker-community-call-10-secret-shared-validators-and-trustless-staking-pools/
> and a proof of concept: https://github.com/dankrad/python-ssv
<@!203220829473996800> Great to see interest in the SSV project. If anyone has time/ willing to contribute that would be great!

**trentmohay2268** 08:01
> <@!681273808841474198> I'd love your feedback on https://ethereum-magicians.org/t/eip-3076-validator-client-interchange-format-slashing-protection/4883/2
<@!602753420033785856> We've refactored our "ruleset" in web3signer to accomodate the concept of importing data which would otherwise conflict with existing data (or other data in the import file).
I.e. we import _everything_ in the import regardless of its validity (other than maybe an attestation where source>target) - thus our db may contain surrounded attestations, meaning you can resign neither the surroud-er nor the surround-ee...

**trentmohay2268** 08:03
Our DB supports a "null" signing_root - which effectively means we will never re-sign an artifact at that targetEpoch/Slot

**sky.cactus** 08:08
> Once a validator key is marked as slashed, it is marked for exit and will bleed funds until its status is EXITED and slashed set to true
<@311971895828283393> Is this something one case easily alert on?  What is the speed at which the bleed out occurs?

**sproul** 08:13
> <@311971895828283393> Is this something one case easily alert on?  What is the speed at which the bleed out occurs?
<@301186049323958275>  No, once you’re slashed it’s too late. Getting slashed is irreversible, the only thing you can do to minimise losses is to stay online until you are “exited” (validators are removed gradually, so you might have to keep attesting for a little while even after you’re slashed). Your balance then bleeds over the course of weeks until halfway through your ejection when a penalty proportional to the total number of slashings kicks in (this is usually the more severe penalty).

**sproul** 08:14
The exit delay is usually short (hours/days) but the bleed is long (weeks)

**sky.cactus** 08:14
Wouldn't the attacker continue to submit bad attestations during this time (while waiting to exit)?

**sproul** 08:14
Probably yes, but the extra damage would be marginal compared to everything else

**sky.cactus** 08:17
So if my key is compromised, I don't have to do anything to minimize losses?  If my node stays online and continues to attest, either it will succeed and minimize my losses, or the attacker will continue to attack and my staying online will just waste electricity but otherwise won't hurt anything.  Eventually I'll automatically exit (no human intervention required) and then at some point in the future after a human has rolled the keys and plugged the hole, I could join back in if I desired?

**sproul** 08:22
<@301186049323958275> Yeah. That’s right. I assume by “rolling keys” you mean switching to a new key with new ETH (your slashed+exited validator would need to wait until phase 1.5/2 to be able to transfer its balance anywhere)

**sky.cactus** 08:22
Oh, I can't roll keys until ETH 1.5/2?!

**sky.cactus** 08:23
I knew the ETH was locked into ETH 2, I didn't realize that I couldn't roll my keys until then!

**sky.cactus** 08:23
Good OpSec is to *regularly* roll signing keys... this seems like a bad idea to completely disallow key rolling...


### 2020-11-12

**raulj** 03:07
Hi <@!602753420033785856> , have we reached consensus on the questions raised in https://ethereum-magicians.org/t/eip-3076-validator-client-interchange-format-slashing-protection/4883 ?

**sproul** 03:07
> Hi <@!602753420033785856> , have we reached consensus on the questions raised in https://ethereum-magicians.org/t/eip-3076-validator-client-interchange-format-slashing-protection/4883 ?
<@!311971895828283393> More or less, I'm about to post a response

**raulj** 03:07
thanks!

**sproul** 03:18
<@!311971895828283393> just posted my attempt at a "consensus decision" https://ethereum-magicians.org/t/eip-3076-validator-client-interchange-format-slashing-protection/4883/10


### 2020-11-18

**trentmohay2268** 22:34
<@602753420033785856> at some stage (I think) there. was a concept that a gap IN an import is ok (i.e. no need to move watermarks) - however, there's a chance that what is being imported is the result of a prior import/export operation - meaning the gap is potentially "dangerous" :/
Eg:
* Blocks 1-40 are signed (watermark = 1)
* Import 50-60 (watermark = 50, as is moved up to the skip the gap between records, and imported data)
* export data
* Import data to new database (watermark is reset to 1, and ignores that 41-49 should not be signed)
Seems like, on import, the watermark must be moved up to the max value in the import, to be sure ...
Any thoughts?

**sproul** 23:29
> <@!602753420033785856> at some stage (I think) there. was a concept that a gap IN an import is ok (i.e. no need to move watermarks) - however, there's a chance that what is being imported is the result of a prior import/export operation - meaning the gap is potentially "dangerous" :/
> Eg:
> * Blocks 1-40 are signed (watermark = 1)
> * Import 50-60 (watermark = 50, as is moved up to the skip the gap between records, and imported data)
> * export data
> * Import data to new database (watermark is reset to 1, and ignores that 41-49 should not be signed)
> Seems like, on import, the watermark must be moved up to the max value in the import, to be sure ...
> Any thoughts?
<@!681273808841474198> Damn, that's a good point. The strategy I've adopted for Lighthouse is to _delete_ existing data from below the watermark on import, which feels a bit dangerous in itself, but does avoid this problem. I'm hesitant to recommended/require that in general however. An alternative would be keeping the data and exporting only from the watermark and higher?

**sproul** 23:30
Moving the watermark to the max value of the import would prevent us from dealing with the clock sync bug we saw on Medalla (and would reduce the interchange format to the single-message variant as used by Teku)


### 2020-11-19

**trentmohay2268** 00:12
Looks like we're going to track the lowest-block in an import, and after import completion, we update our low-watermark to the higher of the existing watermark or min-block in import.
For attestations, we're treating the source and target epochs as independent variables, and applying updating each watermark using the same logic (`max(current, min_import)`)

**ajsutton** 00:13
and exports exclude entries prior to the low water mark?

**trentmohay2268** 00:14
I haven't got to that bit yet - but I THINK it seems like a senslble option

**trentmohay2268** 00:27
wrt 'do not export below Low-watermark', it sounds like the right thing to do - and overcomes issues like a gap leaving a gap between signed and imported entries when re-exporting

**ajsutton** 00:31
Yep, its really the only way to ensure the semantics of the exported file match up with what you know.  Basically the earliest entry indicates the low water mark, so you have to omit anything before the low watermark in your DB.  You'd have to omit any attestation that has either the source or target below the watermark even if one is above.


### 2020-11-25

**trentmohay2268** 10:47
<@602753420033785856> I'm getting the interchange reference tests working with web3Signer, and had a few questions (and a favour) if I may?
1. The question - "allowPartialImport"- I'm assuming this means that all entries up to the problem entry should be imported?
The favour - can the ref test generated files be pretty printed? Would make life way easier when debugging what's gone wrong if the input is human readable. cheers 🙂


### 2020-11-26

**sproul** 00:20
In hindsight I think the `allow_partial_import` flag could be clearer. Its intention was to say: allow (but don't require) an implementation to import some subset of `.data`, because some of the entries appear to contain slashable data. Specifically: entries with slashable data can be skipped, regardless of ordering, and if skipped they should be skipped in their entirety. So an interchange like `{data: [good, bad, good, good]}` would import all 3 `good` entries, while omitting the `bad` entry and all parts of it.

My understanding of web3Signer's implementation was that you were planning to be as liberal as possible in what you accept, in which case you should ignore the `allow_partial_import` flag and just aim to always succeed on import (unless `should_succeed` is false, which is only the case in very few of the tests). A better test formulation would probably be to write `allow_partial_import_for: [Pubkey]`, but I'm loathe to change the format _yet again_.

And no worries about the pretty printing, I merged your PR and will update the generator to make sure tests are pretty printed in future 😊

**nishant0** 01:05
Hey <@602753420033785856> had a question on the EIP , was reading through it and noticed this condition 
```
Refuse to sign any block with slot <= min(b.slot for b in data.signed_blocks if b.pubkey == proposer_pubkey), except if it is a repeat signing as determined by the signing_root.
```
What is the reason for this being a min instead of a max ? If you do receive a block with a lower slot than your max slot, shouldnt you also reject it ?

**sproul** 01:12
Hey, thanks for reaching out. The idea here is to explicitly support signing around clock drift bugs. So if a validator accidentally signs some things in the far future, they aren't _completely_ blocked from signing new messages so long as they don't sign a surround. E.g. if the current epoch is 100, and I sign from 99=>200 (assuming 99 is justified), then I can keep signing 99=>100, 99=>101, 99=>102, until something ahead of 99 justifies, at which point I can't sign x=>y for x>99, y<200.

Implementations are free to use the maximum as a lower bound (and that's what Teku does), but they don't have to (Lighthouse uses the minimum).

**sproul** 01:14
Oh sorry, just realised you were asking about blocks 😅  The idea behind the block rule is similar. The minimum slot block in an import file represents the beginning of "known history", and it's assumed we have accurate info between that point and the end of the interchange file, so signing blocks in between (in case of clock drift) is ok.

**nishant0** 01:24
Ah ok that makes sense , guess this is an easy sanity check in light of possible clock drifts . Double signing proposals will still be caught later on with the assumption of accurate record history. Thanks for clarifying 👍


### 2020-11-30

**trentmohay2268** 01:19
<@602753420033785856> we updated web3signer such that signing below the low_watermark is completely forbidden - which means we're never going to pass the ref tests :/
Wondering if we can alter the concept of the reference tests somewhat - such that it is recognised that a signing _could_ happen, but is not required to?

**sproul** 01:26
I don't follow... signing below the low watermark _should_ be forbidden and that's what the ref tests test for. Are you setting the low watermark to the maximum entry from the import file? (a la Teku?) In which case this provision from the README applies:

> Your test-runner should attempt to sign a block with signing_root at the given slot from the given pubkey. The should_succeed field describes whether this signing should be accepted (true) or rejected (false). **Clients using a slashing protection mechanism that admits false positives may consider a rejection as success even if should_succeed is true.**

[emphasis added]

**sproul** 01:27
returning `false` when attempting to sign _any_ message would technically be compliant with the ref tests

**trentmohay2268** 03:02
ok - trying again 🙂 RE-signing below the watermark is currently forbidden - i.e. if we sign Block-3, then import from Blocks 5-7, web3signer would update its watermark to 5, and never sign below this value (not even 3)

**trentmohay2268** 03:03
👍 I just re-read your bolded comment 🙂

**sproul** 06:24
Hmm, I didn't think the tests required re-signing below the lower watermark. That would be a bug. Which test case does that?

**trentmohay2268** 23:57
could well be a mistake in our code 😉

**trentmohay2268** 23:57
I'll look into it today and get back to you


### 2020-12-01

**sproul** 01:16
awesome, thanks

**sproul** 01:16
could be a mistake in the tests too 😉

**sproul** 01:16
(hopefully neither 😬 )

**trentmohay2268** 02:17
Ok - resolved 🙂 It was our end

**sproul** 03:48
😅  Glad the tests are effective!


### 2020-12-14

**sky.cactus** 04:02
I believe this has already been answered, but I have forgotten (sadly): Can I deposit and withdraw-to an ETH1 contract wallet?

**sky.cactus** 04:04
I know I'll need a secp256k1 private key for validator signatures, which IIUC cannot be rolled/changed (which makes me very sad).  Assuming I can deposit/withdraw from a contract wallet, do I need any other private keys to be a validator besides that?

**sproul** 04:23
It's in the process of being supported now via https://github.com/ethereum/eth2.0-specs/pull/2149

**sproul** 04:25
The (fixed) voting key is the only key you'll need to be a validator (apart from your withdrawal address). It's a BLS12-381 key though, rather than a secp256k1 key

**sky.cactus** 04:26
Today I only need a single BLS12-381 key (validator key), or after that linked PR is merged and implemented that is all I will need?

**sproul** 04:27
Right now you also need a BLS withdrawal key

**sproul** 04:27
but it can be kept in cold storage

**sproul** 04:28
Once that PR is merged you can use an Eth1 address+key in place of a BLS withdrawal key

**sky.cactus** 04:28
Is there any chance that validator key rotation will be added prior to Phase 1?

**sky.cactus** 04:29
e.g., a way for the withdraw address to post a transaction to Ethereum mainnet that changes the validator public key that is allowed to sign validations.

**sproul** 04:31
I guess it could be, but there's no design fleshed out (not even an issue on the eth2.0 specs repo AFAICT)


### 2020-12-15

**ralexstokes** 23:13
the thing likely to give the most general utility that also lets you rotate validation keys like that would just be beacon chain transfers

**ralexstokes** 23:14
which there is some work to spec + deploy


### 2021-06-15

**sproul** 12:57
Regarding slashing protection (EIP-3076), I would like to propose a change to the standardised tests and I'm looking for input from implementers. There's an issue with the interaction between `allow_partial_import`, duplicate pubkeys, and slashable attestations

https://github.com/eth2-clients/slashing-protection-interchange-tests/releases/tag/v5.1.0-alpha.1

cc <@!340345049063882753> <@!570268431522201601> <@!311971895828283393> <@!681273808841474198> <@!688748669268132001>


### 2021-06-21

**sproul** 05:48
I've released the above changes as v5.1.0 (including the rename from `allow_partial_import` to `contains_slashable_data`). Let me know if you have any issues with it

https://github.com/eth2-clients/slashing-protection-interchange-tests/releases/tag/v5.1.0


### 2021-09-19

**for3ternity** 16:51
i have a research idea for key management
i believe we should work together with all
so i propose that big tech companies can participate in a network where you say you must complete 2fa with 3 of say 100 to choose from 
and only then will your vault open up
because no hacker can reach 3 vaults
easy

**for3ternity** 16:51
also make sure the client you access the vault is not compromized of cours

**for3ternity** 16:52
this makes security easy

**for3ternity** 16:52
i.e. utilizing the big players for secure storage of keys
like nuclear keys

**treyzania** 17:58
I certainly would not trust corporations to protect nuclear codes even if you needed to corrupt multiple parties simultaneously

**treyzania** 17:59
but for scenarios with less *apocalyptic* failure modes I suppose that wouldn't be terrible

**treyzania** 18:00
But you could do this today fairly well, just shamir a key into different parts and store it on google drive, onedrive, dropbox, whatever others

**treyzania** 18:00
rclone could help


### 2021-09-21

**ghosts_in_the_code** 18:31
Interesting idea.
Can combine with a hardware wallet that does the secret sharing for you.
https://trezor.io/shamir/

**treyzania** 18:33
What's your goal here? I thought the idea you were proposing was secure cloud backup of keys

**ghosts_in_the_code** 18:34
avoiding generating keys on your computer or writing custom code for it

**for3ternity** 18:35
Ths is one way yeah

**treyzania** 18:36
The difficulty there is that the computer that you use to upload the keys to the cloud services ends up being the weak link

**ghosts_in_the_code** 18:36
yup was gonna say

**for3ternity** 18:36
You can do that from the live usb

**ghosts_in_the_code** 18:36
might not be significant improvement in security

**ghosts_in_the_code** 18:36
but easier to use

**for3ternity** 18:36
No risk

**treyzania** 18:37
Not if the hardware itself is corrupted

**for3ternity** 18:37
Then you can’t trust anything

**for3ternity** 18:37
Build your own pc

**treyzania** 18:37
You'd be better off renting safety deposit boxes in different banks in different locations and putting keys written on steel there

**treyzania** 18:38
The hardware can still be corrupted

**for3ternity** 18:38
Hmm yeah. But not likely

**for3ternity** 18:38
Ok so

**treyzania** 18:38
It is actually *known to be corrupted* if you use an Intel chip

**for3ternity** 18:38
You need to wirthdraw money some time

**for3ternity** 18:39
So you Have to use the mnemonic

**ghosts_in_the_code** 18:39
agreed, would still be useful to generate keys and split on a hardware wallet

**treyzania** 18:39
^ yup

**for3ternity** 18:39
So according to your logic ethereum shouldn’t even be digital

**for3ternity** 18:39
You need to enter that mnemonic somewhere some days

**for3ternity** 18:40
So a live usb is just fine for most

**for3ternity** 18:40
My security is much less than that

**for3ternity** 18:40
Actually right now

**treyzania** 18:40
That's not at all what I said

**ghosts_in_the_code** 18:40
p.s. if intel really wanted to rob ETH via a chip bug im pretty sure they could no matter what we do

**for3ternity** 18:41
Probably

**for3ternity** 18:41
Ok

**treyzania** 18:41
That's *why* we use a blockchain that's publicly auditable

**for3ternity** 18:41
Another factor is cameras

**ghosts_in_the_code** 18:41
hardware isnt auditable :p

**for3ternity** 18:41
In the future mini big cameras

**for3ternity** 18:41
When you enter your mnemonic

**for3ternity** 18:42
Watch out for them 😂

**treyzania** 18:42
Dedicated hardware wallets do have a small enough attack surface that it is actually possible to audit them

**for3ternity** 18:42
Could be a real problem

**treyzania** 18:42
With effort

**ghosts_in_the_code** 18:42
audit a model piece or the piece you purchase from a store?

**treyzania** 18:43
Both, you'd want to do random samples from every batch

**treyzania** 18:43
Have independent third parties auditing them

**ghosts_in_the_code** 18:44
seems a lot more expensive than running a full node :p

**ghosts_in_the_code** 18:44
but yeah i agree with you

**treyzania** 18:44
Huh?  Running a full node is unrelated to key management

**ghosts_in_the_code** 18:45
fine. we were talking of auditability of software v hardware ig

**ghosts_in_the_code** 18:45
.

**ghosts_in_the_code** 18:46
software is easier to audit and easier to verify somebody else's claims

**ghosts_in_the_code** 18:47
hardware wallet even if somebody does independent testing you cant verify their claims - either way

**treyzania** 18:47
When I was getting at with that is if you want to steal someone's funds through like that you're not going to be doing it by attacking every blockchain node


### 2021-09-29

**zkdid** 21:27
how much of a security risk do you think there is with generating keys on computers, I am asking because I am in the middle of a discussion about keys in the wthdrawal-method group and I am questioning in my head how safe the node withdrawal keys are when generated and typed back in to the CLI, I know they say turn off the net when you generate the key, but is there not a log, is the CLI encrypted, how would one know if there was a key logger on your PC or Mac, and as I say, what logs are stored after the generation? the issue here is when the key is generated you are asked to type it back into the CLI if my memory serves me correctly twice, does that leave room for a security issue?

**caseygardiner** 21:50
I would 100% go with an airgapped machine for ultimate protection.

**zkdid** 21:51
Well the launchpad suggests switching off the internet, air gappped would have to be like a throwaway machine? If the machine is not airgapped, is that a security issue for Ethereum POS?

**caseygardiner** 22:12
On a uncompromised machine, using a safe connection, key creation isn't going to be much of a security risk. The potential risk comes from deviations with the perfect solution being an airgapped "throwaway".

**zkdid** 22:14
haha i saw the edit, but it was a good edit 🙂

**zkdid** 22:14
thanks for your input, jokes asside, grateful to you, have a good evening


### 2021-10-02

**for3ternity** 11:42
a live disk should be fine imo <@!876973674564030504> 
i use debian, and it naturally isnt connected to anything network on boot

**zkdid** 22:29
Hi thanks for your reply, what do you mean exactly, initially I wondered if it was better to run the CLI from DOS, or the equivalent for mac. I now believe a hardware device should be developed fo this exact purpose, computers are a security vector in themselves?


### 2021-10-03

**for3ternity** 04:15
Could be but not very likely imo

**for3ternity** 06:18
Some would agree with you.


### 2021-10-04

**zkdid** 20:06
Well I just switched off the net, but truthfully was wondering if I should have used a PC and used DOS before booting Widows to get below the OS layer, I use Mac by the way, so I just switched off the net and run the CLI, but wondered what went in to the logs, was the CLI encrypted? and how would I know if there is a key logger as the CLI specifically asks you to type the Key back in to confirm you wrote it down properly. I am asking as I am studying some security theories. Thanks for your time.


### 2021-10-19

**zkdid** 11:02
Biometric private keys, I believe we need a way to stop bad actors using stolen or breached keys, is this feasible using DID, even if it is optional? My feeling is this could be retrofitted because a thief would be crazy to try and add biometrics to a key because he/she/they would be doxxing themselves. Face ID Biometrics seems to make sense, can this be possible?

**jgm** 11:06
Biometrics should *never* be used to generate private keys.  Far too low entropy, and too easy to copy.

(They could be used to generate an identifier perhaps, although the entropy problem still exists.  But that's a different discussion.)

**zkdid** 11:14
do you think  there could be an option to secure keys more, I would like to think we could stop bad actors from using stolen or breached keys, I find the ethos of, you lose your key your problem a bit disturbing, you couldnt do that in the real world it is not workable and illegal, for example if you dropped the keys to your house, no way should the person who finds them be able to steal your house, and thankfully laws are in place to stop that. Sadly I dont think the private keys especially for nodes are secure enough and I would like to think there could be ways to make them more secure, in the long run, not only for the owner of the key but also the security of the network! its a win win, if some want anonymity than fair dos but it would be cool if its a choice, that way stolen, lost or breached keys could be identified, I think its a serious issue that needs to be resolved for the future of crypto in general, thanks for your reply btw 🙂

**zkdid** 11:16
just one other thing Apple and other phones are using Face ID for Apple pay so I am guessing it must be pretty secure, you think face ID Biometrics is not secure?

**carlbeek** 11:21
agree with <@!144468805697929216> here, it's not workable without trusted 3rd parties.

faceID works because apple controls the interface so you can't brute-force against the underlying keys, only by putting lots of faces in front of a phone.

the entropy in a biometric auth system is very low. part of this is because it is hard to identify many distinguishing physical features. the other part is because you need to allow for physical changes over time & measurements.

also, biometrics cannot be revoked or reissued, you'd be permanently tied to a set of keys.

**jgm** 11:23
"I need to change my private key; please could you punch me in the face?" 😄

**carlbeek** 11:23
the 5$ wrench key-reset 🤣

**zkdid** 11:24
well that is the issue, what stops someone coming round my house, pointing a gun at my head and saying hand over the keys to your nodes, then what?

**carlbeek** 11:25
i'll be taking your fingerprint off a glass at a bar, now i have your keys FOREVER

**jgm** 11:25
Lots of things you could do.  For example, have an HD mnemonic with a little bit of crypto in it, and the majority in a separate seed with the mnemonic and a "25th word".

**potuz** 11:26
There are contracts with social recovery

**potuz** 11:26
Secret sharing

**potuz** 11:26
Etc

**zkdid** 11:26
mate if some one stuck a gun to my daughters head you think i would play games I would give the keys over dude

**zkdid** 11:27
But I am being told I cannot identify myself to my node withdrawal key and we need to find a fix, we really do!

**jgm** 11:27
Then you have your answer.

**zkdid** 11:28
no the answer is to add another layer of security so they cant use the key

**zkdid** 11:28
and I can prove its mine

**jgm** 11:29
The difference between "I'm not giving you my key" and "here is my key but you can't use it" seems a subtle one to explain to someone holding a gun.

Your issue is not to have a system where you can't use your key, but to be able to convince the attacker that you can't use it.  In many ways, you are better off with a system where you can trade your funds for your safety easily.

**zkdid** 11:29
but its the protocol which has the flaw because you cannot identify a bad actor from a good actor

**carlbeek** 11:29
in a system where someone might not take your finger just in case

**jgm** 11:30
Of course you can't.  Because "good" and "bad" are totally subjective.

**zkdid** 11:33
but there is an owner, I am going to explain because it seems I have little choice as the bug bounty and security at Ethereum did not want to respond, the deposit contract is legally binding between two parties, this must not be taken for granted, because Ethereum has used the term contract but not understood the implications legally by doing so, I have two contracts with my nodes, its not between my key and my node, this distinction needs to be understood because it opens some litigation issues!

**jgm** 11:35
The deposit contract says "give us your Ether and we will generate a message stating that we have received it".  You are one party, and the smart contract itself is the other.  Doesn't seem to be a lot of ambiguity there.

**zkdid** 11:36
the point is I can prove ownership and my Barrister says Ethereum is a trustee and has a legal obligation to protect my assets, I think you might be surprised that there are laws in place already to protect me as a consumer

**zkdid** 11:37
the point is, no one wants things to get to that point, what we need to do is find a way to protect the ownership of stolen keys

**jgm** 11:38
You passed ownership to the deposit contract, which was your part of the deal, and the deposit contract generated a message, which is its part of the deal.  That's what you signed up for when you created the deposit transaction.

**carlbeek** 11:39
wut?

the only way to prove ownership is to verify who can verify a signature. call ethereum whatever you want, it doesn't care it is a protocol.

**zkdid** 11:39
you guys should read this if you havent already https://forum.makerdao.com/t/self-insurance-fund/10563

**zkdid** 11:40
Carl, the issue here is you guys are coders and not lawyers and sadly, I do not wish to be rude but you guys don't understand the legal implications and that link i posted above will give you an idea of what issues lay ahead

**carlbeek** 11:41
who do you think (legally) is the custodian of the responsibility for lost validator keys?

**zkdid** 11:43
funnily enough, EF, Client teams and Devs, read the link above, do you think they posted that for a laugh?

**zkdid** 11:44
a solution must be found its the most logical answer

**zkdid** 11:51
This is what my Barrister says who is one of the top UK/Jersey chambers, all I want to do is find a solution, but Devs need to be aware that the situation may not be what you think:

Whilst your documentation offering access to Nodes has been drafted so as to elude being treated as a form of prospectus or offer document, he has said that it is similar in its objectives and potential effects, and is therefore likely to be treated as a prospectus in certain jurisdictions where the approach is made, with damaging consequences to Ethereum for restitution of money had and received and worse a form of unregulated offer to the general public in the nature of deposit taking.

it is possible that Ethereum may be a constructive trustee of the Fiat money deposited with it, and already be under a duty of care. 

Ethereum protocol and deposit contract is bound by law to protect my assets, the legal definition he used for litigation was “Money had & Received” it is related to the legal governance of torts, constructive remedies, and Quasi-Contracts.

**killari.** 12:04
which countries law are you applying and how they plan to enforce it in other countries?

**zkdid** 12:04
did you read the Maker DAO link?

**killari.** 12:06
not all of it

**zkdid** 12:06
but you understood it suggests there is legal issued which until recently may have not been properly explained to Devs?

**zkdid** 12:07
the solution is simple, fix the loophole that is left wide open for fraud

**killari.** 12:07
that sounds like they are scared of possible legal actions

**killari.** 12:08
hmm whats the loophole that is left open for fraud?

**zkdid** 12:09
that EF or the protocol is not willing to identify the legal owner of a key and is suggesting they will allow a bad actor to use it for theft and fraud

**zkdid** 12:09
I am talking about the nodes in particular

**zkdid** 12:10
there is a contract, and there is 100% ways to identify the lawful owner, if a solution is not found, it leaves a loophole wide open for theft

**toff9** 12:16
Keep your mnemonic in a safety deposit box at a bank I guess. They will check your ID to let you access it, they would probably even DNA test you if you asked for it as a condition of access. 
I don’t quite understand how someone gets all that way to validating without knowing the deal.

**killari.** 12:16
isn't those identified in the court?

**killari.** 12:16
if your key is robbed, take that to police and they investigate it and make it as right as they can?

**zkdid** 12:17
the point is you guys need to close the loophole, the police cannot do that for you!

**zkdid** 12:17
the simple solution is to plug the hole

**killari.** 12:18
you can go to complain to police when you are robbed, isn't that how it works with other stuff too?

**toff9** 12:18
Do you have a GitHub? It would be interesting to see how the biometrics thing works

**toff9** 12:19
I have a twin tho so im very keen to not use Face ID. That little pick can open my phone as it is

**zkdid** 12:19
when a contract is in place EF is a trustee, did you not read what I posted, nothing has been stolen because nodes are locked, but right now we know over a 1000 keys are lost, missing stolen, the true number is unknown, so you have over a year to mitigate the theft, thats the point!

**pietjepuk** 12:19
Why is the EF a trustee?

**pietjepuk** 12:20
The EF is not in control of Ethereum, that's kinda like the whole point of all this

**zkdid** 12:20
for the sake of a repost sorry everyone:

This is what my Barrister says who is one of the top UK/Jersey chambers, all I want to do is find a solution, but Devs need to be aware that the situation may not be what you think:

Whilst your documentation offering access to Nodes has been drafted so as to elude being treated as a form of prospectus or offer document, he has said that it is similar in its objectives and potential effects, and is therefore likely to be treated as a prospectus in certain jurisdictions where the approach is made, with damaging consequences to Ethereum for restitution of money had and received and worse a form of unregulated offer to the general public in the nature of deposit taking.

it is possible that Ethereum may be a constructive trustee of the Fiat money deposited with it, and already be under a duty of care. 

Ethereum protocol and deposit contract is bound by law to protect my assets, the legal definition he used for litigation was “Money had & Received” it is related to the legal governance of torts, constructive remedies, and Quasi-Contracts.

**killari.** 12:20
if the keys are lost, then the funds are lost, if they are stolen, you should report to police

**killari.** 12:20
I dont think ethereum runs on UK? so not sure what UK has to do with this

**killari.** 12:21
there is also no Fiat money deposited on Ethereum

**zkdid** 12:21
this is a global issue. are you suggesting you think the protocol and Devs are untouchable and can just allow billions to be stolen and there would be no repurcussions?

**killari.** 12:21
nobody is untouchable

**killari.** 12:22
they dont allow billions to be stolen, contact the police if you are robbed

**pietjepuk** 12:22
Go look at EIP-999 and the whole drama around that if you want to see how much power the devs have over recovering lost funds.

**zkdid** 12:23
but we are talking about custody of funds on a node, not lost keys to wallets, it is not the same, contracts are in place, there are legal owners, they must be identified to mitigate theft and fraud!

**pietjepuk** 12:23
a node?

**pietjepuk** 12:23
do you even understand how all this works

**zkdid** 12:24
do you understand law?

**pietjepuk** 12:24
I would say so yes. You're asking for some entity that is not in control, has no power of decision making, you never made any contract or agreement with, to be held liable for lost funds.

**pietjepuk** 12:24
Imma say that not gonna fly

**zkdid** 12:25
well let me assure you your wrong

**pietjepuk** 12:25
Go prove me wrong in some court then

**zkdid** 12:25
what is a Deposit Contract if it is not a contract?

**Deleted User** 12:25
no you are.

**pietjepuk** 12:25
UK and US systems are based on precedent, so go establish one

**zkdid** 12:26
it may come, why dont you guys instead of being defensive think! shit, maybe there could be some truth in this we should find a solution!

**pietjepuk** 12:26
The contract in this context is _not_ a legal contract, as you have been told many times before.

**zkdid** 12:26
yes but what you just said is illegal, I know that as I have taken legal advice!

**killari.** 12:26
which country?

**pietjepuk** 12:27
Again, good luck with that. Then do not get involved with Ethereum if you think you can be held liable for doing so

**killari.** 12:27
its a program

**zkdid** 12:28
strange that the devs dont want to find a solution? can you explain why?

**pietjepuk** 12:28
because there is no problem to begin with

**killari.** 12:28
I dont think there's a good solution

**zkdid** 12:28
you have to find a way to allow owners of the keys to identify themselves its not that complicated

**killari.** 12:28
this sounds really complicated

**zkdid** 12:29
instead you want to leave the keys wide open to abuse?

**killari.** 12:29
we already have private keys for that

**killari.** 12:29
they are private keys, they are only wide open if they leak

**zkdid** 12:29
private keys have owners, Devs here say they cannot be identified, I can prove you wrong

**killari.** 12:30
prove us wrong

**zkdid** 12:30
well my nodes have my company name on them for starters!

**killari.** 12:30
private keys dont have company name on them

**zkdid** 12:30
let alone the KYC I used with coinbase

**zkdid** 12:30
the node does

**pietjepuk** 12:30
what node is this?

**Deleted User** 12:31
you set up a node without understanding how Ethereum works?

**killari.** 12:31
the person who stole your keys also can have nodes?

**zkdid** 12:31
i dont need to dox myself to you, we can change the graffitti on a node, mine have my company name on them

**killari.** 12:31
how do we know you didnt sell the keys?

**zkdid** 12:31
are you suggesting I am lying?

**killari.** 12:32
you could be

**killari.** 12:32
there's a lot money at stake

**killari.** 12:32
I thought you were supposed to prove us. If you can lie to us, thats not really proving anything

**zkdid** 12:33
well that would be foolish, I am not lying and yes I have a lot of money at stake, so its not something I would sit by and just accept, also it just happens that I use one of the best Barrister Chambers in the UK who advise the UK government so if you think my barrister does not know the law that would also be foolish

**pietjepuk** 12:33
"I am not lying" - said every liar ever

**killari.** 12:34
then take the case to court and see what they can do about it. That sounds like the right path?

**zkdid** 12:34
well first off if someone purchased them from me they would have a reciept right, I would also have to declare the money, are you now suggesting I am commiting tax fraud?

**killari.** 12:34
no, you dont need receipt for that

**killari.** 12:34
I dont know UK's tax law to answer (assuming you are from UK)

**zkdid** 12:34
yes I am

**killari.** 12:35
but yeah, breaking UK's tax law to rob multiple nodes worth of nodes is still profitable I would think?

**killari.** 12:37
the issue that its very difficult to prove who is the right owner. The private key is there to prove the right owner, if multiple people own the private keys, then according to the protocol, they both are owners

**zkdid** 12:37
right, I will leave you to ponder the situation, rest assured my barrister is correct:

By not allowing me to prove ownership of my key is not protecting my ownership or consumer rights and my asset which is under general and contractual law and this one oversight could facilitate theft and fraud. He also made it clear that the jurisdictional issues involved are not clear legally and that that could; render Ethereum, its Client Devs, and people connected with it personally liable in legal jurisdictions outside Switzerland despite the Foundation being registered there.

**killari.** 12:38
if they are right, you should take it to the court and win it easily

**zkdid** 12:38
please find a solution, dont see me as an enemy I am a stakeholder and investor into your project, I am trying to help us all!

**killari.** 12:39
taking to court is not making you an enemy, its getting right resolution for all

**zkdid** 12:39
if it was only me I coud understand your point, but what if its 1000's or tens of thousands

**killari.** 12:39
UK proably have class action lawsuits? you could start one?

**pietjepuk** 12:40
How to protect myself from a malicious or incompetent law system that wants to steal my funds though?

**djrtwo** 12:40
<@876973674564030504> this is off topic. If you continue talk about lawsuits related to key loss, I will kick you for 24 hours

**zkdid** 12:40
but the solution is to not allow the theft to take place, even if a dickhead like me has his key stolen, you realise there is a staking company that have lost over 1000 keys right

**killari.** 12:41
do you have source for info about that? I havent heard about that

**zkdid** 12:41
you always say that, then please put me in touch with the entity or department responsible

**zkdid** 12:41
look up lost keys stakehound

**killari.** 12:42
oh, I thought they lost keys for ETH, not for beacon eth

**jgm** 12:42
<@!876973674564030504> I'm afraid you are misunderstanding the terms of the contract you agreed to when you carried out a deposit.  UKJT stated (note this was an opinion not the law, although it does carry significant weight) that a smart contract has many similarities to a traditional contract, and can indeed carry the force of law.  However, you don't get to make up the terms of the contract.  The deposit contract has very clear terms, explicit and laid out above in my previous text.  By sending a signed transaction (also note that UKJT stated that a signature does have legal force) you agreed to those terms.

Regardless of the provenance of the contract, you cannot add terms that you think should be to it after the fact.  You think the contract says one thing, and in fact it says another.  There is no work to be done to "fix" lost keys because they do not fall under the remit of the contract.

**killari.** 12:44
(my last comment regarding this). This depends on the countries laws. In many countries you cannot make person to sign any kinds of agreements, some agreements are simply illegal even if both parties agreed on them.

**jgm** 12:44
(Figure we're talking UK law here.)

**zkdid** 12:45
grateful for your input, the point is there is huge ambiguity and the law is on my side, you agree I can identify myself to my keys? djrtwo wants to ban me again, security@ has blanked so has bounty@ so who do I talk to? please, I ask two things, you guys work on a solution, and please give me contact details of someone office entity to talk to? thats all I ask, I said i didnt want to discuss this publicly but I am being left no choice

**zkdid** 12:48
but thats not good man, you understand the implications of that, hence yes this needs to be discussed and damn it I am part of the Etherem family, you think i want to cause you guys shit? no way! but I do need to find a solution, and I am helping you by getting legal advice because the chambers I use are one of the best in the UK, not some young kids that just got a degree in law

**jgm** 12:48
There really isn't any ambiguity ,you are just thinking that there is.  The terms of the deposit contract have been fulfilled.

(And to be very clear, the law is not yet on anyone's side.  There is no legislation in the UK regarding the legal state of smart contracts.  The UKJT statement is as close as it gets.)

**zkdid** 12:48
sorry my Barrister entirely disagrees and went as far as using the word fraud

**toff9** 12:49
I’d love to see this in a court room.

**zkdid** 12:49
i wouldnt

**zkdid** 12:49
and trust me neither would you because it does not help any of us

**jgm** 12:50
The UKJT statement was chaired by a Law Lord (Sir Geoffrey Vos).  I'd go with that over a statement from an unnamed barrister.

But this is all going very much "my dad is bigger than your dad."  I'll stop now.  <@!876973674564030504> if you think you have a case you're going to have to take it up through the appropriate legal channels, no-one here is able to help you.

**toff9** 12:51
Legitimately, it would interest the absolute hell out of me to see a class action. Coins be damned, absolutely worth it. Keep me posted in a dm.

**potuz** 12:54
as far as I can see what <@!876973674564030504> is doing in these channels is gathering legal arguments towards a possible suit in case the hackers that took his keys are succesful. Regardless of the validity and final outcome of such a process, being named in one is already a headache enough. So I suggest anyone, but specially those that are actually identifiable, and most if they are in the UK, from abstaining on commenting on the topic, any comment at all may bring you headaches if you are served with an order to testify, etc.

**zkdid** 12:55
all i want is for you guys to protect your investors, it saddens me that I come up against a brick wall at every turn. and Toff9, please scroll back up and read the Maker DAO post, ironic it was posted a few days after I submitted a 14 page letter to security@ and bounty@ maybe just a coincidence.

Potuz, I want to find a solution, you guys are the Devs

**djrtwo** 12:55
Kicking you <@!876973674564030504>


### 2021-11-13

**r19710683** 19:07
<@291925846556540928>

**r19710683** 19:08
@Tobes#7394


### 2021-12-03

**jacknelson** 23:07
<@&595685821026271242> pls ban <@!663587347815727124>


### 2022-02-02

**Deleted User** 07:57
<@&595685821026271242>


### 2022-07-06

**nimrodyo** 14:30
Hi mates,
Trying to understand  why do I need to upload the "deposit_data" file generated by the "staking-deposit-cli", according to the code the "deposit_data" file contains my secret creds  for the staked ETHs.

**pietjepuk** 15:06
it does not contain any secret stuff

**pietjepuk** 15:07
It contains your public key, your withdrawal credentials (or address), i.e. all information that needs to be processed publicly by the deposit contract and the beacon chain.


### 2022-08-17

**sky.cactus** 12:57
Has there been any thought/consideration on whether it is possible to make the ETH yields from staking withdrawable via ZK proofs of some kind that would allow people to withdraw to a fresh account that is unlinked to the validator?

**ralexstokes** 13:41
you want a zk proof that some eth can be withdrawn but it is not clear from which validator?

**ralexstokes** 13:41
i think the set of validators is small enough that it will be hard to provide any privacy on withdrawals

**sky.cactus** 13:43
Yeah, that would be ideal.

**ralexstokes** 13:43
yes but the anonymity set is too small for that to be helpful

**sky.cactus** 13:43
Why do you think it would be too small?

**sky.cactus** 13:44
Do we have a rough estimate of how many individual actors are staking?

**ralexstokes** 13:44
bc there will only be like 16 withdrawals happening at a given time over a set of roughly ~500k

**sky.cactus** 13:45
Ah, your concern is that exits and withdraws will be temporally close to each other, thus one can correlate exits with withdraws?

**ralexstokes** 13:45
not even correlation

**ralexstokes** 13:45
it will be 1:1

**sky.cactus** 13:45
You can exit without withdrawing though right?

**sky.cactus** 13:45
One can imagine that if there was a mechanism for withdrawing anonymously people may choose to exit and then wait before withdrawing.

**ralexstokes** 13:45
not really

**sky.cactus** 13:46
Hmm, you can exit today though and you *cannot* withdraw today.

**sky.cactus** 13:46
This implies to me that one can exit without withdrawing.

**sky.cactus** 13:46
Or is the tentative plan to remove that ability once withdraws are implemented?

**jgm** 13:46
Withdrawals are triggered automatically if the validator meets the correct state (i.e. is withdrawable and has a destination for the funds).

**ralexstokes** 13:46
so technically but it’s not the preferred route

**ralexstokes** 13:46
eg future guidance will be to set an EL address

**jgm** 13:47
The only reason that validators don't withdraw today is that the functionality is not in place.  They are sitting in the "withdrawable" state and once the protocol is updated to handle it, they will withdraw according to the spec.

**sky.cactus** 13:47
Hmm, I see.  Well, if we wanted to provide anonymity on withdraws then we would need to make it so withdraws were separate from exits.

**ralexstokes** 13:47
then privacy-wise it’s just like depositing or withdrawing from any other smart contract

**sky.cactus** 13:48
So we would both need to make it so withdrawing requires submitting a "proof of being in withdraw queue", and we would need to make it so that the withdraw queue isn't pumped automatically.

**jgm** 13:48
In theory there could be a `0x02` withdrawal credential that batched up a bunch of withdrawals in to a proof to attempt to provide privacy, but not sure how the rest of the components would make it on to the chain to build the proof.

**ralexstokes** 13:49
and i would guess the anonymity set is too small in those schemes to be helpful

**sky.cactus** 13:49
FWIW I'm not proposing we build something like this prior to withdraws being implemented.  I'm trying to think long term if it is possible/reasonable to enable anonymity of staker withdraws (and maybe deposits too).

**ralexstokes** 13:49
sure

**sky.cactus** 13:49
One could imagine people depositing without any intention of staking, only to help build the anonymity set and to eventually withdraw anonymously.

**ralexstokes** 13:50
and i would also strongly oppose putting more than the minimum amount of complexity into the base CL

**ralexstokes** 13:50
they could

**sky.cactus** 13:50
Yeah, I think that is a fairly reasonable argument.  However, I am starting to lean more and more toward anonymity needing to be in the base layer these days.

**sky.cactus** 13:50
And that privacy is worth the complexity.

**sky.cactus** 13:51
I'm not super hard-lined on that for Ethereum at the moment, but I do think it is something that we should be considering and evaluating at least.

**jgm** 13:52
Being able to withdraw to an arbitrary address hidden behind a ZK-proof provides the ability for issued (non-tainted) ETH to be made available to new addresses, which certainly is of interest.  Not sure about deposits and validator operations, though, because validators are only really pseudo-anonymous at best (as per thread in other channel regarding tracking validator operations, let alone all of the footprints left by client implementations, propagation delays and more).

**sky.cactus** 13:57
My initial thinking here would be something like:
Validator can deposit from an ETH1 account but the new validator public key wouldn't be directly associated with the deposit, it would just be that now there exists a valid validator key that didn't exist before.
When validating, you would prove that you are allowed to validate (you have a deposit/enter and you don't have an exit) but you wouldn't reveal your key or the deposit address.
While validating, your validation would all be just pseudoanonymous like now, so your performance would be tracked as it is today.
When you exit, you go into a withdraw queue.
When you exit, you submit a proof that you are in the withdraw queue and haven't exited yet but you wouldn't state which validator you were.  We would need to make it so you can split your withdraws into pieces and choose not to withdraw all at once.

**sky.cactus** 13:58
Plus some other features like the ability to declare a withdraw address at deposit time (and maybe update it as well) such that the validator cannot withdraw to an arbitrary address (provides users security in that they can define a contract as their withdraw address rather than an EOA).

**jgm** 14:01
I suspect that anything like that would blow up the size of the beacon chain. It's only as small as it is due to attestation aggregations, and they require to know which committee members have voted for what and that all ties back to the validator's public key and signatures based on the related private key.  Anything proof system would, as far as I am aware, make it impossible to aggregate votes and would make the chain non-viable in terms of running on anything other than top-end hardware with 10s of TB of disk.

**sky.cactus** 14:10
Arguing for keeping the state size small is certainly reasonable.  I wonder if there is any magic we can do to aggregate this state somehow so it doesn't need to be grow unboundedly?


### 2022-08-31

**alon.ssv.network** 10:47
Hi everyone, question about DKG.

A validator is created via DKG, specifically in the context of DVT where the depositor doesn't have access to the shares.
It's pretty obvious that the deposit data needs to be pre-signed but should and voluntary exit be pre-signed as well?
If the exit is pre-signed it means that the depositor can always exit the validator regardless of what happened with the DVT operators.
Your thoughts?


### 2022-09-01

**yokem55** 02:55
Pre-signed exits are just like any other validator signature and do work as a fallback if the operator(s) go rogue in some way or the funder of the validator wants to arbitrarily exit. That said, they are sensitive bits of info that require a trusted party to hold them and not disclose or lose. And, they are only good until the hard fork after the next. So, an exit signed now under Altair would expire after Capella activates. That means they need to be refreshed at each fork, or exercised before expiration.


### 2022-11-30

**sky.cactus** 10:17
Can you not predictively sign a Capella withdraw today?  Does it need to sign over information that isn't known yet?

**jgm** 10:32
The mainnet Capella fork version, although given previous fork versions (and the spec to date) it should be comfortably guessable.


### 2022-12-02

**fomochain** 05:47
Please correct me if i send message to incorrect channel.

Should I use a smart contract address as withdrawal credentials during creating validator data process? 

And when i want to exit staking properly, which private key to sign transaction to withdraw my ETH? Is it the private key to generate the pubkey which is used when deposit 32 ETH to Etheruem Smart contract OR the private key that generate the address used for withdrawal credentials?

**sky.cactus** 06:19
Wrong server.  😄  https://discord.gg/eEY3ZJNZ

**fomochain** 06:41
thank you.


### 2023-01-16

**jonaburg** 13:10
using teku voluntary-exit --validator-keys=/path/to/key.json:/path/tpo/secret.txt seems to hang for me, any idea what could cause tihs?


### 2023-01-26

**samlafer** 21:51
The `staking-deposit-cli` creates keystores with version=4, like
```
{
    "crypto": {
        "kdf": {
            ...
        },
        "checksum": {
            ...
        },
        "cipher": {
            ...
        }
    },
    "description": "",
    "pubkey": "b710b415137954ce322368210e4c3de039ec655c652c4af9ad7d1eec2eeb03cfcfa3c2903d8c30abefcc7722d4d34619",
    "path": "m/12381/3600/0/0/0",
    "uuid": "09e7d714-43cc-4376-be38-a0bb9bcb628f",
    "version": 4
}
```
However I've only seen documentations up to version 3 (for eg. this seems to be the official docs? https://github.com/ethereum/wiki/wiki/Web3-Secret-Storage-Definition)

geth only has `DecryptDataV3` (https://pkg.go.dev/github.com/ethereum/go-ethereum/accounts/keystore#DecryptDataV3). Is it because V3 is for ECDSA and V4 is only for BLS signatures? Is this documented anywhere..?

**pietjepuk** 21:52
https://eips.ethereum.org/EIPS/eip-2335 ( <@693263414176383018> )

**samlafer** 21:52
Oh I've just seen in https://github.com/wealdtech/go-eth2-wallet
** Please note that this library uses standards that are not yet final, and as such may result in changes that alter public and private keys. Do not use this library for production use just yet **

<@144468805697929216> any updates on this?

**samlafer** 21:53
thank you sir!

**jgm** 21:56
That comment should be removed, the standards are final. Although some of the fields in the keystores generated there are additional.

**samlafer** 22:03
And is it fair to say that versions 1 and 2 are outdated by Version 3, which is for EL ECDSA keys, doesn't have an attached EIP, and the formal specification is https://github.com/ethereum/wiki/wiki/Web3-Secret-Storage-Definition this document?

**jgm** 22:16
The v4 spec is in an EIP (233x, I never remember which one specifically), or at least most of it is.

V3 doesn't have an EIP, not sure if it is an official spec rather than a convention


### 2023-03-13

**philogy** 17:12
Am I reading the spec correctly? Are deposits really permanently lost  if the signature for the deposit message is correct / doesn't verify? 
https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#deposits specifically the `process_deposit` method states:
```python
        if not bls.Verify(pubkey, signing_root, deposit.data.signature):
            return
```

**pietjepuk** 17:13
If the deposit contract accepts it, but things don't match up, indeed funds are lost forever

**pietjepuk** 17:14
The signature is checked by the deposit contract iirc, and tx will revert if it doesn't match. In practice the easiest way to fuck up is saying (signing) you will deposit 32 ETH, and then actually only transfer 1 ETH. Or vice versa. Those transactions the deposit contract will accept, but the CL will not.

**philogy** 17:16
The deposit contract does not verify the signature as far as I can see: https://etherscan.io/address/0x00000000219ab540356cBB839Cbe05303d7705Fa#code it does however have a `deposit_data_root` argument it checks which I presume is the message hash to be signed

**pietjepuk** 17:18
Ah yes, the data root indeed. So if there's a bit flip or something, or you fiddle with deposit-data.json (aside from the amount to deposit), the tx will revert

**jgm** 20:27
It is possible to sign the deposit with the wrong domain (e.g. signing a goerli deposit with mainnet domain), in which case the deposit would indeed be lost because the execution layer would consider it valid as much as it can and so not revert, but the consensus layer would find it invalid and so ignore it.

(Reason for this is that there is no simple way of checking a BLS signature on the execution layer.)

**philogy** 20:29
I see, was actually going to ask if anyone here knows of a good BLS12-381 library in Solidity (preferably audited)

**jgm** 20:30
I don't know of any, sorry.

**ralexstokes** 21:38
https://github.com/ralexstokes/deposit-verifier/blob/master/deposit_verifier.sol

do NOT use but it is here for educational purposes

likely out of date and was never audited or throughly tested

**ralexstokes** 21:38
i think <@425279588009246720> also has something to this effect

**ralexstokes** 21:38
the idea was to put this in front of a call to the deposit contract to avoid signature bugs burning deposits

**ralexstokes** 21:38
in practice, very few bad signatures on mainnet

**ralexstokes** 21:39
also this approach would need BLS12-381 precompiles (e.g. EIP-2537) which still haven't shipped yet


### 2023-04-05

**knoshua** 10:11
Hey, I'm looking into doing something very similar to the deposit verifier you linked above, which would also involve verifying the signature on chain. At first sight it seems like it would be possible to do hash to curve and calculating the pairing on chain even without EIP-2537 if one really wanted to and the EIP would just simplify and make it more gas efficient. Just wondering if  you (or anyone else) have looked into that at all or if there is some issue I'm not seeing right now.

**ralexstokes** 11:03
not sure if anyone has ever bothered to write those operations natively, as doing so would be incredibly cost-prohibitive


### 2023-10-08

**joyvoister** 14:17
good evening, i have a small testnet with a total of 64 validators, after 64 validators are already active on the network. i want to add new validators but after i create the key from parithosh sir's blog i am stuck at "awaiting activation" i have correctly created the mnemonic and imported it into the execution layer. but this is already 2 days after i run the validator node. is there a mistake in my configuration?
[attachment: image.png]


### 2023-12-21

**parithosh** 09:31
Could be that you're using the wrong genesis fork for the deposit. Check the validator state with `/eth/v1/beacon/states/head/validators` and deposit state with `/eth/v1/beacon/blocks/head | jq '.data.message.body.eth1_data'`


### 2024-12-20

**timbeiko** 17:59
<@199561711278227457> <@539495253418180618> should we move this channel to the graveyeard 🪦 ?

**ralexstokes** 18:03
works for me

**parithosh** 18:14
yup, works for me

