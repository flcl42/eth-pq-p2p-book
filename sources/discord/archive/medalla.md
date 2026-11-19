# #medalla

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-07-25

**djrtwo** 00:21
Medalla config and other info: https://github.com/goerli/medalla/blob/master/medalla/README.md

**paulhauner** 00:32
I'm seeing a total of `3169` deposits where `103` of those deposits have an invalid signature.

**paulhauner** 00:33
Sigma Prime has 1024 deposits that start somewhere around index #1040. They were submitted in batches of 256 and I think some other deposits are interleaved between ours (i.e., we don't have a contiguous range).

**paulhauner** 00:34
We have two boot nodes running, their ENR are here: https://github.com/goerli/medalla/pull/30

**butta** 00:48
1 invalid deposit was from me to check our explorer 😅

**prestonvanloon** 00:56
prylabs is sending their 1024 deposits now

**prestonvanloon** 01:01
edit: trying again with sending 32 ETH instead of 0 ETH

**torfbolt** 09:49
Is Launchpad already working for Medalla? Will it have more safeguards against invalid deposits than e.g. ethdo?

**djrtwo** 10:31
Will be released Monday and yes it checks everything that is generated via a cli on the web interface before sending deposits

**jgm** 17:29
Note that ethereal has a fair number of checks, including the ability to multiple deposits to the same validator public key

**djrtwo** 18:00
Yeah, to be clear, just making claims about the checks in the web interface. Not sure how it compares to other tools

**jgm** 18:55
Just wanted to point that out, because I think it's cool 😄

**djrtwo** 19:19
Have has fun playing with ethdo and ethereal recently!

**jgm** 19:23
Various foundational work on-going for other reasons, but I'm hoping to have an abstraction layer for beacon nodes released in the next week or so.  That will allow ethdo to talk to lighthouse as well as prysm, with additional clients to come after.

**jgm** 19:24
(Actually that reminds me: I forgot to announce it but there is a subgraph up for the eth2 dpeosit contract for medalla at https://thegraph.com/explorer/subgraph/attestantio/eth2deposits-medalla )


### 2020-07-26

**ajsutton** 21:45
We've setup a Teku bootnode for Medalla.  PR has the ENR: https://github.com/goerli/medalla/pull/31

**protolambda** 22:03
About bootnodes, I wanted more options for testnets, and less build dependencies for a discv5-only bootnode, so I made this: https://github.com/protolambda/eth2-bootnode/ If it helps I can run or more of those for Medalla, for some diversity in bootnodes 🙂


### 2020-07-27

**ryg9705** 08:56
Any plans to keep the validator concentration low(er) for medalla? We might want to avoid that some community members run 30% of the network and run into finality issues when their nodes go down.

**butta** 08:59
might be too late, `0xf36F155486299eCAff2D4F5160ed5114C1f66000`  already has 1k deposits

**ryg9705** 09:01
Maybe we should hand out more GöETH to the community. Otherwise other hobbyists might only be able to add one 32 ETH deposit.

**donschoe** 13:37
To take 30% of the network, a single user would need more than 100k GöETH.

**donschoe** 13:37
That's a very unlikely scenario.

**donschoe** 13:38
> might be too late
That 1k validators are client teams, we discussed that on the last ETH2 call that all client teams + EF + Afri will not run more than 1/3rd of the genesis validators

**raulj** 13:45
Following up on the launchpad onboarding, any thoughts on providing signed binaries for the process?

**raulj** 13:45
Seems like we still have to install python 3.7

**djrtwo** 13:46
Carl is looking into it but due to leaving for vacation I'm not sure if its going to happen this week

**raulj** 13:46
sounds good

**raulj** 13:52
For other teams: how are you onboarding users that came from the launchpad regarding their validating keys? Are you making users recover their wallet from the seed phrase as the first step?

**djrtwo** 14:19
I'm pretty sure lighthouse is importing the keystores.

This is nice because the full wallet (with withdrawal creds) never has to touch the hot machine

**djrtwo** 14:19
wip pr here https://github.com/sigp/lighthouse/pull/1381

**butta** 15:08
`permission denied`  Where can i contact the user support 😆
[attachment: mintty_2020-07-27_17-08-07.png]

**butta** 15:11
works with binary files https://discordapp.com/channels/595666850260713488/595701053161209866/737325558752477205

**butta** 15:13
invalid key <@!415109946682769408> via binary ?

**terence0083** 15:20
<@!97774605351010304> I think you are missing `--chain=medalla`

**butta** 15:20
yes, will delete the last message

**butta** 15:24
works now via binarys, doesn't work with git because of permission issues

**butta** 15:31
i have done my deposit but have no clue to convert my keys into a format that prysm uses?
[attachment: chrome_2020-07-27_17-29-41.png]

**butta** 15:36
please change the steps, let the user first Sync the beaconnode and validator before doing the deposit! (and eth1 node!)

**butta** 15:37
if the user for some reason doesn't manage it in time, he/she will lose ETH because of inactivity

**terence0083** 15:43
<@!97774605351010304> we are working on updating the documentations now

**torfbolt** 17:31
What's the matter with all the "valid signature = false" entries on https://medalla.beaconcha.in/validators/eth1deposits ?

**imman6820** 17:35
The python installer link on the launchpad goes to docs.python.org/3/using/windows.html. Shouldn't it instead go to python.org/downloads/windows/ ? Just a suggestion since as a newbie it was confusing to me at first.

**djrtwo** 17:37
<@645357884300853258> that interface must be using the wrong genesis fork version or something

**djrtwo** 17:38
Im seeing the majority as valid

**djrtwo** 17:38
<@97774605351010304> any ideas here?

**torfbolt** 17:39
There are also some that show up as valid, but the 10 I just did via launchpad are marked invalid

**djrtwo** 17:40
Right, I think beaconcha.in is doing an incorrect calculation

**djrtwo** 17:40
The ones that do look vaid are maybe the invalid ones 😭

**djrtwo** 17:41
Might be a fork genesis valid of 0x00 vs the correct 0x01

**djrtwo** 17:41
But again, I think medalla.beaconcha.in has it wrong

**butta** 17:46
> <@!97774605351010304> any ideas here?
<@!291925846556540928> <@!645357884300853258>  they are true, i think we messed up with the versions on the production side

**butta** 17:47
they are not invalid*

**djrtwo** 17:47
Phew

**torfbolt** 17:47
Classic off-by-one 😁

**cadelfistro** 18:12
the launchpad looks great!
there is a small typo in the roadmap infographic image btw "interoparability"

**ryg9705** 18:17
What is phase 3 mentioned in the right box?
[attachment: screenshot.png]

**djrtwo** 18:25
Miscellaneous improvements over time

**halfinney.** 18:59
getting the below message for the last 2 steps,
[attachment: unknown.png]

**halfinney.** 18:59
[attachment: unknown.png]

**imman6820** 19:16
<@!487281155679191041> When installing python, you need to add the path. python.exe is in C:\Users\AppData\Local\Programs\Python\Python38-32 but the path that git is defaulting to is different and doesnt exist

**imman6820** 19:16
at least for me this worked

**halfinney.** 20:44
got it, thanks!

**d33psp33d** 20:51
Hi All,
Per https://medalla.launchpad.ethereum.org/generate-keys 
`Instruction 4. Generate deposit keys using the Ethereum Foundation deposit tool`
`$ sh deposit.sh`   returns ` 'sh' is not recognized as an internal or external command, operable program or batch file. `

on `windows 10` using anaconda, and `python3.7`.
my pip ver is `pip 20.1.1`
my python version is `Python 3.7.4`
my terminal is ` anaconda 3 `

**ajsutton** 20:58
> For other teams: how are you onboarding users that came from the launchpad regarding their validating keys? Are you making users recover their wallet from the seed phrase as the first step?
<@!311971895828283393> You can use the keystores the LaunchPad generates directly in Teku.

**raulj** 20:59
Got it, we'll go in the same direction to just allow importing of keystore files

**magicking** 23:49
Wondering, why the launchpad is asking crypto sensitive peoples to download new software on my computer?

**magicking** 23:49
It feels very wrong

**magicking** 23:50
Why not generating the key directly within the browsers for example?

**ajsutton** 23:50
If you generated the key in the browser, the website that generates it would have access to your private key (it doesn't *have* to send it back to the server but it always could).

**magicking** 23:51
Yeah but the website already gave me the url to download an unsigned payload so

**magicking** 23:51
Either we trust the chain or we do not usually

**magicking** 23:54
For not connected machine to the internet, it's wonderful :p

**protolambda** 23:55
You can verify the local download with a checksum (well, once we get people to publish the checksum somewhere)

**magicking** 23:59
It still weird to download a language and a package manager and install deps(which require to be sure that are safe too) for a software that generate keys


### 2020-07-28

**magicking** 00:00
Also, on my freshly installed Windows it's really a pain 😦

**magicking** 00:00
Too many downloads

**protolambda** 00:00
The dependencies should be locked in with a strict version lockfile (with checksums)

**protolambda** 00:01
Python is something very common you should be able to get without trusting anyone too much

**protolambda** 00:01
same for git

**raulj** 00:02
There will be signed binaries soon on the site, I believe, <@!316321962605674497>

**protolambda** 00:02
Then the cli repo itself is not too big, and very readable for what it does. The idea is that you can fully verify everything as much as needed, if you wanted too

**raulj** 00:02
I too, ended up almost wrecking my computer during the python 3.8 installation on my machine lol

**protolambda** 00:02
I agree that the current process is not nearly polished enough though

**magicking** 00:03
An electron packaged app would allow to reuse the webiste btw

**protolambda** 00:03
Yea, instrumented are pretty bad right now. It will improve, thanks for trying it so early, I'm sure the launchpad team can use the feedback

**magicking** 00:03
While keeping the cli for server peepz

**protolambda** 00:08
While I think better UX and alternatives are a good idea, I would avoid putting electronjs into anything of value. The dependency chain of a browser is too large to verify for secure key generation

**pipermerriam** 00:09
<@!203220829473996800> I'm playing around with it now but probably won't invest too much time.  I recently stumbled across https://nuitka.net/ which may be able to produce a portable binary version of the `eth2deposit/deposit.py` script.

**protolambda** 00:10
Adding some basic venv to the deposit sh script would go a very long way with resolving python issues. The current approach is not documented well and not portable enough

**protolambda** 00:11
<@364458974906548225> great, if there's a secure way to package it cross-platform, that would help

**pipermerriam** 00:11
I just compiled it and ran it from the binary produced.  Didn't go very far into it but it seems to work

**pipermerriam** 00:12
playing around with producing a standalone version to see about portability.  This is definitely not a tool that I'm very familiar with or can actually endorse from having used it.  Just piqued my interest.

**pipermerriam** 00:25
Alright, ran all the way through the process using a binary produced by nuitka.  Seems to have worked.  Neat stuff, though I'm unsure if it is worth investing much time in beyond idle curiosity since when I attempted to create a portable/standalone binary it didn't work.

**ralexstokes** 00:34
<@!364458974906548225> wait which binary worked? and which did not?

**magicking** 01:13
It works well on ArchLinux https://gist.github.com/Magicking/780ed265130a0c4f83dbad4c97988385

**pipermerriam** 01:42
<@!539495253418180618> generating a binary that still depends on a local version of CPython worked via `nuitka --follow-imports eth2deposit/deposit.py`

When I added the `--standalone` flag which is supposed to produce a portable binary, I ended up with an import error trying to import `eth-utils`.  I didn't spend any time trying to diagnose.

**hsiaowei** 01:54
<@!364458974906548225>  do you see any strong strengths of nuitka compare to pyinstaller so far? I started to work with pyinstaller yesterday, the tutorial is great and so far haven't seen any compatible issues for the binary files of x64 linux, win,  macOS. 🤞

Some comparison: https://python.libhunt.com/compare-nuitka-vs-pyinstaller

**pipermerriam** 02:00
I am not familiar with pyinstaller so .... can't really comment.  Nuitka was just something I stumbled on a few weeks ago....  Looking at how we can use it to maybe squeek out some performance....

**jc6763** 05:21
Blog post links to old “deposit contract” https://blog.ethereum.org/2020/07/27/eth2-validator-launchpad/

**jc6763** 05:22
> please change the steps, let the user first Sync the beaconnode and validator before doing the deposit! (and eth1 node!)
<@!97774605351010304>  suggested above. Has it been considered?

**jc6763** 05:24
———— test binaries are here https://github.com/ethereum/eth2.0-deposit-cli/issues/67#issue-666482444

**sky.cactus** 05:40
<@291925846556540928> When these channels with randomly generated names get added, can we get a description added with it so I can stop asking "wat dis?" in all of them?

**sky.cactus** 05:40
Also, wat dis?

**ajsutton** 05:43
<@!301186049323958275> medalla is the upcoming public testnet for the beacon chain and this is the channel for discussing it.  Most of the random names in the Eth2-Interop section are likely to be testnets (true for witti and altona at least)

**hsiaowei** 06:04
<@!301186049323958275>  Good point, I just added the channel topic ☝️

**jc6763** 06:05
> <@!301186049323958275>  Good point, I just added the channel topic ☝️
<@415109946682769408>  wdyt about https://discord.com/channels/595666850260713488/595701053161209866/737549660788359229 ?

**benjaminion** 07:21
PSA: I'm not sure where to report Launchpad issues (could do with a link on the homepage). I set up 64 validator keys yesterday via the Launchpad process. My `deposit_data-NNN.json` file has 64 deposits listed and I have 64 keys. However, _65 deposits were made_. It seems that a duplicate deposit was made for one of the validators: https://medalla.beaconcha.in/validator/0xa81824552374ceedc82de56496fc2c21c7a6c7af2a00c21188460654552dc081fe69cc99ee2c3971093996945f5bf334#deposits. I was coping with a blizzard of MetaMask popups at the time, so I didn't count how many times I clicked approve (must have been 65!), but this oughtn't be possible.

**hsiaowei** 07:53
New deposit-cli release with binary files for amd64 platforms 🌵

https://github.com/ethereum/eth2.0-deposit-cli/releases/tag/v0.2.1

**butta** 09:16
<@!645357884300853258>  <@!291925846556540928>  https://medalla.beaconcha.in/validators/eth1deposits

**butta** 09:16
fixed

**donschoe** 09:25
500 BAD GATEWAY <@!97774605351010304>

**butta** 09:26
works for me ? :/

**butta** 09:26
anyone else experiencing the same issue?

**jgm** 09:28
Works here

**donschoe** 09:28
ok works

**nishant0** 09:33
getting a bad gateway on my end

**butta** 09:33
same now

**nishant0** 09:33
seems like a cloudfare issue

**nishant0** 09:34
ok its working now

**imman6820** 09:50
How do we regenerate keys using launchpad cli and mnemonic? Also the withdrawal keys just for testing the process and triple validating the mnemonic?

**torfbolt** 10:00
<@710066339045179464> I think you could use the ethdo tool, it has an option "ethdo wallet create --mnemonic". Haven't tested it myself yet though.

**donschoe** 10:25
deployed a `DoNotSendFundsHere` contract on the mainnet address of the görli medalla deposit contract, just in case. thanks <@!399309815517544451> for bringing this up 🛑

**djrtwo** 10:25
excellent!

**butta** 10:51
https://medalla.launchpad.ethereum.org/

**butta** 10:51
does the progress bar exclude invalid deposits ?

**ajsutton** 11:13
Not sure, but the current value it shows is believable based on the number of valid registered validators I'm seeing.

**donschoe** 13:07
dumb question: do people understand that they actually have to _run_ a validator after making a deposit through the launchpad?

**Deleted User** 13:09
Off topic: I was in a meeting and heard 6 variants for `medalla`s pronunciation

**Deleted User** 13:09
> do people understand that they actually have to run a validator after making a deposit through the launchpad?
Documentation on the launchpads should be pedantic on that. Is not that obvious. Good point.

**jgm** 13:13
> dumb question: do people understand that they actually have to _run_ a validator after making a deposit through the launchpad?
<@!557201004060213248> What?  We _paid_ for this validator, now you want us to _work_ for it as well?

**Deleted User** 13:14
<@!557201004060213248> I haven't rendered this page, but here it's mentioned https://github.com/ethereum/eth2.0-deposit/blob/3f3a013999d9ddd283dbccc0571f97e5772c4a9e/src/pages/Acknowledgements/pageContent.tsx

**butta** 13:17
> dumb question: do people understand that they actually have to _run_ a validator after making a deposit through the launchpad?
<@!557201004060213248> https://github.com/ethereum/eth2.0-deposit-cli/issues/75

**butta** 13:19
[attachment: unknown.png]

**butta** 13:19
<https://medalla.beaconcha.in/>

**butta** 13:20
countdown (will appear once deposit threshold has been reached) and deposit counter on the frontpage!

**butta** 13:21
<@!291925846556540928>  <https://medalla.launchpad.ethereum.org/> shows 6k more ETH as deposited, assuming invalid ones are included

**zahary.** 14:17
Hey, I tried to submit our 1024 Medalla deposits in one go through the Launchpad and I must say pushing it to the limits like this is quite unnerving experience. My whole computer got unresponsive for a couple of minutes after clicking "Send all now" on the "Transactions" page. Eventually, it did recover, but the browser window is still hanging and I'm too worried to close it considering the implications

**donschoe** 14:33
do you mind creating a ticket? it will most likely be lost in the chat

**donschoe** 14:33
https://github.com/ethereum/eth2.0-deposit

**imman6820** 18:27
> <@!710066339045179464> I think you could use the ethdo tool, it has an option "ethdo wallet create --mnemonic". Haven't tested it myself yet though.
<@!645357884300853258> i tried it with ethdo, but i'm getting different keys. i think its to do with the path. In he launchpad key i have "path": "m/12381/3600/0/0/0" and "path": "m/12381/3600/1/0/0". But in the keys recreated from ethdo, i have "path":"m/12381/3600/1/0" and "path":"m/12381/3600/2/0". Does anyone know how to change this? <@!144468805697929216>

**jgm** 19:01
<@!710066339045179464> there's no way to directly specify the path, as it would allow users to put in the same path multiple times for different accounts.  The underlying library does have a way of generating accounts directly from a seed and a path, but I'd have to consider how to expose that through a suitable ethdo interface

**imman6820** 19:06
<@!144468805697929216> ok thanks. for now is there any way to verify the keys generated from the launchpad by re-creating them from the mnemonic? any way to generate the withdrawal keys since the launchpad cli only creates the validator keys?

**jgm** 19:08
Let me see what I can put together

**jgm** 19:23
Right then: I've just pushed v1.5.2 of ethdo (it'll take a while to wend its way through the release process so if you're after the binaries give it 30 mins or so).

You can ask for information for dynamic accounts if you have an HD wallet.  So let's say you created a wallet from a mnemonic:

```
$ ethdo wallet create --type=hd --mnemonic='abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about' --wallet=DepositToolWallet --walletpassphrase=secret
```

then you can ask for information for a given account by supplying its path as the account specifier, for example:

```
$ ethdo account info --walletpassphrase=secret --verbose --account=DepositToolWallet/m/12381/3600/0/0/0
UUID: 37af7413-f53e-4ec9-bab7-9f4a2fc2c6df
Public key: 0xb66b3b3d90189644a2cafdd4e4846b0e6a01f62afa5a310b253a41358d169e830eb39c919e0c1a55cc6450eff6b1c48a
Withdrawal credentials: 0x0029ee6ea836c8e0b026e7c674288ae4eb38e944da19f1933964c8c5bfb17967
Path: m/12381/3600/0/0/0
```

Note the UUID will change each time as it isn't persisted.

This should also work for the `validator info` command, although I don't have any HD-based validators so can't confirm it (plus I think we're out of functional testnets at the moment, anyway).

**imman6820** 19:42
<@144468805697929216> That worked absolutely perfectly! Thank you so much. Its amazing how you did that so quickly. Another question if I may, whats the path of the withdrawal key? I'm guessing Withdrawal Credentials is something else since multiple validators in the same account have different Withdrawal Credentials.

**jgm** 19:51
I guess they follow https://eips.ethereum.org/EIPS/eip-2334#validator-keys but I haven't looked at it to confirm

**prestonvanloon** 19:59
I just tried to use the deposit-cli and it blew up. Here's a log if it's helpful: https://gist.github.com/prestonvanloon/1893359c8a7160045f3e984f1936dbdd

**prestonvanloon** 19:59
as far as i know, i have python 3.7, pip3, and git

**protolambda** 20:00
> eth2spec 0.11.2 has requirement py-ecc==2.0.0, but you'll have py-ecc 4.0.0 which is incompatible.
Old eth2spec version on your system? Or maybe wrong version locked into the dependencies? Are you using a venv <@!399309815517544451> ?
cc <@!415109946682769408>

**prestonvanloon** 20:01
i'm not using venv.. i think

**prestonvanloon** 20:01
how would i know?

**protolambda** 20:01
what does `which python` say?

**prestonvanloon** 20:02
which python
/usr/bin/python

**prestonvanloon** 20:02
that's python 2 though

**protolambda** 20:02
Ok, then you're using the global python install

**protolambda** 20:02
Which is not recommended. And python 2 is definitely not going to work

**prestonvanloon** 20:02
hmm

**prestonvanloon** 20:02
well i have python3 as python3

**prestonvanloon** 20:03
why doesn't `./deposit.sh install` put me in a venv if global install isn't recommended?

**prestonvanloon** 20:03
i'm just following instructions 😂

**protolambda** 20:04
the python3.8 returns permission errors, since installing python packages into system-level as user is not permitted. Using a venv would be better, or using a binary if you don't want to run from source

**protolambda** 20:04
Instructions on the site are terrible, sorry about that, hope the team fixes it soon

**prestonvanloon** 20:04
ok thank for the info, i hope the log was helpful

**prestonvanloon** 20:04
it didn't work "out of the box" for me so i felt i should share

**protolambda** 20:05
Yes, appreciate that. It didn't for a lot of people. There's a long way ahead to improve this, I think they are on it, but it may take some time

**protolambda** 20:07
For now, if you want to run from source, I recommend you use a virtual environment, following these instructions: https://github.com/ethereum/eth2.0-deposit-cli#option-3-build-deposit-cli-with-virtualenv-1
This avoids the system-level dependency mess. It's similar to node_modules or go modules. Just separate from the system, but sharing the language install still

**protolambda** 20:10
> why doesn't ./deposit.sh install put me in a venv if global install isn't recommended?
I don't know, and I dislike it. Maybe there's some assumption that you might have a different python setup. But generally most users have a regular system-installed python, a venv would be a helpful default.

**imman6820** 20:11
> I guess they follow https://eips.ethereum.org/EIPS/eip-2334#validator-keys but I haven't looked at it to confirm
<@!144468805697929216> I read up and "the signing key is the 0th child of the associated withdrawal key for that validator".  Thanks a lot!

**prestonvanloon** 20:37
thanks!


### 2020-07-29

**chloe819** 01:07
Is this the correct place to ask questions about getting a validator up and running for medella?

**magicking** 01:07
I think so, at least that's where I ask my question

**chloe819** 01:08
Ok :) well I am just getting started and trying to figure out which python version to use since I am having issues. Is there a specific recoomended version? I installed 3.8. (My issues could lie elsewhere)

**magicking** 01:09
On which system?

**chloe819** 01:10
honestly this may just be more helpful https://github.com/ethereum/eth2.0-deposit-cli#option-3-build-deposit-cli-with-virtualenv-1

**chloe819** 01:10
should this work?

**chloe819** 01:10
linux btw debian

**magicking** 01:11
Yup, it works for me on Linux

**chloe819** 01:11
ok ill go for 3.7 then :P

**magicking** 01:11
What's your distribution default python version?

**chloe819** 01:17
2.7 something

**chloe819** 01:44
anyone know how I go about adding the SSL module

**chloe819** 01:53
nvm think I found it https://unix.stackexchange.com/questions/582868/warning-pip-is-configured-with-locations-that-require-tls-ssl-however-the-ssl for those that may have the same noob issues as me :)

**roninkaizen** 02:16
<@!665270311410728974> 
good question and the posted link maybe helps...

**magicking** 02:19
If the problem is the same as in described in the link, you may have to update your certificates packages

**chloe819** 02:21
I may have to yes... lol that's for another day though haha tired now.

**bobcat6146** 03:00
Hi guys. any batch deposit tools for Medalla? Launch Pad is manual

**bobcat6146** 03:03
in Metamask, one has to click confirm for every validator. 1000 validators require 1000 click.

**raulj** 03:03
Hey <@!387720149345763329> there are tools like eth2 that allow you to do so

**raulj** 03:03
ethdo*

**raulj** 03:04
https://github.com/wealdtech/ethdo

**bobcat6146** 03:04
great. thanks. let me check

**raulj** 03:04
it is unlikely someone will send 1000 real deposits, 10 million dollars worth, using metamask

**raulj** 03:05
For those types of users, there will likely be different instructions and recommended ways of doing so

**bobcat6146** 03:05
exactly. Hope so

**xtc0r** 11:38
Hi, I'm trying to follow the instructions on the medalla launchpad site

**xtc0r** 11:38
```git clone https://github.com/ethereum/eth2.0-deposit-cli.git
cd eth2.0-deposit-cli
./deposit.sh install
./deposit.sh --num_validators 20 --chain medalla
```

**xtc0r** 11:38
I get an error for ./deposit.sh install

**xtc0r** 11:39
```Collecting lru-dict==1.1.6 (from -r requirements.txt (line 52))
  Downloading https://files.pythonhosted.org/packages/00/a5/32ed6e10246cd341ca8cc205acea5d208e4053f48a4dced2b1b31d45ba3f/lru-dict-1.1.6.tar.gz
    Complete output from command python setup.py egg_info:
    Traceback (most recent call last):
      File "<string>", line 1, in <module>
    ModuleNotFoundError: No module named 'setuptools'

    ----------------------------------------
Command "python setup.py egg_info" failed with error code 1 in /tmp/pip-build-vn0b3mpm/lru-dict/
Traceback (most recent call last):
  File "setup.py", line 1, in <module>
    from setuptools import find_packages, setup
ModuleNotFoundError: No module named 'setuptools'```

**torfbolt** 12:38
<@!293452142927151106> yep, I stumbled over the same stuff when I tried it. Are you on a 32bit machine?

**torfbolt** 12:39
I think I fixed it by manually installing python3-setuptools with apt

**xtc0r** 12:58
nope, I'm on 64bit ubuntu server

**xtc0r** 13:04
I installed setuptoolz but now getting a new error

**xtc0r** 13:05
```Building wheels for collected packages: lru-dict, pyrsistent, cytoolz, toolz
  Running setup.py bdist_wheel for lru-dict ... error
  Complete output from command /usr/bin/python3 -u -c "import setuptools, tokenize;__file__='/tmp/pip-build-dv1j23e0/lru-dict/setup.py';f=getattr(tokenize, 'open', open)(__file__);code=f.read().replace('\r\n', '\n');f.close();exec(compile(code, __file__, 'exec'))" bdist_wheel -d /tmp/tmpc4qxepu4pip-wheel- --python-tag cp36:
  usage: -c [global_opts] cmd1 [cmd1_opts] [cmd2 [cmd2_opts] ...]
     or: -c --help [cmd1 cmd2 ...]
     or: -c --help-commands
     or: -c cmd --help

  error: invalid command 'bdist_wheel'

  ----------------------------------------
  Failed building wheel for lru-dict
  Running setup.py clean for lru-dict
  Running setup.py bdist_wheel for pyrsistent ... error
  Complete output from command /usr/bin/python3 -u -c "import setuptools, tokenize;__file__='/tmp/pip-build-dv1j23e0/pyrsistent/setup.py';f=getattr(tokenize, 'open', open)(__file__);code=f.read().replace('\r\n', '\n');f.close();exec(compile(code, __file__, 'exec'))" bdist_wheel -d /tmp/tmppem5am8qpip-wheel- --python-tag cp36:
  usage: -c [global_opts] cmd1 [cmd1_opts] [cmd2 [cmd2_opts] ...]
     or: -c --help [cmd1 cmd2 ...]
     or: -c --help-commands
     or: -c cmd --help

  error: invalid command 'bdist_wheel'
```

**xtc0r** 13:06
seems I have to fix my python first

**xtc0r** 13:21
ok afer installing also wheel it worked

**butta** 16:23
<https://medalla.beaconcha.in/> & <https://beaconcha.in/> now support medalla

**torfbolt** 20:44
Hmm, who sent the 32 mainnet ETH to the medalla deposit contract address? And somebody created a contract at this address on mainnet, seems to be the same creator as on Görli...

**torfbolt** 20:46
Ah, looks like there is a safety-net contract deployed on mainnet

**djrtwo** 20:46
Afri deployed a recovery contract

**djrtwo** 20:47
Noticed that today. Think hes offline for the day but we'll investigate tomorrow

**djrtwo** 20:48
If thats anyone in here, DM me!

**terence0083** 22:49
The mainnet 32eth sender has gotten in-touch with us, Afri is aware of this as well


### 2020-07-30

**roninkaizen** 01:21
good luck, also from my site

**butta** 06:04
3000 validators left!

**donschoe** 08:04
Honestly, if someone sends $10k on mainnet, we need to improve U.X.

**jgm** 08:13
To be fair, it won't be a problem when we go live.

**hadriencroubois** 08:16
Among the 4 clients, is anyone ready to run medalla now ? I used to run onyx nodes and I know prysm isn't ... but I don't know about the 3 others.
Also, what is the best way to ask question that are not answered in the docs (for lighthouse, limbus and teku) ?

**hadriencroubois** 08:17
Last but not least: I know prysm runs well inside docker. I've also found a docker container for teku (which looks good so far) but I'm wondering if lighthouse an nimbus have docker images ready to run

**butta** 08:24
> To be fair, it won't be a problem when we go live.
<@!144468805697929216> considering the tx also had no input data, i agree with <@!557201004060213248> 
<https://etherscan.io/tx/0xe333f1d8e6363abddf1f54b4e853c530fdb538612a4cd7a93cef4bbfdbe794a8>

**hadriencroubois** 08:26
Whoever build the `DoNotSendFundsHere` contract should consider changing line 71 for futur deployment. `owner.transfer()` can fail if owner is a smart contract

**hadriencroubois** 08:27
He/She could also consider adding `receive() payable` and `fallback() payable` that reverts to stop incomming eth transfers

**benjaminion** 08:30
<@!278099318647422977> Teku is ready for Medalla (some non-critical networking updates in progress, but otherwise good). The best channel to reach us on is via the ConsenSys Discord. See the `#teku` channel. Invite link: https://discord.gg/aT5TcBQ

**benjaminion** 08:33
And Medalla joining docs updated just now: https://docs.teku.pegasys.tech/HowTo/Get-Started/Connect-To-Testnet/ 😀

**jgm** 08:38
> <@!144468805697929216> considering the tx also had no input data, i agree with <@!557201004060213248> 
> <https://etherscan.io/tx/0xe333f1d8e6363abddf1f54b4e853c530fdb538612a4cd7a93cef4bbfdbe794a8>
<@!97774605351010304> A transaction sent to the deposit contract with no data will revert.

**butta** 08:39
shouldn't happen in the first place...

**jgm** 08:39
You can't stop someone from sending Ether, though.

**hadriencroubois** 08:40
> You can't stop someone from sending Ether, though.
<@!144468805697929216> you can by adding a payable receive() that reverts

**butta** 08:40
thats true, but i don't think anyone would voluntarily give away $10k.

**jgm** 08:40
Anything that dry-runs the transaction first will fail before sending, but if they send with a hard-coded gas limit and don't dry-run it will hit the network.

**jgm** 08:41
> <@!144468805697929216> you can by adding a payable receive() that reverts
<@!278099318647422977> Sure (and as mentioned the deposit contract does that), but they can still _send_ the transaction.

**hadriencroubois** 08:42
> <@!278099318647422977> Sure (and as mentioned the deposit contract does that), but they can still _send_ the transaction.
<@!144468805697929216> the you just lose the tx fee, which I believe is ok

**jgm** 08:43
As long as the deposit contract rejects the obvious erorrs (no data being the easiest, various malformed data being harder to catch) I don't think there is a lot more that can be done.

**torfbolt** 09:18
Are split deposits allowed? E.g. 2 separate TX with 16 ETH each for the same validator

**torfbolt** 09:21
Or something like: My validator balance went down to 31 ETH due to inactivity and I want to top it up to 32 by depositing another 1 ETH

**torfbolt** 09:34
Ah, found it, it is allowed: https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/beacon-chain.md#deposits

**donschoe** 11:24
refunded the 32 ETH on mainnet after verifying the ownership

**imman6820** 16:18
Where can i find instructions to add validtors to an existing key using launchpad cli?

**superphiz** 16:33
Hi! We're discussing some of these questions over in the Ethstaker discord under the general channel if you want to join us there. It's a better place for "how to" questions: https://invite.gg/ethstaker

**superphiz** 16:34
As a matter of fact, if you go to that channel and scroll back to the last 20 comments or so, you'll see this exact question discussed. (I can't say answered because that's a whole other thing 🙂

**imman6820** 16:42
<@!584920944762552346> thanks. 👍  i was just about to join that discord anyway

**lsankar** 17:01
> Last but not least: I know prysm runs well inside docker. I've also found a docker container for teku (which looks good so far) but I'm wondering if lighthouse an nimbus have docker images ready to run
<@!278099318647422977> lighthouse docker image: https://hub.docker.com/r/sigp/lighthouse

**djrtwo** 19:27
Thanks <@584920944762552346>!

**Deleted User** 21:17
<@&595683609080365088> Could anyone hint me how to deploy a contract with the same address with testnet contract 😂  https://etherscan.io/address/0x07b39f4fde4a38bace212b546dac87c58dfe3fdc#code

**Deleted User** 21:17
I thought those addresses were unique

**djrtwo** 21:18
Using CREATE, contract addresses are a function of sender addr and sender nonce

**djrtwo** 21:19
So if you have the same privkey as testnet deploy and havent used the nonce sequentially yet, you can deploy to same address

**prestonvanloon** 21:19
same sender, same nonce

**Deleted User** 21:23
I should try them, thank you!


### 2020-07-31

**magicking** 02:27
If that may use of someone, I deployed a contract on Goerli to batch request to deposit-contract easily from remix, https://goerli.etherscan.io/address/0x6b23c2419fa050584aaaf601f1d02f085e25ba18#code

**alex.g.t** 05:11
added <https://eth2stats.io/medalla-testnet> , will update genesis time if it changes

**prestonvanloon** 06:01
Thanks <@!386151184869752834>

**prestonvanloon** 06:01
Adding prysmatic labs nodes tomorrow!

**.tom138** 11:03
Hello all, is it planned to link the precompiled binaries in the repo: https://github.com/ethereum/eth2.0-deposit-cli/releases/tag/v0.2.1 to the launchpad? As an easier option in case some faces an issue with python :).

**djrtwo** 11:58
yes, it is planned. the lead dev on that repo is on holiday this week (yes, not great timing 😅 )

**djrtwo** 11:59
I expect there to be something on that next week

**.tom138** 11:59
<@!291925846556540928> thank you!

**Deleted User** 12:34
There is a bug in the launchpad. If you for example want to setup 2 validators but only make the deposit in one of them and later click continue, the next page says that you have deposited 64 GoETH instead only 32. Not sure where or to who report this. Maybe some of the prysm devs know

**djrtwo** 12:36
Please report issues to https://github.com/ethereum/eth2.0-deposit

Thank you!

**Deleted User** 12:44
Done, thanks!

**benjaminion** 15:49
I did a write up of the genesis process for Eth2, focusing on Medalla. Turns out that there's lot of confusion about this, including with me 😂 https://hackmd.io/@benjaminion/genesis

**vtech0383** 15:53
Hi guys, i am trying to do the medalla setup? after running "sh deposit.sh" my console stops afte "Type the password that secures your validator keystore(s):"   I gave the password and pressed enter

**vtech0383** 15:53
but nothing happes

**vtech0383** 15:53
appreciate your help

**vtech0383** 16:00
i am following the window setup on my pc

**jgm** 16:00
> I did a write up of the genesis process for Eth2, focusing on Medalla. Turns out that there's lot of confusion about this, including with me 😂 https://hackmd.io/@benjaminion/genesis
<@!573787335796326400> Nice write-up.  Note that any deposits in blocks after the block in which the 16384th deposit is made will enter the queue, so anyone depositing now won't be a genesis validator but will go through the queue process the same way as someone that deposits after genesis (albeit further ahead in the queue)

**djrtwo** 16:01
not true!

**nishant0** 16:01
actually not true

**djrtwo** 16:01
🙂 confusion indeed

**nishant0** 16:01
they will still be included

**nishant0** 16:01
yeap , I learnt it the hard way 🙂

**djrtwo** 16:01
the first block to hit all the conditions is the block that decides the genesis state

**djrtwo** 16:02
"all the conditions" meaning the timestamp (plus genesis delay) hits min_genesis_time and the total deposits hit the min_active_validator_count

**nishant0** 16:02
the block needs to satisfy the 2 genesis conditions, once that is satisfied all deposits till the eth1block are included in the genesis state

**benjaminion** 16:04
As evidence, Altona had min validators set to 640, but we ended up with 685 in the genesis state (I think all active - need to double chexk!).

**jgm** 16:07
Ooh, thought that anything beyond the "genesis" eth1 block was added to the queue.  Will have to go and re-read.

**jgm** 16:09
So genesis validators can be any number >16384, as long as they get in in time?  Interesting.

**nishant0** 16:09
yeap, pretty much

**terence0083** 17:00
We've setup some Prysmatic labs bootnodes for Medalla. PR has the ENRs: https://github.com/goerli/medalla/pull/32

**arnetheduck** 18:44
so in altona we had people running a validator then losing interest - in part, I'd think that this is because it's not really well documented anywhere how to _stop_ being a validator - ie launchpad doesn't seem to mention it.

**ryg9705** 18:53
<@!449019668296892420> Agreed. You have to really dig in to find out that it's possible to do a voluntary exit, dig in more to find out that you can't reenter until phase 1 and no instructions how to actually do it.

**benjaminion** 19:06
We don't actually support voluntary exit yet on Teku. I mean, why would anyone want to stop using Teku 😛

**torfbolt** 19:12
It's Python, does it not run already run on ARM?

**torfbolt** 19:14
Otherwise you can also use ethdo to generate keys, that definitely compiles on ARM

**torfbolt** 19:19
I guess this will come before mainnet, but you could file an issue there so it doesn't get forgotten

**roninkaizen** 20:05
still showing 545 open slots for validators
[attachment: unknown.png]

**roninkaizen** 20:06
or am i wrong?

**disafter** 20:06
that looks like negative validators left meaning we have 545 more than the minimum required

**roninkaizen** 20:06
ah, nice,
thanks for explaining

**disafter** 20:07
(hopefully its the correct answer!)

**butta** 20:10
> (hopefully its the correct answer!)
<@!178943358755012608> it is

**butta** 20:10
fix soon 😅


### 2020-08-01

**bobcat6146** 15:41
<@!311971895828283393> <@!212146572736200704> Please tell me how to import lighthouse votting-keystore-xxx.json file into prysm. I'm able to import launchpad keystore into prysm, but not able to import lighthouse keystore into prysm.

**bobcat6146** 15:41
prysm import command output: Successfully imported 0 accounts

**bobcat6146** 15:48
if that is not doable, then launchpad's keystore would be common denominate.

**lars0015** 16:57
Ok,iam all set.you can start Genesis now.

**disafter** 16:57
*turns on the sega genesis* what game we playin

**lars0015** 16:58
Alex kidd please:-)


### 2020-08-02

**donschoe** 13:03
when will we have genesis?

**donschoe** 13:04
will there no networking prior to genesis?

**protolambda** 13:08
Genesis info in a few hours I think.
Networking in nodes starts as soon as that's known. Started a multi-client testnet yesterday, and it worked fine, even with only 15 minutes between it getting a genesis info, and actual genesis event.

**donschoe** 13:09
_in a few hours_

what would be the determining factor?

**protolambda** 13:12
Scroll up, Ben wrote a good detailed article about it

**protolambda** 13:13
I think, if there are no forks in Goerli, we can already know since 1300 UTC, or about 12 minutes ago. But there's a follow distance to lock it in

**donschoe** 13:14
Yes, I've seen it. That's why I'm asking.

**donschoe** 13:14
13:00 UTC already passed, so we would have to wait for the follow distance?

**donschoe** 13:15
Ok, ~4 more hours

**torfbolt** 13:17
I guess so, unless someone wants to calculate it by hand right now 😅

**nishant0** 13:19
It will be 9pm utc on tuesday +- a few seconds

**torfbolt** 13:21
9pm? I thought it was supposed to be 1pm UTC

**butta** 13:21
> when will we have genesis?
<@!557201004060213248> https://beaconcha.in/

**butta** 13:21
we have a timer but i believe it's wrong from what i have read above ..

**donschoe** 13:28
well, this evening we will know the exact time

**donschoe** 13:29
> It will be 9pm utc on tuesday +- a few seconds
<@!476250636548308992> 9pm? 5pm?

**nishant0** 13:30
Uh basically this unix timestamp + a few seconds 
```
1596546000
```

**protolambda** 13:31
running prysm now with a custom smaller eth1 follow distance, it should still match, will report back once I've the time.

**nishant0** 13:32
So its 1 pm UTC <@557201004060213248>

**nishant0** 13:32
Sorry i had it as 9pm for some reason in my head

**butta** 13:32
> So its 1 pm UTC <@!557201004060213248>
<@!476250636548308992> so our timer is correct? 😅

**butta** 13:33
which ends @ 1pm UTC

**nishant0** 13:33
Oh its 9pm in my timezone...

**nishant0** 13:33
Sorry for confusing everyone lol

**nishant0** 13:34
Yeap your timer is correct <@97774605351010304>

**protolambda** 13:37
confirm that prysm lists time in local timezone when logging it

**torfbolt** 13:37
Ok, then everything fits with Ben's post and we should know genesis root in around 3.5h

**protolambda** 13:37
for me it logged: `time="2020-08-02 15:35:43" level=debug msg="Received state initialized event" prefix=sync starttime=2020-08-04 15:00:08 +0200 CEST` (after lowering the follow distance to make sure to get the number quick)

**protolambda** 13:40
So that would be 4 August `13:00:08` UTC indeed. With the 8 seconds offset caused by the timing of the triggering Eth1 block today. Fort the real mainnet thing, I wouldn't mind changing it to align nicely to the hour, but we can talk about that later.

**nishant0** 13:53
Awesome

**nishant0** 13:53
What is the genesis validator count ?

**torfbolt** 13:54
I find it kind of nice that we have those few seconds determined by eth1, it shows the heritage of the eth2 chain

**protolambda** 14:00
<@!476250636548308992> as reported by `eth/v1alpha1/validators?genesis=true`: total genesis validator set is 20084 validators big

**nishant0** 14:01
Wow

**nishant0** 14:01
Nearly 4000 more than the minimum genesis count

**protolambda** 14:02
Also, I've discv5 off and ports blocked. Hope my half-medalla config doesn't mess with any other nodes

**nishant0** 14:02
It shouldnt afaik, i think everyones discovery is off now

**torfbolt** 14:11
<@203220829473996800> otherwise you get the attack net reward 😆

**djrtwo** 17:01
did nodes (with proper eth1 follow distance) figure out genesis state?

**djrtwo** 17:01
[I have a couple of nodes coming up right now but still processing eth1 chain]

**ryg9705** 17:04
My lighthouse node still waits for adequate eth1 timestamp according to logs.

**ryg9705** 17:05
genesis_time configured: 1596546000 current timestamp:1596372548

**djrtwo** 17:05
gotcha

**djrtwo** 17:10
still about 6 minutes of eth1 blocks before we hit it

**benjaminion** 17:12
I suspect we are following the Eth1 chain at 1024 blocks distance (on goerli = 4h17m approx at 15s block time) rather than 1024 * 14s which is what we use to calculate the follow distance (~3h59m).

**djrtwo** 17:12
I'm lookin at this 
```
latest_eth1_timestamp: 1596372968, genesis_time: 1596546000, genesis_delay: 172800
```

1596546000 - (1596372968 + 172800)

**djrtwo** 17:13
~232 seconds

**benjaminion** 17:16
Genesis state root: 0xaf6aafa94dcc22a5cf0253c4f5dd886397900034bf7c149c54635b537f34f64e
Genesis block root: 0xebe49843e96e538592c9e1976e155e9057c251ed9312eba517afce3ca1a0660c
Genesis time: 2020-08-04 13:00:08 GMT

**djrtwo** 17:17
`0xaf6aafa94dcc22a5cf0253c4f5dd886397900034bf7c149c54635b537f34f64e`
from lighthouse

**ryg9705** 17:21
My prysm node also got the genesis event, but doesn't print out the state root.

**djrtwo** 17:21
you can get it from the http api

**djrtwo** 17:21
one sec

**ryg9705** 17:22
My teku node is also 0xaf6aafa94dcc22a5cf0253c4f5dd886397900034bf7c149c54635b537f34f64e

**djrtwo** 17:23
`/eth/v1alpha1/node/genesis` is the endpoint

**djrtwo** 17:23
so smething like `curl http://localhost:PORT/eth/v1alpha1/node/genesis`

**djrtwo** 17:23
not sure default port (replace `PORT` with port number)

**ryg9705** 17:23
https://eth2stats.io/medalla-testnet Look at them go. All connecting and socializing. 🙂

**djrtwo** 17:24
cool! lots of nodes without peers... curious how bootnodes are doing

**benjaminion** 17:25
Metal Albert is leading the pack! Sociable beast.

**benjaminion** 17:27
All the nodes with head slot showing on there seem to agree. So that's good!

**raphael1234** 17:27
prysm did not have bootnodes in the binary release i think, that might be the issue there

**ryg9705** 17:28
<@!428432933225758729> I added the 3 bootnodes from the medalla repo to the command line for my prysm node. Still 0 peers though.

**raphael1234** 17:28
oh i am on docker :latest and it peered just fine

**djrtwo** 17:32
0 peers on lh

**djrtwo** 17:33
just added 3 nodes explicit from medalla repo too

**ryg9705** 17:33
Looks like I have to set a different UDP port for my lighthouse node. "Address already in use". Guess teku claimed this port already.

**djrtwo** 17:33
ah nice

**benjaminion** 17:35
> Guess teku claimed this port already.
Yeah, worst design choice we made was choosing 9000, the same as LH for default p2p. Just didn't think about people running multiple clients on the same machine 🤦‍♂️

**ryg9705** 17:40
<@!573787335796326400> Does teku have bootnodes for medalla baked in? My node doesn't seem to connect to anyone.

**benjaminion** 17:59
<@134118181710200833> - there are some. If you pull down the latest master (or latest develop docker) we added the new Prysm bootnodes last night.

**benjaminion** 18:02
(Looks like we had 1 Teku and 2 LH boot nodes, and then added 3 Prysm 13 hours ago)

**ryg9705** 18:10
Going to do a quick recompile. Surprisingly fast on an ARM board compared to rust.

**terence0083** 18:16
> Genesis state root: 0xaf6aafa94dcc22a5cf0253c4f5dd886397900034bf7c149c54635b537f34f64e
> Genesis block root: 0xebe49843e96e538592c9e1976e155e9057c251ed9312eba517afce3ca1a0660c
> Genesis time: 2020-08-04 13:00:08 GMT
Aligns with Prysm! 🚀

**ryg9705** 18:23
What I miss from clients is having a javascript console that can I attach to and run commands against the running client like adding a peer manually like with geth.

**protolambda** 18:26
<@!134118181710200833> It's not a fully running client, and the sync is still work in progress, but Rumor has an interactive shell to mess with a lot of the Eth2 tech stack: https://github.com/protolambda/rumor
There's not much use for an interactive client yet other than tweaking/hacking things on the go, as the phase0 functionality is limited to staking, and clients are looking at a GUI solution instead (which uses the client http API), if you need to change things on a running client.

**xtc0r** 20:11
```xtc@ubuntu-8gb-fsn1-2:~/eth2.0-deposit-cli$ ./deposit.sh --num_validators 32 --chain medalla
linux-gnu
Running deposit-cli...
Traceback (most recent call last):
  File "./eth2deposit/deposit.py", line 5, in <module>
    from eth2deposit.credentials import (
  File "/usr/local/lib/python3.6/dist-packages/eth2deposit-0.2.1-py3.6.egg/eth2deposit/credentials.py", line 8, in <module>
    from eth2deposit.key_handling.keystore import (
  File "/usr/local/lib/python3.6/dist-packages/eth2deposit-0.2.1-py3.6.egg/eth2deposit/key_handling/keystore.py", line 1, in <module>
ModuleNotFoundError: No module named 'dataclasses'
```

**xtc0r** 20:11
I get this error when running the depost.sh script

**ryg9705** 20:11
<@!293452142927151106> You must run python >= 3.7

**xtc0r** 20:12
how can I force it to use 3.7?

**xtc0r** 20:12
I installed it

**ryg9705** 20:12
What version do you get when you run python3 as command?

**torfbolt** 20:13
does anybody have a lighthouse bn with >0 peers?

**xtc0r** 20:13
I get 3.6.9 .I tried to do apt remove3.6 and apt install python3.7

**ryg9705** 20:14
<@!645357884300853258> yeah and there seems to be no way to add peers via a cli flag at least I have not figured it out

**djrtwo** 20:14
seems there are multiple issues with bootnodes and peering going on

**ryg9705** 20:14
<@!645357884300853258> on eth2stats there is at least 1 lighthouse node with exactly 1 peer

**xtc0r** 20:14
but when I remove 3.6 i get an other error regarding cytoolz

**djrtwo** 20:14
we're investigating. waiting for <@!361447803194441738> and <@!498009160982724610> to wake up

**djrtwo** 20:15
I manually added a peer to that node

**djrtwo** 20:15
but am having trouble finding more

**ryg9705** 20:15
<@!291925846556540928> How do you do that? My other nodes teku and prysm have synced so I might be able to bootstrap it like that.

**djrtwo** 20:16
you can do a comma separated list with `--boot-nodes` flag

**ryg9705** 20:16
Does it take ENR or MultiAddr?

**djrtwo** 20:16
none of the bootnodes  here work for me

**djrtwo** 20:16
https://github.com/goerli/medalla/blob/master/medalla/bootnodes.txt

**ryg9705** 20:16
I did not find this flag looked into the documentation and lighthouse bn --help

**torfbolt** 20:16
<@!293452142927151106> I've had more success running from a python virtualenv

**djrtwo** 20:16
I manually added <@!573787335796326400>'s ENR but won't dox him here

**ryg9705** 20:16
<@!291925846556540928>  the prysm nodes seem to work I added them to my prysm client and after that it's syncing

**ryg9705** 20:17
<@!291925846556540928>  It's the last 3.

**djrtwo** 20:17
yeah, but the prysm bootnode ENR format is not being parsed by lighthouse or rumor

**djrtwo** 20:18
proto is spinning up a rumor bootnode or two

**djrtwo** 20:18
will try those out when he get's them up and share here once confirmed

**djrtwo** 20:19
I expect any fixes to clients and the bootnodes list to be made by this time tomorrow so if you don't want to manually change anything, you can probably just wait for a new build tmw

**djrtwo** 20:21
dedicated rumor bootnode
```
enr:-Ku4QFVactU18ogiqPPasKs3jhUm5ISszUrUMK2c6SUPbGtANXVJ2wFapsKwVEVnVKxZ7Gsr9yEc4PYF-a14ahPa1q0Bh2F0dG5ldHOIAAAAAAAAAACEZXRoMpAYrkzLAAAAAf__________gmlkgnY0gmlwhGQbAHyJc2VjcDI1NmsxoQILF-Ya2i5yowVkQtlnZLjG0kqC4qtwmSk8ha7tKLuME4N1ZHCCIyg
```

**torfbolt** 20:29
this bootnode works for me, getting peers now

**ryg9705** 20:29
Works for me. Have 4 nodes now. Also introduced my lighthouse node to my teku node so they get to know each other.

**ryg9705** 20:31
*Now kiss....*

**torfbolt** 20:31
however also getting lots of libp2p errors now, not sure what I'm connecting to there 😅

**djrtwo** 20:31
yeah, not 100% sure what's up there.
might be prysm nodes if they are all making ENRs in such a wy that lighthouse gets upset

**torfbolt** 20:35
yes, all the errors seem to come from prysm clients

**djrtwo** 20:38
how can you tell?

**djrtwo** 20:38
default port number?

**djrtwo** 20:39
I'm just seeing 13000's in my failures as well

**torfbolt** 20:39
says so right in the error message:
Aug 02 22:39:14 nanopct4 lh-bn[11120]: Aug 02 22:39:14.974 WARN RPC Error                               score: -18.82, peer_id: 16Uiu2HAmJBL4gh3FeM6Wjs2erV6EmoiF1chsFDbygeVJdYmrbAsE, client: Prysm: version: 37343930dd6d769e7df9d267b6344c2dae5e41c2, os_version: unknown, err: IO Error: yamux error: i/o error: 40d38c41/11: connection is closed, protocol: metadata, service: libp2p

**protolambda** 20:40
Afaik Teku is still making bad metadata requests, sending extra zero bytes, for what should be an empty request.

**protolambda** 20:40
<@!340345049063882753> as reported earlier, it's now live on Medalla, and prysm is having problems with it

**protolambda** 20:41
The good news is that it won't prevent Teku from participating, is being fixed, and with lighthouse on the network as bridge, it can still result in participation. Just not votes for the most recent head of the chain

**ajsutton** 21:04
Yep will be taking a look at that shortly.  Just working through one thing at a time - currently catching up on bootnodes.

**ajsutton** 21:04
If you all stopped scheduling these events for the middle of the night you wouldn't have to wait for us Aussies to wake up all the time. 🙂

**paulhauner** 21:41
> Genesis state root: 0xaf6aafa94dcc22a5cf0253c4f5dd886397900034bf7c149c54635b537f34f64e
> Genesis block root: 0xebe49843e96e538592c9e1976e155e9057c251ed9312eba517afce3ca1a0660c
> Genesis time: 2020-08-04 13:00:08 GMT
Aligns with Lighthouse!

**ajsutton** 21:44
Genesis Event *** 
Genesis state root: 0xaf6aafa94dcc22a5cf0253c4f5dd886397900034bf7c149c54635b537f34f64e 
Genesis block root: 0xebe49843e96e538592c9e1976e155e9057c251ed9312eba517afce3ca1a0660c 
Genesis time: 2020-08-04 13:00:08 GMT

Ben probably already said this, but it aligns with Teku too.

**donschoe** 23:23
> yeah, but the prysm bootnode ENR format is not being parsed by lighthouse or rumor
Imagine the potential if we could just use multiaddress format 😄

**djrtwo** 23:23
I think lighthouse supports!

**djrtwo** 23:24
after fussing around with ENRs, I feel the pain

**donschoe** 23:25
I know there is support, I wish we could just ban ENR into the inner mechanics of the clients and let users/maintainers/operators work with pubkey+address+port

**donschoe** 23:26
How do I get the fork digest again?

**djrtwo** 23:28
from an ENR? I usually use rumor to read the contents

**djrtwo** 23:30
`rumor shell`

`enr view --kv ENR`

**protolambda** 23:33
https://enr-viewer.com/
If you prefer a GUI. Thanks Lodestar 👏

**djrtwo** 23:33
I'm seeing `e7a75d5a`

**protolambda** 23:34
for the uninitiated: there are two fork digests: one of bootnodes that mix a zeroed validators root with the fork version. And one with the real validators root mixed with fork version

**donschoe** 23:34
that one? `0xe7a75d5a00000001ffffffffffffffff`

**djrtwo** 23:34
the first 4 bytes of that is the fork digest

**djrtwo** 23:34
then fork version

**protolambda** 23:34
Yes, 2nd field is next-fork-version, last (The all 0xff data) is next-fork-epoch

**donschoe** 23:34
nice

**djrtwo** 23:34
then "next fork version"

**djrtwo** 23:35
which in aggregate signals which eth2 network you think you're on

**nishant0** 23:35
Ok I just got up, will look at this the first thing today

**djrtwo** 23:35
check with preston <@!476250636548308992> 
he's working through the teku <-> prysm meta data request issues

**djrtwo** 23:36
not sure the status of the potential prysm ENR format issue

**nishant0** 23:36
Ok great, will check back with him

**prestonvanloon** 23:36
oh yeah, i'll have metadata fix in just a moment

**protolambda** 23:37
teku<>metadata issue has been identified, but there's some fun Go libp2p stream api Close/Reset calls involved, so might not be an immediate fix

**prestonvanloon** 23:37
it wasn't working at all :S

**prestonvanloon** 23:37
or rarely worked

**prestonvanloon** 23:37
expect fix shortly


### 2020-08-03

**nishant0** 00:38
yeah the metadata issue is a bit complicated

**nishant0** 00:39
we can fix it for teku, but other prysm peers will not like us anymore

**nishant0** 00:41
hmm, testing this out in altona and both lighthouse and prysm do not like it

**protolambda** 00:42
are you closing the write side, or the both write and read?

**nishant0** 00:42
just write

**nishant0** 00:43
for lighthouse a lot of peers respond with `i/o deadline exceeded` errors, while prysm peers return with 
`stream resets`

**protolambda** 00:44
And if you send a byte, then close write side? Is it dependent on sending any contents?

**nishant0** 00:46
i can give that a try and see if it helps

**nishant0** 00:46
at least in prysm, we dont expect any data to be sent in metadata requests

**protolambda** 00:57
Yea, that would be best, just want to know if the state machine of write/read closing is affected by contents in any way

**nishant0** 01:07
ok it seems prysm and lighthouse are fine with it, but another client is complaining

**nishant0** 01:07
although I am not sure which client it is

**nishant0** 01:07
there was no agent version there

**nishant0** 01:08
also a lot of its nodes had the port set to `30303`

**nishant0** 01:15
<@!203220829473996800> what protocols does rumour speak, is it:
```
          "/eth2/beacon_chain/req/ping/1/ssz_snappy",
          "/eth2/beacon_chain/req/metadata/1/ssz_snappy",
          "/eth2/beacon_chain/req/status/1/ssz_snappy",
          "/meshsub/1.1.0"
```
?

**protolambda** 01:18
30303 sounds like a geth node

**nishant0** 01:19
yeah it was a bit wierd

**protolambda** 01:19
rumor doesn't speak anything unless you ask it too

**protolambda** 01:19
and the bootnode is not rumor, but even more minimal

**nishant0** 01:20
So when you start rumour up, which protocols are registered ?

**protolambda** 01:20
None

**protolambda** 01:20
Well, libp2p identify, if you don't disable it

**protolambda** 01:20
might be lodestar?

**nishant0** 01:21
hmm, how does it participate in the network then ? if it gets a status request , what does rumour do

**nishant0** 01:22
not sure if its lodestar, I would expect it to have more protocols registered

**protolambda** 01:23
You can enable all those things, and some with greater automation too. But not sure why you're thinking about rumor? Is the behavior you see really that odd?

**nishant0** 01:24
Main reason was it looked like a non-client

**nishant0** 01:24
so I assumed it was rumour

**protolambda** 01:27
Do you have the IP of the weird node?

**nishant0** 01:28
I do, give me a sec

**nishant0** 01:28
I will dm you them

**protolambda** 01:28
👍

**nishant0** 05:16
Ok bootnodes have been changed, and double checked with rumour, so they should be good now. 
https://github.com/goerli/medalla/pull/36
https://github.com/eth2-clients/eth2-testnets/pull/22

**tobiwo** 07:00
Hi guys, is there a live-event tomorrow for Medalla genesis?

**torfbolt** 07:01
<@!710132892197453824> https://www.reddit.com/r/ethstaker/comments/i18ju5/announcing_the_ethereum_2_phase_0_multiclient/

**butta** 10:02
https://eth2.ethernodes.org/ now supports Medalla !

**torfbolt** 10:15
Do we have anyone running nimbus & lodestar for genesis? There are none on https://eth2stats.io/medalla-testnet so far..

**butta** 10:42
<@!645357884300853258>  <https://eth2.ethernodes.org/network/Medalla> unlikely 😅

**donschoe** 10:55
I run Lodestar but it's not ready yet.

**donschoe** 10:56
https://github.com/ChainSafe/lodestar/issues/created_by/q9f

**donschoe** 10:56
logged some tickets last night.

**donschoe** 10:56
the testnet config needs some work

**donschoe** 10:57
I will also run Nimbus. I want the POAPs 😎. But currently figuring out Lodestar

**donschoe** 10:59
> https://eth2.ethernodes.org/ now supports Medalla !
<@97774605351010304> why are clients unknown?

**ryg9705** 11:00
Maybe that's rumor?

**nishant0** 11:00
might be the agent version not being set in the client

**nishant0** 11:00
I know there are a fair few teku clients not showing up there

**butta** 11:00
> why are clients unknown?
cc <@!471975503859810316>

**ryg9705** 11:02
Also not a single teku node on ethernodes.

**p_bitfly** 11:42
<@!557201004060213248> some nodes do not advertise their client id via the p2p protocol

**chloe819** 11:59
Hello, again. So I got Python installed correctly I think after removing v2. Now it seems as though I am having issues with pip? I think this may be my issue?
[attachment: Screenshot_2020-08-03_at_7.59.02_AM.png]

**chloe819** 12:00
Not really sure, wondering if anyone has had similar issues with pip and Debian and would be able to point me in the right direction?

**ryg9705** 12:01
<@!665270311410728974> What issue are you running into? Any error message?

**chloe819** 12:03
Yes sorry, saying I need to reconfigure pip actually (remembering this is where I got stuck last time)

**chloe819** 12:04
Been a long week,
[attachment: Screenshot_2020-08-03_at_8.04.19_AM.png]

**chloe819** 12:04
I think I had to change some setting in pip?

**chloe819** 12:07
ssl module*

**chloe819** 12:17
Is pyOpenSSL a solution to this issue? https://pypi.org/project/pyOpenSSL/

**torfbolt** 12:31
<@!665270311410728974> I would recommend using either the precompiled binaries or the virtualenv installation procedure described here: https://github.com/ethereum/eth2.0-deposit-cli#for-linux-or-macos-users

**chloe819** 12:42
<@645357884300853258> sorry, is there new info there that I should be looking at? 😅

**chloe819** 12:45
Option3?

**chloe819** 12:46
Sorry haha I'm not used to Python and it's difficult to navigate the directions for each step having to google all the commands.

**chloe819** 12:47
And yeah, can't install anything with pip because of the OpenSSL issue it seems. I installed OpenSSL just trying to figure out how to use it 👀.

**chloe819** 12:50
If anyone knows of an easy to follow guide for how to get OpenSSL to work with pip3 feel free to share :). Or if there is another way to get the ssl module in Python to work.

**torfbolt** 12:56
apt install python3-openssl ?

**chloe819** 12:58
that worked, so thank you, but same error, so I am assuming there are next steps?

**chloe819** 12:59
says it's at latest version.

**chloe819** 12:59
I just went through mantial set up haha

**chloe819** 12:59
manual*

**torfbolt** 13:00
<@!665270311410728974> I would suggest moving this over to the ethstaker/general  discord to avoid cluttering the R&D channel

**chloe819** 13:01
Is there a link to that?  Sorry for cluttering here, assumed I would have less questions, my bad.

**torfbolt** 13:02
https://invite.gg/ethstaker

**chloe819** 13:23
thank you

**halfinney.** 16:36
feeling nervous for tomorrow. 🤞🏻

**djrtwo** 16:53
and excited!

**halfinney.** 16:55
yep!!

**agemanning** 23:29
Hey All. If you are running a Lighthouse node for Medalla, please update it to the latest version.

**superphiz** 23:49
Eerybody's going to wake up two hours before the call to update clients.


### 2020-08-04

**ajsutton** 00:03
It does seem like users should expect to do a client update between genesis becoming known and the actual start of the chain. It's far too easy for bootnodes and things like that to not actually work like we expected.

**ajsutton** 00:04
It makes me wonder if we should increase the genesis delay to provide more time for those updates to be done and take some pressure off.

**ajsutton** 00:04
We definitely should stop scheduling things so the genesis becomes known on the weekend (or my day off, but that may be getting a little too picky)

**paulhauner** 00:05
I agree regarding extending the genesis delay. I feel that making the genesis state a surprise to the implementations is a risk without much reward.

**djrtwo** 01:10
yeah, I've been planning a proposed 96hr delay for mainnet config release

**djrtwo** 01:11
lol @ the weekend. It's always close! monday too close to weekend for launch so tuesday genesis, but then weekend to learn genesis... tough

**djrtwo** 01:11
maybe a thursday/friday for learning genesis and tuesday for genesis

**ajsutton** 01:12
I'd actually say having genesis towards the end of the week is better than early.  We *know* there's work to be done when genesis is known.  Hopefully there's nothing to be done after the chain kicks off because it all goes smoothly.

**ajsutton** 01:12
And that matches the experience we've had with testnets reasonably well.

**ajsutton** 01:13
Although it's pretty much a given there will be out of hours work for the actual mainnet launch - that's a one-off that's just how it goes.  Hopefully we won't need another testnet...

**philcares** 04:20
Does it really matter though, like genesis will not be that often anymore ^^

**nishant0** 04:38
Could someone from the launchpad team take a look at this: 
https://github.com/ethereum/eth2.0-deposit/pull/148

We have updated our docs, so it should be fine to point to our documentation
portal now for medalla

**butta** 05:11
to anyone using POAP graffiti.... you can add an additional tag on the explorer by clicking the edit button next to your index on the validator page

**butta** 05:11
[attachment: image0.png]
[attachment: image1.png]

**torfbolt** 06:13
<@97774605351010304> nice, but at least for me it's not yet clear what I have to sign on which chain and what to do with that signature so I can use the feature.

**butta** 06:15
well there is only one eth1 chain? assuming its on the mainnet 😛

**torfbolt** 06:15
Could also be goerli, since we're talking about medalla

**butta** 06:16
it is goerli, the address you have done your deposit with

**torfbolt** 06:17
So I just go to mycrypto, make a signature with the text "beaconcha.in" and I'm set?

**butta** 06:17
yes

**torfbolt** 06:21
But then how does that prove that the person setting the tag is the one that signed ?

**butta** 06:25
you shouldn't be passing around your sig including `beaconcha.in`

**torfbolt** 06:29
Ah, that's what I was missing: the sig isn't published, I have to paste it into the form myself

**butta** 06:41
correct 😄

**donschoe** 11:07
> Eerybody's going to wake up two hours before the call to update clients.
<@!584920944762552346> hah, you got me

**pscott1337** 11:41
the calm before the storm

**ryg9705** 12:04
There seems to be a competition on eth2stats "Who can set the highest max peers?" 😄

**judasthetrader** 12:06
Thanks <@518551371176345610>

**chefdomi** 12:44
Is everthin good on UTC 1300

**alex.g.t** 13:12
finalized with 57%? https://beaconcha.in/epochs

**imman6820** 13:21
Can we restart Genesis with only the validators that attested in Epoch 0,1,2,3? To make sure we only have the online ones?

**mpetrunic** 13:25
Can someone obtain clients for these peerIds:
- 16Uiu2HAmJ9Bgg2fJxuNJbmuabFT9MpgeyGdaKJmgtKTAd2KVbCEM
- 16Uiu2HAmLMrZ6a2JYK4ZBiJmPSMSRTfNWomBGfoXmuwnLVhLrXvf
- 16Uiu2HAmNjPWmhJ2VdzZbbsnWAaEhYabesptqXRPoNBj6mT9Vwju
- 16Uiu2HAmRXjgRHQ4YrR3en6gQe1e4f8cGXNMvPvyQiyFYz5fXcgz
- 16Uiu2HAmK1xuPoFckkjE7f5XXPCFkRMFjdFeY6nVQ9zDvTggKaUm

**mpetrunic** 13:25
It's only clients I'm able to peer so curious if all are same client

**tersec** 13:26
should have finalized by now. But per <@!710066339045179464> it didn't

**se_bs** 13:31
Commenting on the lower validator participation rate:

1. The launchpad progress bar on the validators made me feel that I had to deposit as quickly as possible, because I felt I would miss out.
2. It isn't clear after the launchpad tutorial is done that you need to have your validators ready. I recommend puting that as the first step. Make sure your validators are running, THEN do the launchpad steps.

TLDR: the launchpad made it cheap and easy to deposit goerli.

**butta** 13:36
hi guys

**butta** 13:36
<https://beaconcha.in/validators/eth1deposits?q=0x388Ea662EF2c223eC0B047D41Bf3c0f362142ad5>

**butta** 13:36
is this a client team?

**ajsutton** 13:37
Not Teku.  I've now named all of our team's validators as "PegaSys Teku" in beaconcha.in to make them easy to identify.

**butta** 13:38
rumors say its <@!245683379742310400>

**butta** 13:38
and he is afk 😅

**jgm** 13:42
> rumors say its <@!245683379742310400>
<@!97774605351010304> Was me, thought I had another hour before genesis 😲

**butta** 13:42
😂  the next coindesk article goes on you! ❤️

**jgm** 13:43
Fame at last

**paulhauner** 13:45
Justification

**blockstuffs4661** 13:45
https://medalla.blockaction.io/ is also live 🙂

**donschoe** 13:46
> Justification
<@!361447803194441738> I just turned on my validators

**donschoe** 13:46
😄

**sproul** 13:49
Might get finalization at slot 256... 👀

**djrtwo** 13:50
what's the percentage participation?

**tersec** 13:53
voted % in https://medalla.beaconcha.in/epochs went from 62% to 69% to 62% in epochs 5-7?

**terence0083** 13:57
finalized!

**arnetheduck** 13:58
alright, so looking at the blocks, there are lots of them that have 100's of attestations each - this slows down block processing because all those signatures have to be verified

**arnetheduck** 13:58
https://medalla.beaconcha.in/block/281 for example, 128 attestations!

**djrtwo** 13:59
expected when there are so many skipped blocks

**ajsutton** 14:12
70% participation last epoch.

**raulj** 14:33
72%

**raulj** 14:33
we have loads of people waiting to become activated, and their nodes are in good shape

**raulj** 14:33
hopefully will see this increase throughout the day

**raulj** 14:46
hitting 77% participation! we can all take a short breather finally

**zahary.** 16:10
<@!97774605351010304> , as far as I can tell, the timing information displayed on the Medalla slot pages is 8 seconds off.
The discrepancy starts right from the genesis block:
https://medalla.beaconcha.in/block/0

It displays "08/04/2020 4:00:00 PM" (that's my local timezone), but it should be 08/04/2020 4:00:08PM
I'm basing this assumption on fact that the genesis time is 1596546008

**p_bitfly** 17:15
should be correct now https://beaconcha.in/block/0

**ryg9705** 18:49
<@!557201004060213248> Just wanted to say thank you for orchestrating all the testnets! 🙂 Was really fun to follow along. Looking forward to launching the real thing together.

**jonny.derp** 19:47
Is it safe to say that all nodes on medalla are run with snappy compression enabled?

**prestonvanloon** 19:49
<@604062686623432740> most clients only support snappy compressed topics at this time. Prysm included

**jonny.derp** 19:50
> <@604062686623432740> most clients only support snappy compressed topics at this time. Prysm included
<@399309815517544451> 

Thanks Preston.  I asked bc I was testing compatibility with different clients and realized I had to specifically enable snappy on teku... I might need to update to the latest build though

**arnetheduck** 20:11
we still support both snappy  and non-snappy for rpc but gossip is snappy-only

**jonny.derp** 20:19
> we still support both snappy  and non-snappy for rpc but gossip is snappy-only
<@!449019668296892420> 

is there a compelling reason to not use snappy on rpc?

**arnetheduck** 20:39
the code was there in earlier specs and nobody bothered to remove it 😉

**arnetheduck** 20:40
that said, the snappy compression isn't all that impressive - ie what was it - 1.6-1.8x for blocks if I remember the numbers that were presented on the call

**arnetheduck** 20:41
we compress states with it as well to make the code simple - these compress really well in the beginning, but I suspect less and less as time passes, validator balances move around and those enourmous tables of hashes get filled

**jonny.derp** 20:44
ok interesting. thanks for the info.  i have some thoughts, but probably not worth bringing up in this channel.  i might just ask at the next eth2 call.

**djrtwo** 22:02
participation has been dropping. at 70% now

**superphiz** 23:37
All you had to do was speak and it's back to 78%. If you say it three more times we'll be at 102% participation.


### 2020-08-05

**alon.ssv.network** 07:43
Yesterday was a really great teaching moment and a great simulator for mainnet launch for everyone involved (implementation teams, staking services, infra and so on).
I know we at blox would love 1-2 more opportunities to test that first phase of activation.

If we can have a few resets as part of the multi client testnet that could be really great.

**alon.ssv.network** 07:44
<@!311971895828283393> <@!399309815517544451> idk if that's a ludicrous idea, would love your input.

**ryg9705** 07:55
If you look at the participation chart you can see when people go to bed at 23:00. Many people probably don't have a dedicated machine for staking and turn their PC off. On the testnet they don't need to run a dedicated node because there is nothing at stake at the moment. I would expect mainnet participation and finalization to be generally better simply because there is actually something at stake which is the whole point of Proof of Stake.

**ryg9705** 07:56
Of course nodes are spread all over the world but there is a high concentration in Europe and the US.

**ryg9705** 08:02
I would attribute the low initial participation to last minute updates to clients to get the bootnodes going. You could see on eth2stats that many nodes were sitting at 0 peers and prysm is currently run by the majority of people. This can be solved by having a longer genesis_delay.

**donschoe** 09:29
Ok, I'm running validators on Ligthhouse, Prysm, Teku, and Nimbus now.

**donschoe** 09:30
Still figuring out Lodestar 🙂

**mratsim** 10:05
Just a quick reminder, Sacha and I created a repo to track UX reports from Twitter/Reddit/etc so that they are in a convenient place for us: https://github.com/eth2-clients/user-experience

**terence0083** 13:36
Last round of participation was only 64%

**torfbolt** 14:01
From eth2stats.io it looks like there's several prysm nodes not aggregating attestations any more, including mine. Can't verify right now since I don't have access to the machine.

**djrtwo** 14:02
yeah, I'm seeing some issues too

**djrtwo** 14:02
<@!363800010518822915>

**prestonvanloon** 14:04
How can you tell that Prysm isn’t aggregating attestations from eth2stats? <@645357884300853258> 

<@291925846556540928> anything you can share about your issues? Any interesting logs?

**djrtwo** 14:05
I mainly just noticed a number of prysm users that have missing attestations on beaconcha.in in past few epochs
https://beaconcha.in/validators/eth1deposits?q=0xcDbe9b868F34BeE1B4d8ddb179dEA19702223D91

see here

**djrtwo** 14:05
it _seems_ that this has affected some of the prylabs vals
example
https://beaconcha.in/validator/0xac7e0f2b62ce54d97e82788c0f68d1f41fe7b2dd1c4e24c61f6524dbed36e481d33f3141c20a4bacbdc9a5ac69a885c1#attestations

**djrtwo** 14:06
I can check our nodes/vals and see if we are having that issues or not

**torfbolt** 14:09
<@399309815517544451> Usually the "Attestations" column shows a value >> 0, I figured it shows the number of collected attestations. Not sure about that though.

**prestonvanloon** 14:10
I think that’s number is higher because there are more distinct attestations at the moment

**arnetheduck** 14:11
regarding attestations, one thing we're consistently seeing is very old attestations travelling in the network, ie right on the cusp where they should not be included

**arnetheduck** 14:11
if anyone else is seeing this, ping us please - it could also be a buildup in a queue, we're investigating

**prestonvanloon** 14:21
We are aware of 3 high priority fixes that are ready. We're preparing a new release off our normal schedule and it should be available within the next hour.

**prestonvanloon** 14:23
we just finalized again it seems

**djrtwo** 14:34
thanks <@!399309815517544451>

**terence0083** 23:55
<@!557201004060213248> your validators are offline 🙂


### 2020-08-06

**butta** 00:17
2am, <@557201004060213248> sleeping 😴

**donschoe** 00:45
no way 🙂

**protolambda** 01:16
Eth2 devs never sleep

**prestonvanloon** 01:51
I took a nap earlier but it was on accident

**tuyen4818** 05:46
Hello All,
in my lodestar client, when I do initial sync for Medalla some peers consistently return us 0 blocks for `beacon_blocks_by_range`. I'm curious if any of us have same issues?

**ajsutton** 06:07
hmm, the only reason you should get 0 blocks returned is if the client thought there were no blocks in the entire requested range.  Otherwise they should return at least one.  How many slots are you requesting for each request?

**tuyen4818** 06:10
it's 10-20 slots per request, and I only get issue with some specific peers

**tuyen4818** 06:10
for all other peers, it returns me correctly

**ajsutton** 06:12
Interesting.  There were some peers on Altona that were throttling very aggressively and only returned 1 block, but I haven't seen one return 0.  Although, Teku would wind up disconnecting them pretty quickly for not providing the blocks they claim to have.

**tuyen4818** 06:15
it happens frequently, if you haven't seen it then I need to look into the way we handle `beacon_blocks_by_range` response too

**tuyen4818** 06:16
I'm posting these peer ids here:
```
{"enr":"","address":"/ip4/145.14.158.173/tcp/9000/p2p/16Uiu2HAmLMrZ6a2JYK4ZBiJmPSMSRTfNWomBGfoXmuwnLVhLrXvf","direction":"outbound","state":"connected","peer_id":"16Uiu2HAmLMrZ6a2JYK4ZBiJmPSMSRTfNWomBGfoXmuwnLVhLrXvf"}
"enr":"","address":"/ip4/24.80.44.252/tcp/9000/p2p/16Uiu2HAmJZkvu1u5b8JrwLmgdR44dmQDK4b4KX2t3Jn1ohAtTvDo","direction":"outbound","state":"connected","peer_id":"16Uiu2HAmJZkvu1u5b8JrwLmgdR44dmQDK4b4KX2t3Jn1ohAtTvDo"}
{"enr":"","address":"/ip4/83.222.138.85/tcp/9000/p2p/16Uiu2HAmBaa5Ew3VgxsZXg1G883nqvsXWLZQqAjmFq8YZ2QJQSMe","direction":"outbound","state":"connected","peer_id":"16Uiu2HAmBaa5Ew3VgxsZXg1G883nqvsXWLZQqAjmFq8YZ2QJQSMe"}
{"enr":"","address":"/ip4/54.93.83.30/tcp/9100/p2p/16Uiu2HAmLxFNANLfNpE9q3fzvtFXP5mmK22mHjk3vNBMyzURQUQk","direction":"outbound","state":"connected","peer_id":"16Uiu2HAmLxFNANLfNpE9q3fzvtFXP5mmK22mHjk3vNBMyzURQUQk"}
```

**tuyen4818** 06:16
please let me know if you know where they  are from. Thanks!

**ajsutton** 06:22
Teku is getting blocks returned by `/ip4/145.14.158.173/tcp/9000/p2p/16Uiu2HAmLMrZ6a2JYK4ZBiJmPSMSRTfNWomBGfoXmuwnLVhLrXvf` . So it's not always returning nothing.

**ajsutton** 06:24
`/ip4/24.80.44.252/tcp/9000/p2p/16Uiu2HAmJZkvu1u5b8JrwLmgdR44dmQDK4b4KX2t3Jn1ohAtTvDo` is a bit more suspect.

**nishant0** 06:24
for one of the peer ids I got this:

**nishant0** 06:24
```
{
      "listeningAddresses": [
        "/ip4/24.80.44.252/tcp/9000",
        "/ip4/0.0.0.0/tcp/9000"
      ],
      "direction": "OUTBOUND",
      "connectionState": "CONNECTED",
      "peerId": "16Uiu2HAmJZkvu1u5b8JrwLmgdR44dmQDK4b4KX2t3Jn1ohAtTvDo",
      "enr": "-LK4QIiigcNFUV7AgFaVJioAc4wcfijj1z1HgKl5RXSLHB63JEo3mkQwfhMdDfJJ0ik7DkbwX2ArNXKuivRSda-N308Bh2F0dG5ldHOI__________-EZXRoMpDnp11aAAAAAf__________gmlkgnY0gmlwhBhQLPyJc2VjcDI1NmsxoQNXzwr3rp0xS2M8f2natM7ekQcJYmf5hh1DS2NbUBsTOoN0Y3CCIyiDdWRwgiMo",
      "peerInfo": {
        "metadata": null,
        "protocols": [
          "/eth2/beacon_chain/req/ping/1/ssz_snappy",
          "/eth2/beacon_chain/req/status/1/ssz_snappy",
          "/meshsub/1.0.0"
        ],
        "faultCount": "0",
        "protocolVersion": "ipfs/0.1.0",
        "agentVersion": "nim-libp2p/0.0.1",
        "peerLatency": "0"
      },
      "peerStatus": {
        "forkDigest": "56ddWg==",
        "finalizedRoot": "Vwb4KvzKTiGkmJggrrIyI4MIbArbIdxdQ6N2Pmh67ps=",
        "finalizedEpoch": "385",
        "headRoot": "3y3buk8TR2ek1DTtSx29ejGf0gt03JWXtOmzzFIgmL8=",
        "headSlot": "12408"
      },
      "lastUpdated": "1596694910"
    },
```

**nishant0** 06:24
seems like a nimbus node

**tuyen4818** 06:29
thanks for all of your information

**tuyen4818** 07:35
<@!476250636548308992> so I saw this
```
"protocols": [
          "/eth2/beacon_chain/req/ping/1/ssz_snappy",
          "/eth2/beacon_chain/req/status/1/ssz_snappy",
          "/meshsub/1.0.0"
        ],
```
do you know if the above peer only support `ping` and `status` request?

**nishant0** 07:40
cant confirm that 100%, it might be just an issue with identifying a peer's relevant protocols. But at that moment that was what I managed to get from that particular peer

**tuyen4818** 07:40
I see

**p_bitfly** 08:59
FYI we now show the attestation effectiveness for each validator as per https://www.attestant.io/posts/defining-attestation-effectiveness see https://beaconcha.in/validator/3491 for an example, anybody knows why attestations take so long to be included in blocks?

**nishant0** 09:07
Those seem very low

**nishant0** 09:07
for everyone

**nishant0** 09:09
very cool, I just saw there is an inclusion distance field, on individual validators
https://beaconcha.in/validator/20906#attestations

**p_bitfly** 09:10
yeah, the network average is somewhere around 16 slots distance

**nishant0** 09:12
not a good number 😬 , I was assuming it would be much smaller

**nishant0** 09:13
it signifies issues with attestation aggregation across the network

**butta** 09:27
<@144468805697929216>

**p_bitfly** 09:28
note that our implementation right now is not 100% correct as it does not take into account skipped slots

**jgm** 09:29
<@!97774605351010304> I think you may be calculating it incorrectly.

You should only calculate this for the *first* time you see the attestation.  I suspect you're overwriting the value each time you see it.

**p_bitfly** 09:29
as per <@!144468805697929216> s definition of the attestation effectiveness

**p_bitfly** 09:29
<@144468805697929216> you mean if an attestation is included multiple times?

**p_bitfly** 09:29
that could be the case yes

**jgm** 09:29
Yes

**p_bitfly** 09:29
let me check that

**jgm** 09:30
For example, validator 20906 attested for slot 13258 and it was included in slot 13259, but you show an inclusion distance of 18.

**p_bitfly** 09:34
good catch

**p_bitfly** 09:38
fixed now

**p_bitfly** 09:38
looking much better now

**nishant0** 09:39
on an initial look numbers look a lot better now

**p_bitfly** 09:44
hm isn't it somehow wastefull to include the attestations over and over again or is this mitigated by the aggregation feature?

**ajsutton** 09:47
Most likely it’s not just included repeatedly but different aggregates that include partially overlapping validators. Some of the validators are duplicate but it’s still worth including because others are new.

**butta** 09:48
<@!144468805697929216>  a bad attestation effectives also implies higher odds of missing a block proposal, right? or at least the inclusion delay in general? 
is there a specific threshold at which it might get concerning for the user?

**p_bitfly** 09:51
ok, now things are looking much better https://beaconcha.in/validator/11533#overview

**nishant0** 09:51
<@!471975503859810316> An block proposer will have a lot of overlapping attestations to choose from , so it is expected to include already included attestations

**p_bitfly** 09:51
ah okay, I gues that is beacuse the aggregation is incremental

**p_bitfly** 09:52
my was under the impression only the block producers are aggregating the attestations

**nishant0** 09:52
yeap pretty much, ultimately the proposer will include the aggregates that are the most profitable to it

**p_bitfly** 09:53
ok, so it is not the case that the block producers have access to all individual atts and choose from them

**p_bitfly** 09:53
they only have access to aggregated ones

**nishant0** 09:53
Not just the block producer, also the aggregator. The aggregator primarily aggregates all the individual attestations

**nishant0** 09:54
block producers usually do not have access to individual attestations, those mostly fall to the aggregator

**nishant0** 09:54
the aggregator will the broadcast their aggrgegates throughout the network, and block proposers will package those aggregates into blocks

**p_bitfly** 09:54
kk understood

**p_bitfly** 12:29
it looks like nimbus currently has an issue including attestations, all blocks proposed by nimbus only contain attestations that include few validators https://beaconcha.in/blocks?q=Nimbus%200.5.0%20(6d3f1b9)

**imman6820** 12:31
Now i'm seeing an attestation-effectiveness of >100%. What does that mean?

**protolambda** 12:33
<@!471975503859810316> Yes we are aware of attestation publish issues in nimbus. We're seeing the same in a brand new dev testnet

**p_bitfly** 12:33
<@!710066339045179464> which validator?

**imman6820** 14:34
<@471975503859810316> they're in the 90's now. Maybe in between some changes.

**butta** 18:48
many Teku validators are sitting at ~50% att. effectiveness, did you guys have issues? <@!573787335796326400>

**butta** 18:48
<https://beaconcha.in/validator/5585#attestations>

**mbaxter5749** 18:52
yeah - just opened an issue for teku: https://github.com/PegaSysEng/teku/issues/2521

**butta** 19:06
what are the odds of having 2 orphaned blocks in a row <@!557201004060213248>
[attachment: firefox_2020-08-06_21-06-31.png]


### 2020-08-07

**ryg9705** 09:34
All my orphaned blocks are also with lighthouse.

**ryg9705** 09:35
Most of the blocks that were scheduled to be proposed by my lighthouse node turned out orphan.

**donschoe** 14:33
Yes, I am experiencing issues with my lighthouse validators. One of the reasons is that two of them are listed as bootnodes.

**donschoe** 14:34
I keep restarting them regularly

**djrtwo** 14:34
There is a known cache lookup bug that is causing issues. <@!498009160982724610> in process of fixing

**djrtwo** 14:34
how many CPUs do your machines have <@!557201004060213248> ?
with 2 cpus, issue shows up very quickly

**djrtwo** 14:34
stays hidden for longer with 4+

**donschoe** 14:50
4

**donschoe** 14:51
Ok. I'll keep recompiling the latest version.

**butta** 20:56
<@!498009160982724610>  how did you do that <https://beaconcha.in/validator/10717#overview> 100% att. effectiveness but missed attestations ;D


### 2020-08-08

**agemanning** 00:40
Yep, sorry for the delay, I've made quite a few changes and am in the process of testing them all. Should have a new lighthouse release soon that hopefully addresses the known lighthouse issues

**agemanning** 00:42
> <@!498009160982724610>  how did you do that <https://beaconcha.in/validator/10717#overview> 100% att. effectiveness but missed attestations ;D
<@!97774605351010304> I can't see the att effectiveness and not sure about what that measure is. 
I also lost power to my house last night, so I doubt any of my validators have been 100% effective recently ;D

**agemanning** 03:57
I'm finding these nodes:
```
174.59.96.177:1049
167.172.133.65:9000
68.183.193.211:9000
79.142.129.218:9000
```
In the DHT are not correctly sending back ENR responses to FINDNODE queries. Specifically, they return nodes that do not have the correct distance that was requested. 
I might go digging a bit later and find the client, but if you know whose these are, there's something strange with the discv5 impl it seems

**agemanning** 06:31
> <@!498009160982724610>  how did you do that <https://beaconcha.in/validator/10717#overview> 100% att. effectiveness but missed attestations ;D
<@!97774605351010304> This now appears.  So it seems to be measured only over the last 100 epochs. So I guess in the 100 epoch window, my attestations were included quite rapidly 🙂 (strange considering I'm all the way down in Australia) ;D

**butta** 06:38
😄 there are still a few bugs, so it's not that accurate yet

**agemanning** 06:38
Does 100% mean that all attestations I made were included in the immediate block?

**butta** 06:39
https://www.attestant.io/posts/defining-attestation-effectiveness/

**butta** 06:39
if you scroll down, there is a table with examples

**butta** 06:39
but yes

**agemanning** 06:39
ah yep, makes sense

**torfbolt** 16:33
I hacked together a short script (based on ethdo) to send voluntary exits for medalla validators, based on their launchpad keystore file:
https://gist.github.com/torfbolt/3dac87d5b21eabe6e8960d811e46c04a

**torfbolt** 16:35
<@!144468805697929216>


### 2020-08-11

**butta** 19:21
we restarted <https://eth2.ethernodes.org/network/Medalla> since it was stuck, ... looks like more people are giving other clients a try 🦾

**imman6820** 19:31
<@97774605351010304> how does the country count work? I moved my lighthouse client to my local machine where I already had prysm running, but the node count didn't increase.

**butta** 19:31
based on IP, we just restarted it

**torfbolt** 20:05
This is all based on ipv4, correct? Do we have any nodes running on ipv6? Are there ways to test/force the use of ipv6 for a client?

**torfbolt** 20:59
Ok, just configured my staking machine for ipv6 only and that failed pretty much. Neither lighthouse nor prysm find any peers.

**torfbolt** 21:02
Both start their p2p service with an ipv4 address

**ajsutton** 21:44
Teku works with IPv6 but finding peers only on IPv6 will be very difficult as there are almost node that advertise IPv6 addresses.

**ajsutton** 21:45
Theoretically its possible to advertise both v4 and v6 addresses in a single ENR but I'm not sure if any clients do.

**ajsutton** 21:46
I've run a number of IPv6 only testnets without issue in the past though.

**torfbolt** 21:59
Ok, I might also try teku for this. Would I need an ipv6 boot node, is there one?

**ajsutton** 22:08
Let me check if our bootnode has IPv6 I think it might.

**ajsutton** 22:09
Hmm, doesn't seem to have public IPv6.


### 2020-08-12

**agemanning** 02:20
We should also be compatible with IPv6 everywhere. However if an ENR has IPv4 and IPv6 we prioritise IPv4.

**arnetheduck** 05:39
anyone has good statistics tools for running on blocks? anecdotally, I've seen a few epoch blocks getting orphaned (https://medalla.beaconcha.in/block/46336, https://medalla.beaconcha.in/block/15008) , wonder if the orphan rate for epoch blocks (that require more processing) is visibly higher

**p_bitfly** 05:47
```
 blockinepoch |  status  | count 
--------------+----------+-------
            0 | orphaned |    35
            1 | orphaned |    34
            2 | orphaned |    26
            3 | orphaned |    21
            4 | orphaned |    19
            5 | orphaned |    25
            6 | orphaned |    17
            7 | orphaned |    19
            8 | orphaned |    17
            9 | orphaned |    15
           10 | orphaned |    23
           11 | orphaned |    16
           12 | orphaned |    12
           13 | orphaned |    13
           14 | orphaned |    17
           15 | orphaned |    19
           16 | orphaned |    19
           17 | orphaned |    16
           18 | orphaned |    22
           19 | orphaned |    12
           20 | orphaned |    21
           21 | orphaned |    18
           22 | orphaned |    18
           23 | orphaned |    18
           24 | orphaned |    18
           25 | orphaned |    15
           26 | orphaned |    11
           27 | orphaned |    11
           28 | orphaned |    12
           29 | orphaned |     9
           30 | orphaned |    16
           31 | orphaned |    15
```

**p_bitfly** 05:48
hope that helps, blockinepoch is slot % 32

**p_bitfly** 05:48
<@!449019668296892420>

**p_bitfly** 05:49
for me it looks like that blocks at the beginning of the epoch have a higher chance of being orphaned

**arnetheduck** 05:49
<@!471975503859810316> fantastic, thanks - interesting, so the first 2 slots have much higher rates, as clients are recovering from epoch processing

**sproul** 06:15
slot 29 mod 32 is where it's at!

**jgm** 06:42
General trend downwards as the slot-in-epoch number increases, although the first two slots are the obvious culprits for that.

<@!471975503859810316> over how many epochs was this data generated?  Wondering what the %s look like.
[attachment: orphans.png]

**p_bitfly** 06:43
over all epochs on medalla

**p_bitfly** 06:44
```
 blockinepoch |  status  | count 
--------------+----------+-------
            0 | orphaned |    13
            1 | orphaned |    11
            2 | orphaned |    12
            3 | orphaned |     8
            4 | orphaned |     8
            5 | orphaned |     7
            6 | orphaned |     2
            7 | orphaned |    12
            8 | orphaned |    10
            9 | orphaned |     5
           10 | orphaned |    12
           11 | orphaned |     8
           12 | orphaned |     3
           13 | orphaned |     4
           14 | orphaned |     7
           15 | orphaned |     7
           16 | orphaned |     9
           17 | orphaned |     7
           18 | orphaned |    11
           19 | orphaned |     7
           20 | orphaned |     8
           21 | orphaned |     7
           22 | orphaned |     9
           23 | orphaned |     9
           24 | orphaned |     8
           25 | orphaned |     6
           26 | orphaned |     4
           27 | orphaned |     3
           28 | orphaned |     4
           29 | orphaned |     2
           30 | orphaned |     9
           31 | orphaned |     6
```
is over the last 740 epochs

**butta** 09:01
my lighthouse client talks to 720 unique ipv4 addresses, not sure what the 2k outgoing to US means on the right side 🤔
[attachment: unknown.png]

**protolambda** 09:09
Connection count maybe? Can be multiple per ip?

**butta** 09:11
syncing prysm now, lets see what i achieve there 😄

**agemanning** 09:31
Is this checking UDP also?

**butta** 09:33
i dont think so, the UI is very limited. Tool is called LittleSnitch on macOS

**agemanning** 09:34
Ok thanks. As a fun aside if you port forward (settings in your router) port 9000 is expect you'd see a lot more incoming. We have an update soon that will do this automatically for you if your router supports it.

**butta** 09:35
edit: yes it is checking UDP

**butta** 09:35
someone staking on a boat?
[attachment: unknown.png]

**agemanning** 09:36
Ah awesome. That makes a lot of sense. The UDP protocol is very chatty and likes to talk to everyone.

**butta** 10:28
has anyone digged into this deeper?
[attachment: firefox_2020-08-12_12-28-16.png]

**butta** 10:29
is this because many validators are offline or? since we are stable around ~75% participation rate, shouldn't more validators be at least positive?

**butta** 10:29
<https://beaconcha.in/charts/performance_distribution_365d>

**arnetheduck** 11:09
<@!471975503859810316> so if the orphans are higher, what about counting missing blocks + orphans? this will be higher than orphans because the offline validators will of course make their mark, but this should be uniform, so any differences should be blocks that were orphaned-but-seen or not seen at all

**djrtwo** 14:35
I'd be curious to see benchmarks on epoch transition times
iirc, many months ago  on optimized clients the addition of epoch processing was still a fraction of time of normal high-load blocks

**djrtwo** 14:39
I would go for more native optimizations first, but one thing clients can consider doing is to do the `process_slots` (including the epoch) transition for the next slot `N` immediately upon receiving the parent block for slot `N - 1`.  Then, at the start of the slot `N`, apply the block you've created or received

this would also give a slightly better lookahead on the start slot proposal role

**jgm** 17:50
I've been keeping an eye on the time between slot start and receipt of the relevant slot's block at my validator.  This isn't complete data (any blocks that arrive much after 4s aren't included in the output) but does give an idea that the spread is pretty big.

I'm also looking at some optimisations for prysm that may speed up proposals, which I guess is relevant given the number of prysm nodes out there.

(I also think I bumped into a DOS attack against prysm; where can I claim my reward? 😈 )
[attachment: screenshot_2020-08-12-184551.png]

**jgm** 17:51
(The above is a heatmap; darker colors indicate a higher number of blocks in that bucket)

**ryg9705** 18:47
<@!144468805697929216> There is a lot of cool data science that can be done on the testnet. I proposed an idea to analyze validators that never went online here: https://github.com/gobitfly/eth2-beaconchain-explorer/issues/192

**ryg9705** 18:48
Would be great if this data would be more easily accessible (maybe as a BigQuery dataset) without running your own node and dumping it into a SQL database over time.

**djrtwo** 18:50
> I also think I bumped into a DOS attack against prysm; where can I claim my reward?

$5k bounties for single client dos attacks are still up for the beta-0 nets. You can write up the issue without actually attacking the prysm-attack-0 net if you are confident in it

**protolambda** 18:55
<@134118181710200833> you may be interested in this previous project of mine. It pulls blocks via a client API, then transitions them with optimized python spec implementation, and pushes all state changes and block data into a postgres database. It may need some dependency version updates, but should otherwise work.

https://github.com/protolambda/e2db

**protolambda** 18:58
If more people are interested we can run it somewhere and try and publish the data. Either with public read credentials, or export as file or something like bigquery

**protolambda** 18:59
And feedback on the DB model would be appreciated. Data that can reorg is difficult to maintain in neat indexed tables. Maybe we should just keep it to finalized data, to simplify the datascience queries

**terence0083** 19:26
> 
> 
> I'm also looking at some optimisations for prysm that may speed up proposals, which I guess is relevant given the number of prysm nodes out there.
> 

<@!144468805697929216> re: optimization. If not running on latest master, I'd recommend try out `dev` flag. The majority of block proposal bottleneck is packing attestations in the block. There's great optimizations in `dev` and now in default with latest master. We switched from a naive greedy algo to max cov algo

**jgm** 19:31
<@!363800010518822915> thanks, this is a specific issue around eth1data that I spoke to Nishant about.  He's aware of it, but there are interactions with potential Ethereum 1 chain reorgs that make caching the result non-trivial.

Packing the attestations is the second most expensive part of proposing the block, though, so if that goes faster it will be a great help.


### 2020-08-13

**butta** 06:43
https://beaconcha.in/api/v1/docs/
more to come, Let me know if you want something specific 😇

**alex.g.t** 07:36
great work <@!97774605351010304> 👏

**ryg9705** 07:37
<@!97774605351010304>  /api/v1/validator/{index}/attestations would be great same for proposals.

**butta** 07:38
cc <@!471975503859810316>

**p_bitfly** 08:53
<@134118181710200833> https://beaconcha.in/api/v1/validator/6/proposals & https://beaconcha.in/api/v1/validator/6/attestations

**ryg9705** 08:55
<@!471975503859810316>  Thanks! I guess status 1 is attested status 0 would be missed?

**p_bitfly** 09:08
yes

**xtc0r** 09:14
<@!97774605351010304> Which tool is this?
[attachment: unknown.png]

**butta** 11:11
<@!293452142927151106> Little Snitch for macOS

**xtc0r** 12:08
Thx

**Deleted User** 13:31
hehe, using the same <@!293452142927151106> 
great tool


### 2020-08-14

**prestonvanloon** 04:04
Is anyone monitoring eth1 data votes?

**prestonvanloon** 04:05
I'm curious about how quickly we are reaching consensus on eth1

**jgm** 08:56
Following on from the conversation around seeing more orphans in the first few slots of an epoch, I gathered data from my node about the delay between start of a slot and the block for that slot arriving.  I'm ignoring anything above 12s for now (there are some out-of-order blocks that turn up 15-20 minutes after they are expected!).

The interesting part of the plot is in the bottom left, where you can see very few blocks arrive in the first second after epoch transitions.
[attachment: arrivaldelay.png]

**jgm** 08:56
And a zoom in on the interesting bit.
[attachment: arrivaldelay-detail.png]

**barnabemonnot** 08:59
<@144468805697929216> very interesting! would you be ok with sharing the data?

**jgm** 09:02
Sure.  This is the raw data as `(slot,slot in epoch,gap between slot start time and receiving block in ms)`.

There are some interesting items in there, like some blocks being received for slots before the slot starts (clock skew, I'd imagine) and various blocks being received well out of their slot (which could be my node missing the block first time around, and then requesting it when it's trying to reconcile later state, or just the block being really late).
[attachment: blocktime.out]

**jgm** 09:02
So a bit of filtering probably required, depending on what you're looking for

**barnabemonnot** 09:04
thank you! i am curious to check more clearly how it is distributed, i can't really tell from the line dots, although they really show the scattering for slot 0

**benjaminion** 09:05
> Is anyone monitoring eth1 data votes?
<@!399309815517544451> I did some analysis on Altona, and it wasn't great. Most clients could agree on the deposit root most of the time, but block roots were often all over the place which hindered getting over the 50% threshold for agreement surprisingly often. I'll see if I can run some numbers for Medalla over the weekend.

**jgm** 09:06
> thank you! i am curious to check more clearly how it is distributed, i can't really tell from the line dots, although they really show the scattering for slot 0
Yeah I started out looking for a trend, hence the zoomed-out view.  The only thing that jumps out visually is that slot 0 delays start much later and are much more spread out, but if you find anything else with better analysis it would be great to hear about it.

**barnabemonnot** 09:18
will report back!

**terence0083** 13:55
<@!97774605351010304> just a friendly heads up, the explorer hasn't been updated for the last 2 hours : )

**butta** 13:57
yep , <@!514429265001971732> on it

**poojaranjan** 13:58
https://medalla.blockaction.io/ seems to be working fine.

**poojaranjan** 13:58
[attachment: Screen_Shot_2020-08-14_at_9.57.29_AM.png]

**richguy81** 14:03
Yes.  pooja Ranjan.

**butta** 14:09
we back https://beaconcha.in

**butta** 14:09
ty <@363800010518822915>

**butta** 14:09
we should probably have some failover

**hsiaowei** 17:42
No finality for 7 epochs 😨

**prestonvanloon** 19:22
We have identified the issue in Prysm and we are pushing a fix in the next 20 minutes

**prestonvanloon** 19:23
Expect a post mortem document in the next 2 hours

**raulj** 20:09
New release is out which fixes the Prysm roughtime clock-skew bug.
Please pull latest docker images, :HEAD-d24f99, :latest, :stable, or :v1.0.0-alpha.21 as soon as possible.

https://github.com/prysmaticlabs/prysm/releases/tag/v1.0.0-alpha.21

**terence0083** 21:03
For anyone here interested about our responses to the incident, here is our post-mortem write-up: https://docs.google.com/document/d/11RmitNRui10LcLCyoXY6B1INCZZKq30gEU6BEg3EWfk/edit#

**ajsutton** 22:21
Participation seems to be getting worse - it had recovered to 58% or so but is back down to 42% again.

**ajsutton** 22:49
That has been a very interesting test of the various tools.  eth2stats is showing nodes as behind even though their head slot matches what it reports a current slot (I suspect because there are some Prsym nodes still off in the future).  Beaconcha.in and beaconscan have both had similar problems.


### 2020-08-15

**prestonvanloon** 01:04
We're about to push another fix

**prestonvanloon** 01:04
There was a mistake in the previous PR

**sproul** 01:05
A lot of people are about to get slashed, my node has ~3k attester slashings in the op pool, and there are lots in the recent blocks (from slot 75000 up)

**halfinney.** 01:07
do we know by what time the network is expected to stabilize?

**sproul** 01:52
(deleted previous message, realised I was double counting slashings from blocks at skipped slots)

**sproul** 02:27
817 validators have been slashed so far, by my count (that's total, but there were very few slashed until recently): https://gist.github.com/michaelsproul/6762223aea4840a901f5290aa1065ca6

**terence0083** 02:43
Most of the validators are hosted by prysmatic labs. We are working on a summary report now. Thanks <@!602753420033785856> for the heads up!

**terence0083** 02:46
On the bright side, some lucky proposers out there will be getting rich!

**butta** 04:22
what’s the cause for the slashings and how could that be avoided by the user? <@602753420033785856>

**butta** 04:23
it looks like we can’t sync our nodes for the explorer until the network stabilizes

**terence0083** 04:30
> what’s the cause for the slashings and how could that be avoided by the user? <@!602753420033785856>
<@!97774605351010304> this was a prylabs infra oversight, we are drafting a blog post on it now. Will share it with the community on monday. Most of the users didnt get slashed because there's local protection DB on by default

**butta** 04:37
thanks <@363800010518822915> 
the network was down but doesn’t look too bad to me if those slashings could have been avoided.

**butta** 04:39
also, what’s the incentives in this case to have a better client diversification in the network if the penalties are small?

**butta** 04:39
maybe your post can cover these q‘s 😅

**terence0083** 04:42
We'll definitely cover them! Also if this was mainnet, I'd imagine most prysm validators would already have migrated to lh/teku/nimbus/lodestar

**terence0083** 04:42
The penalties with quadratic leak will get steeper

**philcares** 06:53
How fast is migration possible? Like are there any time constraints by design to switch clients?

**somer112** 07:27
<@!707707212184944702> I think it could be quite fast if you keep a beacon node for a second client running in sync with your Eth1 node without running its validator. If the first client gets into trouble you shut it off and fire up the validator for the second client.
Time constraint is that you'd have to be careful not to get slashed by making sure the validator for the second client isn't acting in the same epoch as the first client. So worst case ~6.5 mins? If the second client has slashing protection you wouldn't need to worry.

**philcares** 08:21
Ok, that sounds reasonable. Are you keeping a beacon node for a second client running?

**somer112** 08:53
Not right now. I tried a few scenarios with Prysm, Lighthouse, and Teku running on the same instance. My general setup guides for those clients are here (https://medium.com/@SomerEsat) if you want to set them up yourself. Haven’t tried Lodestar or Nimbus at all, yet, but I’m going to write guides for them too, and after that I’ll explore additional scenarios.

**alex.g.t** 12:08
> That has been a very interesting test of the various tools.  eth2stats is showing nodes as behind even though their head slot matches what it reports a current slot (I suspect because there are some Prsym nodes still off in the future).  Beaconcha.in and beaconscan have both had similar problems.
<@340345049063882753>  this is weird, the coloring of the nodes is done by interval from local browser clock, it should not have been affected by this. the whole network could stop and the top slot counter would go on, not caring one bit about our tears of sadness :p

**alex.g.t** 12:30
like now 😢

**superphiz** 12:52
I don't want to live in a world where machines are ambivalent to my tears.

**benjaminion** 17:55
> Is anyone monitoring eth1 data votes?
> I'm curious about how quickly we are reaching consensus on eth1
<@!399309815517544451> This might not be top priority right now, but here's my analysis for future reference: https://github.com/ethereum/eth2.0-specs/issues/2018

**bobcat6146** 19:03
To eth2 devs and researchers, 

i have been wondering, at the time of finality difficulty due to participation rate drop, why we have to wait for the participation picking up, many cases very long time. Should there be a way to rescue, quickly, a emergency method?

Treating the network as a battle ground, and staking token as army, we should have reserve stakes, just like reserve army, ready at hand, and put into fighting at emergency situation like this.

One of the short coming of staking is that, once deposit is made, validators are activated, tokens must be put in use, they cannot be in standby state, otherwise, penalty will be imposed. Can we add a reserve state, for some tokens are only placed into reserve state, only put into use in the emergency situation like this. Those reserve stakes / token won't be count into total deposit, won't be calculated in participation rate.

**torfbolt** 19:07
<@387720149345763329> what you're proposing is fundamentally opposed to the principle of decentralization. There is no god mode switch in eth2 and there are good reasons for this.

**bobcat6146** 19:10
reserve stakes could also be decentrlized

**bobcat6146** 19:12
if you have done stock trading, you'll know traders always have reserve cash, only put in use in rare cases. those cash will be returned to reserve when the situations are over.

**bobcat6146** 19:16
Now i want to deposit more to help the situation, but that won't help. cause new deposit takes hours to be activated, and no finality, no new validator will be activated, thus partitipation rate can't go up.

**bobcat6146** 19:17
Couple of lighthouse and prysm testnets died this way.

**bobcat6146** 19:21
<@!291925846556540928> <@!573787335796326400> <@!311971895828283393> <@!361447803194441738>

**benjaminion** 19:25
<@387720149345763329> How would reserve stakes help? Existing stakes can be transferred to working clients quite easily. The problem is that the network is so messed up it doesn't help. Reserve stakes does not solve this.

**bobcat6146** 19:29
"Existing stakes can be transferred to working clients quite easily. " -- it is not happening

**bobcat6146** 19:31
keystores / validator/ stakes are not multi-clients compatible this time. I've been trying to do swap between lighthouse and prysm, IMPOSSIBLE.

**imman6820** 19:34
Import from launchpad cli keystore to prysm and also to lighthouse (ex.). Keep your preferred client running and only the beacon chain of your backup client. If the first client goes down, startup the validator of your backup client and its quick because the beacon chain is already synced.

**bobcat6146** 19:36
launchpad can't do batch deposit.

**bobcat6146** 19:36
For 1000 copy stake, you have to click 1000 confirmation button ...

**imman6820** 19:38
~12.8 million $? 🤷‍♂️

**bobcat6146** 19:39
1000*32=32k eth

**torfbolt** 19:39
For someone who thinks transferring keys is IMPOSSIBLE...

**bobcat6146** 19:40
that is 1000 transactions, for each transaction, metamask ask for confirmation

**bobcat6146** 19:40
i've raised the issue weeks before, at the launch

**bobcat6146** 19:40
so i used lighthouse batch deposit

**bobcat6146** 19:41
transferring key is only possible / practical for a few keys, not for many keys

**imman6820** 19:42
From lighthouse to prysm? if you have your mnemonic you could do an account recover in prysm. All keys in one shot. But anway I think i'm in over my head here.

**bobcat6146** 19:42
you were not involved in my discussion wsith lighthouse and prysm. not possible

**bobcat6146** 19:43
they don't have tools

**torfbolt** 19:44
<@387720149345763329> take a look at the ethdo tool, you can do all of this with it

**bobcat6146** 19:44
not

**bobcat6146** 19:44
i asked <@!144468805697929216> already

**benjaminion** 19:44
We'll, this seems like a much easier problem to solve than changing the protocol.

**bobcat6146** 19:44
yes

**bobcat6146** 19:44
but please give me the tools

**bobcat6146** 19:46
seems like i'm the only one went through the trouble - making batch deposit and trying to convert keys to different clients

**benjaminion** 19:47
I've read keys from the Launchpad, from LH and from ethdo into Teku, no problems.

**bobcat6146** 19:47
yes. no prblem. however, not for large number of keys

**bobcat6146** 19:47
can't do batch deposit in launchapad, again

**benjaminion** 19:48
That's a different issue entirely.

**bobcat6146** 19:49
so there you go, large number of keys cannot switch to different client, and prysm client had problem

**benjaminion** 19:53
I really don't understand. I'm perfectly able to transfer large numbers of keys from other clients into Teku. I can't speak for other clients, but this actually works. Prysm put support for standard key stores in place just before Medalla aiui.

**bobcat6146** 19:54
they changed it

**torfbolt** 19:56
No they didn't, you can batch import arbitrary numbers of keystore files into prysm, just did it today.

**bobcat6146** 19:56
launchpad right?

**torfbolt** 19:57
Doesn't matter where they come from, standard keystore format

**bobcat6146** 19:58
it matters. lighthouse also uses standard keystore format

**bobcat6146** 19:58
looks like all clients use the same standard

**bobcat6146** 19:59
both teams thought they can import other teams' key files, both were wrong

**torfbolt** 19:59
Maybe we should move this discussion to the ethstaker discord to keep this channel for r&d discussions

**bobcat6146** 20:00
ok

**torfbolt** 20:28
Has anyone looked at the chain data to see if we have partitioning/forks? From eth2stats.io it looks like there's a few separate groups of clients moving the chain head forward.


### 2020-08-16

**ansgar.eth** 11:49
Presumably a very basic question, but looking at my validator node over the past few hours struggling to keep up with the network, I noticed that for epochs where the node is unable to perform its attestation duties my validator balance is going down quite a bit (~0.0009 ETH for the latest epoch), which I understand to be the inactivity leak, currently increasing in magnitude over time while the network is not finalizing. However, for the rare epochs in between where my attestations do get included, I also see a (considerably smaller) decrease in balance (~0.00001 ETH), where I would have expected positive rewards instead. Can someone explain what is happening there?

**ansgar.eth** 11:50
(first time participating in a testnet, haven't followed phase0 closely)

**benjaminion** 12:17
<@415548822983278593> No-one gets any positive rewards for attesting during a period of non-finalisation. The best you can do is to keep performing your duties, in which case your position will be neutral (no gain or loss).

**ansgar.eth** 12:24
Ah okay, thanks. I assume the small decrease is then the result of delayed attestation inclusions due to the network health. So if I were able to reliably keep up with the head of the chain and have my attestations included immediately, I should get to a best case of neutral rewards (while the network is still not finalizing), makes sense.

**jgm** 12:28
Not sure that works in the real world.  If you're in a finality leak then by definition at least 1/3 of the blocks wont' be produced (outside of something *really* funky going on with the network).  As such, you would expect to have a significant number of your attestations not be included in a timely manner, and hence still lose money.

Not as much as if you weren't attesting, obviously, but I don't see how you'd come out even in such a situation even if you were personally behaving perfectly.

**benjaminion** 12:40
Yes, I should have said that the best you can hope for is to lose nothing in these circumstances. In practice, you'll most likely leak some stake.

**superphiz** 13:10
Is anyone able to issue a daily status report on the state of the network and the mitigations?

**prestonvanloon** 14:01
I can try. Medalla is currently experiencing a highly chaotic chain event and is just over 400 epochs since finality. Participation is around 25%. Prysmatic Labs team has a PR in progress to improve initial sync and we are expecting to have that released today. Following that, we're resuming our root cause analysis of the original clock skew issue for our formal report, to be released Monday or as soon as possible this week.

**jgm** 18:48
I'm failing to track down a bug of some sort in the testnet due to its lack of finality, so wanted to highlight it here so that the client teams can take a look.

Slot 1005, the first aggregated attestation.  The aggregation bits are different across different clients.  Lighthouse and Teku think they are `0x69b9f5fd2ff39f3a46ce7a65fce35ceff97fbc*3*f`, and Prysm thinks they are `0x69b9f5fd2ff39f3a46ce7a65fce35ceff97fbc*1*f`.

This discrepancy is echoed in many other attestations both in that block and others.  In general it seems like the high bit of the low byte is going missing in Prysm (or being added in Lighthouse and Teku).

One possibility that springs to mind immediately is that prysm is either sending data in its internal bitfield format over the wire, or assuming that incoming data is in its internal bitfield format.  This would explain why the high bit goes missing, as that bitfield format uses that as a start-of-field marker (see https://github.com/prysmaticlabs/go-bitfield/blob/master/bitlist.go#L9-L17 for details).  But by the time I'd set up some instrumentation to see what was going on on the wire the network died so can't test my theory.

So I'm afraid I'm providing a problem without a solution; hopefully the client teams will be able to work this one out pretty easily.

**djrtwo** 19:14
these are attestations seen on the wire? or on chain?

**djrtwo** 19:14
I'm assuming on the wire, because on chain would imply a consensus failure

**djrtwo** 19:15
or is this just a data export issue?

**djrtwo** 19:15
if these are on chain and clients didn't have a consensus failure, then it just seems to be a read/export issue right?

**protolambda** 19:16
The last byte has a delimiter bit that may be printed with/without depending on implementation

**jgm** 19:19
Yep it could just be a presentation issue.  The values came from the APIs of the clients.

**ajsutton** 20:44
From memory, Teku and Lighthouse are serializing the bitlist as SSZ so it has the last byte delimiter.

**protolambda** 20:50
Indeed, 3 = 0011 in last nibble (left hand last byte), whereas prysm prints 1 = 0001 in the last nibble. So the delimit bit may be missing there

**protolambda** 20:52
If you are formatting as hex, it makes sense to include the delimit bit, otherwise there would be no way of telling how many bits in the last byte are part of the bitlist

**jgm** 20:57
Prysm value I obtained from grpc so it would make sense for the delimiter to not be present

**protolambda** 20:57
Do they encode the bitlength separately?

**jgm** 21:01
Not sure of the encoding on the wire but the resultant struct has a Len() function that returns number of bits

**protolambda** 21:04
In many clients, as well on the wire, the bitlist is presented as a byte array with delimit bit in last byte, to save space (compared to separate length, or bool array). The delimit bit is sufficient to tell the length from, and does not need to be encoded separately if you do it this way.
Just details though, I think it's only a presentation difference issue here

**jgm** 21:07
Yep looking that way. Apologies for the confusion

**goldbbb** 23:58
I'm interested in being a test net validator, is there a step by step of how to get setup as a validator on medalla?


### 2020-08-17

**jed1559** 01:10
<@!743352062481530970> https://medalla.launchpad.ethereum.org/

**dhananjay2772** 05:16
Keep it 👆

**butta** 11:24
Out of curiosity, how much time are we giving Medalla? Assuming the worst case... 
I'd rather have a plan now than waiting for weeks 😅

**donschoe** 11:31
It's no longer recoverable?

**donschoe** 11:31
Sorry just checking in after the weekend.

**butta** 11:36
we are trying to revive it, prysm pushed a new release ~12hours ago

**protolambda** 11:37
Should be recoverable, just need more participants to update their nodes, get synced, and converge on something to attest

**butta** 11:39
i've said in the prysm discord: 
My i7 6700k is currently sitting at 30-50% CPU usage, assuming many users have pi's and other weaker CPU's, they probably won't be able to stay in sync

**protolambda** 11:40
How many peers is it serving? How many validators is it running? (affects amount of gossipsub work)

**butta** 11:40
30 peers, 50 validators

**benjaminion** 22:18
I've done a "Medalla Meltdown" special edition of What's new in Eth2. Enjoy! https://hackmd.io/@benjaminion/eth2_news/https%3A%2F%2Fhackmd.io%2F%40benjaminion%2Fwnie2_200817

**raulj** 22:19
Hi <@!573787335796326400> , awesome! Would be nice to clarify that the issue was not due to clock sync, but rather a critical bug in our fix for it

**raulj** 22:19
We are working on a blog post detailing the entire incident

**raulj** 22:20
basically, the roughtime issue resolved itself in 90 minutes, but we pushed out a fix for it that was critically flawed and broke everything

**raulj** 22:20
if we hadnt acted, the network would have gone back to normal

**ralexstokes** 22:25
<@!573787335796326400> interesting point about switching clients "mid-bug", that almost suggests that not only do we want validator interoperability but also the ability for a validator to import/export their history which would simplify a lot of these slashing scenarios

**raulj** 22:26
Many validators actually got slashed by doing this migration process

**ralexstokes** 22:26
oh you basically say this, should have kept reading

**ralexstokes** 22:26
i imagine raul

**raulj** 22:26
They migrated to a different client, and due to having produced a block 4 hours in the future in Prysm due to the roughtime bug, they got slashed 4 hours later once they were attesting in the other client

**ralexstokes** 22:26
makes sense

**raulj** 22:27
We gotta think about how to migrate the slashing protection history as well

**raulj** 22:27
Seems like keys might not be enough

**paulhauner** 22:28
> We gotta think about how to migrate the slashing protection history as well
<@311971895828283393>  A JSON/YAML interchange format would be good for interop and also debugging around when you actually signed attestations vs when the network lost them.

**raulj** 22:28
That sounds great, we can definitely write a tool to migrate our internal representation of slashing protection into a readable format

**paulhauner** 22:32
> That sounds great, we can definitely write a tool to migrate our internal representation of slashing protection into a readable format
<@311971895828283393> I think we could do the same, would need to run it past Michael

**benjaminion** 22:37
> Would be nice to clarify that the issue was not due to clock sync, but rather a critical bug in our fix for it
<@311971895828283393> I looked through the incident report but couldn't really get a handle on the details of that bug. I'm not entirely convinced the network would have easily returned to normal even w/o the bug - but I'll add a note.

**raulj** 22:38
Sounds good, we'll post here once our report is out. Roughtime recovered by itself within the span of 90 minutes. The reason it got worse was because we pushed a fix that removed all critical features for our beacon nodes to function, and everyone tried to update at once

**djrtwo** 22:39
Do we have evidence that users got slashed when trying to migrate or we just assume. Just curious, I know its possible in this scenario

**raulj** 22:39
Yes indeed, we can try to get in touch with some of them if needed

**raulj** 22:39
it happened to people that switched clients in the period of the roughtime bug

**djrtwo** 22:40
One thing to consider is that as long as a VC never signs an attestation with an earlier justified epoch than justified in latest message and as long as  VC never signs an attestation for same or earlier epoch than latest message, then you only need the validators latest message to migrate safely.

**raulj** 22:40
It also happened to some of our stakers that cleared their validator DB during that period of time, or didn't have a persistent volume in their running cloud instance / docker container

**djrtwo** 22:41
These two rules would need to be enforced on both VCs so you take the risk of both pieces of software during the migration

**djrtwo** 22:41
But the rules can be extremely well audited and only pertain to the vc logic

**ajsutton** 22:43
Teku only records the highest block number, target epoch and source epoch that we've signed for our slashing protection.  It means if we'd had the time sync issue and signed something 4 hours in the future we wouldn't have signed anything else for 4 hours but it makes slashing protection dramatically simpler and use a tiny amount of disk space which is nice.

**djrtwo** 22:44
nice

**djrtwo** 22:45
yeah, so again IF VCs always respect the following two rules, then import/export latest message provides safety in migration
1. Never sign an attestation with an earlier justified epoch than previous max
2. Never sign an attestation with head epoch as less than or equal to previous max

**ajsutton** 22:46
You also want to avoid signing a block with a slot less than or equal to previous max

**djrtwo** 22:46
yes, sorry! block as well. doh

**djrtwo** 22:47
so we have two options
1. standardize import/export of latest message (block and attestation) [or just a subset of the data, e.g `attestation_source: epoch, attestation_head: epoch, block: epoch`
2. standardize import/export of entire slashable DB (which is very likely to be very different across clients)

**djrtwo** 22:47
I vote (1)

**paulhauner** 22:48
2 isn’t necessarily different, you could make an interchange format

**djrtwo** 22:48
I mean different in the sense that teku doesn't even track all attestation, just latest

**ajsutton** 22:49
Ben made me write our signing records in a human readable form so we store a yml file for each validator we run containing:
```
---
lastSignedBlockSlot: 25
lastSignedAttestationSourceEpoch: 2
lastSignedAttestationTargetEpoch: 3
```

**paulhauner** 22:49
I’ll have to run it past Michael, a little hesitant to introduce new paths here and downgrade what we have currently

**paulhauner** 22:49
But that might be misplaced

**djrtwo** 22:50
it wouldn't necessarily downgrade your current DB. It would just provide the starting point when someone enters into lighthouse

**djrtwo** 22:50
but yeah, chat with michael

**djrtwo** 22:52
and given that a client _can_ operate with that minimal info, you'll need to be able to start with that minimal info as a seed if you want to be able to accept users  migrating from clients operating with minimal info

**paulhauner** 22:54
I think our DB is just a list of those minimal format, might be possible to make a format that supports both

**paulhauner** 22:54
Might be able to just add a rule that says never act on things earlier than the earliest entry

**djrtwo** 22:55
that is safe


### 2020-08-18

**sproul** 00:12
Hey all, for slashing protection migration I would prefer to support Lighthouse's native format, which is the list of all attestations + blocks signed, but I think we could wire something up to support the minimal format for this temporary emergency.

The minimal approach is safe, but identifies false positives that our scheme does not

**sproul** 00:16
How does everyone feel about this conversion from the minimal/Teku format to a Lighthouse slashing DB?

1. Create "synthetic" (fake) block entries for all slots from 0 to `lastSignedBlockSlot`
2. Create one synthetic attestation with `source: 0, target: lastSignedAttestationTargetEpoch`, this surrounds almost all votes that a val would make, but doesn't catch potentially slashable attestations with `source: 0` (because they aren't surrounded)

**paulhauner** 00:25
<@!602753420033785856> are you thinking a fairly agnostic YAML format that contains the minimum required info?

**paulhauner** 00:25
versuses something tightly tied to our schema?

**sproul** 00:25
yeah, I'm drafting a JSON spec now

**sproul** 00:26
I don't like YAML particularly, but we could also go with that

**paulhauner** 00:26
oh yeah cool, i'm easy. we seem to have a delicious mix of both formats in eth2

**paulhauner** 00:26
maybe you could do TOML, mix it up a bit 😛

**paulhauner** 00:27
I haven't seen XML in a while

**ajsutton** 00:33
We've pushed towards YAML everywhere in Teku because the spec already uses that for network definitions. I think JSON only appears in the REST API for us so would be nice to stick with YAML for this.  We originally did use TOML for our config file...

**sproul** 00:36
If we go with YAML I'll need to brush up, I'm not confident writing a YAML spec off the top of my head

**djrtwo** 01:03
<@602753420033785856> Are you suggesting that lighthouse would take the "minimal" and fill in the "maximal" locally? or that teku should output that?

**sproul** 01:04
we'll fill it locally

**sproul** 01:04
it's a bit dodgy though

**djrtwo** 01:04
in which respect?

**djrtwo** 01:05
The 0->last_signed_target does prevent surround in all cases if you are tracking maximal surround in your slashing protections

**djrtwo** 01:05
at, I see

**djrtwo** 01:05
sorry

**djrtwo** 01:09
hmm so because the protocol should never wrt source epoch (this is fundamentally against the fork choice and is the source of clear equivocations), it is very reasonable to have a rule in VC to never vote with a source earlier than your latest vote

do you have reasons that you want support this functionality (voting for earlier source than latest vote)? <@!602753420033785856>

**sproul** 01:23
<@!291925846556540928> I think we could support that in a straight-forward way, yeah. I'll add that check when updating

**sproul** 01:34
How does this look as an interchange format?

https://hackmd.io/@sproul/Bk0Y0qdGD

CC <@!311971895828283393> <@!399309815517544451> <@!118185622543269890>, do you think Prysm could export its slashing protection database in the complete format? What incompatibilities (if any) do you see?

<@!340345049063882753> it's in JSON for now, sorry

**kiwi.eth** 01:35
Hey sproul, looking

**kiwi.eth** 01:35
Prysm's slashing protection is currently very simple, we only record the source and target epochs of attestations we've made, and the slots we've proposed for

**kiwi.eth** 01:36
It could be an easy addition to add more data like the attestation and block  signing roots, we could do that

**ajsutton** 01:36
Teku would only be able to export the minimal format but it would be simple enough to be able to import from either that or the complete format.

**djrtwo** 01:37
<@!602753420033785856> is the signing root used for anything?

**kiwi.eth** 01:37
as for the format, complete works better for us

**sproul** 01:39
the signing root is only necessary for allowing the same attestation to be republished

**sproul** 01:39
we could make it optional and just set it to all zeroes in LH's internal DB

**djrtwo** 01:39
I see

**djrtwo** 01:47
I suggest standards make their way to EIP ERCs to get better adoption over time
That said, don't worry about it right now, loose agreement here is sufficient to get moving 🙂

**sproul** 01:54
Yes, I was thinking it needs a better home than my HackMD

**sproul** 02:25
OK, I'm working on import/export for Lighthouse now, if y'all do the same, we can interop!

**sproul** 02:26
The signing_roots are optional

**sproul** 04:23
Is everyone OK if I de-quote the integers in the spec?

**sproul** 09:11
Did my best to implement import/export today, but didn't get as far as making a CLI. WIP PR is here https://github.com/sigp/lighthouse/pull/1544

**butta** 10:22
[attachment: unknown.png]

**butta** 10:22
<@!584920944762552346>  32gb mem usage?

**ajsutton** 10:44
It uses what you give it. 🙂 My nodes are keeping up with 13Gb at the moment, but I've explicitly let it have a lot of RAM and haven't tried tweaking it down yet.  Main focus is on reducing CPU usage at the moment.

**ansgar.eth** 10:54
> <@!584920944762552346>  32gb mem usage?
the node seems to not be on the majority fork btw 🙂

**ajsutton** 11:16
We have a PR I’m testing out overnight that fixes some more issues. But which fork you wind up on does depend a lot on which peers you follow first. Teku is spending a lot of time syncing different forks at the moment. It’s getting there though - I have non validating nodes tracking well and nodes with 256 validators starting to get some attestations out but sometimes falling behind.

**ajsutton** 11:16
Got a few more improvements in the work which should help a lot. All just has to happen one step at a time rather than rushing and making things worse.

**raulj** 15:36
Published our detailed account from Prysmatic Labs of everything that happened to the Medalla testnet this past weekend, along with root cause analysis and our detailed plans moving forward: https://medium.com/prysmatic-labs/eth2-medalla-testnet-incident-f7fbc3cc934a

**alon.ssv.network** 15:43
<@!311971895828283393> thanks!

**butta** 17:59
Shows the participation rate per epoch, takes 2minutes per epoch though 
https://beaconcha.in/epochs

**butta** 20:53
<@!573787335796326400> are Teku validators down?

**butta** 20:53
according to eth2stats teku nodes are down, we need you 😄

**benjaminion** 20:54
<@!340345049063882753> decided to reboot them to take advantage of a couple of updates - should be back in a few mins! (I'm doing the same with mine)

**raulj** 20:55
Thanks <@!573787335796326400> !


### 2020-08-19

**ajsutton** 03:27
Within a rounding error of justifying.  So close!

**ajsutton** 03:31
Nope, dropped off again.

**butta** 06:42
[attachment: firefox_2020-08-19_08-42-25.png]

**butta** 06:42
we need one more whale to join the party 😭

**talkabhi4601** 06:49
<@97774605351010304>  voting for what can you share link please.

**butta** 06:50
share link to what? 😄 
we need active validators to turn on their validators <@!740520906392338484>

**talkabhi4601** 06:50
<@97774605351010304> that's fine

**deboredguy** 06:51
<@740520906392338484> https://beaconcha.in/epoch/3315 for e.g.

**talkabhi4601** 06:53
<@322197719714103297> thanx josh

**arnetheduck** 11:18
added a few nimbus nodes to https://eth2stats.io/medalla-testnet that are currently following medalla head - will be upgrading our fleet later today which should hopefully bring a few more validators to the mix

**butta** 11:48
63% participation rate

**butta** 11:48
more exciting than the actual launch

**butta** 15:14
we added a progress bar on the front page and the amount of validators we need in order to finalize. 2.1k to go!
[attachment: firefox_2020-08-19_17-14-29.png]

**superphiz** 15:27
I have eight idle keys for lodestar, once i get those up we'll be 0.004% closer!

**benjaminion** 16:07
Restarting our PegaSys Teku nodes - they had fallen behind and weren't usefully contributing in any case. That's 1024 validators! Unfortunately, restart might take 2-3 hours... (we have a fix for this, but it is not reviewed and deployed yet.)

**butta** 17:19
<@!573787335796326400>  could you update us once you guys are in sync?

**butta** 17:19
1000 validators left..

**benjaminion** 17:29
Might be a little while longer - investigating an issue, but on the plus side we'll deploy the fast-start.


### 2020-08-20

**stefantalpalaru** 00:22
Our 6 Nimbus nodes, with a total of 1024 validators attached, are now in sync.

**djrtwo** 00:33
Hell yeah!

**nishant0** 11:03
Finalized again !

**butta** 13:46
working again https://www.beaconcha.in/

**butta** 13:46
( please keep finalizing 😛 )


### 2020-08-21

**leobago** 11:00
Hi all, do we have a report (besides prismatic's one) that provides data and timings about the crash of last weekend?

**leobago** 11:01
something like at time xx:xx this client started to be out of sync..

**leobago** 11:01
time xx:xx a new version is released

**leobago** 11:01
time xx:xx this many nodes restart

**leobago** 11:02
time xx:xx this number of nodes are out...

**leobago** 11:02
etc etc

**leobago** 11:03
the idea would be to be able to replay this in a simulation

**protolambda** 11:05
Unfortunately a lot of it happened over the weekend, so not everything was tracked as closely. Prysmatic has a system set up to track incidents like this though, so maybe they have such data.

**protolambda** 11:06
Another problem is that clients prune away non-finalized chains, so reconstructing the whole event will be quite difficult

**leobago** 11:07
I see, that is unfortunate

**protolambda** 11:09
And although we're now building something to monitor the network more closely, at the time we didn't monitor extensively beyond eth2stats, and our own nodes. And each node has their own point of view, with different forks, due to the following sync problems after the event. So it's hard to say exactly how many nodes went out, and which forks were made.

**protolambda** 11:11
Currently building some infra to manage multiple rumor instances better, and have them crawl + collect gossip data next. It already has functionality to aggregate and tee peerstore changes, poll status/metadata, etc. Maybe next time there's something interesting on the net, we can replay it.

**leobago** 12:12
good, do you have a link to this monitoring tool?

**leobago** 12:13
or is it just rumor plus some few scripts on top of it?

**protolambda** 12:13
rumor is open source, `peerstore create` and `peer track ...` commands may be what you are looking for.

**leobago** 12:14
we will take a look at it

**protolambda** 12:15
For orchestrating more rumor instances, and merging their work, I'm more hesitant to make it open source, as it's more of a devops thing than a programming thing, and exposes the network to more than just friendly crawling

**leobago** 12:16
we are writing a small user guide on rumor, similar to what you did

**leobago** 12:16
https://github.com/leobago/BSC-ETH2/tree/master/rumor

**protolambda** 12:16
If anything, we'll harden the spec against any attacks we come up with. And anyone is welcome to try and use rumor to strike up some attacknet bounty

**protolambda** 12:16
Great 👏

**leobago** 12:16
so we will be documenting on those functions as well

**protolambda** 12:16
The other guide, if anyone can't find the link anymore: https://notes.ethereum.org/@protolambda/rumor-tutorial

**protolambda** 12:17
The peerstore tracking is relatively new, don't have that in my own tutorial just yet, but it's there

**leobago** 12:17
ok, we will explore that and document it

**leobago** 12:17
we could do a merge later

**protolambda** 12:19
The idea is relatively simple though:
- create 1 peerstore
- create N hosts, using the same peerstore
- make the hosts crawl the network, with the many p2p commands in there, including some specifically for polling
- peerstore is updated like in any normal libp2p app
- peerstore changes are tee'd: like the common linux tool, just pipe the same changes to a log, with support for different formats, and soon streaming to external server

**protolambda** 12:20
And the evcsv/evjson formats translate the peerstore structure into something more readable and structured, for easier processing.

**protolambda** 12:21
Anywaay, I'll open up a channel for tooling/datascience, and then we don't spam this channel too much. Sorry everyone 😅

**leobago** 12:22
awesome, thanks <@!203220829473996800> !

**protolambda** 12:34
<#746343380900118528> is now open! And we'll open up some challenges for data-science in Eth2 soon, stay tuned 🙂

**arnetheduck** 14:12
one tool we have is `ncli_db` that can take a nimbus database and extract states/blocks from it, as well as replay the entire block history - this is pretty useful on something like medalla because the non-finalized period is stored in the database as well

**protolambda** 14:17
added to the tooling list doc. See <#746343380900118528> for more tooling discussion


### 2020-08-22

**superphiz** 19:47
Can someone pop into ethstaker and help us/this user understand why he was slashed? 
https://discordapp.com/channels/694822223575384095/694822223575384099/746815803109670992

**superphiz** 19:52
thanks - terence is dm'ing the user.


### 2020-08-23

**imman6820** 05:11
On the last eth 2 call there was discussion about naming phase 0 launch as Phase 0 Candidate or something along those lines. Given the current participation issues on Medalla, could mainnet launch be labeled as an incentivized testnet with real eth that rolls over into phase 1?


### 2020-08-28

**philcares** 08:01
Quite silent in here lately. How's Medalla going?

**benjaminion** 08:57
All quiet for the last week or so 😀 I'm seeing participation at 75-80% most of the time, with occasional dips. But things are finalising nicely. Seeing Teku, Lighthouse, Prysm and Nimbus clients all keeping up well. The queue for new validators to get activated is 2 weeks long. (Something will probably blow up soon and I'll get accused of jinxing it 😂)

**dhananjay2772** 09:03
🤑

**philcares** 09:49
> All quiet for the last week or so 😀 I'm seeing participation at 75-80% most of the time, with occasional dips. But things are finalising nicely. Seeing Teku, Lighthouse, Prysm and Nimbus clients all keeping up well. The queue for new validators to get activated is 2 weeks long. (Something will probably blow up soon and I'll get accused of jinxing it 😂)
<@!573787335796326400> So, business as usual 😂

**alex.g.t** 19:05
please don t break it, lining up some deposits for next week(s) :p

**alex.g.t** 19:06
last time i sent a deposit prysmatic labs didn t sleep for 5 days....


### 2020-08-31

**sproul** 00:11
PSA: I've bumped the version on the slashing protection interchange spec to v2 to reflect the change from unquoted integers to quoted integers. There might be a few more breaking changes coming soon too, as we move towards an EIP

https://hackmd.io/@sproul/Bk0Y0qdGD

**butta** 13:03
https://beaconcha.in/blocks?q=%40terence
You can now search for usernames


### 2020-09-15

**wschwab** 12:25
Is there somewhere I can direct someone who wants to use a local Goerli node to connect to Medalla (no browser wallet, just using the local node)?

**butta** 13:09
<@!203220829473996800> new spadina channel?

**djrtwo** 13:20
Done


### 2020-09-16

**paulhauner** 06:10
We just went 10 epochs without finality

**paulhauner** 06:11
We're finalizing normally now, though.

**nishant0** 06:11
It was mostly <@!708066730080993331> going offline, but he has his nodes up now again so we should be good


### 2020-09-23

**philcares** 08:00
So, I have 5 Validators running now for over a month at Medalla. Why is Att. Effectiviness varying between 95% and 40% according to Beaconchain? They are all running within the same Wifi and on the same machine.

**jgm** 08:04
Just released chaind https://github.com/wealdtech/chaind that pulls key Ethereum 2 data in to a PostgreSQL database.  Details on the website.

**prestonvanloon** 18:26
Goerli is down/stalled.

**prestonvanloon** 18:26
<@!557201004060213248> are you aware?

**prestonvanloon** 18:45
Goerli seems to be moving again now


### 2020-09-24

**philcares** 05:51
> So, I have 5 Validators running now for over a month at Medalla. Why is Att. Effectiviness varying between 95% and 40% according to Beaconchain? They are all running within the same Wifi and on the same machine.
<@!707707212184944702> anyone?

**donschoe** 10:01
The Goerli incident yesterday was triggered by one validator updating/restarting and another one lagging behind. It was quickly resolvable though. We have to keep in mind that Clique was never intended for production usage. However, if we want to harden networks such as Goerli, I would recommend revisiting EIPs 2181, 2182, and 2183.

**djrtwo** 20:49
<@707707212184944702> You should try the discord for the specific client you've been running


### 2020-10-01

**donschoe** 07:15
Good morning, my disk was full when I woke up this morning. It turns out that it was due to my 5 clients on Medalla.

* Lighthouse 146 GB
* Nimbus 130 GB
* Lodestar 60.8 GB
* Teku 12.3 GB
* Prysm 4.3 GB

Are Teku and Prysm pruning? Why is there such a high difference in database size required?

**paulhauner** 07:36
We had a pruning bug fixed several versions ago. You need to resync to benefit from reduced size.

**benjaminion** 07:46
Teku prunes by default. Our DB (RocksDB) is a little eccentric - it grows for a while and every few hours gets compacted down to a fraction of the size. So the size you see depends on where in this cycle you measure it.

**arnetheduck** 12:03
nimbus has some recent pruning fixes as well - resync would take care of it - there's probably log files in there as well that might be over the top - we're working to reduce those

**terence0083** 13:37
Prysm by default saves beacon state to DB every 2048 slots. 4.3GB sounds about right to me. This assumes the beacon nodes don't have to serve much historical requests because it's slower to generate historical states. For "histroical data friendly" beacon node, we can adjust `--slots-per-archived-point` (e.g. setting that to 64 means saving a beacon state to db every 64 slots) LH has a great doc on this: https://lighthouse-book.sigmaprime.io/advanced_database.html My apology that prysm is lacking this doc, we'll get it done before mainnnet

**djrtwo** 13:39
can confirm that recent lighthouse data-dir is 6GB on default settings and recent release

**donschoe** 14:32
ok, I'm resyncing all of them. the databases are as old as Medalla 🙂

**donschoe** 14:47
I've compared sync metrics again, this time 400k slots on Medalla.

Here's the data: https://github.com/q9f/eth2-bench-2020-10


### 2020-10-04

**mysticryuujin** 14:55
Are there any charts showing the state growth of Medalla for storage? I'm curious what kinda storage would work "long term" (a couple years). Ignoring ETH1 node size of course.

**mysticryuujin** 14:56
found one: https://beaconscan.com/stat/chaindatagrowtharchive

**mysticryuujin** 14:57
No "non-archive" chart though

**superphiz** 15:39
That would be an interesting suggestion for the medalla data challenge.

**ajsutton** 20:55
<@372731338031366165> the data you ultimately will need to store to run a validator and query latest state will wind up being quite small and roughly constant sized. You can discard any state before the finalised epoch (teku does this when in prune mode now) and can discard any blocks prior to the week subjectivity period (can’t do this yet because clients don’t yet support syncing from a weak subjectivity snapshot but will need to move that way for security reasons). 

In periods of non finalisation the disk required will grow and states grow gradually as more validators are added over time but it’s pretty stable generally and should be easily under 10Gb.

**ajsutton** 20:56
If you want access to historical states it will grow about linearly and be in line with stats you’d get from medalla disk usage now.

**mysticryuujin** 20:57
Good to know! Thanks for the info.


### 2020-10-10

**prestonvanloon** 16:07
20 epochs since finality

**prestonvanloon** 16:07
anyone monitoring / aware of potential issues?

**prestonvanloon** 16:07
participation in mid 60s

**superphiz** 16:56
I'm curious how it correlates with the rocketpool beta. Lots of folks were spinning up valudators for it.

**butta** 17:11
does rocketpool tag their validators?

**superphiz** 18:01
It doesn't appear that they do. Mine don't have any graffiti.

**donschoe** 18:11
can rocket pool even tag their validators? I thought it's non-custodial / decentralized?

**emansipater** 19:01
they can still set the default graffiti to something unique

**emansipater** 19:01
by non-custodial they just mean you have the option to control the withdrawal key


### 2020-10-11

**butta** 07:07
i asked some users to do it in their discord server - <https://beaconcha.in/blocks?q=rock>

**butta** 07:20
and <https://beaconcha.in/validator/76171> tagged his validator by signing a message


### 2020-10-12

**donschoe** 11:13
Yes, but anyone can run validators for the rocket pool as far as I understand.

**donschoe** 11:13
https://beaconcha.in/blocks?q=rocketpool

**superphiz** 13:57
Yes, anyone who supplies at least 16 Ether can run a node and it is possible/easy to add graffiti to those nodes, but it's not enabled by default.

**3esmit.stateofus.eth** 21:30
medalla is not finalizing again.. even I am connected and doing my attestations, the balance of my validator is decreasing. Thats unfair, why I am penalized by the mistake of others?


### 2020-10-13

**nishant0** 00:25
<@551157969367334912> it is dependant on a lot of things. The biggest thing that affects attestation penalties during non finality would be your inclusion distance. If a validator skips proposing a block, unfortunately your attestation gets included one slot later and with that you receive a slight penalty

**nishant0** 00:26
You can try bumping up your peer count, so as to vote better on the current head

**3esmit.stateofus.eth** 00:26
I am always connected to 79 peers, using Nimbus.

**nishant0** 00:27
What is your inclusion distance for your attestations ?

**3esmit.stateofus.eth** 00:27
Usually 0

**nishant0** 00:27
Hmm, 0 ?

**nishant0** 00:27
In that case you wont be penalised

**nishant0** 00:28
Unless you are voting on the wrong head

**3esmit.stateofus.eth** 00:28
https://medalla.beaconcha.in/validator/a40237ae62e6cbf4f65d82ea90ea7862346da553543d00466b655de5e655a0ca2e8a4fede966762bc12f268266da1f7a

**randomuser9550** 00:28
I don't think that you lose out if you're included in the first block that you could. It doesn't really make sense to lose eth if you're node is running properly.

**3esmit.stateofus.eth** 00:28
Don't mind that I deposited twice xD

**nishant0** 00:28
<@762775515244265472> yeah that is a gap that should be fixed

**nishant0** 00:29
Since that is very much outside the average validators control

**nishant0** 00:29
<@551157969367334912> i think beaconcha.in is stuck

**3esmit.stateofus.eth** 00:29
[attachment: unknown.png]

**nishant0** 00:30
Its 3 hours behind

**3esmit.stateofus.eth** 00:31
but I can check the epoch 15545-15525, e.g.
[attachment: unknown.png]

**randomuser9550** 00:31
I think the calculation is a coefficient of ( first possible inclusion slot - attestation slot ) / ( actual inclusion slot - attestation slot ) with a coefficient of 1 being the full reward.

**3esmit.stateofus.eth** 00:31
all my attestations are at 0 distance, but still decreased balance

**nishant0** 00:33
Are you voting for the correct head ?

**ajsutton** 00:34
There's an important difference between the inclusion difference that Beaconcha.in shows and what is used for paying rewards.  Rewards are paid strictly on how many slots after the attestation slot it was included in a block. There's no allowance for empty slots.  Beaconcha.in *does* give an allowance for empty slots so reports 0 inclusion distance even when the actual inclusion distance is higher and so rewards are lower.

**3esmit.stateofus.eth** 00:34
[attachment: unknown.png]

**3esmit.stateofus.eth** 00:35
<@!476250636548308992> I have no idea on how to verify that.

**ajsutton** 00:35
Beaconcha.in's value is useful for determining if your validator is doing the best it can, but it does mean you can have perfect 0s on beaconcha.in and still lose money because attestations weren't included in the next block (because it was not created).

**nishant0** 00:35
That sounds confusing, why does it deviate from the spec here ? For beaconcha.in

**nishant0** 00:36
Ah k, but in times like this it does the opposite

**nishant0** 00:36
It shows a validator as stable and running normally when its actually being penalised

**randomuser9550** 00:36
At any rate your balance increases albeit by a small amount. It shouldn't decrease.

**3esmit.stateofus.eth** 00:36
so perhaps Nimbus should detect its voting in the wrong head? Maybe I should rise an issue with Nimbus team? cc <@&595681804422479873>

**ajsutton** 00:36
Bear in mind that your earnings are never completely in your control and beaconcha.in is only compensating for one part of that.  You are dependent on other nodes not just to create the next block, but also to propagate your individual attestation, include it in an aggregate and propagate that aggregate.

**nishant0** 00:37
<@551157969367334912> i think its the issue <@340345049063882753> has described above

**nishant0** 00:37
Beaconcha.in provides an allowance for skip slots, but the protocol doesnt take that into account

**3esmit.stateofus.eth** 00:38
I just want my balance to increase

**nishant0** 00:40
In a period of non-finality the best outcome is that they are neutral so you arent penalised.

**3esmit.stateofus.eth** 00:41
I don't think this is sole an issue in beaconcha.in, as my concern is the penalizations I am having, even though I am running an honest node connected to many other honest nodes.

**nishant0** 00:42
Yeah there is no direct solution for this since this is out of your control

**nishant0** 00:42
If a block proposer is offline your attestation gets delayed

**3esmit.stateofus.eth** 00:42
I see that there is an issue happening in the protocol when the blocks are not finalizing, and perhaps the node clients need a better strategy when this is happening, however, its not possible to tell that a block would'nt finalize.

**randomuser9550** 00:42
Here https://www.attestant.io/posts/defining-attestation-effectiveness/ it gives the formula that I put above, which indicates that you shouldn't lose from delays if no blocks were proposed. Anyway looking over that validator which you posted it doesn't look like the inclusion times, even the actual ones, are that bad.

**randomuser9550** 00:43
Beaconcha.in links to it in the validator overview under attn affectiveness

**ajsutton** 00:44
<@!762775515244265472> That's the calculation beaconcha.in uses, but it's not what's in the spec.

**3esmit.stateofus.eth** 00:44
Seems like I am not the only one with this issue, as the overall reward graph seems to be like that

**3esmit.stateofus.eth** 00:44
Can we call this a chain split?

**ajsutton** 00:44
There's definitely no chain split. All clients are implementing the spec accurately.  beaconcha.in's reporting is confusing in this case because it deliberately differs from the spec.

**randomuser9550** 00:45
<@!340345049063882753> Does the actual reward go down, or the coefficient? And anyways you can't get your balance deducted in any case, can you?

**3esmit.stateofus.eth** 00:47
[attachment: unknown.png]

**ajsutton** 00:47
<@!762775515244265472> During periods of non-finality the quadratic leak comes in - basically there's a penalty applied to validators to accelerate the rate that offline validators are exited (it's still takes about a month).  If your validator had perfect inclusion rates (which is impossible when blocks are missed) then the penalty is exactly offset by rewards so the balance stays neutral.  But since the network is not going to include attestations effectively when a lot of nodes are offline, all validator balances will drop to some extent but the offline nodes will drop much faster.

**nishant0** 00:47
<@551157969367334912> any fix to this would have to be reflected in the eth2 specifications. There is nothing much that clients can do here

**3esmit.stateofus.eth** 00:48
my balance decrease matches this liveness chart

**3esmit.stateofus.eth** 00:48
<@!476250636548308992> Is this issue documented somewhere?

**ajsutton** 00:49
Bear in mind that this is a very unusual (and bad) state for the network to be in.  It's happening on medalla because there's no real money so no incentive for users to keep their nodes online and monitor them well.  On MainNet people will be much more incentivised to keep their node up and participation rates will be much higher.

**nishant0** 00:50
Let me link an issue, i dont think its directly related but also touches on inactivity leaks.

**ajsutton** 00:50
Even on a good day Medalla is only about 75% participation so about a quarter of validators have just abandoned their funds which doesn't leave a lot of wiggle room for people having issues before we lose finalization.  Pretty sure a quarter of validators won't walk away from real money on MainNet.

**3esmit.stateofus.eth** 00:50
<@!340345049063882753> I agree with that, it would be just unlikely to happen, but still, if happens, it will be a bigger problem as honest validators would be being penalized.

**3esmit.stateofus.eth** 00:50
There should be a technical limitation for not solving this

**3esmit.stateofus.eth** 00:50
Otherwise I think it should be fixed

**ajsutton** 00:51
Again, your attestation inclusion distance is mostly out of control of your node, even when the network is finalizing.  You are always dependent on other nodes to earn maximum rewards.

**ajsutton** 00:52
There's no way around that because the network has imperfect information - if the attestation isn't propagated it can't know if that's because you didn't produce it or it just wasn't gossiped through the network effectively.

**3esmit.stateofus.eth** 00:53
Also, in the matters of "unlikely", this can happen in some cases, for example, intercontinental internet cable breaking, worldwide natural disasters, war, etc.

**nishant0** 00:53
<@551157969367334912> there is no open issue at the moment. This is a tangentially related issue:
https://github.com/ethereum/eth2.0-specs/issues/2098

Although this deals with increasing penalties for offline validators

**3esmit.stateofus.eth** 00:54
Thanks. Should I mind creating an issue in this repository, or just commenting in this issue #2098?

**nishant0** 00:55
A new issue might be better since they arent directly related

**3esmit.stateofus.eth** 00:55
Ah, no problem than, I can open an issue in the 2.0-specs repo explaining my problem!

**randomuser9550** 00:56
<@!340345049063882753> Ah I see. Thanks.

**randomuser9550** 01:05
But I could still see that you should not lose if you got into the next available slot, and then you should break even. The loss would then occur only in the case where you don't get into the next available slot, in which case you wouldn't break even. That would work pretty well, since on average the same proportion of blocks are being produced as attestations, so there wouldn't be to much overflow. The algorithm that they say there could still work. Is that how it goes?

**jgm** 06:20
> There's definitely no chain split. All clients are implementing the spec accurately.  beaconcha.in's reporting is confusing in this case because it deliberately differs from the spec.
<@!340345049063882753> Worth pointing out that effectiveness != reward, so "differs from the spec" isn't really accurate.  Attestation effectiveness is a derived value, useful for some purposes as you mentioned above, but not so useful for others (calculating the Ether reward).

**3esmit.stateofus.eth** 07:12
Here you are https://github.com/ethereum/eth2.0-specs/issues/2100 !


### 2020-10-14

**domintek** 17:00
Added some additional comment to #2001 above, about force majeure and the risks if a fix is not implemented prior to phase 1 
<@!551157969367334912> , <@!476250636548308992>


### 2020-10-15

**alex.g.t** 07:58
if anyone has medalla active validator keys they no longer wish to turn on for whatever reason i can take them on to help with increasing participation

**3esmit.stateofus.eth** 09:04
Seems like beaconcha.in is having some troubles...
[attachment: unknown.png]

**butta** 09:13
<@!551157969367334912>  not us, but the network, we have changed our backend so the only thing we show during finality issues is the participation rate with almost no delay 🙂

**3esmit.stateofus.eth** 09:15
where is the blocks? or the participation rates?

**3esmit.stateofus.eth** 09:15
I wanted to check a block that is making my node crash

**butta** 09:29
<@!551157969367334912>  front page , bottom left side

**butta** 09:29
[attachment: firefox_2020-10-15_11-08-56.png]

**butta** 09:29
36%

**3esmit.stateofus.eth** 09:32
But most recent blocks are 2 days old

**jgm** 09:51
<@!551157969367334912> if you have a synced prysm node you can ask `ethdo` for the block (or I can run one for you).  Which slot?

**3esmit.stateofus.eth** 10:11
<@144468805697929216>  The last log I receive is `DBG 2020-10-15 05:42:46.860-03:00 Block resolved                             topics="clearance" tid=25135 file=clearance.nim:91 blck="(slot: 515616, proposer_index: 44459, parent_root: \"738bcaf8\", state_root: \"2f03041d\", proposer_slashings_len: 0, attester_slashings_len: 0, attestations_len: 128, deposits_len: 0, voluntary_exits_len: 0)" blockRoot=5d6fc4e3 heads=1`

**3esmit.stateofus.eth** 10:11
I'm trying to help on debug with nimbus team

**3esmit.stateofus.eth** 10:12
I'm stuck at head: 738bcaf8:16112:29

**3esmit.stateofus.eth** 10:15
It crashes after that log with a `Error: unhandled exception: index 73727 not in 0 .. 73726 [IndexError]`, seems a bug triggered by non-finality

**jgm** 10:18
Just offhand that looks like a validator activated itself, but the state validator list wasn't updated due to lack of finality.  But I'll drop that and the following block in to the chat in 1 min

**jgm** 10:23
[attachment: 515616]

**jgm** 10:24
[attachment: 515617]

**3esmit.stateofus.eth** 10:26
<@!654267572107083777>

**tersec** 10:27
oh, good information to have, indeed

**3esmit.stateofus.eth** 10:34
Thanks, looks like your offhand information makes sense for array index out of bounds exception we are having.

**philcares** 12:27
Whats happening with Medalla right now?

**3esmit.stateofus.eth** 12:53
<@707707212184944702> not enough incentives for people running test nodes. Which is being a great opportunity to test the spec for this conditions. Due this, I reported one bug on spec, about honest validators having punishment, and also my nimbus node crashed with an error related to not -finality epochs.

**3esmit.stateofus.eth** 12:55
See https://eth2stats.io/medalla-testnet, reference nodes are operating normally, is that just there is no enough votes to finalize blocks. You can also notice nimbus nodes stuck at block 515613

**philcares** 12:56
I see, but why all of the sudden?

**philcares** 12:56
Like, I just kept mine running. Why would I think about shutting it down right now?

**3esmit.stateofus.eth** 12:56
I guess because many people moved to new "launch" testnets instead of running the two in parallel...

**3esmit.stateofus.eth** 12:58
I mean, this launch testnets were not supposed to last, so why stop the medalla? I guess some people got confused and are now in https://zinken.beaconcha.in/, as its finalizing there.. https://spadina.beaconcha.in/ is already dead xD

**philcares** 13:05
Sure, but I thought Medalla would be kept around even after launch of mainnet. I mean I still would wanna test my setup on a testnet before I go mainnet

**ryg9705** 13:20
It will be kept around we just have to leak out all the abandoned validators.

**3esmit.stateofus.eth** 14:31
<@!144468805697929216> Can you please send me the blocks 515613, 515614, 515615?

**3esmit.stateofus.eth** 14:39
Maybe also 515612, just to be safe

**3esmit.stateofus.eth** 14:40
Also, can someone explain why block 515617 have 136 max attestions?

**nishant0** 14:41
that shouldnt be possible

**nishant0** 14:41
max is 128

**3esmit.stateofus.eth** 14:41
[attachment: unknown.png]

**3esmit.stateofus.eth** 14:41
63/136?

**nishant0** 14:42
might be a cosmetic bug here

**nishant0** 14:42
I am assuming its supposed to log 63/128

**3esmit.stateofus.eth** 14:42
515616 appears 128 as max

**3esmit.stateofus.eth** 14:42
[attachment: unknown.png]

**3esmit.stateofus.eth** 14:43
can you verify it on your node?

**jgm** 14:52
That's the committee size, so 63 votes aggregated of the 136 in the committee

**3esmit.stateofus.eth** 14:57
And what's is the max size of that?

**prestonvanloon** 14:59
see https://github.com/ethereum/eth2.0-specs/blob/master/specs/phase0/beacon-chain.md#get_committee_count_per_slot

**prestonvanloon** 15:00
128 is the max number of attestations in a single block, committee sizes are based on the number of active validators and there isnt a max size necessarily

**tersec** 15:00
the block root in question here, incidentally, is `5d6fc4e3`

**tersec** 15:00
`slot: 515616, proposer_index: 44459, parent_root: \"738bcaf8\", state_root: \"2f03041d\", proposer_slashings_len: 0, attester_slashings_len: 0, attestations_len: 128, deposits_len: 0, voluntary_exits_len: 0`

**jgm** 15:01
This is 515613.  515614 and 515615 are skipped, I believe.
[attachment: 515613]

**prestonvanloon** 15:01
The blocks in those two screenshots had 63 and 128 attestations

**prestonvanloon** 15:02
committee size could be 136, that is OK

**tersec** 15:03
I do wonder why the phase 0 spec, at least, doesn't seem to ever verify the max operations/block

**prestonvanloon** 15:03
depends on committee count and number of active validators

**prestonvanloon** 15:04
<@!654267572107083777> what do you mean?

**tersec** 15:04
but that's not at issue with these blocks

**3esmit.stateofus.eth** 15:05
<@!654267572107083777> 515616 looks fully processed, the crash seems to happen when 515617 is being processed

**prestonvanloon** 15:05
```python
class BeaconBlockBody(Container):
    randao_reveal: BLSSignature
    eth1_data: Eth1Data  # Eth1 data vote
    graffiti: Bytes32  # Arbitrary data
    # Operations
    proposer_slashings: List[ProposerSlashing, MAX_PROPOSER_SLASHINGS]
    attester_slashings: List[AttesterSlashing, MAX_ATTESTER_SLASHINGS]
    attestations: List[Attestation, MAX_ATTESTATIONS]
    deposits: List[Deposit, MAX_DEPOSITS]
    voluntary_exits: List[SignedVoluntaryExit, MAX_VOLUNTARY_EXITS]
```

SSZ enforces these list limits

**tersec** 15:05
oh, right

**tersec** 15:08
```
DBG 2020-10-15 16:55:29.958+02:00 FOO: incorporating attestation             topics="attpool" tid=175380 file=fork_choice.nim:290 attestation_data="(slot: 515615, index: 17, beacon_block_root: \"738bcaf8\", source: (epoch: 15705, root: \"66ba71df\"), target: (epoch: 16112, root: \"727f3fd1\"))"
 peers: 3 ❯ finalized: b3806428:15614 ❯ head: 738bcaf8:16112:29 ❯ time: 16218:0 (518976) ❯ sync: UDUwwwwwwwwwwwwwwwww:3:0.0000 (515613) 
 :  FOO3: committees_per_slot = 17; index = 17; len(savi) = 73727
```
it's seeing an attestation which claims to be committee index 17, when that's not (apparently) valid

**tersec** 15:08
`len(savi)` is number of active validator indices

**tersec** 15:09
and `get_committee_count_per_slot(73727)` is indeed 17

**3esmit.stateofus.eth** 15:09
<@!144468805697929216> mentioned that 515615 was skipped, does it matters?

**tersec** 15:10
it's not checked by `process_attestations()` in `process_operations()` it seems, because that'd trigger things earlier. that's what I'm still unsure about

**3esmit.stateofus.eth** 15:32
so indeed the crash happens while processing 515616 (5d6fc4e3), sorry for the confusion.

**tersec** 15:40
it's crashing on
```
        {
          "aggregation_bits": "0x3c857333b07c0916beac3245a57e148302",
          "data": {
            "slot": 515615,
            "index": 17,
            "beacon_block_root": "738bcaf872d8ff42d2709ea3c637d71df92794720a53f99631e627f961ff3f2f",
            "source": {
              "epoch": 15705,
              "root": "66ba71dfb29bada27c3f99e9823dac4272ff1a057814d0672353358571cb0142"
            },
            "target": {
              "epoch": 16112,
              "root": "727f3fd1254ff3c3632d56432b0119534758b45d88eb9d5159ad2c6df4f29d84"
            }
          },
          "signature": "989ea64f6d0640da501ba8f7c787088adff88d90e0b1b36e83e0e13d77aa7a302e96b905f3defb58f5f383537b6b5a9e07c9532d7cc20623ccbd95e02463a7ee8316c0f1cfc2d9e18637ade32c4dc3c6002c4bc6e7a4246610aca08ffd2541f2"
        },
```

**tersec** 15:40
in this
[attachment: block-515616-5d6fc4e3.ssz]

**alon.ssv.network** 17:15
> if anyone has medalla active validator keys they no longer wish to turn on for whatever reason i can take them on to help with increasing participation
@Alex.G.T#0678  I’m joining to that effort, if you have a mnemonic u wish us to run instead of u please DM.


### 2020-10-16

**alex.g.t** 14:00
<@!636950487089938462> nobody here yet 😐

**3esmit.stateofus.eth** 18:56
I think we should keep medalla alive, but let it bleed. This is actually great for testing. I want to see what happens after we resurrect it.

**absintu** 19:23
how long do u think it is going to take to put medalla back up?

**3esmit.stateofus.eth** 19:26
Don't know


### 2020-10-17

**ryg9705** 06:50
It takes 21 days of non finality to leak 50 % of the balance of a validator at which it will be exited.

**ryg9705** 06:52
So I think around November 3rd Medalla it will spring back to life. We have seen this with Altona already.


### 2020-10-18

**emansipater** 03:31
I mean, there are a ton of client issues going on, not just non-participation.  So it's not always the same validators offline continuously, it's moving around.


### 2020-10-20

**atoulme** 20:09
I'm making the rounds and posting the work by my team at Splunk against the medalla testnet as part of the eth2 medalla data challenge: https://twitter.com/DataPhysicist/status/1318535396796530688
Feel free to ask any questions, happy to help.


### 2020-10-21

**butta** 07:38
looks awesome 🙂


### 2020-10-23

**jgm** 07:33
Tracking the Medalla inactivity leak, looks like we're still on target for just over another week of lack of finality before validators start being kicked.

Note that the inactive validator in the graph started with ~30ETH, so it could be another day beyond this before we have removed enough for finality to resume.
[attachment: screenshot_2020-10-23-083002.png]

**3esmit.stateofus.eth** 10:48
Seems like we had one finalization yesterday

**3esmit.stateofus.eth** 10:49
Beaconcha.in is reporting now more data again

**0xblacktemplar** 11:59
my node is still at epoch 15614 finalized and 15705 justified, was there a fork?

**nishant0** 12:27
I dont think we finalized anywhere unless I am missing something

**nishant0** 12:28
both zinken and medalla are unfinalized

**3esmit.stateofus.eth** 15:06
Indeed, I probably seen it wrong yesterday...

**philcares** 18:49
Hmm Prysm had some improvements to allow beaconcha.in to update their webpage again


### 2020-10-27

**alex.eth** 15:47
Last 5 epochs on Medalla have hit 65% participation 👀

**3esmit.stateofus.eth** 16:06
65.7% now 🙏

**ryg9705** 18:54
Can't be a coincidence that participation tanks after getting close to the magic threshold. We reached 66.39% and then went down again.

**ryg9705** 18:55
We had the same after the roughtime bug.

**3esmit.stateofus.eth** 19:05
My validator (in Nimbus) is operating normally, any clients having issues?

**3esmit.stateofus.eth** 19:06
Even I'm being an honest node, I am currently at loss over my initial deposit

**ryg9705** 19:06
I think we have a lot of clients with insufficient RAM. While it doesn't OOM kill them they miss a lot of attestations. Maybe this requirement increases the closer we get to finalizing and this makes them drop off.

**3esmit.stateofus.eth** 19:06
And constantly loosing funds... Soon I might get ejected, for no reason

**3esmit.stateofus.eth** 19:07
I'm on 31.42 eth

**3esmit.stateofus.eth** 19:10
If finalization don't reach for more some weeks I'll get ejected, even though I am running the node everyday. I don't think this is correct.

**ajsutton** 19:51
31ETH is still a very long way from getting ejected.  You'd need to drop to 16.75ETH.  Validators which are offline will be losing ETH *much* faster than you and will be ejected first, restoring finality.

**ajsutton** 19:53
This kind of non-finality is also an artefact of a non-incentivised testnet.  People don't care that their validator is offline because there's no money at stake.  You'd be seeing much greater efforts to get back to finality on MainNet so these long periods of non-finality are exceptionally unlikely.

**3esmit.stateofus.eth** 20:05
According my current daily loss of 0,1 ETH, it will take 147 days of non finality for me to be ejected.

**3esmit.stateofus.eth** 23:30
Maybe some people that stopped their nodes wanted to validate again but were close of being expulsed and than they loss even being honest and got ejected, maybe that's desirable?


### 2020-10-28

**3esmit.stateofus.eth** 03:23
why this block couldn't reach finality https://beaconcha.in/epoch/18940 ? for how long it needs to keep participation>66% for it finalize?

**prestonvanloon** 05:50
<@!551157969367334912> if i recall correctly, that block had less than 66.6%

**prestonvanloon** 05:50
you need 3 in a row to finalize

**philcares** 18:10
> Maybe some people that stopped their nodes wanted to validate again but were close of being expulsed and than they loss even being honest and got ejected, maybe that's desirable?
<@!551157969367334912> I might get ejected even being a 'honest' validator, always kept my validators running. Lets see. But oh boy am I happy its just Göeth..

**pieterastra** 19:22
does anyone here have a theory on the wild fluctuations in participation between epochs on Medalla at the moment? one epoch will be above 60%, then it drops back to 40%
is it just the random sampling of offline validators, or could there be more to it?

**pieterastra** 19:26
I see nodes low on RAM being mentioned, but how could getting close to the treshold affect RAM usage?

**3esmit.stateofus.eth** 19:27
Now my 24h Loss increased by 0,01 ETH, total 0,11 ETH. So this daily loss for honest nodes also will get higher and higher? Why beaconcha.in is saying I only have 32% Att. Effectiveness? Im running nimbus 24/7

**3esmit.stateofus.eth** 19:28
nimbus is using 2,3GiB of ram

**3esmit.stateofus.eth** 19:30
[attachment: unknown.png]

**ryg9705** 20:32
<@!687950695218937857> I guess the more ETH has voted the more signatures need to be aggregated and checked which could push low RAM nodes over the edge as participation increases in an epoch. I don't know the spec 100% though to be honest.

**pieterastra** 20:35
hmm, interesting. But during finality even more ETH votes though?
I'm not too sure on the inner workings of the clients here either though


### 2020-10-29

**3esmit.stateofus.eth** 18:15
Nimbus at 3,1 GiB ram use.

**3esmit.stateofus.eth** 18:23
Almost! https://medalla.beaconcha.in/epoch/19066  During 19064->19071 we almost had a finalization... It feels like struggling


### 2020-11-01

**3esmit.stateofus.eth** 00:22
Would be nice to have a graph with participation rate of blocks on the website beaconcha.in

**yorickdowne** 00:23
Hopefully it’ll continue to struggle for another 24 hours at least

**yorickdowne** 00:24
Having a decent sized exit queue will be helpful

**arnetheduck** 12:17
there's 9k validators in the queue right now - let's see how many of those will actually come online once finalization happens

**butta** 12:19
i think the most important thing is, if clients are stable enough to achieve finality after 20 days

**ryg9705** 12:20
First of all participation would need to increase in the first place. My feeling is that enough nodes with enough validators are actually online.


### 2020-11-02

**yorickdowne** 00:11
Putting that here: Since that last comment, the exit queue grew, and Medalla lost a good amount of per-epoch voting eth, likely to client behavior: Not all attestations delivered successfully for clients that otherwise look good for CPU/RAM/network, by user reports: Users that are highly technical as well as those that aren't.


### 2020-11-05

**butta** 02:20
“mainnet” channel? 🤷🏼‍♂️


### 2020-11-10

**paulhauner** 01:58
Our nodes just saw ~5.5k voluntary exits on Medalla about 50 mins ago.

**originalruraljuror** 02:56
That's me

**originalruraljuror** 02:56
There should be about 7k exits coming in

**originalruraljuror** 02:56
Prepping to switch over to the testnet after Toledo


### 2020-11-17

**butta** 13:11
https://pyrmont.beaconcha.in/

**ryg9705** 13:16
<@!97774605351010304> Launchpad link on Pyrmont instance of the explorer points to mainnet launchpad.


### 2020-11-20

**arnetheduck** 14:18
Nimbus medalla servers have been shut down and support is being removed


### 2020-11-24

**ajsutton** 20:47
FYI: We plan to shut down the ConsenSys Medalla nodes this week.

**prestonvanloon** 20:48
Same for Prysmatic Labs. We still have ours online, but will likely turn them down over the weekend

**paulhauner** 20:49
Sigma Prime will also do the same.

**ajsutton** 20:52
We may do some experiments with some of our systems automation first which involves testing some not-expected-to-be-perfect safety protections against system automation getting  us slashed. It will be useful to know precisely where the limits are so don't be surprised if we go out with a bang...


### 2020-11-25

**philcares** 08:43
Bang, bang bangity bang
I said bang, bang bangity bang
Bang, bang bangity bang

**philcares** 08:43
SCNR 😂


### 2020-12-08

**ajsutton** 21:27
"This week" has been really very long, but we're really shutting down our Medalla nodes now. We did not managed to get ourselves slashed. 🙂

**ajsutton** 21:27
For the record, current validator statuses I see:
```
  44987 "active_exiting"
  24082 "active_ongoing"
      2 "active_slashed"
    175 "exited_slashed"
    974 "exited_unslashed"
     36 "pending_initialized"
    177 "pending_queued"
  40141 "withdrawal_possible"
```


### 2020-12-10

**djrtwo** 14:50
Going to the graveyard.
So long Medalla

